"""Окно «Настройки»: разделы слева, лимиты в МБ/с, вид с предпросмотром, порт и ассоциации."""
from dataclasses import replace

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QAbstractButton, QDialog, QLabel

from torrentclient import APP_NAME, i18n
from torrentclient.settings import Settings
from torrentclient.ui.formatting import NBSP
from torrentclient.ui.settings_dialog import SettingsDialog
from torrentclient.ui.wording import (
    accent_labels,
    expert_texts,
    forbidden_words,
    settings_sections,
    text_size_labels,
    theme_labels,
)


def _ok(dialog) -> bool:
    return dialog.save_button.isEnabled()


def _dialog(qtbot, s: Settings | None = None, **kw) -> SettingsDialog:
    dialog = SettingsDialog(s or Settings(), **kw)
    qtbot.addWidget(dialog)
    return dialog


# --- разделы ---

def test_four_sections_in_order(qtbot):
    dialog = _dialog(qtbot)
    names = [dialog.nav.item(i).text() for i in range(dialog.nav.count())]
    assert names == ["Основные", "Скорость", "Внешний вид", "Для опытных", "Категории"]
    assert names == list(settings_sections())
    assert dialog.pages.count() == 5
    assert dialog.nav.currentRow() == 0 and dialog.pages.currentIndex() == 0


@pytest.mark.parametrize("large_text", [False, True])
@pytest.mark.parametrize("code", i18n.LANGUAGES)
def test_section_names_fit_without_ellipsis(code, large_text, qtbot, clean_app):
    """Названия разделов слева видны целиком на каждом языке (колонка узкая, как в макете)."""
    from torrentclient.ui.theme import ThemeManager

    settings = Settings(language=code, large_text=large_text)
    i18n.set_language(code)
    try:
        ThemeManager(clean_app).apply(settings)
        dialog = _dialog(qtbot, settings)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        dialog.show()
        nav = dialog.nav
        # Пункт шире колонки — Qt обрезает его многоточием («Для досвідче…»).
        wide = [nav.item(row).text() for row in range(nav.count())
                if nav.visualItemRect(nav.item(row)).width() > nav.viewport().width()]
        assert wide == []
    finally:
        i18n.set_language("ru")


def test_clicking_section_switches_page(qtbot):
    dialog = _dialog(qtbot)
    dialog.show()
    for row in (2, 3, 1, 0):
        rect = dialog.nav.visualItemRect(dialog.nav.item(row))
        qtbot.mouseClick(dialog.nav.viewport(), Qt.MouseButton.LeftButton, pos=rect.center())
        assert dialog.pages.currentIndex() == row


def test_window_title_and_texts_have_no_jargon_outside_expert_section(qtbot):
    dialog = _dialog(qtbot)
    assert dialog.windowTitle() == "Настройки"
    for index in range(3):  # всё, кроме «Для опытных»
        page = dialog.pages.widget(index)
        for w in page.findChildren(QLabel) + page.findChildren(QAbstractButton):
            assert forbidden_words(w.text()) == [], w.text()
            assert forbidden_words(w.toolTip()) == [], w.toolTip()


# --- значения ---

def test_settings_dialog_roundtrip(qtbot):
    s = Settings(upload_limit_kib=512, enable_lsd=True, encryption="require", listen_port=40000,
                 last_save_dir="D:/x", theme="light", accent="purple", large_text=True,
                 create_subfolder=False, sort_mode="size", window_geometry="AAAA")
    dialog = _dialog(qtbot, s)
    assert dialog.value() == s


def test_settings_dialog_roundtrip_without_chosen_port(qtbot):
    s = Settings()
    dialog = _dialog(qtbot, s)
    assert _ok(dialog)
    assert dialog.value() == s


def test_untouched_odd_limit_is_kept_exactly(qtbot):
    """300 КиБ/с в поле видно как 0,3 МБ/с, но если поле не трогали, лимит остаётся 300."""
    s = Settings(download_limit_kib=300, upload_limit_kib=50)
    dialog = _dialog(qtbot, s)
    assert dialog.down_check.isChecked() and dialog.up_check.isChecked()
    assert dialog.value() == s


