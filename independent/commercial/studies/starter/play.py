"""Ten short exercises for a first weekend, in simulation. SPDX-License-Identifier: MIT. OUR SIMULATION; `finger` also runs the maker's control code.

    independent/commercial/studies/starter/try                       the list
    independent/commercial/studies/starter/try friction              one exercise, as built
    independent/commercial/studies/starter/try friction --times 3    the same with one thing changed, beside the original
    independent/commercial/studies/starter/try all --save            every exercise with its change; replaces charts/ and results.json, which docs/independent-commercial/topics/STARTER.md quotes

Each exercise prints what to look at, a sum worked out by hand beside the simulated number, and the name of its chart.
Charts and numbers go to independent/commercial/build/starter, which Git ignores. Nothing here edits the environment it uses."""
import argparse, copy, functools, json, math, sys, time
from pathlib import Path
import numpy as np
from ...openstack import balance, robot, twin
from ...openstack.demo import limits, scene
from ...openstack.interface import load, run
from . import pictures as P
HERE = Path(__file__).resolve().parent; OUT = HERE.parents[1] / "build/starter"; DEMO = scene.HERE; ROBOTS = DEMO / "robots"
KNEE = "left_knee"; TRUE, SEEN = f"truth/{KNEE}/", f"seen/{KNEE}/"; G = 9.81; MRAD = 1e3
SMOOTH = dict(fric_fixed_nm=0., fric_load=0.)


# ---------------------------------------------------------------- the joint, by hand
def parts():
    """The numbers of the one-knee robot, from its own files."""
    j = load.robot(ROBOTS / "knee1")[0]; r = robot.open(ROBOTS / "knee1/robot.urdf"); z = np.zeros(1); at = lambda q, a=0.: float(r.inverse(np.array([q]), z, np.array([a]))[0]); g = j["gear"]; n = g["ratio"]
    return dict(n=n, pairs=j["motor"]["pole_pairs"], gear_k=g["k_nm_rad"], play=g["backlash_rad"], f0=g["fric_fixed_nm"], f1=g["fric_load"], shin_j=at(0., 1.) - at(0.), rotor_j=j["motor"]["rotor_j"] * n * n, r_ohm=j["motor"]["r_ohm"] + j["motor"]["path_ohm"], weight=at,
                drive_k=j["conf"]["servo.pid_position.kp"] / (2 * math.pi) * n * n, drive_d=j["conf"]["servo.pid_position.kd"] / (2 * math.pi) * n * n)


def knee(args, fault=(), gear=None, supply=None, lasts=1.6, script=None):
    """One run of the one-knee robot. args go to the test program; gear and supply replace numbers of the joint."""
    js = load.robot(ROBOTS / "knee1"); s = load.scenario(HERE / "hold.toml")
    for j in js: j["gear"] |= gear or {}; j["bus_supply"] |= supply or {}
    if script: s["script"] = str(script)
    r, tr = run.execute(s, parts="openstack", out=False, joints=js, extra=dict(args=args, fault=list(fault), duration_s=lasts))
    if r["status"] != "finished": raise RuntimeError(f"the run stopped early: {r['why']}")
    return tr


def shove(newton, start, stop): return dict(t=start, until=stop, target="left_foot", type="push", force_n=[newton, 0., 0.])
def mean(tr, name, a, b): t = tr["t"]; return float(tr[name][(t > a) & (t < b)].mean())
MOVE = DEMO / "scripts/move.py"


# ---------------------------------------------------------------- 1
def friction(times=1.):
    """The knee swings up slowly and back. Friction in the gear takes part of the motor's torque."""
    p = parts(); up, down = (1.0, 1.6), (3.0, 3.6)
    def one(x):
        tr = knee(dict(guard_rad=.5, moves={KNEE: [[.3, 2., .8], [2.3, 2., 0.]]}), gear={k: p[k2] * x for k, k2 in (("fric_fixed_nm", "f0"), ("fric_load", "f1"))}, lasts=4.5, script=MOVE); motor, shin = p["n"] * tr[TRUE + "motor_nm"], tr[TRUE + "gear_nm"]
        lost = {k: mean(tr, TRUE + "motor_nm", *w) * p["n"] - mean(tr, TRUE + "gear_nm", *w) for k, w in (("up", up), ("down", down))}
        t = tr["t"]; hand = {k: s * x * (p["f0"] + p["f1"] * float(np.abs(shin[(t > w[0]) & (t < w[1])]).mean())) for k, w, s in (("up", up, 1), ("down", down, -1))}
        return dict(motor_up_nm=mean(tr, TRUE + "motor_nm", *up) * p["n"], shin_up_nm=mean(tr, TRUE + "gear_nm", *up), motor_down_nm=mean(tr, TRUE + "motor_nm", *down) * p["n"], shin_down_nm=mean(tr, TRUE + "gear_nm", *down), lost_up_nm=lost["up"], lost_down_nm=lost["down"], hand_up_nm=hand["up"], hand_down_nm=hand["down"]), (t, motor, shin)
    return one


