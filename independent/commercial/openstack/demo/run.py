#!/usr/bin/env python3
"""Runs the demonstration and compares the results. SPDX-License-Identifier: MIT

  python3 -m independent.commercial.openstack.demo.run              everything, about a minute; writes results.json and report.md into build/openstack/demo
  ... run --save                                                    the same, over the stored pair beside this file, which the tests and documents quote
  ... run touch --robot leg3 --level switch                         one run, on the screen only
  ... run chip                                                      optional: the maker's compiled firmware on the single knee, about 2 minutes, into build/openstack/demo/chip.json, or the stored one with --save

Limits come from SPEC.md (gates G2 and G4), set there before any result. All runs use one nominal simulated unit."""
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np
from ..interface import load, run as one
from . import scene
HERE = Path(__file__).resolve().parent; OUT = HERE.parents[1] / "build/openstack/demo"; SOLE = "left_knee"
TESTS = ("step", "touch", "slip"); MIXED = {SOLE: "switch"}
WHAT = dict(knee1="one knee", leg3="leg, 3 joints", robot24="robot, 24 joints, on a stand", stand24="robot, 24 joints, on its feet")
SLIP_S = load.scenario(HERE / "scenarios/slip.toml")["fault"][0]["t"]
LIMIT = dict(angle_mrad=1., peak_torque_pct=10., other_torque=1., impulse_pct=5., stop_time_pct=20.)
FLOOR_NM = .05      # every other joint: 10 % of its own peak, or this much. Added after a review found 10 % alone fails on ankles that carry 0.1-0.3 N.m. A hundredth of the 6 N.m limit; our choice
RUNS = [(r, t, l) for r in ("knee1", "leg3") for t in TESTS for l in ("joint", "switch")] + [("robot24", t, l) for t in TESTS for l in ("joint", "mixed")] + [("stand24", "stand", "joint")]
PAIRS = [({"knee1": "knee", "leg3": "leg", "robot24": "robot"}[r], r, "joint", r, l) for r, l in (("knee1", "switch"), ("leg3", "switch"), ("robot24", "mixed"))] + [("bookkeeping", "leg3", "joint", "robot24", "joint")]


# Comparisons known to miss their limit, with the reason. A new miss, or one that went away, makes this program and its tests fail.
_SLAP = "the lightly loaded ankle's gear teeth cross their play and hit once, for 2 ms. The height of that hit differs by {} N.m, while the ankle's RMS torque agrees within 3 %. The short model does not predict such single hits"
KNOWN = {("leg3/joint", "leg3/switch", "step", "other_torque"): _SLAP.format("0.05"), ("robot24/joint", "robot24/mixed", "step", "other_torque"): _SLAP.format("0.08"), ("robot24/joint", "robot24/mixed", "touch", "other_torque"): _SLAP.format("0.11")}


def go(robot, test, level, unit=None): return scene.execute(test, robot, "joint" if level == "mixed" else level, MIXED if level == "mixed" else None, unit=unit)


def steady_push(robot):
    """The touch test with a smooth pad and gears without friction or play, against springs in a row worked out by hand. -> (simulated N, by hand N)
    Drive 40 N.m/turn = 6.37 N.m/rad at the motor, x 81 = 516 at the joint; with the gear's 1614 in series 391. The knee uses a fifth: 103, in
    series 96.9. The heel is 0.39 m below and 0.06 m behind the knee; its centre would go 13 mm past where it meets the pad at -0.2072 m.
    Lever arms 0.336 m to the knee and 0.686 m to the hip. Two heel spheres of 20 kN/m."""
    js = [dict(j, gear=j["gear"] | dict(fric_fixed_nm=0., fric_load=0., backlash_rad=0.)) for j in load.robot(HERE / "robots" / robot)]
    _, tr = scene.execute("touch", robot, joints=js, scene=scene.read("touch") | dict(law=dict(mu=0.))); t = tr["t"]; hip, knee = 1 / (1 / 515.7 + 1 / 1614), 1 / (1 / 103.1 + 1 / 1614)
    give = .336**2 / knee + 1 / 4e4 + (.686**2 / hip if robot == "leg3" else 0.); return float(tr["truth/body/push_x_n"][(t > 1.) & (t < 1.18)].mean()), (.06 * math.cos(.44) + .39 * math.sin(.44) - .2072) / give


