"""Окно «Настройки» (макет, раздел 4): разделы слева — «Основные», «Скорость», «Внешний вид»,
«Для опытных».

Язык («Внешний вид», над темами) предпросмотра не имеет: он применяется по «Сохранить».

Тема, цвет акцента и размер текста применяются сразу через `preview` (только вид: на диск и в
движок ничего не уходит); «Отмена» возвращает прежний вид. Лимиты скорости вводятся в МБ/с
(1 МБ = 1024 КиБ), а хранятся, как раньше, в КиБ/с.

«Скрыть мой адрес» (в «Для опытных», 0.5.1): не скрывать / через VPN (подключение Windows) /
через SOCKS5-прокси. Пароль прокси хранится шифром DPAPI (`secret`); поле пароля пустое, пока
его не меняли, — тогда остаётся прежний шифр. «Проверить» проверяет прокси в фоне.
"""

from __future__ import annotations

import os
import uuid
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import QLocale, QRectF, QSize, Qt, QTime
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QAbstractButton,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QStackedWidget,
    QTimeEdit,
    QVBoxLayout,
    QWidget,
)

from torrentclient import APP_NAME, categories, i18n, netif, proxy_check, secret, winshell
from torrentclient.i18n import numbers, t
from torrentclient.netif import Adapter
from torrentclient.proxy_check import ProxyCheck
from torrentclient.settings import Settings
from torrentclient.ui.background import run_in_background
from torrentclient.ui.formatting import NBSP, format_bits
from torrentclient.ui.theme import ACCENTS, mix, theme_manager
from torrentclient.ui.widgets import BASE_PX, pixel_size, text_scale
from torrentclient.ui.wording import (
    accent_labels,
    encryption_labels,
    settings_sections,
    text_size_labels,
    theme_labels,
    SEED_LIMIT_KEYS,
    seed_limit_label,
)

PORT_MIN, PORT_MAX = 1024, 65535
PROXY_PORT_MIN, PROXY_PORT_MAX = 1, 65535
WIDTH = 640  # `.dialog` макета
NAV_WIDTH = 145  # `.settings { grid-template-columns: 145px 1fr }`
MIN_HEIGHT = 420  # `.settings { min-height: 420px }`
# Отступ пояснения под флажком: под текстом, а не под самим флажком (`.subhint`).
CHECK_INDENT = 24
LIMIT_MAX_MB = 9999.0
LIMIT_DEFAULT_MB = 5.0  # что подставить, когда лимита ещё не было
KIB_PER_MB = 1024

# Мини-превью тем (`.preview` макета): фон, боковая панель, основная часть.
PREVIEW_DARK = ("#12191c", "#29383b", "#202d30")
PREVIEW_LIGHT = ("#edf2f3", "#d9e2e3", "#ffffff")


def _absolute(path: str) -> bool:
    return bool(path) and Path(path).is_absolute()


def _folder_value(check: QCheckBox, edit: QLineEdit) -> str:
    """Папка включённой галочки; пустая или неполная — выключено (иначе файлы уехали бы в
    рабочую папку программы)."""
    path = edit.text().strip()
    return path if check.isChecked() and _absolute(path) else ""


def _label(text: str, role: str = "") -> QLabel:
    label = QLabel(text)
    if role:
        label.setProperty("role", role)
    return label


def _hint(text: str, indent: int = 0) -> QLabel:
    label = _label(text, "hint")
    label.setContentsMargins(indent, 0, 0, 0)
    return label


def proxy_result_text(result: ProxyCheck) -> str:
    """Итог проверки прокси для людей."""
    if result.kind == "unreachable":
        return t("hide.result.unreachable", error=result.detail or "—")
    return t(f"hide.result.{result.kind}")


def _count_spin() -> QSpinBox:
    spin = QSpinBox()
    spin.setRange(1, 999)
    spin.setFixedWidth(88)
    return spin


def _limit_spin() -> QDoubleSpinBox:
    spin = QDoubleSpinBox()
    # Разделитель — языка интерфейса («2,5» по-русски, «2.5» по-английски); группы разрядов нет.
    loc = QLocale(i18n.current())
    loc.setNumberOptions(QLocale.NumberOption.OmitGroupSeparator
                         | QLocale.NumberOption.RejectGroupSeparator)
    spin.setLocale(loc)
    spin.setDecimals(1)
    spin.setRange(0.1, LIMIT_MAX_MB)
    spin.setSingleStep(0.5)
    num = numbers()
    spin.setSuffix(NBSP + num["speed"].format(size=num["units"][2]))  # « МБ/с»
    spin.setFixedWidth(128)
    return spin


def _accent_color(key: str, dark: bool) -> str:
    on_dark, on_light = ACCENTS[key]
    return on_dark if dark else on_light