def draw_friction(ax, runs):
    for a, (name, (_, (t, m, s))) in zip(ax, runs.items()):
        k = np.ones(20) / 20; a.plot(t, np.convolve(m, k, "same"), color=P.BLUE, label="the motor makes (times 9)"); a.plot(t, s, color=P.ORANGE, label="the shin gets"); a.set_ylim(-2, 4.2); P.label(a, "seconds", "torque, N·m", f"friction {name}"); a.axvline(2.3, color=P.SOFT, lw=1); P.note(a, 2.3, 3.9, "going up", -60, -4); P.note(a, 2.3, 3.9, "coming down", 8, -4)


def say_friction(d): return [f"going up, the motor makes {d['motor_up_nm']:.2f} N·m and the shin gets {d['shin_up_nm']:.2f}", f"coming down, the motor makes {d['motor_down_nm']:.2f} N·m and the shin gets {d['shin_down_nm']:.2f}", f"lost in the gear going up: {d['lost_up_nm']:.2f} N·m. By hand: {d['hand_up_nm']:.2f}"]


# ---------------------------------------------------------------- 2
def spring(share=1.):
    """A drive that holds a position is a spring. An 8 N push on the foot shows how stiff."""
    p = parts()
    def one(x):
        tr = knee(dict(at_rad=.5, share=x), [shove(8., .8, 1.8)], SMOOTH, lasts=2.); q = TRUE + "q_rad"; torque = -(mean(tr, TRUE + "gear_nm", .7, .8) - mean(tr, TRUE + "gear_nm", 1.6, 1.8)); k = p["drive_k"] * x
        return dict(torque_nm=abs(torque), moved_mrad=MRAD * abs(mean(tr, q, 1.6, 1.8) - mean(tr, q, .7, .8)), hand_mrad=MRAD * abs(torque) * (1 / k + 1 / p["gear_k"]), drive_k=k, gear_k=p["gear_k"]), (tr["t"], MRAD * (tr[q] - mean(tr, q, .7, .8)))
    return one


def draw_spring(ax, runs):
    for (name, (d, (t, y))), c in zip(runs.items(), (P.BLUE, P.ORANGE)): m = t > .6; ax[0].plot(t[m], y[m], color=c, label=f"stiffness {name}"); P.note(ax[0], 1.5, -d["moved_mrad"], f"moved {d['moved_mrad']:.1f} mrad", 0, 8)
    P.label(ax[0], "seconds", "shin moved by, mrad", "someone pushes the foot with 8 N from 0.8 s to 1.8 s")


def say_spring(d): return [f"the push puts {d['torque_nm']:.2f} N·m on the knee", f"the shin moves {d['moved_mrad']:.1f} mrad. By hand: {d['hand_mrad']:.1f}", f"two springs in a row: the drive {d['drive_k']:.0f} N·m/rad, the gear {d['gear_k']:.0f}"]


# ---------------------------------------------------------------- 3
def play(times=1.):
    """The motor holds still. We push the foot one way, then the other. The motor's own sensor misses most of the movement."""
    p = parts()
    def one(x):
        tr = knee(dict(at_rad=0.), [shove(5., .6, 1.2), shove(-5., 1.2, 1.8)], dict(backlash_rad=p["play"] * x), lasts=1.9); a, b = (1., 1.2), (1.6, 1.8); joint, motor = (abs(mean(tr, k, *a) - mean(tr, k, *b)) * MRAD / n for k, n in ((TRUE + "q_rad", 1), (TRUE + "rotor_rad", p["n"]))); twist = abs(mean(tr, TRUE + "gear_nm", *a) - mean(tr, TRUE + "gear_nm", *b)) / p["gear_k"]
        return dict(play_mrad=MRAD * p["play"] * x, joint_mrad=joint, motor_mrad=motor, unseen_mrad=joint - motor, hand_mrad=MRAD * (p["play"] * x + twist)), (tr["t"], MRAD * tr[TRUE + "q_rad"], MRAD * tr[TRUE + "rotor_rad"] / p["n"])
    return one


def draw_play(ax, runs):
    top = max(np.abs(y[t > .5]).max() for _, (t, y, _) in runs.values()) * 1.15
    for a, (name, (_, (t, y, m))) in zip(ax, runs.items()): k = t > .5; a.plot(t[k], y[k], color=P.ORANGE, label="the shin really moves"); a.plot(t[k], m[k], color=P.BLUE, label="the motor's sensor sees"); a.set_ylim(-top, top); P.label(a, "seconds", "angle, mrad", f"play {name}: 5 N one way until 1.2 s, then the other way")


def say_play(d): return [f"the shin moves {d['joint_mrad']:.1f} mrad from side to side", f"the motor's sensor sees {d['motor_mrad']:.1f} mrad of it", f"unseen: {d['unseen_mrad']:.1f} mrad. By hand, play plus twist of the gear: {d['hand_mrad']:.1f}"]


