"""Find one person's values in shared files, so they never reach the shared repository."""

from __future__ import annotations

import re
import tomllib
from collections.abc import Iterable
from pathlib import Path
from typing import Any

# Keys whose values are shared by many people, so finding them in the template is not a leak.
SHARED_KEYS = frozenset({"input_languages", "reply_language", "company_prefixes"})
SKIPPED_TABLES = frozenset({"render", "modules", "layers"})
# Short or generic values (an all-caps account name, a standard C:\.repos\<x> root) match too much to be useful.
GENERIC_VALUE = re.compile(r"[A-Z]+|C:\\\.repos\\\w+")
MIN_LENGTH = 6


def personal_values(config_dir: Path) -> set[str]:
    """Distinctive strings from a person's config and block table rows. Empty when the config is absent."""
    config_file = config_dir / "config.toml"
    if not config_file.is_file():
        return set()
    values: set[str] = set()

    def walk(table: dict[str, Any]) -> None:
        for key, value in table.items():
            if isinstance(value, dict):
                if key not in SKIPPED_TABLES:
                    walk(value)
            elif isinstance(value, str) and key not in SHARED_KEYS:
                values.add(value)

    walk(tomllib.loads(config_file.read_text(encoding="utf-8")))
    for block in (config_dir / "blocks").glob("*.md"):
        values.update(line for line in block.read_text(encoding="utf-8").splitlines() if line.startswith("|"))
    return {v for v in values if len(v) >= MIN_LENGTH and not GENERIC_VALUE.fullmatch(v)}


def find_leaks(texts: Iterable[str], values: set[str]) -> list[str]:
    """The values that occur in any of the texts, sorted so the report is stable."""
    texts = list(texts)
    return sorted(value for value in values if any(value in text for text in texts))


def describe_leaks(leaks: list[str]) -> str:
    return "".join(f"\n  {value}" for value in leaks)
