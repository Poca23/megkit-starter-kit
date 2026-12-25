# Cœur MEGKit : ne pas modifier

import re
from html.parser import HTMLParser
from pathlib import Path

# Balises vides ou à fermeture facultative
LIBRES = set(
    "area base br col embed hr img input link meta source track wbr "
    "html head body p li dt dd tr td th thead tbody tfoot option "
    "optgroup colgroup caption rt rp param".split()
)
IGNORE = r"""--[^\n]*|/\*[\s\S]*?\*/|'(?:[^']|'')*'|"(?:[^"]|"")*\""""


class Balises(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pile, self.erreur = [], None

    def handle_starttag(self, tag, attrs):
        if tag not in LIBRES:
            self.pile.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in LIBRES or self.erreur:
            return
        if self.pile and self.pile[-1][0] == tag:
            self.pile.pop()
        else:
            self.erreur = (self.getpos()[0], f"</{tag}> inattendu")


def html(code):
    b = Balises()
    b.feed(code)
    b.close()
    if b.erreur or not b.pile:
        return b.erreur
    tag, n = b.pile[-1]
    return n, f"<{tag}> non fermé"


def sql(code):
    net = re.sub(IGNORE, lambda m: "\n" * m[0].count("\n"), code)
    ouverts = []
    for n, ligne in enumerate(net.split("\n"), 1):
        for c in ligne:
            if c in "'\"":
                return n, "guillemet non fermé"
            if c == "(":
                ouverts.append(n)
            elif c == ")":
                if not ouverts:
                    return n, "« ) » en trop"
                ouverts.pop()
    return (ouverts[-1], "« ( » non fermée") if ouverts else None


def yaml(code):
    for n, ligne in enumerate(code.split("\n"), 1):
        if re.match(r" *\t", ligne):
            return n, "tabulation dans l'indentation"
    return None


CONTROLES = {".html": html, ".htm": html, ".sql": sql, ".yml": yaml, ".yaml": yaml}


def verifier_courantes(fichier):
    p = Path(fichier)
    controle = CONTROLES.get(p.suffix)
    if controle is None:
        return None
    code = p.read_text(encoding="utf-8-sig")
    erreur = controle(code)
    if erreur is None:
        return None
    n, probleme = erreur
    return (
        f"{p}, ligne {n} : {code.split(chr(10))[n - 1].strip()}\n"
        f"Syntaxe : {probleme}\n"
        "Correction : vérifiez la syntaxe à cet endroit."
    )
