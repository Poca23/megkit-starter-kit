import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.features.theme_status import SOURCE, state


class ThemeStatusTests(unittest.TestCase):
    def test_states(self):
        with tempfile.TemporaryDirectory() as temporary:
            extensions = Path(temporary)
            self.assertEqual(state(extensions), "non installé")
            folder = extensions / "theme"
            shutil.copytree(SOURCE, folder)
            package = folder / "package.json"
            data = json.loads(package.read_text(encoding="utf-8"))
            name = f'{data["publisher"]}.{data["name"]}'
            entry = {"identifier": {"id": name}, "relativeLocation": "theme"}
            registry = extensions / "extensions.json"
            registry.write_text(json.dumps([entry]), encoding="utf-8")
            data["__metadata"] = {}
            package.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(state(extensions), "à jour")
            (folder / "themes" / "megkit-dark.json").write_text("{}")
            self.assertEqual(state(extensions), "différent")


if __name__ == "__main__":
    unittest.main()
