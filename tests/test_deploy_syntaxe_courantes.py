import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deploy"))
from syntaxe_courantes import verifier_courantes


class TestCourantes(unittest.TestCase):
    def controler(self, nom, code):
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier, nom)
            fichier.write_text(code, encoding="utf-8")
            return verifier_courantes(fichier)

    def test_correct(self):
        self.assertIsNone(self.controler("a.html", "<div><br><p>x</div>\n"))
        self.assertIsNone(self.controler("a.sql", "SELECT ('a)'); -- (\n"))
        self.assertIsNone(self.controler("a.yml", "a:\n  b: 1\n"))

    def test_incorrect(self):
        cas = (
            ("a.html", "<div>\n<span>\n</div>\n", "ligne 3"),
            ("a.sql", "SELECT 1;\nSELECT (2;\n", "ligne 2"),
            ("a.yml", "a:\n\tb: 1\n", "ligne 2"),
        )
        for nom, code, ligne in cas:
            self.assertIn(ligne, self.controler(nom, code))


if __name__ == "__main__":
    unittest.main()
