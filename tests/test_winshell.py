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


TEST_EXPLORER = TEST_ROOT + r"\CurrentVersion"


@pytest.fixture
def explorer():
    """An empty stand-in for HKCU\\...\\Windows\\CurrentVersion (Recycle Bin settings)."""
    _delete_tree(winreg.HKEY_CURRENT_USER, TEST_ROOT)
    try:
        yield TEST_EXPLORER
    finally:
        _delete_tree(winreg.HKEY_CURRENT_USER, TEST_ROOT)


def _set_dword(sub, name, value):
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, sub, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, name, 0, winreg.REG_DWORD, value)


@pytest.fixture
def recycle_dir(tmp_path):
    """tmp_path, if its drive really recycles (on some machines «delete immediately» is set)."""
    if not winshell.has_recycle_bin(str(tmp_path)):
        pytest.skip("Корзина на диске временных файлов отключена (удалять сразу)")
    return tmp_path


def test_recycle_bin_on_local_tmp(tmp_path, explorer):
    assert winshell.has_recycle_bin(str(tmp_path), explorer) is True


def test_no_recycle_bin_when_volume_deletes_immediately(tmp_path, explorer):
    guid = winshell._volume_guid(winshell._volume_root(str(tmp_path)))
    assert guid is not None and guid.startswith("{") and guid.endswith("}")
    volume = explorer + r"\Explorer\BitBucket\Volume" + "\\" + guid
    _set_dword(volume, "NukeOnDelete", 0)
    assert winshell.has_recycle_bin(str(tmp_path), explorer) is True
    _set_dword(volume, "NukeOnDelete", 1)
    assert winshell.has_recycle_bin(str(tmp_path), explorer) is False


def test_no_recycle_bin_when_policy_forbids_it(tmp_path, explorer):
    _set_dword(explorer + r"\Policies\Explorer", "NoRecycleFiles", 1)
    assert winshell.has_recycle_bin(str(tmp_path), explorer) is False


def test_move_refuses_drive_without_recycle_bin(tmp_path, monkeypatch):
    f = tmp_path / "файл.bin"
    f.write_bytes(b"x")
    monkeypatch.setattr(winshell, "has_recycle_bin", lambda p: False)
    with pytest.raises(OSError):
        winshell.move_to_recycle_bin([str(f)])
    assert f.exists()


def test_unc_path_has_no_recycle_bin():
    assert winshell.has_recycle_bin(r"\\server\share\dir") is False


def test_move_cyrillic_folder_to_recycle_bin(recycle_dir):
    tmp_path = recycle_dir
    d = tmp_path / "Сериал S01"
    d.mkdir()
    (d / "серия 1.txt").write_text("x")
    other = tmp_path / "Ещё один файл.txt"
    other.write_text("y")
    winshell.move_to_recycle_bin([str(d), str(other)])
    assert not d.exists()
    assert not other.exists()


def test_move_busy_file_raises_permission_error_and_keeps_it(recycle_dir):
    d = recycle_dir / "занято"
    d.mkdir()
    f = d / "открыт.bin"
    f.write_bytes(b"x")
    with open(f, "rb"):  # Python opens without FILE_SHARE_DELETE: a sharing violation
        # A folder holding a busy file and the busy file itself fail with different codes.
        for target in (d, f):
            with pytest.raises(PermissionError):
                winshell.move_to_recycle_bin([str(target)])
    assert f.exists()


def test_move_missing_path_raises(tmp_path):
    with pytest.raises(OSError):
        winshell.move_to_recycle_bin([str(tmp_path / "нет такого")])


def test_register_and_unregister_in_test_key(classes):
    assert not winshell.associations_registered(CMD, classes)
    winshell.register_associations(CMD, classes)
    assert _read(r"TorrentClient.torrent\shell\open\command") == CMD
    assert _read("TorrentClient.torrent") == "Торрент-файл (Sparrow Torrent)"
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


def test_register_makes_torrent_default_when_nobody_is(classes):
    winshell.register_associations(CMD, classes)
    assert _read(".torrent") == "TorrentClient.torrent"
    winshell.register_associations(CMD, classes)  # again: still ours
    assert _read(".torrent") == "TorrentClient.torrent"
    winshell.unregister_associations(classes)
    assert not _exists(".torrent")


def test_register_makes_torrent_default_over_empty_value(classes):
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, classes + r"\.torrent") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "")
    winshell.register_associations(CMD, classes)
    assert _read(".torrent") == "TorrentClient.torrent"


def test_register_and_unregister_keep_foreign_torrent_default(classes):
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, classes + r"\.torrent") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "qBittorrent.File.Torrent")
    winshell.register_associations(CMD, classes)
    assert _read(".torrent") == "qBittorrent.File.Torrent"
    assert _read(r".torrent\OpenWithProgids", "TorrentClient.torrent") == ""
    winshell.unregister_associations(classes)
    assert _read(".torrent") == "qBittorrent.File.Torrent"
    assert not _exists(r".torrent\OpenWithProgids")


