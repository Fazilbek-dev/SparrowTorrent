"""Окно «Добавить торрент» (макет, раздел 3): папка сохранения со свободным местом, галочка
«отдельная папка», список файлов с приоритетами, «Начать сразу» и «Скачивать первым».

Для magnet-ссылки файлов ещё нет: вместо списка — пояснение, а выбор «отдельная папка»
движок применит, когда придут сведения о торренте.

Программы в торренте (`safety`) при открытии сняты; полоса над списком возвращает их одним
нажатием, кроме маскирующихся — их отмечают только вручную.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl, QUrlQuery
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from torrentclient import disk, safety
from torrentclient.categories import by_id, suggest
from torrentclient.args import AddRequest
from torrentclient.engine import FileView, TorrentMeta, single_file_folder
from torrentclient.i18n import t
from torrentclient.ui import icons
from torrentclient.ui.details import COL_PRIORITY, COL_SIZE, NORMAL, ROW_HEIGHT, FileTree
from torrentclient.ui.programs_bar import ProgramsBar
from torrentclient.ui.theme import theme_manager
from torrentclient.ui.widgets import text_scale
from torrentclient.ui.wording import (
    files_summary,
    free_space_text,
    priority_hint,
    selected_text,
    subfolder_text,
)

WIDTH = 640  # `.dialog` макета
MAX_ROWS = 7  # столько строк списка файлов видно без прокрутки
SOURCE_WIDTH = 260  # имя .torrent-файла или ссылка в заголовке, дальше — многоточие
# Место на диске проверяется, когда в поле папки перестали печатать: на недоступном сетевом
# пути проверка может зависнуть, и делать её на каждую букву нельзя.
SPACE_DELAY_MS = 300


@dataclass(frozen=True)
class AddChoice:
    """Что выбрал пользователь. `file_priorities` — None для magnet-ссылки.
    `skipped_programs` — программы, снятые правилом и так и не выбранные."""
    save_dir: str
    start: bool
    subfolder: bool
    first: bool
    file_priorities: list[int] | None
    skipped_programs: list[int] = field(default_factory=list)
    # Порядок в файлах (0.6.1): id категории ("auto" — определится сама), папка, выбранная
    # вручную (None — папка категории или по умолчанию).
    category: str | None = None
    target_dir: str | None = None


def dialog_files(meta: TorrentMeta) -> tuple[str, list[FileView]]:
    """Имя отдельной папки и файлы для списка.

    У многофайлового торрента имя — его корневая папка, и в списке она не повторяется (видно
    только её содержимое); у торрента из одного файла — имя файла без расширения."""
    split = [Path(p).parts for p, _ in meta.files]
    if len(split) == 1 and len(split[0]) == 1:
        folder = single_file_folder(split[0][0])
        paths = [split[0][0]]
    elif split and all(len(parts) > 1 and parts[0] == split[0][0] for parts in split):
        folder = split[0][0]
        paths = ["/".join(parts[1:]) for parts in split]
    else:
        folder = meta.name
        paths = ["/".join(parts) for parts in split]
    files = [FileView(i, path, size, 0.0, NORMAL)
             for i, (path, (_, size)) in enumerate(zip(paths, meta.files))]
    return folder, files


def magnet_name(uri: str) -> str:
    """Название из параметра `dn` magnet-ссылки, если оно там есть («+» — пробел).
    Управляющие и невидимые символы (перевод строки, табуляция, знаки направления) убираются."""
    encoded = QUrl.ComponentFormattingOption.FullyEncoded
    query = QUrlQuery(QUrl(uri).query(encoded))
    raw = query.queryItemValue("dn", encoded).replace("+", "%20")
    name = QUrl.fromPercentEncoding(raw.encode("ascii", "ignore"))
    return "".join(ch for ch in name if ch.isprintable()).strip()


def _label(text: str, role: str = "") -> QLabel:
    label = QLabel(text)
    if role:
        label.setProperty("role", role)
    return label


def _set_role(widget: QWidget, role: str) -> None:
    if widget.property("role") != role:
        widget.setProperty("role", role)
        widget.style().unpolish(widget)
        widget.style().polish(widget)


class AddTorrentDialog(QDialog):
    def __init__(self, request: AddRequest, default_dir: str, meta: TorrentMeta | None,
                 subfolder: bool, parent: QWidget | None = None,
                 categories: list | None = None, source: str | None = None,
                 source_tip: str | None = None) -> None:
        super().__init__(parent)
        # Скачанный по ссылке (0.6.3): в заголовке — имя торрента и сайт, а не временный файл.
        self._source, self._source_tip = source, source_tip
        self._categories = list(categories or [])
        self._default_dir = default_dir
        self._manual_dir = False  # папку правили руками — категория её не трогает
        self.setWindowTitle(t("add.title"))
        folder, files = dialog_files(meta) if meta is not None else ("", [])
        self._sizes = [f.size for f in files]
        self._names = [Path(f.path).name for f in files]
        # Программы сняты с самого начала; маскирующиеся — среди них.
        programs, disguised = safety.classify([f.path for f in files])
        self._skipped = programs
        self._disguised = disguised
        skipped = set(programs)
        files = [FileView(f.index, f.path, f.size, f.progress, 0) if f.index in skipped else f
                 for f in files]
        self._list_grows = False  # список длиннее MAX_ROWS строк растёт вместе с окном

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._build_head(request))

        body = QWidget()
        col = QVBoxLayout(body)
        col.setContentsMargins(20, 17, 20, 17)
        col.setSpacing(0)
        layout.addWidget(body, 1)

        # Название и размер.
        name_row = QHBoxLayout()
        name_row.setSpacing(16)
        if meta is not None:
            name = meta.name
        else:
            name = magnet_name(request.value) or t("add.magnet_title")
        self.name_label = _label(name, "strong")
        self.name_label.setWordWrap(True)
        self.name_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.name_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        name_row.addWidget(self.name_label, 1)
        summary = files_summary(sum(self._sizes), len(files)) if meta is not None else ""
        self.size_label = _label(summary, "muted")
        self.size_label.setVisible(bool(summary))
        name_row.addWidget(self.size_label, 0, Qt.AlignmentFlag.AlignTop)
        col.addLayout(name_row)
        col.addSpacing(14)

        # «Категория» (0.6.1): подсказана по содержимому; смена подставляет её папку.
        cat_row = QHBoxLayout()
        cat_row.setSpacing(10)
        cat_row.addWidget(_label(t("add.category"), "small"))
        self.category_combo = QComboBox()
        if meta is None:
            self.category_combo.addItem(t("category.auto"), "auto")
        self.category_combo.addItem(t("category.none"), None)
        for c in self._categories:
            self.category_combo.addItem(c.name, c.id)
        cat_row.addWidget(self.category_combo, 1)
        col.addLayout(cat_row)
        col.addSpacing(10)

        # «Сохранить в» с «Обзор…» внутри поля, под ним — свободное место.
        self.save_label = _label(t("add.save_to"), "small")
        col.addWidget(self.save_label)
        col.addSpacing(5)
        self.dir_edit = QLineEdit(default_dir)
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
        col.addSpacing(8)
        self.space_icon = QLabel()
        self.space_label = _label("", "hint-good")
        self.space_label.setWordWrap(True)
        self._space_row = QWidget()
        space = QHBoxLayout(self._space_row)
        space.setContentsMargins(0, 0, 0, 0)
        space.setSpacing(6)
        space.addWidget(self.space_icon)
        space.addWidget(self.space_label, 1)
        col.addWidget(self._space_row)
        col.addSpacing(10)

        # «Отдельная папка».
        self.subfolder_check = QCheckBox(subfolder_text(folder))
        self.subfolder_check.setChecked(subfolder)
        col.addWidget(self.subfolder_check)
        col.addSpacing(3)
        self.subfolder_hint = _label(t("add.subfolder_hint"), "hint")
        self.subfolder_hint.setContentsMargins(24, 0, 0, 0)  # под текстом, а не под галочкой
        col.addWidget(self.subfolder_hint)
        col.addSpacing(14)

        # Файлы.
        box = QFrame()
        box.setProperty("role", "outline")
        box_col = QVBoxLayout(box)
        box_col.setContentsMargins(9, 5, 9, 7)
        box_col.setSpacing(6)
        self.files_tree: FileTree | None = None
        self.placeholder: QLabel | None = None
        self.selected_label: QLabel | None = None
        self.select_all_button: QPushButton | None = None
        self.clear_all_button: QPushButton | None = None
        self.programs_bar = ProgramsBar(self)  # у magnet-ссылки не показывается
        self.programs_bar.download_requested.connect(self._download_programs)
        if meta is not None:
            self.files_tree = self._build_tree(files)
            self.files_tree.set_marks(self._skipped, self._disguised)
            box_col.addWidget(self.programs_bar)
            box_col.addWidget(self.files_tree, 1)
            box_col.addLayout(self._build_totals())
            col.addWidget(box, 1 if self._list_grows else 0)
        else:
            self.placeholder = _label(t("add.no_files_yet"), "muted")
            self.placeholder.setWordWrap(True)
            self.placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.placeholder.setContentsMargins(12, 18, 12, 18)
            box_col.addWidget(self.placeholder)
            col.addWidget(box)

        # «Начать сразу», «Скачивать первым».
        col.addSpacing(13)
        options = QHBoxLayout()
        options.setSpacing(24)
        self.start_check = QCheckBox(t("add.start"))
        self.start_check.setChecked(True)
        self.first_check = QCheckBox(t("add.first"))
        self.first_check.setToolTip(priority_hint("high"))
        options.addWidget(self.start_check)
        options.addWidget(self.first_check)
        options.addStretch(1)
        col.addLayout(options)
        if not self._list_grows:
            col.addStretch(1)  # окно растянули — лишнее место под галочками, а не в списке

        layout.addWidget(self._build_actions())

        # Свободное место: последнее известное и для какой папки оно получено.
        self._free: int | None = None
        self._free_path = ""
        self.space_timer = QTimer(self)
        self.space_timer.setSingleShot(True)
        self.space_timer.setInterval(SPACE_DELAY_MS)
        self.space_timer.timeout.connect(self._check_space)
        self.dir_edit.textChanged.connect(self._on_folder_edited)
        self.dir_edit.textEdited.connect(self._on_dir_typed)
        if meta is not None:
            suggested = suggest(meta.files, self._categories)
            self.category_combo.setCurrentIndex(self.category_combo.findData(suggested))
            self._apply_category()
        self.category_combo.currentIndexChanged.connect(self._apply_category)
        theme_manager().changed.connect(self._update)
        self._check_space()
        # Подписи с переносом строк: высота — для ширины окна, а не для ширины sizeHint().
        height = self.layout().heightForWidth(WIDTH)
        self.resize(WIDTH, height if height > 0 else self.sizeHint().height())

    def showEvent(self, event) -> None:
        super().showEvent(event)
        # Поле папки без фокуса не подсвечено, а Enter сразу добавляет.
        self.add_button.setFocus()

    # --- построение ---

    def _build_head(self, request: AddRequest) -> QFrame:
        head = QFrame()
        head.setProperty("role", "header")
        row = QHBoxLayout(head)
        row.setContentsMargins(20, 16, 20, 16)
        row.setSpacing(16)
        row.addWidget(_label(t("add.title"), "title"))
        row.addStretch(1)
        source = t("add.magnet_title") if request.kind == "magnet" else Path(request.value).name
        source = self._source or source
        self.source_label = _label("", "small")
        self.source_label.setText(self.source_label.fontMetrics().elidedText(
            source, Qt.TextElideMode.ElideMiddle, SOURCE_WIDTH))
        self.source_label.setToolTip(self._source_tip or request.value)
        row.addWidget(self.source_label)
        return head

    def _build_tree(self, files: list[FileView]) -> FileTree:
        tree = FileTree(show_progress=False)
        tree.setHeaderHidden(True)
        # Как в макете: имя, приоритет, размер.
        header = tree.header()
        header.moveSection(header.visualIndex(COL_PRIORITY), header.visualIndex(COL_SIZE))
        tree.set_files(files)
        # Без папок отступ под стрелку раскрытия не нужен.
        tree.setRootIsDecorated(any(tree.topLevelItem(i).childCount()
                                    for i in range(tree.topLevelItemCount())))
        # Высота — по числу строк (до MAX_ROWS); длинный список прокручивается и растёт
        # вместе с окном.
        rows = len(files) + sum(1 for _ in self._folders(tree))
        height = round(ROW_HEIGHT * text_scale(tree)) * max(1, min(rows, MAX_ROWS)) + 2
        tree.setMinimumHeight(height)
        self._list_grows = rows > MAX_ROWS
        if not self._list_grows:
            tree.setMaximumHeight(height)
        tree.edited.connect(self._update)
        return tree

    @staticmethod
    def _folders(tree: FileTree):
        stack = [tree.topLevelItem(i) for i in range(tree.topLevelItemCount())]
        while stack:
            item = stack.pop()
            if item.childCount():
                yield item
                stack.extend(item.child(i) for i in range(item.childCount()))

    def _build_totals(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(4)
        self.select_all_button = QPushButton(t("add.select_all"))
        self.clear_all_button = QPushButton(t("add.clear_all"))
        for button in (self.select_all_button, self.clear_all_button):
            button.setProperty("role", "link")
            button.setAutoDefault(False)
            row.addWidget(button)
        self.select_all_button.clicked.connect(self._select_all)
        self.clear_all_button.clicked.connect(self._clear_all)
        row.addStretch(1)
        self.selected_label = _label("", "hint")
        row.addWidget(self.selected_label)
        return row

    def _build_actions(self) -> QFrame:
        footer = QFrame()
        footer.setProperty("role", "footer")
        row = QHBoxLayout(footer)
        row.setContentsMargins(20, 12, 20, 12)
        row.setSpacing(8)
        row.addStretch(1)
        self.cancel_button = QPushButton(t("button.cancel"))
        self.cancel_button.setAutoDefault(False)
        self.cancel_button.clicked.connect(self.reject)
        self.add_button = QPushButton(t("add.button"))
        self.add_button.setProperty("primary", True)
        self.add_button.setDefault(True)
        self.add_button.clicked.connect(self.accept)
        row.addWidget(self.cancel_button)
        row.addWidget(self.add_button)
        return footer

    # --- файлы ---

    def file_items(self) -> list[QTreeWidgetItem]:
        return self.files_tree.file_items() if self.files_tree is not None else []

    def set_file_priority(self, index: int, priority: int) -> None:
        if self.files_tree is not None:
            self.files_tree.set_file_priority(index, priority)

    def _select_all(self) -> None:
        """Невыбранные файлы — «Обычный»; у выбранных приоритет остаётся. Маскирующиеся
        программы — только вручную."""
        if self.files_tree is not None:
            locked = self.files_tree.locked()
            off = [i for i, p in enumerate(self.files_tree.priorities())
                   if p == 0 and i not in locked]
            self.files_tree.set_priorities(off, NORMAL)

    def _download_programs(self) -> None:
        """«Скачать и их»: снятые правилом программы, кроме маскирующихся, — «Обычный»."""
        if self.files_tree is not None:
            prios = self.files_tree.priorities()
            locked = set(self._disguised)
            self.files_tree.set_priorities(
                [i for i in self._skipped if i not in locked and prios[i] == 0], NORMAL)

    def _show_programs(self) -> None:
        if self.files_tree is None:
            return
        prios = self.files_tree.priorities()
        locked = set(self._disguised)
        plain = [i for i in self._skipped if i not in locked]
        pending = any(prios[i] == 0 for i in plain)
        self.programs_bar.set_state([self._names[i] for i in plain],
                                    [self._names[i] for i in self._disguised], pending, pending)

    def _clear_all(self) -> None:
        if self.files_tree is not None:
            self.files_tree.set_priorities(range(len(self._sizes)), 0)

    def _selected_size(self) -> int:
        if self.files_tree is None:
            return 0
        return sum(size for size, p in zip(self._sizes, self.files_tree.priorities()) if p > 0)

    # --- папка, место, «Добавить» ---

    def _browse(self) -> None:
        path = QFileDialog.getExistingDirectory(self, t("add.save_to"), self.dir_edit.text())
        if path:
            self._manual_dir = True
            self.dir_edit.setText(os.path.normpath(path))

    def _on_dir_typed(self, _text: str) -> None:
        self._manual_dir = True

    def _apply_category(self, *_) -> None:
        """Категория выбрана: её папка — в поле, пока папку не правили руками."""
        if self._manual_dir:
            return
        found = by_id(self._categories, self.category_combo.currentData())
        self.dir_edit.setText(found.path if found is not None else self._default_dir)

    def _folder(self) -> str:
        return self.dir_edit.text().strip()

    def _on_folder_edited(self) -> None:
        self.space_timer.start()  # перезапуск: проверится только последнее значение
        self._update()

    def _check_space(self) -> None:
        self.space_timer.stop()
        self._free_path = self._folder()
        self._free = disk.free_space(self._free_path)
        self._update()

    def _update(self) -> None:
        """Подсказка о месте, «Выбрано …» и доступность «Добавить». К диску не обращается:
        место — последнее известное (`_check_space`)."""
        self._show_programs()
        folder = self._folder()
        selected = self._selected_size()
        if self.files_tree is not None:
            self.selected_label.setText(selected_text(selected, sum(self._sizes)))
            text, enough = disk.hint_for_free(self._free, self._free_path, selected)
        else:
            # Размер ещё неизвестен: только сколько свободно, без «хватит».
            text = "" if self._free is None else free_space_text(
                disk.drive_label(self._free_path), self._free)
            enough = True
        self._show_space(text, enough, verdict=self.files_tree is not None)
        # Относительный путь libtorrent отсчитал бы от текущей папки процесса.
        ok = bool(folder) and os.path.isabs(folder)
        if self.files_tree is not None:
            # Выбран хоть один файл (и пустой файл тоже считается).
            ok = ok and any(p > 0 for p in self.files_tree.priorities())
        self.add_button.setEnabled(ok)

    def _show_space(self, text: str, enough: bool, verdict: bool) -> None:
        self.space_label.setText(text)
        self.space_label.setVisible(bool(text))
        self._space_row.setVisible(bool(text))
        p = theme_manager().palette()
        if not verdict:
            role, name, color = "hint", "", p.muted
        elif enough:
            role, name, color = "hint-good", "check", p.good
        else:
            role, name, color = "hint-bad", "error", p.bad
        _set_role(self.space_label, role)
        size = round(12 * text_scale(self.space_label))
        self.space_icon.setVisible(bool(name) and bool(text))
        if name:
            self.space_icon.setPixmap(icons.pixmap(name, color, size))

    # --- результат ---

    def choice(self) -> AddChoice:
        prios = self.files_tree.priorities() if self.files_tree is not None else None
        skipped = [i for i in self._skipped if prios is not None and prios[i] == 0]
        return AddChoice(self._folder(), self.start_check.isChecked(),
                         self.subfolder_check.isChecked(), self.first_check.isChecked(), prios,
                         skipped, self.category_combo.currentData(),
                         self._folder() if self._manual_dir else None)
