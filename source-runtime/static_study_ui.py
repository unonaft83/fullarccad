"""Modeless setup and cancellable local solution of a single solid."""
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets as W

from i18n import tr
import static_study as fem


def run_process(executable, arguments, directory):
    process = QtCore.QProcess()
    process.setWorkingDirectory(directory)
    process.setProcessChannelMode(QtCore.QProcess.MergedChannels)
    progress = W.QProgressDialog(Path(executable).stem, tr("Cancel"), 0, 0, Gui.getMainWindow())
    progress.setWindowModality(QtCore.Qt.ApplicationModal)
    progress.setMinimumDuration(0)
    loop = QtCore.QEventLoop()
    process.finished.connect(loop.quit)
    progress.canceled.connect(process.kill)
    try:
        process.start(executable, arguments)
        if not process.waitForStarted():
            raise RuntimeError(process.errorString())
        progress.show()
        if process.state() != QtCore.QProcess.NotRunning:
            loop.exec_()
        log = bytes(process.readAllStandardOutput()).decode(errors="replace")
        if progress.wasCanceled():
            raise ValueError(tr("Calculation cancelled."))
        if process.exitCode() or process.exitStatus() != QtCore.QProcess.NormalExit or "*ERROR" in log.upper():
            raise ValueError(tr("Calculation failed.") + "\n" + log[-1500:])
    finally:
        progress.close()
        progress.deleteLater()


def number(value, minimum, maximum, suffix):
    field = W.QDoubleSpinBox()
    field.setDecimals(4)
    field.setRange(minimum, maximum)
    field.setValue(value)
    field.setSuffix(suffix)
    return field


