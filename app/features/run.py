"""Run a configured terminal command safely."""

import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

NAMES = ("Arbre", "Infos", "Git", "Shell", "Tests")
MEGKIT = Path(__file__).parents[1] / "megkit.py"


def run(name, shell=False, root=None, platform=sys.platform):
    root = Path(root or Path.cwd())
    windows = platform in ("nt", "win32", "windows")
    selected = (
        [n for n in NAMES if n != "Shell"]
        if name.lower() == "all"
        else [n for n in NAMES if n.lower() == str(name).lower()]
    )
    if not selected:
        print(f"Terminal inconnu : {name}. Choix : {', '.join(NAMES)}, all.")
        return 2
    result = 0
    for item in selected:
        if item == "Tests":
            command = _test_command(root, windows)
            if command is None:
                return 1
        elif item == "Shell":
            command = (
                ["powershell.exe"] if windows else [os.environ.get("SHELL") or "bash"]
            )
        elif item in ("Arbre", "Infos"):
            command = [
                sys.executable,
                str(MEGKIT),
                "tree" if item == "Arbre" else "status",
            ]
        else:
            command = ["git", "status", "-sb"]
        code = _execute(command, root, item)
        if code is None:
            return 1
        result = result or code
        if shell and item != "Shell":
            interactive = (
                ["powershell.exe"] if windows else [os.environ.get("SHELL") or "bash"]
            )
            code = _execute(interactive, root, "Shell")
            if code is None:
                return 1
    return result


def _test_command(root, windows):
    path = root / "deploy" / "config.json"
    try:
        command = shlex.split(
            json.loads(path.read_text(encoding="utf-8"))["commande_tests"]
        )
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


def _execute(command, root, name):
    try:
        return subprocess.run(command, cwd=root, shell=False).returncode
    except FileNotFoundError:
        print(f"Exécutable introuvable pour {name} : {command[0]}")
    except KeyboardInterrupt:
        print("Interruption demandée.")
    return None
