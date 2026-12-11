"""Export the installable Addon Manager branch into a new directory."""
import argparse
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def export(destination):
    destination.mkdir(parents=True, exist_ok=False)
    top = ['InitGui.py', 'fullarccad_workbench.py', 'package.xml', 'LICENSE', 'OPEN-SOURCE.md']
    tracked = subprocess.check_output(['git', 'ls-files', '-z', '--', 'source-runtime'], cwd=ROOT)
    runtime = (name for name in tracked.decode('utf-8').split('\0') if name and not name.lower().endswith('.fcmacro'))
    for name in [*top, *runtime]:
        path = destination / name
        path.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / name, path)
    shutil.copyfile(ROOT / 'packaging/ADDON.md', destination / 'README.md')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    export(parser.parse_args().destination)
