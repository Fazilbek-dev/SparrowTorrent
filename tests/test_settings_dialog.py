from dataclasses import replace

import pytest
from PySide6.QtWidgets import QDialogButtonBox

from torrentclient.settings import Settings
from torrentclient.ui.settings_dialog import SettingsDialog


def _ok(dialog) -> bool:
    return dialog.buttons.button(QDialogButtonBox.StandardButton.Ok).isEnabled()


def test_settings_dialog_roundtrip(qtbot):
    s = Settings(upload_limit_kib=512, enable_lsd=True, encryption="require", listen_port=40000,
                 last_save_dir="D:/x")
    dialog = SettingsDialog(s)
    qtbot.addWidget(dialog)
    assert dialog.value() == s


def test_settings_dialog_roundtrip_without_chosen_port(qtbot):
    s = Settings()
    dialog = SettingsDialog(s)
    qtbot.addWidget(dialog)
    assert _ok(dialog)
    assert dialog.value() == s


def test_settings_dialog_edits_are_returned(qtbot):
    s = Settings(listen_port=40000)
    dialog = SettingsDialog(s)
    qtbot.addWidget(dialog)
    dialog.down_spin.setValue(300)
    dialog.port_edit.setText("51000")
    dialog.enc_combo.setCurrentIndex(1)
    dialog.tray_check.setChecked(False)
    dialog.dht_check.setChecked(False)
    dialog.max_total_spin.setValue(9)
    assert dialog.value() == replace(s, download_limit_kib=300, listen_port=51000,
                                     encryption="require", close_to_tray=False,
                                     enable_dht=False, max_active_total=9)


@pytest.mark.parametrize("text", ["80", "1023", "65536", "abc", "", "-5"])
def test_settings_dialog_rejects_bad_port(qtbot, text):
    dialog = SettingsDialog(Settings(listen_port=40000))
    qtbot.addWidget(dialog)
    assert _ok(dialog)
    dialog.port_edit.setText(text)
    assert not _ok(dialog)
    dialog.port_edit.setText("1024")
    assert _ok(dialog)
    dialog.port_edit.setText("65535")
    assert _ok(dialog)


def test_associations_button_registers_then_explains_then_opens_settings(qtbot):
    calls = []
    dialog = SettingsDialog(
        Settings(),
        register=lambda cmd: calls.append(("register", cmd)),
        open_default_apps=lambda: calls.append(("open",)),
        info=lambda text: calls.append(("info", text)),
        launch=lambda: "CMD",
        is_default=lambda cmd: calls.append(("is_default", cmd)) or False,
    )
    qtbot.addWidget(dialog)
    dialog.assoc_button.click()
    assert [c[0] for c in calls] == ["register", "is_default", "info", "open"]
    assert calls[0] == ("register", "CMD") and calls[1] == ("is_default", "CMD")
    assert "выберите TorrentClient" in calls[2][1]


def test_associations_button_does_not_open_settings_when_already_default(qtbot):
    calls = []
    dialog = SettingsDialog(
        Settings(),
        register=lambda cmd: calls.append(("register", cmd)),
        open_default_apps=lambda: calls.append(("open",)),
        info=lambda text: calls.append(("info", text)),
        launch=lambda: "CMD",
        is_default=lambda cmd: True,
    )
    qtbot.addWidget(dialog)
    dialog.assoc_button.click()
    assert [c[0] for c in calls] == ["register", "info"]
    assert "выберите" not in calls[1][1] and "TorrentClient" in calls[1][1]


def test_associations_button_reports_failure(qtbot):
    calls = []

    def boom(cmd):
        raise OSError("нет доступа")

    dialog = SettingsDialog(Settings(), register=boom,
                            open_default_apps=lambda: calls.append("open"),
                            info=lambda t: calls.append(t), launch=lambda: "CMD",
                            is_default=lambda cmd: False)
    qtbot.addWidget(dialog)
    dialog.assoc_button.click()
    assert "open" not in calls
    assert any("нет доступа" in str(c) for c in calls)


def test_update_check_unchecked_by_default(qtbot):
    dialog = SettingsDialog(Settings())
    qtbot.addWidget(dialog)
    assert dialog.update_check.text() == "Проверять обновления автоматически"
    assert not dialog.update_check.isChecked()


def test_update_check_is_returned_and_keeps_other_update_fields(qtbot):
    s = Settings(skipped_version="0.3.0", last_update_check=123)
    dialog = SettingsDialog(s)
    qtbot.addWidget(dialog)
    dialog.update_check.setChecked(True)
    result = dialog.value()
    assert result.auto_check_updates is True
    assert result.skipped_version == "0.3.0" and result.last_update_check == 123
