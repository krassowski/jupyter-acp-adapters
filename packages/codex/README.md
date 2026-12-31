# jupyter-codex-acp

Use [Codex](https://developers.openai.com/codex/cli) in [Jupyter AI](https://jupyter-ai.readthedocs.io/) without installing Node.js.

1. Install Codex 0.166.0 or later, and log in to it in a terminal.
2. Install this package in the environment of JupyterLab:
   ```bash
   pip install jupyter-codex-acp
   ```
3. Start JupyterLab and select Codex in the chat.

You can also install Codex itself with pip (170 to 200 MB). In this case, log in with `codex-acp login`:

```bash
pip install "jupyter-codex-acp[codex]"
codex-acp login
```

This package includes [codex-acp](https://github.com/agentclientprotocol/codex-acp), which connects Codex to Jupyter AI.
