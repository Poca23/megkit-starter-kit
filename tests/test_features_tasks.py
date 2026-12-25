import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.features.tasks import DEFAULT_CONFIG, build_tasks, is_valid


class TasksTests(unittest.TestCase):
    def test_config_validation(self):
        self.assertTrue(is_valid(DEFAULT_CONFIG))
        self.assertFalse(is_valid({"version": 1, "terminals": ["Tests", "Tests"]}))
        self.assertFalse(is_valid({"version": 2, "terminals": []}))
        self.assertFalse(is_valid({"version": 1, "terminals": [[]]}))

    def test_old_config_builds_only_its_tasks(self):
        config = {"version": 1, "terminals": ["Arbre", "Infos", "Git", "Shell"]}
        tasks = build_tasks(config, "linux")["tasks"]
        terminal_tasks = tasks[:-1]
        self.assertEqual(len(terminal_tasks), 4)
        self.assertEqual([task["command"] for task in terminal_tasks], ["megkit"] * 4)
        for task in terminal_tasks:
            self.assertEqual(task["type"], "process")
            self.assertEqual(
                task["presentation"],
                {
                    "panel": "dedicated",
                    "reveal": "always",
                    "focus": True,
                    "close": False,
                    "clear": True,
                },
            )
            self.assertEqual(task["problemMatcher"], [])
            self.assertEqual(task["runOptions"]["instancePolicy"], "terminateOldest")
        compound = tasks[-1]
        self.assertEqual(
            compound["dependsOn"],
            ["MEGKit — Arbre", "MEGKit — Infos", "MEGKit — Git"],
        )
        self.assertEqual(compound["dependsOrder"], "parallel")
        self.assertNotIn("runOptions", compound)

    def test_tasks_run_without_keeping_a_shell(self):
        tasks = build_tasks(DEFAULT_CONFIG, "linux")["tasks"][:-1]
        for task in tasks:
            name = task["label"].split("— ")[1]
            self.assertEqual(task["args"], ["terminals", "run", name])

    def test_each_terminal_has_its_own_color(self):
        tasks = build_tasks(DEFAULT_CONFIG, "linux")["tasks"][:-1]
        colors = [task["icon"]["color"] for task in tasks]
        self.assertEqual(len(set(colors)), len(tasks))
        for color in colors:
            self.assertTrue(color.startswith("terminal.ansi"))


if __name__ == "__main__":
    unittest.main()
