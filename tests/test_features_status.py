import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))

from app.features.status import status


class StatusTests(unittest.TestCase):
    def test_status_is_read_only_and_explains_missing_manifest(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "sample-project"
            root.mkdir()
            shutil.copytree(
                ROOT / "deploy",
                root / "deploy",
                ignore=shutil.ignore_patterns("__pycache__"),
            )
            (root / ".git").mkdir()
            (root / ".git" / "HEAD").write_text(
                "ref: refs/heads/feat/status\n", encoding="utf-8"
            )
            before = {
                p.relative_to(root).as_posix(): p.read_bytes()
                for p in root.rglob("*")
                if p.is_file()
            }
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = status(root)
            after = {
                p.relative_to(root).as_posix(): p.read_bytes()
                for p in root.rglob("*")
                if p.is_file()
            }
            self.assertEqual(result, 0)
            self.assertIn("Projet : sample-project", output.getvalue())
            self.assertIn("Branche : feat/status", output.getvalue())
            self.assertIn(
                "Configuration : deploy/config.json présente", output.getvalue()
            )
            self.assertIn("Empreintes CORE : conformes", output.getvalue())
            self.assertEqual(before, after)
            self.assertFalse(list(root.rglob("__pycache__")))

            for incomplete in (
                root.parent / "without-manifest",
                root.parent / "without-deploy",
            ):
                incomplete.mkdir()
                if incomplete.name == "without-manifest":
                    (incomplete / "deploy").mkdir()
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    result = status(incomplete)
                self.assertEqual(result, 1)
                self.assertIn("deploy/empreintes.json : manquant.", output.getvalue())
                self.assertIn(
                    "Pourquoi : aucune empreinte CORE enregistrée.", output.getvalue()
                )
                self.assertIn("Correction : lancez explicitement", output.getvalue())
                self.assertNotIn("Traceback", output.getvalue())
                self.assertFalse(list(incomplete.rglob("__pycache__")))


if __name__ == "__main__":
    unittest.main()
