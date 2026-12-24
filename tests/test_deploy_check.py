import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deploy"))
import check


class TestCheck(unittest.TestCase):
    def test_syntaxe_cassee(self):
        with tempfile.TemporaryDirectory() as dossier:
            Path(dossier, "casse.py").write_text("if x\n", encoding="utf-8")
            with mock.patch.dict(check.CFG, {"sources": [dossier]}):
                self.assertIn("SyntaxError", check.verifier_syntaxe())

    def test_syntaxe_ignore_autre_langage(self):
        with tempfile.TemporaryDirectory() as dossier:
            Path(dossier, "ok.js").write_text("const a = 1;\n", encoding="utf-8")
            config = {"sources": [dossier], "extensions": [".py", ".js"]}
            with mock.patch.dict(check.CFG, config):
                self.assertIsNone(check.verifier_syntaxe())


if __name__ == "__main__":
    unittest.main()
