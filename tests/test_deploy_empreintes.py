import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deploy"))
from empreintes import verifier_empreintes, recalculer


class TestEmpreintes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "deploy").mkdir()
        (self.root / "deploy" / "core.py").write_bytes(b"x = 1\r\n")
        (self.root / "deploy" / "install-hook.sh").write_text(
            "#!/bin/sh\n", encoding="utf-8"
        )
        (self.root / "deploy" / "config.json").write_text("{}", encoding="utf-8")
        recalculer(self.root, confirmation="RECALCULER")

    def tearDown(self):
        self.tmp.cleanup()

    def test_crlf_lf_sont_equivalents(self):
        (self.root / "deploy" / "core.py").write_bytes(b"x = 1\n")
        self.assertIsNone(verifier_empreintes(self.root))

    def test_modification_absence_et_nouveau_fichier(self):
        (self.root / "deploy" / "core.py").write_text("x = 2\n", encoding="utf-8")
        (self.root / "deploy" / "nouveau.py").write_text("x = 3\n", encoding="utf-8")
        (self.root / "deploy" / "install-hook.sh").unlink()
        erreur = verifier_empreintes(self.root)
        for attendu in (
            "core.py",
            "modifié",
            "nouveau.py",
            "non enregistré",
            "install-hook.sh",
            "manquant",
            "Correction",
        ):
            self.assertIn(attendu, erreur)

    def test_recalcul_exige_confirmation_et_sauvegarde(self):
        manifeste = self.root / "deploy" / "empreintes.json"
        ancien = manifeste.read_bytes()
        (self.root / "deploy" / "core.py").write_text("x = 2\n", encoding="utf-8")
        self.assertIn("Confirmation requise", recalculer(self.root))
        self.assertEqual(manifeste.read_bytes(), ancien)
        recalculer(self.root, confirmation="RECALCULER")
        self.assertEqual(manifeste.with_suffix(".json.bak").read_bytes(), ancien)
        nouvel = manifeste.stat().st_mtime_ns
        recalculer(self.root, confirmation="RECALCULER")
        self.assertEqual(manifeste.stat().st_mtime_ns, nouvel)


class TestMarquage(unittest.TestCase):
    def test_fichiers_core_marques(self):
        deploy = Path(__file__).resolve().parent.parent / "deploy"
        core = [*deploy.glob("*.py"), deploy / "pre-push", deploy / "install-hook.sh"]
        for fichier in core:
            debut = fichier.read_text(encoding="utf-8").splitlines()[:2]
            self.assertIn("# Cœur MEGKit : ne pas modifier", debut, fichier.name)


if __name__ == "__main__":
    unittest.main()
