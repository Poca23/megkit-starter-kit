import contextlib
import io
import json
import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.disable import disable
from app.features.tasks import HEADER


class DisableTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = self.root / "terminals.json"
        self.tasks = self.root / ".vscode" / "tasks.json"
        self.original = {
            "version": 1,
            "terminals": ["Git", "Serveur"],
            "commands": {"Serveur": "python -m http.server"},
        }
        self.config.write_text(json.dumps(self.original), encoding="utf-8")
        self.tasks.parent.mkdir()
        self.tasks.write_text(HEADER + "\n{}\n", encoding="utf-8")

    def call_disable(self, answers):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = disable(self.root, confirm=lambda _: next(answers))
        return result, output.getvalue()

    def test_keep_removes_generated_tasks_and_replaces_backup(self):
        backup = self.tasks.with_suffix(".json.bak")
        backup.write_text("stale", encoding="utf-8")
        result, output = self.call_disable(iter(["1", "o"]))
        self.assertEqual(result, 0)
        self.assertFalse(self.tasks.exists())
        self.assertEqual(backup.read_text(encoding="utf-8"), HEADER + "\n{}\n")
        self.assertEqual(json.loads(self.config.read_text()), self.original)
        self.assertIn("remplacera l’ancienne", output)

    def test_delete_removes_service_commands_and_tasks(self):
        result, _ = self.call_disable(iter(["2", "o", "Terminaux"]))
        config = json.loads(self.config.read_text(encoding="utf-8"))
        self.assertEqual(result, 0)
        self.assertEqual(config, {"version": 1, "terminals": ["Git"]})
        self.assertFalse(self.tasks.exists())

    def test_wrong_retyped_name_writes_nothing(self):
        config_before, tasks_before = self.config.read_bytes(), self.tasks.read_bytes()
        result, output = self.call_disable(iter(["2", "o", "terminaux"]))
        self.assertEqual(result, 1)
        self.assertEqual(self.config.read_bytes(), config_before)
        self.assertEqual(self.tasks.read_bytes(), tasks_before)
        self.assertIn("aucune écriture", output)

    def test_interrupt_while_retyping_writes_nothing(self):
        for interruption in (KeyboardInterrupt(), EOFError()):
            config_before, tasks_before = (
                self.config.read_bytes(),
                self.tasks.read_bytes(),
            )
            result, output = self.call_disable(iter(["2", "o", interruption]))
            self.assertEqual(result, 1)
            self.assertEqual(self.config.read_bytes(), config_before)
            self.assertEqual(self.tasks.read_bytes(), tasks_before)
            self.assertFalse(self.config.with_suffix(".json.bak").exists())
            self.assertFalse(self.tasks.with_suffix(".json.bak").exists())
            self.assertIn("aucune écriture", output)

    def test_enter_cancels_without_writing(self):
        before = self.config.read_bytes()
        result, output = self.call_disable(iter([""]))
        self.assertEqual(result, 0)
        self.assertEqual(self.config.read_bytes(), before)
        self.assertIn("Aucune action", output)

    def test_foreign_tasks_are_preserved_and_no_action_is_clean(self):
        self.tasks.write_text('{"foreign": true}\n', encoding="utf-8")
        result, output = self.call_disable(iter(["1", "o"]))
        self.assertEqual(result, 0)
        self.assertEqual(self.tasks.read_text(), '{"foreign": true}\n')
        self.assertIn("Rien à désactiver", output)

    def test_cancel_confirmation_and_interrupt_write_nothing(self):
        before = self.config.read_bytes()
        result, _ = self.call_disable(iter(["2", "n"]))
        self.assertEqual(result, 1)
        self.assertEqual(self.config.read_bytes(), before)
        with contextlib.redirect_stdout(io.StringIO()):
            result = disable(
                self.root, confirm=lambda _: (_ for _ in ()).throw(KeyboardInterrupt)
            )
        self.assertEqual(result, 1)
