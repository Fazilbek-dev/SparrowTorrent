"""Строка состояния главного окна (`.statusbar` макета): связь с сетью, общие скорости с
выбором лимита по щелчку и свободное место на диске папки загрузки."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable

from PySide6.QtCore import QPoint, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMenu, QPushButton, QSizePolicy, QWidget

from torrentclient import disk
from torrentclient.i18n import t
from torrentclient.ui import icons
from torrentclient.ui.formatting import format_bits, format_rate, format_speed
from torrentclient.ui.theme import Palette, theme_manager
from torrentclient.ui.torrent_list import readable
from torrentclient.ui.widgets import BASE_PX, pixel_size
from torrentclient.ui.wording import connection_label, free_space_text

# Сколько секунд без связи считается «Подключаемся…», прежде чем «Нет сети».
CONNECTING_SECONDS = 30.0
# Сколько секунд после запуска не ждать входящих подключений.
INCOMING_GRACE_SECONDS = 120.0
# Быстрый выбор лимита скорости, КиБ/с.
LIMIT_PRESETS = [50, 100, 250, 500, 1024, 2048, 5120, 10240]


def limit_label(kib: int) -> str:
    """Подпись лимита: «1,0 МБ/с ≈ 8,4 Мбит/с»."""
    bps = kib * 1024
    return f"{format_speed(bps)} {format_bits(bps)}"


def speed_text(arrow: str, bps: int, limit_kib: int) -> str:
    """«↓ 4,0 МБ/с ≈ 34 Мбит/с (лимит 5,0 МБ/с)»."""
    parts = [f"{arrow} {format_rate(bps)}"]
    bits = format_bits(bps)
    if bits:
        parts.append(bits)
    if limit_kib > 0:
        parts.append(t("limit.current", speed=format_speed(limit_kib * 1024)))
    return " ".join(parts)


def speed_limit_menu(parent: QWidget, current: int, choose: Callable[[int], None]) -> QMenu:
    """Меню быстрого выбора лимита: «Без ограничения», затем готовые значения и текущее;
    `choose(кибибайты)` — при выборе пункта."""
    menu = QMenu(parent)
    menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    values = sorted({*LIMIT_PRESETS, current} - {0})
    for kib in [0, *values]:
        act = menu.addAction(t("limit.none") if kib == 0 else limit_label(kib))
        act.setData(kib)
        act.setCheckable(True)
        act.setChecked(kib == current)
        act.triggered.connect(lambda _=False, v=kib: choose(v))
        if kib == 0:
            menu.addSeparator()
    return menu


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


def _small_font(widget: QWidget) -> QFont:
    f = QFont(widget.font())
    f.setPixelSize(round(pixel_size(widget.font()) * 11 / BASE_PX))
    return f


class StatusLight(QWidget):
    """«● Подключено к сети»: цветная точка 7 px и текст цвета состояния (`.online` макета).
    В тесном окне текст сокращается многоточием, а целиком виден в подсказке."""

    DOT = 7
    GAP = 6

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._kind = "connecting"
        self._text = ""
        self._tip = ""
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        theme_manager().changed.connect(self.update)

    def text(self) -> str:
        return self._text

    def kind(self) -> str:
        return self._kind

    def set_state(self, kind: str, text: str, tip: str) -> None:
        if (kind, text, tip) == (self._kind, self._text, self._tip):
            return
        self._kind, self._text, self._tip = kind, text, tip
        self._update_tip()
        self.updateGeometry()
        self.update()

    def _text_width(self) -> int:
        return max(0, self.width() - self.DOT - self.GAP)

    def _elided(self) -> str:
        if not self.isVisible():
            # Пока не показан, ширина — случайная: сокращать нечего.
            return self._text
        fm = QFontMetrics(_small_font(self))
        return fm.elidedText(self._text, Qt.TextElideMode.ElideRight, self._text_width())

    def _update_tip(self) -> None:
        if self._elided() == self._text:
            self.setToolTip(self._tip)
        else:
            self.setToolTip("\n".join(part for part in (self._text, self._tip) if part))

    def sizeHint(self) -> QSize:
        fm = QFontMetrics(_small_font(self))
        return QSize(self.DOT + self.GAP + fm.horizontalAdvance(self._text) + 1, fm.height())

    def minimumSizeHint(self) -> QSize:
        fm = QFontMetrics(_small_font(self))
        shortest = fm.horizontalAdvance(connection_label("offline"))
        return QSize(self.DOT + self.GAP + shortest + 1, fm.height())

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
        painter.setFont(_small_font(self))
        painter.setPen(QColor(text))
        painter.drawText(self.rect().adjusted(self.DOT + self.GAP, 0, 0, 0),
                         Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._elided())
        painter.end()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._update_tip()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._update_tip()

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == event.Type.FontChange:
            self.updateGeometry()


class _ShrinkLabel(QLabel):
    """Подпись, которая в тесном окне сокращается многоточием (целиком — в подсказке)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._full = ""
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        # Поля — свои, а не из QSS: сокращать нужно по месту, где текст рисуется на самом деле.
        self.setStyleSheet("padding: 0px;")
        self.setContentsMargins(6, 0, 6, 0)

    def full_text(self) -> str:
        return self._full

    def set_full_text(self, text: str) -> None:
        self._full = text
        self.updateGeometry()
        self._elide()

    def sizeHint(self) -> QSize:
        hint = super().sizeHint()
        m = self.contentsMargins()
        width = self.fontMetrics().horizontalAdvance(self._full) + m.left() + m.right() + 1
        return QSize(width, hint.height())

    def minimumSizeHint(self) -> QSize:
        m = self.contentsMargins()
        width = self.fontMetrics().horizontalAdvance("…") + m.left() + m.right() + 1
        return QSize(width, super().minimumSizeHint().height())

    def _elide(self) -> None:
        avail = self.contentsRect().width()
        text = self.fontMetrics().elidedText(self._full, Qt.TextElideMode.ElideRight, avail)
        if text != self.text():
            self.setText(text)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._elide()


