"""Package the tested onedir application with guides and runtime notices."""

from importlib import metadata
from pathlib import Path
import platform
from shutil import copyfile
import sys
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "scripts" / "windows-portable"


def package(dist: Path) -> None:
    app = dist / "IntentAware"
    if not (app / "IntentAware.exe").is_file():
        raise FileNotFoundError("Build the Windows onedir bundle first")
    for item in ("QUICKSTART.en.txt", "QUICKSTART.zh-CN.txt", "THIRD-PARTY.md"):
        copyfile(GUIDES / item, app / item)
    copyfile(ROOT / "LICENSE", app / "LICENSE")
    licenses = app / "licenses"
    licenses.mkdir(exist_ok=True)
    for name in ("LGPL-3.0-only.txt", "GPL-3.0-only.txt"):
        copyfile(GUIDES / "licenses" / name, licenses / name)
    copyfile(Path(sys.base_prefix) / "LICENSE.txt", licenses / "Python.txt")
    installer = metadata.distribution("pyinstaller")
    notice = next(p for p in installer.files if p.name == "COPYING.txt")
    copyfile(installer.locate_file(notice), licenses / "PyInstaller.txt")
    versions = [f"Python {platform.python_version()}"]
    for dependency in ("PySide6-Essentials", "shiboken6", "PyInstaller"):
        versions.append(f"{dependency} {metadata.version(dependency)}")
    (licenses / "versions.txt").write_text("\n".join(versions) + "\n", encoding="utf-8")
    with ZipFile(dist / "IntentAware-Windows-x64.zip", "w", ZIP_DEFLATED) as bundle:
        for file in sorted(app.rglob("*")):
            if file.is_file():
                bundle.write(file, file.relative_to(dist))


if __name__ == "__main__":
    package(ROOT / "dist")
