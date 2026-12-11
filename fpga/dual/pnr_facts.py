#!/usr/bin/env python3
"""Facts about a placed and routed design that only apicula's own tables can give. build.py runs this and judges them.

It has to run under the Python that has apicula ("apycula") installed, so it is a file of its own; build.py finds that
Python from the first line of the gowin_pack command. It prints one JSON object:

  balls    {ball: where that ball's pin buffer sits, as nextpnr names places, e.g. "X11Y36/IOBA"} for the MG121N package.
           From apicula's pin table for the GW5A-25A (chipdb "pinout": ball -> Gowin's pin name such as IOB12A) and
           the rule apicula's own packer uses to turn such a name into a column and row (gowin_pack.py,
           io_loc_from_str_to_xyidx: T is the top row, B the bottom, L the left column, R the right).
  pll      what gowin_pack will work out for the PLL's loop filter from the two frequencies it is given, by calling
           its own function (gowin_pack.py, get_pll_pump), and whether apicula's table ties the clock's ball to a PLL.
  dsp      for every multiplier block (MULTALU27X18): what drives each of its inputs, what each of its outputs
           drives, and the longest delay on each side: flip-flop to block, and block to flip-flop (the routed wires,
           and on the way out the one logic cell nextpnr uses to reach a flip-flop's input).
  calib    the wire-delay sum used for "dsp", tried on every routed piece of nextpnr's own critical paths
           (timing.json): how many pieces, and how many differ from nextpnr's figure by more than 1 ps.
  table    the figures taken from apicula's delay table for this speed grade.

THE WIRE-DELAY SUM. nextpnr writes each net's route into the placed netlist ("ROUTING": the wires and the switches
between them). The delay of a route, as nextpnr 0.11.1 works it out for this family, is the sum over its switches of
one figure each, set by the kind of wire the switch is fed from (himbaechel/arch.h getPipDelay; the kinds and figures
are apicula's: chipdb "wire_delay" and "timing"). nextpnr's code also has a term for how many switches a wire feeds;
on this build it comes to nothing in the final timing, and "calib" is the evidence: the plain sum reproduces
nextpnr's own figures exactly.
WHY THIS IS NEEDED: nextpnr has no delay figures for the multiplier block, so it leaves every path into and out of one
untimed. mul_dsp.v puts a flip-flop directly on each side; this script measures the wires between.

usage: pnr_facts.py BUILD_DIR FAMILY PACKAGE SPEED FREF FVCO
"""
import collections
import importlib.resources
import json
import pathlib
import re
import sys

from apycula import attrids, chipdb, gowin_pack

build, family, package, speed = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
fref, fvco = float(sys.argv[5]), float(sys.argv[6])
db = chipdb.load_chipdb(str(importlib.resources.files("apycula") / f"{family}.msgpack.xz"))
out = {}

# ------------------------------------------------------------------ the balls
balls = {}
for ball, (name, _) in db.pinout[family][package].items():
    m = re.fullmatch(r"IO([TBLR])(\d+)([A-Z])", name)
    if not m or not re.fullmatch(r"[A-Z]\d+", ball):
        continue
    side, num, idx = m[1], int(m[2]), m[3]
    col, row = {"T": (num - 1, 0), "B": (num - 1, db.rows - 1), "L": (0, num - 1), "R": (db.cols - 1, num - 1)}[side]
    balls[ball] = {"bel": f"X{col}Y{row}/IOB{idx}", "pin": name}
out["balls"] = balls

# ------------------------------------------------------------------ the PLL's loop filter, as gowin_pack works it out
device = getattr(gowin_pack, family.replace("-", "_"))
shell = object.__new__(device)          # the three functions used need nothing from a loaded design
idx, icp, r_idx = shell.get_pll_pump(fref, fvco)
# the codes gowin_pack writes for the filter resistor and capacitor (gowin_pack.py, GW5A PLLA: A_LPF_RES_SEL "R<r_idx>",
# A_LPF_CAP_SEL "0"; attrids.pll_attrvals turns those names into the numbers in the file)
out["pll"] = {"fldcount": idx, "kvco": idx // 16, "icp": icp, "r_idx": r_idx, "limits": list(shell.get_permitted_pll_freqs()),
              "res_code": attrids.pll_attrvals[f"R{r_idx}"] if r_idx is not None else None, "cap_code": attrids.pll_attrvals["0"],
              "pad_pll": {k: list(v) for k, v in db.pad_pll.items()}}

