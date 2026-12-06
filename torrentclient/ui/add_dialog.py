"""Диалог добавления торрента: папка сохранения, «Начать сразу», для .torrent — выбор файлов."""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from torrentclient.args import AddRequest
from torrentclient.ui.formatting import format_size

_CHECKED = Qt.CheckState.Checked


class AddTorrentDialog(QDialog):
    def __init__(self, request: AddRequest, default_dir: str,
                 file_list: list[tuple[str, int]] | None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Добавление торрента")
        self.resize(620, 460 if file_list is not None else 180)
        layout = QVBoxLayout(self)

        if request.kind == "file":
            title = QLabel(Path(request.value).name)
        else:
            title = QLabel("Magnet-ссылка: " + request.value)
            title.setWordWrap(True)
            # Ссылка бывает длиной в несколько строк; полностью она видна в подсказке.
            title.setMaximumHeight(title.fontMetrics().lineSpacing() * 3)
        title.setToolTip(request.value)
        title.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(title)

        dir_row = QHBoxLayout()
        dir_row.addWidget(QLabel("Папка сохранения:"))
        self.dir_edit = QLineEdit(default_dir)
        dir_row.addWidget(self.dir_edit, 1)
        browse = QPushButton("Обзор…")
        browse.clicked.connect(self._browse)
        dir_row.addWidget(browse)
        layout.addLayout(dir_row)

        self._file_items: list[QTreeWidgetItem] = []  # в порядке file_list, как `wanted`
        self.files_tree: QTreeWidget | None = None
        if file_list is not None:
            self.files_tree = self._build_tree(file_list)
            self.files_tree.itemChanged.connect(lambda *_: self._update_ok())
            layout.addWidget(self.files_tree, 1)
        else:
            hint = QLabel("Выбрать файлы можно будет после получения метаданных, "
                          "на вкладке «Файлы».")
            hint.setWordWrap(True)
            layout.addWidget(hint)

        self.start_check = QCheckBox("Начать сразу")
        self.start_check.setChecked(True)
        layout.addWidget(self.start_check)

        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                        | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Добавить")
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

        self.dir_edit.textChanged.connect(lambda _: self._update_ok())
        self._update_ok()

    def _build_tree(self, files: list[tuple[str, int]]) -> QTreeWidget:
        tree = QTreeWidget()
        tree.setHeaderLabels(["Имя", "Размер"])
        tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        tree.header().setStretchLastSection(False)
        right = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        folders: dict[tuple[str, ...], QTreeWidgetItem] = {}
        sizes: dict[tuple[str, ...], int] = {}
        for path, size in files:
            parts = tuple(path.replace("\\", "/").split("/"))
            parent = tree.invisibleRootItem()
            for depth in range(1, len(parts)):
                key = parts[:depth]
                if key not in folders:
                    folders[key] = QTreeWidgetItem(parent, [parts[depth - 1]])
                    folders[key].setFlags(Qt.ItemFlag.ItemIsEnabled
                                          | Qt.ItemFlag.ItemIsUserCheckable
                                          | Qt.ItemFlag.ItemIsAutoTristate)
                parent = folders[key]
                sizes[key] = sizes.get(key, 0) + size
            item = QTreeWidgetItem(parent, [parts[-1], format_size(size)])
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
                          | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(0, _CHECKED)
            item.setTextAlignment(1, right)
            self._file_items.append(item)
        for key, folder in folders.items():
            folder.setText(1, format_size(sizes[key]))
            folder.setTextAlignment(1, right)
        tree.expandAll()
        return tree

    def file_items(self) -> list[QTreeWidgetItem]:
        return list(self._file_items)

    def _browse(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Папка сохранения", self.dir_edit.text())
        if path:
            self.dir_edit.setText(os.path.normpath(path))

    def _update_ok(self) -> None:
        folder = self.dir_edit.text().strip()
        # Относительный путь libtorrent отсчитал бы от текущей папки процесса.
        ok = bool(folder) and os.path.isabs(folder)
        if self.files_tree is not None:
            ok = ok and any(i.checkState(0) == _CHECKED for i in self._file_items)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(ok)

    def result_values(self) -> tuple[str, bool, list[bool] | None]:
        """Папка, «Начать сразу», выбор файлов (None для magnet-ссылки)."""
        wanted = None
        if self.files_tree is not None:
            wanted = [i.checkState(0) == _CHECKED for i in self._file_items]
        return self.dir_edit.text().strip(), self.start_check.isChecked(), wanted
