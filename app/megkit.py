"""MEGKit command entry point."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.features.create import create
from app.features.disable import disable as disable_terminals
from app.features.edit import edit
from app.features.open import open_workspace
from app.features.remove import remove
from app.features.replace import replace
from app.features.run import run as run_terminal
from app.features.status import status
from app.features.theme_install import install as theme_install
from app.features.theme_uninstall import uninstall as theme_uninstall
from app.features.theme_status import status as theme_status
from app.features.terminals import generate as generate_terminals
from app.features.tree import show_tree
from app.features.workspace import add, list_workspaces

USAGE = (
    "Usage : megkit status | theme status | theme install | theme uninstall | tree | terminals generate|disable|run <nom|all> [--shell] | "
    "workspace list | workspace add|create|open|remove <dossier> | "
    "workspace replace <ancien> <nouveau> | workspace edit <dossier> <nom>"
)


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments == ["status"]:
        return status()
    if arguments == ["theme", "status"]:
        return theme_status()
    if arguments == ["theme", "install"]:
        return theme_install()
    if arguments == ["theme", "uninstall"]:
        return theme_uninstall()
    if arguments == ["tree"]:
        return show_tree()
    if arguments == ["terminals", "generate"]:
        return generate_terminals()
    if arguments == ["terminals", "disable"]:
        return disable_terminals()
    if len(arguments) in (3, 4) and arguments[:2] == ["terminals", "run"]:
        shell = arguments[-1] == "--shell"
        if len(arguments) == 4 and not shell:
            return 2
        return run_terminal(arguments[2], shell=shell)
    if len(arguments) == 3 and arguments[:2] == ["workspace", "add"]:
        return add(arguments[2])
    if arguments == ["workspace", "list"]:
        return list_workspaces()
    if len(arguments) == 3 and arguments[:2] == ["workspace", "remove"]:
        return remove(arguments[2])
    if len(arguments) == 3 and arguments[:2] == ["workspace", "open"]:
        return open_workspace(arguments[2])
    if len(arguments) == 3 and arguments[:2] == ["workspace", "create"]:
        return create(arguments[2])
    if len(arguments) == 4 and arguments[:2] == ["workspace", "replace"]:
        return replace(arguments[2], arguments[3])
    if len(arguments) == 4 and arguments[:2] == ["workspace", "edit"]:
        return edit(arguments[2], arguments[3])
    print(USAGE)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
