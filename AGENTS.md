# AGENTS.md - operating guide for agents in the agentify repository

This repository is the public core of agentify, the source of truth for the global instructions given to coding agents (Claude Code, Codex, Gemini CLI, Kiro). It is written for anyone who clones or forks it, and for the agents they run here. `template/` holds the rules shared by everyone, with placeholders; a tenant repository (a repository with a `tenant.toml` that extends this core) adds one audience's own modules, references and values; each person keeps their own values in the gitignored `local/` folder; `uv run agentify render` merges the layers and writes the result into each agent's home. Rules for one company or team belong in that audience's own tenant, never in this core. To propose a change here, fork the repository and open a pull request: [CONTRIBUTING.md](CONTRIBUTING.md) says how. The maintainer reviews it and sets the version and the tag.

## Hard rules

- Never stage or commit anything under `local/`, and never `git add -f` a gitignored path. `local/` holds a person's names, paths, AWS profiles and account IDs.
- Never read credential files (`~/.aws/credentials`, `~/.claude/.credentials.json`, any token file), not even to suggest a value.
- Never commit or push without the user's explicit approval for that commit or push. No AI attribution trailer in commit messages.
- Never edit a rendered file in an agent home (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.kiro/steering/agentify-*`, ...). Shared rules change in `template/`, personal values in `local/`.
- Never run `uv run agentify render` against a real agent home, or pass `--force`, without the user's explicit approval. Preview with `uv run agentify diff` first and show the result.
- Do not add a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` to this repository. Claude Code reads this `AGENTS.md` only while none of them exists (behaviour of the version this guide was written against; check its current documentation). Codex and Kiro read `AGENTS.md` by default. Gemini CLI reads only `GEMINI.md` unless `context.fileName` in its settings lists `AGENTS.md`; set that in the gitignored `.gemini/settings.json` rather than adding a `GEMINI.md`. Each agent's loading rules can change: verify them against its documentation before relying on this.

## Where a request goes

| Request | Goes to |
|---|---|
| A rule any agentify user would want, a fix in the engine, support for another agent, the setup skill | this repository, by pull request |
| A rule for one company or team | that audience's own tenant repository, by the recipe in that repository's `AGENTS.md`; if none exists yet, create it (a `tenant.toml` with `name`, `prefix`, `extends`, `overrides = []`, plus `modules/`, `references/` and `local.example/`) |
| Your name, paths, profiles, accounts | your own `local/`, never committed |

Tell the user where the rule went.

## Setup

1. Clone the repository and run `uv sync`.
2. Link the setup skill into your agent's project skills folder (next section) and ask the agent to run it, or copy `local.example/` to `local/` and replace every value.
3. `uv run agentify info` lists what `local/` still lacks, `uv run agentify diff` previews the change, and `uv run agentify render` writes the agent homes, with the user's approval (hard rules above).

## Before every commit

There is no CI and no automated leak scan. Run all of these and stop on any failure:

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest -q
uv run agentify check
```

`agentify check` renders every target from `local.example/` and fails on a leftover placeholder or on any value from this machine's `local/` found in `template/` or `local.example/`. It does not look for keys or account IDs: read the staged diff (`git diff --cached`) yourself for private keys, access keys, tokens and 12-digit AWS account IDs before every `git add` and `git commit`. Account IDs belong in `local/blocks/`, never in `template/`.

## Installing skills

Skills live in `skills/<name>/`. Agent folders in this repository (`.claude/`, `.agents/`, `.gemini/`, `.kiro/`, `.codex/`) are gitignored and local to each machine. When the user asks to set up, or a skill from `skills/` is missing from the agent's project skills folder, ask which agents to install it for, then link it - never copy, so `git pull` updates every install.

| Agent | Project skills folder |
|---|---|
| Claude Code | `.claude/skills/` |
| Codex and Gemini CLI | `.agents/skills/` (one link serves both) |
| Gemini CLI only | `.gemini/skills/` |
| Kiro | `.kiro/skills/` |

- Link one folder per skill, never the whole `skills/` folder, so the agent folder can hold other skills. Create the parent `skills/` folder first. If the target already exists as a real folder, ask before replacing it.
- Windows (junction, no admin rights or Developer Mode needed), absolute paths:

  ```powershell
  New-Item -ItemType Junction -Path "<repo>\.claude\skills\<name>" -Target "<repo>\skills\<name>"
  ```

- macOS and Linux: `ln -s ../../skills/<name> .claude/skills/<name>`.
- Uninstall removes the link only: `cmd /c rmdir "<link>"` on Windows, `rm <link>` elsewhere. Never `rm -rf` a link: it deletes the files in `skills/<name>` through it.
- Check: `<agent folder>/skills/<name>/SKILL.md` is readable, and a new session of that agent lists the skill.

## Changing the template

Layers merge core first, then each tenant in the order of its `extends` chain, then `local/`; a later layer wins. Files merge by name: a tenant adds files named `<prefix>-<name>.md` and replaces a core file only by listing its name under `overrides`. Values merge key by key, and a person's `local/` is applied last.

- A new personal value: put the placeholder in the template (`{{a.b}}` scalar, `{{> block}}` block, `<!-- if a.b -->...<!-- endif -->` optional text), add the key with a neutral value and a comment to `local.example/config.toml` or a new block in `local.example/blocks/`, add the real value to `local/`, then run `uv run agentify check`. A placeholder without an `if` guard is required: every tenant and every person must add the key, so it is a major change (see "Releasing"); an optional one is a minor change.
- A new section: a new `template/modules/<name>.md` (no number; modules render in name order after `template/preamble.md`); it can be turned off with `[modules] <name> = false` in any layer or in `local/`.
- A new reference file (a long procedure or table): `template/references/<name>.md`, linked from a module as `{{ref:<name>.md}}`; `render` writes it into each agent's references location (`references_label` in `targets.toml`).
- Renaming or removing a core module or reference breaks every tenant that lists it under `overrides`: `agentify check` in that tenant then fails. Say so in the pull request.
- A new agent with an existing file shape: a new table in `targets.toml` with the keys `home`, `layout`, `ref_path` and `references_label`, plus `main_file` and `references_dir` for `layout = "single"`, or `steering_dir` and `prefix` for `layout = "split"`. A new file shape: a `Layout` subclass in `src/agentify/targets.py`, registered in `LAYOUTS`, with a test in `tests/test_render.py`.
- A rule for one company or audience, not for every user: do not add it here (see "Where a request goes").

## Releasing

The maintainer releases; a contributor leaves `version` in `pyproject.toml` alone and says in the pull request which step the change needs. Every change to the template or engine that others receive is released, never left as an untagged commit on `main`: set `version` in `pyproject.toml` (and `uv.lock` through `uv lock`), run the checks above, commit, tag `vX.Y.Z` on that commit. A new module, reference or command raises the minor number; a fix raises the patch number; renaming or removing a module or reference, or a new or changed required placeholder, raises the major number. Every tenant extending this core then sets `extends.ref` in `tenant.toml` and the `tag` in `pyproject.toml` to the same tag and releases itself by its own `AGENTS.md`.

## Working conventions

- Run Python only through `uv` (`uv run ...`).
- Write files that contain Windows paths with a file-write tool, not a shell heredoc: heredocs can drop backslashes.
- State the reason for a change in its commit message and in the pull request.
