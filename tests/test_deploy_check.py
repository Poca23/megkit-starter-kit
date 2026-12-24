import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deploy"))
import check

CONTROLES = (
    "verifier_longueur",
    "verifier_syntaxe",
    "verifier_tests_presents",
    "verifier_tests",
    "verifier_empreintes",
)


class TestCheck(unittest.TestCase):
    def lancer(self, en_echec=None):
        for nom in CONTROLES:
            resultat = "erreur" if nom == en_echec else None
            remplacement = patch.object(
                check, nom, autospec=True, return_value=resultat
            )
            remplacement.start()
            self.addCleanup(remplacement.stop)
        with patch.object(check, "journaliser") as journal:
            with redirect_stdout(io.StringIO()):
                code = check.main()
        return code, journal.call_args.args[0]

    def test_tout_passe(self):
        self.assertEqual(self.lancer(), (0, []))

    def test_un_echec_bloque(self):
        self.assertEqual(self.lancer("verifier_tests"), (1, ["verifier_tests"]))


if __name__ == "__main__":
    unittest.main()
