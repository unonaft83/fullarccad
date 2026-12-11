"""A local file browser for FCStd documents and their FreeCAD backup copies."""
import json
import re
from datetime import datetime
from pathlib import Path
from zipfile import BadZipFile, ZipFile
import FreeCAD as App
from PySide import QtCore, QtGui, QtWidgets as W
import example_tools
import recent_files
from i18n import tr


def versions(path):
    filename = re.escape(path.name)
    stem = re.escape(path.stem)
    pattern = re.compile(rf'(?:{filename}[0-9]+|{stem}\.[^.]+\.FCBak)', re.IGNORECASE)
    return sorted((p for p in path.parent.iterdir() if pattern.fullmatch(p.name) and p.is_file()),
                  key=lambda p: p.stat().st_mtime, reverse=True)


class Projects(W.QDockWidget):
    def __init__(self, ws):
        super().__init__(tr('Projects'), ws.main)
        self.ws = ws
        self.setObjectName('FullArcCADProjects')
        self.prefs = App.ParamGet('User parameter:BaseApp/Preferences/FluxCAD/Projects')
        body = W.QWidget()
        layout = W.QVBoxLayout(body)
        folder = W.QPushButton(tr('Choose folder…'))
        folder.clicked.connect(self.choose_folder)
        layout.addWidget(folder)
        self.tabs = W.QTabBar()
        for name in ('Folder', 'Recent Files', 'Pinned'):
            self.tabs.addTab(tr(name))
        self.tabs.setCurrentIndex(0 if self.prefs.GetString('Folder') else 1)
        layout.addWidget(self.tabs)
        self.files = W.QTreeWidget()
        self.files.setRootIsDecorated(False)
        self.files.setHeaderLabels([tr('Name'), tr('Modified')])
        self.files.header().setStretchLastSection(False)
        self.files.header().setSectionResizeMode(0, W.QHeaderView.Stretch)
        self.files.header().setSectionResizeMode(1, W.QHeaderView.ResizeToContents)
        self.files.itemDoubleClicked.connect(lambda item, column: ws.safe(lambda: recent_files.open_recent(item.data(0, QtCore.Qt.UserRole))))
        layout.addWidget(self.files)
        self.thumbnail = W.QLabel()
        self.thumbnail.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(self.thumbnail)
        self.path_label = W.QLabel()
        self.path_label.setTextFormat(QtCore.Qt.PlainText)
        self.path_label.setWordWrap(True)
        self.path_label.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        layout.addWidget(self.path_label)
        self.pin = W.QPushButton()
        self.pin.clicked.connect(self.toggle_pin)
        self.backups = W.QPushButton(tr('Saved versions…'))
        self.backups.clicked.connect(lambda: ws.safe(self.open_version))
        for widget in (self.pin, self.backups):
            layout.addWidget(widget)
        examples = W.QPushButton(tr('Open working copy of example…'))
        examples.clicked.connect(lambda: ws.safe(lambda: example_tools.show(ws)))
        layout.addWidget(examples)
        self.setWidget(body)
        self.tabs.currentChanged.connect(self.refresh)
        self.files.itemSelectionChanged.connect(self.details)

    def pinned(self):
        try:
            data = json.loads(self.prefs.GetString('Pinned', '[]'))
        except ValueError:
            return []
        return [Path(s) for s in data if isinstance(s, str)] if isinstance(data, list) else []

    def current(self):
        item = self.files.currentItem()
        return Path(item.data(0, QtCore.Qt.UserRole)) if item else None

    def choose_folder(self):
        folder = W.QFileDialog.getExistingDirectory(self, tr('Choose folder…'), self.prefs.GetString('Folder'))
        if folder:
            self.prefs.SetString('Folder', folder)
            self.tabs.setCurrentIndex(0)
            self.refresh()

    def refresh(self, *args):
        selected = self.current()
        index = self.tabs.currentIndex()
        folder = self.prefs.GetString('Folder')
        paths = self.pinned()
        if index == 0:
            try:
                paths = sorted(Path(folder).iterdir(), key=lambda p: p.name.casefold()) if folder else []
            except OSError:
                paths = []
        elif index == 1:
            prefs = App.ParamGet('User parameter:BaseApp/Preferences/RecentFiles')
            paths = map(Path, recent_files.recent_paths(prefs))
        self.files.blockSignals(True)
        try:
            self.files.clear()
            for path in paths:
                if path.suffix.lower() != '.fcstd':
                    continue
                try:
                    if not path.is_file():
                        continue
                    modified = datetime.fromtimestamp(path.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                except OSError:
                    continue
                item = W.QTreeWidgetItem(self.files, [path.name, modified])
                item.setData(0, QtCore.Qt.UserRole, str(path))
                item.setToolTip(0, str(path))
                if path == selected:
                    self.files.setCurrentItem(item)
            if not self.current() and self.files.topLevelItemCount():
                self.files.setCurrentItem(self.files.topLevelItem(0))
        finally:
            self.files.blockSignals(False)
        self.details()

    def details(self):
        path = self.current()
        self.pin.setEnabled(bool(path))
        self.backups.setEnabled(bool(path))
        self.pin.setText(tr('Unpin file') if path in self.pinned() else tr('Pin file'))
        self.thumbnail.clear()
        self.path_label.setText(str(path) if path else self.prefs.GetString('Folder') if self.tabs.currentIndex() == 0 else '')
        if not path:
            return
        try:
            with ZipFile(path) as archive:
                entry = archive.getinfo('thumbnails/Thumbnail.png')
                if entry.file_size <= 2_000_000:
                    image = QtGui.QImage.fromData(archive.read(entry), 'PNG')
                    if not image.isNull():
                        self.thumbnail.setPixmap(QtGui.QPixmap.fromImage(image).scaled(
                            128, 96, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        except (OSError, KeyError, BadZipFile, RuntimeError):
            pass

    def toggle_pin(self):
        path = self.current()
        if path:
            paths = self.pinned()
            if path in paths:
                paths.remove(path)
            else:
                paths.append(path)
            self.prefs.SetString('Pinned', json.dumps([str(p) for p in paths]))
            self.refresh()

    def open_version(self):
        path = self.current()
        if not path:
            return
        backups = versions(path)
        if not backups:
            W.QMessageBox.information(self, tr('Saved versions…'), tr('No backups found in this folder.'))
            return
        name, ok = W.QInputDialog.getItem(self, tr('Saved versions…'), path.name, [p.name for p in backups], 0, False)
        if ok:
            source = path.parent / name
            dest, _ = W.QFileDialog.getSaveFileName(self, tr('Open version as a copy…'),
                str(path.with_name(path.stem + '-copy.FCStd')), 'FreeCAD (*.FCStd)', options=W.QFileDialog.DontConfirmOverwrite)
            if dest:
                if Path(dest).suffix.lower() != '.fcstd':
                    raise ValueError(tr('Choose a new filename for the copy.'))
                example_tools.copy_new_file(source, Path(dest))
                recent_files.open_recent(dest)
                self.refresh()

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()