def test_settings_dialog_edits_are_returned(qtbot):
    s = Settings(listen_port=40000)
    dialog = _dialog(qtbot, s)
    dialog.down_check.setChecked(True)
    dialog.down_spin.setValue(2.5)
    dialog.port_edit.setText("51000")
    dialog.enc_combo.setCurrentIndex(1)
    dialog.tray_check.setChecked(False)
    dialog.dht_check.setChecked(False)
    dialog.lsd_check.setChecked(True)
    dialog.upnp_check.setChecked(False)
    dialog.subfolder_check.setChecked(False)
    dialog.max_dl_spin.setValue(4)
    dialog.max_seed_spin.setValue(2)
    dialog.max_total_spin.setValue(9)
    dialog.dir_edit.setText(r"D:\Загрузки")
    dialog.theme_tiles["system"].click()
    dialog.accent_swatches["orange"].click()
    dialog.large_button.click()
    assert dialog.value() == replace(
        s, download_limit_kib=2560, listen_port=51000, encryption="require",
        close_to_tray=False, enable_dht=False, enable_lsd=True, enable_upnp=False,
        create_subfolder=False, max_active_downloads=4, max_active_seeds=2,
        max_active_total=9, download_dir=r"D:\Загрузки", theme="system", accent="orange",
        large_text=True)


def test_limit_in_megabytes(qtbot):
    dialog = _dialog(qtbot)
    assert not dialog.down_check.isChecked() and not dialog.down_spin.isEnabled()
    dialog.down_check.setChecked(True)
    assert dialog.down_spin.isEnabled()
    dialog.down_spin.setValue(2.5)
    assert dialog.value().download_limit_kib == 2560
    assert dialog.down_spin.singleStep() == 0.5
    assert dialog.down_spin.text() == f"2,5{NBSP}МБ/с"
    dialog.up_check.setChecked(True)
    dialog.up_spin.setValue(1)
    assert dialog.value().upload_limit_kib == 1024


def test_unchecked_limit_is_zero(qtbot):
    dialog = _dialog(qtbot, Settings(download_limit_kib=2048, upload_limit_kib=1024))
    assert dialog.down_spin.value() == 2.0 and dialog.up_spin.value() == 1.0
    dialog.down_check.setChecked(False)
    assert dialog.value().download_limit_kib == 0
    assert dialog.value().upload_limit_kib == 1024
    assert dialog.down_hint.text() == "без ограничения"


def test_limit_hint_in_megabits(qtbot):
    dialog = _dialog(qtbot)
    dialog.down_check.setChecked(True)
    dialog.down_spin.setValue(4)
    # 4 МБ/с = 4·1024·1024 байт/с ≈ 33,6 Мбит/с.
    assert dialog.down_hint.text() == f"≈{NBSP}34{NBSP}Мбит/с"
    dialog.down_spin.setValue(0.5)
    assert dialog.down_hint.text() == f"≈{NBSP}4,2{NBSP}Мбит/с"


def test_count_labels(qtbot):
    dialog = _dialog(qtbot)
    texts = [label.text() for label in dialog.pages.widget(1).findChildren(QLabel)]
    for text in ("Одновременно качать", "Одновременно раздавать", "Всего активных"):
        assert text in texts


def test_general_section_controls(qtbot):
    s = Settings(create_subfolder=True, close_to_tray=False, auto_check_updates=True)
    dialog = _dialog(qtbot, s)
    assert dialog.subfolder_check.text() == "Складывать каждый торрент в отдельную папку"
    assert dialog.subfolder_check.isChecked()
    assert dialog.tray_check.text() == "Крестик сворачивает в трей"
    assert not dialog.tray_check.isChecked()
    assert dialog.assoc_button.text() == "Открывать файлы .torrent и magnet-ссылки этой программой"
    assert dialog.update_check.isChecked()
    general = dialog.pages.widget(0)
    for w in (dialog.dir_edit, dialog.subfolder_check, dialog.tray_check, dialog.assoc_button,
              dialog.update_check):
        assert general.isAncestorOf(w)