def stop_s(tr, t0):
    """Seconds from the fault to the first cycle whose reply shows the drive switched off: the targets stop changing there."""
    a, t = tr[f"seen/{SOLE}/ask_rad"], tr["t"]; k = np.flatnonzero(np.diff(a) != 0); return float(t[k[-1]] - t0)


def facts(test, tr):
    """What a person would want to know about one run."""
    t, q, g = tr["t"], tr[f"truth/{SOLE}/q_rad"], tr[f"truth/{SOLE}/gear_nm"]; o = dict(peak_gear_nm=float(np.abs(g).max()))
    if test == "touch": f = tr["truth/body/push_x_n"]; o |= dict(peak_push_n=float(f.max()), steady_push_n=float(f[(t >= 1.0) & (t <= 1.18)].mean()), impulse_n_s=float(f.sum() * (t[1] - t[0])))
    if test == "slip": o |= dict(stopped_after_s=stop_s(tr, SLIP_S), furthest_rad=float(q.max()))
    if test == "stand": z = tr["truth/body/push_z_n"]; o |= dict(floor_n=float(z[(t > .3) & (t < .6)].mean()), tilt_deg=float(np.degrees(tr["truth/body/tilt_rad"].max())))
    return o


def compare(test, a, b, names):
    """Same test, two ways. Worst joint counts. After a fault only the event and its time have a limit: the travel is reported."""
    t = a["t"]; m = (t > .1) & (t <= (SLIP_S if test == "slip" else 9e9)); rms = lambda x: float(np.sqrt(np.mean(x**2))); o = {}
    e = {n: 1e3 * rms(a[f"truth/{n}/q_rad"][m] - b[f"truth/{n}/q_rad"][m]) for n in names}; far = max(e, key=e.get); o["angle_mrad"] = e[far]
    pk = lambda x, n=SOLE: float(np.abs(x[f"truth/{n}/gear_nm"][m]).max()); o["peak_torque_pct"] = 100 * abs(pk(a) / pk(b) - 1); x, y = facts(test, a), facts(test, b)
    rest = {n: (abs(pk(a, n) - pk(b, n)), pk(b, n)) for n in names if n != SOLE}; use = {n: d / max(.1 * p, FLOOR_NM) for n, (d, p) in rest.items()}
    if use: o["other_torque"] = max(use.values())
    if test == "touch": o["impulse_pct"] = 100 * abs(x["impulse_n_s"] / y["impulse_n_s"] - 1)
    if test == "slip": o["stop_time_pct"] = 100 * abs(x["stopped_after_s"] / y["stopped_after_s"] - 1)
    return {k: dict(value=v, limit=LIMIT[k], ok=bool(v <= LIMIT[k])) for k, v in o.items()} | (dict(other_torque_worst=(lambda n: dict(joint=n, differs_nm=rest[n][0], peak_nm=rest[n][1]))(max(use, key=use.get))) if use else {}) | dict(worst_joint=far, angle_mrad_by_joint={n: round(v, 4) for n, v in e.items() if v > 1e-6}) | (dict(travel_difference_rad=abs(x["furthest_rad"] - y["furthest_rad"])) if test == "slip" else {})


def library_path(robot="leg3", test="slip"):
    """The same run through the maker's own Python library, with the simulated robot in memory where the cable would be: the road to
    hardware. -> largest difference in anything the program saw, and what the checks could still tell."""
    x, a = go(robot, test, "joint"); y, b = go(robot, test, "real"); i = np.clip(np.searchsorted(a["t"], b["t"] - 1e-9), 0, len(a["t"]) - 1); k = [k for k in b if k.startswith("seen/")]
    return dict(robot=robot, test=test, ended=y["status"], same_ending=x["why"] == y["why"], largest_difference=max(float(np.nanmax(np.abs(np.nan_to_num(a[n][i]) - np.nan_to_num(b[n])))) for n in k), truth_visible=any(n.startswith("truth") for n in b), checks={c["name"]: c["verdict"] for c in y["checks"]})


