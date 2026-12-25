# Cœur MEGKit : ne pas modifier
import sys

from verifications import (
    verifier_longueur,
    verifier_syntaxe,
    verifier_tests_presents,
    verifier_tests,
)
from empreintes import verifier_empreintes
from journal import journaliser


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
