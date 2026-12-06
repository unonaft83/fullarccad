"""Keep ribbon menus readable while sharing spare width between their shortcuts."""
from PySide import QtCore, QtGui, QtWidgets as W

from i18n import tr


class MenuButton(W.QPushButton):
    """Reserve space for the caption and arrow, without the dialog-button width."""
    def sizeHint(self):
        hint = super().sizeHint()
        hint.setWidth(self.fontMetrics().horizontalAdvance(self.text()) + 26)
        return hint

    def minimumSizeHint(self):
        return self.sizeHint()


class DocumentTitle(W.QLabel):
    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setPen(self.palette().color(self.foregroundRole()))
        rect = self.contentsRect()
        text = self.fontMetrics().elidedText(self.text(), QtCore.Qt.ElideRight, rect.width())
        painter.drawText(rect, self.alignment(), text)


class RibbonHeader(W.QFrame):
    def resizeEvent(self, event):
        super().resizeEvent(event)
        row = self.layout()
        widgets = [row.itemAt(i).widget() for i in range(row.count())]
        brand = widgets[0]
        margins = row.contentsMargins()
        needed = sum(w.sizeHint().width() for w in widgets if not isinstance(w, DocumentTitle))
        needed += margins.left() + margins.right() + row.spacing() * (len(widgets) - 1)
        brand.setVisible(self.width() >= needed)


class RibbonPage(W.QWidget):
    def __init__(self):
        super().__init__()
        self.groups = []
        self.row = W.QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(3)
        self.more = MenuButton(tr('その他', 'More'))
        self.more.setObjectName('FluxOverflow')
        self.more.setMenu(W.QMenu(self.more))
        self.row.addWidget(self.more)
        self.row.addStretch()

    def add_group(self, frame, label, icons, pinned):
        self.row.insertWidget(len(self.groups), frame)
        self.groups.append((frame, label, icons, pinned))

    def minimumSizeHint(self):
        return QtCore.QSize(0, 0)

    def showEvent(self, event):
        super().showEvent(event)
        self.reflow()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reflow()

    def reflow(self):
        # All group menus get their full text before any group gets a second icon.
        widths = []
        for frame, label, icons, _ in self.groups:
            margins = frame.layout().contentsMargins()
            border = frame.contentsMargins()
            icon_width = icons[0].width()
            label_width = label.sizeHint().width()
            widths.append([margins.left() + margins.right() + border.left() + border.right() +
                           max(label_width, n * icon_width + n - 1)
                           for n in range(1, len(icons) + 1)])
        counts = [1] * len(widths)
        gap = self.row.spacing()
        available = self.width() - sum(w[0] + gap for w in widths)
        if available < 0:
            available -= self.more.sizeHint().width() + gap
            for i in reversed(range(len(counts))):
                if available >= 0:
                    break
                if not self.groups[i][3]:
                    counts[i] = 0
                    available += widths[i][0] + gap
        for n in range(1, max(map(len, widths), default=0)):
            for i, group_widths in enumerate(widths):
                if counts[i] == n and len(group_widths) > n:
                    cost = group_widths[n] - group_widths[n - 1]
                    if cost <= available:
                        counts[i] += 1
                        available -= cost
        hidden = []
        for (frame, label, icons, _), count, sizes in zip(self.groups, counts, widths):
            frame.setVisible(count > 0)
            if count:
                frame.setFixedWidth(sizes[count - 1])
            else:
                hidden.append(label.menu().menuAction())
            for i, icon in enumerate(icons):
                icon.setVisible(i < count)
        menu = self.more.menu()
        if menu.actions() != hidden:
            menu.clear()
            menu.addActions(hidden)
        self.more.setVisible(bool(hidden))
