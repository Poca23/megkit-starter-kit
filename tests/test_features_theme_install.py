import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.features.theme_install import install

MODULE = "app.features.theme_install."


@patch(MODULE + "shutil.which", return_value="code")
@patch(MODULE + "subprocess.run")
class ThemeInstallTests(unittest.TestCase):
    @patch(MODULE + "state", return_value="à jour")
    def test_up_to_date(self, state, run, which):
        self.assertEqual(install(), 0)
        run.assert_not_called()

    @patch("builtins.input", return_value="n")
    @patch(MODULE + "state", return_value="non installé")
    def test_refused(self, state, ask, run, which):
        self.assertEqual(install(), 0)
        run.assert_not_called()

    @patch("builtins.input", return_value="o")
    @patch(MODULE + "state", return_value="différent")
    def test_backup_then_install(self, state, ask, run, which):
        run.return_value.returncode = 0
        with tempfile.TemporaryDirectory() as temporary:
            old = Path(temporary) / "theme"
            old.mkdir()
            backups = Path(temporary) / "backups"
            with (
                patch(MODULE + "installed", return_value=old),
                patch(MODULE + "BACKUPS", backups),
            ):
                self.assertEqual(install(), 0)
            self.assertEqual(len(list(backups.iterdir())), 1)
        run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
