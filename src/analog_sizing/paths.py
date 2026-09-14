"""Repository path anchors, discovered rather than hard-coded.

The repository can live anywhere on any machine, so the root is found in this
order:

1. ``$ANALOG_SIZING_ROOT`` -- explicit override, for unusual layouts;
2. the directory the installed package sits in, if it still looks like the
   repository (the normal case with ``pip install -e .``);
3. an upward search from the current working directory;
4. as a last resort, two levels above this file.
"""

from __future__ import annotations

import os
from pathlib import Path

#: Files that identify the repository root.
MARKERS = ("config.toml", "pyproject.toml")


def _looks_like_root(path: Path) -> bool:
    return (path / "pyproject.toml").is_file() or (path / "config.toml").is_file()


def _search_upwards(start: Path) -> Path | None:
    for candidate in (start, *start.parents):
        if _looks_like_root(candidate):
            return candidate
    return None


def find_repo_root() -> Path:
    """Locate the repository root on this machine."""
    override = os.environ.get("ANALOG_SIZING_ROOT")
    if override:
        path = Path(override).expanduser().resolve()
        if not path.is_dir():
            raise RuntimeError(
                f"ANALOG_SIZING_ROOT points at {path}, which is not a directory"
            )
        return path

    # .../<repo>/src/analog_sizing/paths.py -> .../<repo>
    package_root = Path(__file__).resolve().parents[2]
    if _looks_like_root(package_root):
        return package_root

    from_cwd = _search_upwards(Path.cwd().resolve())
    if from_cwd is not None:
        return from_cwd

    return package_root


REPO_ROOT = find_repo_root()

CONFIG_FILE = REPO_ROOT / "config.toml"
LOCAL_CONFIG_FILE = REPO_ROOT / "config.local.toml"

TOPOLOGIES_DIR = REPO_ROOT / "topologies"
TESTBENCH_DIR = REPO_ROOT / "testbenches"
RESULTS_DIR = REPO_ROOT / "results"
#: Curated sweep data. Read-only: the framework never writes here
#: (enforced by ``Config.check_writable``).
LOOKUP_DIR = REPO_ROOT / "lookup_tables"

__all__ = [
    "REPO_ROOT",
    "CONFIG_FILE",
    "LOCAL_CONFIG_FILE",
    "TOPOLOGIES_DIR",
    "TESTBENCH_DIR",
    "RESULTS_DIR",
    "LOOKUP_DIR",
    "find_repo_root",
]
