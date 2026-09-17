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

    An answer may also arrive as the reply *file*, written by the agent: a
    ``-p`` run has no terminal to answer a permission prompt, so the command
    in ``config.yaml`` pre-approves the file tools, and an agent that can
    write files will sometimes use them -- reasonably, in a repo whose
    CLAUDE.md documents a file protocol. Whichever of the two is the artifact
    wins; see :func:`_is_artifact`.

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

import ast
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
    "Usage",
    "UsageLedger",
    "SESSION",
    "describe_usage",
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


# ----------------------------------------------------------------------
# what the agent cost
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class Usage:
    """What one agent call cost, or the sum of several.

    Only the ``json`` output format carries this; under ``text`` the CLI
    prints the answer alone. A call whose cost could not be read still counts
    towards ``calls``, so a total can always say how much of itself is real --
    a log that quietly under-reports is worse than one that says it does not
    know.
    """

    calls: int = 0
    #: of those calls, how many reported their usage
    measured: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_creation_tokens: int = 0
    cache_read_tokens: int = 0
    cost_usd: float = 0.0
    seconds: float = 0.0
    models: tuple[str, ...] = ()

    @property
    def total_tokens(self) -> int:
        return (self.input_tokens + self.output_tokens
                + self.cache_creation_tokens + self.cache_read_tokens)

    @property
    def complete(self) -> bool:
        """Did every call in this total report what it cost?"""
        return self.calls > 0 and self.measured == self.calls

    def __bool__(self) -> bool:
        return self.calls > 0

    def __add__(self, other: "Usage") -> "Usage":
        if not isinstance(other, Usage):
            return NotImplemented
        models = list(self.models) + [m for m in other.models
                                      if m not in self.models]
        return Usage(
            calls=self.calls + other.calls,
            measured=self.measured + other.measured,
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
            cache_creation_tokens=(self.cache_creation_tokens
                                   + other.cache_creation_tokens),
            cache_read_tokens=self.cache_read_tokens + other.cache_read_tokens,
            cost_usd=self.cost_usd + other.cost_usd,
            seconds=self.seconds + other.seconds,
            models=tuple(models),
        )


class UsageLedger:
    """Every agent call one run has made, and every limit it ran into.

    One ledger per process, shared by every :class:`AgentBridge`, because what
    a reader wants to know is what the *run* cost -- not what each stage did
    separately. :meth:`since` is what lets the log attribute a slice of that
    total to the entry being written, without every stage having to thread
    usage through its own call signatures.
    """

    def __init__(self) -> None:
        self._calls: list[Usage] = []
        #: (when, what the CLI said) for each usage limit hit
        self.limits: list[tuple[str, str]] = []

    def record(self, usage: Usage) -> None:
        self._calls.append(usage)

    def note_limit(self, said: str) -> None:
        self.limits.append((time.strftime("%Y-%m-%d %H:%M"), said.strip()))

    def mark(self) -> int:
        """A cursor into the ledger, to measure a later slice against."""
        return len(self._calls)

    def since(self, mark: int) -> Usage:
        return sum(self._calls[mark:], Usage())

    @property
    def total(self) -> Usage:
        return self.since(0)


#: The ledger for this process. Every bridge records into it by default.
SESSION = UsageLedger()


