# Changing the rules, the values and the engine

Use this guide to add or change a section, a reference, a personal value, an agent, or to rename or remove a module. Rules change in `rules/`, never in a rendered file.

Layers merge core first, then each tenant in the order of its `extends` chain, then `personal/local/`; a later layer wins. Files merge by name: a tenant adds files named `<prefix>-<name>.md` and replaces a core file only by listing its name under `overrides`. Values merge key by key, and a person's `personal/local/` is applied last.

- A new personal value: put the placeholder in the rules (`{{a.b}}` scalar, `{{> block}}` block, `<!-- if a.b -->...<!-- endif -->` optional text), add the key with a neutral value and a comment to `personal/example/config.toml` or a new block in `personal/example/blocks/`, add the real value to `personal/local/`, then run `uv run --project engine agentify check`. A placeholder without an `if` guard is required: every tenant and every person must add the key, so it is a major change (see `releasing.md`); an optional one is a minor change.
- A new section: a new `rules/modules/<name>.md` (no number; modules render in name order after `rules/preamble.md`); it can be turned off with `[modules] <name> = false` in any layer or in `personal/local/`.
- A new reference file (a long procedure or table): `rules/references/<name>.md`, linked from a module as `{{ref:<name>.md}}`; `render` writes it into each agent's references location (`references_label` in `engine/targets.toml`).
- Renaming or removing a core module or reference breaks every tenant that lists it under `overrides`: `agentify check` in that tenant then fails. Say so in the pull request.
- A new agent with an existing file shape: a new table in `engine/targets.toml` with the keys `home`, `layout`, `ref_path` and `references_label`, plus `main_file` and `references_dir` for `layout = "single"`, or `steering_dir` and `prefix` for `layout = "split"`. A new file shape: a `Layout` subclass in `engine/src/agentify/targets.py`, registered in `LAYOUTS`, with a test in `engine/tests/test_render.py`.
- A rule for one company or audience, not for every user: do not add it here; it goes to that audience's own tenant.