def with_cable(tr, robot="robot24", bus="mjcanfd"):
    """The same tests with the delays of the maker's USB adapter and four drives per cable (studies/fleet/bus.py). Elsewhere messages arrive at once."""
    out = {}
    for t in ("step", "slip"):
        r, b = scene.execute(t, robot, bus=bus); n = sum(r["unanswered"].values()); c = compare(t, tr[f"{robot}/{t}/joint"], b, [SOLE]); out[t] = dict(verdict=r["verdict"], ended=r["status"], unanswered=n, knee_angle_shift_mrad=c["angle_mrad"]["value"], stop_time_s=facts(t, b).get("stopped_after_s"))
    return dict(robot=robot, bus=bus, tests=out)


def within(d, *kinds): p = [p for p in d["pairs"] if p["kind"] in kinds]; return sum(all(v["ok"] for k, v in x["result"].items() if k in LIMIT) for x in p), len(p)


def tally(d):
    """Comparisons that can fail, counted apart from the three that cannot unless the bookkeeping is wrong."""
    n = lambda *k: "{} of {}".format(*within(d, *k))
    return f"Short model against the maker's code, comparisons within limits: {n('knee', 'leg', 'robot')} (one knee {n('knee')}, leg {n('leg')}, robot {n('robot')}; in the robot only the left knee of 24 joints runs the maker's code). Leg against robot, both on the short model: {n('bookkeeping')} the same, which checks the bookkeeping and not the model."


def misses(d): return {(p["a"], p["b"], p["test"], k) for p in d["pairs"] for k, v in p["result"].items() if k in LIMIT and not v["ok"]}


def everything(show=print):
    t0, c0, res, tr = time.time(), time.process_time(), {}, {}
    for r, t, l in RUNS:
        a, c = time.time(), time.process_time(); k = f"{r}/{t}/{l}"; x, tr[k] = go(r, t, l)
        lim = {n: v for n, v in x["drive_limits"].items() if x["levels"][n] == "joint"}; top = max((v["at_ceiling"] for v in lim.values()), default=0.)
        res[k] = dict(verdict=x["verdict"], ended=x["status"], why=x["why"], label=x["label"] if l != "mixed" else "our simulation; vendor code executed in the left knee", checks={y["name"]: dict(value=y["value"], verdict=y["verdict"]) for y in x["checks"]}, at_ceiling={n: round(v["at_ceiling"], 4) for n, v in lim.items() if v["at_ceiling"] > .005}, facts=facts(t, tr[k]), skipped_joints=x["skipped"],
                      clamped={n: v for n, v in x["clamped"].items() if v}, ignored_settings=sorted({s for v in x["ignored_settings"].values() for s in v}), at_ceiling_worst=top, trusted=bool(top <= .05), estimate_count=x["estimate_count"], simulated_s=float(tr[k]["t"][-1]), wall_s=round(time.time() - a, 1), cpu_s=round(time.process_time() - c, 1))
        show(f"  {x['verdict'].upper():<5} {k:<22} ended: {x['status']:<9} {res[k]['wall_s']:5.1f} s")
    pairs = []
    for kind, r1, l1, r2, l2 in PAIRS:
        for t in TESTS: a, b = tr[f"{r1}/{t}/{l1}"], tr[f"{r2}/{t}/{l2}"]; names = [n.split("/")[1] for n in a if n.endswith("/q_rad") and n.startswith("truth") and n in b]; pairs.append(dict(kind=kind, test=t, a=f"{r1}/{l1}", b=f"{r2}/{l2}", joints=len(names), result=compare(t, a, b, names)))
    push = {r: dict(zip(("simulated_n", "by_hand_n"), steady_push(r))) for r in ("knee1", "leg3")}; passed = all(x["verdict"] == "pass" for x in res.values())
    return dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.run", label="our simulation; level switch also executes the maker's control source", unit="one nominal simulated unit", made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), wall_s=round(time.time() - t0, 1), cpu_s=round(time.process_time() - c0, 1),
                weight_n=float(scene.robot.open(HERE / "robots/stand24/robot.urdf").sums()["mass"] * 9.81), all_runs_pass=passed, clean_gear_push=push, library_path=library_path(), with_cable=with_cable(tr), runs=res, pairs=pairs)


