import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.commands import (
    _command,
    _config,
    _custom_command,
    _shell_command,
    _test_command,
)


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def output(self, function, *args):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            result = function(*args)
        return result, stream.getvalue()

    def test_config_reads_json_and_ignores_missing_or_invalid(self):
        path = self.root / "terminals.json"
        self.assertIsNone(_config(self.root))
        path.write_text('{"terminals": ["Git"]}', encoding="utf-8")
        self.assertEqual(_config(self.root), {"terminals": ["Git"]})
        path.write_text("{bad", encoding="utf-8")
        self.assertIsNone(_config(self.root))

    @patch("app.features.commands.shutil.which", return_value="/usr/bin/python3")
    def test_custom_command_splits_arguments_and_resolves_program(self, which):
        config = {"commands": {"Serveur": "python3 -c 'print(42)'"}}
        result = _custom_command("Serveur", config, False)
        self.assertEqual(result, ["/usr/bin/python3", "-c", "print(42)"])
        which.assert_called_once_with("python3")

    def test_custom_command_rejects_missing_command_and_bad_quotes(self):
        result, output = self.output(_custom_command, "Serveur", {}, False)
        self.assertIsNone(result)
        self.assertIn("Aucune commande configurée", output)
        result, output = self.output(
            _custom_command, "Serveur", {"commands": {"Serveur": "'bad"}}, False
        )
        self.assertIsNone(result)
        self.assertIn("guillemets", output)

    @patch("app.features.commands.shutil.which", return_value=None)
    def test_custom_command_reports_missing_executable(self, _which):
        result, output = self.output(
            _custom_command, "Serveur", {"commands": {"Serveur": "absent"}}, False
        )
        self.assertIsNone(result)
        self.assertIn("absent", output)

    def test_test_command_parses_config_and_adapts_windows_python(self):
        path = self.root / "deploy"
        path.mkdir()
        (path / "config.json").write_text(
            json.dumps({"commande_tests": "python3 -c 'print(42)'"}), encoding="utf-8"
        )
        expected = ["python3", "-c", "print(42)"]
        self.assertEqual(_test_command(self.root, False), expected)
        self.assertEqual(_test_command(self.root, True)[0], "py")

    def test_test_command_reports_missing_configuration(self):
        result, output = self.output(_test_command, self.root, False)
        self.assertIsNone(result)
        self.assertIn("commande_tests", output)

    def test_shell_selection_and_resolver(self):
        self.assertEqual(_shell_command(True), ["powershell.exe"])
        with patch.dict("os.environ", {"SHELL": "/bin/zsh"}):
            self.assertEqual(_shell_command(False), ["/bin/zsh"])
        git = _command("Git", self.root, None, False)
        self.assertEqual(git, ["git", "status", "-sb"])
        self.assertEqual(_command("Arbre", self.root, None, False)[2:], ["tree"])
        self.assertEqual(_command("Infos", self.root, None, False)[2:], ["status"])


if __name__ == "__main__":
    unittest.main()
