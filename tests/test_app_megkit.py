import contextlib
import io
import sys
import tempfile
import unittest
import tomllib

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
            with (
                patch("pathlib.Path.home", return_value=home),
                patch("builtins.input", return_value="o"),
                contextlib.redirect_stdout(output),
            ):
                self.assertEqual(main(["workspace", "add", str(home)]), 0)
                self.assertEqual(main(["workspace", "list"]), 0)
            self.assertTrue((home / ".megkit" / "workspaces.json").is_file())
            self.assertIn(home.name, output.getvalue())

    @patch("app.megkit.theme_status", return_value=0)
    def test_theme_status_dispatch(self, action):
        self.assertEqual(main(["theme", "status"]), 0)
        action.assert_called_once_with()

    @patch("app.megkit.theme_install", return_value=0)
    def test_theme_install_dispatch(self, action):
        self.assertEqual(main(["theme", "install"]), 0)
        action.assert_called_once_with()

    @patch("app.megkit.theme_uninstall", return_value=0)
    def test_theme_uninstall_dispatch(self, action):
        self.assertEqual(main(["theme", "uninstall"]), 0)
        action.assert_called_once_with()

    @patch("app.megkit.show_tree", return_value=0)
    def test_tree_dispatch(self, show):
        self.assertEqual(main(["tree"]), 0)
        show.assert_called_once_with()

    @patch("app.megkit.generate_terminals", return_value=0)
    def test_terminals_generate_dispatches(self, generate):
        self.assertEqual(main(["terminals", "generate"]), 0)
        generate.assert_called_once_with()

    @patch("app.megkit.run_terminal", return_value=0)
    def test_terminals_run_dispatches(self, run_terminal):
        self.assertEqual(main(["terminals", "run", "Tests", "--shell"]), 0)
        run_terminal.assert_called_once_with("Tests", shell=True)

    def test_short_commands_are_declared(self):
        with (Path(__file__).resolve().parents[1] / "pyproject.toml").open(
            "rb"
        ) as file:
            scripts = tomllib.load(file)["project"]["scripts"]
        self.assertEqual(
            scripts, {"megkit": "app.megkit:main", "meg": "app.megkit:main"}
        )


if __name__ == "__main__":
    unittest.main()