class ThemeTile(QAbstractButton):
    """Плитка темы (`.tile` макета): мини-превью окна и подпись. У «Как в Windows» превью
    наполовину тёмное, наполовину светлое. Полоска в превью — выбранный цвет акцента."""

    PAD = 8
    PREVIEW_H = 58
    RADIUS = 8

    def __init__(self, key: str, text: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.key = key
        self.accent = "teal"
        self.setText(text)
        self.setCheckable(True)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_accent(self, accent: str) -> None:
        self.accent = accent
        self.update()

    def _label_font(self) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(round(pixel_size(self.font()) * 11 / BASE_PX))
        return f

    def sizeHint(self) -> QSize:
        k = text_scale(self)
        fm = QFontMetrics(self._label_font())
        pad = round(self.PAD * k)
        h = 2 * pad + round(self.PREVIEW_H * k) + round(7 * k) + fm.height()
        return QSize(round(140 * k), h)

    def minimumSizeHint(self) -> QSize:
        return QSize(round(96 * text_scale(self)), self.sizeHint().height())

    def _draw_preview(self, painter: QPainter, rect: QRectF, colors: tuple[str, str, str],
                      accent: str, k: float) -> None:
        bg, side, main = colors
        painter.setBrush(QColor(bg))
        painter.drawRoundedRect(rect, 5 * k - 1, 5 * k - 1)
        inner = rect.adjusted(6 * k, 6 * k, -6 * k, -6 * k)
        side_w = inner.width() * 0.22
        painter.setBrush(QColor(side))
        painter.drawRoundedRect(QRectF(inner.left(), inner.top(), side_w, inner.height()),
                                3 * k, 3 * k)
        main_rect = QRectF(inner.left() + side_w + 5 * k, inner.top(),
                           inner.width() - side_w - 5 * k, inner.height())
        painter.setBrush(QColor(main))
        painter.drawRoundedRect(main_rect, 3 * k, 3 * k)
        # Полоска прогресса цветом акцента.
        bar = QRectF(main_rect.left() + 6 * k, main_rect.bottom() - 9 * k,
                     main_rect.width() * 0.55, 3 * k)
        painter.setBrush(QColor(accent))
        painter.drawRoundedRect(bar, 1.5 * k, 1.5 * k)

    def paintEvent(self, event) -> None:
        p = theme_manager().palette()
        k = text_scale(self)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect())
        checked = self.isChecked()
        if checked:
            border, width = p.accent, 2.0
        elif self.underMouse() or self.hasFocus():
            border, width = mix(p.line, p.muted, 0.45), 1.0
        else:
            border, width = p.line, 1.0
        frame = rect.adjusted(width / 2, width / 2, -width / 2, -width / 2)
        painter.setPen(QPen(QColor(border), width))
        painter.setBrush(QColor(p.surface2))
        painter.drawRoundedRect(frame, self.RADIUS * k, self.RADIUS * k)

        pad = self.PAD * k
        preview = QRectF(rect.left() + pad, rect.top() + pad, rect.width() - 2 * pad,
                         round(self.PREVIEW_H * k))
        painter.setPen(Qt.PenStyle.NoPen)
        # Рамка превью — подложкой на 1 px шире: светлое превью на светлой плитке не сливается
        # с ней, а углы рамки и превью совпадают.
        painter.setBrush(QColor(p.line))
        painter.drawRoundedRect(preview, 5 * k, 5 * k)
        preview = preview.adjusted(1, 1, -1, -1)
        dark_accent = _accent_color(self.accent, True)
        light_accent = _accent_color(self.accent, False)
        if self.key == "system":
            # Левая половина — тёмная тема, правая — светлая.
            painter.save()
            left = QPainterPath()
            left.addRect(QRectF(preview.left(), preview.top(), preview.width() / 2,
                                preview.height()))
            painter.setClipPath(left)
            self._draw_preview(painter, preview, PREVIEW_DARK, dark_accent, k)
            painter.restore()
            painter.save()
            right = QPainterPath()
            right.addRect(QRectF(preview.center().x(), preview.top(), preview.width() / 2,
                                 preview.height()))
            painter.setClipPath(right)
            self._draw_preview(painter, preview, PREVIEW_LIGHT, light_accent, k)
            painter.restore()
        elif self.key == "light":
            self._draw_preview(painter, preview, PREVIEW_LIGHT, light_accent, k)
        else:
            self._draw_preview(painter, preview, PREVIEW_DARK, dark_accent, k)

        painter.setFont(self._label_font())
        painter.setPen(QColor(p.text))
        text_top = preview.bottom() + 1 + 7 * k
        text_rect = QRectF(rect.left() + pad, text_top, rect.width() - 2 * pad,
                           rect.bottom() - pad - text_top + 1)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                         self.text())
        painter.end()


class AccentSwatch(QAbstractButton):
    """Кружок цвета акцента (`.swatch` макета): 22 px, у выбранного — кольцо цветом текста
    с зазором 2 px. Цвет — вариант акцента для текущей темы."""

    DIAMETER = 22
    RING_GAP = 2
    RING = 2

    def __init__(self, key: str, tip: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.key = key
        self.setToolTip(tip)
        self.setAccessibleName(tip)
        self.setCheckable(True)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def sizeHint(self) -> QSize:
        side = round((self.DIAMETER + 2 * (self.RING_GAP + self.RING)) * text_scale(self))
        return QSize(side, side)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def paintEvent(self, event) -> None:
        p = theme_manager().palette()
        k = text_scale(self)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = QRectF(self.rect()).center()
        r = self.DIAMETER * k / 2
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(_accent_color(self.key, p.dark)))
        painter.drawEllipse(center, r, r)
        ring = None
        if self.isChecked():
            ring = p.text
        elif self.underMouse() or self.hasFocus():
            ring = mix(p.line, p.muted, 0.45)
        if ring is not None:
            ring_r = r + (self.RING_GAP + self.RING / 2) * k
            painter.setPen(QPen(QColor(ring), self.RING * k))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, ring_r, ring_r)
        painter.end()


class _CategoryRow(QWidget):
    """Строка категории: имя, папка, «Обзор…», «Удалить»."""

    def __init__(self, cid: str, name: str, path: str, kind: str, pick) -> None:
        super().__init__()
        self.cid, self.kind = cid, kind
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        self.name_edit = QLineEdit(name)
        self.name_edit.setPlaceholderText(t("categories.name"))
        self.name_edit.setFixedWidth(150)
        self.path_edit = QLineEdit(path)
        self.path_edit.setPlaceholderText(t("categories.folder"))
        browse = QPushButton(t("button.browse"))
        browse.setAutoDefault(False)
        browse.clicked.connect(lambda: (pick(self.path_edit),
                                        self.path_edit.textEdited.emit(self.path_edit.text())))
        self.remove_button = QPushButton(t("categories.remove"))
        self.remove_button.setAutoDefault(False)
        row.addWidget(self.name_edit)
        row.addWidget(self.path_edit, 1)
        row.addWidget(browse)
        row.addWidget(self.remove_button)


