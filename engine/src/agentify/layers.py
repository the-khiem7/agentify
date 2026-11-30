"""Layers: the core and the tenants that extend it, resolved into one chain and merged.

A tenant names its parent in tenant.toml; the parent is found through `[layers.parent_path]` in the
workspace's personal/local/config.toml, else in `.agentify/parents/<repo>/`, written by `agentify fetch`.
Merge order is core first; a later layer wins. Files merge by name: a tenant adds `<prefix>-<name>.md`
files and replaces a parent file only when the name is listed under `overrides`.
"""

from __future__ import annotations

import re
import subprocess
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agentify.workspace import (
    TARGETS_FILE,
    TENANT_FILE,
    AgenterError,
    Config,
    Workspace,
    deep_merge,
    read_toml,
)

CORE = "core"
TENANT = "tenant"
PREAMBLE = "preamble"
RE_PREFIX = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


@dataclass(frozen=True)
class Parent:
    url: str
    ref: str

    @property
    def repo(self) -> str:
        """`https://host/group/agentify.git` -> `agentify`: the key for parent_path and the fetch folder."""
        name = re.split(r"[/\\:]", self.url.rstrip("/\\"))[-1]
        return name.removesuffix(".git")


@dataclass(frozen=True)
class Layer:
    root: Path
    name: str
    kind: str
    prefix: str = ""
    parent: Parent | None = None
    overrides: tuple[str, ...] = ()
    source: str = "workspace"  # workspace, path (parent_path) or fetched (.agentify/parents)

    @classmethod
    def load(cls, root: Path, source: str = "workspace") -> Layer:
        tenant_file = root / TENANT_FILE
        if tenant_file.is_file():
            return cls._tenant(root, read_toml(tenant_file), source)
        if (root / TARGETS_FILE).is_file():
            return cls(root, CORE, CORE, source=source)
        raise AgenterError(f"{root} is neither an agentify core ({TARGETS_FILE}) nor a tenant ({TENANT_FILE})")

    @classmethod
    def _tenant(cls, root: Path, data: dict[str, Any], source: str) -> Layer:
        where = root / TENANT_FILE
        name, prefix, extends = data.get("name"), data.get("prefix"), data.get("extends")
        overrides = data.get("overrides", [])
        if not isinstance(name, str) or not name:
            raise AgenterError(f"{where}: `name` must be a non-empty string")
        if not isinstance(prefix, str) or not RE_PREFIX.fullmatch(prefix):
            raise AgenterError(f'{where}: `prefix` must be lowercase letters, digits and hyphens, e.g. "acme"')
        if not (
            isinstance(extends, dict) and isinstance(extends.get("url"), str) and isinstance(extends.get("ref"), str)
        ):
            raise AgenterError(f'{where}: `extends` must be {{ url = "<git url>", ref = "<tag or commit>" }}')
        if not (isinstance(overrides, list) and all(isinstance(o, str) for o in overrides)):
            raise AgenterError(f"{where}: `overrides` must be a list of file names without .md")
        return cls(root, name, TENANT, prefix, Parent(extends["url"], extends["ref"]), tuple(overrides), source)

    @property
    def content_dir(self) -> Path:
        return self.root / "rules"

    @property
    def preamble_file(self) -> Path:
        return self.content_dir / f"{PREAMBLE}.md"

    @property
    def modules_dir(self) -> Path:
        return self.content_dir / "modules"

    @property
    def references_dir(self) -> Path:
        return self.content_dir / "references"

    @property
    def blocks_dir(self) -> Path:
        return self.content_dir / "blocks"

    @property
    def config_file(self) -> Path:
        return self.content_dir / "config.toml"

    @property
    def example_dir(self) -> Path:
        return self.root / "personal" / "example"

    def shared_files(self) -> Iterator[Path]:
        """Every committed file this layer renders from, for the leak check."""
        for path in (self.preamble_file, self.config_file):
            if path.is_file():
                yield path
        for folder in (self.modules_dir, self.references_dir, self.blocks_dir):
            yield from sorted(folder.glob("*.md"))
        yield from sorted(p for p in self.example_dir.rglob("*") if p.is_file())


def _files(folder: Path) -> dict[str, Path]:
    return {p.stem: p for p in sorted(folder.glob("*.md"))}