def report(d):
    R = d["runs"]; f = lambda k, n: R[k]["facts"][n]; tick = lambda v: ("under 1e-6" if v["value"] < 1e-6 else f"{v['value']:.2g}") + ("" if v["ok"] else f" **over {v['limit']:g}**"); L = [f"# Demonstration report", "", f"Made by `demo/run.py`, {d['made_utc']}, in {d['wall_s']:.0f} s. **Simulation only, one nominal unit.** Runs passed: {sum(x['verdict'] == 'pass' for x in R.values())} of {len(R)}. {tally(d)}", "",
        "`joint`: our short drive model. `switch`: the maker's control source on a switched motor. `mixed`: left knee at `switch`, 23 joints at `joint`.", "", "## Runs", "", "| Robot | Test | Drives | Result | Ended | Peak knee gear torque | More | Time |", "|---|---|---|---|---|---:|---|---:|"]
    for k, x in R.items():
        r, t, l = k.split("/"); y = x["facts"]; more = dict(step=lambda: "", touch=lambda: f"push {y['steady_push_n']:.1f} N steady, {y['peak_push_n']:.0f} N peak", slip=lambda: f"stopped after {1e3 * y['stopped_after_s']:.0f} ms, reached {y['furthest_rad']:.2f} rad", stand=lambda: f"floor carries {y['floor_n']:.1f} N of {d['weight_n']:.1f} N, tilt {y['tilt_deg']:.1f}°")[t]()
        L.append(f"| {WHAT[r]} | {t} | {l} | {x['verdict']}{'' if x['trusted'] else ' (' + max(x['at_ceiling'], key=x['at_ceiling'].get) + ' at its torque ceiling ' + format(100 * x['at_ceiling_worst'], '.0f') + '% of the time: outside the short model’s trusted range)'} | {x['ended']} | {y['peak_gear_nm']:.2f} N·m | {more} | {x['wall_s']:.1f} s |")
    L += ["", "## Where runs overlap", "", "Angle: worst joint, RMS. Knee torque: left knee peak. Other joints: the worst one's peak torque, as a share of what is allowed, which is 10% or 0.05 N·m, whichever is more. For `slip`, all count up to the fault only.", "", "| Compared | Test | Joints | Angle, mrad (limit 1) | Knee torque, % (10) | Other joints (1) | Impulse, % (5) | Time to stop, % (20) | Travel after the fault differs by |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for p in d["pairs"]: r = p["result"]; g = lambda k: tick(r[k]) if k in r else "–"; L.append(f"| {p['a']} and {p['b']} | {p['test']} | {p['joints']} | {g('angle_mrad')} | {g('peak_torque_pct')} | {g('other_torque')} | {g('impulse_pct')} | {g('stop_time_pct')} | {format(r['travel_difference_rad'], '.3f') + ' rad' if 'travel_difference_rad' in r else '–'} |")
    L += [""] + [f"**Known miss.** {a} and {b}, {t}: {KNOWN.get((a, b, t, k), 'NEW, not explained yet')}." for a, b, t, k in sorted(misses(d))]
    L += ["", "## Against a calculation by hand", "", "Steady push on a smooth pad, with gears that have no friction or play.", "", "| | Simulated | By hand |", "|---|---:|---:|"] + [f"| {WHAT[r]} | {v['simulated_n']:.2f} N | {v['by_hand_n']:.2f} N |" for r, v in d["clean_gear_push"].items()]
    p = d["library_path"]; L += ["", "## Through the maker's Python library", "", f"The {p['test']} test on the {WHAT[p['robot']]}, with a simulated robot in memory instead of a cable: ended {p['ended']}, largest difference in any value the program saw: {p['largest_difference']:g}. Hidden values are not available there, so checks that need them say: {', '.join(sorted({v for v in p['checks'].values() if v != 'pass'}))}."]
    c = d["with_cable"]; L += ["", "## With message delays", "", f"All runs above deliver messages at once. With the modelled delays of the maker's USB adapter and four drives per cable, the 24-joint robot: " + "; ".join(f"`{t}` {x['verdict']}, knee shifted by {x['knee_angle_shift_mrad']:.1f} mrad RMS" + (f", stopped after {1e3 * x['stop_time_s']:.0f} ms" if x["stop_time_s"] else "") for t, x in c["tests"].items()) + "."]
    return "\n".join(L) + "\n"


def chip(save=False):
    """Level 0. The compiled firmware has no gear friction around it, so the level-1 and level-2 runs beside it have none either."""
    from ..interface import world
    out = {}; tr = {}; s = load.scenario(HERE / "scenarios/step.toml"); still = dict(fric_fixed_nm=0., fric_load=0.)
    for l in ("chip", "switch", "joint"):
        js = load.robot(HERE / "robots/knee1", level=l); js = [dict(j, gear=j["gear"] | still) for j in js]; a = time.time(); x, tr[l] = scene.execute("step", "knee1", l, joints=js); out[l] = dict(verdict=x["verdict"], label=x["label"], wall_s=round(time.time() - a, 1), ignored_settings=x["ignored_settings"], checks=x["checks"]); one.show(x)
    m = tr["chip"]["t"] > .1; e = {l: float(1e3 * np.sqrt(np.mean((tr[l][f"truth/{SOLE}/q_rad"] - tr["chip"][f"truth/{SOLE}/q_rad"])[m]**2))) for l in ("switch", "joint")}; print("angle against the compiled firmware, mrad RMS (limit 1):", e)
    to = HERE if save else OUT; to.mkdir(parents=True, exist_ok=True); print("written:", to / "chip.json")
    (to / "chip.json").write_text(json.dumps(dict(command="RTIMEOUT=400 independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.run chip" + " --save" * save, made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), note="step on the single knee, no gear friction, one nominal unit", angle_mrad_rms_against_chip=e, limit=1., runs=out), indent=1) + "\n"); return 0 if max(e.values()) <= 1 else 1


