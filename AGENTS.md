# AGENTS.md - operating guide for agents in the agentify repository

This repository is the core of agentify, the source of truth for the global instructions given to coding agents (Claude Code, Codex, Gemini CLI, Kiro). `template/` holds the rules shared by everyone, with placeholders; tenant repositories (`agentify-tenant-<name>`, with a `tenant.toml`) extend this core with an audience's own modules, references and values; each person keeps their own values in the gitignored `local/` folder; `uv run agentify render` merges the layers and writes the result into each agent's home. Tenant-specific rules (a company's tickets, accounts, laptops) belong in that tenant, never in this core. Design decisions and the decision log are kept in the maintainer's private repository, not here; do not add a `docs/` decision log to this repository.

## Hard rules

- Never stage or commit anything under `local/`, and never `git add -f` a gitignored path. `local/` holds a person's names, paths, AWS profiles and account IDs.
- Never read credential files (`~/.aws/credentials`, `~/.claude/.credentials.json`, any token file), not even to suggest a value.
- Never commit or push without the user's explicit approval for that commit or push. No AI attribution trailer in commit messages.
- Never edit a rendered file in an agent home (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.kiro/steering/agentify-*`, ...). Shared rules change in `template/`, personal values in `local/`.
- Never run `uv run agentify render` against a real agent home, or pass `--force`, without the user's explicit approval. Preview with `uv run agentify diff` first and show the result.
- Do not add a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` to this repository. Claude Code (v2.1.277 or later) reads this `AGENTS.md` only while none of them exists. Codex and Kiro read it by default. Gemini CLI reads only `GEMINI.md` unless `context.fileName` in its settings lists `AGENTS.md`; set that in the gitignored `.gemini/settings.json` rather than adding a `GEMINI.md`.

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

- A new personal value: put the placeholder in the template (`{{a.b}}` scalar, `{{> block}}` block, `<!-- if a.b -->...<!-- endif -->` optional text), add the key with a neutral value and a comment to `local.example/config.toml` or a new block in `local.example/blocks/`, add the real value to `local/`, then run `uv run agentify check`.
- A new section: a new `template/modules/<name>.md` (no number; modules render in name order after `template/preamble.md`); it can be turned off with `[modules] <name> = false` in any layer or in `local/`.
- Renaming or removing a core module or reference breaks every tenant that lists it under `overrides`: `agentify check` in that tenant then fails. Say so in the release notes.
- A new agent with an existing file shape: a new table in `targets.toml`. A new file shape: a `Layout` subclass in `src/agentify/targets.py`, registered in `LAYOUTS`, with a test in `tests/test_render.py`.
- A rule for one company or audience, not for every user: do not add it here. Add it to that audience's tenant repository (`agentify-tenant-<name>`, a sibling of this core in the maintainer's workspace) by the recipe "Recipe: add a company rule" in that repository's `AGENTS.md`. Tell the user where the rule went.

## Releasing

Every change to the template or engine that others receive is released, never left as an untagged commit on `main`: set `version` in `pyproject.toml` (and `uv.lock` through `uv lock`), run the checks above, commit, tag `vX.Y.Z` on that commit. A new module, reference or command raises the minor number; a fix raises the patch number; renaming or removing a module or reference, or a changed placeholder, raises the major number. Every tenant extending this core then sets `extends.ref` in `tenant.toml` and the `tag` in `pyproject.toml` to the same tag and releases itself by its own `AGENTS.md`.

## Working conventions

- Run Python only through `uv` (`uv run ...`).
- Write files that contain Windows paths with a file-write tool, not a shell heredoc: heredocs can drop backslashes.
- State the reason for a change in its commit message; design decisions are recorded by the maintainer outside this repository.