@dataclass(frozen=True)
class Chain:
    """Layers from core to the workspace, with the merged file set."""

    layers: tuple[Layer, ...]
    preamble: Path | None
    modules: tuple[Path, ...]
    references: tuple[Path, ...]

    @property
    def core(self) -> Layer:
        return self.layers[0]

    @property
    def leaf(self) -> Layer:
        return self.layers[-1]

    @property
    def targets_file(self) -> Path:
        return self.core.root / TARGETS_FILE

    def shared_values(self) -> dict[str, Any]:
        values: dict[str, Any] = {}
        for layer in self.layers:
            if layer.config_file.is_file():
                values = deep_merge(values, read_toml(layer.config_file))
        return values

    def shared_blocks(self) -> tuple[Path, ...]:
        """Block folders of the layers, nearest layer first."""
        return tuple(layer.blocks_dir for layer in reversed(self.layers))

    def person(self, config: Config) -> Config:
        """A person's config on top of what the layers share."""
        return config.layered(self.shared_values(), self.shared_blocks())

    def example_values(self) -> dict[str, Any]:
        values: dict[str, Any] = {}
        for layer in self.layers:
            path = layer.example_dir / "config.toml"
            if path.is_file():
                values = deep_merge(values, read_toml(path))
        return values

    def example(self) -> Config:
        """Every layer's personal/example/ merged, on top of the shared values: what `check` renders."""
        dirs = tuple(layer.example_dir / "blocks" for layer in reversed(self.layers))
        return self.person(Config(self.leaf.example_dir, self.example_values(), dirs))


def build(layers: tuple[Layer, ...]) -> Chain:
    """Merge the files of the layers, core first, enforcing the prefix and overrides rules."""
    errors: list[str] = []
    modules: dict[str, Path] = {}
    references: dict[str, Path] = {}
    preamble: Path | None = None
    for layer in layers:
        own_modules, own_refs = _files(layer.modules_dir), _files(layer.references_dir)
        own_preamble = layer.preamble_file if layer.preamble_file.is_file() else None
        if layer.kind == TENANT:
            errors += _check_tenant(layer, own_modules, own_refs, own_preamble, modules, references, preamble)
        modules.update(own_modules)
        references.update(own_refs)
        preamble = own_preamble or preamble
    if errors:
        raise AgenterError("layer errors:\n  " + "\n  ".join(errors))
    return Chain(
        layers,
        preamble,
        tuple(modules[k] for k in sorted(modules)),
        tuple(references[k] for k in sorted(references)),
    )


def _check_tenant(
    layer: Layer,
    own_modules: dict[str, Path],
    own_refs: dict[str, Path],
    own_preamble: Path | None,
    modules: dict[str, Path],
    references: dict[str, Path],
    preamble: Path | None,
) -> list[str]:
    errors: list[str] = []
    where = f"{layer.name} ({layer.root})"
    parent_names = {*modules, *references, *([PREAMBLE] if preamble else [])}
    own_names = {*own_modules, *own_refs, *([PREAMBLE] if own_preamble else [])}
    for name in layer.overrides:
        if name not in parent_names:
            errors.append(f"{where}: overrides lists {name!r}, but no parent layer has {name}.md")
        elif name not in own_names:
            errors.append(f"{where}: overrides lists {name!r}, but this layer has no {name}.md")
    for folder, own, merged in (("modules", own_modules, modules), ("references", own_refs, references)):
        for name in own:
            if name in merged and name not in layer.overrides:
                errors.append(f"{where}: {folder}/{name}.md replaces a parent file; list {name!r} under overrides")
            elif name not in merged and not name.startswith(f"{layer.prefix}-"):
                errors.append(f"{where}: {folder}/{name}.md is new, so it must be named {layer.prefix}-<name>.md")
    if own_preamble and preamble and PREAMBLE not in layer.overrides:
        errors.append(f"{where}: preamble.md replaces the parent preamble; list 'preamble' under overrides")
    return errors


# --- finding and fetching parents -------------------------------------------------------------


