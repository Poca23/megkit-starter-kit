import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.features.registry import save
from app.features.replace import replace


class ReplaceTests(unittest.TestCase):
    def test_replace_path_after_move_and_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old, new, registry = root / "ancien", root / "nouveau", root / "reg.json"
            old.mkdir()
            old.rename(new)
            initial = [{"name": "Mon projet", "path": str(old)}]
            save(registry, initial)
            with contextlib.redirect_stdout(io.StringIO()):
                result = replace(old, new, registry, lambda _: "o")
            self.assertEqual(result, 0)
            self.assertEqual(
                json.loads(registry.read_text()),
                [{"name": "Mon projet", "path": str(new)}],
            )
            self.assertEqual(
                json.loads(registry.with_suffix(".json.bak").read_text()), initial
            )

    def test_refusal_eof_missing_and_registered_target_do_not_write(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old, new, registry = root / "old", root / "new", root / "reg.json"
            old.mkdir()
            new.mkdir()
            initial = [{"name": "old", "path": str(old)}]
            save(registry, initial)
            original = registry.read_bytes()

            def eof(_):
                raise EOFError

            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(replace(old, new, registry, lambda _: "n"), 1)
                self.assertEqual(replace(old, new, registry, eof), 1)
                self.assertEqual(
                    replace(old, root / "absent", registry, lambda _: "o"), 1
                )
                self.assertEqual(replace(old, old, registry, lambda _: "o"), 1)
                registry.write_text(
                    json.dumps(initial + [{"name": "other", "path": str(new)}])
                )
                self.assertEqual(replace(old, new, registry, lambda _: "o"), 1)
            registry.write_bytes(original)
            self.assertEqual(registry.read_bytes(), original)
            self.assertFalse(registry.with_suffix(".json.bak").exists())


if __name__ == "__main__":
    unittest.main()
