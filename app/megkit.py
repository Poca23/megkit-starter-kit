"""MEGKit command entry point."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.features.status import status


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments == ["status"]:
        return status()
    print("Usage : python3 app/megkit.py status")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