def test_expert_section_has_one_line_explanations(qtbot):
    dialog = _dialog(qtbot)
    advanced = dialog.pages.widget(3)
    for w in (dialog.port_edit, dialog.enc_combo, dialog.dht_check, dialog.lsd_check,
              dialog.upnp_check):
        assert advanced.isAncestorOf(w)
    hints = dialog.expert_hints
    assert hints["port"].text() == "0 — выбрать автоматически"
    assert hints["dht"].text() == "Поиск участников без трекера"
    assert hints["lsd"].text() == "Поиск участников в домашней сети"
    assert hints["upnp"].text() == "Автоматически открыть порт на роутере"
    assert hints["encryption"].text()
    assert "\n" not in "".join(h.text() for h in hints.values())
    # Слова «DHT» и «трекер» — только здесь, и они в списке «для опытных».
    assert dialog.dht_check.text() in expert_texts()
    assert hints["dht"].text() in expert_texts()


# --- порт ---

@pytest.mark.parametrize("text", ["80", "1023", "65536", "abc", "", "-5"])
def test_settings_dialog_rejects_bad_port(qtbot, text):
    dialog = _dialog(qtbot, Settings(listen_port=40000))
    assert _ok(dialog)
    dialog.port_edit.setText(text)
    assert not _ok(dialog)
    assert not dialog.port_error.isHidden()
    dialog.port_edit.setText("1024")
    assert _ok(dialog)
    dialog.port_edit.setText("65535")
    assert _ok(dialog)


def test_port_zero_means_automatic(qtbot):
    dialog = _dialog(qtbot, Settings(listen_port=40000))
    dialog.port_edit.setText("0")
    assert _ok(dialog)
    assert dialog.value().listen_port == 0


# --- внешний вид: предпросмотр ---

def test_appearance_controls_show_current_settings(qtbot):
    dialog = _dialog(qtbot, Settings(theme="light", accent="pink", large_text=True))
    assert [k for k, t in dialog.theme_tiles.items() if t.isChecked()] == ["light"]
    assert [k for k, b in dialog.accent_swatches.items() if b.isChecked()] == ["pink"]
    assert dialog.large_button.isChecked() and not dialog.normal_button.isChecked()


def test_appearance_labels(qtbot):
    dialog = _dialog(qtbot)
    assert theme_labels() == {"dark": "Тёмная", "light": "Светлая", "system": "Как в Windows"}
    assert accent_labels() == {"teal": "Бирюзовый", "blue": "Синий", "purple": "Фиолетовый",
                            "orange": "Оранжевый", "pink": "Розовый"}
    assert text_size_labels() == ("Обычный", "Крупный")
    assert list(dialog.theme_tiles) == ["dark", "light", "system"]
    assert [t.text() for t in dialog.theme_tiles.values()] == list(theme_labels().values())
    assert list(dialog.accent_swatches) == ["teal", "blue", "purple", "orange", "pink"]
    assert [b.toolTip() for b in dialog.accent_swatches.values()] == list(accent_labels().values())
    assert (dialog.normal_button.text(), dialog.large_button.text()) == text_size_labels()


def test_clicking_light_tile_previews_and_cancel_restores(qtbot):
    s = Settings(theme="dark", accent="teal", download_limit_kib=100)
    calls = []
    dialog = _dialog(qtbot, s, preview=calls.append)
    dialog.show()
    tile = dialog.theme_tiles["light"]
    qtbot.mouseClick(tile, Qt.MouseButton.LeftButton, pos=tile.rect().center())
    assert len(calls) == 1 and calls[0].theme == "light"
    assert calls[0] == replace(s, theme="light")
    dialog.cancel_button.click()
    assert calls[-1] == s
    assert len(calls) == 2


def test_accent_and_text_size_preview_immediately(qtbot):
    calls = []
    dialog = _dialog(qtbot, preview=calls.append)
    dialog.accent_swatches["blue"].click()
    assert calls[-1].accent == "blue"
    dialog.large_button.click()
    assert calls[-1].large_text is True and calls[-1].accent == "blue"
    # Повторный щелчок по уже выбранному ничего не меняет и не применяется заново.
    dialog.large_button.click()
    assert len(calls) == 2