# ------------------------------------------------------------------ the wire-delay sum
T = db.timing[speed]
ps = lambda group: max(int(x * 1000) for x in group)          # as nextpnr's gowin_arch_gen.py: whole ps, the slowest of the four
KIND = {n: ps(T["wire"][n]) for n in ("X0", "X2", "X8", "X0CTL", "X0CLK", "FX1")}
KIND.update({n: 0 for n in ("LUT_IN", "DI", "SEL", "CIN", "COUT", "VCC", "VSS", "LW_TAP", "LW_TAP_0", "LW_BRANCH", "LW_SPAN", "ISB",
                            "LUT_OUT", "FF_OUT", "OF")})
KIND.update({n: ps(T["glbsrc"][n]) for n in ("CENT_SPINE_PCLK", "SPINE_TAP_PCLK", "TAP_BRANCH_PCLK")})
KIND["GCLK_BRANCH"] = ps(T["glbsrc"]["BRANCH_PCLK"])
LUT = max(ps(T["lut"][k]) for k in ("a_f", "b_f", "c_f", "d_f"))          # a logic cell, its slowest input
STEP = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}


def other_names(wire):
    """A wire that runs across tiles has a name in each tile it can be tapped in. From the name where it starts, the
    others: the rule of nextpnr's gowin_arch_gen.py (create_nodes, and uturn for a wire that meets the chip's edge
    and comes back)."""
    tile, name = wire.split("/")
    x, y = map(int, re.fullmatch(r"X(\d+)Y(\d+)", tile).groups())
    found = []
    m = re.fullmatch(r"(SN|EW)([12])0", name)
    if m:
        found = [(x, y - 1, f"N1{m[2]}1"), (x, y + 1, f"S1{m[2]}1")] if m[1] == "SN" else [(x - 1, y, f"W1{m[2]}1"), (x + 1, y, f"E1{m[2]}1")]
    m = re.fullmatch(r"([NESW])([128])(\d)0", name)
    if m:
        dx, dy = STEP[m[1]]
        found = [(x + dx * k, y + dy * k, f"{m[1]}{m[2]}{m[3]}{k}") for k in {"1": (1,), "2": (1, 2), "8": (4, 8)}[m[2]]]
    back = {"N": "S", "S": "N", "E": "W", "W": "E"}
    for x, y, name in found:
        d = name[0]
        if y < 0:
            y, d = -1 - y, back[d]
        if x < 0:
            x, d = -1 - x, back[d]
        if y > db.rows - 1:
            y, d = 2 * db.rows - 1 - y, back[d]
        if x > db.cols - 1:
            x, d = 2 * db.cols - 1 - x, back[d]
        yield f"X{x}Y{y}/{d}{name[1:]}"


def arrivals(routing):
    """{wire: ps from the net's start} for every wire of one net's route. Raises KeyError if the route cannot be followed."""
    parts = routing.split(";")
    entries = [(parts[i], parts[i + 1]) for i in range(0, len(parts) - 2, 3)]
    known = {w: w for w, _ in entries}
    for w, _ in entries:
        for other in other_names(w):
            known.setdefault(other, w)
    parent, root = {}, None
    for wire, pip in entries:
        if not pip:
            root = wire
            continue
        tile, _, src = pip.split("/")
        if f"{tile}/{src}" not in known:
            raise KeyError(f"cannot follow {pip}")
        parent[wire] = (known[f"{tile}/{src}"], KIND[db.wire_delay[src]])
    at = {root: 0}

    def arrive(w):
        if w not in at:
            at[w] = arrive(parent[w][0]) + parent[w][1]
        return at[w]
    for w in parent:
        arrive(w)
    return at, {p for p, _ in parent.values()}


def worst(routing):
    """The largest delay to any end of a net's route, in ps."""
    if not routing:
        return 0
    at, inner = arrivals(routing)
    return max(v for w, v in at.items() if w not in inner or len(at) == 1)


top = json.load(open(build / "tang25k_pnr.json"))["modules"]["top"]
cells, nets = top["cells"], top["netnames"]
route_of = {}
for name, net in nets.items():
    for bit in net["bits"]:
        route_of.setdefault(bit, (name, net.get("attributes", {}).get("ROUTING", "")))

