"""Read-only project status command."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True

DEPLOY = Path(__file__).resolve().parents[2] / "deploy"
if str(DEPLOY) not in sys.path:
    sys.path.insert(0, str(DEPLOY))


def status(root=None):
    from empreintes import verifier_empreintes

    projet = Path(root or Path.cwd()).resolve()
    print(f"Projet : {projet.name}")
    head = projet / ".git" / "HEAD"
    if head.is_file():
        try:
            reference = head.read_text(encoding="utf-8").strip()
            if reference.startswith("ref: refs/heads/"):
                branche = reference.removeprefix("ref: refs/heads/")
                if branche.isprintable():
                    print(f"Branche : {branche}")
        except (OSError, UnicodeError):
            pass
    manifeste = projet / "deploy" / "empreintes.json"
    if not manifeste.is_file():
        print(
            "deploy/empreintes.json : manquant. Pourquoi : aucune empreinte CORE enregistrée. Correction : lancez explicitement « python3 deploy/empreintes.py recalculer »."
        )
        return 1
    try:
        erreur = verifier_empreintes(projet)
    except (OSError, ValueError) as exc:
        print(
            f"deploy/empreintes.json : erreur ({exc}). Correction : vérifiez le manifeste et les fichiers deploy/."
        )
        return 1
    if erreur:
        print(f"Empreintes CORE : à vérifier\n{erreur}")
        return 1
    if not (projet / "deploy" / "config.json").is_file():
        print(
            "deploy/config.json : manquant. Pourquoi : configuration projet absente. Correction : restaurez ou créez ce fichier."
        )
        return 1
    print("Configuration : deploy/config.json présente")
    print("Empreintes CORE : conformes")
    return 0
