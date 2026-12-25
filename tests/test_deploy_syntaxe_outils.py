import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deploy"))
from syntaxe_outils import verifier_outils


class TestOutils(unittest.TestCase):
    def controler(self, code, nom="a.sh"):
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier, nom)
            fichier.write_text(code, encoding="utf-8")
            return verifier_outils(fichier)

    @unittest.skipUnless(shutil.which("sh"), "sh absent")
    def test_shell(self):
        self.assertIsNone(self.controler("echo ok\n"))
        self.assertIn("ligne 2", self.controler("echo ok\nif then\n"))

    def test_outil_absent(self):
        with patch("shutil.which", return_value=None), patch("builtins.print") as avis:
            self.assertIsNone(self.controler("<?php (\n", "a.php"))
        avis.assert_called_once()


if __name__ == "__main__":
    unittest.main()