def test_is_default_torrent_handler_compares_effective_command(monkeypatch):
    monkeypatch.setattr(winshell, "_assoc_command", lambda ext: CMD.upper())
    assert winshell.is_default_torrent_handler(CMD)
    monkeypatch.setattr(winshell, "_assoc_command", lambda ext: '"C:\\Other\\app.exe" "%1"')
    assert not winshell.is_default_torrent_handler(CMD)
    monkeypatch.setattr(winshell, "_assoc_command", lambda ext: None)
    assert not winshell.is_default_torrent_handler(CMD)


def test_assoc_command_reads_the_real_association():
    # Read-only. An unknown extension gives None or Windows' «Open with» dialog, never ours.
    assert winshell._assoc_command(".txt")  # Windows always has some .txt handler
    unknown = winshell._assoc_command(".no-such-extension-tc")
    assert unknown is None or "openwith" in unknown.lower()
    assert not winshell.is_default_torrent_handler(CMD)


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


def test_is_network_path(tmp_path):
    assert winshell.is_network_path("\\\\server\\share\\Загрузки")
    assert winshell.is_network_path("//server/share")
    assert not winshell.is_network_path(str(tmp_path))
    assert not winshell.is_network_path("")
    assert not winshell.is_network_path("относительная")


# --- Самовосстановление ассоциаций после переименования exe (0.4.1) ---

NEW_CMD = r'"C:\Apps\Sparrow Torrent\SparrowTorrent.exe" "%1"'
OLD_CMD = r'"C:\Apps\TorrentClient\TorrentClient.exe" "%1"'  # файла нет


def _write(sub, value, name=""):
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, TEST_CLASSES + "\\" + sub, 0,
                            winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, name, 0, winreg.REG_SZ, value)


def test_command_exe_parses_quoted_and_bare():
    assert winshell.command_exe(OLD_CMD) == r"C:\Apps\TorrentClient\TorrentClient.exe"
    assert winshell.command_exe(r'"C:\Apps\Торрент\x.exe"') == r"C:\Apps\Торрент\x.exe"
    assert winshell.command_exe(r'C:\Apps\x.exe "%1"') == r"C:\Apps\x.exe"
    assert winshell.command_exe("") is None
    assert winshell.command_exe('"unclosed') is None


def test_registered_command(classes):
    assert winshell.registered_command(classes) is None
    winshell.register_associations(OLD_CMD, classes)
    assert winshell.registered_command(classes) == OLD_CMD


def test_repair_moves_old_exe_to_new_command(classes):
    winshell.register_associations(OLD_CMD, classes)
    assert winshell.repair_associations(NEW_CMD, classes) is True
    assert _read(r"TorrentClient.torrent\shell\open\command") == NEW_CMD
    assert _read(r"magnet\shell\open\command") == NEW_CMD
    assert winshell.associations_registered(NEW_CMD, classes)


def test_repair_existing_old_name_is_still_repaired(classes, tmp_path):
    old = tmp_path / "TORRENTCLIENT.EXE"  # регистр не важен
    old.write_bytes(b"")
    winshell.register_associations(f'"{old}" "%1"', classes)
    assert winshell.repair_associations(NEW_CMD, classes) is True
    assert _read(r"TorrentClient.torrent\shell\open\command") == NEW_CMD


def test_repair_keeps_existing_other_exe(classes, tmp_path):
    other = tmp_path / "other.exe"
    other.write_bytes(b"")
    cmd = f'"{other}" "%1"'
    winshell.register_associations(cmd, classes)
    assert winshell.repair_associations(NEW_CMD, classes) is False
    assert _read(r"TorrentClient.torrent\shell\open\command") == cmd
    assert _read(r"magnet\shell\open\command") == cmd


def test_repair_does_nothing_when_not_registered(classes):
    assert winshell.repair_associations(NEW_CMD, classes) is False
    assert not _exists("TorrentClient.torrent")
    assert not _exists("magnet")
    assert not _exists(".torrent")


def test_repair_already_ours_is_noop(classes):
    winshell.register_associations(NEW_CMD, classes)
    assert winshell.repair_associations(NEW_CMD, classes) is False


def test_repair_keeps_foreign_magnet_and_torrent_default(classes):
    winshell.register_associations(OLD_CMD, classes)
    foreign = r'"C:\Other\app.exe" "%1"'
    _write(r"magnet\shell\open\command", foreign)
    _write(".torrent", "Other.torrent")
    assert winshell.repair_associations(NEW_CMD, classes) is True
    assert _read(r"TorrentClient.torrent\shell\open\command") == NEW_CMD
    assert _read(r"magnet\shell\open\command") == foreign
    assert _read(".torrent") == "Other.torrent"
