import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.megkit import USAGE, main


class MegkitEntryPointTests(unittest.TestCase):
    def test_unknown_arguments_print_usage(self):
        for arguments in ([], ["workspace", "inconnu", "x"]):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(arguments), 2)
            self.assertEqual(output.getvalue(), USAGE + "\n")

    def test_workspace_add_and_list(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            output = io.StringIO()
            with patch("pathlib.Path.home", return_value=home), patch(
                "builtins.input", return_value="o"
            ), contextlib.redirect_stdout(output):
                self.assertEqual(main(["workspace", "add", str(home)]), 0)
                self.assertEqual(main(["workspace", "list"]), 0)
            self.assertTrue((home / ".megkit" / "workspaces.json").is_file())
            self.assertIn(home.name, output.getvalue())


if __name__ == "__main__":
    unittest.main()
