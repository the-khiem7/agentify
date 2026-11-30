# Contributing to agentify

agentify is the public core: the engine, the shared rules, the example values and the guides in this folder. Read the README at the root of the repository first; `AGENTS.md` at the root is the operating guide, written for people and for agents.

## What belongs here

| Change | Goes to |
|---|---|
| A rule any agentify user would want, a fix in the engine, support for another coding agent, a guide | this repository, by pull request |
| A rule for one company or team | your own tenant repository: a repository with a `tenant.toml` that extends this core; keep it out of `rules/` |
| Your names, paths, profiles and accounts | your own `personal/local/` folder, never committed |

## Make a change

1. Fork the repository and create a branch.
2. Make the change. [changing-template.md](changing-template.md) says how to add a section, a value or an agent.
3. Run the four checks from "Before every commit" in `AGENTS.md`:

   ```bash
   uv run --project engine ruff check engine
   uv run --project engine ruff format --check engine
   uv run --project engine pytest -q engine
   uv run --project engine agentify check
   ```

4. Read your diff for keys, tokens, account IDs, names and email addresses; none may appear in a committed file. `agentify check` does not look for keys.
5. Open a pull request. Say what changed and why, and which version step it needs (see [releasing.md](releasing.md)). Leave `version` in `engine/pyproject.toml` alone: the maintainer sets it and tags the release.

## Ground rules

- One change per pull request.
- Never commit anything under `personal/local/` or an agent folder (`.claude/`, `.agents/`, `.gemini/`, `.kiro/`, `.codex/`).
- Match the style of the existing files: one paragraph per line, plain ASCII hyphens.
- A commit message states the reason for the change.
