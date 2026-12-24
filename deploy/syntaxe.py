# Cœur MEGKit : ne pas modifier

from pathlib import Path


def verifier(fichier):
    try:
        compile(Path(fichier).read_bytes(), str(fichier), "exec", dont_inherit=True)
    except SyntaxError as e:
        extrait = (e.text or "").strip()
        return (
            f"{fichier}, ligne {e.lineno} : {extrait}\n"
            f"{type(e).__name__} : {e.msg}\n"
            "Correction : vérifiez la syntaxe et l'indentation à cet endroit."
        )
    return None
