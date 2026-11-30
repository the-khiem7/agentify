from __future__ import annotations

from pathlib import Path

import pytest

from agentify.layers import Chain, resolve
from agentify.workspace import Config, Workspace

TARGETS = """
[single]
home = "{home}/single"
layout = "single"
main_file = "MAIN.md"
references_dir = "references"
references_label = "~/.single/references/"
ref_path = "~/.single/references/{{name}}"

[split]
home = "{home}/split"
layout = "split"
steering_dir = "steering"
prefix = "agentify-"
references_label = "~/.split/steering/agentify-ref-*.md"
ref_path = "~/.split/steering/agentify-ref-{{name}}"
"""

CONFIG = """
[owner]
name = "Jane Doe"
alt_name = ""

[modules]
optional = true
"""


@pytest.fixture
def workspace(tmp_path: Path) -> Workspace:
    root = tmp_path / "repo"
    (root / "rules" / "modules").mkdir(parents=True)
    (root / "rules" / "references").mkdir(parents=True)
    (root / "engine").mkdir()
    homes = tmp_path / "homes"
    (homes / "single").mkdir(parents=True)
    (homes / "split").mkdir(parents=True)
    (root / "engine" / "targets.toml").write_text(TARGETS.format(home=homes.as_posix()), encoding="utf-8")
    (root / "rules" / "preamble.md").write_text(
        "# Rules\n\nOwner {{owner.name}}<!-- if owner.alt_name --> / {{owner.alt_name}}<!-- endif -->."
        " Read `{{ref:facts.md}}`.\n",
        encoding="utf-8",
    )
    (root / "rules" / "modules" / "optional.md").write_text("## Optional\n\n{{> people}}\n", encoding="utf-8")
    (root / "rules" / "references" / "facts.md").write_text("# Facts\n", encoding="utf-8")
    local = root / "personal" / "local"
    (local / "blocks").mkdir(parents=True)
    (local / "config.toml").write_text(CONFIG, encoding="utf-8")
    (local / "blocks" / "people.md").write_text("| Sam | Manager |\n", encoding="utf-8")
    return Workspace(root)


@pytest.fixture
def config(workspace: Workspace) -> Config:
    return resolve(workspace).person(Config.load(workspace.local_dir))


@pytest.fixture
def chain(workspace: Workspace) -> Chain:
    return resolve(workspace)
