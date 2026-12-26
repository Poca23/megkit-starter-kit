"""Disable generated VS Code tasks or optional MEGKit service commands."""

import json
from pathlib import Path

from app.features.tasks import HEADER, SERVICES, is_valid


def disable(root=None, confirm=None):
    root, confirm = Path(root or Path.cwd()), confirm or input
    config_file = root / "terminals.json"
    tasks_file = root / ".vscode" / "tasks.json"
    try:
        config = json.loads(config_file.read_text(encoding="utf-8"))
    except FileNotFoundError:
        config = {"version": 1, "terminals": []}
    except (OSError, ValueError):
        print("Configuration invalide : terminals.json n’a pas été modifié.")
        return 1
    if not is_valid(config):
        print("Configuration invalide : terminals.json n’a pas été modifié.")
        return 1
    try:
        generated = tasks_file.read_text(encoding="utf-8").startswith(HEADER)
    except (OSError, UnicodeError):
        generated = False
    services_present = any(name in config.get("commands", {}) for name in SERVICES)
    services_present |= any(name in config["terminals"] for name in SERVICES)
    if not generated and not services_present:
        print("Rien à désactiver : aucun fichier MEGKit concerné.")
        return 0
    print("1. Garder les commandes (supprimer les tâches MEGKit)")
    print("2. Supprimer aussi Serveur et Base de données")
    print("Entrée. Annuler")
    try:
        choice = confirm("Choix [1/2/Entrée] : ").strip()
    except (EOFError, KeyboardInterrupt):
        print("Annulé : aucune écriture.")
        return 1
    if not choice:
        print("Aucune action : opération annulée.")
        return 0
    if choice not in ("1", "2"):
        print("Choix invalide : aucune écriture.")
        return 1
    remove_services = choice == "2"
    config_changed = remove_services and services_present
    remove_tasks = generated
    if not config_changed and not remove_tasks:
        print("Rien à désactiver pour ce choix.")
        return 0
    affected = ([tasks_file] if remove_tasks else []) + (
        [config_file] if config_changed else []
    )
    backups = [path.with_suffix(".json.bak") for path in affected]
    print("Fichiers concernés : " + ", ".join(map(str, affected)))
    for backup in backups:
        print(f"Copie de sauvegarde : {backup} (remplacera l’ancienne si présente).")
    try:
        answer = confirm("Confirmer ? (o/N) ")
    except (EOFError, KeyboardInterrupt):
        answer = ""
    if answer.strip().lower() != "o":
        print("Annulé : aucune écriture.")
        return 1
    if remove_services:
        try:
            name = confirm("Retapez Terminaux pour confirmer : ")
        except (EOFError, KeyboardInterrupt):
            name = None
        if name != "Terminaux":
            print("Nom incorrect ou opération interrompue : aucune écriture.")
            return 1
    for path in affected:
        path.with_suffix(".json.bak").write_text(
            path.read_text(encoding="utf-8"), encoding="utf-8"
        )
    if remove_tasks:
        tasks_file.unlink()
    if config_changed:
        config["terminals"] = [
            name for name in config["terminals"] if name not in SERVICES
        ]
        config["commands"] = {
            key: value
            for key, value in config.get("commands", {}).items()
            if key not in SERVICES
        }
        if not config["commands"]:
            config.pop("commands", None)
        config_file.write_text(
            json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print("Désactivation terminée.")
    return 0
