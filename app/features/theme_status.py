"""État du thème MEGKit dans VS Code (lecture seule)."""

import json
import os
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / "megkit-theme"


def read(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if path.name == "package.json":
        data.pop("__metadata", None)  # ajouté par VS Code
    return data


def installed(extensions=None):
    default = os.environ.get("VSCODE_EXTENSIONS") or Path.home() / ".vscode/extensions"
    root = Path(extensions or default)
    package = read(SOURCE / "package.json")
    name = f'{package["publisher"]}.{package["name"]}'.lower()
    try:
        entry = next(
            item
            for item in read(root / "extensions.json")
            if item["identifier"]["id"].lower() == name
        )
        return root / entry["relativeLocation"]
    except (OSError, ValueError, KeyError, StopIteration):
        return None


def state(extensions=None):
    folder = installed(extensions)
    if folder is None:
        return "non installé"
    try:
        same = all(
            read(path) == read(folder / path.relative_to(SOURCE))
            for path in SOURCE.rglob("*.json")
        )
    except (OSError, ValueError):
        same = False
    return "à jour" if same else "différent"


def status():
    print(f"Thème MEGKit : {state()}")
    return 0
