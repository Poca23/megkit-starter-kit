import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.features.create import create


class CreateTests(unittest.TestCase):
    def test_create_registers_and_refuses_existing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target, registry = root / "nouveau", root / "reg.json"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(create(target, registry, lambda _: "o"), 0)
                original = registry.read_bytes()
                self.assertEqual(create(target, registry, lambda _: "o"), 1)
            self.assertTrue(target.is_dir())
            self.assertEqual(
                json.loads(original), [{"name": "nouveau", "path": str(target)}]
            )
            self.assertEqual(registry.read_bytes(), original)

    def test_refusal_and_eof_do_not_create_or_write(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target, registry = root / "nouveau", root / "reg.json"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(create(target, registry, lambda _: "n"), 1)
                self.assertEqual(
                    create(
                        target, registry, lambda _: (_ for _ in ()).throw(EOFError())
                    ),
                    1,
                )
            self.assertFalse(target.exists())
            self.assertFalse(registry.exists())


if __name__ == "__main__":
    unittest.main()
