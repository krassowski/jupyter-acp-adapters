"""Downloads codex-acp and pi-acp into their packages. Run it before you build the packages."""

import shutil
import sys
from pathlib import Path

from nodejs_wheel import npm

PACKAGES = Path(__file__).parent.parent / "packages"
CONTAINED = ["codex", "pi"]


def vendor(agent: str) -> None:
    adapter = PACKAGES / agent / "src" / f"jupyter_{agent}_acp" / "adapter"
    options = ["--omit=optional", "--ignore-scripts", "--no-audit", "--no-fund"]
    npm(["ci", *options], return_completed_process=True, cwd=adapter, check=True)
    # A wheel cannot contain the links in .bin. The npm launcher of Codex is not used and has no license file.
    for unused in (".bin", "@openai"):
        shutil.rmtree(adapter / "node_modules" / unused, ignore_errors=True)


for agent in sys.argv[1:] or CONTAINED:
    vendor(agent)
