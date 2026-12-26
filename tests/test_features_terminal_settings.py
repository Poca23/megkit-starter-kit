import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.terminals import generate


class TerminalSettingsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def call(self, *args, **kwargs):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = generate(self.root, *args, **kwargs)
        return result, output.getvalue()

    def test_yes_generates_settings_and_replaces_backup(self):
        target = self.root / ".vscode" / "settings.json"
        target.parent.mkdir()
        target.write_text('{"foreign": true}\n', encoding="utf-8")
        backup = target.with_suffix(".json.bak")
        backup.write_text("older backup", encoding="utf-8")
        answers = iter(["", "", "o", "o"])
        result, output = self.call(confirm=lambda _: next(answers), platform="linux")
        self.assertEqual(result, 0)
        self.assertIn(str(target), output)
        self.assertEqual(backup.read_text(encoding="utf-8"), '{"foreign": true}\n')
        text = target.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("// Réglages MEGKit générés"))
        settings = json.loads(text.split("\n", 1)[1])
        self.assertEqual(settings["workbench.colorTheme"], "MEGKit Dark")
        self.assertNotIn("java.jdt.ls.java.home", settings)
        self.assertNotIn("remote.SSH.remotePlatform", settings)

    def test_default_no_preserves_existing_settings(self):
        target = self.root / ".vscode" / "settings.json"
        target.parent.mkdir()
        target.write_text('{"local": true}\n', encoding="utf-8")
        answers = iter(["", "", "", "o"])
        result, output = self.call(confirm=lambda _: next(answers), platform="linux")
        self.assertEqual(result, 0)
        self.assertNotIn(str(target), output)
        self.assertEqual(target.read_text(encoding="utf-8"), '{"local": true}\n')
        self.assertFalse(target.with_suffix(".json.bak").exists())

    def test_unchanged_settings_are_not_rewritten(self):
        answers = iter(["", "", "o", "o"])
        self.call(confirm=lambda _: next(answers), platform="linux")
        target = self.root / ".vscode" / "settings.json"
        original = target.read_text(encoding="utf-8")
        answers = iter(["", "", "o"])
        result, output = self.call(confirm=lambda _: next(answers), platform="linux")
        self.assertEqual(result, 0)
        self.assertEqual(target.read_text(encoding="utf-8"), original)
        self.assertIn("déjà à jour", output)


if __name__ == "__main__":
    unittest.main()
