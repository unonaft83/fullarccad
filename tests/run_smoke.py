"""Run the workspace checks in a separate FreeCAD GUI process and profile."""
import argparse
import os
from pathlib import Path
import subprocess
import shutil
import tempfile
from zipfile import ZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freecad", help="Path to the FreeCAD GUI executable")
    package = parser.add_mutually_exclusive_group()
    package.add_argument("--release", type=Path, help="Install and test an extracted release ZIP")
    package.add_argument("--addon", help="Install a directory or repository URL using Addon Manager")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="fullarccad-test-") as directory:
        profile = Path(directory)
        addon = profile / "Mod" / "FullArcCAD"
        if args.release:
            with ZipFile(args.release) as bundle:
                bundle.extractall(profile / "download")
        elif not args.addon:
            addon.mkdir(parents=True)
            for name in ("InitGui.py", "fullarccad_workbench.py", "package.xml", "LICENSE"):
                shutil.copy2(root / name, addon / name)
            shutil.copytree(root / "source-runtime", addon / "source-runtime",
                            ignore=shutil.ignore_patterns("__pycache__"))
        env = dict(os.environ, FREECAD_USER_HOME=directory,
                   FREECAD_USER_DATA=directory, FREECAD_USER_TEMP=directory,
                   FULLARCCAD_TEST_DIR=directory)
        if args.addon:
            env['FULLARCCAD_TEST_ADDON'] = args.addon if '://' in args.addon else str(Path(args.addon).resolve())
        config = profile / "user.cfg"
        config.write_text("""<FCParameters><FCParamGroup Name="Root">
<FCParamGroup Name="BaseApp"><FCParamGroup Name="Preferences">
<FCParamGroup Name="General"><FCBool Name="ShowSplasher" Value="0"/></FCParamGroup>
</FCParamGroup></FCParamGroup></FCParamGroup></FCParameters>""", encoding="utf-8")
        log = profile / "FreeCAD.log"
        command = [args.freecad, "-u", str(config), "-s", str(profile / "system.cfg"),
                   "--log-file", str(log),
                   str(root / "tests" / "workspace_smoke.FCMacro")]
        try:
            if args.release or args.addon:
                setup = root / "tests" / ("addon_install.FCMacro" if args.addon else "install_smoke.FCMacro")
                subprocess.run(command[:-1] + [str(setup)], env=env, timeout=90, check=True)
                if not (profile / "install-ok").exists():
                    raise RuntimeError("Installer check failed")
            for name in ("workspace_smoke.FCMacro", "cut_preview_smoke.FCMacro",
                         "operation_pattern_smoke.FCMacro", "pattern_references.FCMacro"):
                report = profile / "result.txt"
                report.unlink(missing_ok=True)
                process = subprocess.run(command[:-1] + [str(root / "tests" / name)], env=env, timeout=150)
                result = report.read_text(encoding="utf-8") if report.exists() else "Missing test result"
                if process.returncode or not result.startswith("PASS "):
                    raise RuntimeError(f"FreeCAD exited with {process.returncode}\n{result}")
                messages = log.read_text(encoding="utf-8", errors="replace")
                tracebacks = messages.split("Traceback (most recent call last)")[1:]
                if name == "pattern_references.FCMacro" and len(tracebacks) == 1:
                    # This regression deliberately unlinks the planar end of an existing extrusion.
                    error = tracebacks[0].split("<class 'ValueError'>:", 1)[0]
                    if 'model_extents.py' in error and "'Select the end face.'" in error:
                        tracebacks = []
                if tracebacks or "Failed to disconnect" in messages:
                    raise RuntimeError("FreeCAD reported a Python callback error")
                print(result)
        except (RuntimeError, subprocess.TimeoutExpired):
            if log.exists():
                print(log.read_text(encoding="utf-8", errors="replace")[-4000:])
            raise


if __name__ == "__main__":
    main()
