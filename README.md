<h1 align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.webp">
  <img src="assets/banner.webp" alt="agentify: one shared template, rendered for each coding agent. An animated isometric pillar of three floating layers, core, tenant and local, above a floor grid; a pulse leaves the pillar along four lines to four coding agents, Claude Code, Codex, Antigravity and Kiro." width="100%">
</picture>
</h1>

**agentify** renders one shared template into the global instruction files of your coding agents: Claude Code, Codex, Gemini CLI and Kiro. You write a rule once; every agent starts from the same rules.

<p align="center">
<a href="#skill-setup"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-skill-dark.webp"><img src="assets/btn-skill.webp" alt="Skill setup" height="34"></picture></a>
<a href="#how-it-fits-together"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-fit-dark.webp"><img src="assets/btn-fit.webp" alt="How it fits" height="34"></picture></a>
<a href="#quick-start"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-quick-dark.webp"><img src="assets/btn-quick.webp" alt="Quick start" height="34"></picture></a>
<a href="#commands"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-cmd-dark.webp"><img src="assets/btn-cmd.webp" alt="Commands" height="34"></picture></a>
<a href="#add-a-rule"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-rule-dark.webp"><img src="assets/btn-rule.webp" alt="Add a rule" height="34"></picture></a>
</p>

## Skill setup

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sec-skill-dark.webp">
  <img src="assets/sec-skill.webp" alt="Skill setup: an isometric road leads from a lime slab, the folder skills/agentify-setup, to three pedestals: .claude/skills/ for Claude Code, .agents/skills/ for Codex and Gemini CLI, and .kiro/skills/ for Kiro. A lime piece, the linked skill, appears on each pedestal; it is linked, not copied." width="100%">
</picture>

agentify is used from a clone, not installed as a package. Clone it on the machine whose agents you want to configure and keep it there: every command below runs from inside the clone, and `uv` runs them (get it from [docs.astral.sh/uv](https://docs.astral.sh/uv/)).

```bash
git clone https://github.com/the-khiem7/agentify.git
cd agentify
```

The setup skill in `skills/agentify-setup/` interviews you and writes your personal values to `local/`. Link it into the project skills folder of each agent you use. Link, never copy, so `git pull` updates every install.

| Agent | Project skills folder |
|---|---|
| Claude Code | `.claude/skills/` |
| Codex and Gemini CLI | `.agents/skills/` (one link serves both) |
| Kiro | `.kiro/skills/` |

Windows (PowerShell, a junction needs no admin rights), shown for Claude Code:

```powershell
New-Item -ItemType Directory -Force .claude\skills | Out-Null
New-Item -ItemType Junction -Path "$PWD\.claude\skills\agentify-setup" -Target "$PWD\skills\agentify-setup"
```

macOS and Linux:

```bash
mkdir -p .claude/skills
ln -s ../../skills/agentify-setup .claude/skills/agentify-setup
```

Use `.agents/skills/` or `.kiro/skills/` in place of `.claude/skills/` for the other agents. If the target already exists as a real folder, do not replace it without checking what is in it. The agent folders in this repository are gitignored and local to your machine. To uninstall, remove the link only (`cmd /c rmdir "<link>"` on Windows, `rm <link>` elsewhere), never `rm -rf` the link: that deletes the skill's files through it. Check that `<agent folder>/skills/agentify-setup/SKILL.md` is readable and that a new session of the agent lists the skill.

## How it fits together

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sec-fit-dark.webp">
  <img src="assets/sec-fit.webp" alt="How it fits: three isometric slabs, core, tenant and local, send their content along roads into one pillar, agentify render. From the pillar a road leads to a plate with four file sheets: CLAUDE.md for Claude Code, AGENTS.md for Codex, GEMINI.md for Gemini CLI and agentify-prefixed files for Kiro." width="100%">
</picture>

| Layer | Where it lives | What it holds |
|---|---|---|
| core | this repository, public | the shared template, the engine, an example of personal values, the setup skill |
| tenant | `agentify-tenant-<name>`, private | one audience's own modules, references and values; it extends core and declares that in its `tenant.toml` |
| local | `local/`, gitignored | one person's names, paths and profiles; never committed |

A company rule belongs in that company's tenant, not in core.

## Quick start

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sec-quick-dark.webp">
  <img src="assets/sec-quick.webp" alt="Quick start: three stations on an isometric road. uv run agentify info shows what local/ still lacks, drawn as a slab with an empty slot. uv run agentify diff shows what render would change, a translucent preview slab hovering over its target. uv run agentify render writes into each agent home, the lime slab." width="100%">
</picture>

1. Create `local/`: copy `local.example/` to `local/` and replace every value, or ask your agent to run the `agentify-setup` skill you linked above.
2. Check what is still missing: `uv run agentify info`.
3. Preview the change: `uv run agentify diff`.
4. Write the files: `uv run agentify render`.

`render` writes into the real agent homes (`~/.claude`, `~/.codex`, `~/.gemini`, `~/.kiro`). On a first install it replaces the instruction files that are there, so read the `diff` first.

## Commands

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sec-cmd-dark.webp">
  <img src="assets/sec-cmd.webp" alt="Commands, run as uv run agentify followed by the command. Look: info, status and diff, drawn as stacked panes. Write: render and build, a cube set into a slab. Verify: check, a gate that scans. Tenant: fetch, a slab linked to its parent." width="100%">
</picture>

Run them as `uv run agentify <command>` from anywhere inside a core or tenant repository.

| Command | What it does |
|---|---|
| `check` | renders the merged examples and fails on a leftover placeholder or a personal value in a shared file |
| `diff` | shows what `render` would change |
| `render` | writes the rendered files into each agent home |
| `status` | counts the planned actions per target |
| `build` | renders into a folder instead of the agent homes |
| `fetch` | checks out the parent layers of a tenant at their pinned refs |
| `info` | shows the kind of repository, its layer chain and what `local/` still lacks |

## Add a rule

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sec-rule-dark.webp">
  <img src="assets/sec-rule.webp" alt="Add a rule: four stations on an isometric road. template/ holds the placeholder, local.example/ a neutral example, local/ your real value, drawn as a dark cube dropping into a lime slab, and agentify check, a gate that scans the examples." width="100%">
</picture>

<details>
<summary>Steps for a new section or value, and the checks before a commit</summary>

- A new section is a new file `template/modules/<name>.md`. Modules render in name order after `template/preamble.md`, and any layer or `local/` can turn one off with `[modules] <name> = false`.
- A new personal value needs three things: the placeholder in the template (`{{a.b}}` for a value, `{{> block}}` for a block), a neutral example in `local.example/`, and your real value in `local/`. Then run `uv run agentify check`.
- A rule for one company or audience goes to that audience's tenant, not here.

Before every commit run:

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest -q
uv run agentify check
```

There is no CI, so these four are the gate. The full operating guide, for people and for agents, is in [`AGENTS.md`](AGENTS.md).

</details>
