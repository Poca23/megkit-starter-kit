import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.terminal_files import confirm_and_write


class TerminalFilesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = self.root / "terminals.json"
        self.target = self.root / ".vscode" / "tasks.json"

    def call(self, answer, changed=True, has_config=False):
        return confirm_and_write(
            self.config,
            self.target,
            changed,
            changed,
            '{"version": 1}\n',
            "generated\n",
            has_config,
            lambda _: answer,
        )

    def test_declined_confirmation_writes_nothing(self):
        self.assertEqual(self.call("n"), 1)
        self.assertFalse(self.config.exists())
        self.assertFalse(self.target.exists())

    def test_eof_or_interrupt_aborts_before_writing(self):
        for error in (EOFError, KeyboardInterrupt):
            with self.subTest(error=error):
                self.assertEqual(
                    confirm_and_write(
                        self.config,
                        self.target,
                        True,
                        True,
                        "new config",
                        "new tasks",
                        False,
                        lambda _: (_ for _ in ()).throw(error()),
                    ),
                    1,
                )
                self.assertFalse(self.config.exists())
                self.assertFalse(self.target.exists())

    def test_confirmation_writes_files_and_preserves_backups(self):
        self.config.write_text("old config", encoding="utf-8")
        self.target.parent.mkdir()
        self.target.write_text("old tasks", encoding="utf-8")
        self.assertEqual(self.call("o", has_config=True), 0)
        self.assertEqual(self.config.read_text(encoding="utf-8"), '{"version": 1}\n')
        self.assertEqual(self.target.read_text(encoding="utf-8"), "generated\n")
        self.assertEqual(self.config.with_suffix(".json.bak").read_text(), "old config")
        self.assertEqual(self.target.with_suffix(".json.bak").read_text(), "old tasks")

    def test_unchanged_files_do_not_prompt_or_write(self):
        self.assertEqual(self.call("n", changed=False), 0)
        self.assertFalse(self.config.exists())
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
