import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.registry import load, save


class RegistryTests(unittest.TestCase):
    def test_save_load_backup_and_invalid(self):
        with tempfile.TemporaryDirectory() as temporary:
            registry = Path(temporary) / "registry.json"
            first = [{"name": "a", "path": "b"}]
            self.assertEqual(load(registry), [])
            save(registry, first)
            original = registry.read_bytes()
            save(registry, [])
            self.assertEqual(load(registry), [])
            self.assertEqual(
                (Path(temporary) / "registry.json.bak").read_bytes(), original
            )
            registry.write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                load(registry)


if __name__ == "__main__":
    unittest.main()
