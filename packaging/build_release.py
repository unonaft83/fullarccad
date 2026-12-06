"""Build a portable FreeCAD workbench ZIP and its SHA-256 checksum."""
from hashlib import sha256
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]


def main():
    version = ET.parse(ROOT / "package.xml").find("{*}version").text.strip()
    output = ROOT / "releases"
    output.mkdir(exist_ok=True)
    archive = output / f"FullArcCAD-{version}-FreeCAD-workbench.zip"
    paths = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "source-runtime"], cwd=ROOT
    ).decode("utf-8").split("\0")
    addon = ["InitGui.py", "fullarccad_workbench.py", "package.xml", "LICENSE", "OPEN-SOURCE.md"]
    files = {"FullArcCAD/" + p: ROOT / p for p in addon + list(filter(None, paths))}
    for name in ("Install-FullArcCAD.FCMacro", "INSTALL.md"):
        files[name] = ROOT / "packaging" / name
    with ZipFile(archive, "w") as bundle:
        for name, source in sorted(files.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, source.read_bytes(), compress_type=ZIP_DEFLATED)
    with ZipFile(archive) as bundle:
        if bundle.testzip() is not None:
            raise ValueError("Release archive failed its CRC check")
    digest = sha256(archive.read_bytes()).hexdigest()
    (output / "SHA256SUMS.txt").write_bytes(f"{digest}  {archive.name}\n".encode("ascii"))
    print(f"{archive.name}  {digest}")


if __name__ == "__main__":
    main()