# ---------------------------------------------------------------- 4
LATE = dict(k=30., d=.4)      # N.m/rad and N.m.s/rad, held by the program
def patience(k, d, j):
    """How late a spring with damping may act on a weight j before its swings grow: seconds. No friction, one weight, by hand.
    The swing at speed w has gain 1 where  (j w^2)^2 = k^2 + (d w)^2,  and it may lag by atan(d w / k)."""
    b = (d / j)**2 / 2; w = math.sqrt(b + math.sqrt(b * b + (k / j)**2)); return math.atan(d * w / k) / w


def late(late_ms=0):
    """The same soft spring, first inside the drive, then in the computer program with old information."""
    p = parts(); j = p["shin_j"] + p["rotor_j"]
    def one(x, inside=False, gear=None):
        args = dict(at_rad=.5, share=LATE["k"] / p["drive_k"], damping=LATE["d"] / p["drive_d"]) if inside else dict(at_rad=.5, on_robot=True, late=round(x / 2), **LATE)
        tr = knee(args, [shove(8., 1.5, 1.6)], gear, lasts=4.); t, q = tr["t"], MRAD * (tr[TRUE + "q_rad"] - .5); return dict(first_mrad=float(np.ptp(q[(t > 1.5) & (t < 1.9)])), last_mrad=float(np.ptp(q[t > 3.5])), hand_limit_ms=1e3 * patience(j=j, **LATE) - 3.), (t, q)
    one.inside = lambda: one(0, True); one.smooth = lambda x: one(x, gear=SMOOTH); return one


def draw_late(ax, runs):
    for a, (name, (_, (t, q))) in zip(ax, runs.items()): k = t > 1.3; a.plot(t[k], q[k], color=P.BLUE if name.startswith("0") else P.ORANGE); P.label(a, "seconds", "shin away from target, mrad", f"the program's angle is {name} older than it has to be. The foot is pushed at 1.5 s", keys=False)
    top = 1.1 * max(np.abs(q[t > 1.3]).max() for _, (t, q) in runs.values()); [a.set_ylim(-top, top) for a in ax]      # one scale, or the calm case looks as wild as the other


def say_late(d): return [f"first swing after the push: {d['first_mrad']:.0f} mrad from side to side", f"two seconds later: {d['last_mrad']:.0f} mrad", f"by hand, without friction, swings grow when the angle is more than {d['hand_limit_ms']:.0f} ms older than it has to be"]


# ---------------------------------------------------------------- 5
DEAD = twin.BOARDS["moteus_n1"]["dead_s"] * twin.BOARDS["moteus_n1"]["pwm"]      # share of the supply voltage lost in each wire while both switches wait
def supply(kind="takes", capacitor_uf=470.):
    """The shin swings down fast and the motor brakes it. A braking motor makes electricity."""
    p = parts(); a, b, t0, T = 2., .1, .9, .6; mid = t0 + T / 2
    def one(x):
        kind, uf = x; tr = knee(dict(guard_rad=9., moves={KNEE: [[.05, .8, a], [t0, T, b]]}), [dict(t=mid, target="supply", type="supply_cut")] if kind == "refuses" else [], supply=dict(c_f=uf * 1e-6), script=MOVE); t = tr["t"]; v = tr[TRUE + "bus_v"]; m = t < mid + .25; k = int(np.argmax(np.where(m, v, 0))); c = uf * 1e-6; i0 = int(np.searchsorted(t, mid)); dt = t[1] - t[0]; s = slice(i0, k)
        q, w, iq, tm, tg = (tr[TRUE + n] for n in ("q_rad", "qd_rad_s", "iq_a", "motor_nm", "gear_nm")); moving = .5 * (p["shin_j"] + p["rotor_j"]) * (w[i0]**2 - w[k]**2); fall = float(-np.sum([p["weight"](x) for x in q[s]] * w[s]) * dt); heat = float(np.sum(1.5 * p["r_ohm"] * iq[s]**2) * dt); switch = float(np.sum(3 * 2 / math.pi * np.abs(iq[s]) * DEAD * v[s]) * dt); rub = float(np.sum((p["f0"] + p["f1"] * np.abs(tg[s])) * np.abs(w[s])) * dt); back = .5 * c * (v[k]**2 - 24.**2)
        return dict(highest_v=float(v[m].max()), kept_j=float(back), speed=float(abs(w[i0])), moving_j=float(moving), falling_j=fall, motor_heat_j=heat, switch_heat_j=switch, gear_heat_j=rub, hand_v=math.sqrt(24.**2 + 2 * max(0., moving + fall - heat - switch - rub) / c) if kind == "refuses" else 24., capacitor_uf=uf), (t[t < 1.4], v[t < 1.4], w[t < 1.4], mid)
    return one