#: Tacked onto every brief. An agent with file-write permission will sometimes
#: decide to *write* the artifact rather than print it -- a reasonable reading
#: of a repo whose CLAUDE.md describes the manual file protocol -- so say which
#: file, rather than leave it to guess and then answer with prose about it.
_ROUTES = """\
Print that as your entire reply.

If writing a file suits your tools better, write it instead to exactly

    {path}

with the same content and no prose. Do one or the other. A printed reply that
describes the artifact rather than being it is discarded in favour of that file.
"""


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

    def text(self, reply_path: str = "") -> str:
        parts = [f"# {self.title}", "", self.body.rstrip()]
        if self.contract:
            parts += ["", "## What to write back", "", self.contract.rstrip()]
        if reply_path:
            parts += ["", _ROUTES.format(path=reply_path).rstrip()]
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
    #: deriving a sizing flow for a real circuit is a long job --
    #: tens of minutes is normal, not a symptom
    timeout: float = 3600.0
    #: how often the cli backend says it is still waiting
    heartbeat_seconds: float = 30.0
    verbose: bool = True
    #: where this bridge's calls are counted; the process-wide one by default
    ledger: UsageLedger | None = None

    def __post_init__(self) -> None:
        self.workdir = Path(self.workdir)
        self.workdir.mkdir(parents=True, exist_ok=True)
        if self.ledger is None:
            self.ledger = SESSION

    # ------------------------------------------------------------------
    # backend resolution
    # ------------------------------------------------------------------
    def resolved_command(self) -> list[str] | None:
        """The command with its executable resolved to a full path.

        Windows will not launch ``claude`` by bare name: the CLI installs as a
        ``claude.cmd`` shim, ``shutil.which`` finds it through PATHEXT, but
        ``CreateProcess`` -- which is what ``subprocess`` uses without a shell --
        does not apply PATHEXT and fails with "The system cannot find the file
        specified". Resolving to the full path first launches the shim happily
        and needs no shell.
        """
        if not self.command:
            return None
        executable = shutil.which(self.command[0])
        return None if executable is None else [executable, *self.command[1:]]

    @property
    def cli_available(self) -> bool:
        return self.resolved_command() is not None

    def resolved_backend(self) -> str:
        if self.backend != "auto":
            return self.backend
        return "cli" if self.cli_available else "manual"

    def resolved_backend_label(self) -> str:
        """Who actually answers a brief -- for the run log to record honestly.

        ``manual`` still means the agent answered: a person or another Claude
        Code session wrote the reply file. Only ``off`` means nobody did.
        """
        backend = self.resolved_backend()
        return "agent" if backend in ("cli", "manual") else backend

    def describe(self) -> str:
        resolved = self.resolved_backend()
        if resolved == "cli":
            command = self.resolved_command()
            if command is None:
                return (f"cli -- but {self.command[0]!r} is not on PATH, so this "
                        f"will fail")
            return f"cli ({' '.join(command)})"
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
        text = brief.text(_display_path(reply))
        if not request.is_file() or request.read_text(encoding="utf-8") != text:
            _write(request, text)

        if backend == "off":
            raise AgentUnavailable(
                f"agent.backend is 'off', so {brief.title!r} cannot be asked for.\n"
                f"The brief was still written to {request}."
            )
        if backend == "cli":
            answer = self._ask_cli(brief, request, reply, text)
            _write(reply, answer)
            return answer
        return self._ask_manual(brief, request, reply)

    def ask_json(self, brief: Brief) -> dict[str, Any]:
        """:meth:`ask` for a brief whose answer is a JSON object."""
        raw = self.ask(brief)
        return _loads_json(raw, self.reply_path(brief))

    # ------------------------------------------------------------------
    def _ask_cli(
        self, brief: Brief, request: Path, reply: Path, brief_text: str
    ) -> str:
        command = self.resolved_command()
        if command is None:
            raise AgentUnavailable(
                f"agent.backend asks for the CLI, but {self.command[0]!r} is not "
                f"on PATH.\n"
                f"  * check it with:  python -c \"import shutil;"
                f"print(shutil.which('{self.command[0]}'))\"\n"
                f"  * a terminal opened before the install has the old PATH -- "
                f"open a new one\n"
                f"  * or set agent.backend to 'manual' and answer "
                f"{request.name} by hand\n"
                f"The brief was written to {request} either way."
            )
        if self.verbose:
            print(f"  agent: {Path(command[0]).name} is answering "
                  f"{request.name} ({len(brief_text) // 1024} kB brief).")
            print(f"         Deriving a sizing flow takes minutes, not seconds "
                  f"-- giving up after {self.timeout / 60:.0f} min.")
        before = _signature(reply)
        try:
            stdout, stderr, returncode = self._run_with_heartbeat(
                command, brief_text
            )
        except subprocess.TimeoutExpired as exc:
            raise AgentError(
                f"{command[0]} did not answer {request.name} within "
                f"{self.timeout:.0f}s. Raise the timeout, or set "
                f"agent.backend to 'manual' and answer it by hand."
            ) from exc
        except OSError as exc:
            raise AgentError(f"{command[0]} could not be run: {exc}") from exc
        if returncode != 0:
            # The CLI reports a usage limit on stdout with a zero-length
            # stderr, so look at both -- and say plainly that this one is a
            # clock, not a misconfiguration, because the two want opposite
            # responses from whoever is reading.
            said = (stderr.strip() or stdout.strip())[-2000:]
            if _is_usage_limit(said):
                self.ledger.note_limit(said)
                raise AgentError(
                    f"{Path(command[0]).name} has no budget left:\n\n    {said}\n\n"
                    f"Nothing is wrong with the setup -- this is a clock. The "
                    f"brief is already written to\n  {request}\n"
                    f"so when the limit resets, re-run the stage and it carries "
                    f"on from here. To keep\ngoing now, answer that brief by "
                    f"hand with agent.backend: manual."
                )
            raise AgentError(
                f"{command[0]} exited {returncode} on {request.name}\n{said}"
            )
        # Under `--output-format json` the answer arrives inside an envelope
        # that also says what the call cost; under `text` it is the whole of
        # stdout and the cost is simply not reported.
        printed, usage = _unwrap_envelope(stdout)
        self.ledger.record(usage)
        if usage.measured and self.verbose:
            print(f"         {describe_usage(usage)}")
        answer = _strip_fence(printed)
        if _is_artifact(answer, brief.suffix):
            return answer
        # The agent may write files, so it sometimes answers by writing the
        # reply itself -- and then what it prints is a covering note ("I've
        # written the script to ..."), never the artifact. Taking stdout on
        # faith would overwrite a perfectly good script with the sentence
        # announcing it, which reads downstream exactly like the agent having
        # failed. Prefer the file it just wrote.
        if reply.is_file() and _signature(reply) != before:
            written = _strip_fence(
                reply.read_text(encoding="utf-8", errors="replace")
            )
            if _is_artifact(written, brief.suffix):
                if self.verbose:
                    print(f"  agent: answered by writing {reply.name} rather "
                          f"than printing it -- using the file.")
                return written
        if not answer.strip():
            raise AgentError(
                f"{command[0]} answered {request.name} with nothing. Its stderr "
                f"was:\n{stderr.strip()[-2000:] or '(empty)'}"
            )
        return answer

    def _run_with_heartbeat(
        self, command: Sequence[str], text: str
    ) -> tuple[str, str, int]:
        """Run the agent, printing elapsed time while it thinks.

        A headless run on a real brief takes many minutes, and a terminal that
        prints nothing for that long looks like a hang -- which is how an
        otherwise healthy run gets killed. There is nothing useful to stream
        (the answer arrives whole), so the heartbeat is just elapsed time,
        which is enough to tell waiting apart from stuck.
        """
        started = time.monotonic()
        process = subprocess.Popen(
            list(command),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            # The CLI speaks UTF-8; `text=True` alone decodes with the locale
            # codec, which on a Windows box is cp1252. One byte outside it --
            # the `·` in "session limit · resets 8:10pm" is enough -- kills the
            # reader thread, and communicate() then hands back None for that
            # stream instead of a string. Twenty minutes of agent work dies as
            # an AttributeError several frames away from the cause. `replace`
            # rather than strict for the same reason: a stray byte should cost
            # one character, never the whole call.
            encoding="utf-8",
            errors="replace",
            cwd=os.fspath(_repo_root()),
        )
        payload: str | None = text
        while True:
            remaining = self.timeout - (time.monotonic() - started)
            if remaining <= 0:
                _kill_tree(process)
                try:
                    # bounded: an orphaned grandchild can still hold the pipes
                    # open, and waiting forever is what the timeout was for
                    process.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    pass
                raise subprocess.TimeoutExpired(list(command), self.timeout)
            try:
                # only the first call may carry input; later ones drain
                stdout, stderr = process.communicate(
                    input=payload, timeout=min(self.heartbeat_seconds, remaining)
                )
                # a dead reader thread yields None, not "" -- normalise here
                # so a decoding failure surfaces as an ordinary non-zero exit
                # rather than an AttributeError deep in the envelope parser
                return stdout or "", stderr or "", process.returncode
            except subprocess.TimeoutExpired:
                payload = None
                if self.verbose:
                    print(f"         ... still thinking "
                          f"({time.monotonic() - started:.0f}s)", flush=True)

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
#: how the CLI says it has run out of budget rather than gone wrong
_LIMIT_PHRASES = (
    "session limit", "usage limit", "rate limit", "quota",
    "too many requests", "limit reached", "limit exceeded",
)


