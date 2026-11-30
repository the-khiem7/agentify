# AGENTS.md - operating guide for agents in the agentify repository

This repository is the public core of agentify, the source of truth for the global instructions given to coding agents (Claude Code, Codex, Gemini CLI, Kiro). It is written for anyone who clones or forks it, and for the agents they run here. A tenant repository (a repository with a `tenant.toml` that extends this core) adds one audience's own rules and values; each person keeps their own values in the gitignored `personal/local/` folder; `render` merges the layers and writes the result into each agent's home. Rules for one company or team belong in that audience's own tenant, never in this core. To propose a change here, fork the repository and open a pull request (`engine/guides/contributing.md`). The maintainer reviews it and sets the version and the tag.

Every command runs as `uv run --project engine agentify <command>`.

## Layout

| Folder | What it holds | Open it to |
|---|---|---|
| `rules/` | the shared rules: `modules/`, `references/`, `preamble.md`, with placeholders | change a rule |
| `personal/example/` | a neutral example of one person's values (tracked) | learn or change which values a person must give |
| `personal/local/` | your own values (gitignored, never committed) | enter or change your names, paths and profiles |
| `engine/` | the Python engine, its tests, `targets.toml` (the agents), and `guides/` | change the engine, add an agent, or read a step-by-step guide |
| `.github/assets/` | README images | never by hand |

## Hard rules

- Never stage or commit anything under `personal/local/`, and never `git add -f` a gitignored path. `personal/local/` holds a person's names, paths, AWS profiles and account IDs.
- Never read credential files (`~/.aws/credentials`, `~/.claude/.credentials.json`, any token file), not even to suggest a value.
- Never commit or push without the user's explicit approval for that commit or push. No AI attribution trailer in commit messages.
- Never edit a rendered file in an agent home (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.kiro/steering/agentify-*`, ...). Shared rules change in `rules/`, personal values in `personal/local/`.
- Never run `uv run --project engine agentify render` against a real agent home, or pass `--force`, without the user's explicit approval. Preview with `uv run --project engine agentify diff` first and show the result.
- Do not add a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` to this repository. Claude Code reads this `AGENTS.md` only while none of them exists (behaviour of the version this guide was written against; check its current documentation). Codex and Kiro read `AGENTS.md` by default. Gemini CLI reads only `GEMINI.md` unless `context.fileName` in its settings lists `AGENTS.md`; set that in the gitignored `.gemini/settings.json` rather than adding a `GEMINI.md`. Each agent's loading rules can change: verify them against its documentation before relying on this.

## Where a request goes

| Request | Goes to |
|---|---|
| A rule any agentify user would want, a fix in the engine, support for another agent, a guide | this repository, by pull request |
| A rule for one company or team | that audience's own tenant repository, by the recipe in that repository's `AGENTS.md`; if none exists yet, create it (a `tenant.toml` with `name`, `prefix`, `extends`, `overrides = []`, plus `rules/modules/`, `rules/references/` and `personal/example/`) |
| Your name, paths, profiles, accounts | your own `personal/local/`, never committed |

Tell the user where the rule went.

## Guides

Read the guide before you do the task; it is not loaded with this file.

| Task | Read |
|---|---|
| Install agentify on a machine, change a personal value, render | `engine/guides/setup.md` |
| Add or change a rule, a value, a reference, an agent | `engine/guides/changing-template.md` |
| Release a version | `engine/guides/releasing.md` |
| Propose a change as an outside contributor | `engine/guides/contributing.md` |

## Before every commit

There is no CI and no automated leak scan. Run all of these and stop on any failure:

```bash
uv run --project engine ruff check engine
uv run --project engine ruff format --check engine
uv run --project engine pytest -q engine
uv run --project engine agentify check
```

`agentify check` renders every target from `personal/example/` and fails on a leftover placeholder or on any value from this machine's `personal/local/` found in `rules/` or `personal/example/`. It does not look for keys or account IDs: read the staged diff (`git diff --cached`) yourself for private keys, access keys, tokens and 12-digit AWS account IDs before every `git add` and `git commit`. Account IDs belong in `personal/local/blocks/`, never in `rules/`.

## Working conventions

- Run Python only through `uv` (`uv run ...`).
- Write files that contain Windows paths with a file-write tool, not a shell heredoc: heredocs can drop backslashes.
- State the reason for a change in its commit message and in the pull request.
