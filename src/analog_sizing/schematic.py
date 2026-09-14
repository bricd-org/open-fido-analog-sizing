"""Read and rewrite Xschem ``.sch`` files.

This is what lets a sizing script close the loop: the user draws a schematic in
the Xschem GUI, the script reads the device instances out of it, and writes a
*sized* copy back that the user can open in the GUI again.

Edits are surgical -- only the value of the parameters you change is replaced,
every byte of the rest of the file (geometry, wires, text, comments) is
preserved, so the result is a normal schematic Xschem is happy to open.

An Xschem component looks like this in the file::

    C {sky130_fd_pr/nfet_01v8.sym} 920 -260 0 0 {name=M2
    L=0.15
    W=1
    mult=1 nf=1
    model=nfet_01v8
    spiceprefix=X}
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Mapping

__all__ = ["Schematic", "Instance", "SchematicError", "format_value"]


class SchematicError(RuntimeError):
    """Raised when a ``.sch`` file cannot be parsed or edited."""


def format_value(value) -> str:
    """Render a Python value the way Xschem/ngspice expect it.

    Floats are written without exponent noise (``0.15``, ``4.5``, ``12``) since
    sky130 symbols take plain micron numbers.
    """
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if value == int(value) and abs(value) < 1e15:
            return str(int(value))
        text = f"{value:.6g}"
        return text
    return str(value)


def _quote(value: str) -> str:
    """Quote a value if Xschem needs it to survive a round trip."""
    if value == "" or any(ch in value for ch in " \t\n\"{}"):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return value


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        inner = value[1:-1]
        out, i = [], 0
        while i < len(inner):
            if inner[i] == "\\" and i + 1 < len(inner):
                out.append(inner[i + 1])
                i += 2
            else:
                out.append(inner[i])
                i += 1
        return "".join(out)
    return value


# ----------------------------------------------------------------------
# attribute block scanning
# ----------------------------------------------------------------------
def _find_block_end(text: str, open_index: int) -> int:
    """Index of the ``}`` matching the ``{`` at *open_index* (quote aware)."""
    depth = 0
    i = open_index
    in_quote = False
    while i < len(text):
        ch = text[i]
        if in_quote:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_quote = False
        elif ch == '"':
            in_quote = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise SchematicError("unterminated attribute block in schematic")


def _scan_params(text: str, start: int, end: int) -> dict[str, tuple[int, int]]:
    """Map ``key -> (value_start, value_end)`` for ``key=value`` pairs in a span.

    Offsets are absolute indices into *text* and cover the value exactly as
    written (quotes included).
    """
    params: dict[str, tuple[int, int]] = {}
    i = start
    while i < end:
        ch = text[i]
        if ch in " \t\r\n":
            i += 1
            continue
        key_start = i
        while i < end and text[i] not in "= \t\r\n":
            i += 1
        key = text[key_start:i]
        if i >= end or text[i] != "=":
            continue  # bare token (a flag), no value to track
        i += 1  # skip '='
        value_start = i
        if i < end and text[i] == '"':
            i += 1
            while i < end:
                if text[i] == "\\":
                    i += 2
                    continue
                if text[i] == '"':
                    i += 1
                    break
                i += 1
        else:
            while i < end and text[i] not in " \t\r\n":
                i += 1
        if key:
            params[key] = (value_start, i)
    return params


@dataclass
class Instance:
    """One ``C {...}`` component in a schematic."""

    symbol: str
    name: str
    line: int
    _text: str = field(repr=False, default="")
    _attrs_span: tuple[int, int] = field(repr=False, default=(0, 0))
    _param_spans: dict[str, tuple[int, int]] = field(repr=False, default_factory=dict)

    # -- parameter access (case-insensitive keys, original case preserved) --
    def _key(self, key: str) -> str | None:
        if key in self._param_spans:
            return key
        lowered = key.lower()
        for actual in self._param_spans:
            if actual.lower() == lowered:
                return actual
        return None

    def __contains__(self, key: object) -> bool:
        return self._key(str(key)) is not None

    def get(self, key: str, default: str | None = None) -> str | None:
        actual = self._key(key)
        if actual is None:
            return default
        s, e = self._param_spans[actual]
        return _unquote(self._text[s:e])

    def __getitem__(self, key: str) -> str:
        value = self.get(key)
        if value is None:
            raise KeyError(f"{self.name}: no parameter {key!r}")
        return value

    @property
    def params(self) -> dict[str, str]:
        return {k: _unquote(self._text[s:e]) for k, (s, e) in self._param_spans.items()}

    # -- device convenience -------------------------------------------------
    @property
    def model(self) -> str | None:
        return self.get("model")

    @property
    def library(self) -> str:
        """Symbol library, e.g. ``sky130_fd_pr`` or ``devices``."""
        return self.symbol.rsplit("/", 1)[0] if "/" in self.symbol else ""

    @property
    def is_device(self) -> bool:
        """True for sizable devices (anything carrying both a width and length)."""
        return "w" in {k.lower() for k in self._param_spans} and "l" in {
            k.lower() for k in self._param_spans
        }

    def _as_float(self, key: str) -> float | None:
        value = self.get(key)
        if value is None:
            return None
        try:
            return float(value)
        except ValueError:
            return None  # an expression like 'W/nf*0.29'

    @property
    def width(self) -> float | None:
        return self._as_float("W")

    @property
    def length(self) -> float | None:
        return self._as_float("L")

    def size(self) -> dict[str, str]:
        """The sizing-relevant parameters that are present on this instance."""
        return {
            key: value
            for key, value in ((k, self.get(k)) for k in ("W", "L", "nf", "mult", "m"))
            if value is not None
        }

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        if self.is_device:
            return (
                f"Instance({self.name!r}, {self.model or self.symbol!r}, "
                f"W={self.get('W')}, L={self.get('L')}, nf={self.get('nf')})"
            )
        return f"Instance({self.name!r}, {self.symbol!r})"


class Schematic:
    """An Xschem schematic opened for inspection and parameter editing.

    >>> sch = Schematic("topologies/example_ota_5t.sch")
    >>> [d.name for d in sch.devices]
    ['M1', 'M2', 'M3', 'M4', 'M5']
    >>> sch.set_sizes({"M1": {"W": 12, "L": 0.5}})
    >>> sch.save("results/example_ota_5t/example_ota_5t_sized.sch")
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).resolve()
        if not self.path.is_file():
            raise SchematicError(f"schematic not found: {self.path}")
        self._text = self.path.read_text(encoding="utf-8", errors="replace")
        self._edits: list[tuple[int, int, str]] = []
        self._dirty = False
        self._instances: list[Instance] = list(self._parse())

    # ------------------------------------------------------------------
    def _sync(self) -> None:
        """Fold pending edits into the text and re-parse.

        Edits are recorded as text spans, so they must be applied before
        anything is read back -- otherwise a parameter set in this session would
        still read as its old value.
        """
        if not self._edits:
            return
        out = self._text
        for start, end, replacement in sorted(self._edits, key=lambda e: e[0], reverse=True):
            out = out[:start] + replacement + out[end:]
        self._text = out
        self._edits = []
        self._dirty = True
        self._instances = list(self._parse())

    @property
    def text(self) -> str:
        """Current schematic text, including edits made through this object."""
        self._sync()
        return self._text

    @property
    def instances(self) -> list[Instance]:
        """Every component in the schematic.

        Instance objects are invalidated by a `set`; re-read them from the
        schematic rather than holding on to them across edits.
        """
        self._sync()
        return self._instances

    # ------------------------------------------------------------------
    def _parse(self) -> Iterator[Instance]:
        text = self._text
        i = 0
        while True:
            i = text.find("C {", i)
            if i == -1:
                return
            if i != 0 and text[i - 1] != "\n":
                i += 3
                continue
            sym_end = text.find("}", i + 3)
            if sym_end == -1:
                return
            symbol = text[i + 3 : sym_end]
            brace = text.find("{", sym_end + 1)
            if brace == -1:
                return
            # the geometry between the symbol and the attribute block must be
            # "<x> <y> <rot> <flip>" on the same line; anything else is not a
            # component line we understand.
            geometry = text[sym_end + 1 : brace]
            if "\n" in geometry or len(geometry.split()) != 4:
                i = sym_end + 1
                continue
            close = _find_block_end(text, brace)
            spans = _scan_params(text, brace + 1, close)
            name_span = spans.get("name")
            name = _unquote(text[name_span[0] : name_span[1]]) if name_span else ""
            yield Instance(
                symbol=symbol,
                name=name,
                line=text.count("\n", 0, i) + 1,
                _text=text,
                _attrs_span=(brace + 1, close),
                _param_spans=spans,
            )
            i = close + 1

    # ------------------------------------------------------------------
    @property
    def devices(self) -> list[Instance]:
        """Instances that can be sized (have both W and L)."""
        return [inst for inst in self.instances if inst.is_device]

    def __iter__(self) -> Iterator[Instance]:
        return iter(self.instances)

    def __getitem__(self, name: str) -> Instance:
        for inst in self.instances:
            if inst.name == name:
                return inst
        lowered = name.lower()
        for inst in self.instances:
            if inst.name.lower() == lowered:
                return inst
        known = ", ".join(d.name for d in self.devices) or "none"
        raise KeyError(f"no instance named {name!r} in {self.path.name}; devices: {known}")

    def __contains__(self, name: object) -> bool:
        try:
            self[str(name)]
        except KeyError:
            return False
        return True

    def sizes(self) -> dict[str, dict[str, str]]:
        """Current sizing parameters of every device, keyed by instance name."""
        return {d.name: d.size() for d in self.devices}

    # ------------------------------------------------------------------
    def set(self, instance: str, key: str, value) -> None:
        """Queue a parameter change on one instance."""
        inst = self[instance]
        rendered = _quote(format_value(value))
        actual = inst._key(key)
        if actual is None:
            # append the new parameter just before the closing brace
            at = inst._attrs_span[1]
            self._edits.append((at, at, f"\n{key}={rendered}"))
        else:
            start, end = inst._param_spans[actual]
            self._edits.append((start, end, rendered))

    def set_sizes(self, sizes: Mapping[str, Mapping[str, object]]) -> None:
        """Apply ``{instance: {param: value}}`` in one go.

        >>> sch.set_sizes({"M1": {"W": 12, "L": 0.5}, "M2": {"W": 24}})
        """
        for instance, params in sizes.items():
            for key, value in params.items():
                self.set(instance, key, value)

    @property
    def modified(self) -> bool:
        """True if any parameter was changed since the file was read."""
        self._sync()
        return self._dirty

    def dumps(self) -> str:
        """The schematic text with all edits applied."""
        return self.text

    def save(self, path: str | Path | None = None) -> Path:
        """Write the schematic (with edits) to *path*; defaults to in place.

        Returns the path written. Line endings are kept as LF, which is what
        Xschem writes on Linux.
        """
        target = Path(path).resolve() if path else self.path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.dumps(), encoding="utf-8", newline="\n")
        return target

    def reload(self) -> "Schematic":
        """Re-read from disk, discarding queued edits."""
        return Schematic(self.path)

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return (
            f"Schematic({self.path.name!r}, instances={len(self.instances)}, "
            f"devices={len(self.devices)}, modified={self.modified})"
        )
