import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deploy"))
from syntaxe import verifier


class TestSyntaxe(unittest.TestCase):
    def controler(self, code):
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier, "exemple.py")
            fichier.write_text(code, encoding="utf-8")
            return verifier(fichier)

    def test_code_correct(self):
        self.assertIsNone(self.controler("x = 1\n"))

    def test_code_incorrect(self):
        erreur = self.controler("x = 1\nif x\n")
        for attendu in ("exemple.py", "ligne 2", "if x", "SyntaxError", "Correction"):
            self.assertIn(attendu, erreur)


if __name__ == "__main__":
    unittest.main()
