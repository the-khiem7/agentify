from __future__ import annotations

from pathlib import Path

from agentify.template import Expander


def make(tmp_path: Path, values: dict) -> Expander:
    return Expander(values, [tmp_path], lambda name: f"~/.x/{name}")


def test_scalar_and_ref(tmp_path: Path) -> None:
    exp = make(tmp_path, {"owner": {"name": "Jane"}})
    assert exp.expand("{{owner.name}} reads {{ref:a.md}}", "t") == "Jane reads ~/.x/a.md"
    assert exp.errors == []


def test_missing_and_empty_scalar_are_errors(tmp_path: Path) -> None:
    exp = make(tmp_path, {"owner": {"email": ""}})
    exp.expand("{{owner.name}} {{owner.email}}", "t")
    assert exp.errors == ["t: undefined variable owner.name", "t: variable owner.email is empty or not a scalar"]


def test_inline_conditional(tmp_path: Path) -> None:
    text = "A<!-- if x.on --> B<!-- endif -->."
    assert make(tmp_path, {"x": {"on": "yes"}}).expand(text, "t") == "A B."
    assert make(tmp_path, {"x": {"on": ""}}).expand(text, "t") == "A."
    assert make(tmp_path, {}).expand(text, "t") == "A."


def test_line_conditional_removes_whole_lines(tmp_path: Path) -> None:
    text = "a\n<!-- if x -->\nb\n<!-- endif -->\nc\n"
    assert make(tmp_path, {}).expand(text, "t") == "a\nc\n"
    assert make(tmp_path, {"x": True}).expand(text, "t") == "a\nb\nc\n"


def test_block_may_contain_placeholders(tmp_path: Path) -> None:
    (tmp_path / "rows.md").write_text("| {{owner.name}} |\n", encoding="utf-8")
    assert make(tmp_path, {"owner": {"name": "Jane"}}).expand("{{> rows}}", "t") == "| Jane |"


def test_missing_block_and_unbalanced_marker(tmp_path: Path) -> None:
    exp = make(tmp_path, {})
    exp.expand("{{> nope}} <!-- endif -->", "t")
    assert any("missing block" in e for e in exp.errors)
    assert any("unbalanced" in e for e in exp.errors)


def test_inline_conditional_at_line_end_keeps_newline(tmp_path: Path) -> None:
    text = "a.<!-- if x --> b.<!-- endif -->\n\nc\n"
    assert make(tmp_path, {}).expand(text, "t") == "a.\n\nc\n"
    assert make(tmp_path, {"x": True}).expand(text, "t") == "a. b.\n\nc\n"
