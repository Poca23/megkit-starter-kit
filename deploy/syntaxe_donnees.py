# Cœur MEGKit : ne pas modifier

import json
import re
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

LECTEURS = {".json": json.loads, ".xml": ET.fromstring, ".toml": tomllib.loads}


def verifier_donnees(fichier):
    p = Path(fichier)
    lire = LECTEURS.get(p.suffix)
    if lire is None:
        return None
    code = p.read_text(encoding="utf-8-sig")
    try:
        lire(code)
    except (ValueError, ET.ParseError) as e:
        lignes = code.splitlines() or [""]
        trouve = re.search(r"line (\d+)", str(e))
        n = min(int(trouve[1]), len(lignes)) if trouve else len(lignes)
        return (
            f"{p}, ligne {n} : {lignes[n - 1].strip()}\n"
            f"{type(e).__name__} : {e}\n"
            "Correction : vérifiez la syntaxe à cet endroit."
        )
    return None
