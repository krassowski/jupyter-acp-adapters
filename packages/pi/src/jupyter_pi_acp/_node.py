"""Runs a script with the Node.js of nodejs-wheel-binaries. Each package has a copy of this file."""

import os
import subprocess
import sys
from pathlib import Path
from typing import NoReturn

from nodejs_wheel.executable import ROOT_DIR

NODE = Path(ROOT_DIR) / ("node.exe" if os.name == "nt" else "bin/node")


def run_script(script: Path, env: dict[str, str]) -> NoReturn:
    command = [str(NODE), str(script), *sys.argv[1:]]
    if os.name == "nt":
        sys.exit(subprocess.run(command, env=env, check=False).returncode)
    # Node.js replaces this process, so that signals from Jupyter AI reach the adapter.
    os.execve(command[0], command, env)
