"""Modifie uniquement le nom affiché d’un espace de travail."""

from pathlib import Path
from app.features.registry import load, registry_path, save


def edit(folder, name, registry=None, confirm=None):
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
        print(f"Espace inconnu : {target}. Correction : indiquez un chemin enregistré.")
        return 1
    if not isinstance(name, str) or not name.strip():
        print("Nom vide ou invalide. Correction : fournissez un nom affiché non vide.")
        return 1
    print(f"À renommer dans {registry} : {match['name']} → {name} (chemin conservé)")
    try:
        accepted = (confirm or input)("Confirmer ? (o/N) ").strip().lower() == "o"
    except EOFError:
        accepted = False
    if not accepted:
        print("Annulé : aucune écriture. Correction : relancez et répondez « o ».")
        return 1
    updated = [dict(item, name=name) if item is match else item for item in items]
    save(registry, updated)
    print("Nom affiché mis à jour ; chemin conservé.")
    return 0
