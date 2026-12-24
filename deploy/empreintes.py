# Cœur MEGKit : ne pas modifier

import hashlib
import json
import sys
from pathlib import Path

MANIFEST = "deploy/empreintes.json"


def fichiers(root):
    deploy = root / "deploy"
    return sorted(
        p
        for p in deploy.iterdir()
        if p.is_file()
        and (p.suffix == ".py" or p.name in {"pre-push", "install-hook.sh"})
    )


def empreinte(path):
    contenu = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(contenu).hexdigest()


def verifier_empreintes(root=None):
    root = Path(root or Path.cwd())
    chemin = root / MANIFEST
    if not chemin.exists():
        return f"{MANIFEST} : manquant. Pourquoi : aucune empreinte CORE enregistrée. Correction : lancez explicitement « python3 deploy/empreintes.py recalculer »."
    enregistrees = json.loads(chemin.read_text(encoding="utf-8"))
    actuelles = {p.relative_to(root).as_posix(): empreinte(p) for p in fichiers(root)}
    erreurs = []
    for nom in sorted(enregistrees.keys() - actuelles.keys()):
        erreurs.append(
            f"{nom} : manquant. Pourquoi : fichier CORE enregistré absent. Correction : restaurez-le ou demandez une mise à jour des empreintes."
        )
    for nom in sorted(actuelles.keys() - enregistrees.keys()):
        erreurs.append(
            f"{nom} : nouveau fichier non enregistré. Pourquoi : fichier CORE absent du registre. Correction : vérifiez-le puis lancez explicitement la commande de recalcul."
        )
    for nom in sorted(actuelles.keys() & enregistrees.keys()):
        if actuelles[nom] != enregistrees[nom]:
            erreurs.append(
                f"{nom} : modifié. Pourquoi : empreinte différente. Correction : examinez le diff puis lancez explicitement la commande de recalcul si la modification est voulue."
            )
    return "\n".join(erreurs) or None


def recalculer(root=None, confirmation=""):
    root = Path(root or Path.cwd())
    chemin = root / MANIFEST
    contenu = (
        json.dumps(
            {p.relative_to(root).as_posix(): empreinte(p) for p in fichiers(root)},
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")
    if chemin.exists() and chemin.read_bytes() == contenu:
        return None
    if confirmation != "RECALCULER":
        return "Confirmation requise : aucune écriture effectuée."
    if chemin.exists():
        chemin.with_suffix(chemin.suffix + ".bak").write_bytes(chemin.read_bytes())
    chemin.write_bytes(contenu)
    return None


def main():
    if sys.argv[1:] != ["recalculer"]:
        print("Usage : python3 deploy/empreintes.py recalculer")
        return 2
    if not sys.stdin.isatty():
        print("Entrée non interactive : aucune écriture effectuée.")
        return 1
    reponse = input(
        "Vérifiez vos changements. Taper RECALCULER pour sauvegarder l'ancien registre en .bak et mettre à jour : "
    )
    if reponse != "RECALCULER":
        print("Annulé : aucune écriture effectuée.")
        return 1
    erreur = recalculer(confirmation="RECALCULER")
    print(erreur or "Empreintes CORE recalculées.")
    return 1 if erreur else 0


if __name__ == "__main__":
    sys.exit(main())