class SettingsDialog(QDialog):
    def __init__(self, s: Settings, parent: QWidget | None = None, *,
                 register: Callable[[str], None] = winshell.register_associations,
                 open_default_apps: Callable[[], None] = winshell.open_default_apps_settings,
                 info: Callable[[str], None] | None = None,
                 launch: Callable[[], str] = winshell.launch_command,
                 is_default: Callable[[str], bool] = winshell.is_default_torrent_handler,
                 preview: Callable[[Settings], None] | None = None,
                 list_adapters: Callable[[], list[Adapter]] = netif.list_adapters,
                 check_proxy: Callable[..., ProxyCheck] = proxy_check.check_proxy,
                 ) -> None:
        super().__init__(parent)
        self._s = s
        self._list_adapters = list_adapters
        self._check_proxy = check_proxy
        self._register = register
        self._is_default = is_default
        self._open_default_apps = open_default_apps
        self._info = info or self._message
        self._launch = launch
        self._preview = preview or (lambda _s: None)
        # Вид, который сейчас показан (тема, акцент, крупный текст): исходный или последний
        # отправленный в `preview`.
        self._shown = self._look(s)
        self.setWindowTitle(t("settings.title"))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._build_head())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        self.nav = QListWidget()
        self.nav.setProperty("role", "nav")
        self.nav.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav.addItems(list(settings_sections()))
        self._nav_frame = QFrame()
        self._nav_frame.setProperty("role", "sidebar")
        nav_col = QVBoxLayout(self._nav_frame)
        nav_col.setContentsMargins(12, 12, 12, 12)
        nav_col.addWidget(self.nav)
        body.addWidget(self._nav_frame)

        self.pages = QStackedWidget()
        for build in (self._build_general, self._build_speed, self._build_appearance,
                      self._build_advanced, self._build_categories):
            self.pages.addWidget(build())
        body.addWidget(self.pages, 1)
        layout.addLayout(body, 1)
        layout.addWidget(self._build_actions())

        self.nav.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.nav.setCurrentRow(0)

        self.port_edit.textChanged.connect(self._validate)
        for edit in (self.proxy_host_edit, self.proxy_port_edit):
            edit.textChanged.connect(self._validate)
        for button in (self.hide_off, self.hide_vpn, self.hide_proxy):
            button.toggled.connect(self._on_hide_mode)
        self.vpn_combo.currentIndexChanged.connect(self._validate)
        self._on_hide_mode()
        theme_manager().changed.connect(self._on_theme)
        self._on_theme()
        # Наименьший размер окна задаёт его раскладка (с крупным текстом окно шире).
        hint = self.sizeHint()
        self.resize(max(WIDTH, hint.width()), hint.height())

    # --- построение ---

    def _build_head(self) -> QFrame:
        head = QFrame()
        head.setProperty("role", "header")
        row = QHBoxLayout(head)
        row.setContentsMargins(20, 16, 20, 16)
        row.addWidget(_label(t("settings.title"), "title"))
        row.addStretch(1)
        row.addWidget(_label(APP_NAME, "small"))  # как в макете: имя программы справа
        return head

    @staticmethod
    def _page(title: str) -> tuple[QWidget, QVBoxLayout]:
        page = QWidget()
        col = QVBoxLayout(page)
        col.setContentsMargins(20, 20, 20, 20)
        col.setSpacing(0)
        col.addWidget(_label(title, "section"))
        col.addSpacing(15)
        return page, col

    @staticmethod
    def _check_with_hint(col: QVBoxLayout, check: QCheckBox, hint: str) -> QLabel:
        col.addWidget(check)
        col.addSpacing(3)
        label = _hint(hint, CHECK_INDENT)
        col.addWidget(label)
        return label

    def _build_general(self) -> QWidget:
        s = self._s
        page, col = self._page(settings_sections()[0])
        col.addWidget(_label(t("settings.dir"), "small"))
        col.addSpacing(5)
        # «Обзор…» — внутри поля, как в окне «Добавить торрент».
        self.dir_edit = QLineEdit(s.download_dir)
        self.browse_button = QPushButton(t("button.browse"))
        self.browse_button.setProperty("compact", True)
        self.browse_button.setAutoDefault(False)
        self.browse_button.setCursor(Qt.CursorShape.ArrowCursor)
        self.browse_button.clicked.connect(self._browse)
        inner = QHBoxLayout(self.dir_edit)
        inner.setContentsMargins(0, 0, 4, 0)
        inner.addStretch(1)
        inner.addWidget(self.browse_button)
        self.dir_edit.setTextMargins(0, 0, self.browse_button.sizeHint().width() + 4, 0)
        col.addWidget(self.dir_edit)
        col.addSpacing(16)

        self.subfolder_check = QCheckBox(t("settings.subfolder"))
        self.subfolder_check.setChecked(s.create_subfolder)
        self._check_with_hint(col, self.subfolder_check, t("settings.subfolder_hint"))
        col.addSpacing(12)
        self.tray_check = QCheckBox(t("settings.tray"))
        self.tray_check.setChecked(s.close_to_tray)
        self._check_with_hint(col, self.tray_check, t("settings.tray_hint"))
        col.addSpacing(12)
        self.update_check = QCheckBox(t("settings.updates"))
        self.update_check.setChecked(s.auto_check_updates)
        self._check_with_hint(col, self.update_check, t("settings.updates_hint"))
        col.addSpacing(12)
        self.keep_awake_check = QCheckBox(t("settings.keep_awake"))
        self.keep_awake_check.setChecked(s.keep_awake)
        self._check_with_hint(col, self.keep_awake_check, t("settings.keep_awake_hint"))
        col.addSpacing(12)
        # Порядок в файлах (0.6.1): папка для недокачанного и папка-наблюдатель.
        self.incomplete_check, self.incomplete_edit = self._folder_row(
            col, t("settings.incomplete"), s.incomplete_dir, t("settings.incomplete_hint"))
        col.addSpacing(8)
        self.watch_check, self.watch_edit = self._folder_row(
            col, t("settings.watch"), s.watch_dir, t("settings.watch_hint"))
        col.addSpacing(18)

        # «Раздавать до…» (0.5.2).
        seed_row = QHBoxLayout()
        seed_row.setSpacing(10)
        seed_row.addWidget(_label(t("seed.title")))
        self.seed_limit_combo = QComboBox()
        for key in SEED_LIMIT_KEYS:
            self.seed_limit_combo.addItem(seed_limit_label(key), key)
        self.seed_limit_combo.setCurrentIndex(self.seed_limit_combo.findData(s.seed_limit))
        seed_row.addWidget(self.seed_limit_combo)
        seed_row.addStretch(1)
        col.addLayout(seed_row)
        col.addSpacing(6)
        after_row = QHBoxLayout()
        after_row.setSpacing(14)
        after_row.addWidget(_label(t("seed.after")))
        self.seed_after_pause = QRadioButton(t("seed.after_pause"))
        self.seed_after_remove = QRadioButton(t("seed.after_remove"))
        self._seed_after_group = QButtonGroup(self)
        for button, key in ((self.seed_after_pause, "pause"), (self.seed_after_remove, "remove")):
            self._seed_after_group.addButton(button)
            button.setChecked(s.seed_after == key)
            after_row.addWidget(button)
        after_row.addStretch(1)
        col.addLayout(after_row)
        col.addSpacing(18)

        self.assoc_button = QPushButton(t("settings.assoc"))
        self.assoc_button.setAutoDefault(False)
        self.assoc_button.clicked.connect(self._associate)
        col.addWidget(self.assoc_button, 0, Qt.AlignmentFlag.AlignLeft)
        col.addStretch(1)
        return page

    def _folder_row(self, col: QVBoxLayout, text: str, value: str,
                    hint: str) -> tuple[QCheckBox, QLineEdit]:
        """Галочка «…в папке» + поле папки с «Обзор…» и подсказкой."""
        check = QCheckBox(text)
        check.setChecked(bool(value))
        col.addWidget(check)
        row = QHBoxLayout()
        row.setContentsMargins(CHECK_INDENT, 4, 0, 0)
        edit = QLineEdit(value)
        browse = QPushButton(t("button.browse"))
        browse.setAutoDefault(False)
        browse.clicked.connect(lambda: self._pick_into(edit))
        row.addWidget(edit, 1)
        row.addWidget(browse)
        col.addLayout(row)
        col.addWidget(_hint(hint, CHECK_INDENT))

        def sync(*_):
            edit.setEnabled(check.isChecked())
            browse.setEnabled(check.isChecked())

        check.toggled.connect(sync)
        sync()
        return check, edit

    def _pick_into(self, edit: QLineEdit) -> None:
        path = QFileDialog.getExistingDirectory(self, t("settings.dir"), edit.text())
        if path:
            edit.setText(os.path.normpath(path))

    # --- «Категории» ---

    def _build_categories(self) -> QWidget:
        page, col = self._page(settings_sections()[4])
        hint = _hint(t("categories.hint"))
        hint.setWordWrap(True)
        col.addWidget(hint)
        col.addSpacing(10)
        self._category_box = QVBoxLayout()
        self._category_box.setSpacing(6)
        col.addLayout(self._category_box)
        self.category_rows: list[_CategoryRow] = []
        self._categories_touched = False
        for c in categories.of(self._s):
            self._add_category_row(c.id, c.name, c.path, c.kind)
        col.addSpacing(8)
        self.add_category_button = QPushButton(t("categories.add"))
        self.add_category_button.setAutoDefault(False)
        self.add_category_button.clicked.connect(self._new_category)
        col.addWidget(self.add_category_button, 0, Qt.AlignmentFlag.AlignLeft)
        col.addStretch(1)
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidget(page)
        return area

    def _add_category_row(self, cid: str, name: str, path: str, kind: str) -> None:
        row = _CategoryRow(cid, name, path, kind, self._pick_into)
        row.remove_button.clicked.connect(lambda: self._remove_category(row))
        for edit in (row.name_edit, row.path_edit):
            edit.textEdited.connect(self._touch_categories)
        self.category_rows.append(row)
        self._category_box.addWidget(row)

    def _touch_categories(self, *_) -> None:
        self._categories_touched = True

    def _new_category(self) -> None:
        self._touch_categories()
        self._add_category_row(uuid.uuid4().hex[:8], "", "", "")

    def _remove_category(self, row) -> None:
        self._touch_categories()
        self.category_rows.remove(row)
        row.hide()
        row.deleteLater()

    def _category_values(self):
        if not self._categories_touched and self._s.categories is None:
            return None  # не трогали — набор по умолчанию на языке интерфейса
        out = []
        base = self.dir_edit.text().strip() or self._s.download_dir
        for row in self.category_rows:
            name = row.name_edit.text().strip()
            if name:
                path = row.path_edit.text().strip()
                if not _absolute(path):
                    # Пустая или неполная папка — подпапка загрузок с именем категории.
                    path = str(Path(base) / name)
                # Подпапка папки загрузок (прежней или новой) — именем: следует за папкой
                # загрузок, в том числе когда её меняют здесь же (0.6.4).
                path = categories._relative_to_downloads(path, self._s.download_dir)
                path = categories._relative_to_downloads(path, base)
                # Название по умолчанию, которое не меняли, хранится пустым: оно переводится
                # вместе с языком (0.6.4).
                if categories.default_name_any_language(row.cid, name):
                    name = ""
                out.append({"id": row.cid, "name": name, "path": path, "kind": row.kind})
        return out

    def _build_speed(self) -> QWidget:
        s = self._s
        page, col = self._page(settings_sections()[1])
        col.addWidget(_label(t("settings.limits"), "small"))
        col.addSpacing(8)
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)
        self.down_check, self.down_spin, self.down_hint = self._limit_row(
            grid, 0, t("settings.limit_down"), s.download_limit_kib)
        self.up_check, self.up_spin, self.up_hint = self._limit_row(
            grid, 1, t("settings.limit_up"), s.upload_limit_kib)
        grid.setColumnStretch(3, 1)
        col.addLayout(grid)
        self._down_shown = self.down_spin.value()
        self._up_shown = self.up_spin.value()
        col.addSpacing(22)
        self._build_quiet(col)
        col.addSpacing(22)

        col.addWidget(_label(t("settings.queue"), "small"))
        col.addSpacing(8)
        counts = QGridLayout()
        counts.setContentsMargins(0, 0, 0, 0)
        counts.setHorizontalSpacing(12)
        counts.setVerticalSpacing(8)
        self.max_dl_spin = _count_spin()
        self.max_dl_spin.setValue(s.max_active_downloads)
        self.max_seed_spin = _count_spin()
        self.max_seed_spin.setValue(s.max_active_seeds)
        self.max_total_spin = _count_spin()
        self.max_total_spin.setValue(s.max_active_total)
        for row, (text, spin) in enumerate(((t("settings.max_down"), self.max_dl_spin),
                                            (t("settings.max_seed"), self.max_seed_spin),
                                            (t("settings.max_total"), self.max_total_spin))):
            counts.addWidget(_label(text), row, 0)
            counts.addWidget(spin, row, 1)
        counts.setColumnStretch(2, 1)
        col.addLayout(counts)
        col.addSpacing(8)
        queue_hint = _hint(t("settings.queue_hint"))
        queue_hint.setWordWrap(True)
        col.addWidget(queue_hint)
        col.addStretch(1)
        return page

    def _build_quiet(self, col: QVBoxLayout) -> None:
        """«Тихий режим»: свои ограничения и расписание (дни — с первого дня недели языка)."""
        s = self._s
        col.addWidget(_label(t("quiet.title"), "small"))
        col.addSpacing(8)
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)
        self.quiet_down_check, self.quiet_down_spin, self.quiet_down_hint = self._limit_row(
            grid, 0, t("settings.limit_down"), s.quiet_down_kib)
        self.quiet_up_check, self.quiet_up_spin, self.quiet_up_hint = self._limit_row(
            grid, 1, t("settings.limit_up"), s.quiet_up_kib)
        grid.setColumnStretch(3, 1)
        col.addLayout(grid)
        self._quiet_down_shown = self.quiet_down_spin.value()
        self._quiet_up_shown = self.quiet_up_spin.value()
        col.addSpacing(10)
        row = QHBoxLayout()
        row.setSpacing(8)
        self.quiet_schedule_check = QCheckBox(t("quiet.schedule"))
        self.quiet_schedule_check.setChecked(s.quiet_schedule)
        self.quiet_from_edit = QTimeEdit(QTime.fromString(s.quiet_from, "HH:mm"))
        self.quiet_to_edit = QTimeEdit(QTime.fromString(s.quiet_to, "HH:mm"))
        for edit in (self.quiet_from_edit, self.quiet_to_edit):
            edit.setDisplayFormat("HH:mm")
        row.addWidget(self.quiet_schedule_check)
        row.addWidget(self.quiet_from_edit)
        row.addWidget(_label(t("quiet.until")))
        row.addWidget(self.quiet_to_edit)
        row.addStretch(1)
        col.addLayout(row)
        col.addSpacing(6)
        locale = QLocale(i18n.current())
        first = locale.firstDayOfWeek().value - 1  # Qt: понедельник — 1
        # Кнопки по битам (0 — понедельник), а в ряду — с первого дня недели языка.
        self.quiet_day_buttons: list[QPushButton] = []
        for bit in range(7):
            button = QPushButton(locale.dayName(bit + 1, QLocale.FormatType.ShortFormat))
            button.setCheckable(True)
            button.setChecked(bool(s.quiet_days & (1 << bit)))
            button.setProperty("compact", True)
            button.setAutoDefault(False)
            self.quiet_day_buttons.append(button)
        self.quiet_days_row = QHBoxLayout()
        self.quiet_days_row.setContentsMargins(CHECK_INDENT, 0, 0, 0)
        self.quiet_days_row.setSpacing(4)
        for k in range(7):
            self.quiet_days_row.addWidget(self.quiet_day_buttons[(first + k) % 7])
        self.quiet_days_row.addStretch(1)
        col.addLayout(self.quiet_days_row)
        col.addSpacing(6)
        hint = _hint(t("quiet.hint"))
        hint.setWordWrap(True)
        col.addWidget(hint)
        self.quiet_schedule_check.toggled.connect(self._update_quiet)
        self._update_quiet()

    def _update_quiet(self, *_) -> None:
        on = self.quiet_schedule_check.isChecked()
        for w in (self.quiet_from_edit, self.quiet_to_edit, *self.quiet_day_buttons):
            w.setEnabled(on)

    def _quiet_values(self) -> dict:
        s = self._s
        days = sum(1 << bit for bit, b in enumerate(self.quiet_day_buttons) if b.isChecked())
        return {
            "quiet_down_kib": self._limit_kib(self.quiet_down_check, self.quiet_down_spin,
                                              self._quiet_down_shown, s.quiet_down_kib),
            "quiet_up_kib": self._limit_kib(self.quiet_up_check, self.quiet_up_spin,
                                            self._quiet_up_shown, s.quiet_up_kib),
            "quiet_schedule": self.quiet_schedule_check.isChecked(),
            "quiet_from": self.quiet_from_edit.time().toString("HH:mm"),
            "quiet_to": self.quiet_to_edit.time().toString("HH:mm"),
            "quiet_days": days,
        }

    def _limit_row(self, grid: QGridLayout, row: int, text: str,
                   kib: int) -> tuple[QCheckBox, QDoubleSpinBox, QLabel]:
        check = QCheckBox(text)
        check.setChecked(kib > 0)
        spin = _limit_spin()
        spin.setValue(kib / KIB_PER_MB if kib > 0 else LIMIT_DEFAULT_MB)
        hint = _label("", "muted")
        grid.addWidget(check, row, 0)
        grid.addWidget(spin, row, 1)
        grid.addWidget(hint, row, 2)
        check.toggled.connect(self._update_limits)
        spin.valueChanged.connect(self._update_limits)
        return check, spin, hint

    def _build_appearance(self) -> QWidget:
        s = self._s
        page, col = self._page(settings_sections()[2])

        language_label = _label(t("settings.language"), "small")
        col.addWidget(language_label)
        col.addSpacing(8)
        self.language_combo = self._language_combo(s.language)
        language_label.setBuddy(self.language_combo)
        col.addWidget(self.language_combo, 0, Qt.AlignmentFlag.AlignLeft)
        col.addSpacing(18)

        tiles = QHBoxLayout()
        tiles.setContentsMargins(0, 0, 0, 0)
        tiles.setSpacing(9)
        self._theme_group = QButtonGroup(self)
        self.theme_tiles: dict[str, ThemeTile] = {}
        for key, text in theme_labels().items():
            tile = ThemeTile(key, text)
            tile.setChecked(key == s.theme)
            self._theme_group.addButton(tile)
            self.theme_tiles[key] = tile
            tiles.addWidget(tile)
            tile.set_accent(s.accent)
            tile.toggled.connect(self._on_look_toggled)
        col.addLayout(tiles)
        col.addSpacing(18)

        col.addWidget(_label(t("settings.accent"), "small"))
        col.addSpacing(9)
        swatches = QHBoxLayout()
        swatches.setContentsMargins(0, 0, 0, 0)
        # Между кружками 8 px: у каждого по краям по 4 px под кольцо выбранного.
        swatches.setSpacing(0)
        self._accent_group = QButtonGroup(self)
        self.accent_swatches: dict[str, AccentSwatch] = {}
        for key, tip in accent_labels().items():
            swatch = AccentSwatch(key, tip)
            swatch.setChecked(key == s.accent)
            self._accent_group.addButton(swatch)
            self.accent_swatches[key] = swatch
            swatches.addWidget(swatch)
            swatch.toggled.connect(self._on_look_toggled)
        swatches.addStretch(1)
        col.addLayout(swatches)
        col.addSpacing(14)

        col.addWidget(_label(t("settings.text_size"), "small"))
        col.addSpacing(8)
        sizes = QHBoxLayout()
        sizes.setContentsMargins(0, 0, 0, 0)
        sizes.setSpacing(8)
        self._size_group = QButtonGroup(self)
        normal, large = text_size_labels()
        self.normal_button = QPushButton(normal)
        self.large_button = QPushButton(large)
        for button, large in ((self.normal_button, False), (self.large_button, True)):
            button.setCheckable(True)
            button.setAutoDefault(False)
            button.setProperty("compact", True)
            button.setChecked(large == s.large_text)
            self._size_group.addButton(button)
            sizes.addWidget(button)
            button.toggled.connect(self._on_look_toggled)
        sizes.addStretch(1)
        col.addLayout(sizes)

        # Пояснение сразу под выбором, над чертой (`.settings-note` макета).
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        col.addSpacing(18)
        col.addWidget(line)
        col.addSpacing(12)
        col.addWidget(_hint(t("settings.appearance_hint")))
        col.addStretch(1)
        self._mark_text_size()
        return page

    @staticmethod
    def _language_combo(current: str) -> QComboBox:
        """«Как в Windows — English» — после тире язык, который это сейчас значит, — и все языки,
        каждый подписан на самом себе."""
        combo = QComboBox()
        system = i18n.native_name(i18n.system_language())
        combo.addItem(t("settings.language_system", name=system), "system")
        for code in i18n.LANGUAGES:
            combo.addItem(i18n.native_name(code), code)
        combo.setCurrentIndex(max(0, combo.findData(current)))
        combo.setMaxVisibleItems(combo.count())  # весь список сразу, без прокрутки
        combo.setMinimumWidth(200)
        return combo

    def _build_advanced(self) -> QWidget:
        s = self._s
        page, col = self._page(settings_sections()[3])
        self.expert_hints: dict[str, QLabel] = {}

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(0)
        # Поле, а не QSpinBox: у ещё не выбранного порта (0) поле пустое.
        self.port_edit = QLineEdit(str(s.listen_port) if s.listen_port else "")
        self.port_edit.setPlaceholderText(t("settings.port_placeholder"))
        self.port_edit.setFixedWidth(200)
        self.port_error = _label(t("settings.port_error", low=PORT_MIN, high=PORT_MAX),
                                 "hint-bad")
        self.port_error.hide()
        self.expert_hints["port"] = _hint(t("settings.port_hint"))

        self.enc_combo = QComboBox()
        for key, text in encryption_labels().items():
            self.enc_combo.addItem(text, key)
        self.enc_combo.setCurrentIndex(self.enc_combo.findData(s.encryption))
        self.enc_combo.setFixedWidth(200)
        self.expert_hints["encryption"] = _hint(t("settings.encryption_hint"))

        port_label = _label(t("settings.port"))
        enc_label = _label(t("settings.encryption"))
        grid.addWidget(port_label, 0, 0)
        grid.addWidget(self.port_edit, 0, 1, Qt.AlignmentFlag.AlignLeft)
        grid.setRowMinimumHeight(1, 4)
        grid.addWidget(self.expert_hints["port"], 2, 1)
        grid.addWidget(self.port_error, 3, 1)
        grid.setRowMinimumHeight(4, 14)
        grid.addWidget(enc_label, 5, 0)
        grid.addWidget(self.enc_combo, 5, 1, Qt.AlignmentFlag.AlignLeft)
        grid.setRowMinimumHeight(6, 4)
        grid.addWidget(self.expert_hints["encryption"], 7, 1)
        grid.setColumnStretch(1, 1)
        col.addLayout(grid)

        col.addSpacing(16)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        col.addWidget(line)
        col.addSpacing(14)

        self.dht_check = QCheckBox(t("settings.dht"))
        self.dht_check.setChecked(s.enable_dht)
        self.expert_hints["dht"] = self._check_with_hint(col, self.dht_check,
                                                         t("settings.dht_hint"))
        col.addSpacing(12)
        self.lsd_check = QCheckBox(t("settings.lsd"))
        self.lsd_check.setChecked(s.enable_lsd)
        self.expert_hints["lsd"] = self._check_with_hint(col, self.lsd_check,
                                                         t("settings.lsd_hint"))
        col.addSpacing(12)
        self.upnp_check = QCheckBox(t("settings.upnp"))
        self.upnp_check.setChecked(s.enable_upnp)
        self.expert_hints["upnp"] = self._check_with_hint(col, self.upnp_check,
                                                          t("settings.upnp_hint"))
        self._build_hide(col)
        col.addStretch(1)
        # Раздел стал длинным: прокрутка, если окно ниже.
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area.setWidget(page)
        return area

    # --- «Скрыть мой адрес» ---

    def _build_hide(self, col: QVBoxLayout) -> None:
        s = self._s
        col.addSpacing(16)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        col.addWidget(line)
        col.addSpacing(14)
        col.addWidget(_label(t("hide.title"), "strong"))
        col.addSpacing(3)
        intro = _hint(t("hide.intro"))
        intro.setWordWrap(True)
        col.addWidget(intro)
        col.addSpacing(8)
        row = QHBoxLayout()
        row.setSpacing(16)
        self.hide_off = QRadioButton(t("hide.off"))
        self.hide_vpn = QRadioButton(t("hide.vpn"))
        self.hide_proxy = QRadioButton(t("hide.proxy"))
        self._hide_group = QButtonGroup(self)
        for button, mode in ((self.hide_off, "off"), (self.hide_vpn, "vpn"),
                             (self.hide_proxy, "proxy")):
            self._hide_group.addButton(button)
            button.setChecked(s.hide_mode == mode)
            row.addWidget(button)
        row.addStretch(1)
        col.addLayout(row)
        col.addSpacing(10)

        # VPN: подключение Windows.
        self.vpn_box = QWidget()
        vpn_col = QVBoxLayout(self.vpn_box)
        vpn_col.setContentsMargins(CHECK_INDENT, 0, 0, 0)
        vpn_col.setSpacing(4)
        vpn_row = QHBoxLayout()
        vpn_row.addWidget(_label(t("hide.vpn_label")))
        self.vpn_combo = QComboBox()
        self.vpn_combo.setMinimumWidth(240)
        # Список подключений Windows запрашивается, только когда нужен (режим «Через VPN»).
        self._adapter_names: dict[str, str] | None = None
        if s.vpn_adapter:
            name = s.vpn_adapter_name or s.vpn_adapter
            self.vpn_combo.addItem(name, s.vpn_adapter)
        # Ничего не выбрано, пока человек не выберет: иначе подставилось бы первое подключение.
        self.vpn_combo.setCurrentIndex(0 if s.vpn_adapter else -1)
        vpn_row.addWidget(self.vpn_combo)
        vpn_row.addStretch(1)
        vpn_col.addLayout(vpn_row)
        self.vpn_error = _label(t("hide.vpn_none"), "hint-bad")
        vpn_col.addWidget(self.vpn_error)
        vpn_hint = _hint(t("hide.vpn_hint"))
        vpn_hint.setWordWrap(True)
        vpn_col.addWidget(vpn_hint)
        col.addWidget(self.vpn_box)

        # Прокси SOCKS5.
        self.proxy_box = QWidget()
        proxy_col = QVBoxLayout(self.proxy_box)
        proxy_col.setContentsMargins(CHECK_INDENT, 0, 0, 0)
        proxy_col.setSpacing(4)
        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)
        self.proxy_host_edit = QLineEdit(s.proxy_host)
        self.proxy_port_edit = QLineEdit(str(s.proxy_port) if s.proxy_port else "")
        self.proxy_port_edit.setFixedWidth(80)
        self.proxy_user_edit = QLineEdit(s.proxy_user)
        self.proxy_password_edit = QLineEdit()
        self.proxy_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        # Пароль не показывается: поле пустое, пока его не меняли (тогда остаётся прежний шифр).
        self._password_readable = secret.unprotect(s.proxy_password) is not None
        if s.proxy_password and self._password_readable:
            self.proxy_password_edit.setPlaceholderText("••••••")
        grid.addWidget(_label(t("hide.proxy_host")), 0, 0)
        grid.addWidget(self.proxy_host_edit, 0, 1)
        grid.addWidget(_label(t("hide.proxy_port")), 0, 2)
        grid.addWidget(self.proxy_port_edit, 0, 3)
        grid.addWidget(_label(t("hide.proxy_user")), 1, 0)
        grid.addWidget(self.proxy_user_edit, 1, 1)
        grid.addWidget(_label(t("hide.proxy_password")), 1, 2)
        grid.addWidget(self.proxy_password_edit, 1, 3)
        grid.setColumnStretch(1, 1)
        proxy_col.addLayout(grid)
        self.proxy_password_hint = _label(t("hide.proxy_password_again"), "hint-bad")
        self.proxy_password_hint.setVisible(bool(s.proxy_password) and not self._password_readable)
        proxy_col.addWidget(self.proxy_password_hint)
        self.proxy_error = _label(t("hide.proxy_error"), "hint-bad")
        proxy_col.addWidget(self.proxy_error)
        check_row = QHBoxLayout()
        self.proxy_check_button = QPushButton(t("hide.check"))
        self.proxy_check_button.setAutoDefault(False)
        self.proxy_check_button.clicked.connect(self._run_proxy_check)
        check_row.addWidget(self.proxy_check_button)
        self.proxy_result_label = _hint("")
        self.proxy_result_label.setWordWrap(True)
        check_row.addWidget(self.proxy_result_label, 1)
        proxy_col.addLayout(check_row)
        col.addWidget(self.proxy_box)

        col.addSpacing(12)
        self.anon_check = QCheckBox(t("hide.anonymous"))
        self.anon_check.setChecked(s.anonymous_mode)
        self.expert_hints["anonymous"] = self._check_with_hint(col, self.anon_check,
                                                               t("hide.anonymous_hint"))
        self._mapping_hint = _hint(t("hide.mapping_off"), CHECK_INDENT)
        col.addWidget(self._mapping_hint)

    def _hide_mode(self) -> str:
        if self.hide_vpn.isChecked():
            return "vpn"
        return "proxy" if self.hide_proxy.isChecked() else "off"

    def _fill_adapters(self) -> None:
        """Подключения Windows в списке (один раз за окно). Выбранное, которого сейчас нет, —
        с пометкой «нет подключения»."""
        if self._adapter_names is not None:
            return
        chosen = self.vpn_combo.currentData()
        adapters = self._list_adapters()
        self._adapter_names = {a.guid: a.name for a in adapters}
        self.vpn_combo.blockSignals(True)
        try:
            self.vpn_combo.clear()
            for a in adapters:
                self.vpn_combo.addItem(a.name, a.guid)
            if chosen is not None and chosen not in self._adapter_names:
                name = self._s.vpn_adapter_name or chosen
                self.vpn_combo.addItem(t("hide.vpn_missing", name=name), chosen)
            self.vpn_combo.setCurrentIndex(self.vpn_combo.findData(chosen)
                                           if chosen is not None else -1)
        finally:
            self.vpn_combo.blockSignals(False)

    def _on_hide_mode(self, *_) -> None:
        mode = self._hide_mode()
        if mode == "vpn":
            self._fill_adapters()
        self.vpn_box.setVisible(mode == "vpn")
        self.proxy_box.setVisible(mode == "proxy")
        # Проброс порта и поиск в домашней сети не нужны и могут выдать адрес.
        hidden = mode != "off"
        for check in (self.upnp_check, self.lsd_check):
            check.setEnabled(not hidden)
        self._mapping_hint.setVisible(hidden)
        self._validate()

    def _proxy_port(self) -> int | None:
        text = self.proxy_port_edit.text().strip()
        if not text.isascii() or not text.isdigit():
            return None
        port = int(text)
        return port if PROXY_PORT_MIN <= port <= PROXY_PORT_MAX else None

    def _proxy_password(self) -> str:
        """Шифр пароля для `Settings`: новый, если поле меняли; иначе прежний (нечитаемый —
        пустой)."""
        typed = self.proxy_password_edit.text()
        if typed:
            return secret.protect(typed)
        return self._s.proxy_password if self._password_readable else ""

    def _run_proxy_check(self) -> None:
        port = self._proxy_port()
        host = self.proxy_host_edit.text().strip()
        if not host or port is None:
            self.proxy_result_label.setText(t("hide.proxy_error"))
            return
        user = self.proxy_user_edit.text().strip()
        password = self.proxy_password_edit.text() or (
            secret.unprotect(self._s.proxy_password) or "")
        self.proxy_check_button.setEnabled(False)
        self.proxy_result_label.setText(t("hide.checking"))
        check = self._check_proxy
        run_in_background(lambda: check(host, port, user, password), self,
                          self._on_proxy_checked, name="proxy-check")

    def _on_proxy_checked(self, result: ProxyCheck) -> None:
        self.proxy_check_button.setEnabled(True)
        self.proxy_result_label.setText(proxy_result_text(result))

    def _build_actions(self) -> QFrame:
        footer = QFrame()
        footer.setProperty("role", "footer")
        row = QHBoxLayout(footer)
        row.setContentsMargins(20, 12, 20, 12)
        row.setSpacing(8)
        row.addStretch(1)
        # Порядок как во всём приложении (макет): «Отмена» слева, главная кнопка справа.
        # Enter — «Сохранить» (кнопка по умолчанию), Esc и крестик — «Отмена» (reject).
        self.cancel_button = QPushButton(t("button.cancel"))
        self.cancel_button.setAutoDefault(False)
        self.cancel_button.clicked.connect(self.reject)
        self.save_button = QPushButton(t("settings.save"))
        self.save_button.setProperty("primary", True)
        self.save_button.setDefault(True)
        self.save_button.clicked.connect(self.accept)
        row.addWidget(self.cancel_button)
        row.addWidget(self.save_button)
        return footer

    # --- вид окна ---

    def _on_theme(self) -> None:
        """Тема или размер текста сменились (в том числе предпросмотром из этого окна)."""
        k = text_scale(self)
        self._nav_frame.setFixedWidth(round(NAV_WIDTH * k))
        self.pages.setMinimumHeight(round(MIN_HEIGHT * k))
        for tile in self.theme_tiles.values():
            tile.updateGeometry()
            tile.update()
        for swatch in self.accent_swatches.values():
            swatch.updateGeometry()
            swatch.update()
        self._update_limits()

    def _mark_text_size(self) -> None:
        """Выбранный размер текста — главной кнопкой, как в макете."""
        for button in (self.normal_button, self.large_button):
            if bool(button.property("primary")) != button.isChecked():
                button.setProperty("primary", button.isChecked())
                button.style().unpolish(button)
                button.style().polish(button)

    # --- внешний вид: предпросмотр ---

    @staticmethod
    def _look(s: Settings) -> tuple[str, str, bool]:
        return s.theme, s.accent, s.large_text

    def _chosen(self, buttons: dict, default: str) -> str:
        return next((key for key, b in buttons.items() if b.isChecked()), default)

    def _appearance(self) -> Settings:
        """Исходные настройки с выбранными темой, акцентом и размером текста."""
        return replace(self._s,
                       theme=self._chosen(self.theme_tiles, self._s.theme),
                       accent=self._chosen(self.accent_swatches, self._s.accent),
                       large_text=self.large_button.isChecked())

    def _on_look_toggled(self, checked: bool) -> None:
        # В группе снятие одной кнопки и выбор другой — два сигнала; хватает второго.
        if not checked:
            return
        self._mark_text_size()
        candidate = self._appearance()
        for tile in self.theme_tiles.values():
            tile.set_accent(candidate.accent)
        look = self._look(candidate)
        if look != self._shown:
            self._shown = look
            self._preview(candidate)

    def reject(self) -> None:
        if self._shown != self._look(self._s):
            self._shown = self._look(self._s)
            self._preview(self._s)
        super().reject()

    # --- скорость ---

    def _limit_kib(self, check: QCheckBox, spin: QDoubleSpinBox, shown: float,
                   original: int) -> int:
        if not check.isChecked():
            return 0
        # Поле не трогали — лимит прежний до КиБ (в поле он округлён до 0,1 МБ/с).
        if original > 0 and spin.value() == shown:
            return original
        return max(1, round(spin.value() * KIB_PER_MB))

    def _update_limits(self) -> None:
        if not hasattr(self, "_down_shown"):
            return
        rows = [(self.down_check, self.down_spin, self.down_hint, self._down_shown,
                 self._s.download_limit_kib),
                (self.up_check, self.up_spin, self.up_hint, self._up_shown,
                 self._s.upload_limit_kib)]
        if hasattr(self, "_quiet_up_shown"):
            rows += [(self.quiet_down_check, self.quiet_down_spin, self.quiet_down_hint,
                      self._quiet_down_shown, self._s.quiet_down_kib),
                     (self.quiet_up_check, self.quiet_up_spin, self.quiet_up_hint,
                      self._quiet_up_shown, self._s.quiet_up_kib)]
        for check, spin, hint, shown, original in rows:
            spin.setEnabled(check.isChecked())
            if check.isChecked():
                hint.setText(format_bits(self._limit_kib(check, spin, shown, original) * 1024))
            else:
                hint.setText(t("settings.no_limit"))

    # --- порт ---

    def _port(self) -> int | None:
        """Введённый порт; 0 — выбрать автоматически; None — значение недопустимо."""
        text = self.port_edit.text().strip()
        if not text:
            return 0 if self._s.listen_port == 0 else None
        if not text.isascii() or not text.isdigit():
            return None
        port = int(text)
        if port == 0:
            return 0
        return port if PORT_MIN <= port <= PORT_MAX else None

    def _validate(self) -> None:
        port_ok = self._port() is not None
        self.port_error.setVisible(not port_ok)
        if not hasattr(self, "hide_off"):
            self.save_button.setEnabled(port_ok)
            return
        mode = self._hide_mode()
        vpn_ok = mode != "vpn" or self.vpn_combo.currentData() is not None
        proxy_ok = mode != "proxy" or (bool(self.proxy_host_edit.text().strip())
                                       and self._proxy_port() is not None)
        self.vpn_error.setVisible(not vpn_ok)
        self.proxy_error.setVisible(not proxy_ok)
        self.save_button.setEnabled(port_ok and vpn_ok and proxy_ok)

    # --- действия ---

    def _browse(self) -> None:
        path = QFileDialog.getExistingDirectory(self, t("settings.dir"), self.dir_edit.text())
        if path:
            self.dir_edit.setText(path)

    def _message(self, text: str) -> None:
        QMessageBox.information(self, APP_NAME, text)

    def _associate(self) -> None:
        command = self._launch()
        try:
            self._register(command)
        except OSError as e:
            self._info(t("assoc.failed", error=e))
            return
        # Выбор приложений нужен, только если .torrent всё ещё открывает другая программа.
        if self._is_default(command):
            self._info(t("assoc.already", app=APP_NAME))
            return
        self._info(t("assoc.done", app=APP_NAME))
        try:
            self._open_default_apps()
        except OSError as e:
            self._info(t("assoc.settings_failed", error=e))

    def value(self) -> Settings:
        port = self._port()
        look = self._appearance()
        return replace(
            self._s,
            download_dir=self.dir_edit.text().strip() or self._s.download_dir,
            download_limit_kib=self._limit_kib(self.down_check, self.down_spin,
                                               self._down_shown, self._s.download_limit_kib),
            upload_limit_kib=self._limit_kib(self.up_check, self.up_spin, self._up_shown,
                                             self._s.upload_limit_kib),
            listen_port=self._s.listen_port if port is None else port,
            encryption=self.enc_combo.currentData(),
            enable_dht=self.dht_check.isChecked(),
            enable_lsd=self.lsd_check.isChecked(),
            enable_upnp=self.upnp_check.isChecked(),
            close_to_tray=self.tray_check.isChecked(),
            create_subfolder=self.subfolder_check.isChecked(),
            auto_check_updates=self.update_check.isChecked(),
            max_active_downloads=self.max_dl_spin.value(),
            max_active_seeds=self.max_seed_spin.value(),
            max_active_total=self.max_total_spin.value(),
            theme=look.theme,
            accent=look.accent,
            large_text=look.large_text,
            language=self.language_combo.currentData(),
            **self._hide_values(),
            **self._quiet_values(),
            keep_awake=self.keep_awake_check.isChecked(),
            incomplete_dir=_folder_value(self.incomplete_check, self.incomplete_edit),
            watch_dir=_folder_value(self.watch_check, self.watch_edit),
            categories=self._category_values(),
            seed_limit=self.seed_limit_combo.currentData(),
            seed_after="remove" if self.seed_after_remove.isChecked() else "pause",
        )

    def _hide_values(self) -> dict:
        mode = self._hide_mode()
        s = self._s
        values: dict = {"hide_mode": mode, "anonymous_mode": self.anon_check.isChecked()}
        guid = self.vpn_combo.currentData()
        if guid is not None:
            values["vpn_adapter"] = guid
            values["vpn_adapter_name"] = (self._adapter_names or {}).get(guid,
                                                                        s.vpn_adapter_name)
        host = self.proxy_host_edit.text().strip()
        port = self._proxy_port()
        if mode == "proxy" or host:
            values |= {"proxy_host": host, "proxy_port": port or 0,
                       "proxy_user": self.proxy_user_edit.text().strip(),
                       "proxy_password": self._proxy_password()}
        return values