def _is_usage_limit(text: str) -> bool:
    lowered = text.lower()
    return any(phrase in lowered for phrase in _LIMIT_PHRASES)


def _kill_tree(process: subprocess.Popen) -> None:
    """End the agent and anything it started.

    ``Popen.kill()`` ends only the process it launched. On Windows the CLI is
    often a ``.cmd`` shim, so killing it leaves the real executable running --
    still holding the pipes, so the next read blocks for as long as the
    grandchild feels like living. ``taskkill /T`` takes the tree.
    """
    if os.name == "nt":
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(process.pid)],
                capture_output=True, timeout=15,
            )
            return
        except (OSError, subprocess.TimeoutExpired):
            pass  # fall through to the plain kill
    try:
        process.kill()
    except OSError:
        pass


def _repo_root() -> Path:
    from analog_sizing.paths import find_repo_root

    return find_repo_root()


def _write(path: Path, text: str) -> None:
    from analog_sizing.fsutil import write_text

    write_text(path, text)


def _unwrap_envelope(stdout: str) -> tuple[str, Usage]:
    """Split ``--output-format json`` into the answer and what it cost.

    Anything that is not one of those envelopes -- a ``text`` run, or the JSON
    object a strategy brief asks for, which is itself a valid JSON document --
    comes back untouched with its cost unrecorded. The discriminator is the
    envelope's own ``"type": "result"``, which no answer of ours carries.
    """
    text = stdout.strip()
    if not text.startswith("{"):
        return stdout, Usage(calls=1)
    try:
        data = json.loads(text)
    except ValueError:
        return stdout, Usage(calls=1)
    if not isinstance(data, Mapping) or data.get("type") != "result":
        return stdout, Usage(calls=1)

    used = data.get("usage") or {}
    models = data.get("modelUsage") or {}
    usage = Usage(
        calls=1,
        measured=1,
        input_tokens=int(used.get("input_tokens") or 0),
        output_tokens=int(used.get("output_tokens") or 0),
        cache_creation_tokens=int(used.get("cache_creation_input_tokens") or 0),
        cache_read_tokens=int(used.get("cache_read_input_tokens") or 0),
        cost_usd=float(data.get("total_cost_usd") or 0.0),
        seconds=float(data.get("duration_ms") or 0.0) / 1000.0,
        models=tuple(str(m) for m in models) if isinstance(models, Mapping) else (),
    )
    result = data.get("result")
    return (result if isinstance(result, str) else stdout), usage


