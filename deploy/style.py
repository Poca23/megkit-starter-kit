# Cœur MEGKit : ne pas modifier

import io
import tokenize


def _erreur(fichier, lignes, numero, raison, action):
    extrait = lignes[numero - 1].strip() or "(ligne vide)"
    return (
        f"{fichier}, ligne {numero} : {extrait}\n"
        f"StyleError : {raison}. Correction : {action}"
    )


def verifier_style(fichier):
    """Signale tabulations et indentation/lignes non conformes dans un .py."""
    lignes = fichier.read_text(encoding="utf-8").splitlines()
    violations = []
    chaines = []
    debut_logique = True
    try:
        tokens = tokenize.generate_tokens(io.StringIO("\n".join(lignes)).readline)
        for jeton in tokens:
            if jeton.type == tokenize.STRING:
                chaines.append((jeton.start, jeton.end))
            if jeton.type == tokenize.NEWLINE:
                debut_logique = True
            elif jeton.type in (
                tokenize.NL,
                tokenize.INDENT,
                tokenize.DEDENT,
                tokenize.COMMENT,
                tokenize.ENDMARKER,
                tokenize.ENCODING,
            ):
                continue
            elif debut_logique:
                numero, colonne = jeton.start
                prefixe = lignes[numero - 1][:colonne]
                if "\t" in prefixe:
                    violations.append(
                        (
                            numero,
                            "tabulation",
                            "remplacez la tabulation d'indentation par des espaces",
                        )
                    )
                elif colonne % 4:
                    violations.append(
                        (
                            numero,
                            "indentation",
                            "utilisez un niveau d'indentation multiple de 4 espaces",
                        )
                    )
                debut_logique = False
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return None  # Le contrôle de syntaxe fournit déjà le diagnostic précis.
    for numero, ligne in enumerate(lignes, 1):
        fin = len(ligne.rstrip(" \t"))
        dans_chaine = any(
            debut[0] < numero < fin_token[0]
            or (debut[0] == numero and fin_token[0] > numero and debut[1] <= fin)
            or (fin_token[0] == numero and debut[0] < numero and fin < fin_token[1])
            or (debut[0] == numero == fin_token[0] and debut[1] <= fin < fin_token[1])
            for debut, fin_token in chaines
        )
        if fin < len(ligne) and not dans_chaine:
            violations.append(
                (
                    numero,
                    "espaces finaux",
                    "supprimez les espaces et tabulations en fin de ligne",
                )
            )
    if violations:
        numero, raison, action = min(violations, key=lambda item: item[0])
        return _erreur(fichier, lignes, numero, raison, action)
    return None
