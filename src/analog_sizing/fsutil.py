"""Filesystem helpers for writing through the container's bind mount.

A file the container has just written, or is about to read, can be locked for a
moment on the host side -- Windows reports ``OSError: [Errno 22] Invalid
argument`` for a path that is perfectly valid. A sizing loop writes the same
handful of files once per candidate, so it lands in that window sooner or later
and the whole search dies partway through.

Every host-side write the framework performs goes through here, so a transient
lock costs a retry rather than the run.
"""

from __future__ import annotations

import time
from pathlib import Path

__all__ = ["write_text"]


def write_text(
    path: str | Path,
    text: str,
    *,
    attempts: int = 6,
    delay: float = 0.1,
) -> Path:
    """Write *text* to *path* as UTF-8 with LF endings, retrying briefly.

    Tool inputs are consumed inside the Linux container, so the newline is
    always LF regardless of the host.
    """
    target = Path(path)
    last: OSError | None = None
    for attempt in range(attempts):
        try:
            target.write_text(text, encoding="utf-8", newline="\n")
            return target
        except OSError as exc:
            last = exc
            time.sleep(delay * (attempt + 1))
    raise OSError(
        f"could not write {target} after {attempts} attempts "
        f"({last}). If it is open in another program, close it and retry."
    )