def test_footer_cancel_then_primary_save(qtbot):
    """Как во всём приложении (макет): слева «Отмена», справа главная кнопка «Сохранить»."""
    dialog = _dialog(qtbot)
    dialog.show()
    assert dialog.cancel_button.text() == "Отмена"
    assert dialog.save_button.text() == "Сохранить"
    assert dialog.save_button.property("primary") is True
    assert not dialog.cancel_button.property("primary")
    assert dialog.cancel_button.x() < dialog.save_button.x()
    assert dialog.cancel_button.parent() is dialog.save_button.parent()
    assert dialog.save_button.isDefault()


def test_enter_saves_and_escape_cancels(qtbot):
    dialog = _dialog(qtbot)
    dialog.show()
    dialog.port_edit.setFocus()
    qtbot.keyClick(dialog.port_edit, Qt.Key.Key_Return)
    assert dialog.result() == QDialog.DialogCode.Accepted
    other = _dialog(qtbot)
    other.show()
    qtbot.keyClick(other, Qt.Key.Key_Escape)
    assert other.result() == QDialog.DialogCode.Rejected and not other.isVisible()


def test_enter_does_not_save_bad_port(qtbot):
    dialog = _dialog(qtbot, Settings(listen_port=40000))
    dialog.show()
    dialog.port_edit.setText("80")
    dialog.port_edit.setFocus()
    qtbot.keyClick(dialog.port_edit, Qt.Key.Key_Return)
    assert dialog.isVisible()


@pytest.mark.parametrize("how", ["escape", "close"])
def test_escape_and_close_restore_appearance(qtbot, how):
    s = Settings(theme="dark")
    calls = []
    dialog = _dialog(qtbot, s, preview=calls.append)
    dialog.show()
    dialog.theme_tiles["light"].click()
    assert calls[-1].theme == "light"
    if how == "escape":
        qtbot.keyClick(dialog, Qt.Key.Key_Escape)
    else:
        dialog.close()
    assert not dialog.isVisible()
    assert calls[-1] == s and len(calls) == 2


def test_cancel_without_changes_does_not_preview(qtbot):
    calls = []
    dialog = _dialog(qtbot, preview=calls.append)
    dialog.reject()
    assert calls == []


def test_ok_keeps_preview(qtbot):
    calls = []
    dialog = _dialog(qtbot, preview=calls.append)
    dialog.theme_tiles["light"].click()
    dialog.accept()
    assert [c.theme for c in calls] == ["light"]
    assert dialog.value().theme == "light"


# --- ассоциации ---

def test_associations_button_registers_then_explains_then_opens_settings(qtbot):
    calls = []
    dialog = _dialog(
        qtbot,
        register=lambda cmd: calls.append(("register", cmd)),
        open_default_apps=lambda: calls.append(("open",)),
        info=lambda text: calls.append(("info", text)),
        launch=lambda: "CMD",
        is_default=lambda cmd: calls.append(("is_default", cmd)) or False,
    )
    dialog.assoc_button.click()
    assert [c[0] for c in calls] == ["register", "is_default", "info", "open"]
    assert calls[0] == ("register", "CMD") and calls[1] == ("is_default", "CMD")
    assert f"выберите «{APP_NAME}»." in calls[2][1]
    assert APP_NAME == "Sparrow Torrent"


def test_associations_button_does_not_open_settings_when_already_default(qtbot):
    calls = []
    dialog = _dialog(
        qtbot,
        register=lambda cmd: calls.append(("register", cmd)),
        open_default_apps=lambda: calls.append(("open",)),
        info=lambda text: calls.append(("info", text)),
        launch=lambda: "CMD",
        is_default=lambda cmd: True,
    )
    dialog.assoc_button.click()
    assert [c[0] for c in calls] == ["register", "info"]
    assert "выберите" not in calls[1][1] and "«Sparrow Torrent»" in calls[1][1]
    assert "TorrentClient" not in calls[1][1]


def test_associations_button_reports_failure(qtbot):
    calls = []

    def boom(cmd):
        raise OSError("нет доступа")

    dialog = _dialog(qtbot, register=boom, open_default_apps=lambda: calls.append("open"),
                     info=lambda t: calls.append(t), launch=lambda: "CMD",
                     is_default=lambda cmd: False)
    dialog.assoc_button.click()
    assert "open" not in calls
    assert any("нет доступа" in str(c) for c in calls)


