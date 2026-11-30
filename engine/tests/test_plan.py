from __future__ import annotations

from agentify.layers import Chain
from agentify.plan import BACKUP_SUFFIX, Kind, apply, plan
from agentify.render import render_target
from agentify.state import StateStore
from agentify.targets import load_targets
from agentify.workspace import Config


def setup(chain: Chain, config: Config, name: str = "single"):
    target = next(t for t in load_targets(chain.targets_file, config) if t.name == name)
    return target, StateStore(config.state_dir)


def run(chain: Chain, config: Config, target, state: StateStore):
    actions = plan(target.name, render_target(chain, config, target), state)
    if not any(a.kind.is_drift for a in actions):
        apply(target.name, actions, state)
    return actions


def test_adopt_backs_up_then_is_idempotent(chain: Chain, config: Config) -> None:
    target, state = setup(chain, config)
    main = target.home / "MAIN.md"
    main.write_bytes(b"old\r\n")  # CRLF as an editor on Windows would leave it
    kinds = {a.path.name: a.kind for a in run(chain, config, target, state)}
    assert kinds == {"MAIN.md": Kind.ADOPT, "facts.md": Kind.CREATE}
    assert (target.home / ("MAIN.md" + BACKUP_SUFFIX)).read_text(encoding="utf-8") == "old\n"
    assert {a.kind for a in run(chain, config, target, state)} == {Kind.SAME}


def test_hand_edit_is_drift(chain: Chain, config: Config) -> None:
    target, state = setup(chain, config)
    run(chain, config, target, state)
    main = target.home / "MAIN.md"
    main.write_text(main.read_text(encoding="utf-8") + "- my edit\n", encoding="utf-8")
    actions = run(chain, config, target, state)
    assert [a.kind for a in actions if a.path == main] == [Kind.DRIFT]
    assert "- my edit" in main.read_text(encoding="utf-8")
    assert state.last_written(main) != main.read_text(encoding="utf-8")


def test_template_change_is_update(chain: Chain, config: Config) -> None:
    target, state = setup(chain, config)
    run(chain, config, target, state)
    (chain.core.references_dir / "facts.md").write_text("# Facts v2\n", encoding="utf-8")
    kinds = {a.path.name: a.kind for a in run(chain, config, target, state)}
    assert kinds["facts.md"] is Kind.UPDATE


def test_disabled_module_file_is_removed_foreign_file_kept(chain: Chain, config: Config) -> None:
    target, state = setup(chain, config, "split")
    foreign = target.home / "steering" / "mine.md"
    foreign.parent.mkdir(parents=True)
    foreign.write_text("mine\n", encoding="utf-8")
    run(chain, config, target, state)
    config.values["modules"]["optional"] = False
    kinds = {a.path.name: a.kind for a in run(chain, config, target, state)}
    assert kinds["agentify-optional.md"] is Kind.REMOVE
    assert not (target.home / "steering" / "agentify-optional.md").exists()
    assert foreign.exists()
