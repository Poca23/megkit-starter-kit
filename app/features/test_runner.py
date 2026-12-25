"""Run the configured suite followed by MEGKit's deployment checks."""

import sys


def run_tests(command, root, windows, execute):
    result = execute(command, root, "Tests")
    check = root / "deploy" / "check.py"
    if check.is_file():
        check_command = ["py" if windows else sys.executable, str(check)]
        check_result = execute(check_command, root, "deploy/check.py")
        if check_result is None:
            return None
        result = result or check_result
    return result
