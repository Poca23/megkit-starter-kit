import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.run import run


class RunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        deploy = self.root / "deploy"
        deploy.mkdir()
        config = {"commande_tests": "python3 -c 'print(42)'"}
        (deploy / "config.json").write_text(json.dumps(config), encoding="utf-8")

    def call(self, *args, **kwargs):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = run(*args, root=self.root, **kwargs)
        return result, output.getvalue()

    @patch("app.features.run.subprocess.run")
    def test_git_uses_short_branch_status(self, process):
        process.return_value.returncode = 0
        self.assertEqual(self.call("Git")[0], 0)
        self.assertEqual(process.call_args.args[0], ["git", "status", "-sb"])

    @patch("app.features.run.subprocess.run")
    def test_arbre_and_infos_use_absolute_module_from_any_project(self, process):
        process.return_value.returncode = 0
        self.call("Arbre")
        command = process.call_args.args[0]
        self.assertEqual(command[0], sys.executable)
        expected = Path(__file__).resolve().parents[1] / "app/megkit.py"
        self.assertEqual(Path(command[1]), expected)
        self.assertEqual(command[2:], ["tree"])
        self.call("Infos")
        self.assertEqual(process.call_args.args[0][2:], ["status"])

    @patch("app.features.run.subprocess.run")
    def test_test_terminal_and_requested_shell(self, process):
        process.return_value.returncode = 0
        with patch.dict("os.environ", {"SHELL": "/bin/zsh"}):
            self.assertEqual(self.call("Tests", shell=True)[0], 0)
        self.assertEqual(process.call_count, 2)
        first, second = process.call_args_list
        self.assertEqual(first.args[0], ["python3", "-c", "print(42)"])
        self.assertEqual(second.args[0], ["/bin/zsh"])

    @patch("app.features.run.subprocess.run")
    def test_all_excludes_long_running_service_processes(self, process):
        process.return_value.returncode = 0
        config = {
            "version": 1,
            "terminals": ["Serveur", "Base de données"],
            "commands": {"Serveur": "true", "Base de données": "true"},
        }
        (self.root / "terminals.json").write_text(json.dumps(config), encoding="utf-8")
        with patch("app.features.run._execute", return_value=0) as execute:
            self.call("all")
        names = [call.args[2] for call in execute.call_args_list]
        self.assertEqual(names, ["Arbre", "Infos", "Git", "Tests"])

    def test_unknown_name_is_rejected(self):
        result, output = self.call("unknown")
        self.assertEqual(result, 2)
        self.assertIn("Terminal inconnu", output)

    def test_missing_test_configuration_is_reported(self):
        (self.root / "deploy" / "config.json").unlink()
        result, output = self.call("Tests")
        self.assertEqual(result, 1)
        self.assertIn("commande_tests", output)

    @patch("app.features.run.subprocess.run")
    def test_windows_test_command_uses_python_launcher(self, process):
        process.return_value.returncode = 0
        self.assertEqual(self.call("Tests", platform="windows")[0], 0)
        self.assertEqual(process.call_args.args[0][0], "py")


if __name__ == "__main__":
    unittest.main()
