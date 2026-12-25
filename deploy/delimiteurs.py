# Cœur MEGKit : ne pas modifier

import re
from pathlib import Path

EXTENSIONS = {
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".cs",
    ".c",
    ".h",
    ".cpp",
    ".go",
    ".kt",
    ".php",
    ".css",
}
PAIRES = {")": "(", "]": "[", "}": "{"}
TEXTE = (
    r'"""[\s\S]*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\''
    r"|`(?:\\.|[^`\\])*`|/\*[\s\S]*?\*/"
)


def verifier_delimiteurs(fichier):
    p = Path(fichier)
    if p.suffix not in EXTENSIONS:
        return None
    motif = TEXTE
    if p.suffix != ".css":
        motif += r"|//[^\n]*"
    if p.suffix == ".php":
        motif += r"|#(?!\[)[^\n]*"
    code = p.read_text(encoding="utf-8")
    pile = []
    for m in re.finditer(motif + r"|[()\[\]{}]", code):
        c = m.group()
        if c in ("(", "[", "{"):
            pile.append((c, m.start()))
        elif c in PAIRES:
            if not pile or pile[-1][0] != PAIRES[c]:
                return message(p, code, m.start(), f"« {c} » mal placé")
            pile.pop()
    if pile:
        c, position = pile[-1]
        return message(p, code, position, f"« {c} » non fermé")
    return None


def message(p, code, position, probleme):
    ligne = code.count("\n", 0, position) + 1
    extrait = code.split("\n")[ligne - 1].strip()
    return (
        f"{p}, ligne {ligne} : {extrait}\nDélimiteur : {probleme}\n"
        "Correction : vérifiez les ( ) [ ] { } à cet endroit."
    )
