# jupyter-claude-acp

Use [Claude Code](https://code.claude.com/docs) in [Jupyter AI](https://jupyter-ai.readthedocs.io/) without installing Node.js.

1. Install Claude Code 2.1.327 or later, and log in to it in a terminal.
2. Install this package in the environment of JupyterLab:
   ```bash
   pip install jupyter-claude-acp
   ```
3. Start JupyterLab and select Claude in the chat.

The first time Claude starts, this package downloads [claude-agent-acp](https://github.com/agentclientprotocol/claude-agent-acp) from npm (11 MB). To download it earlier, for example when you build a container image, run:

```bash
python -m jupyter_claude_acp
```

claude-agent-acp is not included in this package because it contains the Claude Agent SDK, which is under [Anthropic's commercial terms](https://github.com/anthropics/claude-agent-sdk-typescript#license-and-terms).
