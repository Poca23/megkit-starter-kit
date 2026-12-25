"""Crée et enregistre un nouvel espace de travail."""

from pathlib import Path
from app.features.registry import load, registry_path, save


def create(folder, registry=None, confirm=None):
    target = Path(folder).resolve()
    registry = Path(registry or registry_path())
    if target.exists():
        print(
            f"Dossier déjà présent : {target}. Correction : choisissez un nouveau chemin."
        )
        return 1
    try:
        items = load(registry)
    except ValueError as exc:
        print(exc)
        return 1
    if any(Path(item["path"]).resolve() == target for item in items):
        print(
            f"Chemin déjà enregistré : {target}. Correction : choisissez un autre chemin."
        )
        return 1
    print(f"À créer et écrire dans {registry} : {target.name} — {target}")
    try:
        accepted = (confirm or input)("Confirmer ? (o/N) ").strip().lower() == "o"
    except EOFError:
        accepted = False
    if not accepted:
        print("Annulé : aucune écriture. Correction : relancez et répondez « o ».")
        return 1
    try:
        target.mkdir(parents=True, exist_ok=False)
        save(registry, items + [{"name": target.name, "path": str(target)}])
    except OSError as exc:
        print(
            f"Création impossible : {exc}. Correction : vérifiez le chemin et les droits."
        )
        return 1
    print(f"Espace de travail créé : {target}")
    return 0
