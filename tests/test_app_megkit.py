import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.megkit import main


class MegkitEntryPointTests(unittest.TestCase):
    def test_no_arguments_print_usage_and_return_two(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = main([])
        self.assertEqual(result, 2)
        self.assertEqual(output.getvalue(), "Usage : python3 app/megkit.py status\n")


if __name__ == "__main__":
    unittest.main()
