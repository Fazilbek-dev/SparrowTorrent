"""Главное окно: панель действий, фильтры слева, карточки торрентов, панель подробностей и
строка состояния — по разделу «Главное окно (по макету)» спецификации и `mockup.html`."""

from __future__ import annotations

import base64
import logging
import os
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, replace

from PySide6.QtCore import (
    QByteArray,
    QItemSelectionModel,
    QMargins,
    QModelIndex,
    QPoint,
    QRect,
    QSize,
    Qt,
    QTimer,
)
from PySide6.QtGui import QAction, QColor, QFont, QFontMetrics, QGuiApplication, QPainter
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from torrentclient import APP_NAME, __version__, disk
from torrentclient.args import AddRequest
from torrentclient.engine import (
    AlreadyAddedError,
    Engine,
    Event,
    TorrentFinished,
    read_torrent,
)
from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui import icons
from torrentclient.ui.add_dialog import AddTorrentDialog
from torrentclient.ui.details import DetailsPanel
from torrentclient.ui.formatting import format_bits, format_rate, format_speed
from torrentclient.ui.remove_flow import RemoveFlow
from torrentclient.ui.settings_dialog import SettingsDialog
from torrentclient.ui.sidebar import FilterSidebar
from torrentclient.ui.theme import Palette, ThemeManager, accent_ink, theme_manager
from torrentclient.ui.torrent_list import TorrentListModel, TorrentListView, TorrentProxy, readable
from torrentclient.ui.tray import Tray, app_icon
from torrentclient.ui.update_flow import UpdateController
from torrentclient.ui.widgets import BASE_PX, IconTextButton, pixel_size, text_scale
from torrentclient.ui.wording import (
    CONNECTION_LABEL,
    EMPTY_HINT,
    EMPTY_TITLE,
    LIMIT_TIP,
    NO_INCOMING_TIP,
    NOTHING_FOUND,
    OFFLINE_TIP,
    SORT_LABEL,
    free_space_text,
)

log = logging.getLogger(__name__)

REFRESH_MS = 1000
FREE_SPACE_MS = 10_000
# Размер окна при первом запуске (`.window` макета).
DEFAULT_SIZE = QSize(1180, 720)
# Запас на рамку и заголовок окна: до показа окна их размер ещё неизвестен.
_FRAME_MARGINS = QMargins(8, 32, 8, 8)
# Сколько секунд без связи считается «Подключаемся…», прежде чем «Нет сети».
CONNECTING_SECONDS = 30.0
# Сколько секунд после запуска не ждать входящих подключений.
INCOMING_GRACE_SECONDS = 120.0
# Одинаковый запрос, пришедший вскоре после уже обработанного (повторная отправка из второй
# копии программы), не открывает диалог снова, а только выделяет торрент, секунды.
DUPLICATE_SECONDS = 10.0
SOURCE_URL = "https://github.com/Fazilbek-dev/TorrentClient"
ICON_PX = 17

# Быстрый выбор лимита скорости из строки состояния, КиБ/с.
_LIMIT_PRESETS = [50, 100, 250, 500, 1024, 2048, 5120, 10240]


def _limit(kib: int) -> str:
    """Подпись лимита: «1,0 МБ/с ≈ 8,4 Мбит/с»."""
    bps = kib * 1024
    return f"{format_speed(bps)} {format_bits(bps)}"


def _speed_text(arrow: str, bps: int, limit_kib: int) -> str:
    """«↓ 4,0 МБ/с ≈ 34 Мбит/с (лимит 5,0 МБ/с)»."""
    parts = [f"{arrow} {format_rate(bps)}"]
    bits = format_bits(bps)
    if bits:
        parts.append(bits)
    if limit_kib > 0:
        parts.append(f"(лимит {format_speed(limit_kib * 1024)})")
    return " ".join(parts)


def _request_key(req: AddRequest) -> tuple[str, str]:
    if req.kind == "file":
        return req.kind, os.path.normcase(os.path.abspath(req.value))
    return req.kind, req.value.strip()


def _dropped_torrents(mime) -> list[str]:
    if not mime.hasUrls():
        return []
    paths = [os.path.normpath(u.toLocalFile()) for u in mime.urls() if u.isLocalFile()]
    return [p for p in paths if p.lower().endswith(".torrent") and os.path.isfile(p)]


@dataclass
class _Handled:
    """Чем закончилась обработка запроса: когда и с каким торрентом (None — отмена или ошибка)."""
    finished: float
    tid: str | None


# --- Положение окна ---

