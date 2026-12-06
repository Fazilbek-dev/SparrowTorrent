import itertools
import json
import os
import subprocess
import sys
from pathlib import Path
import winreg
from dataclasses import asdict

import pytest
from PySide6.QtCore import QCoreApplication
from PySide6.QtNetwork import QLocalServer

from torrentclient.__main__ import run_service_command
from torrentclient.args import AddRequest
from torrentclient.single_instance import SingleInstance, server_name
from torrentclient.winshell import associations_registered, launch_command

TEST_ROOT = r"Software\TorrentClientTest"
TEST_CLASSES = TEST_ROOT + r"\Classes"
ROOT = Path(__file__).resolve().parent.parent
_counter = itertools.count()


_CLIENT = """
import json, sys
from PySide6.QtCore import QCoreApplication
from PySide6.QtNetwork import QLocalSocket
from torrentclient.args import AddRequest
from torrentclient.single_instance import SingleInstance
app = QCoreApplication([])
name, mode, payload = sys.argv[1:4]
if mode == "raw":
    s = QLocalSocket()
    s.connectToServer(name)
    assert s.waitForConnected(3000)
    s.write(payload.encode())
    s.waitForBytesWritten(3000)
    s.disconnectFromServer()
    sys.exit(0)
reqs = [AddRequest(**d) for d in json.loads(payload)]
sys.exit(0 if SingleInstance(name).send_to_primary(reqs) else 1)
"""


def run_client(name, mode, payload):
    """Отправитель в отдельном процессе, как в жизни; главный поток крутит цикл событий."""
    return subprocess.Popen([sys.executable, "-c", _CLIENT, name, mode, payload],
                            cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT)})


def _delete_tree(root, sub):
    try:
        with winreg.OpenKey(root, sub, 0, winreg.KEY_ALL_ACCESS) as k:
            while True:
                try:
                    child = winreg.EnumKey(k, 0)
                except OSError:
                    break
                _delete_tree(k, child)
    except FileNotFoundError:
        return
    winreg.DeleteKey(root, sub)


@pytest.fixture
def classes():
    _delete_tree(winreg.HKEY_CURRENT_USER, TEST_ROOT)
    try:
        yield TEST_CLASSES
    finally:
        _delete_tree(winreg.HKEY_CURRENT_USER, TEST_ROOT)


@pytest.fixture
def unique_name():
    return f"TorrentClientTest-{os.getpid()}-{next(_counter)}"


def test_service_commands_register_and_unregister(classes):
    assert run_service_command(["prog", "--register-associations"], classes) == 0
    assert associations_registered(launch_command(), classes)
    assert run_service_command(["prog", "--unregister-associations"], classes) == 0
    assert not associations_registered(launch_command(), classes)
    assert run_service_command(["prog", "x.torrent"]) is None


def test_server_name_has_user():
    import getpass
    assert server_name() == "TorrentClient-" + getpass.getuser()


def test_second_instance_forwards_requests(qtbot, unique_name):
    first = SingleInstance(unique_name)
    second = SingleInstance(unique_name)
    assert first.try_become_primary() is True
    assert second.try_become_primary() is False
    reqs = [AddRequest("magnet", "magnet:?xt=urn:btih:" + "d" * 40),
            AddRequest("file", r"C:\Торренты\Сериал S01.torrent")]
    with qtbot.waitSignal(first.received, timeout=5000) as blocker:
        proc = run_client(unique_name, "send", json.dumps([asdict(r) for r in reqs]))
    assert proc.wait(10) == 0
    assert blocker.args == [reqs]


def test_send_without_primary_fails(qtbot, unique_name):
    assert SingleInstance(unique_name).send_to_primary([]) is False


def test_garbage_message_is_ignored(qtbot, unique_name):
    first = SingleInstance(unique_name)
    assert first.try_become_primary()
    assert run_client(unique_name, "raw", "not json").wait(10) == 0
    qtbot.wait(300)
    reqs = [AddRequest("magnet", "magnet:?xt=urn:btih:" + "e" * 40)]
    with qtbot.waitSignal(first.received, timeout=5000) as blocker:
        proc = run_client(unique_name, "send", json.dumps([asdict(r) for r in reqs]))
    assert proc.wait(10) == 0
    assert blocker.args == [reqs]


def test_stale_server_is_recovered(qtbot, unique_name):
    # Имитация упавшего основного экземпляра: сервер слушает, но закрыть его
    # корректно некому. Именованный канал Windows исчезает вместе с объектом,
    # поэтому проверяем и сам путь removeServer + listen.
    stale = QLocalServer()
    assert stale.listen(unique_name)
    del stale
    QCoreApplication.processEvents()
    fresh = SingleInstance(unique_name)
    assert fresh.try_become_primary() is True
