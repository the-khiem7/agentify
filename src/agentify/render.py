"""Turn the merged layers into the files of one target."""

from __future__ import annotations

from pathlib import Path

from agentify.layers import Chain
from agentify.targets import Document, Output, Target, layout_for
from agentify.template import Expander
from agentify.workspace import AgenterError, Config


def module_key(path: Path) -> str:
    """`aws.md` -> `aws`, the key used under [modules] in config.toml."""
    return path.stem


def enabled_modules(chain: Chain, config: Config) -> list[Path]:
    return [p for p in chain.modules if config.module_enabled(module_key(p))]


def render_target(chain: Chain, config: Config, target: Target) -> list[Output]:
    """The preamble first, then the enabled modules in name order; references as separate documents."""
    expander = Expander({**config.values, "agent": target.template_vars()}, config.blocks_dirs, target.ref_path)

    def documents(paths: list[Path], kind: str) -> list[Document]:
        return [
            Document(p.name, expander.expand(p.read_text(encoding="utf-8"), f"{kind}{p.name}").rstrip("\n"))
            for p in paths
        ]

    modules = documents([chain.preamble] if chain.preamble else [], "")
    modules += documents(enabled_modules(chain, config), "modules/")
    references = documents(list(chain.references), "references/")
    if expander.errors:
        details = "\n  ".join(dict.fromkeys(expander.errors))
        raise AgenterError(f"[{target.name}] template errors:\n  {details}")
    return layout_for(target).outputs(modules, references)
