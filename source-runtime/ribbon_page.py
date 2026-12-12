"""Keep ribbon menus readable while sharing spare width between their shortcuts."""
from PySide import QtCore, QtGui, QtWidgets as W
import FreeCAD as App

from i18n import PREFERENCES, tr


class MenuButton(W.QPushButton):
    """Reserve space for the caption and arrow, without the dialog-button width."""
    def sizeHint(self):
        hint = super().sizeHint()
        hint.setWidth(self.fontMetrics().horizontalAdvance(self.text()) + 26)
        return hint

    def minimumSizeHint(self):
        return self.sizeHint()


class RibbonMenu(W.QMenu):
    def __init__(self, title, parent, pin_menu):
        super().__init__(title, parent)
        self.pin_menu = pin_menu

    def contextMenuEvent(self, event):
        action = self.actionAt(event.pos())
        if action and self.pin_menu(action, event.globalPos()):
            event.accept()
        else:
            super().contextMenuEvent(event)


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
    def __init__(self, key):
        super().__init__()
        self.groups = []
        self.preferences = App.ParamGet(PREFERENCES + '/Ribbon/' + key)
        self.pin_actions = {}
        self.row = W.QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(3)
        self.more = MenuButton(tr('その他', 'More'))
        self.more.setObjectName('FluxOverflow')
        self.more.setMenu(RibbonMenu('', self.more, self._menu_pin))
        self.row.addWidget(self.more)
        self.row.addStretch()

    def add_group(self, key, frame, label, icons, featured, protected):
        group = self.preferences.GetGroup(key)
        for command, icon in icons.items():
            icon.hide()
            self._bind_pin(icon, group, 'Command_' + command, command in featured, command == 'finish_sketch')
        self._bind_pin(label, group, 'Group', False, protected)
        self.pin_actions[label.menu().menuAction()] = (group, 'Group', False, protected)
        self.row.insertWidget(len(self.groups), frame)
        self.groups.append((frame, label, icons, featured, group, protected))

    def _bind_pin(self, widget, preferences, key, default, protected):
        widget.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        widget.customContextMenuRequested.connect(
            lambda pos: self._show_pin(widget.mapToGlobal(pos), preferences, key, default, protected))

    def register_commands(self, menu, group_key, actions, featured):
        preferences = self.preferences.GetGroup(group_key)

        def context(action, position):
            key = actions.get(action)
            if key:
                return self._show_pin(position, preferences, 'Command_' + key,
                                      key in featured, key == 'finish_sketch')
            return False

        menu.pin_menu = context

    def _menu_pin(self, action, position):
        target = self.pin_actions.get(action)
        return self._show_pin(position, *target) if target else False

    def _show_pin(self, position, preferences, key, default, protected):
        if protected:
            return False
        pinned = preferences.GetBool(key, default)
        menu = W.QMenu(self)
        toggle = menu.addAction(tr('リボンからピン留めを外す', 'Unpin from ribbon') if pinned
                                else tr('リボンにピン留め', 'Pin to ribbon'))
        selected = menu.exec(position) == toggle
        menu.deleteLater()
        if selected:
            preferences.SetBool(key, not pinned)
            App.saveParameter()
            self.reflow()
        return True

    def minimumSizeHint(self):
        return QtCore.QSize(0, 0)

    def showEvent(self, event):
        super().showEvent(event)
        self.reflow()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reflow()

    def reflow(self):
        gap = self.row.spacing()
        available = self.width()
        groups = []
        for frame, label, icons, featured, preferences, protected in self.groups:
            margins = frame.layout().contentsMargins()
            borders = frame.contentsMargins()
            padding = margins.left() + margins.right() + borders.left() + borders.right()
            caption = max(80, label.sizeHint().width())
            keys = dict.fromkeys((*featured, *icons))
            commands = [icons[key] for key in keys
                        if icons[key].defaultAction().isVisible()
                        and preferences.GetBool('Command_' + key, key in featured)]
            commands.sort(key=lambda icon: not preferences.GetBool(
                'Command_' + icon.property('FluxCommandKey'), False))
            groups.append({'padding': padding, 'caption': caption, 'commands': commands,
                           'selected': [], 'visible': True, 'protected': protected,
                           'pinned': preferences.GetBool('Group', False), 'width': caption + padding})
        available -= sum(group['width'] + gap for group in groups)
        if available < 0:
            available -= self.more.sizeHint().width() + gap
            for group in sorted(reversed(groups), key=lambda g: g['pinned']):
                if available >= 0:
                    break
                if not group['protected']:
                    group['visible'] = False
                    available += group['width'] + gap

        for rank in range(max((len(group['commands']) for group in groups), default=0)):
            for group in groups:
                if not group['visible'] or len(group['selected']) != rank or rank >= len(group['commands']):
                    continue
                width = group['padding'] + max(group['caption'], 37 * (rank + 1) - 1)
                cost = width - group['width']
                if cost <= available:
                    group['selected'].append((group['commands'][rank], 36))
                    group['width'] = width
                    available -= cost

        # Give each group a chance to label its primary tool first. Qt's hint
        # includes the active font, icon, stylesheet padding and platform style.
        for rank in range(max((len(g['selected']) for g in groups), default=0)):
            for group in groups:
                selected = group['selected']
                if rank >= len(selected):
                    continue
                icon, old_width = selected[rank]
                icon.setText(icon.defaultAction().text().replace('&', '').rstrip('…'))
                icon.setToolButtonStyle(QtCore.Qt.ToolButtonTextBesideIcon)
                width = max(old_width + 1, icon.sizeHint().width())
                content = sum(w for _, w in selected) + len(selected) - 1 + width - old_width
                frame_width = group['padding'] + max(group['caption'], content)
                cost = frame_width - group['width']
                if cost <= available:
                    selected[rank] = (icon, width)
                    group['width'] = frame_width
                    available -= cost
                else:
                    icon.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)

        hidden = []
        for (frame, label, icons, _, _, _), group in zip(self.groups, groups):
            frame.setVisible(group['visible'])
            if group['visible']:
                frame.setFixedWidth(group['width'])
            else:
                hidden.append(label.menu().menuAction())
            selected = group['selected']
            layout = frame.layout().itemAt(0).layout()
            for index, (icon, width) in enumerate(selected):
                layout.removeWidget(icon)
                layout.insertWidget(index, icon)
                icon.setFixedWidth(width)
            visible = {icon for icon, _ in selected}
            for icon in icons.values():
                icon.setVisible(icon in visible)
            if group['visible']:
                frame.layout().invalidate()
                frame.layout().activate()
        menu = self.more.menu()
        if menu.actions() != hidden:
            menu.clear()
            menu.addActions(hidden)
        self.more.setVisible(bool(hidden))
