#!/usr/bin/env python3
"""How far two of the demonstration's findings reach. OUR SIMULATION, short model, one nominal unit. SPDX-License-Identifier: MIT

  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.limits        about 30 s; writes limits.json and limits.md

slips()   the sensor slip of the `slip` test, in other sizes: which ones the program's guard sees, and how late
pushes()  why a knee pushes less inside a leg: hip springiness, gear play or friction, and how much depends on the depth of the press"""
import copy, json, math, sys, time
import numpy as np
from ..interface import load
from . import scene
from .run import HERE, SLIP_S, SOLE, facts, stop_s
SLIPS = (.1, -.1, .2, -.2, .3, .45, .9); WATCH_S = 2.; ROBOTS = ("knee1", "leg3"); PRESS = .44
SMOOTH, TIGHT = dict(fric_fixed_nm=0., fric_load=0.), dict(backlash_rad=0.)
GEARS = {"as built": {}, "no friction": SMOOTH, "no play": TIGHT, "neither": SMOOTH | TIGHT}


def slip(robot, size, level="joint"):
    """One slip. The run lasts WATCH_S after it, and nothing is changed but the size and the length."""
    s = load.scenario(HERE / "scenarios/slip.toml"); f = [dict(s["fault"][0], value=size)]
    r, tr = scene.execute("slip", robot, level, change=dict(fault=f, duration_s=SLIP_S + WATCH_S, end_to_s=SLIP_S + WATCH_S)); t = tr["t"]; seen = r["status"] == "aborted"; stop = stop_s(tr, SLIP_S) if seen else None
    m = (t >= SLIP_S) & (t <= (SLIP_S + stop if seen else 9.)); off = np.abs(tr[f"truth/{SOLE}/q_rad"] - tr[f"seen/{SOLE}/ask_rad"])[m]
    return dict(robot=robot, slip_rad=size, noticed=seen, after_s=stop, off_target_rad=float(off.max()), settled_off_rad=None if seen else float(off[-200:].mean()), torque_left=math.cos(7 * size))


def slips(): return [slip(r, x) for x in SLIPS for r in ROBOTS]


def by_hand(robot, play=0., to=PRESS, hip_times=1.):
    """Springs in a row, as demo/run.py steady_push(). Play takes its whole width out of the press at each joint: the leg hangs on
    one face of the gap when the drive takes its zero, and the pad is pushed from the other face."""
    hip, knee = 1 / (1 / 515.7 + 1 / 1614) * hip_times, 1 / (1 / 103.1 + 1 / 1614); leg = robot == "leg3"; past = .06 * math.cos(to) + .39 * math.sin(to) - .2072
    return max(0., past - play * (.336 + (.686 if leg else 0.))) / (.336**2 / knee + 1 / 4e4 + (.686**2 / hip if leg else 0.))


def push(robot, gear=None, to=PRESS, hip_times=1., mu=None):
    a = copy.deepcopy(load.scenario(HERE / "scenarios/touch.toml")["args"]); a["moves"][SOLE][0][2] = to; js = load.robot(HERE / "robots" / robot)
    for j in js:
        j["gear"] |= gear or {}
        if j["name"] == "left_hip_pitch": j["gear"]["k_nm_rad"] *= hip_times; a["stiffness"] = a["stiffness"] | {j["name"]: hip_times}
    w = scene.read("touch"); r, tr = scene.execute("touch", robot, joints=js, change=dict(args=a), scene=w if mu is None else w | dict(law=dict(mu=mu)))
    return facts("touch", tr)["steady_push_n"], max(v["at_ceiling"] for v in r["drive_limits"].values())


def pushes():
    lash = load.robot(HERE / "robots/knee1")[0]["gear"]["backlash_rad"]; both = lambda f: {r: f(r) for r in ROBOTS}
    return dict(play_rad=lash, gears={n: both(lambda r: push(r, g)[0]) for n, g in GEARS.items()},
                smooth_pad={n: dict(simulated=both(lambda r: push(r, SMOOTH | g, mu=0.)[0]), by_hand=both(lambda r: by_hand(r, p))) for n, g, p in (("no play", TIGHT, 0.), ("with play", {}, lash))},
                stiff_hip=dict(times=5, leg3=push("leg3", hip_times=5.)[0]),
                depth=[dict(to_rad=x, past_pad_mm=1e3 * (.06 * math.cos(x) + .39 * math.sin(x) - .2072), **{r: dict(zip(("push_n", "at_ceiling"), push(r, to=x))) for r in ROBOTS}) for x in (.42, .44, .46, .48)])


