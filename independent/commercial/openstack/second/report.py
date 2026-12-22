"""All runs into results.json, and report.md from it. SPDX-License-Identifier: MIT

  python3 -m independent.commercial.openstack.second.report run WAY...     nominal unit, one knee and the leg, five tests each. WAY as in WAYS
  ... report units WAY...                                                    four selection units on one knee: the same five tests
  ... report leg WAY...                                                      the lost bus on the leg, four selection units
  ... report brake                                                               the vendor's braking current after a time-out, 0 to 20 A
  ... report write                                                           report.md from results.json, conform.json and tune.json
Settings were chosen in tune.py on development units 0 to 2. Selection units 0 to 3 were not used for that. Confirmation units stay closed."""
import fcntl, json, sys, time
from pathlib import Path
import numpy as np
from . import run
from .drivers import DRIVES
from .parts import KD, KP, TOP
from ..interface import load
HERE = run.HERE; OUT = HERE / "results.json"; UNITS = [f"selection:{i}" for i in range(4)]
QUIET = dict(k=.12, d=.06)          # tune.json, development units: the stiffest whose gear torque shakes less than twice as much as with moteus on every unit, and of those the one that follows best. Rule written after seeing the grid
STIFF = dict(p_kp=2., p_ki=5., p_kd=.25)      # the same rule on the grid `stiffer`, with at most twice the file's stiffness (that cap was added after seeing the grid: 4 times followed better still, 7.7 mrad, and shook just under the rule)
MORE = dict(vesc_position_coast=dict(brake_a=0.), vesc_position_stiff=STIFF, vesc_inside_own_speed=dict(speed_hz=0., pll_rad_s=3000.))
ONLY = dict(vesc_position_soft=("touch",), vesc_position_coast=("lost", "oneway"))
# way: (drive, words)
WAYS = dict(moteus=("moteus", "moteus"), vesc_position=("vesc_position", "VESC, own position loop, 10 A brake at the time-out"), vesc_position_coast=("vesc_position", "VESC, own loop, time-out as the factory sets it"), vesc_position_stiff=("vesc_position", "VESC, own loop, gains above the joint file's"), vesc_position_soft=("vesc_position", "VESC, own loop, set soft beforehand"),
            vesc_host=("vesc_host", "VESC, torque from the computer, full stiffness"), vesc_host_quiet=("vesc_host", "VESC, torque from the computer, softened until quiet"), vesc_inside=("vesc_inside", "VESC, our law added inside"), vesc_inside_own_speed=("vesc_inside", "VESC, our law on its own speed estimate, made faster"))


def go(way, robot, test, unit="nominal"):
    drive = WAYS[way][0]; js = None; change = None; s = run.scenario(test)
    if way == "vesc_host_quiet": js = [dict(j, conf=j["conf"] | {KP: j["conf"][KP] * QUIET["k"], KD: j["conf"][KD] * QUIET["d"]}) for j in load.robot(run.demo.HERE / "robots" / robot, level="switch", unit=unit)]
    if way == "vesc_position_soft":      # what the script would ask for while running, written into the drive before the run
        soft = s["args"].get("stiffness", {}); js = [dict(j, conf=j["conf"] | {KP: j["conf"][KP] * soft.get(j["name"], 1.)}) for j in load.robot(run.demo.HERE / "robots" / robot, level="switch", unit=unit)]; change = dict(args={k: v for k, v in s["args"].items() if k != "stiffness"})
    r, tr = run.execute(test, robot, drive, unit=unit, joints=js, change=change, more=MORE.get(way))
    x = dict(verdict=r["verdict"], ended=r["status"], why=r["why"][:160], label=r["label"], checks={c["name"]: dict(value=c["value"], verdict=c["verdict"]) for c in r["checks"]}, dropped=r["dropped"], bad_messages=r["bad_messages"], wall_s=r["wall_s"])
    if len(tr["t"]) > 300 and r["ended_s"] > .2: x["facts"] = run.facts(r, tr)
    return x


