import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.features.theme_uninstall import uninstall

MODULE = "app.features.theme_uninstall."


@patch(MODULE + "shutil.which", return_value="code")
@patch(MODULE + "backup")
@patch(MODULE + "run_code")
class ThemeUninstallTests(unittest.TestCase):
    @patch(MODULE + "installed", return_value=None)
    def test_absent(self, installed, run, backup, which):
        self.assertEqual(uninstall(), 0)
        run.assert_not_called()

    @patch("builtins.input", return_value="non")
    @patch(MODULE + "installed", return_value=Path("theme"))
    def test_wrong_name(self, installed, ask, run, backup, which):
        self.assertEqual(uninstall(), 0)
        run.assert_not_called()

    @patch("builtins.input", side_effect=["o", "megkit-theme"])
    @patch(MODULE + "installed", return_value=Path("theme"))
    def test_uninstall(self, installed, ask, run, backup, which):
        run.return_value = 0
        self.assertEqual(uninstall(), 0)
        backup.assert_called_once_with()
        run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
