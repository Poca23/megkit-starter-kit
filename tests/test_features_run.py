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
        (self.root / "deploy").mkdir()
        (self.root / "deploy" / "config.json").write_text(
            json.dumps({"commande_tests": "python3 -c 'print(42)'"}), encoding="utf-8"
        )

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
        self.assertEqual(
            Path(command[1]), Path(__file__).resolve().parents[1] / "app/megkit.py"
        )
        self.assertEqual(command[2:], ["tree"])
        self.call("Infos")
        self.assertEqual(process.call_args.args[0][2:], ["status"])

    @patch("app.features.run.subprocess.run")
    def test_test_command_and_shell(self, process):
        process.return_value.returncode = 0
        with patch.dict("os.environ", {"SHELL": "/bin/zsh"}):
            self.assertEqual(self.call("Tests", shell=True)[0], 0)
        self.assertEqual(process.call_count, 2)
        self.assertEqual(
            process.call_args_list[0].args[0], ["python3", "-c", "print(42)"]
        )
        self.assertEqual(process.call_args_list[1].args[0], ["/bin/zsh"])

    @patch("app.features.run.subprocess.run")
    def test_windows_python3_maps_to_py(self, process):
        process.return_value.returncode = 0
        self.assertEqual(self.call("Tests", platform="windows")[0], 0)
        self.assertEqual(process.call_args.args[0][0], "py")

    def test_missing_test_configuration_is_reported(self):
        (self.root / "deploy" / "config.json").unlink()
        result, output = self.call("Tests")
        self.assertEqual(result, 1)
        self.assertIn("commande_tests", output)

    def test_unknown_name_is_rejected(self):
        result, output = self.call("unknown")
        self.assertEqual(result, 2)
        self.assertIn("Terminal inconnu", output)


if __name__ == "__main__":
    unittest.main()
