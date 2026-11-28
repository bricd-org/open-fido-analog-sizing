"""Resolve each instance's pin nets in an IHP SG13G2 Xschem schematic from geometry
and the net labels Xschem stores on wires -- the schematic read as data."""
import re, sys

PINS = {
    "nmos": {"D": (20, -30), "G": (-20, 0), "S": (20, 30), "B": (20, 0)},
    "pmos": {"D": (20, 30), "G": (-20, 0), "S": (20, -30), "B": (20, 0)},
    "two": {"P": (0, -30), "M": (0, 30)},
    "ota": {"vdd": (-15, -65), "iout": (-90, 85), "v+": (-150, -40), "v-": (-150, 45), "vout": (150, 0), "vss": (-15, 65)},
}

def xf(dx, dy, rot, flip):
    if flip: dx = -dx
    return [(dx, dy), (-dy, dx), (-dx, -dy), (dy, -dx)][rot]

text = open(sys.argv[1]).read()
wires = [(float(a), float(b), float(c), float(d), lab) for a, b, c, d, lab in
         re.findall(r"^N (\S+) (\S+) (\S+) (\S+) \{\s*lab=([^}\s]+)\s*\}", text, re.M)]
labels, insts = {}, []
for m in re.finditer(r"^C \{([^}]+)\} (\S+) (\S+) (\d) (\d) \{(.*?)\}", text, re.M | re.S):
    sym, x, y, rot, flip, attrs = m.groups()
    x, y, rot, flip = float(x), float(y), int(rot), int(flip)
    kv = dict(re.findall(r"(\w+)=(\"[^\"]*\"|[^\s]+)", attrs))
    base = sym.split("/")[-1].replace(".sym", "")
    if base in ("lab_pin", "ipin", "opin", "iopin", "lab_wire"):
        labels[(x, y)] = kv.get("lab"); continue
    if base == "gnd":
        labels[(x, y - 20 if rot == 0 else y)] = "0"; labels[(x, y)] = "0"; continue
    kind = ("nmos" if base.endswith("_nmos") else "pmos" if base.endswith("_pmos") else
            "two" if base in ("rppd", "cap_cmim", "isource", "vsource", "res", "capa") else
            "ota" if base == "two_stage_OTA" else None)
    insts.append((kv.get("name"), base, kind, x, y, rot, flip, kv))

def net_at(px, py):
    if (px, py) in labels: return labels[(px, py)]
    for x1, y1, x2, y2, lab in wires:
        if (px, py) in ((x1, y1), (x2, y2)): return lab
    for x1, y1, x2, y2, lab in wires:
        if min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2) and (x1 == x2 or y1 == y2):
            return lab
    return "?"

for name, base, kind, x, y, rot, flip, kv in insts:
    if kind is None:
        print(f"{name}: {base} -- pins unknown"); continue
    nets = {p: net_at(x + xf(dx, dy, rot, flip)[0], y + xf(dx, dy, rot, flip)[1]) for p, (dx, dy) in PINS[kind].items()}
    size = " ".join(f"{k}={kv[k]}" for k in ("w", "l", "ng", "m", "b", "body", "value") if k in kv)
    print(f"{name}: {base} {nets} {size}")
