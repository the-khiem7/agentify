"""What was last written to each managed file, for drift detection."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_normalized(path: Path) -> str | None:
    """File content with CRLF folded to LF, or None when absent; editors on Windows may rewrite line endings."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.is_file() else None


class StateStore:
    """`<config>/.state/state.json` maps target -> path -> hash; `last/` keeps a copy of each file as written."""

    def __init__(self, state_dir: Path) -> None:
        self.dir = state_dir
        self.file = state_dir / "state.json"
        self._data: dict[str, dict[str, str]] = (
            json.loads(self.file.read_text(encoding="utf-8")) if self.file.is_file() else {}
        )

    def managed(self, target: str) -> dict[str, str]:
        return dict(self._data.get(target, {}))

    def recorded(self, target: str, path: Path) -> str | None:
        return self._data.get(target, {}).get(str(path))

    def record(self, target: str, path: Path, content: str, *, keep_copy: bool = True) -> None:
        self._data.setdefault(target, {})[str(path)] = digest(content)
        if keep_copy:
            copy = self._copy_path(path)
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_text(content, encoding="utf-8", newline="\n")

    def forget(self, target: str, path: Path) -> None:
        self._data.get(target, {}).pop(str(path), None)

    def last_written(self, path: Path) -> str:
        copy = self._copy_path(path)
        return copy.read_text(encoding="utf-8") if copy.is_file() else ""

    def save(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        self.file.write_text(json.dumps(self._data, indent=2, sort_keys=True), encoding="utf-8")

    def _copy_path(self, path: Path) -> Path:
        return self.dir / "last" / hashlib.sha256(str(path).encode()).hexdigest()[:16]
