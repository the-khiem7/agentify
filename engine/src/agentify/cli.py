"""Command line: `uv run agentify <command>` from anywhere inside a core or tenant repository."""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from collections.abc import Callable, Sequence
from enum import IntEnum
from pathlib import Path

from agentify import __version__
from agentify.layers import Chain, describe, fetch, resolve
from agentify.leaks import describe_leaks, find_leaks, personal_values
from agentify.plan import BACKUP_SUFFIX, Kind, apply, plan
from agentify.render import render_target
from agentify.state import StateStore, read_normalized
from agentify.targets import load_specs, load_targets
from agentify.workspace import AgenterError, Config, Workspace

RE_RELEASE = re.compile(r"v?(\d+\.\d+\.\d+)")


class Exit(IntEnum):
    OK = 0
    ERROR = 1
    BLOCKED = 2


def unified_diff(old: str, new: str, old_name: str, new_name: str) -> str:
    return "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), old_name, new_name))


def _config(args: argparse.Namespace, ws: Workspace, chain: Chain) -> Config:
    return chain.person(Config.load(Path(args.config_dir) if args.config_dir else ws.local_dir))


def cmd_render(args: argparse.Namespace, ws: Workspace) -> Exit:
    chain = resolve(ws)
    config = _config(args, ws, chain)
    state = StateStore(config.state_dir)
    result = Exit.OK
    for target in load_targets(chain.targets_file, config, args.target):
        if not target.home.is_dir() and not args.create:
            print(f"[{target.name}] skip: {target.home} does not exist (agent not installed? --create renders anyway)")
            continue
        actions = plan(target.name, render_target(chain, config, target), state)
        drift = [a for a in actions if a.kind.is_drift]
        if drift and not args.force:
            result = Exit.BLOCKED
            print(f"[{target.name}] BLOCKED: {len(drift)} managed file(s) were edited outside the repo:")
            for action in drift:
                edited = read_normalized(action.path) or ""
                print(
                    unified_diff(
                        state.last_written(action.path), edited, f"last-render/{action.path.name}", str(action.path)
                    )
                    or f"  {action.path}"
                )
            print(f"[{target.name}] move the edits into a layer or personal/local/ and re-run; --force discards them.")
            continue
        for action in actions:
            note = f" (backup {BACKUP_SUFFIX})" if action.kind is Kind.ADOPT else ""
            print(f"[{target.name}] {action.kind.value + note:<32} {action.path}")
        if not args.dry_run:
            apply(target.name, actions, state)
    if not args.dry_run:
        state.save()
    return result


def cmd_diff(args: argparse.Namespace, ws: Workspace) -> Exit:
    chain = resolve(ws)
    config = _config(args, ws, chain)
    changed = False
    for target in load_targets(chain.targets_file, config, args.target):
        for out in render_target(chain, config, target):
            text = unified_diff(
                read_normalized(out.path) or "", out.content, str(out.path), f"rendered/{out.path.name}"
            )
            if text:
                changed = True
                print(text)
    if not changed:
        print("no differences")
    return Exit.OK


