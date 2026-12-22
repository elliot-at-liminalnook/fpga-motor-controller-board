"""Ranks the open actuators and turns their published numbers into simulator settings. SPDX-License-Identifier: MIT
  bin/light python3 -B -m independent.commercial.openstack.path.actuators      -> actuators.json   (from the repository root)
Three scores, each 0 to 1: openness, measured data, ease of simulation. Simple averages: a judgment, so the order is
also recomputed for every mix of the three weights."""
import json, math, tomllib
from pathlib import Path
HERE = Path(__file__).resolve().parent
JOBS = {"arm": dict(hold=3.2, peak=9.6, at=5.), "leg": dict(hold=17.28, peak=34.56, at=12.)}       # docs/independent-commercial/topics/GEARING.md:27, pin b4a9646
ROOM, LIMIT, COLD, TC = 40., 110., 25., .0051          # our room and winding limit (GEARING.md:27); copper growth per degree measured in arXiv 2202.12395 4.3


def read(): return tomllib.loads((HERE / "actuators.toml").read_text())["a"]
def mean(d): return sum(d.values()) / len(d)
def scores(a): return dict(open=(a["reuse"] + mean(a["files"])) / 2, measured=mean(a["measured"]), sim=mean(a["sim"]))


def hold(n):
    """Torque held for ever in our 40 C room at 110 C winding, with the paper's fan and heat path. Loss = (T/Km)^2, grown by hot copper."""
    if not {"km", "rth"} <= n.keys(): return None
    return n["km"] * math.sqrt((LIMIT - ROOM) / n["rth"] / (1 + TC * (LIMIT - COLD)))


def fits(n, job):
    """yes / no / not known. Uses the 20 s peak where there is one: a 2 s rating is not a working torque."""
    j = JOBS[job]; h = hold(n) or n.get("cont"); p = n.get("peak20", n.get("peak")); v = n.get("speed")
    known = [None if a is None else a >= b for a, b in ((h, j["hold"]), (p, j["peak"]), (v, j["at"]))]
    return "no" if False in known else "not known" if None in known else "yes"


def gear(n, fallback_k=242.7):
    """Settings for joints.toml. Efficiency e while driving means a loss of c = 1/e - 1 of the output torque."""
    out = {k: n[k] for k in ("ratio", "k_nm_rad", "backlash_rad") if k in n}; basis = {k: "published" for k in out}
    if "efficiency" in n: out["fric_load"] = round(1 / n["efficiency"] - 1, 4); basis["fric_load"] = "published efficiency, converted by us"
    if "k_nm_rad" not in out: out["k_nm_rad"] = fallback_k; basis["k_nm_rad"] = "estimate, borrowed from COMPAct 7.2"
    return out, basis


def rank(rows, step=.1):
    s = {a["id"]: scores(a) for a in rows if a["reuse"]}; n = round(1 / step); first, third = {}, {}; mixes = [(i / n, j / n, (n - i - j) / n) for i in range(n + 1) for j in range(n + 1 - i)]
    for w in mixes:
        o = sorted(s, key=lambda k: -sum(a * b for a, b in zip(w, s[k].values())))
        first[o[0]] = first.get(o[0], 0) + 1
        for k in o[:3]: third[k] = third.get(k, 0) + 1
    order = sorted(s, key=lambda k: -mean(s[k])); return order, {k: round(first.get(k, 0) / len(mixes), 3) for k in order}, {k: round(third.get(k, 0) / len(mixes), 3) for k in order}


def simulate(rows, cases=((None, None), ("COMPAct 7.2", .2), ("COMPAct 14", .2), ("COMPAct 7.2", 0.))):
    """The bench motor behind each published gear, same swing, level 2. Only the gear changes: the motor is not the one its authors used.
    Fixed friction was not published, so .2 N.m is OUR GUESS. The last case has none: the arm drops before the drive has switched on."""
    from ..interface import load, run
    out = {}
    for n, fixed in cases:
        j = load.robot(load.HERE / "robots/mj5208_arm"); g = j[0]["gear"]
        if n: a = next(a for a in rows if a["id"] == n); g.update(gear(a["numbers"])[0], fric_fixed_nm=fixed)
        Jm = j[0]["motor"]["rotor_j"] * g["ratio"]**2; g["d_nm_s_rad"] = 2 * .05 * math.sqrt(g["k_nm_rad"] * Jm)                 # as interface/load.py does it
        r, _ = run.execute("swing", "joint", out=False, joints=j, parts="openstack"); c = {x["name"]: x for x in r["checks"]}["arm follows"]
        kp = j[0]["conf"]["servo.pid_position.kp"] / 2 / math.pi * g["ratio"]**2; by_hand = (g["fric_fixed_nm"] + g["fric_load"] * .98) / kp + .98 * (1 - math.cos(.6)) / g["k_nm_rad"]      # friction over the drive's stiffness, plus twist from the changing weight
        out[f"{n or 'bench gear 9:1'}, fixed friction {g['fric_fixed_nm']:g}"] = dict(ended=r["status"], why=r["why"], error_mrad=round(1e3 * c["value"], 2), by_hand_mrad=round(1e3 * by_hand, 2), rings_at_hz=round(math.sqrt(g["k_nm_rad"] * (1 / .0205 + 1 / Jm)) / 2 / math.pi, 1))      # 0.0205: arm about its hinge, robot.urdf
    return out


def main(to=HERE / "actuators.json"):
    rows = read(); order, first, top = rank(rows); by = {a["id"]: a for a in rows}
    out = dict(label="our judgment applied to published measurements and repository contents; nothing built or measured by us", command="bin/light python3 -B -m independent.commercial.openstack.path.actuators", jobs=JOBS, order=order, first_in_share_of_weights=first, top3_in_share_of_weights=top, rows={})
    for k in order + [a["id"] for a in rows if not a["reuse"]]:
        a = by[k]; n = a["numbers"]; s = {x: round(y, 3) for x, y in scores(a).items()}; h = hold(n)
        out["rows"][k] = dict(s, mean=round(mean(s), 3), reusable=bool(a["reuse"]), hold_40c_nm=h and round(h, 2), arm=fits(n, "arm"), leg=fits(n, "leg"), gear=gear(n)[0], basis=gear(n)[1])
        print(f"{k:<25}" + "  ".join(f"{x} {y:.2f}" for x, y in s.items()) + f"  mean {mean(s):.2f}  arm {out['rows'][k]['arm']:<10} leg {out['rows'][k]['leg']:<10}" + ("" if a["reuse"] else " NOT REUSABLE") + (f" hold {h:.2f}" if h else ""))
    print("first / in top three, share of weight mixes:", {k: (first[k], top[k]) for k in order[:5]})
    out["simulated"] = dict(label="our simulation, scenario swing, level joint. Fixed friction of the printed gears is our guess", rows=simulate(rows)); [print(k, v) for k, v in out["simulated"]["rows"].items()]
    Path(to).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__": main()
