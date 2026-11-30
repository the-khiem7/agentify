import argparse
import shutil
from pathlib import Path

import pytest

from agentify.cli import cmd_check
from agentify.layers import resolve
from agentify.leaks import describe_leaks, find_leaks, personal_values
from agentify.workspace import AgenterError, Workspace


def _check(ws: Workspace) -> None:
    cmd_check(argparse.Namespace(config_dir=None, target=None), ws)


def test_check_accepts_values_copied_from_the_example(workspace: Workspace) -> None:
    shutil.copytree(workspace.local_dir, workspace.example_dir)
    _check(workspace)


def test_check_still_reports_a_value_missing_from_the_example(workspace: Workspace) -> None:
    shutil.copytree(workspace.local_dir, workspace.example_dir)
    (workspace.local_dir / "blocks" / "people.md").write_text("| Robin | Director |\n", encoding="utf-8")
    (workspace.example_dir / "blocks" / "people.md").write_text("| Sam | Manager |\n", encoding="utf-8")
    (workspace.root / "rules" / "modules" / "optional.md").write_text("| Robin | Director |\n", encoding="utf-8")
    with pytest.raises(AgenterError, match="Robin"):
        _check(workspace)


def test_shared_files_leave_out_the_persons_own_folder(workspace: Workspace) -> None:
    shutil.copytree(workspace.local_dir, workspace.example_dir)
    shared = {p.relative_to(workspace.root).as_posix() for p in resolve(workspace).leaf.shared_files()}
    assert "personal/example/config.toml" in shared
    assert not any(name.startswith("personal/local/") for name in shared)


def test_find_leaks_names_each_value(tmp_path: Path) -> None:
    (tmp_path / "blocks").mkdir()
    (tmp_path / "config.toml").write_text('[owner]\nname = "Pat Example"\nshort_name = "Pat"\n', encoding="utf-8")
    (tmp_path / "blocks" / "people.md").write_text("| Robin | manager |\n", encoding="utf-8")
    mine = personal_values(tmp_path)
    assert mine == {"Pat Example", "| Robin | manager |"}
    leaks = find_leaks(["owner: Pat Example", "| Robin | manager |"], mine)
    assert leaks == ["Pat Example", "| Robin | manager |"]
    assert describe_leaks(leaks) == "\n  Pat Example\n  | Robin | manager |"
    assert find_leaks(["nothing here"], mine) == []