def _duration(seconds: float) -> str:
    """Wall time at a readable scale -- a long run reports hours, not 5120 s."""
    if seconds >= 3600:
        hours, rest = divmod(int(seconds), 3600)
        return f"{hours} h {rest // 60} min"
    if seconds >= 120:
        return f"{seconds / 60:.0f} min"
    return f"{seconds:.0f} s"


def _tokens(count: int) -> str:
    if count >= 1_000_000:
        return f"{count / 1_000_000:.1f}M"
    if count >= 1_000:
        return f"{count / 1_000:.1f}k"
    return str(count)


def describe_usage(usage: Usage) -> str:
    """One line: what these calls cost. Empty when nothing was measured."""
    if not usage.measured:
        return ""
    parts = [f"{_tokens(usage.input_tokens)} in",
             f"{_tokens(usage.output_tokens)} out"]
    cached = usage.cache_read_tokens + usage.cache_creation_tokens
    if cached:
        parts.append(f"{_tokens(cached)} cached")
    line = (f"{usage.calls} agent call{'s' if usage.calls != 1 else ''}: "
            + ", ".join(parts) + f" = {_tokens(usage.total_tokens)} tokens")
    if usage.cost_usd:
        line += f", ${usage.cost_usd:.2f}"
    if usage.seconds:
        line += f", {_duration(usage.seconds)}"
    if usage.measured != usage.calls:
        line += f" ({usage.calls - usage.measured} call(s) not measured)"
    return line


