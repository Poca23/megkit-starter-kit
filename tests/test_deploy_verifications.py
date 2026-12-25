import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deploy"))
import verifications


class TestVerifications(unittest.TestCase):
    def test_fichier_trop_long(self):
        with tempfile.TemporaryDirectory() as dossier:
            Path(dossier, "long.py").write_text("a = 1\nb = 2\n", encoding="utf-8")
            reglages = {"sources": [dossier], "extensions": [".py"], "limite": 1}
            with patch.dict(verifications.CFG, reglages):
                erreur = verifications.verifier_longueur()
        self.assertIn("fait 2 lignes", erreur)

    def test_syntaxe_cassee(self):
        with tempfile.TemporaryDirectory() as dossier:
            Path(dossier, "casse.py").write_text("if x\n", encoding="utf-8")
            with patch.dict(verifications.CFG, {"sources": [dossier]}):
                self.assertIn("SyntaxError", verifications.verifier_syntaxe())

    def test_syntaxe_ignore_autre_langage(self):
        with tempfile.TemporaryDirectory() as dossier:
            Path(dossier, "ok.js").write_text("const a = 1;\n", encoding="utf-8")
            config = {"sources": [dossier], "extensions": [".py", ".js"]}
            with patch.dict(verifications.CFG, config):
                self.assertIsNone(verifications.verifier_syntaxe())


if __name__ == "__main__":
    unittest.main()