def draw_supply(ax, runs):
    for (name, (d, (t, v, w, mid))), c in zip(runs.items(), (P.BLUE, P.ORANGE, P.AQUA)): m = t > .8; ax[0].plot(t[m], v[m], color=c, label=name); d["highest_v"] > 25 and P.note(ax[0], t[int(np.argmax(v))], d["highest_v"], f"{d['highest_v']:.0f} V", -10, 6)
    ax[0].axhline(54, color=P.INK, lw=1, ls="--"); P.note(ax[0], .8, 54, "54 V: the most a moteus n1 may see", 0, -13); ax[0].axvline(mid, color=P.SOFT, lw=1); P.note(ax[0], mid, 10, "braking starts", -76, 0); ax[0].set_ylim(0, 62); P.label(ax[0], "seconds", "supply voltage at the drive, V", keys=False); ax[0].legend(loc="center left")


def say_supply(d):
    out = [f"highest supply voltage: {d['highest_v']:.1f} V, from 24 V"]
    if d["kept_j"] > .05: out += [f"moving and falling shin: {d['moving_j'] + d['falling_j']:.2f} J. Turned to heat: motor {d['motor_heat_j']:.2f}, drive's switches {d['switch_heat_j']:.2f}, gear {d['gear_heat_j']:.2f}", f"pushed back towards the supply, and stuck in the drive's capacitor: {d['kept_j']:.2f} J", f"by hand, what the heat leaves over lifts a {d['capacitor_uf']:.0f} µF capacitor from 24 to {d['hand_v']:.0f} V"]
    return out


# ---------------------------------------------------------------- 6
def press(times=1.):
    """The same command presses the heel on a pad: first the knee alone, then the knee as part of a leg."""
    p = parts()
    def one(x):
        out, tr = {}, {}
        for r in ("knee1", "leg3"):
            js = load.robot(ROBOTS / r)
            for j in js: j["gear"]["backlash_rad"] *= x
            _, a = scene.execute("touch", r, joints=js); tr[r] = a["t"], a["truth/body/push_x_n"]; out[f"{r}_n"] = mean(a, "truth/body/push_x_n", 1., 1.18); out[f"{r}_hand_n"] = limits.by_hand(r, p["play"] * x)
        return out | dict(ratio=out["leg3_n"] / out["knee1_n"]), tr
    return one


def draw_press(ax, runs):
    for a, (name, (d, tr)) in zip(ax, runs.items()):
        for r, c, w in (("knee1", P.BLUE, "knee alone"), ("leg3", P.ORANGE, "knee in a leg")): t, f = tr[r]; m = t > .5; a.plot(t[m], np.convolve(f, np.ones(5) / 5, "same")[m], color=c, label=w); P.note(a, 1.27, d[f"{r}_n"], f"{d[f'{r}_n']:.1f} N", 0, -4)
        a.set_ylim(0, 40); P.label(a, "seconds", "force on the pad, N", f"play {name}. First the hit, then the steady push")


def say_press(d): return [f"steady push of the knee alone: {d['knee1_n']:.1f} N. By hand, without friction: {d['knee1_hand_n']:.1f}", f"the same knee in a leg: {d['leg3_n']:.1f} N. By hand: {d['leg3_hand_n']:.1f}", f"the leg pushes with {100 * d['ratio']:.0f}% of the force"]


# ---------------------------------------------------------------- 7
GUARD = .06; SLIP_T = .45
def slip(slip_rad=.45):
    """In mid swing the knee motor's angle sensor slips on its shaft. The program stops the leg if any joint reads more than 0.06 rad off."""
    n, pairs = parts()["n"], parts()["pairs"]      # by hand: a slip of x at the shaft leaves cos(pairs x) of the push
    def one(x):
        f = [dict(load.scenario(DEMO / "scenarios/slip.toml")["fault"][0], value=x)]; r, tr = scene.execute("slip", "leg3", change=dict(fault=f, duration_s=2.45, end_to_s=2.45)); t = tr["t"]; seen = r["status"] == "aborted"; q, ask, read = tr[TRUE + "q_rad"], tr[SEEN + "ask_rad"], tr[SEEN + "q_rad"]; end = r["ended_s"] if seen else t[-1]; m = (t >= SLIP_T) & (t <= end); off = np.abs(q - ask); told, real = tr[SEEN + "iq_a"], tr[TRUE + "iq_a"]
        w = (t >= SLIP_T + .012) & (t <= end - 2e-3) & (np.abs(told) > 5) & (np.abs(np.gradient(told)) < .5); after = q[t >= end]      # steady moments only: the drive's report is one message older than the truth
        return dict(noticed=seen, after_ms=1e3 * (end - SLIP_T) if seen else None, off_mrad=float(MRAD * off[m].max()), left_off_mrad=None if seen else float(MRAD * off[-200:].mean()), drive_fault=float(np.nanmax(tr[SEEN + "fault"][t > .02])), jump_mrad=MRAD * x / n, guard_mrad=MRAD * GUARD, push_share=float(np.median(real[w] / told[w])) if w.any() else None, hand_share=math.cos(pairs * x), swung_on_mrad=float(MRAD * (after.max() - after[0])) if seen else None, came_to_mrad=float(MRAD * after[-1]) if seen else None), (t, q, ask, read, end)
    return one


