"""Диалог настроек."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from torrentclient import winshell
from torrentclient.settings import Settings

PORT_MIN, PORT_MAX = 1024, 65535
_ASSOC_DONE = ("Готово. Если .torrent-файлы открываются другой программой, Windows попросит "
               "выбрать приложение — выберите TorrentClient.")
_ASSOC_ALREADY = ("Готово. Файлы .torrent открываются TorrentClient. При первом клике по "
                  "magnet-ссылке браузер спросит разрешение — это нормально.")


def _limit_spin() -> QSpinBox:
    spin = QSpinBox()
    spin.setRange(0, 10_000_000)
    spin.setSuffix(" КиБ/с")
    spin.setSpecialValueText("без ограничения")
    return spin


def _count_spin() -> QSpinBox:
    spin = QSpinBox()
    spin.setRange(1, 999)
    return spin


class SettingsDialog(QDialog):
    def __init__(self, s: Settings, parent: QWidget | None = None, *,
                 register: Callable[[str], None] = winshell.register_associations,
                 open_default_apps: Callable[[], None] = winshell.open_default_apps_settings,
                 info: Callable[[str], None] | None = None,
                 launch: Callable[[], str] = winshell.launch_command,
                 is_default: Callable[[str], bool] = winshell.is_default_torrent_handler,
                 ) -> None:
        super().__init__(parent)
        self._s = s
        self._register = register
        self._is_default = is_default
        self._open_default_apps = open_default_apps
        self._info = info or self._message
        self._launch = launch
        self.setWindowTitle("Настройки")
        self.setMinimumWidth(480)

        self.dir_edit = QLineEdit(s.download_dir)
        browse = QPushButton("Обзор…")
        browse.clicked.connect(self._browse)
        dir_row = QHBoxLayout()
        dir_row.addWidget(self.dir_edit, 1)
        dir_row.addWidget(browse)

        self.down_spin = _limit_spin()
        self.down_spin.setValue(s.download_limit_kib)
        self.up_spin = _limit_spin()
        self.up_spin.setValue(s.upload_limit_kib)

        # Поле, а не QSpinBox: у ещё не выбранного порта (0) нет допустимого числа в диапазоне.
        self.port_edit = QLineEdit(str(s.listen_port) if s.listen_port else "")
        self.port_edit.setPlaceholderText("выберется автоматически")
        self.port_edit.setMaximumWidth(220)
        self.port_error = QLabel(f"Порт: число от {PORT_MIN} до {PORT_MAX}")
        self.port_error.setStyleSheet("color: #c42b1c;")
        self.port_error.hide()

        self.enc_combo = QComboBox()
        self.enc_combo.addItem("Предпочитать", "prefer")
        self.enc_combo.addItem("Требовать", "require")
        self.enc_combo.setCurrentIndex(self.enc_combo.findData(s.encryption))

        self.dht_check = QCheckBox("DHT")
        self.dht_check.setChecked(s.enable_dht)
        self.lsd_check = QCheckBox("Поиск пиров в локальной сети (LSD)")
        self.lsd_check.setChecked(s.enable_lsd)
        self.upnp_check = QCheckBox("UPnP и NAT-PMP")
        self.upnp_check.setChecked(s.enable_upnp)
        self.tray_check = QCheckBox("Крестик сворачивает в трей")
        self.tray_check.setChecked(s.close_to_tray)
        self.update_check = QCheckBox("Проверять обновления автоматически")
        self.update_check.setChecked(s.auto_check_updates)

        self.max_dl_spin = _count_spin()
        self.max_dl_spin.setValue(s.max_active_downloads)
        self.max_seed_spin = _count_spin()
        self.max_seed_spin.setValue(s.max_active_seeds)
        self.max_total_spin = _count_spin()
        self.max_total_spin.setValue(s.max_active_total)

        self.assoc_button = QPushButton("Открывать .torrent и magnet этой программой")
        self.assoc_button.clicked.connect(self._associate)

        form = QFormLayout()
        form.addRow("Папка загрузки:", dir_row)
        form.addRow("Лимит загрузки:", self.down_spin)
        form.addRow("Лимит отдачи:", self.up_spin)
        form.addRow("Порт:", self.port_edit)
        form.addRow("", self.port_error)
        form.addRow("Шифрование:", self.enc_combo)
        form.addRow("", self.dht_check)
        form.addRow("", self.lsd_check)
        form.addRow("", self.upnp_check)
        form.addRow("", self.tray_check)
        form.addRow("", self.update_check)
        form.addRow("Одновременных загрузок:", self.max_dl_spin)
        form.addRow("Одновременных раздач:", self.max_seed_spin)
        form.addRow("Всего активных:", self.max_total_spin)

        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                        | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText("OK")
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.assoc_button)
        layout.addWidget(self.buttons)

        self.port_edit.textChanged.connect(self._validate)
        self._validate()

    # --- порт ---

    def _port(self) -> int | None:
        """Введённый порт; None — значение недопустимо."""
        text = self.port_edit.text().strip()
        if not text:
            return 0 if self._s.listen_port == 0 else None
        if not text.isascii() or not text.isdigit():
            return None
        port = int(text)
        return port if PORT_MIN <= port <= PORT_MAX else None

    def _validate(self) -> None:
        ok = self._port() is not None
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(ok)
        self.port_error.setVisible(not ok)

    # --- действия ---

    def _browse(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Папка загрузки", self.dir_edit.text())
        if path:
            self.dir_edit.setText(path)

    def _message(self, text: str) -> None:
        QMessageBox.information(self, "TorrentClient", text)

    def _associate(self) -> None:
        command = self._launch()
        try:
            self._register(command)
        except OSError as e:
            self._info(f"Не удалось зарегистрировать программу: {e}")
            return
        # Выбор приложений нужен, только если .torrent всё ещё открывает другая программа.
        if self._is_default(command):
            self._info(_ASSOC_ALREADY)
            return
        self._info(_ASSOC_DONE)
        try:
            self._open_default_apps()
        except OSError as e:
            self._info(f"Не удалось открыть настройки Windows: {e}")

    def value(self) -> Settings:
        port = self._port()
        return replace(
            self._s,
            download_dir=self.dir_edit.text().strip() or self._s.download_dir,
            download_limit_kib=self.down_spin.value(),
            upload_limit_kib=self.up_spin.value(),
            listen_port=self._s.listen_port if port is None else port,
            encryption=self.enc_combo.currentData(),
            enable_dht=self.dht_check.isChecked(),
            enable_lsd=self.lsd_check.isChecked(),
            enable_upnp=self.upnp_check.isChecked(),
            close_to_tray=self.tray_check.isChecked(),
            auto_check_updates=self.update_check.isChecked(),
            max_active_downloads=self.max_dl_spin.value(),
            max_active_seeds=self.max_seed_spin.value(),
            max_active_total=self.max_total_spin.value(),
        )