def _available_screens() -> tuple[list[QRect], QRect]:
    """Доступные области всех экранов и основного."""
    screens = [s.availableGeometry() for s in QGuiApplication.screens()]
    primary = QGuiApplication.primaryScreen()
    if primary is not None:
        return screens, primary.availableGeometry()
    return screens, screens[0] if screens else QRect(QPoint(0, 0), DEFAULT_SIZE)


def _centered(size: QSize, area: QRect) -> QRect:
    """Окно размера `size` (не больше экрана) по центру `area` вместе с рамкой."""
    inner = area.marginsRemoved(_FRAME_MARGINS)
    rect = QRect(QPoint(0, 0), size.boundedTo(inner.size()))
    rect.moveCenter(inner.center())
    return rect


def fit_on_screens(rect: QRect, screens: list[QRect], primary: QRect) -> QRect:
    """`rect`, если окно видно хоть на одном экране; иначе — по центру основного экрана."""
    if any(s.intersects(rect) for s in screens):
        return rect
    return _centered(rect.size(), primary)


# --- Строка состояния ---

class ConnectionStatus:
    """Связь с сетью по признакам движка (`update` раз в секунду):

    - «Подключаемся…» — связи нет меньше 30 с (в том числе первые 30 с после запуска);
    - «Нет сети» — дольше 30 с нет ни узлов поиска, ни участников;
    - «Подключено к сети» — связь есть, и есть входящие подключения или с запуска прошло меньше
      120 с;
    - «Нет входящих подключений…» — связь есть, а входящих нет дольше 120 с.
    """

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._start = clock()
        self._offline_since: float | None = self._start

    def update(self, connected: bool, incoming: bool) -> str:
        now = self._clock()
        if not connected:
            if self._offline_since is None:
                self._offline_since = now
            return "offline" if now - self._offline_since > CONNECTING_SECONDS else "connecting"
        self._offline_since = None
        if incoming or now - self._start < INCOMING_GRACE_SECONDS:
            return "online"
        return "no_incoming"


# Цвет точки и текста по состоянию связи (поле палитры).
_LIGHT_TONE = {"online": "good", "no_incoming": "warn", "offline": "bad", "connecting": "faint"}


class StatusLight(QWidget):
    """«● Подключено к сети»: цветная точка 7 px и текст цвета состояния (`.online` макета)."""

    DOT = 7
    GAP = 6

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._kind = "connecting"
        self._text = ""
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        theme_manager().changed.connect(self.update)

    def text(self) -> str:
        return self._text

    def kind(self) -> str:
        return self._kind

    def set_state(self, kind: str, text: str, tip: str) -> None:
        if (kind, text, tip) == (self._kind, self._text, self.toolTip()):
            return
        self._kind, self._text = kind, text
        self.setToolTip(tip)
        self.updateGeometry()
        self.update()

    def _font(self) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(round(pixel_size(self.font()) * 11 / BASE_PX))
        return f

    def sizeHint(self) -> QSize:
        fm = QFontMetrics(self._font())
        return QSize(self.DOT + self.GAP + fm.horizontalAdvance(self._text) + 1, fm.height())

    def colors(self, p: Palette) -> tuple[str, str]:
        """(цвет точки, цвет текста)."""
        tone = getattr(p, _LIGHT_TONE[self._kind])
        text = p.muted if self._kind == "connecting" else readable(tone, p.surface, p.dark)
        return tone, text

    def paintEvent(self, event) -> None:
        dot, text = self.colors(theme_manager().palette())
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(dot))
        top = (self.height() - self.DOT) / 2
        painter.drawEllipse(0, top, self.DOT, self.DOT)
        painter.setFont(self._font())
        painter.setPen(QColor(text))
        painter.drawText(self.rect().adjusted(self.DOT + self.GAP, 0, 0, 0),
                         Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._text)
        painter.end()

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == event.Type.FontChange:
            self.updateGeometry()


class SearchEdit(QLineEdit):
    """Поле «Поиск по названию»: обычно 205 px (`.search` макета), в тесном окне — уже."""

    WIDTH = 205
    MIN_WIDTH = 120

    def sizeHint(self) -> QSize:
        return QSize(round(self.WIDTH * text_scale(self)), super().sizeHint().height())

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == event.Type.FontChange:
            self.setMinimumWidth(round(self.MIN_WIDTH * text_scale(self)))
            self.updateGeometry()


def _appearance(s: Settings) -> tuple:
    """Настройки, от которых зависит тема."""
    return s.theme, s.accent, s.large_text


