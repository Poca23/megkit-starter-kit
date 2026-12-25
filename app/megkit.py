"""MEGKit command entry point."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.features.status import status
from app.features.workspace import add, list_workspaces
from app.features.remove import remove
from app.features.open import open_workspace

USAGE = "Usage : python3 app/megkit.py status | workspace list | workspace add|open|remove <dossier>"


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments == ["status"]:
        return status()
    if len(arguments) == 3 and arguments[:2] == ["workspace", "add"]:
        return add(arguments[2])
    if arguments == ["workspace", "list"]:
        return list_workspaces()
    if len(arguments) == 3 and arguments[:2] == ["workspace", "remove"]:
        return remove(arguments[2])
    if len(arguments) == 3 and arguments[:2] == ["workspace", "open"]:
        return open_workspace(arguments[2])
    print(USAGE)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