# --- обновления ---

def test_update_check_unchecked_by_default(qtbot):
    dialog = _dialog(qtbot)
    assert dialog.update_check.text() == "Проверять обновления автоматически"
    assert not dialog.update_check.isChecked()


def test_update_check_is_returned_and_keeps_other_update_fields(qtbot):
    s = Settings(skipped_version="0.3.0", last_update_check=123)
    dialog = _dialog(qtbot, s)
    dialog.update_check.setChecked(True)
    result = dialog.value()
    assert result.auto_check_updates is True
    assert result.skipped_version == "0.3.0" and result.last_update_check == 123


# --- язык ---

def test_language_list_on_appearance_page(qtbot, monkeypatch):
    from torrentclient import i18n
    monkeypatch.setattr(i18n, "system_ui_languages", lambda: ["en-US", "ru-RU"])
    dialog = _dialog(qtbot, Settings(language="system"))
    combo = dialog.language_combo
    assert dialog.pages.widget(2).isAncestorOf(combo)  # «Внешний вид»
    items = [combo.itemText(i) for i in range(combo.count())]
    codes = [combo.itemData(i) for i in range(combo.count())]
    assert combo.count() == 12
    assert codes == ["system", *i18n.LANGUAGES]
    # «Как в Windows — English»: что выбрано сейчас, на своём языке (без вложенных скобок).
    assert items[0] == "Как в Windows — English"
    assert items[1:] == ["Русский", "English", "Español", "Português (Brasil)", "Français",
                         "Deutsch", "Türkçe", "Українська", "O‘zbekcha", "简体中文", "日本語"]
    assert combo.currentData() == "system"
    assert dialog.value().language == "system"


def test_language_choice_is_returned(qtbot):
    dialog = _dialog(qtbot, Settings(language="ru"))
    combo = dialog.language_combo
    assert combo.currentData() == "ru"
    combo.setCurrentIndex(combo.findData("en"))
    assert dialog.value().language == "en"
    combo.setCurrentIndex(combo.findData("uz"))  # словаря ещё нет — выбрать всё равно можно
    assert dialog.value().language == "uz"


def test_language_list_is_above_themes(qtbot):
    dialog = _dialog(qtbot)
    dialog.show()
    dialog.nav.setCurrentRow(2)
    tile = dialog.theme_tiles["dark"]
    combo = dialog.language_combo
    page = dialog.pages.widget(2)
    top = combo.mapTo(page, combo.rect().topLeft()).y()
    assert top < tile.mapTo(page, tile.rect().topLeft()).y()


def test_language_label_points_to_list(qtbot):
    dialog = _dialog(qtbot)
    labels = [w for w in dialog.pages.widget(2).findChildren(QLabel)
              if w.buddy() is dialog.language_combo]
    assert [w.text() for w in labels] == ["Язык"]


# --- поле лимита: разделитель языка ---

@pytest.mark.parametrize("code", i18n.LANGUAGES)
def test_limit_spin_uses_language_decimal_point(qtbot, code):
    from torrentclient.ui.settings_dialog import _limit_spin
    i18n.set_language(code)
    try:
        spin = _limit_spin()
        qtbot.addWidget(spin)
        dec = i18n.numbers()["decimal"]
        assert spin.locale().decimalPoint() == dec
        spin.setValue(2.5)
        assert f"2{dec}5" in spin.text()
    finally:
        i18n.set_language("ru")


def test_limit_spin_english_accepts_dot(qtbot):
    from PySide6.QtGui import QValidator
    from torrentclient.ui.settings_dialog import _limit_spin
    i18n.set_language("en")
    try:
        spin = _limit_spin()
        qtbot.addWidget(spin)
        text = "2.5" + spin.suffix()
        assert spin.validate(text, 0)[0] == QValidator.State.Acceptable
        assert spin.valueFromText(text) == 2.5
        spin.lineEdit().setText(text)
        spin.interpretText()
        assert spin.value() == 2.5
    finally:
        i18n.set_language("ru")


