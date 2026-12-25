import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.remove import remove


class RemoveTests(unittest.TestCase):
    def test_remove_requires_name_and_only_changes_registry(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            folder = home / "projet"
            folder.mkdir()
            registry = home / "registry.json"
            backup = home / "registry.json.bak"
            item = {"name": "projet", "path": str(folder.resolve())}
            original = json.dumps([item]).encode("utf-8")
            registry.write_bytes(original)

            def run(target, *answers):
                replies = iter(answers)
                with contextlib.redirect_stdout(io.StringIO()):
                    return remove(target, registry, lambda _: next(replies))

            self.assertEqual(run(home / "autre"), 1)
            self.assertEqual(run(folder, "n"), 1)
            self.assertEqual(run(folder, "o", "incorrect"), 1)
            self.assertEqual(registry.read_bytes(), original)
            self.assertFalse(backup.exists())

            self.assertEqual(run(folder, "o", "projet"), 0)
            self.assertEqual(json.loads(registry.read_text(encoding="utf-8")), [])
            self.assertEqual(backup.read_bytes(), original)
            self.assertTrue(folder.is_dir())


if __name__ == "__main__":
    unittest.main()
