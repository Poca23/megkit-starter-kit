"""Build VS Code tasks for configured MEGKit terminals."""

DEFAULT_CONFIG = {
    "version": 1,
    "terminals": ["Arbre", "Infos", "Git", "Tests", "Shell"],
}
HEADER = "// Généré, ne pas modifier à la main"
ICONS = {
    "Arbre": ("list-tree", "terminal.ansiBlue"),
    "Infos": ("info", "terminal.ansiCyan"),
    "Git": ("source-control", "terminal.ansiYellow"),
    "Shell": ("terminal", "terminal.ansiMagenta"),
    "Tests": ("beaker", "terminal.ansiGreen"),
    "Serveur": ("server", "terminal.ansiRed"),
    "Base de données": ("database", "terminal.ansiWhite"),
}
SERVICES = ("Serveur", "Base de données")
NAMES = tuple(ICONS)


def is_valid(config):
    names = config.get("terminals") if isinstance(config, dict) else None
    commands = config.get("commands", {}) if isinstance(config, dict) else None
    return (
        isinstance(config, dict)
        and set(config) <= {"version", "terminals", "commands"}
        and {"version", "terminals"} <= set(config)
        and config["version"] == 1
        and isinstance(names, list)
        and all(isinstance(name, str) for name in names)
        and len(names) == len(set(names))
        and set(names) <= set(NAMES)
        and isinstance(commands, dict)
        and set(commands) <= set(SERVICES)
        and all(isinstance(command, str) for command in commands.values())
    )


def build_tasks(config, platform=None):
    names, tasks = config["terminals"], []
    for name in names:
        icon, color = ICONS[name]
        task = {
            "label": f"MEGKit — {name}",
            "type": "process",
            "command": "megkit",
            "args": ["terminals", "run", name],
            "icon": {"id": icon, "color": color},
            "runOptions": {"instancePolicy": "terminateOldest"},
            "presentation": {
                "panel": "dedicated",
                "reveal": "always",
                "focus": True,
                "close": False,
                "clear": True,
            },
            "problemMatcher": [],
        }
        if name not in SERVICES:
            task["runOptions"]["runOn"] = "folderOpen"
        tasks.append(task)
    tasks.append(
        {
            "label": "MEGKit — Tout relancer",
            "dependsOn": [
                f"MEGKit — {name}" for name in names if name not in ("Shell", *SERVICES)
            ],
            "dependsOrder": "parallel",
            "group": {"kind": "build", "isDefault": True},
        }
    )
    return {"version": "2.0.0", "tasks": tasks}
