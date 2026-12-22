"""Reads robot folders and scenario files, and refuses anything it does not understand. SPDX-License-Identifier: MIT
A misspelt key, a number without a stated source, or a unit other than SI stops the run (SPEC 4.6, 4.7)."""
import difflib, hashlib, math, tomllib
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from ...bench import bm
from .units import WRONG

HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; TAU = 2 * math.pi
# Board figures as used by studies/capstone/sim.py: adapter library, span of the current sensor (A), dead time (s).
BOARD = {"moteus_c1": ("libmoteus", "c1", 82.5, 231e-9), "moteus_n1": ("libmoteus_n1", "n1", 330., 118e-9), "moteus_x1": ("libmoteus_x1", "x1", 330., 875e-9)}
GEAR = "ratio fric_fixed_nm fric_load k_nm_rad backlash_rad d_nm_s_rad".split(); MOTOR = "r_ohm l_h kt_nm_a rotor_j pole_pairs vbus i_max_a".split()
JOINT = dict(bus=int, id=int, drive=str, motor=str, gear=str, sign=int, q0_rad=float, set=dict, limits=dict, conf=dict, basis=dict)
LIMITS = "torque_nm velocity_rad_s lo_rad hi_rad timeout_s".split(); BASIS = ("design", "estimate", "documented", "published", "measured:")
MEASURE = "rms max_abs mean final first_time_above std travel tone_hz".split()
FAULTS = "enc_freeze enc_jump hang gate_off supply_cut phase_sensor_dead silent bus_lost frame_loss push".split()
SCENARIO = dict(schema=int, about=str, robot=str, script=str, world=str, args=dict, duration_s=float, control_hz=float, level=str, levels=dict, unit=str, bus=str, expect=str, end_from_s=float, end_to_s=float, trace_hz=float, fault=list, check=list)
CHECK = dict(name=str, signal=str, minus=str, measure=str, from_s=float, to_s=float, limit=float, at_least=float, above=float, why=str)
FAULT = dict(t=float, until=float, target=str, type=str, value=float, force_n=list, point_m=list)
LEVELS = ("chip", "switch", "joint", "real")


class FileError(Exception): "A file asks for something this program will not guess at."


def keys(d, allowed, where):
    for k in d:
        if k in allowed: continue
        end = next((v for s, v in WRONG.items() if k.lower().endswith("_" + s)), None); near = difflib.get_close_matches(k, allowed, 1)
        raise FileError(f"{where}: unknown key '{k}'" + (f". Files use SI units: write it as ..._{end}" if end else f". Did you mean '{near[0]}'?" if near else f". Known: {' '.join(allowed)}"))


def typed(d, allowed, where):
    keys(d, allowed, where)
    for k, v in d.items():
        t = allowed[k]
        if isinstance(v, bool) or not isinstance(v, (int, float) if t is float else t): raise FileError(f"{where}: '{k}' must be {t.__name__}, got {v!r}")
        if t is float and not math.isfinite(v): raise FileError(f"{where}: '{k}' is {v}")


def number(d, where):
    for k, v in d.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v): raise FileError(f"{where}: '{k}' must be a finite number, got {v!r}")


def toml(p):
    try: d = tomllib.loads(Path(p).read_text())
    except tomllib.TOMLDecodeError as e: raise FileError(f"{p}: {e}")
    if d.pop("schema", None) != 1: raise FileError(f"{p}: needs schema = 1")
    return d


def urdf(p):
    """-> {moving joint: (lower, upper)}, in file order."""
    out = {}
    for j in ET.parse(p).getroot().findall("joint"):
        if j.get("type") == "fixed": continue
        l = j.find("limit"); out[j.get("name")] = (float(l.get("lower", -math.inf)), float(l.get("upper", math.inf))) if l is not None else (-math.inf, math.inf)
    return out


