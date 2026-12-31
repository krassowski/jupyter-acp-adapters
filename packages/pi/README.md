# jupyter-pi-acp

Use [Pi](https://pi.dev) in [Jupyter AI](https://jupyter-ai.readthedocs.io/) without installing Node.js.

1. Download Pi from [its releases](https://github.com/earendil-works/pi/releases), add it to your `PATH`, and log in with `/login`.
2. Install this package in the environment of JupyterLab:
   ```bash
   pip install jupyter-pi-acp
   ```
3. Start JupyterLab and select Pi in the chat.

Pi does not ask for permission before it writes files or runs commands.

This package includes [pi-acp](https://github.com/svkozak/pi-acp), which connects Pi to Jupyter AI.
