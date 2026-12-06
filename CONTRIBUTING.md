# Contributing

FullArcCAD is MIT licensed. Report issues and submit focused pull requests on GitHub. Include the FreeCAD version, operating system, reproduction steps and expected result. Use a small model you can share publicly.

Install the repository as a workbench or run source-runtime/FullArcCAD.FCMacro inside FreeCAD to start from source. Preserve selection, Undo/Redo, parameter dependencies and saved-document reopening when changing modeling behavior. Test in a separate FreeCAD profile with copies of models.

Keep UI strings in i18n.tr() and retain third-party notices. Build recipes for optional native distributions live in build/. The source macro runs without Cython or a native compiler.

## FreeCAD GUI smoke test

From the repository root, pass the path to the FreeCAD **GUI executable** to the test runner. For example, on Windows with a per-user installation, run this in PowerShell.

```powershell
python tests/run_smoke.py "$env:LOCALAPPDATA\Programs\FreeCAD 26.3\bin\freecad.exe"
```

The runner installs the add-on in a temporary profile and starts a separate process with model copies. It checks native workbench registration, the English default, narrow and wide ribbon layouts, sketch editing and the standalone macro. It also exercises sketch extrusion, STEP round-trip, linked dimensions, Undo/Redo, FCStd save and reopen, document switching and workspace restart. A successful run prints `PASS` and the FreeCAD, Python and Qt versions. A failed check exits with a nonzero status. A graphical session is required.

## Publish a workbench release

Set the new version in `package.xml` and add a matching dated section to `CHANGELOG.md`. Use version-specific links for downloads. Build with `python packaging/build_release.py`, then pass `--release releases/FullArcCAD-<version>-FreeCAD-workbench.zip` to the GUI smoke test above. This runs the install macro twice in a temporary profile, checks protection of the existing installation and restarts FreeCAD for the modeling checks.

Pushing the version change to `main` triggers the release workflow. It builds the ZIP from the checked-out source, verifies its checksum, tags that commit and publishes the matching changelog section and assets in GitHub Releases. A published version keeps its original files. Use a new version for subsequent changes.
