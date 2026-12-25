"""Resolve configured terminal commands into executable argument lists."""

import json
import os
import shlex
import shutil
import sys
from pathlib import Path

from app.features.tasks import SERVICES

MEGKIT = Path(__file__).parents[1] / "megkit.py"


def _config(root):
    try:
        value = json.loads((root / "terminals.json").read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else None
    except (OSError, ValueError):
        return None


def _custom_command(name, config, windows):
    raw = config.get("commands", {}).get(name, "") if config else ""
    try:
        command = shlex.split(raw, posix=not windows)
    except ValueError:
        print(f"Commande invalide pour {name} : guillemets non fermés.")
        return None
    if not command:
        print(f"Aucune commande configurée pour {name} dans terminals.json.")
        return None
    executable = shutil.which(command[0])
    if not executable:
        print(f"Programme introuvable pour {name} : {command[0]}")
        return None
    command[0] = executable
    return command


def _test_command(root, windows):
    path = root / "deploy" / "config.json"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))["commande_tests"]
        command = shlex.split(raw)
    except (OSError, ValueError, KeyError, TypeError):
        print(
            f"Commande de tests introuvable ou invalide : {path} (clé commande_tests)."
        )
        return None
    if not command:
        print(f"Commande de tests vide dans {path} (clé commande_tests).")
        return None
    if windows and command[0] == "python3":
        command[0] = "py"
    return command


def _shell_command(windows):
    return ["powershell.exe"] if windows else [os.environ.get("SHELL") or "bash"]


def _command(name, root, config, windows):
    if name in SERVICES:
        return _custom_command(name, config, windows)
    if name == "Tests":
        return _test_command(root, windows)
    if name == "Shell":
        return _shell_command(windows)
    if name in ("Arbre", "Infos"):
        action = "tree" if name == "Arbre" else "status"
        return [sys.executable, str(MEGKIT), action]
    return ["git", "status", "-sb"]
