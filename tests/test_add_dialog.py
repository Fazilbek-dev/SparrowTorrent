from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialogButtonBox

from torrentclient.args import AddRequest
from torrentclient.engine import read_torrent_files
from torrentclient.ui.add_dialog import AddTorrentDialog

FILES = [("Сериал S01/серия 1.bin", 300 * 1024), ("Сериал S01/серия 2.bin", 200 * 1024)]


def _ok(dlg):
    return dlg.buttons.button(QDialogButtonBox.StandardButton.Ok)


def test_read_torrent_files_lists_real_files_in_wanted_order(payload):
    files = read_torrent_files(payload.torrent)
    assert [(Path(p).parts, size) for p, size in files] == [
        (("Сериал S01", "серия 1.bin"), 300 * 1024),
        (("Сериал S01", "серия 2.bin"), 200 * 1024),
    ]


def test_read_torrent_files_invalid_raises_runtime_error(tmp_path):
    bad = tmp_path / "bad.torrent"
    bad.write_bytes(b"not a torrent")
    with pytest.raises(RuntimeError):
        read_torrent_files(str(bad))


def test_add_dialog_for_file_returns_selection(qtbot, tmp_path):
    dlg = AddTorrentDialog(AddRequest("file", str(tmp_path / "x.torrent")), str(tmp_path), FILES)
    qtbot.addWidget(dlg)
    items = dlg.file_items()
    assert [i.text(0) for i in items] == ["серия 1.bin", "серия 2.bin"]
    assert all(i.checkState(0) == Qt.CheckState.Checked for i in items)
    assert dlg.start_check.isChecked()

    items[1].setCheckState(0, Qt.CheckState.Unchecked)
    assert dlg.result_values() == (str(tmp_path), True, [True, False])


def test_add_dialog_for_magnet_has_no_file_tree(qtbot, tmp_path):
    uri = "magnet:?xt=urn:btih:" + "ab" * 20
    dlg = AddTorrentDialog(AddRequest("magnet", uri), str(tmp_path), None)
    qtbot.addWidget(dlg)
    assert dlg.files_tree is None
    assert dlg.file_items() == []
    dlg.start_check.setChecked(False)
    assert dlg.result_values() == (str(tmp_path), False, None)


def test_add_dialog_ok_needs_absolute_folder_and_a_file(qtbot, tmp_path):
    dlg = AddTorrentDialog(AddRequest("file", str(tmp_path / "x.torrent")), str(tmp_path), FILES)
    qtbot.addWidget(dlg)
    assert _ok(dlg).isEnabled()

    dlg.dir_edit.setText("")
    assert not _ok(dlg).isEnabled()
    dlg.dir_edit.setText("relative\\dir")
    assert not _ok(dlg).isEnabled()
    dlg.dir_edit.setText(str(tmp_path))
    assert _ok(dlg).isEnabled()

    # Unchecking the folder unchecks both files: nothing left to download.
    folder = dlg.files_tree.topLevelItem(0)
    folder.setCheckState(0, Qt.CheckState.Unchecked)
    assert [i.checkState(0) for i in dlg.file_items()] == [Qt.CheckState.Unchecked] * 2
    assert not _ok(dlg).isEnabled()
