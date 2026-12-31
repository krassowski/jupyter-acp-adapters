# ACP adapters for Jupyter AI

[![Build](https://github.com/krassowski/jupyter-acp-adapters/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/krassowski/jupyter-acp-adapters/actions/workflows/build.yml)
[![License](https://img.shields.io/badge/license-BSD--3--Clause-blue.svg)](LICENSE)

Use Claude Code, Codex and Pi in [Jupyter AI](https://jupyter-ai.readthedocs.io/) without installing Node.js.

| Agent | Install | Version |
|--|--|--|
| [Claude Code](packages/claude) | `pip install jupyter-claude-acp` | [![PyPI](https://img.shields.io/pypi/v/jupyter-claude-acp.svg)](https://pypi.org/project/jupyter-claude-acp/) |
| [Codex](packages/codex) | `pip install jupyter-codex-acp` | [![PyPI](https://img.shields.io/pypi/v/jupyter-codex-acp.svg)](https://pypi.org/project/jupyter-codex-acp/) |
| [Pi](packages/pi) | `pip install jupyter-pi-acp` | [![PyPI](https://img.shields.io/pypi/v/jupyter-pi-acp.svg)](https://pypi.org/project/jupyter-pi-acp/) |

You also need to install the agent and log in to it. The links in the table have the details.

## How it works

Jupyter AI uses the [Agent Client Protocol](https://agentclientprotocol.com/) (ACP) to talk to agents. Claude Code, Codex and Pi need an adapter for this protocol: [claude-agent-acp](https://github.com/agentclientprotocol/claude-agent-acp), [codex-acp](https://github.com/agentclientprotocol/codex-acp) and [pi-acp](https://github.com/svkozak/pi-acp). The adapters run on Node.js and are usually installed with npm.

With these packages, you can install the adapters with pip. Node.js comes from [nodejs-wheel-binaries](https://pypi.org/project/nodejs-wheel-binaries/) (40 to 63 MB).

## Development

To run the tests, which do not need a login:

```bash
pip install --group test nodejs-wheel-binaries
python scripts/vendor.py
pip install ./packages/claude "./packages/codex[codex]" ./packages/pi
pytest
```

Each package has the same version as its adapter. To update an adapter, change its version in `packages/<agent>/src/jupyter_<agent>_acp/adapter/package.json` and run `npm install --package-lock-only` in that folder.

To release a package, publish a GitHub release with a tag such as `codex-v2.17.0`.

## License

The packages are under the [BSD 3-Clause License](LICENSE). The adapters and their dependencies have their own licenses.
