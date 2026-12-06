from pathlib import Path
import runpy

import FreeCADGui as Gui
from PySide import QtCore


class FullArcCADWorkbench(Gui.Workbench):
    MenuText = "FullArcCAD"
    ToolTip = "Model with the FullArcCAD ribbon"
    Icon = str(Path(__file__).parent / "source-runtime/icons/fullarccad.svg")

    def __init__(self):
        self.previous = "PartWorkbench"
        Gui.getMainWindow().workbenchActivated.connect(self.remember_workbench)

    def remember_workbench(self, name):
        if not name or name in ("FullArcCADWorkbench", "NoneWorkbench"):
            return
        workspace = getattr(Gui, "fluxcad_workspace", None)
        if workspace and workspace.native_workbench and not workspace.restored:
            # Sketcher switches workbenches before getInEdit() exposes the sketch.
            QtCore.QTimer.singleShot(0, self.finish_switch)
        else:
            self.previous = name

    def finish_switch(self):
        name = Gui.activeWorkbench().name()
        if name == "FullArcCADWorkbench":
            return
        workspace = Gui.fluxcad_workspace
        if name == "SketcherWorkbench" and workspace.current_sketch():
            return
        if workspace.native_workbench:
            workspace.restore()
        self.previous = name

    def GetClassName(self):
        return "Gui::PythonWorkbench"

    def Initialize(self):
        import PartGui  # register the native solid modeling commands

    def Activated(self):
        workspace = getattr(Gui, "fluxcad_workspace", None)
        if workspace and workspace.native_workbench and not workspace.restored:
            return
        entry = Path(__file__).parent / "source-runtime" / "FullArcCAD.FCMacro"
        runpy.run_path(str(entry), run_name="__main__")
