"""Placeholder expansion.

Syntax, applied in this order so a block may itself contain placeholders:

- ``{{> name}}``                         content of ``name.md`` in the first blocks folder that has it
- ``<!-- if a.b -->...<!-- endif -->``   kept only when ``a.b`` is set and truthy; no nesting. When the opening
  marker ends its line, the newline after the closing marker goes with it.
- ``{{ref:file.md}}``                    path of a reference file for the current agent
- ``{{a.b}}``                            scalar value; missing or empty is an error
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

RE_BLOCK = re.compile(r"\{\{> ([\w-]+)\}\}")
# Line form (marker followed by a newline) also drops the newline after endif; inline form keeps it.
RE_IF = re.compile(r"<!-- if ([\w.-]+) -->(?:\n(.*?)<!-- endif -->\n?|(.*?)<!-- endif -->)", re.S)
RE_REF = re.compile(r"\{\{ref:([\w.-]+)\}\}")
RE_VAR = re.compile(r"\{\{([\w.]+)\}\}")
CONDITIONAL_MARKERS = ("<!-- if ", "<!-- endif -->")

_MISSING = object()


def lookup(data: Mapping[str, Any], dotted: str, default: Any = _MISSING) -> Any:
    current: Any = data
    for part in dotted.split("."):
        if not isinstance(current, Mapping) or part not in current:
            if default is _MISSING:
                raise KeyError(dotted)
            return default
        current = current[part]
    return current


@dataclass
class Expander:
    """Expands one agent's view of the template; collects every error instead of stopping at the first."""

    values: Mapping[str, Any]
    blocks_dirs: Sequence[Path]
    ref_path: Callable[[str], str]
    errors: list[str] = field(default_factory=list)

    def expand(self, text: str, where: str) -> str:
        text = RE_BLOCK.sub(lambda m: self._block(m, where), text)
        text = RE_IF.sub(self._conditional, text)
        text = RE_REF.sub(lambda m: self.ref_path(m.group(1)), text)
        text = RE_VAR.sub(lambda m: self._scalar(m, where), text)
        for marker in CONDITIONAL_MARKERS:
            if marker in text:
                self.errors.append(f"{where}: unbalanced conditional marker {marker.strip()!r}")
        return text

    def _block(self, match: re.Match[str], where: str) -> str:
        name = f"{match.group(1)}.md"
        for folder in self.blocks_dirs:
            if (folder / name).is_file():
                return (folder / name).read_text(encoding="utf-8").rstrip("\n")
        self.errors.append(f"{where}: missing block {name} (looked in {', '.join(map(str, self.blocks_dirs))})")
        return match.group(0)

    def _conditional(self, match: re.Match[str]) -> str:
        body = match.group(2) if match.group(2) is not None else match.group(3)
        return body if lookup(self.values, match.group(1), None) else ""

    def _scalar(self, match: re.Match[str], where: str) -> str:
        name = match.group(1)
        value = lookup(self.values, name, None)
        if value is None:
            self.errors.append(f"{where}: undefined variable {name}")
        elif value == "" or isinstance(value, Mapping | list):
            self.errors.append(f"{where}: variable {name} is empty or not a scalar")
        else:
            return str(value)
        return match.group(0)
