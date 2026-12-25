"""Ouvre dans VS Code un espace de travail enregistré."""

import shutil
import subprocess
from pathlib import Path

from app.features.registry import load, registry_path


def open_workspace(folder, registry=None):
    target = Path(folder).resolve()
    try:
        items = load(Path(registry or registry_path()))
    except ValueError as exc:
        print(exc)
        return 1
    if not any(Path(item["path"]).resolve() == target for item in items):
        print(f"Inconnu : {target}. Correction : utilisez « workspace add ».")
        return 1
    if not target.is_dir():
        print(f"Dossier absent : {target}. Correction : retirez-le ou restaurez-le.")
        return 1
    code = shutil.which("code")
    if code is None:
        print(
            "Commande « code » introuvable. Correction : installez-la depuis VS Code."
        )
        return 1
    if code.lower().endswith((".cmd", ".bat")) and set(str(target)) & set('&|<>^%!"'):
        print(f"Chemin refusé sous Windows (caractère spécial) : {target}")
        return 1
    if subprocess.run([code, str(target)]).returncode:
        print("VS Code n'a pas pu s'ouvrir.")
        return 1
    print(f"Ouvert dans VS Code : {target}")
    return 0
