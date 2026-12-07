from torrentclient import disk
from torrentclient.ui.formatting import NBSP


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


GB = 1024 ** 3


class _Usage:
    def __init__(self, free):
        self.total, self.used, self.free = 2 * free, free, free


def _missing_drive() -> str:
    import os
    import string
    for letter in reversed(string.ascii_uppercase):
        if not os.path.exists(f"{letter}:\\"):
            return f"{letter}:\\Загрузки"
    raise AssertionError("все буквы дисков заняты")


def test_space_hint_enough(monkeypatch, tmp_path):
    monkeypatch.setattr(disk.shutil, "disk_usage", lambda p: _Usage(412 * GB))
    label = disk.drive_label(str(tmp_path))
    assert disk.space_hint(str(tmp_path / "нет"), 5 * GB) == (
        f"Свободно на {label} 412{NBSP}ГБ — хватит", True)
    # Ровно столько, сколько свободно, — хватает.
    assert disk.space_hint(str(tmp_path), 412 * GB)[1] is True


def test_space_hint_not_enough(monkeypatch, tmp_path):
    monkeypatch.setattr(disk.shutil, "disk_usage", lambda p: _Usage(2 * GB))
    needed = 2 * GB + int(3.2 * GB)
    assert disk.space_hint(str(tmp_path), needed) == (
        f"Не хватит места: нужно ещё 3,2{NBSP}ГБ", False)


def test_space_hint_unknown(tmp_path):
    assert disk.space_hint(_missing_drive(), GB) == ("", True)
    assert disk.space_hint("относительная\\папка", GB) == ("", True)
    assert disk.space_hint("", GB) == ("", True)


def test_hint_for_free_uses_known_space(monkeypatch):
    def no_disk(path):
        raise AssertionError("к диску обращаться не нужно")

    monkeypatch.setattr(disk.shutil, "disk_usage", no_disk)
    assert disk.hint_for_free(412 * GB, "D:\Загрузки", GB) == (
        f"Свободно на D: 412{NBSP}ГБ — хватит", True)
    assert disk.hint_for_free(GB, "D:\Загрузки", 2 * GB) == (
        f"Не хватит места: нужно ещё 1,0{NBSP}ГБ", False)
    assert disk.hint_for_free(None, "D:\Загрузки", GB) == ("", True)
