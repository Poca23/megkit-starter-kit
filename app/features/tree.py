"""Affiche une arborescence locale sans suivre les liens symboliques."""

import sys
from pathlib import Path

EXCLUDED = {
    "node_modules",
    ".git",
    "__pycache__",
    "dist",
    "build",
    ".venv",
    ".idea",
    ".vscode",
}
BLUE = "\033[1;34m"
RESET = "\033[0m"


def show_tree(root=None):
    """Affiche l'arborescence comme la commande tree."""
    base = Path(root or ".")
    directories = files = 0
    color = sys.stdout.isatty()
    print(".")

    def visit(folder, prefix):
        nonlocal directories, files
        try:
            entries = sorted(folder.iterdir(), key=lambda p: p.name.casefold())
        except OSError:
            return
        entries = [
            e for e in entries if not e.name.startswith(".") and e.name not in EXCLUDED
        ]
        for index, entry in enumerate(entries):
            last = index == len(entries) - 1
            directory = entry.is_dir() and not entry.is_symlink()
            name = f"{BLUE}{entry.name}{RESET}" if directory and color else entry.name
            print(prefix + ("└── " if last else "├── ") + name)
            if directory:
                directories += 1
                visit(entry, prefix + ("    " if last else "│   "))
            else:
                files += 1

    visit(base, "")
    print(
        f"{directories} director{'y' if directories == 1 else 'ies'}, "
        f"{files} file{'' if files == 1 else 's'}"
    )
    return 0
