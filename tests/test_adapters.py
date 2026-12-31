"""Tests of the installed packages, on a PATH without Node.js."""

import asyncio
import json
import os
import shutil
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

import pytest
from client import Client
from fake_model import COMMAND, REPLY, fake_model

PACKAGES = Path(__file__).parent.parent / "packages"


def agent_info(command, env, cwd):
    async def check():
        client = await Client.start(command, env, cwd)
        try:
            return (await client.initialize())["result"]["agentInfo"]
        finally:
            await client.stop()

    return asyncio.run(check())


def test_node_is_not_on_the_path(env):
    assert shutil.which("node", path=env["PATH"]) is None


def test_packages_have_equal_copies_of_node_module():
    copies = {path.read_text() for path in PACKAGES.glob("*/src/*/_node.py")}
    assert len(copies) == 1


@pytest.mark.parametrize(
    "agent, command, needs",
    [
        ("claude", "claude-agent-acp", "Claude Code"),
        ("codex", "codex-acp", "Codex"),
        ("pi", "pi-acp", "Pi"),
    ],
)
def test_tells_that_the_agent_is_missing(agent, command, needs, env, tmp_path):
    if agent == "codex":
        # The tests install Codex from OpenAI's wheel, which this module hides.
        (tmp_path / "codex_cli_bin.py").write_text("raise ImportError\n")
        env["PYTHONPATH"] = str(tmp_path)
    result = subprocess.run(
        [shutil.which(command, path=env["PATH"])],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert f"{command}: {needs} is not installed" in result.stderr


class TestPi:
    def test_starts(self, env, fake_agent, tmp_path):
        fake_agent("pi")
        assert agent_info("pi-acp", env, tmp_path) == {
            "name": "pi-acp",
            "title": "pi ACP adapter",
            "version": version("jupyter-pi-acp"),
        }


class TestClaude:
    def test_installs_the_adapter_and_starts(self, env, fake_agent, tmp_path):
        fake_agent("claude")
        info = agent_info("claude-agent-acp", env, tmp_path)
        assert info["version"] == version("jupyter-claude-acp")

    def test_two_first_starts_at_the_same_time(self, env, fake_agent, tmp_path):
        fake_agent("claude")

        async def start():
            client = await Client.start("claude-agent-acp", env, tmp_path)
            try:
                return await client.initialize()
            finally:
                await client.stop()

        async def both():
            return await asyncio.gather(start(), start())

        assert all("result" in reply for reply in asyncio.run(both()))
        assert len(list((tmp_path / "jupyter/claude-agent-acp").iterdir())) == 1

    def test_failed_install_leaves_no_adapter(self, env, fake_agent, tmp_path):
        fake_agent("claude")
        # Nothing listens on this port.
        env.update(
            npm_config_registry="http://127.0.0.1:9", npm_config_fetch_retries="0"
        )
        command = shutil.which("claude-agent-acp", path=env["PATH"])
        result = subprocess.run(
            [command], env=env, capture_output=True, text=True, check=False, timeout=100
        )
        assert result.returncode == 1
        assert "npm could not install the adapter" in result.stderr
        assert result.stdout == ""
        assert list((tmp_path / "jupyter/claude-agent-acp").iterdir()) == []


class TestCodex:
    def test_asks_for_a_login(self, env, tmp_path):
        async def session():
            client = await Client.start("codex-acp", env, tmp_path)
            try:
                await client.initialize()
                return await client.call(
                    "session/new", {"cwd": str(tmp_path), "mcpServers": []}
                )
            finally:
                await client.stop()

        # The error code on which Jupyter AI shows how to log in.
        assert asyncio.run(session())["error"]["code"] == -32000

    def test_runs_a_command_and_replies(self, env, tmp_path):
        async def ask():
            client = await Client.start("codex-acp", env, tmp_path)
            try:
                await client.initialize()
                session = await client.call(
                    "session/new", {"cwd": str(tmp_path), "mcpServers": []}
                )
                prompt = [{"type": "text", "text": "Run the command"}]
                await client.call(
                    "session/prompt",
                    {"sessionId": session["result"]["sessionId"], "prompt": prompt},
                )
                return client.updates
            finally:
                await client.stop()

        with fake_model() as server:
            url = f"http://127.0.0.1:{server.server_port}/v1"
            (tmp_path / "codex/config.toml").write_text(
                'model = "fake-model"\nmodel_provider = "fake"\nsandbox_mode = "danger-full-access"\n'
                f'[model_providers.fake]\nname = "Fake"\nbase_url = "{url}"\nwire_api = "responses"\n'
            )
            updates = asyncio.run(ask())
            outputs = [
                item["output"]
                for request in server.requests
                for item in request["input"]
                if item.get("type") == "function_call_output"
            ]
        assert any(COMMAND in update.get("title", "") for update in updates)
        assert "from-the-shell" in json.dumps(outputs)
        messages = [
            update["content"]["text"]
            for update in updates
            if update["sessionUpdate"] == "agent_message_chunk"
        ]
        assert REPLY in "".join(messages)


@pytest.mark.parametrize("agent", ["claude", "codex", "pi"])
def test_jupyter_ai_finds_the_agent(agent, env, fake_agent):
    if agent == "pi" and os.name == "nt":
        pytest.skip("Jupyter AI needs pi.exe, and the fake Pi is a .cmd file")
    fake_agent(agent)
    code = f"import jupyter_ai_acp_client.acp_personas.{agent}"
    subprocess.run([sys.executable, "-c", code], env=env, check=True)
