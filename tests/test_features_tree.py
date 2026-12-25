import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.features.tree import show_tree


class TreeTests(unittest.TestCase):
    def test_sorted_tree_skips_hidden_and_excluded(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ("zeta", "Alpha", ".hidden", "node_modules"):
                (root / name).mkdir()
            (root / "Alpha" / "file.txt").touch()
            (root / "bravo.txt").touch()
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(show_tree(root), 0)
            self.assertEqual(
                output.getvalue().splitlines(),
                [
                    ".",
                    "├── Alpha",
                    "│   └── file.txt",
                    "├── bravo.txt",
                    "└── zeta",
                    "2 directories, 2 files",
                ],
            )


if __name__ == "__main__":
    unittest.main()