class MainWindow(QMainWindow):
    def __init__(self, engine: Engine, storage: Storage, settings: Settings,
                 theme: ThemeManager | None = None) -> None:
        super().__init__()
        self._engine = engine
        self._storage = storage
        self._settings = settings
        self._theme = theme
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(app_icon())

        self.model = TorrentListModel(self)
        self.proxy = TorrentProxy(self)
        self.proxy.setSourceModel(self.model)
        self.proxy.set_sort(settings.sort_mode)

        self.remove_flow = RemoveFlow(engine, self)
        self._queue: deque[tuple[AddRequest, float]] = deque()
        self._handling = False
        self._handled: dict[tuple[str, str], _Handled] = {}
        self._quitting = False
        # Кнопки со значками: (кнопка, имя значка, на акцентной заливке ли).
        self._icon_buttons: list[tuple[IconTextButton, str, bool]] = []

        self._create_actions()
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._create_toolbar())
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        self.sidebar = FilterSidebar()
        self.sidebar.filter_changed.connect(self._on_filter_changed)
        body.addWidget(self.sidebar)
        self.details = DetailsPanel(engine)
        self.splitter = QSplitter(Qt.Orientation.Vertical)
        self.splitter.addWidget(self._create_cards_page())
        self.details_frame = self._wrap_details()
        self.splitter.addWidget(self.details_frame)
        # Карточкам — больше места (в макете список не меньше 435 px), подробностям — остальное.
        self.splitter.setStretchFactor(0, 7)
        self.splitter.setStretchFactor(1, 3)
        self.splitter.setSizes([440, 190])
        # Панель подробностей можно свернуть разделителем, список — нет.
        self.splitter.setCollapsible(0, False)
        self.splitter.setCollapsible(1, True)
        body.addWidget(self.splitter, 1)
        root.addLayout(body, 1)
        self.setCentralWidget(central)
        self.setAcceptDrops(True)
        self._create_status_bar()

        selection = self.torrent_list.selectionModel()
        selection.selectionChanged.connect(self._on_selection_changed)
        selection.currentRowChanged.connect(lambda *_: self._refresh_details())
        for signal in (self.proxy.rowsInserted, self.proxy.rowsRemoved, self.proxy.modelReset,
                       self.proxy.layoutChanged):
            signal.connect(self._update_stack)

        self.tray = Tray(self, engine)
        self.updates = UpdateController(self, get_settings=lambda: self._settings,
                                        save_settings=self._apply_settings)
        self.updates.busy_changed.connect(lambda busy: self.act_check_updates.setEnabled(not busy))
        self.updates.start_auto()

        theme_manager().changed.connect(self._on_theme)
        self._sync_sizes()
        self._restore_geometry()

        self.connection = ConnectionStatus()
        self.timer = QTimer(self)
        self.timer.setInterval(REFRESH_MS)
        self.timer.timeout.connect(self._tick)
        self.timer.start()
        self.free_timer = QTimer(self)
        self.free_timer.setInterval(FREE_SPACE_MS)
        self.free_timer.timeout.connect(self._refresh_free_space)
        self.free_timer.start()
        self._tick()
        self._refresh_free_space()
        self._update_actions()
        self._update_stack()

    # --- построение ---

    def _create_actions(self) -> None:
        self.act_add_file = QAction("Добавить торрент…", self)
        self.act_add_magnet = QAction("Добавить magnet-ссылку…", self)
        self.act_resume = QAction("Продолжить", self)
        self.act_pause = QAction("Пауза", self)
        self.act_remove = QAction("Удалить…", self)
        self.act_recheck = QAction("Проверить файлы", self)
        self.act_open_folder = QAction("Открыть папку", self)
        self.act_settings = QAction("Настройки…", self)
        self.act_check_updates = QAction("Проверить обновления…", self)
        self.act_about = QAction("О программе", self)
        self.act_exit = QAction("Выход", self)
        self.act_add_file.triggered.connect(self._add_file)
        self.act_add_magnet.triggered.connect(self._add_magnet)
        self.act_resume.triggered.connect(lambda: self._engine.resume(self.selected_tids()))
        self.act_pause.triggered.connect(lambda: self._engine.pause(self.selected_tids()))
        self.act_remove.triggered.connect(lambda: self.remove_flow.start(self.selected_tids()))
        self.act_recheck.triggered.connect(lambda: self._engine.recheck(self.selected_tids()))
        self.act_open_folder.triggered.connect(self._open_folder)
        self.act_settings.triggered.connect(self.open_settings)
        self.act_check_updates.triggered.connect(lambda: self.updates.check_now())
        self.act_about.triggered.connect(self.show_about)
        self.act_exit.triggered.connect(self.quit_app)
        # Действия над выделенными торрентами: доступны, только когда что-то выделено.
        self._selection_actions = [self.act_resume, self.act_pause, self.act_remove,
                                   self.act_recheck, self.act_open_folder]

        # Строки меню нет (в макете её нет): эти пункты — в меню шестерёнки.
        self.gear_menu = QMenu(self)
        self.gear_menu.addActions([self.act_settings, self.act_check_updates, self.act_about])
        self.gear_menu.addSeparator()
        self.gear_menu.addAction(self.act_exit)

    def _action_button(self, action: QAction, text: str, icon_name: str,
                       primary: bool = False) -> IconTextButton:
        """Кнопка со значком и текстом, которая запускает `action` и доступна вместе с ним."""
        button = IconTextButton(text)
        if primary:
            button.setProperty("primary", True)
        button.clicked.connect(action.trigger)
        button.setEnabled(action.isEnabled())
        action.changed.connect(lambda b=button, a=action: b.setEnabled(a.isEnabled()))
        self._icon_buttons.append((button, icon_name, primary))
        return button

    def _create_toolbar(self) -> QFrame:
        bar = QFrame()
        bar.setProperty("role", "toolbar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)
        self.add_button = self._action_button(self.act_add_file, "Добавить торрент", "add",
                                              primary=True)
        self.magnet_button = self._action_button(self.act_add_magnet, "Magnet-ссылка", "magnet")
        self.resume_button = self._action_button(self.act_resume, "Продолжить", "play")
        self.pause_button = self._action_button(self.act_pause, "Пауза", "pause")
        self.remove_button = self._action_button(self.act_remove, "Удалить", "trash")
        layout.addWidget(self.add_button)
        layout.addWidget(self.magnet_button)
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFixedHeight(20)
        layout.addSpacing(2)
        layout.addWidget(sep)
        layout.addSpacing(2)
        layout.addWidget(self.resume_button)
        layout.addWidget(self.pause_button)
        layout.addWidget(self.remove_button)
        layout.addStretch(1)

        self.search_edit = SearchEdit()
        self.search_edit.setMinimumWidth(SearchEdit.MIN_WIDTH)
        self.search_edit.setPlaceholderText("Поиск по названию")
        self._search_icon = self.search_edit.addAction(
            icons.icon("search", theme_manager().palette().faint),
            QLineEdit.ActionPosition.LeadingPosition)
        self.search_edit.textChanged.connect(self._on_search_changed)
        layout.addWidget(self.search_edit)

        self.gear_button = IconTextButton()
        self.gear_button.setProperty("iconOnly", True)
        self.gear_button.setToolTip("Настройки и меню")
        self.gear_button.setAccessibleName("Настройки и меню")
        self.gear_button.clicked.connect(self._show_gear_menu)
        self._icon_buttons.append((self.gear_button, "gear", False))
        layout.addWidget(self.gear_button)
        return bar

    def _create_cards_page(self) -> QFrame:
        page = QFrame()
        page.setProperty("role", "page")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sort_bar = QWidget()
        header = QHBoxLayout(self.sort_bar)
        header.setContentsMargins(14, 10, 14, 0)
        header.setSpacing(6)
        header.addStretch(1)
        sort_label = QLabel("Сортировка:")
        sort_label.setProperty("role", "small")
        self.sort_combo = QComboBox()
        self.sort_combo.setProperty("compact", True)
        for key, text in SORT_LABEL.items():
            self.sort_combo.addItem(text, key)
        self.sort_combo.setCurrentIndex(max(0, self.sort_combo.findData(self.proxy.sort_mode())))
        self.sort_combo.currentIndexChanged.connect(self._on_sort_changed)
        sort_label.setBuddy(self.sort_combo)
        header.addWidget(sort_label)
        header.addWidget(self.sort_combo)
        layout.addWidget(self.sort_bar)

        self.cards_stack = QStackedWidget()
        self.list_page = QWidget()
        list_layout = QVBoxLayout(self.list_page)
        # Вместе с полями самого списка — 14 px от краёв, как `.cards` макета.
        list_layout.setContentsMargins(6, 2, 6, 6)
        self.torrent_list = TorrentListView()
        self.torrent_list.setModel(self.proxy)
        list_layout.addWidget(self.torrent_list)
        self.empty_state = self._create_empty_state()
        self.not_found = self._create_not_found()
        for w in (self.list_page, self.empty_state, self.not_found):
            self.cards_stack.addWidget(w)
        layout.addWidget(self.cards_stack, 1)
        return page

    def _create_empty_state(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(0)
        layout.addStretch(1)
        self._empty_icon = QLabel()
        self._empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._empty_icon)
        layout.addSpacing(18)
        title = QLabel(EMPTY_TITLE)
        title.setProperty("role", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addSpacing(18)
        self.empty_add_button = self._action_button(self.act_add_file, "Добавить торрент", "add",
                                                    primary=True)
        layout.addWidget(self.empty_add_button, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addSpacing(10)
        hint = QLabel(EMPTY_HINT)
        hint.setProperty("role", "muted")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)
        layout.addStretch(1)
        return page

    def _create_not_found(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(0)
        layout.addStretch(1)
        self._not_found_icon = QLabel()
        self._not_found_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._not_found_icon)
        layout.addSpacing(10)
        label = QLabel(NOTHING_FOUND)
        label.setProperty("role", "muted")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        layout.addStretch(1)
        return page

    def _wrap_details(self) -> QFrame:
        frame = QFrame()
        frame.setProperty("role", "panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.addWidget(self.details)
        return frame

    def context_menu(self) -> QMenu:
        """Контекстное меню: кнопки панели над выделенными плюс «Открыть папку»."""
        menu = QMenu(self)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        menu.addActions([self.act_resume, self.act_pause, self.act_remove])
        menu.addSeparator()
        menu.addActions([self.act_recheck, self.act_open_folder])
        return menu

    def _create_status_bar(self) -> None:
        bar = self.statusBar()
        bar.setSizeGripEnabled(False)
        box = QWidget()
        layout = QHBoxLayout(box)
        # Поля и промежутки — с учётом полей подписей и кнопок из QSS (6 px по бокам): текст
        # начинается в 14 px от края, между частями 18 px (`.statusbar` макета).
        layout.setContentsMargins(12, 0, 6, 0)
        layout.setSpacing(6)
        self.conn_light = StatusLight()
        layout.addWidget(self.conn_light)
        layout.addSpacing(6)
        self.down_label = QPushButton()
        self.up_label = QPushButton()
        for button, kind in ((self.down_label, "down"), (self.up_label, "up")):
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setToolTip(LIMIT_TIP)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.clicked.connect(lambda _=False, k=kind, b=button: self.show_speed_limit_menu(k, b))
            layout.addWidget(button)
        layout.addStretch(1)
        self.free_label = QLabel()
        layout.addWidget(self.free_label)
        bar.addWidget(box, 1)

    def _sync_sizes(self) -> None:
        """Размеры значков, кнопки-шестерёнки и поиска — от размера текста."""
        k = text_scale(self.magnet_button)
        side = round(ICON_PX * k)
        for button, _, _ in self._icon_buttons:
            button.setIconSize(QSize(side, side))
        height = self.magnet_button.sizeHint().height()
        self.gear_button.setFixedSize(height, height)
        self.search_edit.setMinimumWidth(round(SearchEdit.MIN_WIDTH * k))
        self._apply_icons()

    def _apply_icons(self) -> None:
        p = theme_manager().palette()
        for button, name, primary in self._icon_buttons:
            color = accent_ink(p) if primary else p.text
            button.setIcon(icons.icon(name, color, button.iconSize().width()))
        self._search_icon.setIcon(icons.icon("search", p.faint))
        dpr = self.devicePixelRatioF()
        empty = app_icon().pixmap(QSize(72, 72), dpr)
        self._empty_icon.setPixmap(empty)
        self._not_found_icon.setPixmap(icons.pixmap("search", p.faint, 28, dpr))

    def _on_theme(self) -> None:
        self._sync_sizes()
        self.conn_light.update()

    # --- обновление ---

    def _tick(self) -> None:
        self._on_events(self._engine.poll())
        self.model.update(self._engine.torrents())
        self.sidebar.set_counts(self.proxy.counts())
        self._update_stack()
        self._refresh_details()
        self._refresh_status()

    def _on_events(self, events: list[Event]) -> None:
        """Все события движка проходят здесь."""
        for ev in events:
            log.debug("Событие движка: %s", ev)
            self.remove_flow.on_event(ev)
            if isinstance(ev, TorrentFinished):
                self.tray.notify_finished(ev.name)

    def _refresh_details(self) -> None:
        row = self._details_row()
        self.details.set_torrent(self.model.view_at(row) if row is not None else None)

    def _refresh_status(self) -> None:
        down, up = self._engine.totals()
        self.tray.update_tooltip(down, up)
        self.sidebar.set_speeds(down, up)
        s = self._settings
        self.down_label.setText(_speed_text("↓", down, s.download_limit_kib))
        self.up_label.setText(_speed_text("↑", up, s.upload_limit_kib))
        connected = (self._engine.dht_nodes() > 0
                     or any(v.seeds + v.peers > 0 for v in self.model.views()))
        kind = self.connection.update(connected, self._engine.has_incoming())
        if kind == "no_incoming":
            tip = NO_INCOMING_TIP.format(port=self._engine.listen_port())
        elif kind == "offline":
            tip = OFFLINE_TIP
        else:
            tip = ""
        self.conn_light.set_state(kind, CONNECTION_LABEL[kind], tip)

    def _refresh_free_space(self) -> None:
        path = self._settings.download_dir
        free = disk.free_space(path)
        self.free_label.setText("" if free is None else free_space_text(disk.drive_label(path), free))
        self.free_label.setToolTip(path)

    def _update_stack(self, *_) -> None:
        """Список, заглушка «Здесь появятся ваши загрузки» или «Ничего не найдено»."""
        if self.proxy.rowCount() > 0:
            page = self.list_page
        elif self.model.rowCount() == 0:
            page = self.empty_state
        else:
            page = self.not_found
        if self.cards_stack.currentWidget() is not page:
            self.cards_stack.setCurrentWidget(page)
        # Пока торрентов нет, порядок и подробности не нужны: остаётся одна заглушка.
        has_torrents = page is not self.empty_state
        self.sort_bar.setVisible(has_torrents)
        self.details_frame.setVisible(has_torrents)

    # --- фильтр, поиск, порядок ---

    def _on_filter_changed(self, key: str) -> None:
        self.proxy.set_filter(key)
        self._update_stack()

    def _on_search_changed(self, text: str) -> None:
        self.proxy.set_search(text)
        self._update_stack()

    def _on_sort_changed(self, index: int) -> None:
        mode = self.sort_combo.itemData(index)
        self.proxy.set_sort(mode)
        self._store_settings(replace(self._settings, sort_mode=mode), warn=False)

    # --- настройки, лимиты, закрытие ---

    def _store_settings(self, new: Settings, warn: bool = True) -> None:
        """Запоминает настройки и сохраняет их на диск."""
        self._settings = new
        try:
            self._storage.save_settings(new)
        except OSError:
            log.exception("Не удалось сохранить настройки")
            if warn:
                self._show_warning("Не удалось сохранить настройки на диск.")

    def _apply_settings(self, new: Settings) -> None:
        """Принимает новые настройки: сохраняет на диск, применяет к сессии (в том числе порт,
        он начинает слушаться сразу, перезапуск не нужен) и, если изменился вид, — тему."""
        old = self._settings
        self._store_settings(new)
        self._engine.apply_settings(new)
        if self._theme is not None and _appearance(old) != _appearance(new):
            self._theme.apply(new)
        self._refresh_status()
        self._refresh_free_space()

    def open_settings(self) -> None:
        dialog = SettingsDialog(self._settings, self)
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            new = dialog.value()
        finally:
            dialog.deleteLater()
        self._apply_settings(new)

    def _show_gear_menu(self) -> None:
        button, menu = self.gear_button, self.gear_menu
        pos = button.mapToGlobal(QPoint(button.width() - menu.sizeHint().width(),
                                        button.height() + 4))
        menu.popup(pos)

    def speed_limit_menu(self, kind: str) -> QMenu:
        """Меню быстрого выбора лимита: kind — «down» (загрузка) или «up» (отдача)."""
        field = "download_limit_kib" if kind == "down" else "upload_limit_kib"
        current = getattr(self._settings, field)
        menu = QMenu(self)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        values = sorted({*_LIMIT_PRESETS, current} - {0})
        for kib in [0, *values]:
            text = "Без ограничения" if kib == 0 else _limit(kib)
            act = menu.addAction(text)
            act.setData(kib)
            act.setCheckable(True)
            act.setChecked(kib == current)
            act.triggered.connect(lambda _=False, v=kib: self._set_limit(field, v))
            if kib == 0:
                menu.addSeparator()
        return menu

    def _set_limit(self, field: str, kib: int) -> None:
        self._apply_settings(replace(self._settings, **{field: kib}))

    def show_speed_limit_menu(self, kind: str, anchor: QWidget | None = None,
                              pos: QPoint | None = None) -> QMenu:
        menu = self.speed_limit_menu(kind)
        if pos is None and anchor is not None:
            pos = anchor.mapToGlobal(QPoint(0, 0))
            pos.setY(pos.y() - menu.sizeHint().height())
        menu.popup(pos or self.mapToGlobal(QPoint(0, 0)))
        return menu

    def show_about(self) -> None:
        QMessageBox.about(self, "О программе",
                          f"TorrentClient {__version__}\n\nИсходный код: {SOURCE_URL}")

    def quit_app(self) -> None:
        modal = QApplication.activeModalWidget()
        if modal is not None:
            # Выход из-под открытого диалога потерял бы его содержимое (отказ от настроек).
            self.bring_to_front()
            modal.raise_()
            modal.activateWindow()
            return
        self.save_window_geometry()
        self._quitting = True
        QApplication.quit()

    def closeEvent(self, event) -> None:
        if QGuiApplication.instance().isSavingSession():
            # Конец сеанса Windows: отказ закрыться отменил бы выход из системы.
            self.save_window_geometry()
            event.accept()
            return
        if self._settings.close_to_tray and self.tray.available and not self._quitting:
            event.ignore()
            self.save_window_geometry()
            self.hide()
            return
        event.accept()
        self.quit_app()

    # --- положение окна ---

    def save_window_geometry(self) -> None:
        """Запоминает положение, размер, монитор и «развёрнуто» в настройках."""
        data = self.saveGeometry().toBase64().data().decode("ascii")
        if data != self._settings.window_geometry:
            self._store_settings(replace(self._settings, window_geometry=data), warn=False)

    def _restore_geometry(self) -> None:
        """Положение окна из настроек; при первом запуске, при повреждённом значении и если окно
        оказалось вне всех экранов — по центру основного экрана."""
        restored = False
        data = self._settings.window_geometry
        if data:
            try:
                raw = base64.b64decode(data, validate=True)
            except ValueError:
                raw = b""
            restored = bool(raw) and self.restoreGeometry(QByteArray(raw))
            if not restored:
                log.warning("Сохранённое положение окна не прочитано, окно — по центру экрана")
        screens, primary = _available_screens()
        if not restored:
            self.setGeometry(_centered(DEFAULT_SIZE, primary))
            return
        fitted = fit_on_screens(self.geometry(), screens, primary)
        if fitted != self.geometry():
            self.setGeometry(fitted)

    # --- выделение ---

    def _selected_source_rows(self) -> list[int]:
        rows = sorted(self.torrent_list.selectionModel().selectedRows(), key=lambda i: i.row())
        return [self.proxy.mapToSource(i).row() for i in rows]

    def selected_tids(self) -> list[str]:
        return [self.model.tid_at(r) for r in self._selected_source_rows()]

    def _details_row(self) -> int | None:
        """Строка для панели подробностей: текущая, если она выделена, иначе первая выделенная."""
        selection = self.torrent_list.selectionModel()
        current = selection.currentIndex()
        if current.isValid() and selection.isRowSelected(current.row(), QModelIndex()):
            return self.proxy.mapToSource(current).row()
        rows = self._selected_source_rows()
        return rows[0] if rows else None

    def select_tid(self, tid: str) -> None:
        """Выделяет карточку торрента (одну) и прокручивает к ней. Если её скрывает фильтр или
        поиск, они сбрасываются."""
        row = self.model.row_of(tid)
        if row is None:
            self.model.update(self._engine.torrents())
            row = self.model.row_of(tid)
        if row is None:
            return
        index = self.proxy.mapFromSource(self.model.index(row, 0))
        if not index.isValid():
            self.search_edit.clear()
            self.sidebar.set_current("all")
            index = self.proxy.mapFromSource(self.model.index(row, 0))
        flags = (QItemSelectionModel.SelectionFlag.ClearAndSelect
                 | QItemSelectionModel.SelectionFlag.Rows)
        self.torrent_list.selectionModel().setCurrentIndex(index, flags)
        self.torrent_list.scrollTo(index)
        self._update_stack()

    def _on_selection_changed(self, *_) -> None:
        self._update_actions()
        self._refresh_details()

    def _update_actions(self) -> None:
        has_selection = self.torrent_list.selectionModel().hasSelection()
        for a in self._selection_actions:
            a.setEnabled(has_selection)

    # --- запросы на добавление ---

    def activate_and_handle(self, reqs: list[AddRequest]) -> None:
        """Повторный запуск программы: окно выходит на передний план, затем обрабатываются
        запросы (список бывает пустым — тогда только показать окно)."""
        self.bring_to_front()
        self.handle_requests(reqs)

    def bring_to_front(self) -> None:
        # Снимается только «свёрнуто»: развёрнутое на весь экран окно таким и останется.
        self.setWindowState((self.windowState() & ~Qt.WindowState.WindowMinimized)
                            | Qt.WindowState.WindowActive)
        self.show()
        self.raise_()
        self.activateWindow()

    def handle_requests(self, reqs: list[AddRequest]) -> None:
        """Открывает диалог добавления для каждого запроса по очереди.

        Запросы, пришедшие, пока открыт диалог (вторая копия программы, перетаскивание),
        встают в ту же очередь, а не открывают второй диалог поверх первого.
        """
        now = time.monotonic()
        self._queue.extend((r, now) for r in reqs)
        if self._handling:
            return
        self._handling = True
        try:
            while self._queue:
                req, arrived = self._queue.popleft()
                self._handle_one(req, arrived)
        finally:
            self._handling = False

    def _handle_one(self, req: AddRequest, arrived: float) -> None:
        log.info("Запрос на добавление: %s %s", req.kind, req.value)
        key = _request_key(req)
        prev = self._handled.get(key)
        # Повтор: пришёл, пока такой же запрос ещё обрабатывался, или вскоре после того, как
        # он добавил торрент. Повторную отправку из второй копии программы так не видно.
        if prev is not None and (arrived <= prev.finished
                                 or (prev.tid is not None
                                     and arrived - prev.finished < DUPLICATE_SECONDS)):
            if prev.tid is not None:
                self.select_tid(prev.tid)
            return
        tid = self._add(req)
        now = time.monotonic()
        self._handled = {k: h for k, h in self._handled.items()
                         if now - h.finished < DUPLICATE_SECONDS}
        self._handled[key] = _Handled(now, tid)

    def _add(self, req: AddRequest) -> str | None:
        """Диалог добавления и добавление в движок. Возвращает tid добавленного (или уже
        бывшего в списке) торрента, None — если отменено или не удалось."""
        files = None
        if req.kind == "file":
            try:
                files = read_torrent(req.value).files
            except (RuntimeError, OSError) as e:
                self._show_warning(f"Не удалось открыть торрент: {e}")
                return None
        s = self._settings
        dialog = AddTorrentDialog(req, s.last_save_dir or s.download_dir, files, self)
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return None
            save_dir, start, wanted = dialog.result_values()
        finally:
            dialog.deleteLater()
        try:
            if req.kind == "file":
                prios = None if wanted is None else [4 if w else 0 for w in wanted]
                tid = self._engine.add_torrent_file(req.value, save_dir, start, prios)
            else:
                tid = self._engine.add_magnet(req.value, save_dir, start)
        except AlreadyAddedError as e:
            self.select_tid(e.tid)
            self._show_info("Этот торрент уже есть в списке")
            return e.tid
        except (RuntimeError, OSError) as e:
            self._show_warning(f"Не удалось открыть торрент: {e}")
            return None
        s.last_save_dir = save_dir
        try:
            self._storage.save_settings(s)
        except OSError:
            log.exception("Не удалось сохранить настройки")
        self.select_tid(tid)
        return tid

    # --- действия ---

    def _add_file(self) -> None:
        s = self._settings
        paths, _ = QFileDialog.getOpenFileNames(self, "Добавить торрент",
                                                s.last_save_dir or s.download_dir,
                                                "Торрент-файлы (*.torrent)")
        if paths:
            self.handle_requests([AddRequest("file", os.path.normpath(p)) for p in paths])

    def _clipboard_text(self) -> str:
        return QGuiApplication.clipboard().text()

    def _add_magnet(self) -> None:
        clip = self._clipboard_text().strip()
        text, ok = QInputDialog.getText(self, "Добавить magnet-ссылку", "Magnet-ссылка:",
                                        QLineEdit.EchoMode.Normal,
                                        clip if clip.lower().startswith("magnet:?") else "")
        text = text.strip()
        if ok and text:
            self.handle_requests([AddRequest("magnet", text)])

    def _open_folder(self) -> None:
        row = self._details_row()
        if row is None:
            return
        path = self.model.view_at(row).save_path
        try:
            os.startfile(path)
        except OSError as e:
            self._show_warning(f"Не удалось открыть папку {path}: {e}")

    def _show_info(self, text: str) -> None:
        QMessageBox.information(self, "TorrentClient", text)

    def _show_warning(self, text: str) -> None:
        QMessageBox.warning(self, "TorrentClient", text)

    # --- перетаскивание ---

    def dragEnterEvent(self, event) -> None:
        if _dropped_torrents(event.mimeData()):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event) -> None:
        self.dragEnterEvent(event)

    def dropEvent(self, event) -> None:
        paths = _dropped_torrents(event.mimeData())
        if not paths:
            event.ignore()
            return
        event.acceptProposedAction()
        reqs = [AddRequest("file", p) for p in paths]
        # После возврата из dropEvent: модальный диалог внутри него держал бы Проводник.
        QTimer.singleShot(0, self, lambda: self.handle_requests(reqs))