def vary(d, unit, i):
    """Hidden differences of one unit, sizes from studies/capstone/sim.py unit(). All spreads are our estimates."""
    d.update(theta=dict(theta_e0_rad=.7), bridge={}, sense=dict(cal_samples=64), encoder=dict(cpr=16384), config={}, thermal={}, bus_supply=dict(v=d["motor"]["vbus"], r_ohm=.05, c_f=470e-6))
    if unit == "nominal": return
    try: stream, n = unit.split(":"); n = int(n); seed = bm.SEEDS[stream]
    except (ValueError, KeyError): raise FileError(f"unit '{unit}': use nominal, development:N or selection:N")
    if stream == "confirmation": raise FileError("confirmation units are opened once, for a final report (RULES.md). Not from here")
    x = bm.device(stream, 1000 * n + i, BOARD[d["drive"]][2]); d.update(theta=x["motor"], bridge=x["bridge"], sense=x["sense"], encoder=dict(cpr=16384, **x["encoder"]), config=x["config"]); g = np.random.default_rng([seed, n, i, 992]); m = d["gear"]
    for k, lo, hi in (("fric", .5, 1.5), ("backlash_rad", .3, 1.5), ("k_nm_rad", .5, 1.5)):
        f = float(g.uniform(lo, hi))
        for a in (("fric_fixed_nm", "fric_load") if k == "fric" else (k,)): m[a] *= f


def robot(folder, level="joint", levels=None, unit="nominal"):
    """One plain dictionary per joint, in URDF order. Hardware runs use it too."""
    folder = Path(folder); shape = urdf(folder / "robot.urdf"); doc = toml(folder / "joints.toml"); js = doc.pop("joint", {}); keys(doc, (), "joints.toml"); levels = levels or {}
    if set(js) != set(shape): raise FileError(f"joints.toml and robot.urdf name different joints: {sorted(set(js) ^ set(shape))}")
    keys(levels, js, "levels"); out, seen = [], {}
    for i, name in enumerate(shape):
        w, j = f"joint.{name}", js[name]; typed(j, JOINT, w); miss = [k for k in ("bus", "id", "drive", "motor", "gear", "limits") if k not in j]
        if miss: raise FileError(f"{w}: missing {', '.join(miss)}")
        d = dict(name=name, bus=j["bus"], id=j["id"], drive=j["drive"], level=levels.get(name, level), sign=j.get("sign", 1), q0_rad=float(j.get("q0_rad", 0.)), limits=dict(j["limits"]), conf=dict(j.get("conf", {})), basis=dict(j.get("basis", {})), ambient_c=25.)
        if d["level"] not in LEVELS: raise FileError(f"{w}: level '{d['level']}' is not one of {' '.join(LEVELS)}")
        if d["drive"] not in BOARD: raise FileError(f"{w}: drive '{d['drive']}' is not one of {' '.join(BOARD)}")
        if j["motor"] not in bm.MOTORS: raise FileError(f"{w}: motor '{j['motor']}' is not in bench/motors.json")
        g = bm.JOINTS.get(j["gear"], {}).get("gear")
        if not g: raise FileError(f"{w}: gear '{j['gear']}' is not a geared entry of bench/joints.json")
        if not 1 <= d["id"] <= 126 or d["sign"] not in (1, -1): raise FileError(f"{w}: id must be 1 to 126, sign 1 or -1")
        if (d["bus"], d["id"]) in seen: raise FileError(f"{w}: bus {d['bus']} id {d['id']} is already used by {seen[d['bus'], d['id']]}")
        seen[d["bus"], d["id"]] = name; m = bm.MOTORS[j["motor"]]
        d["motor"] = dict(r_ohm=m["r_ohm"], l_h=m.get("lq_h", m.get("l_h")), kt_nm_a=m["kt_nm_a"], rotor_j=m["rotor_j"], pole_pairs=m["pole_pairs"], vbus=m["vbus"], i_max_a=m["i_max_a"], path_ohm=m["path_ohm"])
        d["gear"] = dict(backlash_rad=0., d_nm_s_rad=0.) | {k: float(v) for k, v in g.items() if k in GEAR}; d["library"] = dict(motor=j["motor"], gear=j["gear"], estimate=[x["estimate"] for x in (m, bm.JOINTS[j["gear"]]) if "estimate" in x])
        s = j.get("set", {}); keys(s, GEAR + MOTOR, w + ".set"); number(s, w + ".set"); keys(d["basis"], list(s), w + ".basis")
        for k, v in s.items():
            if not str(d["basis"].get(k, "")).startswith(BASIS): raise FileError(f"{w}.set.{k}: say where the number comes from, in [{w}.basis]. Start with {', '.join(BASIS)}")
            (d["gear"] if k in GEAR else d["motor"])[k] = v
        if not d["gear"]["d_nm_s_rad"]: jl = d["motor"]["rotor_j"] * d["gear"]["ratio"]**2; d["gear"]["d_nm_s_rad"] = 2 * .05 * math.sqrt(d["gear"]["k_nm_rad"] * jl)      # 5 % of critical, our estimate
        l = d["limits"]; keys(l, LIMITS, w + ".limits"); number(l, w + ".limits"); miss = [k for k in LIMITS if k not in l]
        if miss: raise FileError(f"{w}.limits: missing {', '.join(miss)}")
        if min(l["torque_nm"], l["velocity_rad_s"], l["timeout_s"]) <= 0 or l["lo_rad"] >= l["hi_rad"]: raise FileError(f"{w}.limits: limits must be positive and lo below hi")
        lo, hi = shape[name]
        if l["lo_rad"] < lo - 1e-9 or l["hi_rad"] > hi + 1e-9: raise FileError(f"{w}.limits: {l['lo_rad']}..{l['hi_rad']} rad is wider than the end stops in robot.urdf, {lo}..{hi}. Degrees by mistake?")
        most = d["motor"]["i_max_a"] * d["motor"]["kt_nm_a"] * d["gear"]["ratio"]
        if l["torque_nm"] > most: raise FileError(f"{w}.limits: {l['torque_nm']} N.m is more than the motor's {most:.2f} N.m at the gear output")
        for k, v in d["conf"].items():
            if "." not in k or isinstance(v, bool) or not isinstance(v, (int, float)): raise FileError(f"{w}.conf: '{k}' must be the maker's dotted setting name with a number")
        vary(d, unit, i); out.append(d)
    return out


