import winreg

import pytest

from torrentclient import winshell

TEST_ROOT = r"Software\TorrentClientTest"
TEST_CLASSES = TEST_ROOT + r"\Classes"
CMD = r'"C:\Apps\Торрент Клиент\tc.exe" "%1"'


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


def _read(sub, name=""):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, TEST_CLASSES + "\\" + sub) as k:
        return winreg.QueryValueEx(k, name)[0]


def _exists(sub):
    try:
        winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CURRENT_USER, TEST_CLASSES + "\\" + sub))
        return True
    except FileNotFoundError:
        return False


def test_recycle_bin_on_local_tmp(tmp_path):
    assert winshell.has_recycle_bin(str(tmp_path)) is True


def test_unc_path_has_no_recycle_bin():
    assert winshell.has_recycle_bin(r"\\server\share\dir") is False


def test_move_cyrillic_folder_to_recycle_bin(tmp_path):
    d = tmp_path / "Сериал S01"
    d.mkdir()
    (d / "серия 1.txt").write_text("x")
    other = tmp_path / "Ещё один файл.txt"
    other.write_text("y")
    winshell.move_to_recycle_bin([str(d), str(other)])
    assert not d.exists()
    assert not other.exists()


def test_move_missing_path_raises(tmp_path):
    with pytest.raises(OSError):
        winshell.move_to_recycle_bin([str(tmp_path / "нет такого")])


def test_register_and_unregister_in_test_key(classes):
    assert not winshell.associations_registered(CMD, classes)
    winshell.register_associations(CMD, classes)
    assert _read(r"TorrentClient.torrent\shell\open\command") == CMD
    assert _read(r".torrent\OpenWithProgids", "TorrentClient.torrent") == ""
    assert _read("magnet", "URL Protocol") == ""
    assert _read(r"magnet\shell\open\command") == CMD
    assert winshell.associations_registered(CMD, classes)
    assert not winshell.associations_registered('"other.exe" "%1"', classes)

    winshell.unregister_associations(classes)
    assert not winshell.associations_registered(CMD, classes)
    assert not _exists("TorrentClient.torrent")
    assert not _exists("magnet")
    assert not _exists(".torrent")


def test_unregister_keeps_foreign_magnet_handler(classes):
    winshell.register_associations(CMD, classes)
    foreign = r'"C:\Other\app.exe" "%1"'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, classes + r"\magnet\shell\open\command",
                        0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, foreign)
    winshell.unregister_associations(classes)
    assert _read(r"magnet\shell\open\command") == foreign
    assert not _exists("TorrentClient.torrent")


def test_unregister_keeps_other_progids(classes):
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, classes + r"\.torrent\OpenWithProgids") as k:
        winreg.SetValueEx(k, "Other.torrent", 0, winreg.REG_SZ, "")
    winshell.register_associations(CMD, classes)
    winshell.unregister_associations(classes)
    assert _read(r".torrent\OpenWithProgids", "Other.torrent") == ""


def test_unregister_when_nothing_registered(classes):
    winshell.unregister_associations(classes)


def test_launch_command_source_and_frozen(monkeypatch):
    cmd = winshell.launch_command()
    assert cmd.endswith('-m torrentclient "%1"')
    assert cmd.startswith('"') and "pythonw.exe" in cmd.lower()
    monkeypatch.setattr("sys.frozen", True, raising=False)
    monkeypatch.setattr("sys.executable", r"C:\Prog Files\TC\TorrentClient.exe")
    assert winshell.launch_command() == r'"C:\Prog Files\TC\TorrentClient.exe" "%1"'


def test_recycle_flags_include_nuke_warning():
    assert winshell._RECYCLE_FLAGS & 0x4000  # FOF_WANTNUKEWARNING
    assert winshell._RECYCLE_FLAGS & 0x0040  # FOF_ALLOWUNDO
