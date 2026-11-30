from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from agentify.layers import Parent, describe, fetch, resolve
from agentify.render import render_target
from agentify.targets import load_targets
from agentify.workspace import AgenterError, Config, Workspace

TENANT = """
name = "acme"
prefix = "acme"
extends = {{ url = "{url}", ref = "{ref}" }}
overrides = {overrides}
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_tenant(
    root: Path, url: str = "https://git.example/group/repo.git", ref: str = "v1.0.0", overrides: str = "[]"
) -> Workspace:
    write(root / "tenant.toml", TENANT.format(url=url, ref=ref, overrides=overrides))
    return Workspace(root)


@pytest.fixture
def tenant(tmp_path: Path, workspace: Workspace) -> Workspace:
    """A tenant on top of the core in `workspace`, found through parent_path."""
    ws = make_tenant(tmp_path / "tenant")
    write(ws.root / "rules" / "config.toml", '[acme]\nteam = "Platform"\n')
    write(ws.root / "rules" / "modules" / "acme-extra.md", "## Extra\n\nTeam {{acme.team}}, {{> acme-rows}}\n")
    write(ws.root / "rules" / "references" / "acme-notes.md", "# Notes\n")
    write(ws.root / "rules" / "blocks" / "acme-rows.md", "shared rows")
    write(ws.local_dir / "config.toml", f"[owner]\nname = \"Jo\"\n\n[layers.parent_path]\nrepo = '{workspace.root}'\n")
    write(ws.local_dir / "blocks" / "people.md", "| Ann | Lead |")
    return ws


def main_file(ws: Workspace) -> str:
    chain = resolve(ws)
    config = chain.person(Config.load(ws.local_dir))
    target = next(t for t in load_targets(chain.targets_file, config) if t.name == "single")
    return render_target(chain, config, target)[0].content


def test_chain_order_and_merge(tenant: Workspace) -> None:
    chain = resolve(tenant)
    assert [(layer.name, layer.source) for layer in chain.layers] == [("core", "path"), ("acme", "workspace")]
    assert [p.name for p in chain.modules] == ["acme-extra.md", "optional.md"]
    assert [p.name for p in chain.references] == ["acme-notes.md", "facts.md"]
    main = main_file(tenant)
    assert main.index("# Rules") < main.index("## Extra") < main.index("## Optional")
    assert "Owner Jo." in main
    assert "Team Platform, shared rows" in main
    assert "| Ann | Lead |" in main


def test_local_value_wins_over_tenant(tenant: Workspace) -> None:
    cfg = tenant.local_dir / "config.toml"
    write(cfg, cfg.read_text(encoding="utf-8") + '\n[acme]\nteam = "Mine"\n')
    write(tenant.local_dir / "blocks" / "acme-rows.md", "my rows")
    assert "Team Mine, my rows" in main_file(tenant)


def test_tenant_toggles_parent_module(tenant: Workspace) -> None:
    write(tenant.root / "rules" / "config.toml", '[acme]\nteam = "Platform"\n\n[modules]\noptional = false\n')
    assert "## Optional" not in main_file(tenant)


def test_override_needs_listing(tenant: Workspace) -> None:
    write(tenant.root / "rules" / "modules" / "optional.md", "## Optional, acme edition\n")
    with pytest.raises(AgenterError, match="replaces a parent file"):
        resolve(tenant)
    make_tenant(tenant.root, overrides='["optional"]')
    assert "## Optional, acme edition" in main_file(tenant)


def test_preamble_override(tenant: Workspace) -> None:
    write(tenant.root / "rules" / "preamble.md", "# Acme rules\n")
    with pytest.raises(AgenterError, match="parent preamble"):
        resolve(tenant)
    make_tenant(tenant.root, overrides='["preamble"]')
    assert main_file(tenant).split("\n")[1] == "# Acme rules"


def test_new_file_needs_prefix(tenant: Workspace) -> None:
    write(tenant.root / "rules" / "references" / "loose.md", "# Loose\n")
    with pytest.raises(AgenterError, match=r"must be named acme-<name>\.md"):
        resolve(tenant)


def test_override_without_parent_file(tenant: Workspace) -> None:
    make_tenant(tenant.root, overrides='["gone"]')
    with pytest.raises(AgenterError, match=r"no parent layer has gone\.md"):
        resolve(tenant)


def test_unfetched_parent(tmp_path: Path) -> None:
    ws = make_tenant(tmp_path / "alone")
    with pytest.raises(AgenterError, match="agentify fetch"):
        resolve(ws)


def test_repo_name_from_url() -> None:
    assert Parent("https://git.example/g/agentify.git", "v1").repo == "agentify"
    assert Parent("git@git.example:g/agentify-tenant-acme.git", "v1").repo == "agentify-tenant-acme"
    assert Parent("C:\\repos\\agentify", "v1").repo == "agentify"


def test_describe(tenant: Workspace, workspace: Workspace) -> None:
    write(workspace.example_dir / "config.toml", '[owner]\nname = "Jane"\nrole = "Dev"\n')
    write(workspace.example_dir / "blocks" / "people.md", "| x | y |")
    write(tenant.example_dir / "config.toml", '[machine]\nhostname = "H"\n\n[render]\ntargets = ["single"]\n')
    write(tenant.example_dir / "blocks" / "acme-profiles.md", "| p |")
    facts = describe(tenant, resolve(tenant))
    assert facts["kind"] == "tenant"
    assert [layer["name"] for layer in facts["chain"]] == ["core", "acme"]
    assert facts["missing"] == {"keys": ["owner.role", "machine.hostname"], "blocks": ["acme-profiles"]}
    assert facts["guide"].endswith(str(Path("engine") / "guides" / "setup.md"))
    assert describe(workspace, resolve(workspace))["kind"] == "core"


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
    )


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_fetch_checks_out_the_pinned_ref(tmp_path: Path, workspace: Workspace) -> None:
    _git(workspace.root, "init", "--quiet", "-b", "main")
    _git(workspace.root, "add", "engine/targets.toml", "rules")
    _git(workspace.root, "commit", "--quiet", "-m", "core")
    _git(workspace.root, "tag", "v1.0.0")
    write(workspace.root / "rules" / "modules" / "later.md", "## Later\n")
    _git(workspace.root, "add", "rules")
    _git(workspace.root, "commit", "--quiet", "-m", "later")

    ws = make_tenant(tmp_path / "fetched", url=workspace.root.as_posix(), ref="v1.0.0")
    write(ws.local_dir / "config.toml", '[owner]\nname = "Jo"\n')
    write(ws.local_dir / "blocks" / "people.md", "| Ann | Lead |")
    chain = fetch(ws, log=lambda _: None)
    assert chain.core.source == "fetched"
    assert chain.core.root == ws.parents_dir / "repo"
    assert "## Later" not in main_file(ws)

    make_tenant(ws.root, url=workspace.root.as_posix(), ref="main")
    with pytest.raises(AgenterError, match="not checked out at main"):
        resolve(ws)
    fetch(ws, log=lambda _: None)
    assert "## Later" in main_file(ws)
