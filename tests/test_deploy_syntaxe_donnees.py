import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deploy"))
from syntaxe_donnees import verifier_donnees


class TestDonnees(unittest.TestCase):
    def controler(self, nom, code):
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier, nom)
            fichier.write_text(code, encoding="utf-8")
            return verifier_donnees(fichier)

    def test_correct(self):
        self.assertIsNone(self.controler("a.json", '{"a": 1}\n'))
        self.assertIsNone(self.controler("a.xml", "<a><b/></a>\n"))
        self.assertIsNone(self.controler("a.toml", "a = 1\n"))
        self.assertIsNone(self.controler("a.txt", "{\n"))

    def test_incorrect(self):
        cas = (
            ("a.json", '{\n"a": x\n}\n', "ligne 2"),
            ("a.xml", "<a>\n<b>\n</a>\n", "ligne 3"),
            ("a.toml", "a = 1\nb =\n", "ligne 2"),
        )
        for nom, code, ligne in cas:
            self.assertIn(ligne, self.controler(nom, code))


if __name__ == "__main__":
    unittest.main()
