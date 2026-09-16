"""The bridge to Claude Code.

Two stages of this flow need an LLM in the loop rather than beside it:

* writing and then refining the gm/ID sizing script until what it predicts
  agrees with what SPICE measures (:mod:`gmid_generation`);
* steering the swarm -- when to explore, when to exploit, and when to shrink
  the search space around the incumbent (:mod:`optimizer.strategy`).

Both talk to the agent the same way: hand it a **brief** (a self-contained
Markdown task, with every number it needs already in it) and read back one
artifact of a known shape. Everything goes through the filesystem, under
``results/<design>/agent/``, so a run is inspectable and reproducible after the
fact: the brief that was sent, the reply that came back, and which attempt it
belonged to.

Backends
--------
``cli``
    Run a headless Claude Code (``claude -p``) as a subprocess, feeding the
    brief on stdin and taking the answer from stdout. Fully automatic.

``manual``
    Write the brief and stop, telling the operator which file to answer in.
    This is the mode that works when you are *already* inside Claude Code: the
    agent reading this text writes the reply file itself, then the stage is
    resumed. With ``wait_seconds`` set, it polls for the reply instead of
    stopping.

``auto`` (default)
    ``cli`` when the configured command actually resolves, ``manual`` otherwise.

``off``
    Refuse to ask. Callers that have a heuristic fallback use it; callers that
    do not raise :class:`AgentUnavailable`.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

__all__ = [
    "AgentBridge",
    "AgentError",
    "AgentUnavailable",
    "AgentReplyPending",
    "Brief",
]


class AgentError(RuntimeError):
    """The agent was asked for something and could not deliver it."""


class AgentUnavailable(AgentError):
    """No agent backend is reachable in this run."""


class AgentReplyPending(AgentError):
    """A brief is waiting to be answered; resume the stage once it is.

    Carries the paths so the caller can print something useful rather than a
    traceback -- this is a normal state of the flow, not a failure.
    """

    def __init__(self, request: Path, reply: Path, hint: str = "") -> None:
        self.request = request
        self.reply = reply
        super().__init__(
            f"waiting for an answer to {request.name}.\n"
            f"  brief  : {request}\n"
            f"  answer : {reply}\n"
            + (f"  {hint}\n" if hint else "")
        )


@dataclass
class Brief:
    """One task for the agent.

    ``stage`` and ``attempt`` name the artifacts on disk; ``suffix`` is the file
    extension of the answer, which is also what tells the agent what to write --
    ``.py`` for a script, ``.json`` for a decision.
    """

    stage: str
    attempt: int
    title: str
    body: str
    suffix: str = ".py"
    #: appended verbatim to the brief; the exact shape the answer must take
    contract: str = ""

    def text(self) -> str:
        parts = [f"# {self.title}", "", self.body.rstrip()]
        if self.contract:
            parts += ["", "## What to write back", "", self.contract.rstrip()]
        return "\n".join(parts) + "\n"

    @property
    def slug(self) -> str:
        return f"{self.stage}_{self.attempt:02d}"


@dataclass
class AgentBridge:
    """Ask Claude Code for something, and read the answer back."""

    workdir: Path
    backend: str = "auto"
    command: Sequence[str] = field(
        default_factory=lambda: ["claude", "-p", "--output-format", "text"]
    )
    #: seconds to poll for a manual reply; 0 stops the stage instead
    wait_seconds: float = 0.0
    poll_seconds: float = 3.0
    timeout: float = 1800.0
    verbose: bool = True

    def __post_init__(self) -> None:
        self.workdir = Path(self.workdir)
        self.workdir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # backend resolution
    # ------------------------------------------------------------------
    @property
    def cli_available(self) -> bool:
        return bool(self.command) and shutil.which(self.command[0]) is not None

    def resolved_backend(self) -> str:
        if self.backend != "auto":
            return self.backend
        return "cli" if self.cli_available else "manual"

    def resolved_backend_label(self) -> str:
        """Who actually answers a brief -- for the journal to record honestly.

        ``manual`` still means the agent answered: a person or another Claude
        Code session wrote the reply file. Only ``off`` means nobody did.
        """
        backend = self.resolved_backend()
        return "agent" if backend in ("cli", "manual") else backend

    def describe(self) -> str:
        resolved = self.resolved_backend()
        if resolved == "cli":
            return f"cli ({' '.join(self.command)})"
        if resolved == "manual":
            return f"manual (briefs under {self.workdir})"
        return resolved

    # ------------------------------------------------------------------
    # asking
    # ------------------------------------------------------------------
    def request_path(self, brief: Brief) -> Path:
        return self.workdir / f"{brief.slug}_request.md"

    def reply_path(self, brief: Brief) -> Path:
        return self.workdir / f"{brief.slug}_reply{brief.suffix}"

    def ask(self, brief: Brief) -> str:
        """Return the agent's answer, writing brief and answer to ``workdir``."""
        backend = self.resolved_backend()
        request = self.request_path(brief)
        reply = self.reply_path(brief)
        # Only rewrite an unchanged brief when it has actually changed. The
        # manual backend decides a reply is current by comparing modification
        # times, and rewriting identical text on every resume would make the
        # brief permanently newer than the answer written for it.
        text = brief.text()
        if not request.is_file() or request.read_text(encoding="utf-8") != text:
            _write(request, text)

        if backend == "off":
            raise AgentUnavailable(
                f"agent.backend is 'off', so {brief.title!r} cannot be asked for.\n"
                f"The brief was still written to {request}."
            )
        if backend == "cli":
            answer = self._ask_cli(brief, request)
            _write(reply, answer)
            return answer
        return self._ask_manual(brief, request, reply)

    def ask_json(self, brief: Brief) -> dict[str, Any]:
        """:meth:`ask` for a brief whose answer is a JSON object."""
        raw = self.ask(brief)
        return _loads_json(raw, self.reply_path(brief))

    # ------------------------------------------------------------------
    def _ask_cli(self, brief: Brief, request: Path) -> str:
        if self.verbose:
            print(f"  agent: running {self.command[0]} for {brief.title!r} ...")
        try:
            done = subprocess.run(
                list(self.command),
                input=brief.text(),
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=os.fspath(_repo_root()),
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise AgentError(f"{self.command[0]} failed on {request.name}: {exc}") from exc
        if done.returncode != 0:
            raise AgentError(
                f"{self.command[0]} exited {done.returncode} on {request.name}\n"
                f"{done.stderr.strip()[-2000:]}"
            )
        return _strip_fence(done.stdout)

    def _ask_manual(self, brief: Brief, request: Path, reply: Path) -> str:
        hint = (
            f"Read the brief and write the answer to {reply.name} "
            f"(a {brief.suffix} file), then resume the stage."
        )
        if reply.is_file() and reply.stat().st_mtime >= request.stat().st_mtime:
            if self.verbose:
                print(f"  agent: using the answer already in {reply.name}")
            return _strip_fence(reply.read_text(encoding="utf-8"))

        if self.wait_seconds <= 0:
            raise AgentReplyPending(request, reply, hint)

        if self.verbose:
            print(f"  agent: waiting up to {self.wait_seconds:.0f}s for {reply.name}")
            print(f"         {hint}")
        deadline = time.monotonic() + self.wait_seconds
        while time.monotonic() < deadline:
            if reply.is_file() and reply.stat().st_mtime >= request.stat().st_mtime:
                return _strip_fence(reply.read_text(encoding="utf-8"))
            time.sleep(self.poll_seconds)
        raise AgentReplyPending(request, reply, hint)


# ----------------------------------------------------------------------
def _repo_root() -> Path:
    from analog_sizing.paths import find_repo_root

    return find_repo_root()


def _write(path: Path, text: str) -> None:
    from analog_sizing.fsutil import write_text

    write_text(path, text)


def _strip_fence(text: str) -> str:
    """Drop a surrounding ```lang fence, which a chat answer often carries."""
    stripped = text.strip()
    if not stripped.startswith("```"):
        return text
    lines = stripped.splitlines()
    end = next((i for i in range(len(lines) - 1, 0, -1)
                if lines[i].strip().startswith("```")), None)
    if end is None:
        return text
    return "\n".join(lines[1:end]) + "\n"


def _loads_json(raw: str, source: Path) -> dict[str, Any]:
    text = _strip_fence(raw).strip()
    # tolerate an answer that wraps the object in prose
    if not text.startswith("{"):
        start, end = text.find("{"), text.rfind("}")
        if start >= 0 and end > start:
            text = text[start : end + 1]
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AgentError(f"{source} is not JSON: {exc}") from exc
    if not isinstance(data, Mapping):
        raise AgentError(f"{source} is JSON but not an object")
    return dict(data)
