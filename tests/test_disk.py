from torrentclient import disk


def test_free_space_uses_nearest_existing_folder(tmp_path):
    free = disk.free_space(str(tmp_path / "нет" / "такой" / "папки"))
    assert isinstance(free, int) and free > 0
    # Тот же диск: величина та же с точностью до того, что успело измениться между вызовами.
    assert abs(free - disk.free_space(str(tmp_path))) < 1 << 26


def test_free_space_unknown(monkeypatch, tmp_path):
    assert disk.free_space("") is None
    assert disk.free_space("относительная\\папка") is None

    def broken(path):
        raise OSError("нет диска")

    monkeypatch.setattr(disk.shutil, "disk_usage", broken)
    assert disk.free_space(str(tmp_path)) is None


def test_drive_label():
    assert disk.drive_label("D:\\Загрузки") == "D:"
    assert disk.drive_label("c:/x") == "C:"
    assert disk.drive_label("\\\\server\\share\\x") == "диске"
    assert disk.drive_label("") == "диске"
