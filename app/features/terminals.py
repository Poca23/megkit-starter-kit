"""Generate VS Code tasks after a single, explicit confirmation."""

import json
import sys
from pathlib import Path

from app.features.tasks import DEFAULT_CONFIG, HEADER, build_tasks, is_valid


def generate(root=None, confirm=None, platform=sys.platform):
    root = Path(root or Path.cwd())
    confirm = confirm or input
    config_file = root / "terminals.json"
    target = root / ".vscode" / "tasks.json"
    has_config = config_file.exists()
    if has_config:
        try:
            config = json.loads(config_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            print("Configuration invalide")
            return 1
        if not is_valid(config):
            print("Configuration invalide")
            return 1
        if "Tests" not in config["terminals"]:
            print(
                'Ancienne configuration : ajoutez "Tests" à la liste "terminals" '
                "dans terminals.json."
            )
    else:
        config = DEFAULT_CONFIG
    content = (
        HEADER
        + "\n"
        + json.dumps(build_tasks(config, platform), ensure_ascii=False, indent=2)
        + "\n"
    )
    if target.exists() and target.read_text(encoding="utf-8") == content:
        print("Les terminaux sont déjà à jour.")
        return 0
    written = []
    if not has_config:
        written.append(config_file)
    if target.exists():
        written.append(target.with_suffix(target.suffix + ".bak"))
    written.append(target)
    print("Fichiers qui seront écrits : " + ", ".join(str(path) for path in written))
    try:
        answer = confirm("Confirmer ? (o/N) ")
    except EOFError:
        answer = ""
    if answer.strip().lower() != "o":
        print("Annulé : aucune écriture.")
        return 1
    if target.exists():
        backup = target.with_suffix(target.suffix + ".bak")
        backup.write_text(target.read_text(encoding="utf-8"), encoding="utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    if not has_config:
        config_file.write_text(
            json.dumps(DEFAULT_CONFIG, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    target.write_text(content, encoding="utf-8")
    print("Terminaux générés. Modifiez terminals.json pour choisir les terminaux.")
    return 0
