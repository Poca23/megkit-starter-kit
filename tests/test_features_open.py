import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.open import open_workspace


class OpenTests(unittest.TestCase):
    def test_only_registered_folder_is_opened(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary).resolve()
            registry = home / "registry.json"
            registry.write_text(
                json.dumps([{"name": "p", "path": str(home)}]), encoding="utf-8"
            )
            with contextlib.redirect_stdout(io.StringIO()), patch(
                "shutil.which", return_value="code"
            ), patch("subprocess.run") as run:
                run.return_value.returncode = 0
                self.assertEqual(open_workspace(home / "autre", registry), 1)
                run.assert_not_called()
                self.assertEqual(open_workspace(home, registry), 0)
                run.assert_called_once_with(["code", str(home)])


if __name__ == "__main__":
    unittest.main()
