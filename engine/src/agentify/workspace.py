"""Locations inside the repository and per-machine configuration."""

from __future__ import annotations

import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

TARGETS_FILE = "engine/targets.toml"
TENANT_FILE = "tenant.toml"


class AgenterError(Exception):
    """A problem the user can fix: bad config, missing value, unknown target."""


def read_toml(path: Path) -> dict[str, Any]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise AgenterError(f"{path}: {exc}") from exc


def deep_merge(base: Mapping[str, Any], over: Mapping[str, Any]) -> dict[str, Any]:
    """Tables merge key by key; any other value in `over` replaces the one in `base`."""
    result = dict(base)
    for key, value in over.items():
        current = result.get(key)
        result[key] = deep_merge(current, value) if isinstance(value, dict) and isinstance(current, dict) else value
    return result


@dataclass(frozen=True)
class Workspace:
    """The repository the command runs in: a core (engine/targets.toml) or a tenant (tenant.toml)."""

    root: Path

    @classmethod
    def discover(cls, start: Path | None = None) -> Workspace:
        """Walk up from `start` (default: cwd) to the first folder holding tenant.toml or engine/targets.toml."""
        here = (start or Path.cwd()).resolve()
        for candidate in (here, *here.parents):
            if (candidate / TENANT_FILE).is_file() or (candidate / TARGETS_FILE).is_file():
                return cls(candidate)
        raise AgenterError(
            f"no {TENANT_FILE} or {TARGETS_FILE} found in {here} or any parent; "
            "run from inside an agentify core or tenant repository"
        )

    @property
    def kind(self) -> str:
        return "tenant" if (self.root / TENANT_FILE).is_file() else "core"

    @property
    def local_dir(self) -> Path:
        return self.root / "personal" / "local"

    @property
    def example_dir(self) -> Path:
        return self.root / "personal" / "example"

    @property
    def parents_dir(self) -> Path:
        """Checkouts of the parent layers, written by `agentify fetch`."""
        return self.root / ".agentify" / "parents"


@dataclass(frozen=True)
class Config:
    """Values for one render: `<dir>/config.toml`, searched blocks, and where render state is kept."""

    directory: Path
    values: dict[str, Any]
    blocks_dirs: tuple[Path, ...] = ()

    @classmethod
    def load(cls, directory: Path) -> Config:
        path = directory / "config.toml"
        if not path.is_file():
            raise AgenterError(
                f"{path} not found - follow engine/guides/setup.md or copy personal/example/ to personal/local/"
            )
        return cls(directory, read_toml(path), (directory / "blocks",))

    def layered(self, shared_values: Mapping[str, Any], shared_blocks: Sequence[Path]) -> Config:
        """This config on top of the values and blocks shared by the layers; own values and blocks win."""
        return Config(self.directory, deep_merge(shared_values, self.values), (*self.blocks_dirs, *shared_blocks))

    @property
    def state_dir(self) -> Path:
        return self.directory / ".state"

    @property
    def render(self) -> dict[str, Any]:
        return self.values.get("render", {})

    def module_enabled(self, key: str) -> bool:
        return bool(self.values.get("modules", {}).get(key, True))
