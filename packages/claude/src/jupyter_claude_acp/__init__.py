"""Installs claude-agent-acp, the ACP adapter for Claude Code, from npm and runs it.

The adapter is not part of this package because it contains the Claude Agent SDK,
which is under Anthropic's commercial terms.
"""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from jupyter_core.paths import jupyter_data_dir
from nodejs_wheel import npm

from ._node import run_script

PINNED = Path(__file__).parent / "adapter"
ENTRY = "node_modules/@agentclientprotocol/claude-agent-acp/dist/index.js"


def adapter_folder() -> Path:
    """One folder for each lock file, so that an update never changes an adapter that runs."""
    lock = hashlib.sha256((PINNED / "package-lock.json").read_bytes()).hexdigest()[:16]
    return Path(jupyter_data_dir()) / "claude-agent-acp" / lock


def install() -> Path:
    """The adapter's script, which npm installs if it is missing."""
    folder = adapter_folder()
    if (folder / ENTRY).is_file():
        return folder / ENTRY
    print("claude-agent-acp: installing the adapter from npm (5 MB)", file=sys.stderr)
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        dir=folder.parent, prefix=".install-"
    ) as temporary:
        target = Path(temporary) / "adapter"
        target.mkdir()
        for name in ("package.json", "package-lock.json"):
            shutil.copy(PINNED / name, target)
        # The optional packages are copies of Claude Code, and the user has one.
        # The adapter does not load the peer packages, and Windows needs a minute
        # or more to write their 8,000 files.
        options = [
            "--omit=optional",
            "--omit=peer",
            "--ignore-scripts",
            "--no-audit",
            "--no-fund",
        ]
        # Standard output carries the protocol, so npm writes to standard error.
        npm(
            ["ci", *options],
            return_completed_process=True,
            cwd=target,
            stdout=sys.stderr,
            check=True,
        )
        try:
            target.rename(folder)
        except OSError:
            # Another process can have installed the same version in the meantime.
            if not (folder / ENTRY).is_file():
                raise
    return folder / ENTRY


def main() -> None:
    claude = os.environ.get("CLAUDE_CODE_EXECUTABLE") or shutil.which("claude")
    if claude is None:
        sys.exit(
            "claude-agent-acp: Claude Code is not installed. Install it from https://code.claude.com/docs"
        )
    try:
        script = install()
    except subprocess.CalledProcessError as error:
        sys.exit(
            f"claude-agent-acp: npm could not install the adapter (exit code {error.returncode})"
        )
    run_script(script, {**os.environ, "CLAUDE_CODE_EXECUTABLE": claude})
