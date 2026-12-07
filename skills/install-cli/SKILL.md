---
name: install-cli
description: Install the solid-coder-build command into ~/.local/bin so git hooks and mise tasks can build and test Apple projects without an LLM.
allowed-tools: Bash
tools: Bash
user-invocable: true
---

# Install CLI

Installs `solid-coder-build`, a command that runs the plugin's apple-build CLI (`detect`, `build`, `test`) from the current plugin version.

## Phase 1: Install

- [ ] 1.1 Run `sh ${CLAUDE_PLUGIN_ROOT}/mcp-server/runtime/run-python.sh mcp-server/cli_install/install_cli.py install`
- [ ] 1.2 Report the output to the user
  - If it printed `Refusing to overwrite`, tell the user a file they own already exists at that path and was left untouched
  - If it printed a `Warning:` about PATH, tell the user to add `~/.local/bin` to their PATH (for zsh: `export PATH="$HOME/.local/bin:$PATH"` in `~/.zshrc`)

## Notes

- The command is refreshed automatically at session start after plugin updates, but only if it was installed with this skill.
- The shared mise `swift:test` task and the pre-commit hook use it.
- Exit codes of `solid-coder-build`: 0 passed, 1 build/test failed, 2 usage error or missing scheme, 3 unsupported or no build system.