def draw_slip(ax, runs):
    for a, (name, (d, (t, q, ask, read, end))) in zip(ax, runs.items()):
        m = (t > .3) & (t < 1.1); a.plot(t[m], ask[m], color=P.SOFT, lw=1.5, ls="--", label="target"); a.plot(t[m], read[m], color=P.BLUE, label="the sensor says"); a.plot(t[m], q[m], color=P.ORANGE, label="the knee really is at"); a.set_ylim(-.05, 1.1); a.axvline(SLIP_T, color=P.SOFT, lw=1); P.note(a, SLIP_T, 0, "slips", -32, 0)
        if d["noticed"]: a.axvline(end, color=P.INK, lw=1); P.note(a, end, 0, "stop order", 6, 0)
        P.label(a, "seconds", "knee angle, rad", f"the sensor slips by {name}", keys=False); a.legend(loc="upper right", ncol=3)


def say_slip(d): return [f"the program gave the stop order {d['after_ms']:.0f} ms after the slip, with the knee {d['off_mrad']:.0f} mrad off. The knee then swung on by {d['swung_on_mrad']:.0f} mrad and dropped to {d['came_to_mrad']:.0f}" if d["noticed"] else f"the program never noticed. The knee stays {d['left_off_mrad']:.0f} mrad from where everyone thinks it is", f"by hand, the reading jumps {d['jump_mrad']:.0f} mrad. The program stops at {d['guard_mrad']:.0f}", f"by hand, the motor keeps {100 * d['hand_share']:.0f}% of the push its drive reports. In the run: " + ("no steady moment to read" if d["push_share"] is None else f"{100 * d['push_share']:.0f}%") + (". Below zero it pushes the wrong way" if d["hand_share"] < 0 else ""), f"faults reported by the drive itself: {'none' if d['drive_fault'] == 0 else d['drive_fault']}"]


# ---------------------------------------------------------------- 8
LOST, NOTICED, GRIP = 6., .05, 7.      # s, s, N.m at the joint. 7 N.m: docs/independent-commercial/topics/BALANCE.md
CREW = (None, ("development", 1), ("development", 2), ("development", 3))      # the robot as drawn, and three with other hidden friction, play, weights and sensor errors
def stand(then="nothing"):
    """A 24-joint robot stands and balances. Its left knee drive loses power and goes limp. What should the rest do?"""
    def one(x):
        ev = [(LOST, "off", KNEE, 0.)] + dict(nothing=[], limp=[(LOST + NOTICED, "off", None, 0.)], brake=[(LOST + NOTICED, "off", None, 0.), (LOST + NOTICED + .02, "brake", None, GRIP / 9)])[x]; rows, fell = [], []
        for u in CREW: s = balance.Stand("balance", 500., u, events=ev); s.trace(40); down = s.run(LOST + 3.); z = s.state(); w = s.rows(); rows.append((w["t"] - LOST, w["cz"])); fell.append(z["t"] - LOST if down else None); last = w; weight = s.mass * G
        first = rows[0]; k = first[0] < 0; drop = float(first[1][k][-1] - first[1][-1]); m = (last["t"] > 5.) & (last["t"] < 6.)
        return dict(robots=len(CREW), fell=sum(f is not None for f in fell), after_s=[None if f is None else round(f, 3) for f in fell], drop_m=drop, free_fall_s=math.sqrt(2 * max(drop, 0.) / G), floor_n=float(last["fz"][m].mean()), weight_n=weight), rows
    return one


def draw_stand(ax, runs):
    for (name, (d, rows)), c in zip(runs.items(), (P.BLUE, P.ORANGE, P.AQUA)):
        for i, (t, z) in enumerate(rows): m = t > -.4; ax[0].plot(t[m], z[m], color=c, lw=1.6, label=f"the rest: {name}. {d['fell']} of {d['robots']} fell" if not i else None)
    ax[0].axvline(0, color=P.SOFT, lw=1); ax[0].set_ylim(.4, .95); P.label(ax[0], "seconds after the left knee goes limp", "height of the robot's weight centre, m", "a line that ends is a robot that fell. Four robots each", keys=False); ax[0].legend(loc="upper right")


def say_stand(d):
    a = [x for x in d["after_s"] if x is not None]; out = [f"{d['fell']} of {d['robots']} robots fell" + (f", {min(a):.2f} to {max(a):.2f} s after the knee went limp" if a else "")]
    if a: out.append(f"the weight centre dropped {100 * d['drop_m']:.0f} cm. By hand, a stone falls that far in {d['free_fall_s']:.2f} s")
    return out + [f"before the fault the floor carried {d['floor_n']:.1f} N. The robot weighs {d['weight_n']:.1f} N"]


