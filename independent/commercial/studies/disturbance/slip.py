#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Can the finger motor notice an object starting to slide? Bounds, not a slip simulation.

When sliding starts, rubbing friction drops from mu_s N to mu_k N. The finger joint feels only the
part of that change that turns the joint: change x offset, where offset is how far the rubbing force
passes from the joint axis. Rubbing along the axis gives zero. mu values, grips and offsets are estimates.
"""
import json
import sim

MU_S, MU_K, G = .6, .45, 9.81
OFFSET = {"sideways, along the joint axis": 0., "along the finger, 10 mm pad depth": .010, "best case, full 35 mm lever": .035}


def torque(grip, offset): return (MU_S - MU_K) * grip * offset


def fall(t):
    """Distance slid t seconds after grip is lost just at the static limit: the object keeps mu_k/mu_s of its support."""
    return .5 * G * (1 - MU_K / MU_S) * t * t


def main():
    o = {"label": "estimate", "mu": [MU_S, MU_K], "torque_change_nm": {n: {f"{g} N": float(f"{torque(g, x):.3g}") for g in (.5, 1, 3, 10)} for n, x in OFFSET.items()},
         "slid_mm": {f"{1e3 * t:g} ms": float(f"{1e3 * fall(t):.3g}") for t in (.005, .01, .03, .1, .2)}}
    try:
        r = json.loads((sim.HERE / "result.json").read_text())["joints"]
        o["needed_nm_100ms"] = {j: {n: {g: r[j]["detectors"][g][f"a90_{n}_100ms_nm"] for g in ("momentum", "matched", "flexible gear", "learned", "output encoder")} for n in ("moving", "still")} for j in r if j.startswith("finger")}
    except FileNotFoundError: pass
    (sim.HERE / "slip.json").write_text(json.dumps(o, indent=1) + "\n"); print(json.dumps(o))


if __name__ == "__main__": main()