def git(*args: str | Path) -> str:
    try:
        done = subprocess.run(["git", *map(str, args)], capture_output=True, text=True, check=False)
    except FileNotFoundError as exc:
        raise AgenterError("git is not on PATH") from exc
    if done.returncode != 0:
        raise AgenterError(f"git {' '.join(map(str, args))} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def _commit_of(root: Path, ref: str) -> str | None:
    """The commit `ref` names in the checkout at `root`, preferring a remote branch over a stale local one."""
    for candidate in (f"origin/{ref}", ref):
        try:
            return git("-C", root, "rev-parse", "--verify", "--quiet", f"{candidate}^{{commit}}")
        except AgenterError:
            continue
    return None


def parent_paths(workspace: Workspace) -> dict[str, Path]:
    """`[layers.parent_path]` in the workspace's personal/local/config.toml: repo name -> folder."""
    config = workspace.local_dir / "config.toml"
    if not config.is_file():
        return {}
    table = read_toml(config).get("layers", {}).get("parent_path", {})
    return {repo: (workspace.root / folder).resolve() for repo, folder in table.items()}


def _locate(workspace: Workspace, parent: Parent, paths: dict[str, Path]) -> tuple[Path, str]:
    if parent.repo in paths:
        root = paths[parent.repo]
        if not root.is_dir():
            raise AgenterError(f"personal/local/config.toml [layers.parent_path] {parent.repo} = {root} does not exist")
        return root, "path"
    root = workspace.parents_dir / parent.repo
    hint = f"run `uv run agentify fetch` ({parent.repo} @ {parent.ref})"
    if not (root / ".git").exists():
        raise AgenterError(f"parent layer {parent.repo} is not fetched; {hint}")
    head, wanted = git("-C", root, "rev-parse", "HEAD"), _commit_of(root, parent.ref)
    if head != wanted:
        raise AgenterError(f"parent layer {parent.repo} is not checked out at {parent.ref}; {hint}")
    return root, "fetched"


def _walk(workspace: Workspace, step: Callable[[Parent], tuple[Path, str]]) -> Chain:
    layers = [Layer.load(workspace.root)]
    seen = {workspace.root.resolve()}
    while (parent := layers[0].parent) is not None:
        root, source = step(parent)
        if root.resolve() in seen:
            raise AgenterError(f"layer cycle: {root} is already in the chain")
        seen.add(root.resolve())
        layers.insert(0, Layer.load(root, source))
    return build(tuple(layers))


def resolve(workspace: Workspace) -> Chain:
    paths = parent_paths(workspace)
    return _walk(workspace, lambda parent: _locate(workspace, parent, paths))


def fetch(workspace: Workspace, log: Callable[[str], None] = print) -> Chain:
    """Check out every parent layer at its ref into .agentify/parents/<repo>/, unless parent_path points elsewhere."""
    paths = parent_paths(workspace)

    def step(parent: Parent) -> tuple[Path, str]:
        if parent.repo in paths:
            log(f"[{parent.repo}] using {paths[parent.repo]} (personal/local/config.toml [layers.parent_path])")
            return _locate(workspace, parent, paths)
        root = workspace.parents_dir / parent.repo
        if (root / ".git").exists():
            git("-C", root, "remote", "set-url", "origin", parent.url)
            git("-C", root, "fetch", "--quiet", "--tags", "--force", "origin")
        else:
            root.parent.mkdir(parents=True, exist_ok=True)
            git("clone", "--quiet", "--no-checkout", parent.url, root)
        commit = _commit_of(root, parent.ref)
        if commit is None:
            raise AgenterError(f"{parent.ref} not found in {parent.url}")
        git("-C", root, "checkout", "--quiet", "--force", "--detach", commit)
        log(f"[{parent.repo}] {parent.ref} -> {commit[:12]} in {root}")
        return root, "fetched"

    return _walk(workspace, step)


# --- what the setup guide needs to know -------------------------------------------------------

SKIPPED_TABLES = frozenset({"render", "modules", "layers"})


def _leaf_keys(table: dict[str, Any], prefix: str = "") -> Iterator[str]:
    for key, value in table.items():
        if isinstance(value, dict):
            if not prefix and key in SKIPPED_TABLES:
                continue
            yield from _leaf_keys(value, f"{prefix}{key}.")
        else:
            yield f"{prefix}{key}"


def _has(values: dict[str, Any], dotted: str) -> bool:
    current: Any = values
    for part in dotted.split("."):
        if not isinstance(current, dict) or part not in current:
            return False
        current = current[part]
    return True


def describe(workspace: Workspace, chain: Chain) -> dict[str, Any]:
    """Kind of repository, the chain, and what personal/local/ still lacks against every layer's personal/example/."""
    local_config = workspace.local_dir / "config.toml"
    have = chain.shared_values()
    if local_config.is_file():
        have = deep_merge(have, read_toml(local_config))
    block_dirs = (workspace.local_dir / "blocks", *chain.shared_blocks())
    example_blocks = sorted({p.stem for layer in chain.layers for p in (layer.example_dir / "blocks").glob("*.md")})
    return {
        "kind": workspace.kind,
        "root": str(workspace.root),
        "chain": [
            {
                "name": layer.name,
                "kind": layer.kind,
                "root": str(layer.root),
                "source": layer.source,
                **({"extends": layer.parent.url, "ref": layer.parent.ref} if layer.parent else {}),
            }
            for layer in chain.layers
        ],
        "personal": {"path": str(workspace.local_dir), "exists": local_config.is_file()},
        "missing": {
            "keys": [k for k in _leaf_keys(chain.example_values()) if not _has(have, k)],
            "blocks": [b for b in example_blocks if not any((d / f"{b}.md").is_file() for d in block_dirs)],
        },
        "examples": [str(layer.example_dir) for layer in chain.layers],
        "guide": str(chain.core.root / "engine" / "guides" / "setup.md"),
    }
