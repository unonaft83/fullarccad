"""Navigate the document graph without changing feature order or visibility."""
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets as W
from i18n import tr
import model


def related(obj, direction, entries):
    """Traverse hidden helper features to the next public operation on each path."""
    pending = list(getattr(obj, direction))
    visited = {obj.Name}
    found = set()
    while pending:
        other = pending.pop()
        if other.Document != obj.Document or other.Name in visited:
            continue
        visited.add(other.Name)
        if other.Name in entries:
            found.add(other.Name)
        else:
            pending.extend(getattr(other, direction))
    return [obj.Document.getObject(name) for name in entries if name in found]


def error_reason(obj):
    if getattr(obj, 'FluxOperationPattern', False) and obj.Error:
        return obj.Error
    if not obj.isValid():
        return obj.getStatusString() or tr('Recompute failed')
    return getattr(obj, 'AssemblyError', '') or ''


def first_error(doc):
    failed = [obj for obj in doc.Objects if error_reason(obj)]
    names = {obj.Name for obj in failed}
    return next((obj for obj in failed if not any(
        dep.Document == doc and dep.Name in names for dep in obj.OutListRecursive
    )), failed[0] if failed else None)


def links(menu, ws, obj):
    entries = ws.history_items
    for title, direction in [('Inputs', 'OutList'), ('Dependent operations', 'InList')]:
        options = related(obj, direction, entries)
        if options:
            group = menu.addMenu(tr(title))
            for other in options:
                group.addAction(other.Label, lambda checked=False, o=other: ws.reveal_history(o))


def shared_faces(menu, ws, obj):
    selected = [s for s in Gui.Selection.getSelectionEx() if s.Object == obj]
    faces = [f for s in selected for f in s.SubObjects if getattr(f, 'ShapeType', '') == 'Face']
    if not faces:
        return
    matches = []
    for other in obj.OutListRecursive:
        if other.Document != obj.Document or other.Name not in ws.history_items or not hasattr(other, 'Shape'):
            continue
        if any(f.isSame(candidate) for candidate in other.Shape.Faces for f in faces):
            matches.append(other)
    if matches:
        group = menu.addMenu(tr('Steps sharing the selected face'))
        for other in matches:
            group.addAction(other.Label, lambda checked=False, o=other: ws.reveal_history(o))


class FeaturePreview(W.QDialog):
    """Read-only isometric outlines of the selected feature and its inputs."""
    def __init__(self, ws, obj):
        super().__init__(ws.main)
        self.setWindowTitle(tr('Feature history'))
        self.resize(560, 420)
        sources = {o.Name for o in obj.OutListRecursive if o.Document == obj.Document}
        self.steps = [obj.Document.getObject(name) for name in ws.history_items
                      if name in sources and hasattr(obj.Document.getObject(name), 'Shape')] + [obj]
        layout = W.QVBoxLayout(self)
        self.caption = W.QLabel()
        self.caption.setTextFormat(QtCore.Qt.PlainText)
        layout.addWidget(self.caption)
        self.scene = W.QGraphicsScene(self)
        self.view = W.QGraphicsView(self.scene)
        self.view.setRenderHint(QtGui.QPainter.Antialiasing)
        layout.addWidget(self.view)
        self.marker = W.QSlider(QtCore.Qt.Horizontal)
        self.marker.setAccessibleName(tr('Feature history'))
        self.marker.setRange(0, len(self.steps)-1)
        self.marker.setTracking(False)
        layout.addWidget(self.marker)
        self.marker.setValue(len(self.steps)-1)
        self.marker.valueChanged.connect(self.draw)
        self.draw(self.marker.value())

    def draw(self, index):
        obj = self.steps[index]
        self.caption.setText(f'{index+1} / {len(self.steps)}   {obj.Label}')
        self.scene.clear()
        if obj.Shape.isNull() or not obj.Shape.countElement('Edge'):
            self.scene.addText(tr('No geometry at this step'))
        else:
            shape = model.world_shape(obj)
            path = QtGui.QPainterPath()
            deflection = max(.01, shape.BoundBox.DiagonalLength / 1000)
            for edge in shape.Edges:
                for i, p in enumerate(edge.discretize(Deflection=deflection)):
                    xy = ((p.x-p.y)*.8660254, (p.x+p.y)*.5-p.z)
                    if i == 0:
                        path.moveTo(*xy)
                    else:
                        path.lineTo(*xy)
            pen = QtGui.QPen(QtGui.QColor('#186777'))
            pen.setCosmetic(True)
            self.scene.addPath(path, pen)
        self.scene.setSceneRect(self.scene.itemsBoundingRect().adjusted(-1,-1,1,1))
        self.view.fitInView(self.scene.sceneRect(), QtCore.Qt.KeepAspectRatio)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.view.fitInView(self.scene.sceneRect(), QtCore.Qt.KeepAspectRatio)
