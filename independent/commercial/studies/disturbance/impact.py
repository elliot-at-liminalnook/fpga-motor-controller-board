#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""How hard is the hit, and what can any detector still change?  Our simulation.

Body data: ISO/TS 15066 table as reprinted in arXiv 2311.13814 Table 1 (spring, mass, force limit).
Transient limit = twice the quasi-static one: 280 N for the hand is printed in arXiv 2203.02706 Table II;
using the factor of two for other regions is unverified here. No compliance is claimed.
"""
import ctypes, json
import numpy as np
import sim

BODY = {"hand": (75e3, .6, 140, 280), "chest": (25e3, 40, 140, 280), "lower_leg": (60e3, 75, 130, 260), "skull": (150e3, 4.4, 130, None)}
PAIR = {"finger_spur": ("hand", (.03, .06)), "arm_planetary": ("hand", (.25, .5, 1.)), "arm_cable": ("hand", (.25, .5, 1.)), "leg_planetary": ("lower_leg", (.25, .5, 1., 2.))}
COVER = 10e3                                              # N/m, an assumed soft skin in series with the body
DELAY = (0., 25e-6, 250e-6, 1e-3, 3e-3, 10e-3, 30e-3, 100e-3)
REACT = {"off": 1, "hold": 2, "retreat": 3}


def hit(joint, idx, v, body, clamped, react=0, delay=0., family="stribeck", cohort="development", cover=None, torque=1.):
    """Touch happens the first time the link moves at 1.0 to 1.1 times v. The first pass took any speed above v, so rows labelled 0.37 m/s held hits up to 2.3."""
    k, m, *_ = BODY[body]; k = 1 / (1 / k + 1 / cover) if cover else k; b = sim.JOINTS[joint]; p = sim.unit(joint, family, cohort, idx); p.imax *= torque
    h = sim.Hit(body_k=k, body_c=0, body_m=0 if clamped else m, gap=0, t_wall=.5, delay=delay, react=react, retreat=.02 / b["lever"] if "finger" not in joint else .2, min_speed=v / b["lever"], max_speed=1.1 * v / b["lever"])
    _, i = sim.run(p, 60, 500 + idx, hit=h, log=False)
    if i[1] == 0: return None
    return dict(peak=i[0], to_peak=i[2] - i[1], push=i[4], speed=i[5], mass=p.JL / b["lever"]**2, total=(p.JL + p.Jr) / b["lever"]**2)


def formula(v, k, mr, mh):
    """Undamped two-body impact: peak force v sqrt(mu k), reached after a quarter cycle."""
    mu = mr if mh is None else 1 / (1 / mr + 1 / mh); return v * np.sqrt(mu * k), np.pi / 2 * np.sqrt(mu / k)


def limit_speed(joint, clamped, cover, units=12, torque=1.):
    """Speed at which the simulated peak, motor push included, reaches the listed force. No reaction. Median joint, and first joint of 12."""
    body = PAIR[joint][0]; k, m, qs, tr = BODY[body]; lim = qs if clamped else tr; b = sim.JOINTS[joint]; top = b["vmax"] * b["lever"]; C = []
    k = 1 / (1 / k + 1 / cover) if cover else k; f = formula(1, k, b["J"] / b["lever"]**2, None if clamped else m)[0]
    for v in np.array([.05, .1, .15, .2, .25, .3, .4, .5, .6, .8, 1, 1.3, 1.6, 1.9, 2.4, 3.]):
        if v * 1.1 > top: break
        x = [hit(joint, i, v, body, clamped, family=sim.HELD[i % 3], cohort="confirmation", cover=cover, torque=torque) for i in range(units)]; x = [y for y in x if y]
        if len(x) < 8: break
        p = [y["peak"] for y in x]; C.append((float(np.median([y["speed"] for y in x])), float(np.median(p)), float(max(p)), len(p)))
    c = np.array(C)
    def cross(y): i = np.flatnonzero(y >= lim); return None if not len(i) else float(c[0, 0]) if i[0] == 0 else float(np.interp(lim, y[i[0] - 1:i[0] + 1], c[i[0] - 1:i[0] + 1, 0]))
    return dict(joint=joint, clamped=clamped, cover_n_per_m=cover, torque_limit_share=torque, stall_n=torque * b["N"] * b["kt"] * b["imax"] / b["lever"], limit_n=lim, joint_top_speed=top, highest_speed_tried=C[-1][0], median_reaches=cross(c[:, 1]), first_joint_reaches=cross(c[:, 2]), formula_speed=lim / f, curve=[list(x) for x in C])


def main():
    rows = []; reach = []
    for j, (body, speeds) in PAIR.items():
        lever, kt, N, imax = (sim.JOINTS[j][n] for n in ("lever", "kt", "N", "imax")); k, m, qs, tr = BODY[body]
        for v in speeds:
            for cl in (False, True):
                base = [hit(j, i, v, body, cl) for i in range(6)]; ok = [i for i, x in enumerate(base) if x]
                if not ok: continue
                g = lambda n, rr: float(np.median([x[n] for x in rr])); B = [base[i] for i in ok]; f, tq = formula(1, k, g("total", B), None if cl else m)
                r = dict(joint=j, body=body, clamped=cl, speed=g("speed", B), units=len(ok), no_reaction_peak=g("peak", B), first_peak_ms=1e3 * g("to_peak", B), push_n=g("push", B),
                         formula_peak=f * g("speed", B), formula_ms=1e3 * tq, quasi_static_limit=qs, transient_limit=tr, stall_force=N * kt * imax / lever,
                         reaction={})
                for n, c in REACT.items():
                    r["reaction"][n] = {f"{1e3 * d:g}": [g("peak", q := [hit(j, i, v, body, cl, c, d) for i in ok]), g("push", q)] for d in DELAY}
                rows.append(r); print(j, body, "clamped" if cl else "free", "v %.2f peak %.0f (formula %.0f) at %.1f ms (%.1f) push %.0f" % (r["speed"], r["no_reaction_peak"], r["formula_peak"], r["first_peak_ms"], r["formula_ms"], r["push_n"]),
                      {n: [round(x[0]) for x in d.values()] for n, d in r["reaction"].items()}, [round(x[1], 1) for x in r["reaction"]["off"].values()], flush=True)
    for j in ("arm_planetary", "leg_planetary"):
        for cl in (False, True):
            for c, q in ((None, 1.), (COVER, 1.), (COVER, .6)): reach.append(limit_speed(j, cl, c, torque=q)); print({k: v for k, v in reach[-1].items() if k != "curve"}, flush=True)
    rd = lambda o: {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else [rd(v) for v in o] if isinstance(o, list) else float(f"{o:.5g}") if isinstance(o, float) else o
    (sim.HERE / "impact.json").write_text(json.dumps({"label": "our simulation", "delays_ms": [1e3 * d for d in DELAY], "note": "reaction pairs are [peak N, mean N at 0.3-0.5 s]; medians over 6 development units", "rows": rd(rows), "limit_speed": rd(reach)}, indent=1) + "\n")


if __name__ == "__main__": main()
