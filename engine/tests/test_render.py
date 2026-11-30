from __future__ import annotations

import pytest

from agentify.layers import Chain, resolve
from agentify.render import render_target
from agentify.targets import HEADER, load_targets
from agentify.workspace import AgenterError, Config, Workspace


def by_name(chain: Chain, config: Config, name: str):
    return next(t for t in load_targets(chain.targets_file, config) if t.name == name)


def test_single_layout(chain: Chain, config: Config) -> None:
    target = by_name(chain, config, "single")
    outputs = render_target(chain, config, target)
    assert [o.path.relative_to(target.home).as_posix() for o in outputs] == ["MAIN.md", "references/facts.md"]
    main = outputs[0].content
    assert main.startswith(HEADER + "\n# Rules")
    assert "Owner Jane Doe. Read `~/.single/references/facts.md`." in main
    assert "\n\n## Optional\n\n| Sam | Manager |\n" in main


def test_split_layout(chain: Chain, config: Config) -> None:
    target = by_name(chain, config, "split")
    outputs = {o.path.name: o.content for o in render_target(chain, config, target)}
    assert set(outputs) == {"agentify-preamble.md", "agentify-optional.md", "agentify-ref-facts.md"}
    assert outputs["agentify-preamble.md"].startswith("---\ninclusion: always\n---\n")
    assert outputs["agentify-ref-facts.md"].startswith("---\ninclusion: manual\n---\n")
    assert "~/.split/steering/agentify-ref-facts.md" in outputs["agentify-preamble.md"]


def test_module_toggle(workspace: Workspace) -> None:
    cfg = workspace.local_dir / "config.toml"
    cfg.write_text(cfg.read_text(encoding="utf-8").replace("optional = true", "optional = false"), encoding="utf-8")
    chain = resolve(workspace)
    config = chain.person(Config.load(workspace.local_dir))
    main = render_target(chain, config, by_name(chain, config, "single"))[0].content
    assert "Optional" not in main


def test_errors_are_collected(workspace: Workspace, chain: Chain, config: Config) -> None:
    (workspace.local_dir / "blocks" / "people.md").unlink()
    del config.values["owner"]["name"]
    with pytest.raises(AgenterError) as info:
        render_target(chain, config, by_name(chain, config, "single"))
    assert "undefined variable owner.name" in str(info.value)
    assert "missing block" in str(info.value)


def test_unknown_target(chain: Chain, config: Config) -> None:
    with pytest.raises(AgenterError, match="unknown target"):
        load_targets(chain.targets_file, config, ["nope"])


def test_target_spec_missing_key(chain: Chain, config: Config) -> None:
    text = chain.targets_file.read_text(encoding="utf-8").replace('main_file = "MAIN.md"\n', "")
    chain.targets_file.write_text(text, encoding="utf-8")
    with pytest.raises(AgenterError, match="missing main_file"):
        load_targets(chain.targets_file, config)
