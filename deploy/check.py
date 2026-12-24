# Cœur MEGKit : ne pas modifier
import json
import os
import subprocess
import sys
from pathlib import Path
from syntaxe import verifier
from delimiteurs import verifier_delimiteurs
from syntaxe_donnees import verifier_donnees
from syntaxe_outils import verifier_outils
from syntaxe_courantes import verifier_courantes
from style import verifier_style
from empreintes import verifier_empreintes
from journal import journaliser

os.chdir(Path(__file__).resolve().parent.parent)
CFG = json.loads(Path("deploy/config.json").read_text(encoding="utf-8"))
IGNORES = {"__pycache__", "node_modules", ".git", "vendor", "target", "dist", "build"}
SANS_TEST = {"__init__", "index"}


def fichiers(dossiers):
    for d in dossiers:
        for p in sorted(Path(d).rglob("*")):
            if p.suffix in CFG["extensions"] and not IGNORES & set(p.parts):
                yield p


def verifier_longueur():
    for p in fichiers(CFG["sources"]):
        n = len(p.read_text(encoding="utf-8").splitlines())
        if n > CFG["limite"]:
            return (
                f"{p} fait {n} lignes (max {CFG['limite']}). Pourquoi : "
                f"fichier trop long. Correction : découpez-le en deux."
            )


def verifier_syntaxe():
    for p in fichiers(CFG["sources"]):
        erreur = (
            verifier(p) or verifier_style(p)
            if p.suffix == ".py"
            else (
                verifier_delimiteurs(p)
                or verifier_donnees(p)
                or verifier_outils(p)
                or verifier_courantes(p)
            )
        )
        if erreur:
            return erreur


def verifier_tests_presents():
    for p in fichiers([CFG["dossier_features"]]):
        if p.stem in SANS_TEST:
            continue
        test = Path(CFG["dossier_tests"], f"test_{p.parent.name}_{p.stem}{p.suffix}")
        if not test.exists():
            return (
                f"{p} n'a pas de test. Pourquoi : un test par fichier "
                f"source, nommé test_<dossier>_<fichier>. Correction : "
                f"créez {test} avec au moins un test."
            )


def verifier_tests():
    r = subprocess.run(
        CFG["commande_tests"], shell=True, capture_output=True, text=True
    )
    if r.returncode != 0:
        return (
            f"Les tests échouent :\n{r.stdout}{r.stderr}\nPourquoi : on ne "
            f"déploie pas du code cassé. Correction : lancez "
            f"« {CFG['commande_tests']} » et corrigez le fichier indiqué."
        )


def main():
    echecs = []
    for etape in (
        verifier_longueur,
        verifier_syntaxe,
        verifier_tests_presents,
        verifier_tests,
        verifier_empreintes,
    ):
        erreur = etape()
        print(("OK     " if not erreur else "ÉCHEC  ") + etape.__name__)
        if erreur:
            print(f"\n{erreur}\n")
            echecs.append(etape.__name__)
    print("\nDéploiement BLOQUÉ." if echecs else "\nDéploiement autorisé.")
    journaliser(echecs)
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
