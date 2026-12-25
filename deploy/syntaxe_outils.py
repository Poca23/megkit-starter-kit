# Cœur MEGKit : ne pas modifier

import re
import shutil
import subprocess
from pathlib import Path

OUTILS = {
    ".php": ["php", "-l"],
    ".js": ["node", "--check"],
    ".sh": ["sh", "-n"],
    ".go": ["gofmt", "-e"],
}


def verifier_outils(fichier):
    p = Path(fichier)
    commande = OUTILS.get(p.suffix)
    if commande is None:
        return None
    if not shutil.which(commande[0]):
        print(f"AVIS   {p} non contrôlé : {commande[0]} absent")
        return None
    lignes = p.read_text(encoding="utf-8").splitlines() or [""]
    if p.suffix == ".sh" and "bash" in lignes[0]:
        commande = ["bash", "-n"]
    r = subprocess.run(commande + [str(p)], capture_output=True, text=True)
    if r.returncode == 0:
        return None
    detail = (r.stderr or r.stdout).strip()
    trouve = re.search(r"(?:line |:\s?)(\d+)", detail.replace(str(p), ""))
    n = min(int(trouve[1]), len(lignes)) if trouve else 1
    return (
        f"{p}, ligne {n} : {lignes[n - 1].strip()}\n{detail}\n"
        "Correction : vérifiez la syntaxe à cet endroit."
    )
