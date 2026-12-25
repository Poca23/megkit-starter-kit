"""Lecture et écriture du registre des espaces de travail."""

import json
import os
import tempfile
from pathlib import Path


def registry_path():
    return Path.home() / ".megkit" / "workspaces.json"


def load(registry):
    if not registry.exists():
        return []
    try:
        items = json.loads(registry.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{registry} : ligne {exc.lineno}. Correction : réparez le registre."
        ) from exc
    except (OSError, UnicodeError) as exc:
        raise ValueError(
            f"{registry} : lecture impossible. Correction : vérifiez le fichier."
        ) from exc
    if not isinstance(items, list):
        raise ValueError(
            f"{registry} : ligne 1, format inattendu. Correction : réparez le registre."
        )
    for index, item in enumerate(items, 1):
        if (
            not isinstance(item, dict)
            or set(item) != {"name", "path"}
            or not all(isinstance(value, str) for value in item.values())
        ):
            raise ValueError(
                f"{registry} : entrée {index}, format inattendu. Correction : réparez le registre."
            )
    return items


def save(registry, items):
    registry.parent.mkdir(parents=True, exist_ok=True)
    if registry.exists():
        registry.with_suffix(registry.suffix + ".bak").write_bytes(
            registry.read_bytes()
        )
    content = (json.dumps(items, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    fd, temporary = tempfile.mkstemp(dir=registry.parent, prefix=registry.name + ".")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, registry)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
