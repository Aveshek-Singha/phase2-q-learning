"""Launch the demo with the shared reader on a private import path."""
import os
import subprocess
import sys

from rules import DEMO_ENTRY, IMPORT_PATH, SHARED


def launch(arguments: tuple[str, ...]) -> int:
    paths = str(SHARED), os.environ.get(IMPORT_PATH, "")
    settings = {IMPORT_PATH: os.pathsep.join(filter(bool, paths))}
    command = (sys.executable, str(DEMO_ENTRY), *arguments)
    child = subprocess.run(command, env=os.environ | settings, check=False)
    return child.returncode


if __name__ == "__main__":
    raise SystemExit(launch(tuple(sys.argv[1:])))