# ---------------------------------------------------------------- 9
FINGERS = range(100, 115)      # fifteen development fingers. The settings were searched on others
def finger(ma=3.):
    """A tendon finger with a force sensor presses with 4.5 N and adds and removes one gram-force. The maker's code reads a noisy current."""
    from ..showdown import show
    rows = {json.dumps(r["cell"]): r["law"] for r in json.loads((show.HERE / "settings.json").read_text())["rows"]}
    def one(x):
        code = min((.6, 1., 1.5, 2.1, 4.7), key=lambda c: abs(c * show.APC["moteus"] * 1e3 - x)); noise = dict(slow=x * 1e-3 / show.APC["moteus"]); f = show.FINGERS["tendon"]; out = {}
        for job in ("gram", "hold"): law = rows[json.dumps(["moteus", ["slow", code], .25, "tendon", job])]; out[job] = sum(show.trial("moteus", "tendon", "development", i, job, law, .25, noise)[0] for i in FINGERS)
        law = rows[json.dumps(["moteus", ["slow", code], .25, "tendon", "gram"])]; u = show.unit("tendon", "development", FINGERS[0]); T, S = show.JOBS["gram"]; z = show.sim("moteus", show.params("moteus", u, law, .25, noise, "gram"), T, S[1])
        t, F = z["t"], z["F"]; m = ((t > .55) & (t < .65)) | ((t > .75) & (t < .85)); F0 = np.where(t < .65, F[(t > .55) & (t < .65)].mean(), F[(t > .75) & (t < .85)].mean()); return dict(noise_ma=x, gram_passed=out["gram"], hold_passed=out["hold"], fingers=len(FINGERS), force_wobble_gf=float((F - F0)[m].std() / show.GF), hand_uncorrected_gf=x * 1e-3 * math.sqrt(2 / 3) * f["kt"] * f["N"] / show.ARM / show.GF, settings_for_ma=code * show.APC["moteus"] * 1e3), (t, F / show.GF, [a for a, _ in S[1]], [b / show.GF for _, b in S[1]])
    return one


def perfect_source():
    """The same one-gram steps with a drive that delivers exactly the current asked for. -> fingers that pass"""
    from ..showdown import show
    law = next(r["law"] for r in json.loads((show.HERE / "settings.json").read_text())["rows"] if r["cell"] == ["perfect", None, .25, "tendon", "gram"]); return sum(show.trial("perfect", "tendon", "development", i, "gram", law, .25, {})[0] for i in FINGERS)


def draw_finger(ax, runs):
    lo, hi = zip(*[(y[(t > .3)].min(), y[t > .3].max()) for _, (t, y, _, _) in runs.values()])
    for a, (name, (d, (t, y, st, sf))) in zip(ax, runs.items()): m = t > .3; a.plot(t[m], y[m], color=P.BLUE if d["noise_ma"] == 3 else P.ORANGE, lw=1.2, label="the finger presses"); k = np.interp(t[m], np.array(st) + 1e-9 * np.arange(len(st)), sf); a.plot(t[m], k, color=P.INK, lw=1.4, ls="--", label="asked for"); a.set_ylim(min(lo) - .5, max(hi) + .5); P.label(a, "seconds", "force, grams-force", f"{name} of slow noise. One-gram steps: {d['gram_passed']} of {d['fingers']} fingers pass. Holding 1 N: {d['hold_passed']}")


def say_finger(d): return [f"one-gram steps: {d['gram_passed']} of {d['fingers']} fingers pass", f"holding 1 N steadily: {d['hold_passed']} of {d['fingers']} pass", f"on the finger in the chart the settled force wobbles by {d['force_wobble_gf']:.2f} gram-force. By hand it would be {d['hand_uncorrected_gf']:.1f} if the force sensor corrected nothing"]


# ---------------------------------------------------------------- 10
def c1(slow=2., fast=14.):
    """A made-up recording of a moteus c1's current noise, judged by the program that will judge the real one."""
    from ..firstjoint import fake, noise as N
    def one(x):
        slow, fast = x; codes = fake.make(3, slow=slow, fast=fast, gains=(40,), runs=5, seconds=8.); v = fake.verdict(codes); right, e = fake.truth(slow=slow, fast=fast); g = v["by_gain"][40]; lo, hi = (N.SEEN * y for y in N.LIMITS["mix"])
        from scipy import signal
        y = np.concatenate([(c - c.mean(0)) @ N.CLARKE[0] * N.ma_per_code(40, .002) for c in codes[40]]); f, s = signal.welch(y * math.sqrt(1.5), fake.FS, nperseg=1 << 15)
        return dict(slow_ma=slow, fast_ma=fast, verdict=v["verdict"], right_answer=right, read_low_ma=g["equal_low_ma"][0], read_high_ma=g["equal_high_ma"][0], hand_low_ma=e["SHAKE"], hand_high_ma=e["SHOWDOWN"], fine_below_ma=lo, change_above_ma=hi), (f[1:], np.sqrt(s[1:]))
    return one


