import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.workspace import add, list_workspaces


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve()
        self.project = self.home / "projet"
        self.project.mkdir()
        self.registry = self.home / "registry.json"
        self.backup = self.home / "registry.json.bak"

    def run_quiet(self, function, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = function(*args)
        return result, output.getvalue()

    def add_yes(self, folder):
        return self.run_quiet(add, folder, self.registry, lambda _: "o")

    def test_add_then_list_flags_missing(self):
        self.assertEqual(self.add_yes(self.project)[0], 0)
        data = json.loads(self.registry.read_text(encoding="utf-8"))
        self.assertEqual(data, [{"name": "projet", "path": str(self.project)}])
        self.project.rename(self.home / "renomme")
        result, text = self.run_quiet(list_workspaces, self.registry)
        self.assertEqual(result, 0)
        self.assertIn("manquant", text)

    def test_refusal_writes_nothing(self):
        result, _ = self.run_quiet(add, self.project, self.registry, lambda _: "n")
        self.assertEqual(result, 1)
        with patch("builtins.input", side_effect=EOFError):
            self.assertEqual(self.run_quiet(add, self.project, self.registry)[0], 1)
        self.assertFalse(self.registry.exists())

    def test_duplicate_is_not_rewritten_and_change_is_backed_up(self):
        self.add_yes(self.project)
        original = self.registry.read_bytes()
        self.assertEqual(self.add_yes(self.project)[0], 0)
        self.assertEqual(self.registry.read_bytes(), original)
        self.assertFalse(self.backup.exists())
        second = self.home / "deux"
        second.mkdir()
        self.add_yes(second)
        self.assertEqual(self.backup.read_bytes(), original)

    def test_invalid_registry_is_not_modified(self):
        for content, line in (("{\n bad", "ligne 2"), ("{}", "ligne 1")):
            self.registry.write_text(content, encoding="utf-8")
            result, text = self.add_yes(self.project)
            self.assertEqual(result, 1)
            self.assertIn(line, text)
            self.assertIn("Correction", text)
            self.assertEqual(self.registry.read_text(encoding="utf-8"), content)


if __name__ == "__main__":
    unittest.main()
