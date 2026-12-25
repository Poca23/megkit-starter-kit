import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.features.registry import save
from app.features.edit import edit


class EditTests(unittest.TestCase):
    def test_edit_name_only_and_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder, registry = root / "projet", root / "reg.json"
            folder.mkdir()
            original = [{"name": "Avant", "path": str(folder)}]
            save(registry, original)
            with contextlib.redirect_stdout(io.StringIO()):
                result = edit(folder, "Après", registry, lambda _: "o")
            self.assertEqual(result, 0)
            self.assertEqual(
                json.loads(registry.read_text()),
                [{"name": "Après", "path": str(folder)}],
            )
            self.assertEqual(
                json.loads(registry.with_suffix(".json.bak").read_text()), original
            )

    def test_refusal_eof_unknown_and_empty_name_do_not_write(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder, registry = root / "projet", root / "reg.json"
            folder.mkdir()
            save(registry, [{"name": "Avant", "path": str(folder)}])
            original = registry.read_bytes()

            def eof(_):
                raise EOFError

            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(edit(folder, "Après", registry, lambda _: "n"), 1)
                self.assertEqual(edit(folder, "Après", registry, eof), 1)
                self.assertEqual(
                    edit(root / "absent", "Après", registry, lambda _: "o"), 1
                )
                self.assertEqual(edit(folder, "", registry, lambda _: "o"), 1)
            self.assertEqual(registry.read_bytes(), original)
            self.assertFalse(registry.with_suffix(".json.bak").exists())

    def test_existing_display_names_remain_allowed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first, second, registry = root / "one", root / "two", root / "reg.json"
            first.mkdir()
            second.mkdir()
            save(
                registry,
                [
                    {"name": "Used", "path": str(first)},
                    {"name": "Other", "path": str(second)},
                ],
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(edit(second, "Used", registry, lambda _: "o"), 0)
            self.assertEqual(json.loads(registry.read_text())[1]["name"], "Used")


if __name__ == "__main__":
    unittest.main()
