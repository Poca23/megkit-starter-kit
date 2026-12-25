import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.terminals import generate


class TerminalsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def call(self, *args, **kwargs):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = generate(self.root, *args, **kwargs)
        return result, output.getvalue()

    def test_generates_default_files_after_confirmation(self):
        result, _ = self.call(confirm=lambda _: "o", platform="linux")
        self.assertEqual(result, 0)
        self.assertTrue((self.root / "terminals.json").is_file())
        tasks = (self.root / ".vscode" / "tasks.json").read_text(encoding="utf-8")
        self.assertIn('"command": "megkit"', tasks)

    def test_invalid_configuration_has_expected_message(self):
        (self.root / "terminals.json").write_text("{bad", encoding="utf-8")
        result, output = self.call()
        self.assertEqual(result, 1)
        self.assertIn("Configuration invalide", output)

    def test_foreign_tasks_file_and_existing_backup_replace_on_one_confirmation(self):
        target = self.root / ".vscode" / "tasks.json"
        target.parent.mkdir()
        target.write_text('{"foreign": true}\n', encoding="utf-8")
        backup = target.with_suffix(".json.bak")
        backup.write_text("older backup", encoding="utf-8")
        (self.root / "terminals.json").write_text(
            json.dumps({"version": 1, "terminals": ["Git"]}), encoding="utf-8"
        )
        confirm = Mock(return_value="o")
        result, output = self.call(confirm=confirm, platform="linux")
        self.assertEqual(result, 0)
        confirm.assert_called_once()
        self.assertIn(str(backup), output)
        self.assertIn(str(target), output)
        self.assertEqual(backup.read_text(encoding="utf-8"), '{"foreign": true}\n')
        generated = json.loads(target.read_text(encoding="utf-8").split("\n", 1)[1])
        self.assertEqual(len(generated["tasks"]), 2)

    def test_old_config_prints_exact_migration_instruction(self):
        (self.root / "terminals.json").write_text(
            json.dumps({"version": 1, "terminals": ["Arbre", "Infos", "Git", "Shell"]}),
            encoding="utf-8",
        )
        _, output = self.call(confirm=lambda _: "n")
        self.assertIn(
            'ajoutez "Tests" à la liste "terminals" dans terminals.json.', output
        )

    def test_declining_confirmation_writes_nothing(self):
        result, _ = self.call(confirm=lambda _: "n")
        self.assertEqual(result, 1)
        self.assertFalse((self.root / "terminals.json").exists())


if __name__ == "__main__":
    unittest.main()