def test_limit_spin_russian_accepts_comma(qtbot):
    from PySide6.QtGui import QValidator
    from torrentclient.ui.settings_dialog import _limit_spin
    spin = _limit_spin()
    qtbot.addWidget(spin)
    text = "2,5" + spin.suffix()
    assert spin.validate(text, 0)[0] == QValidator.State.Acceptable
    assert spin.valueFromText(text) == 2.5


# --- «Скрыть мой адрес» (0.5.1) ---

from torrentclient import secret  # noqa: E402
from torrentclient.netif import Adapter  # noqa: E402
from torrentclient.proxy_check import ProxyCheck  # noqa: E402

ADAPTERS = [Adapter("{eth}", "Ethernet", True, ("192.168.1.2",)),
            Adapter("{vpn}", "WireGuard: Home", True, ("10.8.0.2",))]


def _hide_dialog(qtbot, s=None, adapters=ADAPTERS, check=None):
    return _dialog(qtbot, s, list_adapters=lambda: adapters,
                   check_proxy=check or (lambda *a, **k: ProxyCheck("ok")))


def test_mode_switch_shows_fields(qtbot):
    d = _hide_dialog(qtbot)
    assert d.hide_off.isChecked()
    assert d.vpn_box.isHidden() and d.proxy_box.isHidden()
    d.hide_vpn.setChecked(True)
    assert not d.vpn_box.isHidden() and d.proxy_box.isHidden()
    d.hide_proxy.setChecked(True)
    assert d.vpn_box.isHidden() and not d.proxy_box.isHidden()


def test_vpn_choice_is_returned_with_name(qtbot):
    d = _hide_dialog(qtbot)
    d.hide_vpn.setChecked(True)
    d.vpn_combo.setCurrentIndex(d.vpn_combo.findData("{vpn}"))
    s = d.value()
    assert (s.hide_mode, s.vpn_adapter, s.vpn_adapter_name) == ("vpn", "{vpn}", "WireGuard: Home")


def test_missing_chosen_adapter_is_listed(qtbot):
    s = Settings(hide_mode="vpn", vpn_adapter="{gone}", vpn_adapter_name="OpenVPN")
    d = _hide_dialog(qtbot, s)
    i = d.vpn_combo.findData("{gone}")
    assert i >= 0 and "OpenVPN" in d.vpn_combo.itemText(i)
    assert d.vpn_combo.currentIndex() == i
    assert d.value().vpn_adapter == "{gone}"


def test_vpn_without_connection_cannot_be_saved(qtbot):
    d = _hide_dialog(qtbot, adapters=[])
    d.hide_vpn.setChecked(True)
    assert not _ok(d)
    d.hide_off.setChecked(True)
    assert _ok(d)


def test_proxy_needs_host_and_port(qtbot):
    d = _hide_dialog(qtbot)
    d.hide_proxy.setChecked(True)
    assert not _ok(d)
    d.proxy_host_edit.setText("proxy.example")
    d.proxy_port_edit.setText("70000")
    assert not _ok(d)
    d.proxy_port_edit.setText("1080")
    assert _ok(d)


def test_proxy_password_is_stored_encrypted(qtbot):
    d = _hide_dialog(qtbot)
    d.hide_proxy.setChecked(True)
    d.proxy_host_edit.setText("proxy.example")
    d.proxy_port_edit.setText("1080")
    d.proxy_user_edit.setText("ivan")
    d.proxy_password_edit.setText("pw-секрет")
    s = d.value()
    assert (s.proxy_host, s.proxy_port, s.proxy_user) == ("proxy.example", 1080, "ivan")
    assert "pw-секрет" not in s.proxy_password
    assert secret.unprotect(s.proxy_password) == "pw-секрет"


def test_untouched_password_keeps_blob(qtbot):
    blob = secret.protect("old")
    s = Settings(hide_mode="proxy", proxy_host="h", proxy_port=1080, proxy_user="u",
                 proxy_password=blob)
    d = _hide_dialog(qtbot, s)
    assert d.proxy_password_edit.text() == ""
    assert d.value().proxy_password == blob
    assert d.value() == s


