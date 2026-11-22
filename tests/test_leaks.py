from pathlib import Path

from agentify.leaks import describe_leaks, find_leaks, personal_values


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
