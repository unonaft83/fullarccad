# Contributing

FullArcCAD is MIT licensed. Report issues and submit focused pull requests on GitHub. Include the FreeCAD version, operating system, reproduction steps and expected result. Use a small model you can share publicly.

Install the repository as a workbench or run source-runtime/FullArcCAD.FCMacro inside FreeCAD to start from source. Preserve selection, Undo/Redo, parameter dependencies and saved-document reopening when changing modeling behavior. Test in a separate FreeCAD profile with copies of models.

Keep UI strings in i18n.tr() and retain third-party notices. Build recipes for optional native distributions live in build/. The source macro runs without Cython or a native compiler.

## FreeCAD GUI smoke test

From the repository root, pass the path to the FreeCAD **GUI executable** to the test runner. For example, on Windows with a per-user installation, run this in PowerShell.

```powershell
python tests/run_smoke.py "$env:LOCALAPPDATA\Programs\FreeCAD 26.3\bin\freecad.exe"
```

The runner installs the add-on in a temporary profile. It checks workbench registration, English and Russian UI, wide and narrow ribbon layouts, sketch editing, cut previews, history navigation, backup recovery and the standalone macro. Modeling checks cover STEP round-trip, linked dimensions, Undo/Redo, FCStd save and reopen, document switching and workspace restart. A successful run prints `PASS` with the FreeCAD version. A graphical session is required.

For an upgrade test, pass both `--release <candidate.zip>` and `--upgrade-from <previous.zip>`. The runner checks the previous installation against the installer's backup before restarting. The Drawing check updates a dimensioned A4 sheet, reopens the FCStd and exports PDF, STEP and STL. The static FEM check requires Gmsh and CalculiX. It compares the mean tip displacement of a 100 × 10 × 5 mm cantilever with the 0.160 mm analytical value, refines the mesh and doubles the load. Set `FULLARCCAD_RC_OUTPUT` to a separate directory for each run to keep its models, exports and measurements.

Before the hands-on test, install the candidate in the participant's test profile and verify the version after restarting FreeCAD. Give the participant an empty document. Record the first point at which help was needed, the expected action and the observed result. Keep personal models and recordings local. Repeat that step after the fix and invite a second participant familiar with Fusion to try the same task independently.

## Publish a workbench release

To prepare the `addon-manager` branch, run `python packaging/export_addon.py work/addon-package` with a new destination directory. The export includes tracked runtime files from the working tree. Stage new modules first. Pass `--addon work/addon-package` to the GUI runner to exercise the native Addon Manager installer. Publish the contents of that directory at the root of the distribution branch.

Set the new version in `package.xml` and add a matching dated section to `CHANGELOG.md`. Use version-specific links for downloads. Build with `python packaging/build_release.py`, then pass `--release releases/FullArcCAD-<version>-FreeCAD-workbench.zip` to the GUI smoke test above. This runs the install macro twice in a temporary profile, checks protection of the existing installation and restarts FreeCAD for the modeling checks.

Pushing the version change to `main` triggers the release workflow. It builds the ZIP from the checked-out source, verifies its checksum, tags that commit and publishes the matching changelog section and assets in GitHub Releases. A published version keeps its original files. Use a new version for subsequent changes.