def test_unreadable_password_asks_again(qtbot):
    s = Settings(hide_mode="proxy", proxy_host="h", proxy_port=1080, proxy_user="u",
                 proxy_password="bm90IGEgYmxvYg==")
    d = _hide_dialog(qtbot, s)
    assert not d.proxy_password_hint.isHidden()
    assert d.value().proxy_password == ""


def test_mapping_off_while_hidden(qtbot):
    d = _hide_dialog(qtbot, Settings(enable_upnp=True, enable_lsd=True))
    d.hide_vpn.setChecked(True)
    assert not d.upnp_check.isEnabled() and not d.lsd_check.isEnabled()
    d.hide_off.setChecked(True)
    assert d.upnp_check.isEnabled() and d.lsd_check.isEnabled()
    assert d.value().enable_upnp and d.value().enable_lsd


def test_anonymous_mode_roundtrip(qtbot):
    d = _hide_dialog(qtbot, Settings(anonymous_mode=True))
    assert d.anon_check.isChecked()
    d.anon_check.setChecked(False)
    assert d.value().anonymous_mode is False


def test_check_button_shows_result(qtbot):
    calls = []

    def check(host, port, user, password, **kw):
        calls.append((host, port, user, password))
        return ProxyCheck("no_udp")

    d = _hide_dialog(qtbot, check=check)
    d.hide_proxy.setChecked(True)
    d.proxy_host_edit.setText("127.0.0.1")
    d.proxy_port_edit.setText("1080")
    d.proxy_user_edit.setText("u")
    d.proxy_password_edit.setText("p")
    d.proxy_check_button.click()
    qtbot.waitUntil(lambda: "UDP" in d.proxy_result_label.text(), timeout=3000)
    assert calls == [("127.0.0.1", 1080, "u", "p")]
    assert d.proxy_check_button.isEnabled()


def test_late_check_result_after_close_is_ignored(qtbot):
    import threading
    gate = threading.Event()

    def slow(*a, **k):
        gate.wait(5)
        return ProxyCheck("ok")

    # Без qtbot.addWidget: окно удаляется посреди теста, как настоящее после «Отмена».
    d = SettingsDialog(Settings(), list_adapters=lambda: ADAPTERS, check_proxy=slow)
    d.hide_proxy.setChecked(True)
    d.proxy_host_edit.setText("h")
    d.proxy_port_edit.setText("1")
    d.proxy_check_button.click()
    d.close()
    d.deleteLater()
    qtbot.wait(50)
    gate.set()
    qtbot.wait(200)  # ответ приходит к удалённому окну — без исключения


# --- тихий режим (0.5.2) ---

def test_quiet_section_roundtrip(qtbot):
    s = Settings(quiet_down_kib=2048, quiet_up_kib=0, quiet_schedule=True, quiet_from="23:00",
                 quiet_to="07:00", quiet_days=0b1000001)
    d = _dialog(qtbot, s)
    assert d.value() == s
    d.quiet_up_check.setChecked(True)
    d.quiet_up_spin.setValue(0.5)
    d.quiet_schedule_check.setChecked(False)
    d.quiet_day_buttons[1].setChecked(True)  # вторник (бит 1)
    v = d.value()
    assert v.quiet_up_kib == 512 and v.quiet_schedule is False
    assert v.quiet_days == 0b1000011


def test_quiet_days_start_by_language(qtbot):
    d = _dialog(qtbot)
    first = d.quiet_days_row.itemAt(0).widget()
    assert first is d.quiet_day_buttons[0]  # по-русски неделя с понедельника
    i18n.set_language("en")
    try:
        d2 = _dialog(qtbot)
        assert d2.quiet_days_row.itemAt(0).widget() is d2.quiet_day_buttons[6]  # с воскресенья
    finally:
        i18n.set_language("ru")


# --- «Раздавать до…» (0.5.2) ---

def test_seed_limit_settings_roundtrip(qtbot):
    s = Settings(seed_limit="7d", seed_after="remove")
    d = _dialog(qtbot, s)
    assert d.value() == s
    d.seed_limit_combo.setCurrentIndex(d.seed_limit_combo.findData("ratio1"))
    d.seed_after_pause.setChecked(True)
    v = d.value()
    assert (v.seed_limit, v.seed_after) == ("ratio1", "pause")
    assert [d.seed_limit_combo.itemText(i) for i in range(d.seed_limit_combo.count())] == [
        "Без ограничения", "Пока не отдам столько же", "24 часа", "7 дней"]


