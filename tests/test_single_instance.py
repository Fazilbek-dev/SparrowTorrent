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
from torrentclient.single_instance import (
    RUNNING_MUTEX,
    SingleInstance,
    mutex_exists,
    server_name,
)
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


def test_primary_holds_running_mutex_until_close(qtbot, unique_name):
    running = unique_name + "-running"
    first = SingleInstance(unique_name, running)
    second = SingleInstance(unique_name, running)
    assert not mutex_exists(running)
    assert first.try_become_primary()
    assert mutex_exists(running)
    assert not second.try_become_primary()
    second.close()
    assert mutex_exists(running)  # still held by the primary
    first.close()
    assert not mutex_exists(running)


def test_running_mutex_matches_installer():
    iss = (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig")
    assert f"AppMutex={RUNNING_MUTEX}\n" in iss
    assert "CloseApplications=yes\n" in iss


def test_client_waits_for_a_slow_starting_primary(qtbot, unique_name):
    # Основной экземпляр при холодном запуске до цикла событий тратит до RESTORE_WAIT (5 с)
    # плюс подготовку: клиент ждёт дольше.
    reqs = [AddRequest("file", r"C:\Торренты\a.torrent")]
    proc = run_client(unique_name, "send", json.dumps([asdict(r) for r in reqs]))
    qtbot.wait(7000)
    assert proc.poll() is None  # всё ещё ждёт
    first = SingleInstance(unique_name)
    with qtbot.waitSignal(first.received, timeout=10000) as blocker:
        assert first.try_become_primary()
    assert proc.wait(10) == 0
    assert blocker.args == [reqs]


def test_not_responding_message_is_gentle():
    from torrentclient.__main__ import NOT_RESPONDING
    assert NOT_RESPONDING.startswith("Воробей уже запущен")
    assert "диспетчер" not in NOT_RESPONDING and "попробуйте" in NOT_RESPONDING.lower()


def test_send_without_primary_fails(qtbot, unique_name, monkeypatch):
    monkeypatch.setattr("torrentclient.single_instance._CONNECT_RETRY_SECONDS", 1.0)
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


def test_empty_request_list_is_delivered(qtbot, unique_name):
    first = SingleInstance(unique_name)
    assert first.try_become_primary()
    with qtbot.waitSignal(first.received, timeout=5000) as blocker:
        proc = run_client(unique_name, "send", "[]")
    assert proc.wait(10) == 0
    assert blocker.args == [[]]


_RACER = """
import json, sys, time
from PySide6.QtCore import QCoreApplication, QTimer
from torrentclient.args import AddRequest
from torrentclient.single_instance import SingleInstance
name, start_at, idx, total = sys.argv[1], float(sys.argv[2]), sys.argv[3], int(sys.argv[4])
app = QCoreApplication([])
si = SingleInstance(name)
while time.time() < start_at:
    pass
if si.try_become_primary():
    got = []
    def on(reqs):
        got.extend(r.value for r in reqs)
        if len(got) >= total - 1:
            app.quit()
    si.received.connect(on)
    QTimer.singleShot(15000, app.quit)
    app.exec()
    print(json.dumps({"role": "primary", "got": sorted(got)}), flush=True)
else:
    ok = si.send_to_primary([AddRequest("magnet", "magnet:?xt=urn:btih:" + idx * 40)])
    print(json.dumps({"role": "client", "ok": ok}), flush=True)
"""


def test_simultaneous_start_has_exactly_one_primary(unique_name):
    import time
    total = 4
    start_at = time.time() + 6
    procs = [subprocess.Popen(
        [sys.executable, "-c", _RACER, unique_name, str(start_at), str(i), str(total)],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT)},
        stdout=subprocess.PIPE, text=True) for i in range(total)]
    results = [json.loads(p.communicate(timeout=60)[0].strip().splitlines()[-1]) for p in procs]
    primaries = [r for r in results if r["role"] == "primary"]
    clients = [r for r in results if r["role"] == "client"]
    assert len(primaries) == 1, results
    assert all(c["ok"] for c in clients), results
    assert len(primaries[0]["got"]) == total - 1, results
