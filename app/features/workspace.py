"""Commandes des espaces de travail."""

from pathlib import Path

from app.features.registry import load, registry_path, save


def add(folder=".", registry=None, confirm=None):
    confirm = confirm or input
    registry = Path(registry or registry_path())
    project = Path(folder).resolve()
    if not project.is_dir():
        print(f"Dossier absent : {project}")
        return 1
    try:
        items = load(registry)
    except ValueError as exc:
        print(exc)
        return 1
    entry = {"name": project.name, "path": str(project)}
    if entry in items:
        print(f"Déjà enregistré : {project}")
        return 0
    print(f"À écrire dans {registry} : {entry['name']} — {entry['path']}")
    try:
        answer = confirm("Confirmer ? (o/N) ")
    except EOFError:
        answer = ""
    if answer.strip().lower() != "o":
        print("Annulé : aucune écriture.")
        return 1
    save(registry, items + [entry])
    print("Espace de travail ajouté.")
    return 0


def list_workspaces(registry=None):
    registry = Path(registry or registry_path())
    try:
        items = load(registry)
    except ValueError as exc:
        print(exc)
        return 1
    if not items:
        print("Aucun espace de travail.")
    for item in items:
        state = "présent" if Path(item["path"]).is_dir() else "manquant"
        print(f"{item['name']} : {item['path']} ({state})")
    return 0
