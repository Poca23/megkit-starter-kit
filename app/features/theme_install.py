"""Installe le thème MEGKit avec la commande officielle de VS Code."""

import os
import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

from app.features.theme_status import SOURCE, installed, read, state

BACKUPS = Path.home() / "megkit-backups"
TYPES = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="json" ContentType="application/json"/>
<Default Extension="vsixmanifest" ContentType="text/xml"/>
</Types>"""
MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0"
 xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
<Metadata>
<Identity Language="en-US" Id="{name}" Version="{version}" Publisher="{publisher}"/>
<DisplayName>{name}</DisplayName><Description>MEGKit</Description>
</Metadata>
<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
<Dependencies/>
<Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest"
 Path="extension/package.json" Addressable="true"/></Assets>
</PackageManifest>"""


def build(target):
    with zipfile.ZipFile(target, "w") as archive:
        archive.writestr("[Content_Types].xml", TYPES)
        package = read(SOURCE / "package.json")
        archive.writestr("extension.vsixmanifest", MANIFEST.format(**package))
        for path in SOURCE.rglob("*"):
            if path.is_file():
                name = path.relative_to(SOURCE).as_posix()
                archive.write(path, f"extension/{name}")


def backup():
    old = installed()
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target = BACKUPS / f"{old.name}-{stamp}.bak"
    shutil.copytree(old, target)
    print(f"Sauvegarde : {target}")


def run_code(code, *arguments):
    command = [code, *arguments]
    if os.environ.get("VSCODE_EXTENSIONS"):
        command += ["--extensions-dir", os.environ["VSCODE_EXTENSIONS"]]
    return subprocess.run(command).returncode


def install():
    current = state()
    if current == "à jour":
        print("Thème MEGKit déjà à jour : rien à faire.")
        return 0
    code = shutil.which("code")
    if not code:
        print("Commande 'code' introuvable : ajoutez VS Code au PATH.")
        return 1
    if input(f"Thème {current}. Installer ? [o/N] ").strip().lower() != "o":
        print("Installation annulée.")
        return 0
    if current == "différent":
        backup()
    with tempfile.TemporaryDirectory(prefix="megkit-", dir=Path.home()) as folder:
        vsix = Path(folder) / "megkit-theme.vsix"
        build(vsix)
        failed = run_code(code, "--install-extension", str(vsix), "--force")
    if failed:
        print("Échec de l'installation : lisez le message de VS Code ci-dessus.")
        return 1
    print("Thème installé. Rechargez VS Code.")
    return 0
