<h1 align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.webp">
  <img src=".github/assets/banner.webp" alt="agentify: one shared template, rendered for each coding agent. An animated isometric pillar of three floating layers, core, tenant and local, above a floor grid; a pulse leaves the pillar along four lines to four coding agents, Claude Code, Codex, Antigravity and Kiro." width="100%">
</picture>
</h1>

**agentify** renders one shared template into the global instruction files of your coding agents: Claude Code, Codex, Gemini CLI and Kiro. You write a rule once; every agent starts from the same rules.

<p align="center">
<a href="#how-it-fits-together"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/btn-fit-dark.webp"><img src=".github/assets/btn-fit.webp" alt="How it fits" height="34"></picture></a>
<a href="#quick-start"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/btn-quick-dark.webp"><img src=".github/assets/btn-quick.webp" alt="Quick start" height="34"></picture></a>
<a href="#commands"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/btn-cmd-dark.webp"><img src=".github/assets/btn-cmd.webp" alt="Commands" height="34"></picture></a>
<a href="#add-a-rule"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/btn-rule-dark.webp"><img src=".github/assets/btn-rule.webp" alt="Add a rule" height="34"></picture></a>
</p>

## Setup

agentify is used from a clone, not installed as a package. Clone it on the machine whose agents you want to configure and keep it there: every command below runs from inside the clone, and `uv` runs them (get it from [docs.astral.sh/uv](https://docs.astral.sh/uv/)).

```bash
git clone https://github.com/the-khiem7/agentify.git
cd agentify
uv sync --project engine
```

Then ask your coding agent to follow `engine/guides/setup.md`: it interviews you and writes your personal values to `personal/local/`. Or copy `personal/example/` to `personal/local/` and replace every value yourself.

## How it fits together

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/sec-fit-dark.webp">
  <img src=".github/assets/sec-fit.webp" alt="How it fits: three isometric slabs, core, tenant and local, send their content along roads into one pillar, agentify render. From the pillar a road leads to a plate with four file sheets: CLAUDE.md for Claude Code, AGENTS.md for Codex, GEMINI.md for Gemini CLI and agentify-prefixed files for Kiro." width="100%">
</picture>

| Layer | Where it lives | What it holds |
|---|---|---|
| core | this repository, public | the shared rules, the engine, an example of personal values, the guides |
| tenant | `agentify-tenant-<name>`, private | one audience's own modules, references and values; it extends core and declares that in its `tenant.toml` |
| personal | `personal/local/`, gitignored | one person's names, paths and profiles; never committed |

A company rule belongs in that company's tenant, not in core.

## Quick start

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/sec-quick-dark.webp">
  <img src=".github/assets/sec-quick.webp" alt="Quick start: three stations on an isometric road. uv run agentify info shows what local/ still lacks, drawn as a slab with an empty slot. uv run agentify diff shows what render would change, a translucent preview slab hovering over its target. uv run agentify render writes into each agent home, the lime slab." width="100%">
</picture>

1. Create `personal/local/`: copy `personal/example/` to `personal/local/` and replace every value, or ask your agent to follow `engine/guides/setup.md`.
2. Check what is still missing: `uv run --project engine agentify info`.
3. Preview the change: `uv run --project engine agentify diff`.
4. Write the files: `uv run --project engine agentify render`.

`render` writes into the real agent homes (`~/.claude`, `~/.codex`, `~/.gemini`, `~/.kiro`). On a first install it replaces the instruction files that are there, so read the `diff` first.

## Commands

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/sec-cmd-dark.webp">
  <img src=".github/assets/sec-cmd.webp" alt="Commands, run as uv run agentify followed by the command. Look: info, status and diff, drawn as stacked panes. Write: render and build, a cube set into a slab. Verify: check, a gate that scans. Tenant: fetch, a slab linked to its parent." width="100%">
</picture>

Run them as `uv run --project engine agentify <command>` from anywhere inside a core or tenant repository.

| Command | What it does |
|---|---|
| `check` | renders the merged examples and fails on a leftover placeholder or a personal value in a shared file |
| `diff` | shows what `render` would change |
| `render` | writes the rendered files into each agent home |
| `status` | counts the planned actions per target |
| `build` | renders into a folder instead of the agent homes |
| `fetch` | checks out the parent layers of a tenant at their pinned refs |
| `info` | shows the kind of repository, its layer chain and what `personal/local/` still lacks |

## Add a rule

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/sec-rule-dark.webp">
  <img src=".github/assets/sec-rule.webp" alt="Add a rule: four stations on an isometric road. template/ holds the placeholder, local.example/ a neutral example, local/ your real value, drawn as a dark cube dropping into a lime slab, and agentify check, a gate that scans the examples." width="100%">
</picture>

<details>
<summary>Steps for a new section or value, and the checks before a commit</summary>

- A new section is a new file `rules/modules/<name>.md`. Modules render in name order after `rules/preamble.md`, and any layer or `personal/local/` can turn one off with `[modules] <name> = false`.
- A new personal value needs three things: the placeholder in the rules (`{{a.b}}` for a value, `{{> block}}` for a block), a neutral example in `personal/example/`, and your real value in `personal/local/`. Then run `uv run --project engine agentify check`.
- A rule for one company or audience goes to that audience's tenant, not here.

Before every commit run:

```bash
uv run --project engine ruff check engine
uv run --project engine ruff format --check engine
uv run --project engine pytest -q engine
uv run --project engine agentify check
```

There is no CI, so these four are the gate. The full operating guide, for people and for agents, is in [`AGENTS.md`](AGENTS.md), and `engine/guides/contributing.md` says how to propose a change.

</details>