def report(d):
    p = d["pushes"]; g = p["gears"]; f = lambda x: f"{x:.1f} N"; ratio = lambda a: f"{a['leg3'] / a['knee1']:.2f}"; L = ["# How far two findings reach", "", f"Made by `demo/limits.py`, {d['made_utc']}. **Simulation only, short model, one nominal unit.**", "",
        "## Slips of other sizes", "", f"The knee motor's angle sensor slips in mid swing. The program stops the robot when a joint reads more than 0.06 rad from its target. Each run was watched for {d['watched_s']:g} s after the slip.", "",
        "| Slip at the motor | Torque that still points the right way | One knee | Leg | Furthest the knee was off target while driven |", "|---:|---:|---|---|---:|"]
    for x in SLIPS:
        a = {r["robot"]: r for r in d["slips"] if r["slip_rad"] == x}; w = lambda r: f"stopped after {1e3 * r['after_s']:.0f} ms" if r["noticed"] else f"**never noticed**, stays {1e3 * r['settled_off_rad']:.0f} mrad off"
        L.append(f"| {x:g} rad | {100 * math.cos(7 * x):.0f}% | {w(a['knee1'])} | {w(a['leg3'])} | {1e3 * max(r['off_target_rad'] for r in a.values()):.0f} mrad |")
    L += ["", "The motor has 7 pole pairs, so a slip of 0.45 rad is half an electrical turn and reverses the torque: cos(7 x slip). A full electrical turn, 0.90 rad, leaves the torque right and shifts the reading by 0.1 rad, which the guard sees at once.", "",
          "## Why the knee pushes less inside a leg", "", "| Gears | One knee | Knee in a leg | Ratio |", "|---|---:|---:|---:|"] + [f"| {n} | {f(x['knee1'])} | {f(x['leg3'])} | {ratio(x)} |" for n, x in g.items()]
    L += ["", f"With the hip's drive and gear {p['stiff_hip']['times']} times stiffer the leg still pushes only {f(p['stiff_hip']['leg3'])}.", "", "**Against springs worked out by hand**, friction-free gears and a smooth pad:", "", "| | One knee: simulated, by hand | Leg: simulated, by hand |", "|---|---:|---:|"]
    L += [f"| {n} | {x['simulated']['knee1']:.2f} N, {x['by_hand']['knee1']:.2f} N | {x['simulated']['leg3']:.2f} N, {x['by_hand']['leg3']:.2f} N |" for n, x in p["smooth_pad"].items()]
    L += ["", f"Each gear's {1e3 * p['play_rad']:.1f} mrad of play is used up in full. The leg hangs on one side of the gap when the drive takes its zero, and pushes from the other.", "", "**The ratio belongs to one depth of press.** Gears as built:", "", "| Knee target | Past the pad | One knee | Knee in a leg | Ratio | Time at the torque ceiling, knee / leg |", "|---:|---:|---:|---:|---:|---:|"]
    L += [f"| {x['to_rad']:g} rad | {x['past_pad_mm']:.0f} mm | {f(x['knee1']['push_n'])} | {f(x['leg3']['push_n'])} | {x['leg3']['push_n'] / x['knee1']['push_n']:.2f} | {100 * x['knee1']['at_ceiling']:.0f}% / {100 * x['leg3']['at_ceiling']:.0f}% |" for x in p["depth"]]
    return "\n".join(L + ["", "A joint at its ceiling more than 5% of the time is outside the short model's trusted range."]) + "\n"


def main():
    t = time.time(); d = dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.limits", label="our simulation, short model, one nominal unit", made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), watched_s=WATCH_S, slips=slips(), pushes=pushes())
    (HERE / "limits.json").write_text(json.dumps(d, indent=1) + "\n"); (HERE / "limits.md").write_text(report(d)); print(report(d)); print(f"{time.time() - t:.0f} s")


if __name__ == "__main__": sys.exit(main())
