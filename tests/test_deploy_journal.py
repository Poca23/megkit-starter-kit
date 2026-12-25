import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deploy"))
from journal import journaliser


class TestJournal(unittest.TestCase):
    def test_ajoute_une_ligne_par_controle(self):
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier, ".megkit", "journal.log")
            journaliser([], fichier)
            journaliser(["verifier_tests"], fichier)
            lignes = fichier.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lignes), 2)
        projet = Path(__file__).resolve().parents[1].name
        self.assertIn(f" {projet} ", lignes[0])
        self.assertTrue(lignes[0].endswith(" OK"))
        self.assertTrue(lignes[1].endswith(" ÉCHEC verifier_tests"))


if __name__ == "__main__":
    unittest.main()
