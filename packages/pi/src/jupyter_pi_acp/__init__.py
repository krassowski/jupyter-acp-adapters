"""Runs pi-acp, the ACP adapter for Pi."""

import os
import shutil
import sys
from pathlib import Path

from ._node import run_script

ADAPTER = Path(__file__).parent / "adapter/node_modules/pi-acp/dist/index.js"


def main() -> None:
    if shutil.which("pi") is None:
        sys.exit(
            "pi-acp: Pi is not installed. Install it from https://github.com/earendil-works/pi/releases"
        )
    run_script(ADAPTER, dict(os.environ))
