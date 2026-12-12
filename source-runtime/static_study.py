"""One linear-elastic FEM study, backed by ordinary FreeCAD FEM objects."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

import FreeCAD as App
from i18n import tr


def study_for(body):
    return next((item for item in body.InList if getattr(item, "StaticBody", None) == body), None)


def create(doc, body):
    import ObjectsFem
    analysis = ObjectsFem.makeAnalysis(doc, "StaticAnalysis")
    analysis.Label = tr("Static analysis") + " — " + body.Label
    for prop, obj in (
        ("StaticBody", body),
        ("StaticMaterial", ObjectsFem.makeMaterialSolid(doc)),
        ("StaticSupport", ObjectsFem.makeConstraintFixed(doc)),
        ("StaticForce", ObjectsFem.makeConstraintForce(doc)),
        ("StaticDirection", doc.addObject("Part::Line", "LoadDirection")),
        ("StaticMesh", ObjectsFem.makeMeshGmsh(doc)),
        ("StaticSolver", ObjectsFem.makeSolverCalculiXCcxTools(doc)),
    ):
        analysis.addProperty("App::PropertyLink", prop, "FullArcCAD")
        setattr(analysis, prop, obj)
        if obj != body:
            analysis.addObject(obj)
        analysis.setEditorMode(prop, 1)
    analysis.addProperty("App::PropertyString", "SolvedInputs", "FullArcCAD")
    analysis.setEditorMode("SolvedInputs", 2)
    analysis.addProperty("App::PropertyString", "MeshedInputs", "FullArcCAD")
    analysis.setEditorMode("MeshedInputs", 2)
    analysis.addProperty("App::PropertyBool", "ResultsOutdated", "FullArcCAD")
    analysis.setEditorMode("ResultsOutdated", 1)
    analysis.StaticMesh.Shape = body
    analysis.StaticDirection.addProperty("App::PropertyBool", "FluxCADInternal")
    analysis.StaticDirection.FluxCADInternal = True
    analysis.StaticDirection.Visibility = False
    analysis.StaticMesh.ElementOrder = "2nd"
    analysis.StaticSolver.AnalysisType = "static"
    analysis.StaticSolver.GeometricalNonlinearity = False
    return analysis


def face(body, name):
    if body is None or body.Shape.isNull() or not name.startswith("Face"):
        raise ValueError(tr("Reselect the missing face."))
    try:
        surface = body.Shape.getElement(name)
    except (RuntimeError, ValueError, IndexError):
        surface = None
    if surface is None or surface.isNull() or surface.ShapeType != "Face":
        raise ValueError(tr("Reselect the missing face."))
    return surface


def assign(study, fixed, loaded, young, poisson, force, direction, size):
    body = study.StaticBody
    face(body, fixed)
    face(body, loaded)
    if fixed == loaded:
        raise ValueError(tr("Select different support and load faces."))
    if not (young > 0 and -1 < poisson < 0.5 and force > 0 and size > 0 and direction.Length > 0):
        raise ValueError(tr("Check the material, mesh size and force."))
    material = study.StaticMaterial.Material.copy()
    material.update(Name=tr("Linear elastic material"), YoungsModulus=f"{young} MPa", PoissonRatio=str(poisson))
    study.StaticMaterial.Material = material
    study.StaticSupport.References = [(body, fixed)]
    study.StaticForce.References = [(body, loaded)]
    study.StaticForce.Force = f"{force} N"
    direction = direction / direction.Length
    axis = study.StaticDirection
    axis.X2, axis.Y2, axis.Z2 = tuple(direction)
    axis.recompute()
    study.StaticForce.Direction = (axis, ["Edge1"])
    study.StaticForce.Reversed = False
    study.StaticMesh.CharacteristicLengthMax = size
    study.Document.recompute()
    if not study.StaticForce.DirectionVector.isEqual(direction, 1e-8):
        raise ValueError(tr("The native force direction does not match the requested direction."))


def signature(study):
    body = study.StaticBody
    def reference(constraint):
        return [(obj.Name, list(names)) for obj, names in constraint.References]
    mesh = study.StaticMesh
    values = [body.Name, study.StaticMaterial.Material, reference(study.StaticSupport),
              reference(study.StaticForce), study.StaticForce.Force.Value,
              tuple(study.StaticForce.DirectionVector), study.StaticForce.Reversed,
              mesh.ElementOrder, mesh.CharacteristicLengthMax.Value, mesh.CharacteristicLengthMin.Value]
    digest = hashlib.sha256(json.dumps(values, sort_keys=True).encode())
    digest.update(body.Shape.exportBrepToString().encode())
    return digest.hexdigest()


def result(study):
    return next((obj for obj in reversed(study.Group) if obj.isDerivedFrom("Fem::FemResultObject")), None)


def stale(study):
    try:
        return not study.SolvedInputs or signature(study) != study.SolvedInputs
    except (AttributeError, RuntimeError, ValueError):
        return True


class StudyObserver:
    def slotRecomputedDocument(self, doc):
        for study in doc.Objects:
            if not getattr(study, "SolvedInputs", ""):
                continue
            outdated = stale(study)
            if study.ResultsOutdated != outdated:
                study.ResultsOutdated = outdated
                if outdated:
                    for obj in study.Group:
                        if obj.isDerivedFrom("Fem::FemPostPipeline") or obj.isDerivedFrom("Fem::FemResultObject"):
                            obj.Visibility = False
                            if hasattr(obj, "Mesh") and obj.Mesh:
                                obj.Mesh.Visibility = False
                    if study.StaticBody:
                        study.StaticBody.Visibility = True


def binary(group, key, name):
    configured = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/" + group).GetString(key)
    found = shutil.which(configured or name)
    if not found and not configured:
        bundled = Path(App.getHomePath()) / "bin" / (name + ".exe" if os.name == "nt" else name)
        if bundled.is_file():
            found = str(bundled)
    if not found:
        raise ValueError(tr("Executable missing. Set its path in Edit → Preferences → FEM") + ": " + group)
    return found


def solve(study, run_process):
    from femmesh.gmshtools import GmshTools
    from femtools.ccxtools import FemToolsCcx
    gmsh = binary("Gmsh", "gmshBinaryPath", "gmsh")
    ccx = binary("Ccx", "ccxBinaryPath", "ccx")
    mesh = study.StaticMesh
    with tempfile.TemporaryDirectory(prefix="fullarc-fem-") as directory:
        dimensions = (mesh.ElementOrder, mesh.CharacteristicLengthMax.Value, mesh.CharacteristicLengthMin.Value)
        mesh_key = hashlib.sha256((study.StaticBody.Shape.exportBrepToString() + repr(dimensions)).encode()).hexdigest()
        if not mesh.FemMesh.VolumeCount or study.MeshedInputs != mesh_key:
            previous_directory = mesh.WorkingDirectory
            try:
                mesh.WorkingDirectory = directory
                mesher = GmshTools(mesh)
                mesher.update_mesh_data()
                mesher.get_tmp_file_paths()
                mesher.gmsh_bin = gmsh
                mesher.write_gmsh_input_files()
                run_process(gmsh, ["-v", "3", "-", mesher.model_file], directory)
                mesher.update_properties()
                study.MeshedInputs = mesh_key
            finally:
                mesh.WorkingDirectory = previous_directory
        if not mesh.FemMesh.VolumeCount:
            raise ValueError(tr("No volume elements were generated."))
        runner = FemToolsCcx(study, study.StaticSolver)
        runner.update_objects()
        runner.setup_working_dir(directory)
        message = runner.check_prerequisites()
        if message:
            raise ValueError(message)
        runner.write_inp_file()
        inp = Path(runner.inp_file_name)
        run_process(ccx, ["-i", inp.stem], str(inp.parent))
        prior = result(study)
        runner.load_results()
        solved = result(study)
        if not solved or solved == prior or not solved.DisplacementVectors or not solved.vonMises:
            raise ValueError(tr("The solver returned no usable static results."))
        if prior:
            old_mesh = prior.Mesh
            study.Document.removeObject(prior.Name)
            if old_mesh and not old_mesh.InList:
                study.Document.removeObject(old_mesh.Name)
        study.SolvedInputs = signature(study)
        study.ResultsOutdated = False
        mesh.Visibility = False
        for obj in study.Group:
            if obj.isDerivedFrom("Fem::FemPostPipeline"):
                obj.Visibility = False
        study.Document.recompute()
        return solved

