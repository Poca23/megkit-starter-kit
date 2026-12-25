"""Retire un espace du registre, sans toucher à son dossier."""

from pathlib import Path

from app.features.registry import load, registry_path, save


def remove(folder, registry=None, confirm=None):
    confirm = confirm or input
    registry = Path(registry or registry_path())
    target = Path(folder).resolve()
    try:
        items = load(registry)
    except ValueError as exc:
        print(exc)
        return 1
    match = next(
        (item for item in items if Path(item["path"]).resolve() == target), None
    )
    if match is None:
        print(f"Inconnu : aucun espace de travail pour {target}")
        return 1
    print(
        f"À retirer de {registry} : {match['name']} — {match['path']} (dossier conservé)"
    )
    try:
        accepted = (
            confirm("Confirmer la suppression ? (o/N) ").strip().lower() == "o"
            and confirm(f"Retapez le nom « {match['name']} » : ") == match["name"]
        )
    except EOFError:
        accepted = False
    if not accepted:
        print("Annulé : aucune écriture.")
        return 1
    save(registry, [item for item in items if item is not match])
    print("Espace de travail retiré du registre.")
    return 0