class StaticPanel(W.QDialog):
    def __init__(self, ws, body):
        super().__init__(ws.main, QtCore.Qt.Tool)
        self.body = body
        self.doc_name = body.Document.Name
        self.body_name = body.Name
        self.study = fem.study_for(body)
        self.study_name = self.study.Name if self.study else None
        self.setWindowTitle(tr("Static analysis"))
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        form = W.QFormLayout(self)
        form.addRow(tr("Body"), W.QLabel(body.Label))
        self.young = number(200000, 0.0001, 1e9, " MPa")
        self.poisson = number(.3, -.9999, .4999, "")
        form.addRow(tr("Young’s modulus"), self.young)
        form.addRow(tr("Poisson ratio"), self.poisson)
        self.show_body = W.QPushButton(tr("Show body to select faces"))
        self.show_body.clicked.connect(self.show_geometry)
        form.addRow(self.show_body)
        self.references = {}
        self.faces = {}
        self.buttons = {}
        for key, title in (("fixed", "Fixed face"), ("load", "Loaded face")):
            button = W.QPushButton(tr("Use selected face"))
            self.buttons[key] = button
            button.clicked.connect(lambda checked=False, role=key: self.pick(role))
            form.addRow(tr(title), button)
        self.force = number(10, .0001, 1e12, " N")
        self.direction = W.QComboBox()
        for axis, vector in zip(("X", "Y", "Z"), ((1,0,0),(0,1,0),(0,0,1))):
            for sign in (1,-1):
                self.direction.addItem(("+" if sign > 0 else "−") + axis, tuple(v * sign for v in vector))
        self.direction.setCurrentIndex(5)
        self.size = number(max(.01, body.Shape.BoundBox.DiagonalLength/35), .0001, 1e6, " mm")
        form.addRow(tr("Total force"), self.force)
        form.addRow(tr("Direction"), self.direction)
        form.addRow(tr("Maximum mesh size"), self.size)
        solve = W.QPushButton(tr("Mesh and solve"))
        solve.setObjectName("FullArcStaticSolve")
        solve.clicked.connect(self.calculate)
        form.addRow(solve)
        self.output = W.QComboBox()
        self.output.addItems([tr("Displacement (mm)"), tr("von Mises stress (MPa)")])
        self.factor = number(1, 0, 1e6, " ×")
        form.addRow(tr("Result"), self.output)
        form.addRow(tr("Deformation scale"), self.factor)
        self.legend = W.QLabel()
        self.legend.setWordWrap(True)
        self.legend.setTextFormat(QtCore.Qt.PlainText)
        form.addRow(self.legend)
        close = W.QPushButton(tr("Return to Design"))
        close.clicked.connect(self.close)
        form.addRow(close)
        self.output.currentIndexChanged.connect(self.display_result)
        self.factor.valueChanged.connect(self.display_result)
        if self.study:
            material = self.study.StaticMaterial.Material
            self.young.setValue(App.Units.Quantity(material["YoungsModulus"]).getValueAs("MPa").Value)
            self.poisson.setValue(float(material["PoissonRatio"]))
            self.force.setValue(self.study.StaticForce.Force.getValueAs("N").Value)
            direction = self.study.StaticForce.DirectionVector
            index = next((i for i in range(self.direction.count())
                          if (App.Vector(*self.direction.itemData(i))-direction).Length < 1e-7), -1)
            if index < 0:
                self.direction.addItem(str(tuple(direction)), tuple(direction))
                index = self.direction.count()-1
            self.direction.setCurrentIndex(index)
            self.size.setValue(self.study.StaticMesh.CharacteristicLengthMax.Value)
            for key, constraint in (("fixed", self.study.StaticSupport), ("load", self.study.StaticForce)):
                if constraint.References:
                    obj, names = constraint.References[0]
                    if obj == body and names:
                        self.set_face(key, names[0])
        self.display_result()

    def current(self):
        doc = App.ActiveDocument
        return doc and doc.Name == self.doc_name and doc.getObject(self.body_name) == self.body

    def sync_document(self):
        if not self.current() or (self.study_name and not App.ActiveDocument.getObject(self.study_name)):
            self.close()
        elif self.study and self.study.ResultsOutdated and self.output.isEnabled():
            self.display_result()

    def show_geometry(self):
        if self.study:
            solved = fem.result(self.study)
            if solved and solved.Mesh:
                solved.Mesh.Visibility = False
        self.body.Visibility = True
        self.show_body.setEnabled(False)

    def set_face(self, key, name):
        try:
            self.faces[key] = fem.face(self.body, name)
        except ValueError:
            self.references.pop(key, None)
            self.buttons[key].setText(tr("Reselect the missing face."))
            return
        self.references[key] = name
        self.buttons[key].setText(name + "  ↻")

    def pick(self, key):
        picks = Gui.Selection.getSelectionEx()
        if (not self.current() or len(picks) != 1 or picks[0].Object != self.body
                or len(picks[0].SubElementNames) != 1 or not picks[0].SubElementNames[0].startswith("Face")):
            self.legend.setText(tr("Select one face of the study body in the 3D view."))
            return
        self.set_face(key, picks[0].SubElementNames[0])

    def calculate(self):
        if not self.current():
            self.legend.setText(tr("Reopen the study in its document."))
            return
        doc = self.body.Document
        if not all(key in self.references for key in ("fixed", "load")):
            self.legend.setText(tr("Select the fixed and loaded faces."))
            return
        study = self.study
        doc.openTransaction(tr("Static analysis"))
        try:
            for key, name in self.references.items():
                if not self.faces[key].isSame(fem.face(self.body, name)):
                    self.references.pop(key)
                    self.buttons[key].setText(tr("Reselect the missing face."))
                    raise ValueError(tr("Reselect the missing face."))
            study = study or fem.create(doc, self.body)
            fem.assign(study, self.references["fixed"], self.references["load"], self.young.value(),
                       self.poisson.value(), self.force.value(), App.Vector(*self.direction.currentData()),
                       self.size.value())
            fem.solve(study, run_process)
            doc.commitTransaction()
        except Exception as exc:
            doc.abortTransaction()
            doc.recompute()
            self.legend.setText(str(exc))
            return
        self.study = study
        self.study_name = study.Name
        Gui.Selection.clearSelection()
        self.display_result()

    def display_result(self, *args):
        if not self.current():
            return
        solved = fem.result(self.study) if self.study else None
        ready = solved is not None and not fem.stale(self.study)
        self.output.setEnabled(ready)
        self.factor.setEnabled(ready)
        self.show_body.setEnabled(ready)
        if not ready:
            self.legend.setText(tr("Inputs changed. Solve again.") if solved else "")
            return
        from femresult import resulttools
        stress = self.output.currentIndex() == 1
        values = solved.vonMises if stress else solved.DisplacementLengths
        unit = "MPa" if stress else "mm"
        resulttools.show_result(solved, "Sabs" if stress else "Uabs")
        resulttools.show_displacement(solved, self.factor.value())
        self.body.Visibility = False
        self.legend.setText(f"{tr('Minimum')}  {min(values):.5g} {unit}     {tr('Maximum')}  {max(values):.5g} {unit}")

    def closeEvent(self, event):
        doc = App.listDocuments().get(self.doc_name)
        if doc and self.study_name and doc.getObject(self.study_name) == self.study and doc.getObject(self.body_name) == self.body:
            self.show_geometry()
        super().closeEvent(event)


def open_panel(ws):
    if ws.current_sketch() or Gui.Control.activeDialog():
        raise ValueError(tr("Finish the active edit first."))
    selected = Gui.Selection.getSelection()
    from browser_topology import solids
    if len(selected) != 1 or solids(selected[0]) != 1:
        raise ValueError(tr("Select one solid body for static analysis."))
    if getattr(ws, "static_panel", None):
        ws.static_panel.close()
    panel = StaticPanel(ws, selected[0])
    ws.static_panel = panel
    panel.destroyed.connect(lambda: setattr(ws, "static_panel", None) if ws.static_panel is panel else None)
    panel.show()
    return panel
