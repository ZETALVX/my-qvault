"""Build both x64 desktop installers on Debian or Ubuntu after building the CLI."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
URL = "https://github.com/astral-sh/python-build-standalone/releases/download/20261201/cpython-3.13.18%2B20261201-x86_64-pc-windows-msvc-install_only_stripped.tar.gz"
DIGEST = "cf57a88854708ab4db73fbc025cad94bc690edf199302e64c6dcad5723417382"
NAME = "MY-QVAULT - ZETALVX"

def common(dest):
    dest.mkdir(parents=True)
    for name in ("MY-QVAULT.pyw", "source_picker.py", "web.py", "web.html", "USER-GUIDE.md", "TECHNICAL-REFERENCE.md", "LICENSE", "LICENSE-Go"):
        shutil.copy(ROOT / name, dest)
    shutil.copytree(ROOT / "assets", dest / "assets")
    for item in (ROOT / "vendor").rglob("*"):
        if item.name in ("LICENSE", "PATENTS"):
            target = dest / "licenses" / item.relative_to(ROOT / "vendor")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(item, target)

def linux(stage):
    app = stage / "usr/lib/my-qvault"
    common(app)
    shutil.copy(ROOT / "my-qvault", app)
    shutil.copy(ROOT / "START_WEB_LINUX.sh", app)
    (app / "my-qvault").chmod(0o755)
    commands = stage / "usr/bin"
    commands.mkdir()
    (commands / "my-qvault").symlink_to("../lib/my-qvault/my-qvault")
    entries = stage / "usr/share/applications"
    entries.mkdir(parents=True)
    (entries / "my-qvault.desktop").write_text(f"[Desktop Entry]\nType=Application\nName={NAME}\nExec=/usr/bin/python3 /usr/lib/my-qvault/MY-QVAULT.pyw\nIcon=/usr/lib/my-qvault/assets/icon.png\nCategories=Utility;Security;\nTerminal=false\n")
    control = stage / "DEBIAN"
    control.mkdir()
    (control / "control").write_text("Package: my-qvault\nVersion: 0.5.2\nArchitecture: amd64\nMaintainer: ZetaLvX <zetalvx_contact@proton.me>\nDepends: python3 (>= 3.9), python3-tk, python3-gi, gir1.2-gtk-3.0\nRecommends: openssl\nDescription: MY-QVAULT desktop file and folder encryption\n")
    subprocess.run(["dpkg-deb", "--root-owner-group", "--build", stage, OUT / "my-qvault_0.5.2_amd64.deb"], check=True)

def windows(tmp):
    stage = tmp / "payload"
    common(stage)
    shutil.copy(ROOT / "my-qvault.exe", stage)
    shutil.copy(ROOT / "source_dialog.dll", stage)
    archive = Path(os.environ.get("QVAULT_PYTHON_ARCHIVE", tmp / "runtime.tgz"))
    if "QVAULT_PYTHON_ARCHIVE" not in os.environ:
        urllib.request.urlretrieve(URL, archive)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Invalid Windows runtime checksum")
    with tarfile.open(archive) as tar:
        tar.extractall(stage, filter="data")
    manifest = tmp / "uninstall.nsh"
    lines = []
    for item in sorted(stage.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        rel = str(item.relative_to(stage)).replace("/", "\\").replace("$", "$$")
        command = "RMDir" if item.is_dir() else "Delete"
        lines.append(f'{command} "$INSTDIR\\{rel}"')
    manifest.write_text("\n".join(lines))
    subprocess.run([os.environ.get("MAKENSIS", "makensis"), "-V2", f"-DPAYLOAD={stage}", f"-DMANIFEST={manifest}", f"-DOUTPUT={OUT / 'MY-QVAULT-0.5.2-Windows-x64-Setup.exe'}", ROOT / "packaging/setup.nsi"], check=True)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        linux(Path(work) / "deb")
        windows(Path(work))
