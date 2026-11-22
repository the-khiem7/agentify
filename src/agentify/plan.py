"""Compare rendered outputs with what is on disk and decide what to do with each file."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from agentify.state import StateStore, digest, read_normalized
from agentify.targets import Output

BACKUP_SUFFIX = ".pre-agentify.bak"


class Kind(StrEnum):
    CREATE = "create"  # file absent
    SAME = "unchanged"  # file already equals the render
    UPDATE = "update"  # managed, untouched since last render, render changed
    ADOPT = "adopt"  # exists, never managed by us, differs: back it up once, then take over
    DRIFT = "drift"  # managed, but edited since our last write
    REMOVE = "remove"  # managed, no longer rendered, untouched: delete
    DRIFT_STALE = "drift-stale"  # managed, no longer rendered, but edited
    GONE = "gone"  # managed, no longer rendered, already deleted

    @property
    def is_drift(self) -> bool:
        return self in (Kind.DRIFT, Kind.DRIFT_STALE)


@dataclass(frozen=True)
class Action:
    kind: Kind
    path: Path
    content: str | None = None


def plan(target: str, outputs: Sequence[Output], state: StateStore) -> list[Action]:
    actions: list[Action] = []
    for out in outputs:
        current = read_normalized(out.path)
        recorded = state.recorded(target, out.path)
        if current is None:
            kind = Kind.CREATE
        elif recorded and digest(current) != recorded:
            kind = Kind.DRIFT
        elif current == out.content:
            kind = Kind.SAME
        elif recorded:
            kind = Kind.UPDATE
        else:
            kind = Kind.ADOPT
        actions.append(Action(kind, out.path, out.content))

    wanted = {str(o.path) for o in outputs}
    for raw, recorded in state.managed(target).items():
        if raw in wanted:
            continue
        path = Path(raw)
        current = read_normalized(path)
        if current is None:
            actions.append(Action(Kind.GONE, path))
        else:
            actions.append(Action(Kind.DRIFT_STALE if digest(current) != recorded else Kind.REMOVE, path))
    return actions


def apply(target: str, actions: Sequence[Action], state: StateStore) -> None:
    """Carry out a plan. The caller has already decided drift may be overwritten."""
    for action in actions:
        path = action.path
        match action.kind:
            case Kind.SAME:
                state.record(target, path, action.content or "")
            case Kind.CREATE | Kind.UPDATE | Kind.ADOPT | Kind.DRIFT:
                assert action.content is not None
                if action.kind is Kind.ADOPT:
                    backup = path.with_name(path.name + BACKUP_SUFFIX)
                    if not backup.exists():
                        backup.write_text(read_normalized(path) or "", encoding="utf-8", newline="\n")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(action.content, encoding="utf-8", newline="\n")
                state.record(target, path, action.content)
            case Kind.REMOVE | Kind.DRIFT_STALE:
                path.unlink()
                state.forget(target, path)
            case Kind.GONE:
                state.forget(target, path)
