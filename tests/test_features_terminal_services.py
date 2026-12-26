import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.terminals import generate


class TerminalServicesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def call(self, *args, **kwargs):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = generate(self.root, *args, **kwargs)
        return result, output.getvalue()

    def test_prompts_services_and_persists_commands_only_after_confirmation(self):
        answers = iter(["python3 -m http.server", "", "", "o"])
        prompts = []

        def confirm(prompt):
            prompts.append(prompt)
            return next(answers)

        result, output = self.call(confirm=confirm)
        config = json.loads((self.root / "terminals.json").read_text(encoding="utf-8"))
        self.assertEqual(result, 0)
        self.assertEqual(
            prompts[:2],
            [
                "Commande pour Serveur (Entrée pour ignorer) : ",
                "Commande pour Base de données (Entrée pour ignorer) : ",
            ],
        )
        self.assertEqual(config["commands"]["Serveur"], "python3 -m http.server")
        self.assertNotIn("Base de données", config["terminals"])
        self.assertIn("python3 -m http.server", output)

    def test_interrupting_service_prompt_aborts_without_writing(self):
        def interrupt(_):
            raise KeyboardInterrupt

        result, output = self.call(confirm=interrupt)
        self.assertEqual(result, 1)
        self.assertIn("Annulé : aucune écriture.", output)
        self.assertFalse((self.root / "terminals.json").exists())

    def test_declined_service_commands_do_not_change_existing_config(self):
        original = {
            "version": 1,
            "terminals": ["Serveur"],
            "commands": {"Serveur": "old --safe"},
        }
        (self.root / "terminals.json").write_text(
            json.dumps(original), encoding="utf-8"
        )
        answers = iter(["", "", "", "n"])
        result, output = self.call(confirm=lambda _: next(answers))
        self.assertEqual(result, 1)
        self.assertEqual(
            json.loads((self.root / "terminals.json").read_text(encoding="utf-8")),
            original,
        )
        self.assertIn("old --safe", output)


if __name__ == "__main__":
    unittest.main()
