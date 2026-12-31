"""Runs codex-acp, the ACP adapter for Codex."""

import os
import shutil
import sys
from pathlib import Path

from ._node import run_script

ADAPTER = (
    Path(__file__).parent
    / "adapter/node_modules/@agentclientprotocol/codex-acp/dist/index.js"
)


def find_codex() -> str | None:
    """The Codex that the user has installed, or the one from OpenAI's wheel."""
    installed = os.environ.get("CODEX_PATH") or shutil.which("codex")
    if installed:
        return installed
    try:
        from codex_cli_bin import bundled_codex_path
    except ImportError:
        return None
    return str(bundled_codex_path())


def main() -> None:
    codex = find_codex()
    if codex is None:
        sys.exit(
            "codex-acp: Codex is not installed. Install it from https://developers.openai.com/codex/cli"
            ' or with: pip install "jupyter-codex-acp[codex]"'
        )
    run_script(ADAPTER, {**os.environ, "CODEX_PATH": codex})