def test_keep_awake_roundtrip(qtbot):
    d = _dialog(qtbot, Settings(keep_awake=False))
    assert not d.keep_awake_check.isChecked()
    d.keep_awake_check.setChecked(True)
    assert d.value().keep_awake is True


# --- категории и папки (0.6.1) ---

def test_categories_section(qtbot):
    d = _dialog(qtbot)
    assert d.nav.count() == 5 and d.nav.item(4).text() == "Категории"
    assert d.value().categories is None  # не трогали — остаётся набор по умолчанию
    assert d.category_rows[0].name_edit.text() == "Фильмы"
    d.category_rows[0].name_edit.setText("Кино")
    d.add_category_button.click()
    d.category_rows[-1].name_edit.setText("Игры")
    d.category_rows[-1].path_edit.setText("D:\Игры")
    d.category_rows[1].remove_button.click()
    cats = d.value().categories
    assert [c["name"] for c in cats] == ["Кино", "", "", "", "Игры"]  # по умолчанию — пустые
    assert cats[0]["id"] == "video" and cats[-1]["kind"] == "" and cats[-1]["id"]


def test_incomplete_and_watch_folders(qtbot):
    d = _dialog(qtbot, Settings(incomplete_dir=r"D:\tmp", watch_dir=""))
    assert d.incomplete_check.isChecked() and d.incomplete_edit.text() == r"D:\tmp"
    assert not d.watch_check.isChecked()
    d.watch_check.setChecked(True)
    d.watch_edit.setText(r"D:\watch")
    d.incomplete_check.setChecked(False)
    v = d.value()
    assert (v.incomplete_dir, v.watch_dir) == ("", r"D:\watch")


def test_folders_must_be_absolute(qtbot):
    """Пустая или относительная папка категории — подпапка папки загрузок с её именем;
    относительная временная папка и папка-наблюдатель — выключены (иначе файлы уехали бы в
    папку программы)."""
    d = _dialog(qtbot, Settings(download_dir=r"D:\Загрузки"))
    d.add_category_button.click()
    d.category_rows[-1].name_edit.setText("Сериалы")
    d.add_category_button.click()
    d.category_rows[-1].name_edit.setText("Игры")
    d.category_rows[-1].path_edit.setText("игры")
    d.incomplete_check.setChecked(True)
    d.incomplete_edit.setText("tmp")
    d.watch_check.setChecked(True)
    d.watch_edit.setText("")
    v = d.value()
    from torrentclient import categories
    paths = {c.name: c.path for c in categories.of(v)}
    assert paths["Сериалы"] == r"D:\Загрузки\Сериалы"
    assert paths["Игры"] == r"D:\Загрузки\Игры"
    assert (v.incomplete_dir, v.watch_dir) == ("", "")



def test_unchanged_default_names_are_saved_empty(qtbot):
    """Название по умолчанию, которое не меняли, хранится пустым — переводится с языком (0.6.4)."""
    from torrentclient import categories
    d = _dialog(qtbot, Settings(categories=categories.pin(None, r"D:\dl")))
    assert d.category_rows[0].name_edit.text() == "Фильмы"
    d.category_rows[1].name_edit.setText("Песни")
    d.add_category_button.click()
    d.category_rows[-1].name_edit.setText("Игры")
    cats = d.value().categories
    assert [c["name"] for c in cats] == ["", "Песни", "", "", "", "Игры"]
    assert cats[0]["path"] == "Фильмы"  # подпапка загрузок — именем


def test_category_folders_under_downloads_follow_new_download_folder(qtbot):
    from torrentclient import categories
    d = _dialog(qtbot, Settings(download_dir=r"D:\dl", categories=categories.pin(None, r"D:\dl")))
    d.dir_edit.setText(r"E:\Torrents")
    v = d.value()
    assert categories.of(v)[0].path == r"E:\Torrents\Фильмы"