def draw_c1(ax, runs):
    for (name, (d, (f, s))), c in zip(runs.items(), (P.BLUE, P.ORANGE)): ax[0].loglog(f, s, color=c, lw=1.4, label=f"{name}: {d['verdict'].lower()}")
    ax[0].set_ylim(.03, 3); ax[0].axvline(300, color=P.SOFT, lw=1); P.note(ax[0], 300, .04, "slow noise, which fingers feel", -165, 0); P.note(ax[0], 300, .04, "fast noise, mostly harmless", 8, 0); P.label(ax[0], "how quickly the noise changes, times a second (Hz)", "noise, mA per root-Hz", "made-up recordings, not a real board")


def say_c1(d): return [f"the program says: {d['verdict']}. The right answer for this recipe: {d['right_answer']}", f"it reads {d['read_low_ma']:.1f} to {d['read_high_ma']:.1f} mA of noise that a finger feels. By hand from the recipe: {d['hand_low_ma']:.1f} to {d['hand_high_ma']:.1f}", f"limits: fine below {d['fine_below_ma']:.1f} mA, change the board above {d['change_above_ma']:.1f} mA"]


# ---------------------------------------------------------------- the list
# name: (title, function, flag -> (type or choices, as built, help), change to try, how a run is named on the chart, chart is one panel per run)
LIST = {
    "friction": ("Friction eats torque", friction, dict(times=(float, 1., "gear friction, times the built one")), dict(times=3.), lambda a: f"times {a['times']:g}", True),
    "spring": ("A drive that holds is a spring", spring, dict(share=(float, 1., "share of the drive's stiffness, 0.1 to 1")), dict(share=.2), lambda a: f"times {a['share']:g}", False),
    "play": ("Gear play hides from the motor", play, dict(times=(float, 1., "gear play, times the built one")), dict(times=3.), lambda a: f"times {a['times']:g}", True),
    "late": ("A late spring shakes", late, dict(late_ms=(int, 0, "extra age of the program's information, ms, even numbers")), dict(late_ms=20), lambda a: f"{a['late_ms']} ms", True),
    "supply": ("Braking makes electricity", supply, dict(kind=(("takes", "refuses"), "takes", "does the supply take returned energy?"), capacitor_uf=(float, 470., "capacitor at the drive, microfarads")), dict(kind="refuses"), lambda a: f"supply {a['kind']} it, {a['capacitor_uf']:.0f} µF", False),
    "press": ("The same knee pushes less in a leg", press, dict(times=(float, 1., "gear play in every joint, times the built one")), dict(times=0.), lambda a: f"times {a['times']:g}", True),
    "slip": ("A slipped sensor", slip, dict(slip_rad=(float, .45, "how far the sensor slips on the motor shaft, rad")), dict(slip_rad=.1), lambda a: f"{a['slip_rad']:g} rad", True),
    "stand": ("One drive dies while standing", stand, dict(then=(("nothing", "limp", "brake"), "nothing", "what every other joint does")), dict(then="brake"), lambda a: a["then"], False),
    "finger": ("Current noise and a gentle finger", finger, dict(ma=(float, 3., "slow current noise per motor wire, mA")), dict(ma=21.), lambda a: f"{a['ma']:g} mA", True),
    "c1": ("Rehearse the first purchase", c1, dict(slow=(float, 2., "slow noise in the made-up recording, mA per motor wire"), fast=(float, 14., "fast noise, mA per motor wire")), dict(slow=15.), lambda a: f"slow {a['slow']:g} mA", False)}
DRAW = {k: globals()[f"draw_{k}"] for k in LIST}; SAY = {k: globals()[f"say_{k}"] for k in LIST}
LABEL = {k: "our simulation" for k in LIST} | dict(finger="maker's control code executed on our simulated finger", c1="our simulation: a made-up recording")


