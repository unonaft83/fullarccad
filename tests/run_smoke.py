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
    parser.add_argument("--release", type=Path, help="Install and test an extracted release ZIP")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="fullarccad-test-") as directory:
        profile = Path(directory)
        addon = profile / "Mod" / "FullArcCAD"
        if args.release:
            with ZipFile(args.release) as bundle:
                bundle.extractall(profile / "download")
        else:
            addon.mkdir(parents=True)
            for name in ("InitGui.py", "fullarccad_workbench.py", "package.xml", "LICENSE"):
                shutil.copy2(root / name, addon / name)
            shutil.copytree(root / "source-runtime", addon / "source-runtime",
                            ignore=shutil.ignore_patterns("__pycache__"))
        env = dict(os.environ, FREECAD_USER_HOME=directory,
                   FREECAD_USER_DATA=directory, FREECAD_USER_TEMP=directory,
                   FULLARCCAD_TEST_DIR=directory)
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
            if args.release:
                setup = root / "tests" / "install_smoke.FCMacro"
                subprocess.run(command[:-1] + [str(setup)], env=env, timeout=90, check=True)
                if not (profile / "install-ok").exists():
                    raise RuntimeError("Release installer check failed")
            process = subprocess.run(command, env=env, timeout=150)
            report = profile / "result.txt"
            result = report.read_text(encoding="utf-8") if report.exists() else "Missing test result"
            if process.returncode or not result.startswith("PASS "):
                raise RuntimeError(f"FreeCAD exited with {process.returncode}\n{result}")
            messages = log.read_text(encoding="utf-8", errors="replace")
            if "Traceback (most recent call last)" in messages or "Failed to disconnect" in messages:
                raise RuntimeError("FreeCAD reported a Python callback error")
            print(result)
        except (RuntimeError, subprocess.TimeoutExpired):
            if log.exists():
                print(log.read_text(encoding="utf-8", errors="replace")[-4000:])
            raise


if __name__ == "__main__":
    main()
