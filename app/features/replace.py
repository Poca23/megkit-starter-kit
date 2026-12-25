"""Met à jour le chemin enregistré après déplacement du dossier."""

from pathlib import Path
from app.features.registry import load, registry_path, save


def replace(old, new, registry=None, confirm=None):
    registry = Path(registry or registry_path())
    source, target = Path(old).resolve(), Path(new).resolve()
    try:
        items = load(registry)
    except ValueError as exc:
        print(exc)
        return 1
    match = next(
        (item for item in items if Path(item["path"]).resolve() == source), None
    )
    if match is None:
        print(
            f"Espace inconnu : {source}. Correction : indiquez l’ancien chemin enregistré."
        )
        return 1
    if not target.is_dir():
        print(
            f"Dossier absent : {target}. Correction : indiquez le nouveau dossier existant."
        )
        return 1
    if any(Path(item["path"]).resolve() == target for item in items):
        print(
            f"Chemin déjà enregistré : {target}. Correction : choisissez un chemin unique."
        )
        return 1
    print(
        f"À remplacer dans {registry} : {source} → {target} (nom conservé : {match['name']})"
    )
    try:
        accepted = (confirm or input)("Confirmer ? (o/N) ").strip().lower() == "o"
    except EOFError:
        accepted = False
    if not accepted:
        print("Annulé : aucune écriture. Correction : relancez et répondez « o ».")
        return 1
    updated = [
        dict(item, path=str(target)) if item is match else item for item in items
    ]
    save(registry, updated)
    print("Chemin de l’espace de travail mis à jour.")
    return 0
