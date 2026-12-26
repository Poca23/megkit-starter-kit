"""Generate VS Code tasks and collect optional service commands."""

import json
import sys
from pathlib import Path

from app.features.tasks import DEFAULT_CONFIG, HEADER, build_tasks, is_valid
from app.features.terminal_files import confirm_and_write
from app.features.terminal_services import collect_services


def generate(root=None, confirm=None, platform=sys.platform):
    root, confirm = Path(root or Path.cwd()), confirm or input
    config_file, target = root / "terminals.json", root / ".vscode" / "tasks.json"
    settings_target = root / ".vscode" / "settings.json"
    has_config = config_file.exists()
    try:
        config = (
            json.loads(config_file.read_text(encoding="utf-8"))
            if has_config
            else dict(DEFAULT_CONFIG)
        )
    except (OSError, ValueError):
        print("Configuration invalide")
        return 1
    if not is_valid(config):
        print("Configuration invalide")
        return 1
    config = {
        **config,
        "terminals": list(config["terminals"]),
        "commands": dict(config.get("commands", {})),
    }
    if has_config and "Tests" not in config["terminals"]:
        print(
            'Ancienne configuration : ajoutez "Tests" à la liste "terminals" dans terminals.json.'
        )
    if not collect_services(config, confirm):
        return 1
    try:
        propose = confirm("Proposer les réglages VS Code MEGKit ? (o/N) ")
    except (EOFError, KeyboardInterrupt):
        propose = ""
    settings_text = None
    if propose.strip().lower() == "o":
        template = Path(__file__).resolve().parents[2] / "megkit-settings.json"
        settings_text = "// Réglages MEGKit générés : vérifiez-les avant utilisation.\n"
        settings_text += template.read_text(encoding="utf-8")
    print(
        "Attention : terminals.json est versionné ; ne mettez aucun mot de passe dans une commande."
    )
    config_text = json.dumps(config, ensure_ascii=False, indent=2) + "\n"
    tasks_text = (
        HEADER
        + "\n"
        + json.dumps(build_tasks(config, platform), ensure_ascii=False, indent=2)
        + "\n"
    )
    config_changed = (
        not has_config or json.loads(config_file.read_text(encoding="utf-8")) != config
    )
    tasks_changed = (
        not target.exists() or target.read_text(encoding="utf-8") != tasks_text
    )
    settings_changed = settings_text is not None and (
        not settings_target.exists()
        or settings_target.read_text(encoding="utf-8") != settings_text
    )
    return confirm_and_write(
        config_file,
        target,
        config_changed,
        tasks_changed,
        config_text,
        tasks_text,
        has_config,
        confirm,
        settings_target,
        settings_changed,
        settings_text,
    )
