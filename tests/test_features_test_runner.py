import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.test_runner import run_tests


class TestRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "deploy").mkdir()

    def test_checks_run_after_failed_test_command(self):
        check = self.root / "deploy" / "check.py"
        check.touch()
        calls = []

        def execute(command, root, name):
            calls.append((command, root, name))
            return 1 if len(calls) == 1 else 0

        self.assertEqual(run_tests(["suite"], self.root, False, execute), 1)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1][0], [sys.executable, str(check)])

    def test_windows_uses_py_and_missing_check_is_skipped(self):
        check = self.root / "deploy" / "check.py"
        check.touch()
        calls = []
        execute = lambda command, *_: calls.append(command) or 0
        self.assertEqual(run_tests(["suite"], self.root, True, execute), 0)
        self.assertEqual(calls[1], ["py", str(check)])
        check.unlink()
        calls.clear()
        self.assertEqual(run_tests(["suite"], self.root, False, execute), 0)
        self.assertEqual(calls, [["suite"]])


if __name__ == "__main__":
    unittest.main()
