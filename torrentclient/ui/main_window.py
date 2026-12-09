"""Главное окно: панель действий, фильтры слева, карточки торрентов, панель подробностей и
строка состояния — по разделу «Главное окно (по макету)» спецификации и `mockup.html`."""

from __future__ import annotations

import logging
import os
import time
import uuid
from collections import deque
from collections.abc import Callable
from datetime import datetime
from dataclasses import dataclass, replace
from pathlib import Path

from PySide6.QtCore import QEvent, QItemSelectionModel, QModelIndex, QPoint, QSize, Qt, QTimer
from PySide6.QtGui import QAction, QGuiApplication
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
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from torrentclient import (
    APP_NAME,
    AUTHOR,
    __version__,
    categories,
    i18n,
    importers,
    link_fetch,
    netif,
    power,
    proxy_check,
    quiet,
    safety,
    secret,
    watch_folder,
)
from torrentclient.args import AddRequest
from torrentclient.engine import (
    AlreadyAddedError,
    Engine,
    Event,
    ProgramsSkipped,
    StorageMoveFailed,
    TorrentFinished,
    TorrentView,
    describe_torrent,
    read_torrent,
)
from torrentclient.i18n import t
from torrentclient.link_fetch import FetchCancelled, NotTorrent, VpnMissing
from torrentclient.netif import Adapter
from torrentclient.proxy_check import ProxyCheck
from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui import icons, window_geometry
from torrentclient.ui.add_dialog import AddTorrentDialog
from torrentclient.ui.details import DetailsPanel
from torrentclient.ui.import_dialog import ImportDialog
from torrentclient.ui.link_fetch_dialog import LinkFetchDialog
from torrentclient.ui.qt_translations import install_qt_translations
from torrentclient.ui.remove_flow import RemoveFlow
from torrentclient.ui.background import run_in_background
from torrentclient.ui.settings_dialog import SettingsDialog, proxy_result_text
from torrentclient.ui.share_dialog import ShareDialog
from torrentclient.ui.shutdown_dialog import ShutdownDialog
from torrentclient.ui.sidebar import FilterSidebar
from torrentclient.ui.status_bar import (
    ConnectionStatus,
    StatusPanel,
    menu_above,
    speed_limit_menu,
)
from torrentclient.ui.theme import ThemeManager, accent_ink, theme_manager
from torrentclient.vpn_guard import VpnGuard
from torrentclient.ui.torrent_actions import TorrentActions
from torrentclient.ui.torrent_list import TorrentListModel, TorrentListView, TorrentProxy
from torrentclient.ui.tray import Tray, app_icon
from torrentclient.ui.update_flow import UpdateController
from torrentclient.ui.widgets import CollapsingToolbar, IconTextButton, text_scale
from torrentclient.ui.wording import action_label, menu_label, sort_labels

log = logging.getLogger(__name__)

REFRESH_MS = 1000
FREE_SPACE_MS = 10_000
VPN_CHECK_MS = 2000  # опрос подключения в режиме «Через VPN»
QUIET_CHECK_MS = 60_000  # тихий режим по расписанию проверяется раз в минуту
WATCH_MS = 5000  # папка-наблюдатель
WATCH_LOG_SECONDS = 60  # «папка-наблюдатель недоступна» — не чаще раза в минуту
# Одинаковый запрос, пришедший вскоре после уже обработанного (повторная отправка из второй
# копии программы), не открывает диалог снова, а только выделяет торрент, секунды.
DUPLICATE_SECONDS = 10.0
# Виды ошибок со своим текстом (0.6.3); остальное — текст ошибки как есть.
_FETCH_REASONS = frozenset({"http", "too_big", "timeout", "redirects", "bad_redirect",
                            "not_found", "certificate",
                            "proxy_unreachable", "proxy_login", "proxy_refused", "not_socks5",
                            "cut_short", "bad_link"})
_MOVE_REASONS = frozenset({"exists", "disk_full", "no_access", "not_found"})
SOURCE_URL = "https://github.com/Fazilbek-dev/SparrowTorrent"
ICON_PX = 17


def _request_key(req: AddRequest) -> tuple[str, str]:
    if req.kind == "file":
        return req.kind, os.path.normcase(os.path.abspath(req.value))
    return req.kind, req.value.strip()


def _dropped_torrents(mime) -> list[str]:
    if not mime.hasUrls():
        return []
    paths = [os.path.normpath(u.toLocalFile()) for u in mime.urls() if u.isLocalFile()]
    return [p for p in paths if p.lower().endswith(".torrent") and os.path.isfile(p)]


def _dropped_links(mime) -> list[str]:
    """Ссылки http(s), перетащенные из браузера (0.6.2)."""
    if mime.hasUrls():
        links = [u.toString() for u in mime.urls() if not u.isLocalFile()]
    elif mime.hasText():
        links = [mime.text().strip()]
    else:
        links = []
    return [link for link in links if link_fetch.is_link(link)]


@dataclass
class _Handled:
    """Чем закончилась обработка запроса: когда и с каким торрентом (None — отмена или ошибка)."""
    finished: float
    tid: str | None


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


def link_dialog(parent: QWidget, text: str) -> QInputDialog:
    """Окно «Добавить по ссылке» (magnet или адрес .torrent): кнопки по-русски, а не
    стандартные «OK» / «Cancel»."""
    dlg = QInputDialog(parent)
    dlg.setWindowTitle(t("magnet.title"))
    dlg.setLabelText(t("magnet.label"))
    dlg.setTextEchoMode(QLineEdit.EchoMode.Normal)
    dlg.setTextValue(text)
    dlg.setOkButtonText(t("add.button"))
    dlg.setCancelButtonText(t("button.cancel"))
    dlg.resize(max(dlg.sizeHint().width(), 480), dlg.sizeHint().height())
    return dlg


def _private_v4(address: str) -> bool:
    """Адрес домашней сети (10.*, 172.16–31.*, 192.168.*)."""
    import ipaddress
    try:
        return ipaddress.IPv4Address(address).is_private
    except ValueError:
        return False


def _schedule(s: Settings) -> tuple:
    """Что задаёт расписание тихого режима."""
    return (s.quiet_schedule, s.quiet_from, s.quiet_to, s.quiet_days)


def _proxy(s: Settings) -> tuple:
    """Что задаёт прокси: при изменении — новая проверка."""
    return (s.hide_mode, s.proxy_host, s.proxy_port, s.proxy_user, s.proxy_password)


