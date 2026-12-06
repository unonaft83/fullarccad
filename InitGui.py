"""Register FullArcCAD with FreeCAD's workbench selector."""
from fullarccad_workbench import FullArcCADWorkbench

Gui.addWorkbench(FullArcCADWorkbench())