def exercise(name, change=None, folder=OUT, quiet=False):
    """Runs the exercise as built, and once more with the change if there is one. -> numbers. Writes a chart and the numbers into folder."""
    title, make, flags, _, call, panels = LIST[name]; built = {k: v[1] for k, v in flags.items()}; mine = built | (change or {}); one = make(); key = lambda a: next(iter(a.values())) if len(a) == 1 else tuple(a.values()); t0 = time.time(); cases = [built] + ([mine] if mine != built else [])
    if name == "supply" and mine["capacitor_uf"] != 470.: cases.insert(1, built | dict(kind="refuses"))
    runs = {call(a): one(key(a)) for a in dict((call(a), a) for a in cases).values()}
    if name == "late": inside = one.inside()[0]
    words = {call(a): f"{'as built' if a == built else 'changed'}: " + " ".join(f"--{f.replace('_', '-')} {v if isinstance(v, str) else format(v, 'g')}" for f, v in a.items()) for a in cases}
    n = len(runs); f, ax = P.sheet(title, rows=n if panels else 1, high=2.9 if panels and n > 1 else 3.8); DRAW[name](ax, runs); png = Path(folder) / f"{name}{'-changed' if change and mine != built else ''}.png"; P.save(f, png)
    d = dict(exercise=name, label=LABEL[name], change={k: v for k, v in mine.items() if v != built[k]}, runs={k: v[0] for k, v in runs.items()}) | (dict(inside_the_drive=inside) if name == "late" else {}); png.with_suffix(".json").write_text(json.dumps(d, indent=1) + "\n")
    if not quiet:
        print(f"{title}   [{LABEL[name]}]\n  {make.__doc__}")
        for k, (v, _) in runs.items(): print(f"\n  {words[k]}"); [print("    " + s) for s in SAY[name](v)]
        if name == "late": print(f"\n  the same spring inside the drive\n    first swing {inside['first_mrad']:.0f} mrad, two seconds later {inside['last_mrad']:.0f} mrad")
        print(f"\n  chart: {png}\n  took {time.time() - t0:.0f} s")
        if n == 1: print(f"  now change one thing: independent/commercial/studies/starter/try {name} " + " ".join(f"--{k.replace('_', '-')} {v:g}" if not isinstance(v, str) else f"--{k} {v}" for k, v in LIST[name][3].items()))
    return d


def catalogue():
    print("Ten exercises. Run one:  independent/commercial/studies/starter/try friction\n")
    for i, (k, v) in enumerate(LIST.items(), 1): print(f"  {i:>2}  {k:<9} {v[0]:<36} change: " + ", ".join(f"--{f.replace('_', '-')}" for f in v[2]))


def main(a=None):
    p = argparse.ArgumentParser(prog="try", description="Ten short exercises in simulation. Without a name: the list."); sub = p.add_subparsers(dest="name", metavar="exercise"); every = sub.add_parser("all", help="every exercise with its change"); every.add_argument("--save", action="store_true", help="replace the tracked charts and results.json"); every.add_argument("--out", type=Path, default=OUT)
    for k, (title, _, flags, *_) in LIST.items():
        s = sub.add_parser(k, help=title); s.add_argument("--out", type=Path, default=OUT, help="folder for the chart")
        for f, (kind, built, text) in flags.items(): s.add_argument(f"--{f.replace('_', '-')}", default=built, help=f"{text} (as built: {built})", **(dict(choices=kind) if isinstance(kind, tuple) else dict(type=kind)))
    a = p.parse_args(a)
    if not a.name: return catalogue()
    if a.name != "all":
        c = {f: getattr(a, f) for f in LIST[a.name][2]}; bad = wrong(a.name, c)
        if bad: p.error(bad)
        exercise(a.name, c, a.out); return
    to = HERE / "charts" if a.save else a.out; to.mkdir(parents=True, exist_ok=True); d = {}
    for k, v in LIST.items(): d[k] = exercise(k, v[3], to, True); (to / f"{k}-changed.json").unlink(); print("done:", k)
    d["supply, bigger capacitor"] = exercise("supply", dict(kind="refuses", capacitor_uf=4700.), OUT, True); d["stand, all limp"] = exercise("stand", dict(then="limp"), OUT, True); d["c1, in between"] = exercise("c1", dict(slow=7.), OUT, True)
    d["slip, the middle size"] = exercise("slip", dict(slip_rad=.2), OUT, True); smooth = late().smooth; d["late, no friction"] = {f"{x} ms": smooth(x)[0] for x in (0, 8, 14)}; d["late, with friction"] = {f"{x} ms": late()(x)[0] for x in (8, 12, 16)}; d["finger, perfect current source"] = dict(gram_passed=perfect_source(), fingers=len(FINGERS))
    if a.save: (HERE / "results.json").write_text(json.dumps(dict(command="independent/commercial/studies/starter/try all --save", label="our simulation; exercise finger executes the maker's control code", made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), exercises=d), indent=1) + "\n")
    print("written:", to)


def wrong(name, c):
    """A number that would give nonsense is refused in words, not shown as a strange chart."""
    lim = dict(friction=dict(times=(0, 5)), spring=dict(share=(.1, 1)), play=dict(times=(0, 5)), late=dict(late_ms=(0, 40)), supply=dict(capacitor_uf=(100, 1e5)), press=dict(times=(0, 1.5)), slip=dict(slip_rad=(-1, 1)), stand={}, finger=dict(ma=(0, 47)), c1=dict(slow=(0, 40), fast=(0, 60)))[name]
    for k, (lo, hi) in lim.items():
        if not lo <= c[k] <= hi: return f"--{k.replace('_', '-')} has to be between {lo:g} and {hi:g} here"
    if name == "late" and c["late_ms"] % 2: return "--late-ms has to be even: the program runs every 2 ms"


if __name__ == "__main__": sys.exit(main())
