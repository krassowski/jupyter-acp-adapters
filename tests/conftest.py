import os
import sysconfig

import pytest

# The commands of this environment, without the Node.js and the agents of the machine.
SCRIPTS = sysconfig.get_path("scripts")


@pytest.fixture
def commands(tmp_path):
    """A folder on PATH for fake agents."""
    folder = tmp_path / "commands"
    folder.mkdir()
    return folder


@pytest.fixture
def env(tmp_path, commands, monkeypatch):
    system = (
        [os.path.join(os.environ["SYSTEMROOT"], "System32")]
        if os.name == "nt"
        else ["/usr/bin", "/bin"]
    )
    values = {
        "PATH": os.pathsep.join([str(commands), SCRIPTS, *system]),
        "HOME": str(tmp_path),
        "USERPROFILE": str(tmp_path),
        "CODEX_HOME": str(tmp_path / "codex"),
        "JUPYTER_DATA_DIR": str(tmp_path / "jupyter"),
        # On Windows, the default cache is not in the home folder.
        "npm_config_cache": str(tmp_path / "npm"),
        "NO_BROWSER": "1",
    }
    (tmp_path / "codex").mkdir()
    for name in (
        "CODEX_PATH",
        "CLAUDE_CODE_EXECUTABLE",
        "OPENAI_API_KEY",
        "CODEX_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
    for name, value in values.items():
        monkeypatch.setenv(name, value)
    return dict(os.environ)


@pytest.fixture
def fake_agent(commands):
    """Adds a command that prints a version, which is all that the start of an adapter needs."""

    def add(name):
        if os.name == "nt":
            (commands / f"{name}.cmd").write_text("@echo 99.0.0\n")
        else:
            path = commands / name
            path.write_text("#!/bin/sh\necho 99.0.0\n")
            path.chmod(0o755)

    return add
