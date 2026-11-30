---
name: agentify-setup
description: Set up or update this machine's personal values for agentify, the shared agent-instructions repositories (the public core or a tenant repository that extends it), by detecting which kind of repository it runs in, interviewing the user for what is missing, writing `local/config.toml` and `local/blocks/`, previewing the diff, and rendering the global instruction files for Claude Code, Codex, Gemini CLI and Kiro. Use when a colleague installs agentify for the first time, when the user wants to change a personal value (name, role, paths, AWS profiles, People table), turn a module on or off, or when a render fails on a missing variable or block.
---

# agentify-setup

Run from the root of the repository the user cloned: the agentify core, or a tenant (it has a `tenant.toml`). Every path below is relative to that root.

## 1. Detect the repository

1. In a tenant, run `uv sync` and then `uv run agentify fetch` first; the engine cannot read the layers before the parents are checked out. Skip `fetch` when `local/config.toml` already points the parents elsewhere with `[layers.parent_path]`.
2. Run `uv run agentify info --json` and read it:
   - `kind`: `core` or `tenant`.
   - `chain`: the layers from core to this repository, each with its `root` folder.
   - `local.exists`: whether `local/config.toml` exists yet.
   - `missing.keys` and `missing.blocks`: what `local/` still lacks compared with the `local.example/` of every layer.
   - `examples`: the `local.example/` folders, core first.
3. Tell the user in one line which repository this is and which layers it merges (for example: "tenant acme on top of core").

## 2. Read before asking

- Read `config.toml` and every file in `blocks/` of each folder listed in `examples`, in full. Together they list every variable and block the layers need; the comments say which are optional and which replace a shared default.
- If `local/config.toml` exists, read it too. You are updating, not starting over: ask only about the items in `missing`, empty values, or what the user wants to change.
- List the modules of every layer: `<root>/template/modules/` for core, `<root>/modules/` for a tenant. A module is toggled by its file name without `.md`.

## 3. Interview

Ask in labelled question groups (topic letter, numbered questions), one group per area, and only for the keys and blocks that apply. For each question give what the value is used for and a suggested default taken from the machine where you can read it cheaply (`hostname`, `whoami`, `git config user.name`, `git config user.email`). Never read credential files to suggest a value.

| Topic | Covers |
|---|---|
| Identity | `owner.*`: name, short name, email, optional second identity, role, input and reply language |
| Paths | `paths.*` in the examples, such as the skills root and an optional mail samples folder |
| People | rows for `blocks/people.md`: colleagues the agent should recognise, with their role relative to the user |
| Tenant keys | every other table in a tenant's example (such as machine facts or cloud profile blocks; profile names and scope only, never keys) |
| Modules and targets | which modules to turn off; which agents to render for (`render.targets`) |

The user may answer "same as example" for a block; then copy the example block and tell them it is placeholder content to replace later. A key the tenant's `config.toml` already sets is a shared default: leave it out of `local/` unless the user wants a different value.

## 4. Write

- Write `local/config.toml` and `local/blocks/*.md`. Keep the comments from the examples. Use TOML literal strings (`'...'`) for Windows paths.
- `local/` is gitignored. Never `git add -f` anything under it.
- Run `uv run agentify info` again: `missing keys: none` and `missing blocks: none`.

## 5. Preview, then render

1. `uv run agentify diff` - show the user what will change in each agent's files. For a first install the existing files are replaced; say so plainly.
2. Ask for approval to render.
3. `uv run agentify render`. A target whose home folder does not exist is skipped; offer `--create` only if the user wants instructions ready before installing that agent.
4. On a first render an existing file is kept as `<file>.pre-agentify.bak`. Tell the user where it is.
5. If render reports BLOCKED (a managed file was edited by hand), show the diff it printed, help port the edit into the right layer (core for everyone, the tenant for its audience) or `local/` (personal value), and render again. Use `--force` only when the user explicitly says to discard the hand edit.

## 6. Verify

- `uv run agentify status` shows `unchanged` for every file.
- Suggest the user open a new session of each agent and ask it who its owner is.

## If you are Claude Code

These rules add to the steps above and win where they differ.

- Ask through the `AskUserQuestion` tool, at most four questions per call, one call per topic of the interview table. Put the label in the question text (`A1: ...`), give each option a short description, and put the recommended value first with `(Recommended)` after its label. Table rows (People, AWS profiles) are free text: take them through the "Other" answer or in plain chat after the tool call.
- Never read `~/.aws/credentials`, `~/.claude/.credentials.json` or any token file to suggest a value. Profile names come from the user, or from `aws configure list-profiles` when they agree.
- Write `local/config.toml` and every `local/blocks/*.md` with the Write tool, not a shell heredoc: heredocs through the Bash tool can drop backslashes in Windows paths, and text that names a credentials file can trip security hooks.
- After writing, run `uv run agentify check` so a value that ended up in a shared file by mistake is caught before anything is rendered.
- Preview with `uv run agentify diff --target claude` first and show the result, then the remaining targets.
- Rendering into `~/.claude` replaces the file loaded into every Claude session, including the profile homes of other tools that import it. Ask for explicit approval with `AskUserQuestion` before `uv run agentify render`, and never pass `--force` without the user saying so in their own words.
- Rendered instructions take effect in new sessions only. Tell the user to start a new Claude Code session.
