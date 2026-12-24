import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deploy"))
from style import verifier_style


class TestStyle(unittest.TestCase):
    def verifier(self, code):
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier, "exemple.py")
            fichier.write_text(code, encoding="utf-8")
            return verifier_style(fichier)

    def test_tabulation_dans_indentation(self):
        erreur = self.verifier("if True:\n\tpass\n")
        for mot in ("exemple.py", "ligne 2", "pass", "StyleError", "Correction"):
            self.assertIn(mot, erreur)

    def test_indentation_non_multiple_de_quatre(self):
        erreur = self.verifier("if True:\n  pass\n")
        self.assertIn("ligne 2", erreur)
        self.assertIn("4", erreur)

    def test_continuation_et_chaine_ne_sont_pas_indentationnees(self):
        code = 'resultat = (\n  1 +\n  2\n)\ntexte = """\n  contenu\n"""\n'
        self.assertIsNone(self.verifier(code))

    def test_espaces_finaux_apres_une_chaine_signales(self):
        erreur = self.verifier('valeur = "x"  \n')
        self.assertIn("ligne 1", erreur)
        self.assertIn("espaces finaux", erreur)

    def test_espaces_fin_de_ligne(self):
        erreur = self.verifier("valeur = 1  \n")
        for mot in ("ligne 1", "valeur = 1", "StyleError", "Correction"):
            self.assertIn(mot, erreur)

    def test_indentation_dans_chaine_multiligne_ignoree(self):
        code = 'texte = """\n  contenu  \n"""\n'
        self.assertIsNone(self.verifier(code))


if __name__ == "__main__":
    unittest.main()