def _display_path(path: Path) -> str:
    """The reply path as the agent will see it.

    The CLI is launched with the repo root as its working directory, so a
    repo-relative path is the one it can act on without translation. Anything
    outside the repo is named absolutely.
    """
    try:
        return path.resolve().relative_to(_repo_root().resolve()).as_posix()
    except (ValueError, OSError):
        return os.fspath(path)


def _signature(path: Path) -> tuple[int, int] | None:
    """Enough of a file's state to tell "the agent wrote this" from "it didn't".

    Content would be surer than (mtime, size), but the reply from a previous
    attempt is often present and large, and reading it back on every call to
    compare costs more than the ambiguity is worth: an agent that rewrites a
    file to byte-identical content has changed nothing we needed to notice.
    """
    try:
        stat = path.stat()
    except OSError:
        return None
    return stat.st_mtime_ns, stat.st_size


def _is_artifact(text: str, suffix: str) -> bool:
    """Is this the file that was asked for, or prose about it?

    Only ever used to choose between two candidate answers -- what the agent
    printed and what it wrote -- so it errs towards "no". Whichever wins is
    still checked properly downstream: ``sizing_script`` insists on
    ``VARIABLES`` and ``size()``, ``_loads_json`` on a JSON object.
    """
    stripped = text.strip()
    if not stripped:
        return False
    if suffix == ".json":
        try:
            return isinstance(json.loads(stripped), dict)
        except ValueError:
            return False
    if suffix == ".py":
        try:
            module = ast.parse(stripped)
        except (SyntaxError, ValueError):
            return False
        # A module binds names. A sentence that happens to parse as Python is
        # a bare expression and binds nothing -- that is the whole distinction
        # being drawn here, and it is why parsing alone is not enough.
        return any(
            isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign,
                              ast.FunctionDef, ast.AsyncFunctionDef,
                              ast.ClassDef, ast.Import, ast.ImportFrom))
            for node in module.body
        )
    return True


#: text before a fence that means the fence is a wrapper, not part of a script
_PROSE_HINT = ("import ", "from ", "def ", "class ", "#!", '"""')


def _strip_fence(text: str) -> str:
    """Pull the code out of a ```lang fence, which a chat answer often carries.

    The contract asks for the bare file, but a model answering in headless mode
    frequently writes "Here is the script:" and then fences it -- and a `.py`
    reply with a sentence on line 1 does not import. Both shapes are handled:
    the whole answer fenced, and a fenced block with prose around it.

    A fence is only treated as a wrapper when what precedes it does not itself
    look like code, so a script whose own docstring contains a fence survives.
    """
    lines = text.splitlines()
    fences = [i for i, line in enumerate(lines) if line.lstrip().startswith("```")]
    if len(fences) < 2:
        return text
    first, last = fences[0], fences[1]
    prologue = "\n".join(lines[:first]).strip()
    if prologue and any(hint in prologue for hint in _PROSE_HINT):
        return text
    return "\n".join(lines[first + 1:last]) + "\n"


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