def _appearance(s: Settings) -> tuple:
    """Настройки, от которых зависит тема."""
    return s.theme, s.accent, s.large_text


class MainWindow(QMainWindow):
    def __init__(self, engine: Engine, storage: Storage, settings: Settings,
                 theme: ThemeManager | None = None,
                 list_adapters: Callable[[], list[Adapter]] = netif.list_adapters,
                 check_proxy: Callable[..., ProxyCheck] = proxy_check.check_proxy,
                 clock: Callable[[], datetime] = datetime.now,
                 keep_awake: Callable[[bool], None] = power.set_keep_awake,
                 shutdown: Callable[[], None] = power.shutdown_now) -> None:
        super().__init__()
        self._keep_awake = keep_awake
        self._shutdown = shutdown
        # «Выключить, когда всё скачается»: что-то докачалось после отметки; окно отсчёта.
        self._finished_since_armed = False
        self.shutdown_dialog: ShutdownDialog | None = None
        self._clock = clock
        self._quiet_on = False  # тихий режим сейчас (решает _check_quiet)
        self._engine = engine
        self._list_adapters = list_adapters
        self._check_proxy = check_proxy
        self._proxy_down = False  # последняя проверка прокси не удалась
        # «Через VPN»: сторож опрашивает подключения Windows (VPN_CHECK_MS).
        self.vpn_guard = VpnGuard(engine, list_adapters)
        self._vpn_state = "off"
        self._storage = storage
        # Где искать другие программы (0.6.2); тесты подменяют.
        self._import_places = importers.Places.default()
        self._import_searching = False  # идёт поиск других программ (0.6.3)
        # Папка-наблюдатель (0.6.4): снимок файлов с прошлого опроса и когда в последний раз
        # записали, что папки нет (None — папка доступна).
        self._watch_seen: dict = {}
        self._watch_missing_at: float | None = None
        self._settings = settings
        self._theme = theme
        self.setWindowIcon(app_icon())

        self.model = TorrentListModel(self)
        self.proxy = TorrentProxy(self)
        self.proxy.setSourceModel(self.model)
        self.proxy.set_sort(settings.sort_mode)

        self.remove_flow = RemoveFlow(engine, self)
        self.torrent_actions = TorrentActions(
            self, engine, self._view_of,
            remove=lambda tids: self.remove_flow.start(tids),
            warn=lambda text: self._show_warning(text),
            share_addresses=lambda: self.share_addresses(),
            categories=lambda: categories.of(self._settings))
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
        self.sidebar.category_changed.connect(self._on_category_changed)
        # Набор категорий закрепляется (0.6.4): папки по умолчанию больше не зависят от языка.
        pinned = categories.pin(self._settings.categories, self._settings.download_dir)
        if pinned != self._settings.categories:
            self._settings.categories = pinned
            try:
                self._storage.save_settings(self._settings)
            except OSError:
                log.exception("Не удалось сохранить настройки")
        self.sidebar.set_categories(categories.of(self._settings))
        body.addWidget(self.sidebar)
        self.details = DetailsPanel(engine, open_folder=self.torrent_actions.open_folder,
                                    watch=self.torrent_actions.watch)
        self.splitter = QSplitter(Qt.Orientation.Vertical)
        self.splitter.setProperty("role", "cards")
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
        # Раскрытая снова панель обновляется сразу, не дожидаясь таймера.
        self.splitter.splitterMoved.connect(lambda *_: self._tick_details())
        body.addWidget(self.splitter, 1)
        root.addLayout(body, 1)
        self.setCentralWidget(central)
        self.setAcceptDrops(True)
        self._create_status_bar()
        self._set_texts()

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
        window_geometry.restore(self, settings.window_geometry)
        QGuiApplication.instance().commitDataRequest.connect(self._on_commit_data)

        self.connection = ConnectionStatus()
        self.timer = QTimer(self)
        self.timer.setInterval(REFRESH_MS)
        self.timer.timeout.connect(self._tick)
        self.timer.start()
        self.free_timer = QTimer(self)
        self.free_timer.setInterval(FREE_SPACE_MS)
        self.free_timer.timeout.connect(self._refresh_free_space)
        self.free_timer.start()
        self.vpn_timer = QTimer(self)
        self.vpn_timer.setInterval(VPN_CHECK_MS)
        self.vpn_timer.timeout.connect(self._check_vpn)
        self.vpn_timer.start()
        self.quiet_timer = QTimer(self)
        self.quiet_timer.setInterval(QUIET_CHECK_MS)
        self.quiet_timer.timeout.connect(self._check_quiet)
        self.quiet_timer.start()
        self.watch_timer = QTimer(self)
        self.watch_timer.setInterval(WATCH_MS)
        self.watch_timer.timeout.connect(self._check_watch)
        self.watch_timer.start()
        self.status_panel.quiet_clicked.connect(self._toggle_quiet)
        self._check_quiet()
        self._check_vpn()
        if settings.hide_mode == "proxy":
            self._start_proxy_check(warn=False)
        self._tick()
        self._refresh_free_space()
        self._update_actions()
        self._update_stack()

    # --- построение ---

    def _create_actions(self) -> None:
        # Надписи всех постоянных элементов окна ставит `_set_texts` (и при смене языка).
        self.act_add_file = QAction(self)
        self.act_add_magnet = QAction(self)
        self.act_share = QAction(self)
        self.act_import = QAction(self)
        self.act_shutdown_when_done = QAction(self)
        self.act_shutdown_when_done.setCheckable(True)
        self.act_resume = QAction(self)
        self.act_pause = QAction(self)
        self.act_remove = QAction(self)
        self.act_recheck = QAction(self)
        self.act_open_folder = QAction(self)
        self.act_settings = QAction(self)
        self.act_check_updates = QAction(self)
        self.act_about = QAction(self)
        self.act_exit = QAction(self)
        self.act_add_file.triggered.connect(self._add_file)
        self.act_add_magnet.triggered.connect(self._add_magnet)
        self.act_share.triggered.connect(self.open_share)
        self.act_import.triggered.connect(lambda: self.open_import())
        self.act_shutdown_when_done.triggered.connect(self._arm_shutdown)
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
        self.gear_menu.addAction(self.act_share)
        self.gear_menu.addAction(self.act_import)
        self.gear_menu.addSeparator()
        self.gear_menu.addAction(self.act_shutdown_when_done)
        self.gear_menu.addSeparator()
        self.gear_menu.addActions([self.act_settings, self.act_check_updates, self.act_about])
        self.gear_menu.addSeparator()
        self.gear_menu.addAction(self.act_exit)

    def _action_button(self, action: QAction, icon_name: str,
                       primary: bool = False) -> IconTextButton:
        """Кнопка со значком и текстом, которая запускает `action` и доступна вместе с ним."""
        button = IconTextButton()
        if primary:
            button.setProperty("primary", True)
        button.clicked.connect(action.trigger)
        button.setEnabled(action.isEnabled())
        action.changed.connect(lambda b=button, a=action: b.setEnabled(a.isEnabled()))
        self._icon_buttons.append((button, icon_name, primary))
        return button

    def _create_toolbar(self) -> QFrame:
        bar = CollapsingToolbar()
        bar.setProperty("role", "toolbar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)
        self.add_button = self._action_button(self.act_add_file, "add", primary=True)
        self.magnet_button = self._action_button(self.act_add_magnet, "magnet")
        self.share_button = self._action_button(self.act_share, "share")
        self.resume_button = self._action_button(self.act_resume, "play")
        self.pause_button = self._action_button(self.act_pause, "pause")
        self.remove_button = self._action_button(self.act_remove, "trash")
        layout.addWidget(self.add_button)
        layout.addWidget(self.magnet_button)
        layout.addWidget(self.share_button)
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
        self.search_edit.setClearButtonEnabled(True)
        self._search_icon = self.search_edit.addAction(
            icons.icon("search", theme_manager().palette().faint),
            QLineEdit.ActionPosition.LeadingPosition)
        self.search_edit.textChanged.connect(self._on_search_changed)
        layout.addWidget(self.search_edit)

        self.gear_button = IconTextButton()
        self.gear_button.setProperty("iconOnly", True)
        self.gear_button.clicked.connect(self._show_gear_menu)
        self._icon_buttons.append((self.gear_button, "gear", False))
        layout.addWidget(self.gear_button)
        bar.set_collapsible([self.magnet_button, self.resume_button, self.pause_button,
                             self.remove_button])
        self.toolbar = bar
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
        self.sort_label = QLabel()
        self.sort_label.setProperty("role", "small")
        self.sort_combo = QComboBox()
        self.sort_combo.setProperty("compact", True)
        # Ширина — по самой длинной подписи на текущем языке (и после смены языка тоже).
        self.sort_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        for key in sort_labels():
            self.sort_combo.addItem("", key)
        self.sort_combo.setCurrentIndex(max(0, self.sort_combo.findData(self.proxy.sort_mode())))
        self.sort_combo.currentIndexChanged.connect(self._on_sort_changed)
        self.sort_label.setBuddy(self.sort_combo)
        header.addWidget(self.sort_label)
        header.addWidget(self.sort_combo)
        layout.addWidget(self.sort_bar)

        self.cards_stack = QStackedWidget()
        self.list_page = QWidget()
        list_layout = QVBoxLayout(self.list_page)
        # Вместе с полями самого списка — 14 px от краёв, как `.cards` макета.
        list_layout.setContentsMargins(6, 2, 6, 6)
        self.torrent_list = TorrentListView()
        self.torrent_list.setModel(self.proxy)
        actions = self.torrent_actions
        self.torrent_list.toggle_requested.connect(actions.toggle)
        self.torrent_list.watch_requested.connect(actions.watch)
        self.torrent_list.open_folder_requested.connect(actions.open_folder)
        self.torrent_list.relocate_requested.connect(actions.relocate)
        self.torrent_list.activated_tid.connect(actions.activate)
        self.torrent_list.menu_requested.connect(self.show_torrent_menu)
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
        self.empty_title = QLabel()
        self.empty_title.setProperty("role", "title")
        self.empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.empty_title)
        layout.addSpacing(18)
        self.empty_add_button = self._action_button(self.act_add_file, "add", primary=True)
        layout.addWidget(self.empty_add_button, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addSpacing(10)
        self.empty_hint = QLabel()
        self.empty_hint.setProperty("role", "muted")
        self.empty_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.empty_hint)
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
        self.not_found_label = QLabel()
        self.not_found_label.setProperty("role", "muted")
        self.not_found_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.not_found_label)
        layout.addStretch(1)
        return page

    def _wrap_details(self) -> QFrame:
        frame = QFrame()
        frame.setProperty("role", "panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.addWidget(self.details)
        return frame

    # --- надписи и язык ---

    def _set_texts(self) -> None:
        """Надписи окна на текущем языке: заголовок, действия, панель кнопок, сортировка, пустые
        экраны. Вызывается при построении и при смене языка."""
        self.setWindowTitle(APP_NAME)
        for action, text in ((self.act_add_file, t("main.add_file")),
                             (self.act_add_magnet, t("main.add_magnet")),
                             (self.act_resume, action_label("resume")),
                             (self.act_pause, action_label("pause")),
                             (self.act_remove, menu_label("remove")),
                             (self.act_recheck, menu_label("recheck")),
                             (self.act_open_folder, action_label("folder")),
                             (self.act_settings, t("main.settings")),
                             (self.act_share, t("share.action")),
                             (self.act_import, t("import.action")),
                             (self.act_shutdown_when_done, t("shutdown.action")),
                             (self.act_check_updates, t("main.check_updates")),
                             (self.act_about, t("main.about")),
                             (self.act_exit, t("main.exit"))):
            action.setText(text)
        for button, text in ((self.add_button, t("main.add_button")),
                             (self.magnet_button, t("main.magnet_button")),
                             (self.resume_button, action_label("resume")),
                             (self.pause_button, action_label("pause")),
                             (self.remove_button, t("main.remove_button")),
                             (self.empty_add_button, t("main.add_button"))):
            button.setText(text)
        self.search_edit.setPlaceholderText(t("main.search"))
        self.gear_button.setToolTip(t("main.menu"))
        self.gear_button.setAccessibleName(t("main.menu"))
        self.sort_label.setText(t("main.sort"))
        for i, text in enumerate(sort_labels().values()):
            self.sort_combo.setItemText(i, text)
        self.empty_title.setText(t("empty.title"))
        self.empty_hint.setText(t("empty.hint"))
        self.not_found_label.setText(t("empty.nothing_found"))

    def retranslate(self) -> None:
        """Язык сменился: все постоянные надписи окна и его частей — заново, без пересоздания
        окна. Выделение, фильтр, поиск, порядок, открытые вкладки и блоки, идущие обновление
        и удаление не трогаются. Карточки перерисовываются сразу; скорости, связь и свободное
        место следом обновляет `_apply_settings`, не дожидаясь таймера."""
        self._set_texts()
        self.sidebar.retranslate()
        self.details.retranslate()
        self.status_panel.retranslate()
        self.tray.retranslate()
        self.toolbar.update_compact()
        self.torrent_list.viewport().update()

    def _switch_language(self, s: Settings) -> None:
        """Язык из настроек — сразу, без перезапуска: тексты, стандартные кнопки Qt, окно."""
        i18n.apply_settings_language(s)
        app = QApplication.instance()
        if app is not None:
            install_qt_translations(app)
        self.retranslate()

    def context_menu(self, tids: list[str] | None = None) -> QMenu:
        """Меню торрента для `tids` (по умолчанию — для выделенных)."""
        return self.torrent_actions.menu(self.selected_tids() if tids is None else tids)

    def show_torrent_menu(self, tid: str, pos: QPoint) -> None:
        """Правая кнопка или «⋯» на карточке: меню для выделенных, если карточка среди них,
        иначе карточка выделяется, и меню — для неё одной."""
        tids = self.selected_tids()
        if tid in tids:
            tids = [tid] + [x for x in tids if x != tid]
        else:
            self.select_tid(tid)
            tids = [tid]
        menu = self.context_menu(tids)
        # Не за правым краем карточки (и окна): у «⋯» меню ложится на карточку, как в макете.
        right = self.mapToGlobal(QPoint(self.width(), 0)).x()
        row = self.model.row_of(tid)
        index = self.proxy.mapFromSource(self.model.index(row, 0)) if row is not None else None
        if index is not None and index.isValid():
            view = self.torrent_list
            card = view.visualRect(index)
            right = min(right, view.viewport().mapToGlobal(card.topRight()).x() + 1)
        x = max(self.mapToGlobal(QPoint(0, 0)).x(),
                min(pos.x(), right - menu.sizeHint().width()))
        menu.popup(QPoint(x, pos.y()))

    def _create_status_bar(self) -> None:
        bar = self.statusBar()
        bar.setSizeGripEnabled(False)
        self.status_panel = StatusPanel()
        self.status_panel.limit_clicked.connect(
            lambda kind, anchor: self.show_speed_limit_menu(kind, anchor))
        bar.addWidget(self.status_panel, 1)
        self.conn_light = self.status_panel.conn_light
        self.down_label = self.status_panel.down_label
        self.up_label = self.status_panel.up_label
        self.free_label = self.status_panel.free_label

    def _sync_sizes(self) -> None:
        """Размеры значков, кнопки-шестерёнки и поиска — от размера текста."""
        k = text_scale(self.magnet_button)
        side = round(ICON_PX * k)
        for button, _, _ in self._icon_buttons:
            button.setIconSize(QSize(side, side))
        height = self.magnet_button.sizeHint().height()
        self.gear_button.setFixedSize(height, height)
        # Значок по центру квадратной кнопки встаёт ровно, только если их размеры одной
        # чётности: иначе остаётся лишний пиксель, и значок съезжает влево и вверх.
        gear_side = side + (height - side) % 2
        self.gear_button.setIconSize(QSize(gear_side, gear_side))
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

    # --- обновление ---

    def _tick(self) -> None:
        self._on_events(self._engine.poll())
        self.model.update(self._engine.torrents())
        views = self.model.views()
        self._keep_awake(self._settings.keep_awake and power.busy(views))
        self._check_shutdown()
        self.sidebar.set_counts(self.proxy.counts())
        self.sidebar.set_category_counts(self.proxy.category_counts())
        self._update_stack()
        self._tick_details()
        self._refresh_status()

    # --- папка-наблюдатель (0.6.1) ---

    def _check_watch(self) -> None:
        """Новые .torrent из папки-наблюдателя — без окна, с подсказанной категорией и снятыми
        программами; файл → .added (или .bad). Занятый файл — в следующий раз."""
        folder = self._settings.watch_dir
        if not folder:
            return
        if not os.path.isdir(folder):
            # Сетевой или съёмный диск отключили: в журнал — не чаще раза в минуту (0.6.4).
            now = time.monotonic()
            if self._watch_missing_at is None or now - self._watch_missing_at >= WATCH_LOG_SECONDS:
                log.warning("Папка-наблюдатель недоступна: %s", folder)
                self._watch_missing_at = now
            return
        if self._watch_missing_at is not None:
            log.info("Папка-наблюдатель снова доступна: %s", folder)
            self._watch_missing_at = None
        # Свои загрузки (папка-наблюдатель совпадает с папкой загрузок) — не добавлять по кругу;
        # файл берётся, когда за опрос он не изменился (его докопировали).
        found = [p for p in watch_folder.new_torrents(folder) if not self._engine.owns_file(p)]
        ready = watch_folder.settled(found, self._watch_seen)
        self._watch_seen = watch_folder.snapshot(found)
        added: list[str] = []
        for path in ready:
            try:
                meta = read_torrent(path)
            except (RuntimeError, OSError):
                self._mark_watched(path, ".bad")
                continue
            try:
                tid = self._add_quietly(path, meta)
            except AlreadyAddedError:
                tid = None
            except (RuntimeError, OSError) as e:
                log.warning("Не удалось добавить %s из папки-наблюдателя: %s", path, e)
                self._mark_watched(path, ".bad")
                continue
            if self._mark_watched(path, ".added") and tid is not None:
                added.append(meta.name)
        if added:
            self.tray.notify_watch(added)

    def _mark_watched(self, path: str, suffix: str) -> bool:
        try:
            watch_folder.mark(path, suffix)
        except OSError as e:
            log.info("Файл %s пока занят (%s), попробую позже", path, e)
            return False
        return True

    def _add_quietly(self, path: str, meta) -> str:
        """Добавление .torrent без окна: как с настройками окна добавления по умолчанию."""
        s = self._settings
        paths = [p for p, _ in meta.files]
        programs, _disguised = safety.classify(paths)
        skipped = set(programs)
        prios = [0 if i in skipped else 4 for i in range(len(paths))]
        cid = categories.suggest(meta.files, categories.of(s))
        cat = categories.by_id(categories.of(s), cid)
        dest = cat.path if cat is not None and Path(cat.path).is_absolute() else s.download_dir
        incomplete = bool(s.incomplete_dir)
        only_programs = bool(paths) and not any(prios)
        tid = self._engine.add_torrent_file(
            path, s.incomplete_dir if incomplete else dest, not only_programs, prios,
            s.create_subfolder, skipped_programs=programs, category=cid,
            target_dir=dest if incomplete else None, incomplete=incomplete,
            programs_paused=only_programs)
        if only_programs:
            self.tray.notify_programs(tid, meta.name)
        return tid

    def _check_quiet(self) -> None:
        """Тихий режим по расписанию и последнему щелчку: движку и черепахе внизу окна."""
        s = self._settings
        on = quiet.is_quiet(s, self._clock())
        self._quiet_on = on
        self._engine.set_quiet(on)
        self.status_panel.set_quiet(on, s.quiet_down_kib, s.quiet_up_kib)

    def _toggle_quiet(self) -> None:
        """Щелчок по черепахе — до ближайшей смены по расписанию."""
        self._store_settings(quiet.toggle(self._settings, self._clock()), warn=False)
        self._check_quiet()
        self._refresh_status()

    def _start_proxy_check(self, warn: bool) -> None:
        """Проверка прокси в фоне (после сохранения настроек и при запуске). Итог — надпись внизу
        окна; если `warn` и что-то не так — сообщение."""
        s = self._settings
        password = secret.unprotect(s.proxy_password) or ""
        check = self._check_proxy
        checked = _proxy(s)
        run_in_background(lambda: check(s.proxy_host, s.proxy_port, s.proxy_user, password),
                          self, lambda result: self._on_proxy_checked(result, warn, checked),
                          name="proxy-check")

    def _on_proxy_checked(self, result: ProxyCheck, warn: bool, checked: tuple) -> None:
        if _proxy(self._settings) != checked:
            return  # прокси (или режим) успели сменить: ответ о прежнем
        self._proxy_down = result.kind not in ("ok", "no_udp")
        self._check_vpn()
        if warn and result.kind != "ok":
            self._show_warning(t("hide.after_save", result=proxy_result_text(result)))

    def _check_vpn(self) -> None:
        """Опрос сторожа VPN и надпись внизу окна. Пропажа и возвращение VPN — уведомление."""
        state = self.vpn_guard.tick(self._settings)
        if {state, self._vpn_state} == {"up", "down"}:
            self.tray.notify_vpn(state == "up")
        self._vpn_state = state
        if state != "off":
            self.status_panel.set_privacy("vpn" if state == "up" else "vpn_down")
        elif self._settings.hide_mode == "proxy":
            self.status_panel.set_privacy("proxy_down" if self._proxy_down else "proxy")
        else:
            self.status_panel.set_privacy("")

    def _on_events(self, events: list[Event]) -> None:
        """Все события движка проходят здесь."""
        for ev in events:
            log.debug("Событие движка: %s", ev)
            self.remove_flow.on_event(ev)
            if isinstance(ev, TorrentFinished):
                if self.act_shutdown_when_done.isChecked():
                    self._finished_since_armed = True
                if self._engine.skipped_programs(ev.tid):
                    self.tray.notify_finished_with_programs(ev.tid, ev.name)
                else:
                    self.tray.notify_finished(ev.name)
            elif isinstance(ev, ProgramsSkipped):
                self.tray.notify_programs(ev.tid, ev.name)
            elif isinstance(ev, StorageMoveFailed):
                view = self._view_of(ev.tid)
                reason = (t(f"move.reason.{ev.kind}") if ev.kind in _MOVE_REASONS
                          else ev.message)
                # Подсказка — по случаю (0.6.4): ждёт во временной папке — пункт меню; иначе это
                # была смена категории — выбрать её ещё раз.
                hint = ("move.hint.menu" if self._engine.can_move_to_target(ev.tid)
                        else "move.hint.category")
                self._show_warning(t("move.failed", name=view.name if view else ev.tid,
                                     error=reason) + " " + t(hint))

    def _details_shown(self) -> bool:
        """Панель подробностей видна: окно не скрыто, не свёрнуто и разделитель её не свернул."""
        return (self.details.isVisible() and not self.isMinimized()
                and self.splitter.sizes()[1] > 0)

    def _tick_details(self) -> None:
        """Ежесекундное обновление панели — только пока её видно (выбор другого торрента
        обновляет её всегда, см. _refresh_details)."""
        if self._details_shown():
            self._refresh_details()

    def _refresh_details(self) -> None:
        row = self._details_row()
        self.details.set_torrent(self.model.view_at(row) if row is not None else None)

    def _refresh_status(self) -> None:
        down, up = self._engine.totals()
        self.tray.update_tooltip(down, up)
        self.sidebar.set_speeds(down, up)
        s = self._settings
        if self._quiet_on:
            self.status_panel.set_speeds(down, up, s.quiet_down_kib, s.quiet_up_kib)
        else:
            self.status_panel.set_speeds(down, up, s.download_limit_kib, s.upload_limit_kib)
        connected = (self._engine.dht_nodes() > 0
                     or any(v.seeds + v.peers > 0 for v in self.model.views()))
        # Пока адрес скрыт, входящих подключений и не ждём (проброс порта выключен): совет
        # «включите UPnP» был бы неверным.
        incoming = self._engine.has_incoming() or self._settings.hide_mode != "off"
        kind = self.connection.update(connected, incoming)
        self.status_panel.set_connection(kind, self._engine.listen_port())

    def _refresh_free_space(self) -> None:
        self.status_panel.set_free_space(self._settings.download_dir)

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
        self.proxy.set_category(None)
        self.proxy.set_filter(key)
        self._update_stack()

    def _on_category_changed(self, cid: str) -> None:
        self.proxy.set_filter("all")
        self.proxy.set_category(cid)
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
                self._show_warning(t("main.settings_save_failed"))

    def _apply_settings(self, new: Settings) -> None:
        """Принимает новые настройки: сохраняет на диск, применяет к сессии (в том числе порт,
        он начинает слушаться сразу, перезапуск не нужен), если изменился вид, — тему, если
        язык, — язык."""
        old = self._settings
        old_categories = categories.of(old)  # на прежнем языке: имена по умолчанию от него
        if _schedule(old) != _schedule(new):
            # Щелчок по черепахе считался по прежнему расписанию: теперь решает новое.
            new = replace(new, quiet_manual="", quiet_manual_until=0)
        self._store_settings(new)
        self._engine.apply_settings(new)
        self._check_quiet()
        if new.hide_mode != "proxy":
            self._proxy_down = False
        elif _proxy(old) != _proxy(new):
            self._start_proxy_check(warn=True)
        self._check_vpn()
        if self._theme is not None and _appearance(old) != _appearance(new):
            self._theme.apply(new)
        if old.language != new.language:
            self._switch_language(new)
        if categories.of(new) != old_categories:
            self.sidebar.set_categories(categories.of(new))
        self._refresh_status()
        self._refresh_free_space()

    def _preview_appearance(self, candidate: Settings) -> None:
        """Предпросмотр из окна настроек: только тема, акцент и размер текста — без записи на
        диск и без движка. Принятые настройки потом проходят через `_apply_settings`."""
        if self._theme is not None:
            self._theme.apply(candidate)

    def share_addresses(self) -> list[str]:
        """Адреса для ссылки «Поделиться»: внешний (от libtorrent) и в домашней сети; в режиме
        «Через VPN» — внешний, узнанный через VPN, и адреса самого VPN-подключения."""
        external, _mapped = self._engine.network_reach()
        found = [external] if external else []
        if self._settings.hide_mode == "vpn":
            # Адрес, узнанный через VPN (движок забывает прежний при смене привязки), и адрес
            # самого VPN-подключения (для VPN-сетей вроде Tailscale).
            return found + [a for a in self._engine.vpn_addresses() if a not in found]
        for adapter in self._list_adapters():
            if not netif.usable(adapter):
                continue
            for address in adapter.addresses:
                if ":" not in address and _private_v4(address) and address not in found:
                    found.append(address)
        return found

    def open_share(self) -> None:
        dialog = ShareDialog(self._engine, self, self.share_addresses, self._settings.hide_mode)
        try:
            dialog.exec()
            tid = dialog.tid
        finally:
            dialog.deleteLater()
        if tid is not None:
            self.select_tid(tid)

    # --- перенос из других программ (0.6.2) ---

    def _find_other(self) -> list[importers.Found]:
        """Поиск других программ; любая ошибка (повреждённые данные) — в журнал, ничего не
        найдено (0.6.3)."""
        try:
            return importers.find(self._import_places, describe_torrent)
        except Exception:  # noqa: BLE001 — окно и запуск не должны падать из-за чужих данных
            log.exception("Не удалось посмотреть другие программы")
            return []

    def _find_other_async(self, receiver, done) -> None:
        """Поиск в фоне (чужие папки могут быть на спящем или сетевом диске): `done(found)` — в
        потоке окна, если `receiver` ещё жив."""
        run_in_background(self._find_other, receiver, done, name="other-programs")

    def _search_other(self, done) -> None:
        """Поиск для меню и первого запуска — по одному за раз: пока он идёт, пункт меню
        недоступен, а повторный запрос ничего не начинает (итоговая проверка 0.6.3)."""
        if self._import_searching:
            return
        self._import_searching = True
        self.act_import.setEnabled(False)

        def finished(found) -> None:
            self._import_searching = False
            self.act_import.setEnabled(True)
            done(found)

        self._find_other_async(self, finished)

    def _present_tids(self) -> set[str]:
        return {v.tid for v in self._engine.torrents()}

    def open_import(self, found: list[importers.Found] | None = None) -> None:
        """Окно переноса; «Перенести» — выбранные торренты в Sparrow Torrent. Без готового
        списка — сначала поиск в фоне."""
        if found is None:
            self._search_other(self._open_import_dialog)
            return
        self._open_import_dialog(found)

    def _open_import_dialog(self, found: list[importers.Found]) -> None:
        dialog = ImportDialog(found, self._present_tids(), importers.running,
                              self._find_other_async, self)
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            entries = dialog.chosen()
        finally:
            dialog.deleteLater()
        if entries:
            self._import(entries)

    def _import(self, entries: list[importers.ImportEntry]) -> int:
        """Переносит записи; категории другой программы — в набор категорий (та же по имени или
        новая). Сводка — одним сообщением. Возвращает, сколько перенесено."""
        s = self._settings
        raw = list(s.categories) if s.categories is not None else categories.defaults(
            s.download_dir)
        before = len(raw)
        ids: list[str | None] = []
        for entry in entries:
            cid = None
            if entry.category:
                raw, cid = categories.find_or_add(raw, entry.category, entry.category_path,
                                                  s.download_dir)
            ids.append(cid)
        if len(raw) != before:
            s.categories = raw
            self._engine.apply_settings(s)
            try:
                self._storage.save_settings(s)
            except OSError:
                log.exception("Не удалось сохранить настройки")
            self.sidebar.set_categories(categories.of(s))
        added, failed, programs = 0, 0, []
        for entry, cid in zip(entries, ids):
            try:
                self._engine.import_entry(entry, cid, subfolder=s.create_subfolder)
            except AlreadyAddedError:
                continue
            except (RuntimeError, OSError, ValueError, KeyError):
                log.exception("Не удалось перенести %s из %s", entry.name, entry.program)
                failed += 1
                continue
            added += 1
            name = importers.PROGRAM_NAMES.get(entry.program, entry.program)
            if name not in programs:
                programs.append(name)
        log.info("Перенесено из других программ: %d, не удалось: %d", added, failed)
        if added:
            text = t("import.done", count=added, program=", ".join(programs))
            if failed:
                text += " " + t("import.failed_some", count=failed)
        elif failed:
            text = t("import.failed_some", count=failed)
        else:
            text = t("import.nothing_new")
        self._show_info(text)
        return added

    def _ask_import(self, text: str) -> bool:
        """Вопрос при первом запуске: True — «Перенести…», False — «Не нужно» или закрыто."""
        box = QMessageBox(QMessageBox.Icon.Question, APP_NAME, text, parent=self)
        yes = box.addButton(t("import.offer_yes"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(t("import.offer_no"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(yes)
        try:
            box.exec()
            return box.clickedButton() is yes
        finally:
            box.deleteLater()

    def offer_import(self) -> None:
        """Один раз за всё время: если у других программ есть торренты, которых нет здесь, —
        спросить, перенести ли их. Флаг сохраняется до вопроса: любой исход — больше не спросит."""
        s = self._settings
        if s.import_offered:
            return
        s.import_offered = True
        try:
            self._storage.save_settings(s)
        except OSError:
            log.exception("Не удалось сохранить настройки")
        self._search_other(self._offer_found)

    def _offer_found(self, found: list[importers.Found]) -> None:
        present = self._present_tids()
        total, programs = 0, []
        for f in found:
            n = sum(1 for e in f.entries if not e.broken and e.tid not in present)
            if n:
                total += n
                programs.append(importers.PROGRAM_NAMES.get(f.program, f.program))
        if not total:
            return
        if self._ask_import(t("import.offer", count=total, program=", ".join(programs))):
            self.open_import(found)

    def open_settings(self) -> None:
        dialog = SettingsDialog(self._settings, self, preview=self._preview_appearance,
                                list_adapters=self._list_adapters, check_proxy=self._check_proxy)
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
        return speed_limit_menu(self, getattr(self._settings, field),
                                lambda kib: self._set_limit(field, kib))

    def _set_limit(self, field: str, kib: int) -> None:
        self._apply_settings(replace(self._settings, **{field: kib}))

    def show_speed_limit_menu(self, kind: str, anchor: QWidget | None = None,
                              pos: QPoint | None = None) -> QMenu:
        menu = self.speed_limit_menu(kind)
        if pos is None and anchor is not None:
            pos = menu_above(anchor, menu)
        menu.popup(pos or self.mapToGlobal(QPoint(0, 0)))
        return menu

    def show_about(self) -> None:
        QMessageBox.about(self, t("main.about"),
                          t("app.about", app=APP_NAME, version=__version__, author=AUTHOR,
                            url=SOURCE_URL))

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
        self._keep_awake(False)
        QApplication.quit()

    # --- «Выключить компьютер, когда всё скачается» ---

    def _unfinished(self) -> bool:
        return power.unfinished(self.model.views(), set(self._engine.vpn_paused()),
                                set(self._engine.programs_paused()))

    def _arm_shutdown(self, checked: bool) -> None:
        self._finished_since_armed = False
        if not checked:
            self._close_countdown()
            return
        if not self._unfinished():
            self.act_shutdown_when_done.setChecked(False)
            self._show_info(t("shutdown.nothing"))

    def _check_shutdown(self) -> None:
        if (not self.act_shutdown_when_done.isChecked() or not self._finished_since_armed
                or self.shutdown_dialog is not None or self._unfinished()):
            return
        dialog = ShutdownDialog(self)
        self.shutdown_dialog = dialog
        dialog.expired.connect(self._shutdown_now)
        dialog.rejected.connect(self._shutdown_cancelled)
        dialog.tick.connect(self._recheck_countdown)
        dialog.show()
        dialog.raise_()

    def _close_countdown(self) -> None:
        dialog, self.shutdown_dialog = self.shutdown_dialog, None
        if dialog is not None:
            dialog.close_quietly()

    def _recheck_countdown(self) -> None:
        """Во время отсчёта снова что-то качается (например, добавили ссылку) — отсчёт прочь,
        отметка остаётся: выключение после новой загрузки."""
        if self._unfinished():
            self._finished_since_armed = False
            self._close_countdown()

    def _shutdown_cancelled(self) -> None:
        if self.shutdown_dialog is None:
            return  # закрыто программой, а не «Отмена»
        self.act_shutdown_when_done.setChecked(False)
        self._finished_since_armed = False
        self.shutdown_dialog = None

    def _shutdown_now(self) -> None:
        self.shutdown_dialog = None
        if not self.act_shutdown_when_done.isChecked() or self._unfinished():
            return  # сняли отметку или снова что-то качается
        self.act_shutdown_when_done.setChecked(False)
        self._engine.save_dirty()
        self.save_window_geometry()
        self._keep_awake(False)
        self._shutdown()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        # Окно вернули из трея: панель подробностей могла устареть, пока его не было видно.
        self._tick_details()

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange and not self.isMinimized():
            self._tick_details()  # развернули после «свернуть»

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
        data = window_geometry.save(self)
        if data != self._settings.window_geometry:
            self._store_settings(replace(self._settings, window_geometry=data), warn=False)

    def _on_commit_data(self, _manager=None) -> None:
        """Конец сеанса Windows: Qt 6 окна сам не закрывает, поэтому положение окна
        сохраняется здесь."""
        self.save_window_geometry()

    # --- выделение ---

    def _selected_source_rows(self) -> list[int]:
        rows = sorted(self.torrent_list.selectionModel().selectedRows(), key=lambda i: i.row())
        return [self.proxy.mapToSource(i).row() for i in rows]

    def selected_tids(self) -> list[str]:
        return [self.model.tid_at(r) for r in self._selected_source_rows()]

    def _view_of(self, tid: str) -> TorrentView | None:
        """Карточка торрента, какой её сейчас видно (None — её нет в списке)."""
        row = self.model.row_of(tid)
        return None if row is None else self.model.view_at(row)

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

    def show_files(self, tid: str) -> None:
        """Окно на передний план, торрент выделен, открыта вкладка «Файлы» (клик по
        уведомлению о программах)."""
        self.bring_to_front()
        self.select_tid(tid)
        self.details.setCurrentWidget(self.details.files_page)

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
        # Ссылка на .torrent часто несёт личный ключ трекера (passkey): в журнал — только сайт.
        shown = link_fetch.site_of(req.value) if req.kind == "link" else req.value
        log.info("Запрос на добавление: %s %s", req.kind, shown)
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

    def _add(self, req: AddRequest, source: str | None = None,
             source_tip: str | None = None) -> str | None:
        """Диалог добавления и добавление в движок. Возвращает tid добавленного (или уже
        бывшего в списке) торрента, None — если отменено или не удалось."""
        if req.kind == "link":
            return self._add_link(req.value)
        meta = None
        if req.kind == "file":
            try:
                meta = read_torrent(req.value)
            except (RuntimeError, OSError) as e:
                self._show_warning(t("main.open_failed", error=e))
                return None
        s = self._settings
        dialog = AddTorrentDialog(req, s.last_save_dir or s.download_dir, meta,
                                  s.create_subfolder, self, categories=categories.of(s),
                                  source=source, source_tip=source_tip)
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return None
            choice = dialog.choice()
        finally:
            dialog.deleteLater()
        try:
            # Временная папка (0.6.1): качается там, готовое — в выбранную папку.
            incomplete = bool(s.incomplete_dir)
            save_dir = s.incomplete_dir if incomplete else choice.save_dir
            target = choice.save_dir if incomplete else None
            if req.kind == "file":
                tid = self._engine.add_torrent_file(req.value, save_dir, choice.start,
                                                    choice.file_priorities, choice.subfolder,
                                                    skipped_programs=choice.skipped_programs,
                                                    category=choice.category,
                                                    target_dir=target, incomplete=incomplete)
            else:
                # «Определится сама»: папку назначения задаёт только ручной выбор человека,
                # иначе — папка категории, когда придут сведения.
                tid = self._engine.add_magnet(
                    req.value, save_dir, choice.start, choice.subfolder,
                    category=choice.category,
                    target_dir=choice.target_dir if choice.category == "auto" else target,
                    incomplete=incomplete,
                    # Категория не найдётся — по окончании туда, куда указывало окно (0.6.3).
                    fallback_dir=choice.save_dir if choice.category == "auto" else None)
        except AlreadyAddedError as e:
            self.select_tid(e.tid)
            self._show_info(t("main.already_added"))
            return e.tid
        except (RuntimeError, OSError) as e:
            self._show_warning(t("main.open_failed", error=e))
            return None
        if choice.first:
            self._engine.move_to_top([tid])
        # Запоминается только папка, выбранная человеком: подставленная категорией — нет
        # (иначе следующее окно предлагало бы её и для «Без категории», 0.6.3).
        if choice.target_dir or choice.category is None:
            s.last_save_dir = choice.save_dir
        s.create_subfolder = choice.subfolder
        try:
            self._storage.save_settings(s)
        except OSError:
            log.exception("Не удалось сохранить настройки")
        self.select_tid(tid)
        return tid

    # --- действия ---

    def _add_file(self) -> None:
        s = self._settings
        paths, _ = QFileDialog.getOpenFileNames(self, t("add.title"),
                                                s.last_save_dir or s.download_dir,
                                                t("main.file_filter"))
        if paths:
            self.handle_requests([AddRequest("file", os.path.normpath(p)) for p in paths])

    def _clipboard_text(self) -> str:
        return QGuiApplication.clipboard().text()

    def _add_magnet(self) -> None:
        """«Добавить по ссылке»: magnet-ссылка или адрес .torrent (0.6.2)."""
        clip = self._clipboard_text().strip()
        offer = clip if clip.lower().startswith("magnet:?") or link_fetch.is_link(clip) else ""
        dlg = link_dialog(self, offer)
        ok = dlg.exec() == QDialog.DialogCode.Accepted
        text = dlg.textValue().strip()
        dlg.deleteLater()
        if not ok or not text:
            return
        if text.lower().startswith("magnet:?"):
            self.handle_requests([AddRequest("magnet", text)])
        elif link_fetch.is_link(text):
            self.handle_requests([AddRequest("link", text)])
        else:
            self._show_warning(t("link.not_link"))

    def _fetch_error_text(self, error: link_fetch.FetchError) -> str:
        """«Не удалось скачать торрент: <причина>» на языке программы (0.6.3); неизвестная ошибка
        сети — текстом Windows (он уже на языке системы)."""
        if error.kind in _FETCH_REASONS:
            reason = t(f"link.reason.{error.kind}", code=error.code)
        else:
            reason = error.reason
        return t("link.failed", error=reason)

    def _add_link(self, url: str) -> str | None:
        """Скачивает .torrent по ссылке тем же путём, что и торренты, и открывает обычное окно
        добавления. Временный файл — в папке данных, удаляется сразу после."""
        s = self._settings
        password = ""
        if s.hide_mode == "proxy" and s.proxy_password:
            password = secret.unprotect(s.proxy_password) or ""
        try:
            route = link_fetch.route_for(s, password, self._engine.vpn_addresses())
        except VpnMissing:
            self._show_warning(t("link.vpn_missing"))
            return None
        dlg = LinkFetchDialog(url, route, self)
        try:
            dlg.exec()
            result, error = dlg.result, dlg.error
        finally:
            dlg.deleteLater()
        if isinstance(error, FetchCancelled):
            return None
        if isinstance(error, NotTorrent):
            self._show_warning(t("link.not_torrent"))
            return None
        if error is not None or result is None:
            self._show_warning(self._fetch_error_text(error) if error
                               else t("link.failed", error="?"))
            return None
        if result.magnet is not None:
            return self._add(AddRequest("magnet", result.magnet))
        folder = self._storage.root / "incoming"
        path = folder / f"{uuid.uuid4().hex}.torrent"
        try:
            folder.mkdir(parents=True, exist_ok=True)
            path.write_bytes(result.torrent)
            try:
                name = read_torrent(str(path)).name
            except RuntimeError:
                self._show_warning(t("link.not_torrent"))
                return None
            return self._add(AddRequest("file", str(path)), source=name,
                             source_tip=link_fetch.site_of(url))
        except OSError as e:
            self._show_warning(t("main.open_failed", error=e))
            return None
        finally:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                log.warning("Не удалось удалить временный файл %s", path)

    def _open_folder(self) -> None:
        row = self._details_row()
        if row is not None:
            self.torrent_actions.open_folder(self.model.tid_at(row))

    def _show_info(self, text: str) -> None:
        QMessageBox.information(self, APP_NAME, text)

    def _show_warning(self, text: str) -> None:
        QMessageBox.warning(self, APP_NAME, text)

    # --- перетаскивание ---

    def dragEnterEvent(self, event) -> None:
        if _dropped_torrents(event.mimeData()) or _dropped_links(event.mimeData()):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event) -> None:
        self.dragEnterEvent(event)

    def dropEvent(self, event) -> None:
        paths = _dropped_torrents(event.mimeData())
        links = [] if paths else _dropped_links(event.mimeData())
        if not paths and not links:
            event.ignore()
            return
        event.acceptProposedAction()
        reqs = [AddRequest("file", p) for p in paths] + [AddRequest("link", u) for u in links]
        # После возврата из dropEvent: модальный диалог внутри него держал бы Проводник.
        QTimer.singleShot(0, self, lambda: self.handle_requests(reqs))