class StatusPanel(QWidget):
    """Содержимое строки состояния. Щелчок по скорости — `limit_clicked(вид, кнопка)`:
    вид «down» (скачивание) или «up» (отдача)."""

    limit_clicked = Signal(str, QWidget)
    quiet_clicked = Signal()  # щелчок по черепахе (тихий режим)
    # Ответ фоновой проверки места: путь и свободные байты (None — неизвестно).
    _free_space_ready = Signal(str, object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        # Свободное место узнаётся в фоновом потоке: недоступный сетевой диск отвечает
        # секундами, и окно не должно ждать. Одновременно — не больше одной проверки; путь,
        # запрошенный во время неё, проверяется следом (только последний).
        self._space_busy = False
        self._space_next: str | None = None
        self._free_space_ready.connect(self._on_free_space)
        layout = QHBoxLayout(self)
        # Поля и промежутки — с учётом полей подписей и кнопок из QSS (6 px по бокам): текст
        # начинается в 14 px от края, между частями 18 px (`.statusbar` макета).
        layout.setContentsMargins(12, 0, 6, 0)
        layout.setSpacing(6)
        self.conn_light = StatusLight()
        layout.addWidget(self.conn_light)
        # «Через VPN» / «Через прокси» / «VPN отключён…» — как идёт трафик (0.5.1).
        self.privacy_label = QLabel()
        self.privacy_label.setFont(_small_font(self))
        self.privacy_label.hide()
        self._privacy = ""
        layout.addSpacing(6)
        layout.addWidget(self.privacy_label)
        layout.addSpacing(6)
        self.down_label = QPushButton()
        self.up_label = QPushButton()
        for button, kind in ((self.down_label, "down"), (self.up_label, "up")):
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.clicked.connect(lambda _=False, k=kind, b=button: self.limit_clicked.emit(k, b))
            layout.addWidget(button)
        # Черепаха: тихий режим (0.5.2). Состояние задаёт окно (`set_quiet`).
        self.quiet_button = QPushButton()
        self.quiet_button.setCheckable(True)
        self.quiet_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.quiet_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.quiet_button.setProperty("iconOnly", True)
        self.quiet_button.clicked.connect(lambda _=False: self.quiet_clicked.emit())
        self._quiet = (False, 0, 0)
        layout.addWidget(self.quiet_button)
        theme_manager().changed.connect(self._show_quiet_icon)
        self._show_quiet_icon()
        layout.addStretch(1)
        self.free_label = _ShrinkLabel()
        layout.addWidget(self.free_label)
        self.retranslate()

    def retranslate(self) -> None:
        """Постоянные надписи на текущем языке. Скорости, связь и свободное место окно
        обновляет само (`set_speeds`, `set_connection`, `set_free_space`)."""
        for button in (self.down_label, self.up_label):
            button.setToolTip(t("limit.tip"))
        self.conn_light.updateGeometry()  # наименьшая ширина — по подписи «Нет сети»
        self.set_privacy(self._privacy)
        self.set_quiet(*self._quiet)

    def set_speeds(self, down: int, up: int, down_limit_kib: int, up_limit_kib: int) -> None:
        self.down_label.setText(speed_text("↓", down, down_limit_kib))
        self.up_label.setText(speed_text("↑", up, up_limit_kib))

    def _show_quiet_icon(self) -> None:
        p = theme_manager().palette()
        size = round(14 * pixel_size(self.font()) / BASE_PX)
        self.quiet_button.setIcon(icons.icon("turtle", p.accent if self._quiet[0] else p.muted,
                                             size))

    def set_quiet(self, on: bool, down_kib: int, up_kib: int) -> None:
        """Черепаха нажата, пока тихий режим включён; в подсказке — тихие ограничения."""
        self._quiet = (on, down_kib, up_kib)

        def limit(kib: int) -> str:
            return format_speed(kib * 1024) if kib > 0 else t("limit.none")

        self.quiet_button.blockSignals(True)
        self.quiet_button.setChecked(on)
        self.quiet_button.blockSignals(False)
        self.quiet_button.setToolTip(t("quiet.tip_on" if on else "quiet.tip_off",
                                       down=limit(down_kib), up=limit(up_kib)))
        self._show_quiet_icon()

    def set_privacy(self, kind: str) -> None:
        """Как идёт трафик: "" (не скрывается — надписи нет), "vpn", "vpn_down", "proxy",
        "proxy_down" (последние два — цветом предупреждения)."""
        self._privacy = kind
        if not kind:
            self.privacy_label.hide()
            return
        self.privacy_label.setText(t(f"privacy.{kind}"))
        role = "warn" if kind.endswith("_down") else "muted"
        if self.privacy_label.property("role") != role:
            self.privacy_label.setProperty("role", role)
            self.privacy_label.style().unpolish(self.privacy_label)
            self.privacy_label.style().polish(self.privacy_label)
        self.privacy_label.show()

    def set_connection(self, kind: str, port: int) -> None:
        if kind == "no_incoming":
            tip = t("connection.no_incoming_tip", port=port)
        elif kind == "offline":
            tip = t("connection.offline_tip")
        else:
            tip = ""
        self.conn_light.set_state(kind, connection_label(kind), tip)

    def set_free_space(self, path: str) -> None:
        """Запрашивает свободное место на диске `path`; подпись обновится, когда придёт ответ."""
        if self._space_busy:
            self._space_next = path
            return
        self._space_busy = True
        # Поток-демон: зависшая проверка недоступного диска не задерживает выход из программы.
        threading.Thread(target=self._check_free_space, args=(path,), daemon=True,
                         name="free-space").start()

    def free_space_busy(self) -> bool:
        return self._space_busy

    def _check_free_space(self, path: str) -> None:
        try:
            free = disk.free_space(path)
        except Exception:  # проверка места не должна ронять программу
            free = None
        try:
            self._free_space_ready.emit(path, free)
        except RuntimeError:
            pass  # окно уже закрыто, пока шла проверка

    def _on_free_space(self, path: str, free: int | None) -> None:
        self._space_busy = False
        nxt, self._space_next = self._space_next, None
        if nxt is not None:
            # Пока шла проверка, запросили ещё раз (другую папку или ту же, но позже): ответ мог
            # устареть, проверяем снова и показываем только свежий.
            self.set_free_space(nxt)
            return
        text = "" if free is None else free_space_text(disk.drive_label(path), free)
        self.free_label.set_full_text(text)
        self.free_label.setToolTip(f"{text}\n{path}" if text else path)


def menu_above(anchor: QWidget, menu: QMenu) -> QPoint:
    """Точка, в которой меню открывается над `anchor` (строка состояния — внизу окна)."""
    pos = anchor.mapToGlobal(QPoint(0, 0))
    pos.setY(pos.y() - menu.sizeHint().height())
    return pos
