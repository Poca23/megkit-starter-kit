"""Désinstalle le thème MEGKit après double confirmation et sauvegarde."""

import shutil

from app.features.theme_install import backup, run_code
from app.features.theme_status import SOURCE, installed, read


def uninstall():
    if installed() is None:
        print("Thème MEGKit non installé : rien à faire.")
        return 0
    code = shutil.which("code")
    if not code:
        print("Commande 'code' introuvable : ajoutez VS Code au PATH.")
        return 1
    package = read(SOURCE / "package.json")
    name = package["name"]
    if (
        input("Désinstaller le thème ? [o/N] ").strip().lower() != "o"
        or input(f"Retapez {name} : ").strip() != name
    ):
        print("Désinstallation annulée.")
        return 0
    backup()
    identifier = f'{package["publisher"]}.{name}'
    if run_code(code, "--uninstall-extension", identifier):
        print("Échec : lisez le message de VS Code ci-dessus.")
        return 1
    print("Thème désinstallé. Rechargez VS Code.")
    return 0
