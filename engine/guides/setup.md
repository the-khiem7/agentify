# Setup: write this machine's personal values and render them

Use this guide when someone installs agentify for the first time, wants to change a personal value (name, role, paths, AWS profiles, People table), turn a module on or off, or when a render fails on a missing variable or block. It works in the core and in a tenant (a repository with a `tenant.toml`). Run every command from the root of the repository that was cloned; every path below is relative to that root.

Every command runs as `uv run --project engine agentify <command>`.

## 1. Detect the repository

1. In a tenant, run `uv sync --project engine` and then `uv run --project engine agentify fetch` first; the engine cannot read the layers before the parents are checked out. Skip `fetch` when `personal/local/config.toml` already points the parents elsewhere with `[layers.parent_path]`. In the core, `uv sync --project engine` is enough.
2. Run `uv run --project engine agentify info --json` and read it:
   - `kind`: `core` or `tenant`.
   - `chain`: the layers from core to this repository, each with its `root` folder.
   - `personal.exists`: whether `personal/local/config.toml` exists yet.
   - `missing.keys` and `missing.blocks`: what `personal/local/` still lacks compared with the `personal/example/` of every layer.
   - `examples`: the `personal/example/` folders, core first.
   - `guide`: the path of this guide in the core.
3. Tell the user in one line which repository this is and which layers it merges (for example: "tenant acme on top of core").

## 2. Read before asking

- Read `config.toml` and every file in `blocks/` of each folder listed in `examples`, in full. Together they list every variable and block the layers need; the comments say which are optional and which replace a shared default.
- If `personal/local/config.toml` exists, read it too. You are updating, not starting over: ask only about the items in `missing`, empty values, or what the user wants to change.
- List the modules of every layer: `<root>/instructions/modules/` in the core and in a tenant. A module is toggled by its file name without `.md`.

## 3. Interview

Ask in labelled question groups (topic letter, numbered questions), one group per area, and only for the keys and blocks that apply. For each question give what the value is used for and a suggested default taken from the machine where you can read it cheaply (`hostname`, `whoami`, `git config user.name`, `git config user.email`). Never read credential files to suggest a value.

| Topic | Covers |
|---|---|
| Identity | `owner.*`: name, short name, email, optional second identity, role, input and reply language |
| Paths | `paths.*` in the examples, such as the skills root and an optional mail samples folder |
| People | rows for `blocks/people.md`: colleagues the agent should recognise, with their role relative to the user |
| Tenant keys | every other table in a tenant's example (such as machine facts or cloud profile blocks; profile names and scope only, never keys) |
| Modules and targets | which modules to turn off; which agents to render for (`render.targets`) |

The user may answer "same as example" for a block; then copy the example block and tell them it is placeholder content to replace later. A key the tenant's `config.toml` already sets is a shared default: leave it out of `personal/local/` unless the user wants a different value.

## 4. Write

- Write `personal/local/config.toml` and `personal/local/blocks/*.md`. Keep the comments from the examples. Use TOML literal strings (`'...'`) for Windows paths.
- `personal/local/` is gitignored. Never `git add -f` anything under it.
- Run `uv run --project engine agentify info` again: `missing keys: none` and `missing blocks: none`.

## 5. Preview, then render

1. `uv run --project engine agentify diff` - show the user what will change in each agent's files. For a first install the existing files are replaced; say so plainly.
2. Ask for approval to render.
3. `uv run --project engine agentify render`. A target whose home folder does not exist is skipped; offer `--create` only if the user wants instructions ready before installing that agent.
4. On a first render an existing file is kept as `<file>.pre-agentify.bak`. Tell the user where it is.
5. If render reports BLOCKED (a managed file was edited by hand), show the diff it printed, help port the edit into the right layer (core for everyone, the tenant for its audience) or `personal/local/` (personal value), and render again. Use `--force` only when the user explicitly says to discard the hand edit.

## 6. Verify

- `uv run --project engine agentify status` shows `unchanged` for every file.
- Suggest the user open a new session of each agent and ask it who its owner is.

## If you are Claude Code

These rules add to the steps above and win where they differ.

- Ask through the `AskUserQuestion` tool, at most four questions per call, one call per topic of the interview table. Put the label in the question text (`A1: ...`), give each option a short description, and put the recommended value first with `(Recommended)` after its label. Table rows (People, AWS profiles) are free text: take them through the "Other" answer or in plain chat after the tool call.
- Never read `~/.aws/credentials`, `~/.claude/.credentials.json` or any token file to suggest a value. Profile names come from the user, or from `aws configure list-profiles` when they agree.
- Write `personal/local/config.toml` and every `personal/local/blocks/*.md` with the Write tool, not a shell heredoc: heredocs through the Bash tool can drop backslashes in Windows paths, and text that names a credentials file can trip security hooks.
- After writing, run `uv run --project engine agentify check` so a value that ended up in a shared file by mistake is caught before anything is rendered.
- Preview with `uv run --project engine agentify diff --target claude` first and show the result, then the remaining targets.
- Rendering into `~/.claude` replaces the file loaded into every Claude session, including the profile homes of other tools that import it. Ask for explicit approval with `AskUserQuestion` before `uv run --project engine agentify render`, and never pass `--force` without the user saying so in their own words.
- Rendered instructions take effect in new sessions only. Tell the user to start a new Claude Code session.
