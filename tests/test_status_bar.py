"""Строка состояния: надпись «Скрыть мой адрес»."""

from torrentclient.ui.status_bar import StatusPanel


def test_privacy_label(qtbot):
    panel = StatusPanel()
    qtbot.addWidget(panel)
    assert panel.privacy_label.isHidden()
    panel.set_privacy("vpn")
    assert not panel.privacy_label.isHidden()
    assert panel.privacy_label.text() == "Через VPN"
    assert panel.privacy_label.property("role") != "warn"
    panel.set_privacy("vpn_down")
    assert panel.privacy_label.text() == "VPN отключён — торренты на паузе"
    assert panel.privacy_label.property("role") == "warn"
    panel.set_privacy("proxy")
    assert panel.privacy_label.text() == "Через прокси"
    panel.set_privacy("proxy_down")
    assert panel.privacy_label.text() == "Прокси не отвечает"
    panel.set_privacy("")
    assert panel.privacy_label.isHidden()
