"""Render one shared instruction template into the global instruction files of several coding agents."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("agentify")  # single source: `version` in pyproject.toml
except PackageNotFoundError:  # running from a source tree that was never installed
    __version__ = "0+unknown"