# calibration: nextpnr's own routed pieces
pieces = differ = unfollowed = 0
examples = []
for path in json.load(open(build / "timing.json")).get("critical_paths", []):
    for seg in path["path"]:
        if seg["type"] != "routing":
            continue
        pieces += 1
        want = round(seg["delay"] * 1000)
        try:
            at, inner = arrivals(nets[seg["net"]]["attributes"].get("ROUTING", "")) if nets[seg["net"]]["attributes"].get("ROUTING") else ({None: 0}, set())
        except KeyError:
            unfollowed += 1
            continue
        ends = [v for w, v in at.items() if w not in inner] or [0]
        if min(abs(v - want) for v in ends) > 1:
            differ += 1
            examples.append([seg["net"], want, sorted(ends)])
out["calib"] = {"pieces": pieces, "differ": differ, "unfollowed": unfollowed, "examples": examples[:3]}

# the multiplier blocks
drivers, sinks = {}, collections.defaultdict(list)
for cname, cell in cells.items():
    for port, bits in cell["connections"].items():
        for bit in bits:
            if cell["port_directions"][port] == "output":
                drivers[bit] = (cname, port)
            else:
                sinks[bit].append((cname, port))
dsps = {}
for cname, cell in cells.items():
    if cell["type"] != "MULTALU27X18":
        continue
    d = {"bel": cell["attributes"].get("NEXTPNR_BEL"), "in_ps": 0, "out_ps": 0, "inputs": 0, "outputs": 0, "odd": [], "params": cell["parameters"]}
    for port, bits in cell["connections"].items():
        for bit in bits:
            way = cell["port_directions"][port]
            if way == "input":
                src, sport = drivers.get(bit, (None, None))
                kind = cells[src]["type"] if src else "nothing"
                if kind in ("GOWIN_VCC", "GOWIN_GND"):
                    continue                                   # a tied-off input: it never changes
                if port.startswith("CLK"):
                    continue                                   # the clock: the block's own registers are switched off
                d["inputs"] += 1
                if not kind.startswith("DFF") or sport != "Q":
                    d["odd"].append(f"input {port} is driven by {kind} {src}, not by a flip-flop")
                elif port not in [f"A{i}" for i in range(27)] + [f"B{i}" for i in range(18)]:
                    d["odd"].append(f"input {port} is driven by a flip-flop: only A and B should be")
                try:
                    d["in_ps"] = max(d["in_ps"], worst(route_of[bit][1]))
                except KeyError as e:
                    d["odd"].append(f"input {port}: {e}")
            else:
                loads = sinks.get(bit, [])
                if not loads:
                    continue
                d["outputs"] += 1
                try:
                    here = worst(route_of[bit][1])
                    for sink, sport in loads:
                        # A flip-flop's input is reached through the logic cell that shares its place: nextpnr puts a
                        # cell there that only passes the signal on ("passthrough_lut"). That cell's delay is counted.
                        if cells[sink]["type"].startswith("LUT") and "passthrough_lut" in sink:
                            (f_bit,) = cells[sink]["connections"]["F"]
                            after = sinks.get(f_bit, [])
                            if len(after) != 1 or not cells[after[0][0]]["type"].startswith("DFF") or after[0][1] != "D":
                                d["odd"].append(f"output {port}: the pass-on cell {sink} feeds {after}, not one flip-flop")
                            d["passes"] = d.get("passes", 0) + 1
                            here = max(here, worst(route_of[bit][1]) + LUT + worst(route_of[f_bit][1]))
                        elif not cells[sink]["type"].startswith("DFF") or sport != "D":
                            d["odd"].append(f"output {port} goes to {cells[sink]['type']} {sink} pin {sport}, not to a flip-flop")
                    d["out_ps"] = max(d["out_ps"], here)
                except KeyError as e:
                    d["odd"].append(f"output {port}: {e}")
    dsps[cname] = d
out["dsp"] = dsps
arcs = {f"{g}.{k}": max(v) for g in ("mult", "mult36x36", "mac", "multadd", "padd", "alu54") for k, v in T[g].items()
        if not k.startswith("clk_") and isinstance(v, list)}
biggest = max(arcs, key=arcs.get)
out["table"] = {"speed": speed, "clk_q_ps": ps(T["dff"]["clk_qpos"]), "setup_ps": ps(T["dff"]["di_clksetpos"]), "lut_ps": LUT,
                "mult_ps": round(arcs[biggest] * 1000), "mult_arc": biggest, "mult27x18_guess_ps": round(max(T["mult"]["mdia_mout"] + T["mult"]["mdib_mout"]) * 1000)}
print(json.dumps(out))
