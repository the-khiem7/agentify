# Contributing to agentify

agentify is the public core: the engine, the shared template, the example values and the setup skill. Read the [README](README.md) first. [AGENTS.md](AGENTS.md) is the operating guide, written for people and for agents.

## What belongs here

| Change | Goes to |
|---|---|
| A rule any agentify user would want, a fix in the engine, support for another coding agent, the setup skill | this repository, by pull request |
| A rule for one company or team | your own tenant repository: a repository with a `tenant.toml` that extends this core; keep it out of `template/` |
| Your names, paths, profiles and accounts | your own `local/` folder, never committed |

## Make a change

1. Fork the repository and create a branch.
2. Make the change. The section "Changing the template" in `AGENTS.md` says how to add a section, a value or an agent.
3. Run the four checks from "Before every commit" in `AGENTS.md`:

   ```bash
   uv run ruff check .
   uv run ruff format --check .
   uv run pytest -q
   uv run agentify check
   ```

4. Read your diff for keys, tokens, account IDs, names and email addresses; none may appear in a committed file. `agentify check` does not look for keys.
5. Open a pull request. Say what changed and why, and which version step it needs: a fix is a patch; a new module, reference or command is a minor; renaming or removing a module or reference, or changing a placeholder, is a major because it breaks tenants that use or override it. Leave `version` in `pyproject.toml` alone: the maintainer sets it and tags the release.

## Ground rules

- One change per pull request.
- Never commit anything under `local/` or an agent folder (`.claude/`, `.agents/`, `.gemini/`, `.kiro/`, `.codex/`).
- Match the style of the existing files: one paragraph per line, plain ASCII hyphens.
- A commit message states the reason for the change.
