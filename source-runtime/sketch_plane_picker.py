"""Temporary origin grids for choosing a sketch support in the 3D view."""
import math

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets as W
from pivy import coin

from grid import Grid
from i18n import tr


V = App.Vector
PLANES = {
    "XY": (V(1, 0, 0), V(0, 1, 0), (0.30, 0.62, 1.0)),
    "XZ": (V(1, 0, 0), V(0, 0, 1), (0.36, 0.76, 0.43)),
    "YZ": (V(0, 1, 0), V(0, 0, 1), (1.0, 0.46, 0.36)),
}


class PlanePicker(QtCore.QObject):
    def __init__(self, ws, doc):
        super().__init__(ws.main)
        self.ws, self.doc = ws, doc
        self.view = Gui.activeDocument().activeView()
        self.viewport = self.view.graphicsView().viewport()
        self.graph = self.view.getSceneGraph()
        self.root = coin.SoSeparator()
        self.press = None
        self.old_camera = None
        self.active = True
        if not doc.Objects:
            self.old_camera = self.view.getCamera()
            from origin_view import go
            go(ws)
        camera = self.view.getCameraNode()
        height = (camera.height.getValue() if hasattr(camera, "height") else
                  2 * camera.focalDistance.getValue() * math.tan(camera.heightAngle.getValue() / 2))
        self.size = height * .30
        pick = coin.SoPickStyle()
        pick.style = coin.SoPickStyle.UNPICKABLE
        self.root.addChild(pick)
        toward_eye = self.view.getCameraOrientation().multVec(V(0, 0, 1))
        self.axes = {}
        for name, (u, v, color) in PLANES.items():
            # Place the patches in the octant facing the viewer so their interiors
            # remain individually selectable in the initial isometric view.
            u = u if toward_eye.dot(u) >= 0 else -u
            v = v if toward_eye.dot(v) >= 0 else -v
            self.axes[name] = (u, v)
            points = []
            for i in range(7):
                offset = self.size * i / 6
                points.extend((tuple(u*offset), tuple(u*offset + v*self.size),
                               tuple(v*offset), tuple(v*offset + u*self.size)))
            self.root.addChild(Grid.lines(points, color, 1.5))
            label = coin.SoSeparator()
            ink = coin.SoBaseColor()
            ink.rgb = color
            label.addChild(ink)
            font = coin.SoFont()
            font.size = 16
            label.addChild(font)
            move = coin.SoTranslation()
            move.translation = tuple((u + v) * (self.size * .85))
            label.addChild(move)
            text = coin.SoText2()
            text.string = name
            label.addChild(text)
            self.root.addChild(label)
        self.graph.addChild(self.root)
        ws.grid.selecting_plane = True
        ws.grid.hide()
        self.bar = W.QFrame(self.viewport)
        self.bar.setAutoFillBackground(True)
        row = W.QHBoxLayout(self.bar)
        row.setContentsMargins(4, 2, 4, 2)
        row.addWidget(W.QLabel(tr("Plane or face")))
        for name in PLANES:
            button = W.QToolButton()
            button.setText(name)
            button.clicked.connect(lambda checked=False, key=name: self.choose(key))
            row.addWidget(button)
        cancel = W.QPushButton(tr("Cancel"))
        cancel.clicked.connect(lambda: self.close())
        row.addWidget(cancel)
        self.bar.adjustSize()
        self.position_bar()
        self.bar.show()
        self.bar.raise_()
        self.ws.main.statusBar().showMessage(tr("Choose an origin plane or a planar face."))
        W.QApplication.instance().installEventFilter(self)
        Gui.Selection.addObserver(self)

    def position_bar(self):
        self.bar.move(max(0, (self.viewport.width()-self.bar.width())//2),
                      8 if self.viewport.width() > 850 else max(0, self.viewport.height()-self.bar.height()-48))

    def close(self, restore_camera=True):
        if not self.active:
            return
        self.active = False
        self.ws.plane_picker = None
        Gui.Selection.removeObserver(self)
        W.QApplication.instance().removeEventFilter(self)
        self.graph.removeChild(self.root)
        if restore_camera and self.old_camera and App.ActiveDocument == self.doc:
            self.view.setCamera(self.old_camera)
        try:
            self.bar.hide()
            self.bar.deleteLater()
        except RuntimeError:
            pass  # Closing the document also destroys its viewport.
        self.ws.main.statusBar().clearMessage()
        self.ws.grid.selecting_plane = False
        self.ws.grid.update()
        self.deleteLater()

    def choose(self, plane=None, obj=None, face=None):
        if not self.active or App.ActiveDocument != self.doc:
            return
        self.close(False)
        self.ws.safe(lambda: self.ws.begin_sketch(self.doc, plane, obj, face))

    def addSelection(self, doc, name, sub, point):
        if self.active and doc == self.doc.Name and sub.rsplit(".", 1)[-1].startswith("Face"):
            obj = self.doc.getObject(name)
            from model_planes import planar_face
            if planar_face(obj, sub):
                QtCore.QTimer.singleShot(0, lambda: self.choose(obj=obj, face=sub))
            else:
                self.ws.main.statusBar().showMessage(tr("Select a flat face or an origin plane."))

    def hit(self, point):
        width, height = self.view.getSize()
        click = QtCore.QPointF(point.x()*width/self.viewport.width(),
                               (self.viewport.height()-1-point.y())*height/self.viewport.height())
        eye = self.view.getCameraOrientation().multVec(V(0, 0, 1))
        hits = []
        for name, (u, v) in self.axes.items():
            patch = QtGui.QPolygonF([QtCore.QPointF(*self.view.getPointOnScreen(p*self.size))
                                     for p in (V(), u, u+v, v)])
            if patch.containsPoint(click, QtCore.Qt.OddEvenFill):
                hits.append((eye.dot(u+v), name))
        return max(hits)[1] if hits else None

    def eventFilter(self, widget, event):
        kind = event.type()
        if kind == QtCore.QEvent.KeyPress and event.key() == QtCore.Qt.Key_Escape:
            self.close()
            return True
        if widget != self.viewport:
            return False
        if kind == QtCore.QEvent.Resize:
            self.position_bar()
        if kind == QtCore.QEvent.MouseButtonPress and event.button() == QtCore.Qt.LeftButton:
            pos = event.position().toPoint()
            if event.modifiers() or self.ws.cube.hit(self.view, widget, pos):
                return False
            width, height = self.view.getSize()
            xy = (int(pos.x()*width/widget.width()), int((widget.height()-1-pos.y())*height/widget.height()))
            info = self.view.getObjectInfo(xy)
            if info:
                obj = self.doc.getObject(info.get("Object", ""))
                face = info.get("Component", "")
                from model_planes import planar_face
                if planar_face(obj, face):
                    self.press = (pos, (None, obj, face))
                    return True
                return False
            key = self.hit(pos)
            if key:
                self.press = (pos, (key,))
                return True
        if kind == QtCore.QEvent.MouseButtonRelease and event.button() == QtCore.Qt.LeftButton and self.press:
            pos, support = self.press
            self.press = None
            if (event.position().toPoint()-pos).manhattanLength() < W.QApplication.startDragDistance():
                self.choose(*support)
            return True
        return False