def main(a=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("test", nargs="?", choices=(*TESTS, "stand", "chip")); p.add_argument("--robot", choices=WHAT); p.add_argument("--unit"); p.add_argument("--level", choices=("joint", "switch", "mixed", "chip"), default="joint"); p.add_argument("--save", action="store_true", help="replace the stored, tracked results instead of writing to build/openstack/demo"); a = p.parse_args(a)
    if a.test == "chip": return chip(a.save)
    if a.save and a.test: p.error("--save goes with the whole demonstration or with chip")
    if a.test: x, tr = go(a.robot or ("stand24" if a.test == "stand" else "knee1"), a.test, a.level, a.unit); one.show(x); print("  " + ", ".join(f"{k} {v:.3g}" for k, v in facts(a.test, tr).items())); return 0 if x["verdict"] == "pass" else 1
    print("Same test files on one knee, a leg and a 24-joint robot. Simulation only."); d = everything(); d["command"] += " --save" * a.save; to = HERE if a.save else OUT; to.mkdir(parents=True, exist_ok=True); (to / "results.json").write_text(json.dumps(d, indent=1) + "\n"); (to / "report.md").write_text(report(d)); print("\n" + report(d).split("\n", 2)[2]); print(f"written: {to / 'report.md'} and results.json"); return 0 if d["all_runs_pass"] and misses(d) == set(KNOWN) and d["library_path"]["largest_difference"] == 0 and all(x["verdict"] == "pass" for x in d["with_cable"]["tests"].values()) else 1


if __name__ == "__main__": sys.exit(main())