def find(p, base):
    for b in (Path(base), HERE, HERE.parent):
        if (b / p).exists(): return (b / p).resolve()
    raise FileError(f"'{p}' not found beside the scenario or in {HERE}")


def scenario(path):
    path = Path(path)
    if not path.exists(): path = HERE / "scenarios" / f"{path}.toml"
    if not path.exists(): raise FileError(f"no scenario {path.stem}. There are: {' '.join(sorted(p.stem for p in path.parent.glob('*.toml')))}")
    s = toml(path); typed(s, SCENARIO, path.name)
    for k in ("robot", "script", "duration_s", "control_hz"):
        if k not in s: raise FileError(f"{path.name}: missing {k}")
    s = dict(args={}, level="joint", levels={}, unit="nominal", bus="ideal", expect="finished", trace_hz=1000., fault=[], check=[], about="") | s
    if s.get("end_from_s", 0.) > s.get("end_to_s", math.inf): raise FileError(f"{path.name}: end_from_s is after end_to_s")
    for f in s["fault"]:
        typed(f, FAULT, f"{path.name} fault"); miss = [k for k in ("t", "type", "target") if k not in f]
        if miss or f["type"] not in FAULTS: raise FileError(f"{path.name} fault: needs t, target and a type from {' '.join(FAULTS)}")
        if (f["type"] == "push") != ("force_n" in f) or any(len(f.get(k, "xyz")) != 3 for k in ("force_n", "point_m")): raise FileError(f"{path.name} fault: a push, and only a push, needs force_n = [x, y, z] in world axes, and may have point_m on the link")
    for c in s["check"]:
        typed(c, CHECK, f"{path.name} check")
        if c.get("measure") not in MEASURE or not {"name", "signal", "why"} <= set(c) or not {"limit", "at_least"} & set(c): raise FileError(f"{path.name} check: needs name, signal, why, limit or at_least, and a measure from {' '.join(MEASURE)}")
    if len({c["name"] for c in s["check"]}) != len(s["check"]): raise FileError(f"{path.name}: two checks share a name")
    s.update(name=path.stem, path=str(path.resolve()), robot=str(find(s["robot"], path.parent)), script=str(find(s["script"], path.parent)))
    if "world" in s: s["world"] = str(find(s["world"], path.parent))
    return s


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