def cmd_status(args: argparse.Namespace, ws: Workspace) -> Exit:
    chain = resolve(ws)
    config = _config(args, ws, chain)
    state = StateStore(config.state_dir)
    for target in load_targets(chain.targets_file, config, args.target):
        if not target.home.is_dir():
            print(f"[{target.name}] not installed ({target.home})")
            continue
        counts: dict[str, int] = {}
        for action in plan(target.name, render_target(chain, config, target), state):
            counts[action.kind.value] = counts.get(action.kind.value, 0) + 1
        print(f"[{target.name}] {target.home}: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return Exit.OK


def cmd_build(args: argparse.Namespace, ws: Workspace) -> Exit:
    chain = resolve(ws)
    config = _config(args, ws, chain)
    out_root = Path(args.out).resolve()
    for target in load_targets(chain.targets_file, config, args.target):
        for out in render_target(chain, config, target):
            dest = out_root / target.name / out.path.relative_to(target.home)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(out.content, encoding="utf-8", newline="\n")
        print(f"[{target.name}] built into {out_root / target.name}")
    return Exit.OK


def check_engine_version(chain: Chain) -> None:
    """A fetched core pinned to a release tag must match the engine that runs it."""
    core = chain.core
    if core.source != "fetched" or len(chain.layers) < 2:
        return
    ref = chain.layers[1].parent.ref if chain.layers[1].parent else ""
    match = RE_RELEASE.fullmatch(ref)
    if match and match.group(1) != __version__:
        raise AgenterError(
            f"the chain pins core at {ref}, but the installed engine is {__version__}; "
            "pin the same version in engine/pyproject.toml and run `uv sync`"
        )


def cmd_check(args: argparse.Namespace, ws: Workspace) -> Exit:
    """Render every target from the merged examples; also catch this machine's own values in shared files."""
    chain = resolve(ws)
    check_engine_version(chain)
    config = _config(args, ws, chain) if args.config_dir else chain.example()
    print("chain: " + " -> ".join(f"{layer.name} ({layer.source})" for layer in chain.layers))
    # A value copied unchanged from an example ("same as example" in the setup guide) is placeholder, not a leak.
    mine = personal_values(ws.local_dir) - {v for layer in chain.layers for v in personal_values(layer.example_dir)}
    for target in load_targets(chain.targets_file, config, list(load_specs(chain.targets_file))):
        outputs = render_target(chain, config, target)
        unresolved = [o.path.name for o in outputs if "{{" in o.content]
        if unresolved:
            raise AgenterError(f"[{target.name}] unresolved placeholder in {', '.join(unresolved)}")
        if leaks := find_leaks((o.content for o in outputs), mine):
            raise AgenterError(
                f"[{target.name}] {len(leaks)} value(s) from personal/local/ appear in the example render; "
                f"replace them in personal/local/ or in the example:{describe_leaks(leaks)}"
            )
        print(f"[{target.name}] ok ({len(outputs)} files)")
    shared = list(chain.leaf.shared_files())
    found = [
        f"{value} (in {path.relative_to(chain.leaf.root).as_posix()})"
        for path in shared
        for value in find_leaks([path.read_text(encoding="utf-8")], mine)
    ]
    if found:
        raise AgenterError(
            f"{len(found)} value(s) from personal/local/ appear in the shared files of this repository; "
            f"move them to personal/local/:{describe_leaks(found)}"
        )
    return Exit.OK


def cmd_fetch(args: argparse.Namespace, ws: Workspace) -> Exit:
    if ws.kind == "core":
        print("core has no parent layers; nothing to fetch")
        return Exit.OK
    chain = fetch(ws)
    print("chain: " + " -> ".join(f"{layer.name} ({layer.source})" for layer in chain.layers))
    return Exit.OK


def cmd_info(args: argparse.Namespace, ws: Workspace) -> Exit:
    facts = describe(ws, resolve(ws))
    if args.json:
        print(json.dumps(facts, indent=2))
        return Exit.OK
    print(f"{facts['kind']} at {facts['root']}")
    for layer in facts["chain"]:
        print(f"  {layer['name']:<24} {layer['source']:<10} {layer['root']}")
    missing = facts["missing"]
    print(f"personal/local/ {'present' if facts['personal']['exists'] else 'absent'}")
    print("missing keys: " + (", ".join(missing["keys"]) or "none"))
    print("missing blocks: " + (", ".join(missing["blocks"]) or "none"))
    return Exit.OK


Command = Callable[[argparse.Namespace, Workspace], Exit]
COMMANDS: dict[str, tuple[Command, str]] = {
    "render": (cmd_render, "write rendered files into each agent home"),
    "diff": (cmd_diff, "show what render would change"),
    "status": (cmd_status, "count planned actions per target"),
    "build": (cmd_build, "render into a folder instead of agent homes"),
    "check": (cmd_check, "merged examples render cleanly, no personal value in shared files"),
    "fetch": (cmd_fetch, "check out the parent layers of a tenant at their pinned refs"),
    "info": (cmd_info, "kind of repository, its layer chain, and what personal/local/ still lacks"),
}
RENDERING = ("render", "diff", "status", "build", "check")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agentify", description=__doc__)
    parser.add_argument("--version", action="version", version=f"agentify {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, (_, help_text) in COMMANDS.items():
        p = sub.add_parser(name, help=help_text)
        if name in RENDERING:
            p.add_argument(
                "--config-dir",
                help="folder with config.toml and blocks/ (default: personal/local/; check: personal/example/)",
            )
            p.add_argument("--target", action="append", help="limit to this target; repeatable")
        if name == "render":
            p.add_argument("--dry-run", action="store_true", help="print the plan, write nothing")
            p.add_argument("--force", action="store_true", help="overwrite files edited outside the repo")
            p.add_argument("--create", action="store_true", help="render even when the agent home does not exist")
        if name == "build":
            p.add_argument("--out", required=True, help="output folder")
        if name == "info":
            p.add_argument("--json", action="store_true", help="machine-readable output for the setup guide")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        command, _ = COMMANDS[args.command]
        return int(command(args, Workspace.discover()))
    except AgenterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return int(Exit.ERROR)


if __name__ == "__main__":
    sys.exit(main())
