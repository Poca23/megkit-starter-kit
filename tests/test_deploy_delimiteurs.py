import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deploy"))
from delimiteurs import verifier_delimiteurs


class TestDelimiteurs(unittest.TestCase):
    def controler(self, code, nom="a.js"):
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier, nom)
            fichier.write_text(code, encoding="utf-8")
            return verifier_delimiteurs(fichier)

    def test_correct(self):
        self.assertIsNone(self.controler('f("(");  // {\n/* [ */\n'))
        self.assertIsNone(self.controler("a { b: url(http://x.fr); }\n", "a.css"))
        self.assertIsNone(self.controler("<?php\n# (\n", "a.php"))
        self.assertIsNone(self.controler("(\n", "a.txt"))

    def test_mal_place(self):
        erreur = self.controler("function f() {\n  return (1;\n}\n")
        self.assertIn("ligne 3", erreur)

    def test_non_ferme(self):
        self.assertIn("non fermé", self.controler("a = {\n"))


if __name__ == "__main__":
    unittest.main()
