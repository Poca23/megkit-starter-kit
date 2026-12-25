"""Run configured MEGKit terminal commands without a shell."""

import subprocess
import sys
from pathlib import Path

from app.features.commands import _command, _config, _shell_command
from app.features.tasks import SERVICES
from app.features.test_runner import run_tests

NAMES = ("Arbre", "Infos", "Git", "Shell", "Tests")


def run(name, shell=False, root=None, platform=sys.platform):
    root = Path(root or Path.cwd())
    windows = platform in ("nt", "win32", "windows")
    config = _config(root)
    names = list(NAMES) + [n for n in SERVICES if config and n in config["terminals"]]
    if str(name).lower() == "all":
        selected = [n for n in names if n not in ("Shell", *SERVICES)]
    else:
        selected = [n for n in names if n.lower() == str(name).lower()]
    if not selected:
        print(f"Terminal inconnu : {name}. Choix : {', '.join(names)}, all.")
        return 2
    result = 0
    for item in selected:
        command = _command(item, root, config, windows)
        if command is None:
            return 1
        code = (
            run_tests(command, root, windows, _execute)
            if item == "Tests"
            else _execute(command, root, item)
        )
        if code is None:
            return 1
        result = result or code
        if shell and item != "Shell":
            code = _execute(_shell_command(windows), root, "Shell")
            if code is None:
                return 1
    return result


def _execute(command, root, name):
    try:
        return subprocess.run(command, cwd=root, shell=False).returncode
    except FileNotFoundError:
        print(f"Exécutable introuvable pour {name} : {command[0]}")
    except KeyboardInterrupt:
        print("Interruption demandée.")
    return None