def brake(amps, unit="nominal"):
    """The vendor's own time-out braking current, l_current_max here is 24.4 A. (0 is the factory setting.)"""
    r, tr = run.execute("lost", "knee1", "vesc_position", unit=unit, more=dict(brake_a=float(amps))); f = run.facts(r, tr); return {k: round(f[k], 4) for k in ("furthest_rad", "at_end_rad", "fastest_after_expiry_rad_s")}


def keep(part, k, v):
    with open(TOP / "build/openstack_second/results.lock", "w") as l:
        fcntl.flock(l, fcntl.LOCK_EX); d = json.loads(OUT.read_text()) if OUT.exists() else dict(label="our simulation; vendor code executed in every drive", command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.second.report run|units WAY, and brake", nominal={}, units={})
        d.setdefault(part, {})[k] = v; d[part] = dict(sorted(d[part].items())); d["quiet"] = QUIET; d["made_utc"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()); OUT.write_text(json.dumps(d, indent=1) + "\n")


def text():
    """report.md, from the tracked numbers alone."""
    d = json.loads(OUT.read_text()); N, U = d["nominal"], d["units"]; L = ["# The same tests on two makers' drive code", "", f"Made by `second/report.py`, {d['made_utc']}. **Simulation only.** Vendor code runs in every drive; motor, gears, bodies and bus are ours.", ""]
    words = {k: v[1] for k, v in WAYS.items()}; F = lambda k, n, s="{:.1f}": s.format(N[k]["facts"][n]) if k in N and n in N[k].get("facts", {}) else "–"; V = lambda k: N[k]["verdict"] if k in N else "–"
    for robot, title in (("knee1", "One knee"), ("leg3", "Leg, three joints")):
        L += [f"## {title}, nominal unit", "", "| Drive | Motion: result, error (10 mrad allowed), shaking of gear torque | Contact: result, steady push, peak | Slip: result, noticed after, went to | Lost bus: result, torque just before the time-out, went to, ended at | Half lost bus: result, how the program ended |", "|---|---|---|---|---|---|"]
        shook = [w for w in WAYS if N.get(f"{w}/{robot}/step", {}).get("facts", {}).get("shake_nm", 0 if f"{w}/{robot}/step" in N and N[f"{w}/{robot}/step"]["ended"] == "finished" else 99 if f"{w}/{robot}/step" in N else 0) > 1.5]
        for w in WAYS:
            if w in shook: L.append(f"| {words[w]} | {V(f'{w}/{robot}/step')}: shakes, {F(f'{w}/{robot}/step', 'shake_nm')} N·m, {N[f'{w}/{robot}/step']['ended']} | not scored: already shaking | not scored | not scored | not scored |"); continue
            k = lambda t: f"{w}/{robot}/{t}"
            if not any(k(t) in N for t in run.TESTS): continue
            L.append(f"| {words[w]} | {V(k('step'))}, {F(k('step'), 'error_rms_mrad')} mrad, {F(k('step'), 'shake_nm', '{:.2f}')} N·m | {V(k('touch'))}, {F(k('touch'), 'steady_push_n')} N, {F(k('touch'), 'peak_push_n', '{:.0f}')} N | {V(k('slip'))}, {F(k('slip'), 'noticed_after_ms', '{:.0f}')} ms, {F(k('slip'), 'furthest_rad', '{:.2f}')} rad | {V(k('lost'))}, {F(k('lost'), 'torque_at_90ms_nm')} N·m, {F(k('lost'), 'furthest_rad', '{:.2f}')} rad, {F(k('lost'), 'at_end_rad', '{:.2f}')} rad | {V(k('oneway'))}, {N[k('oneway')]['ended'] if k('oneway') in N else '–'} |")
        L.append("")
    L += ["## Four other simulated knees (selection units 0 to 3)", "", "Passed, and the worst value.", "", "| Drive | Motion error, mrad | Contact, steady push | Slip, noticed after | Lost bus, speed after the time ran out (1 rad/s allowed) | Half lost bus, noticed after |", "|---|---|---|---|---|---|"]
    for w in WAYS:
        R = lambda t: [U[f"{w}/{t}/{u}"] for u in UNITS if f"{w}/{t}/{u}" in U]
        if not any(R(t) for t in run.TESTS): continue
        show = lambda t, n, pick, s: (lambda r: f"{sum(x['verdict'] == 'pass' for x in r)} of {len(r)}" + (", " + s.format(pick(x["facts"][n] for x in r if n in x.get("facts", {}))) if any(n in x.get("facts", {}) for x in r) else ""))(R(t)) if R(t) else "–"
        L.append(f"| {words[w]} | {show('step', 'error_rms_mrad', max, 'worst {:.1f}')} | {show('touch', 'steady_push_n', min, 'least {:.1f} N')} | {show('slip', 'noticed_after_ms', max, 'worst {:.0f} ms')} | {show('lost', 'fastest_after_expiry_rad_s', max, 'worst {:.2f}')} | {show('oneway', 'noticed_after_ms', max, 'worst {:.0f} ms')} |")
    if "legs" in d:
        L += ["", "## Lost bus on the leg, four other simulated legs (selection units 0 to 3)", "", "| Drive | Passed | Knee speed after the time ran out, rad/s (1 allowed) |", "|---|---:|---|"]
        for w in WAYS:
            if r := [d["legs"][k] for u in UNITS if (k := f"{w}/lost/{u}") in d["legs"]]: L.append(f"| {words[w]} | {sum(x['verdict'] == 'pass' for x in r)} of {len(r)} | {', '.join(format(x['facts']['fastest_after_expiry_rad_s'], '.2f') for x in r)} |")
    if "brake" in d: L += ["", "## A braking current after the time-out (VESC setting, off as delivered)", "", "Lost bus in mid swing, one nominal knee, vendor position loop. The knee was at 0.63 to 0.68 rad when its time ran out.", "", "| Braking current | Went to | At the end |", "|---:|---:|---:|"] + [f"| {a} A | {x['furthest_rad']:.2f} rad | {x['at_end_rad']:.2f} rad |" for a, x in sorted(d["brake"].items(), key=lambda x: float(x[0]))]
    p = HERE / "conform.json"
    if p.exists():
        c = json.loads(p.read_text()); D = c["drives"]; L += ["", "## Conformance", "", "| Asked | " + " | ".join(run.WORDS[k] for k in D) + " |", "|---|" + "---|" * len(D)] + [f"| {w} | " + " | ".join(f"{D[k][n]['verdict']}{': ' + D[k][n]['found'] if D[k][n]['found'] else ''}" for k in D) + " |" for n, w in c["want"].items()]
        L += ["", "| On the bus | " + " | ".join(run.WORDS[k] for k in D) + " |", "|---|" + "---|" * len(D), "| Worst-case bits a joint and cycle, and joints on 1 Mbit/s at 500 Hz | " + " | ".join(f"{b}, {int(2000 // b)}" if (b := DRIVES[k].card.bits_per_cycle) else "see studies/fleet" for k in D) + " |"]
    return "\n".join(L) + "\n"


def main(a):
    if a[0] == "write": (HERE / "report.md").write_text(text()); return print("written", HERE / "report.md")
    if a[0] == "brake":
        for i in (0, 5, 10, 15, 20): x = brake(i); keep("brake", str(i), x); print(i, x)
        return
    for w in a[1:]:
        if a[0] == "run":
            for r in run.ROBOTS:
                for t in run.TESTS:
                    if t not in ONLY.get(w, run.TESTS): continue
                    x = go(w, r, t); keep("nominal", f"{w}/{r}/{t}", x); print(w, r, t, x["verdict"], x["ended"], {k: round(v, 3) for k, v in x.get("facts", {}).items()}, flush=True)
        elif a[0] == "leg":
            for u in UNITS: x = go(w, "leg3", "lost", u); keep("legs", f"{w}/lost/{u}", x); print(w, "leg lost", u, x["verdict"], x["facts"]["fastest_after_expiry_rad_s"], flush=True)
        else:
            for t in run.TESTS:
                if t not in ONLY.get(w, run.TESTS) or w in ("vesc_position", "vesc_position_stiff") and t == "touch": continue
                for u in UNITS: x = go(w, "knee1", t, u); keep("units", f"{w}/{t}/{u}", x); print(w, t, u, x["verdict"], x["ended"], flush=True)


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
