"""Robustness of mode 4 vs mode 5 (impulse hold) on brushed drives.

Each variant changes ONE plant (world) or sensor (rig) property; the
controller keeps its nominal constants (no recalibration), which is the
"friction changed after calibration" case. Development devices only.

usage: python3 -B -m revc.force.affordable.team.control.robust N START MOTORS FAMILIES TAG [variants]
"""
import sys, time, json
from .. import common
from . import scan, bench

VARIANTS = {
    "nominal": {},
    "dry_x0.5": {"world_scale": {"dry": .5}},
    "dry_x2": {"world_scale": {"dry": 2.}},
    "perload_x0.5": {"world_scale": {"per_load": .5}},
    "perload_x1.5": {"world_scale": {"per_load": 1.5}},
    "sliding_0.6": {"world": {"sliding": .6}},
    "sliding_0.95": {"world": {"sliding": .95}},
    "stribeck_x0.3": {"world_scale": {"stribeck": .3}},
    "stribeck_x3": {"world_scale": {"stribeck": 3.}},
    "refine_x2": {"world_scale": {"refine": 2.}},
    "noise_x3": {"rig": {"force_rms": .00312}},
    "rate_400Hz": {"rig": {"force_period": 50}},
    "latency_5ms": {"rig": {"latency": 100}},
}


def make_factory(motor, mode, var, law_extra):
    def make(c):
        q = bench.wrap(common.cheap(c, motor))
        w = dict(var.get("world", {}))
        for k, s in var.get("world_scale", {}).items():
            base = q.world.get(k, c.world.get(k))
            if base is None:
                from .... import finger as f
                base = f.WORLD[k]
            w[k] = base * s
        law = dict(mode=mode) | (law_extra if mode >= 5 else {})
        return q.modify(world=w, rig=var.get("rig", {}), law=law)
    return make


if __name__ == "__main__":
    n, start = int(sys.argv[1]), int(sys.argv[2])
    motors = sys.argv[3].split(","); fams = tuple(int(x) for x in sys.argv[4].split(","))
    tag = sys.argv[5]
    names = sys.argv[6].split(",") if len(sys.argv) > 6 else list(VARIANTS)
    law_extra = json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}
    modes = (4, 5)
    cases = common.devices("development", n, start)
    rows = []
    t0 = time.time()
    for name in names:
        for m in motors:
            for mode in modes:
                r = scan.card(make_factory(m, mode, VARIANTS[name], law_extra), cases, families=fams,
                              label=f"{name}:{m}:mode{mode}")
                for x in r:
                    x.update(variant=name, motor=m, mode=mode)
                rows += r
                print(name, m, mode, scan.summary(r), "pass", [x["device"] for x in r if x["success"]],
                      f"{time.time()-t0:.0f}s", flush=True)
    common.save_csv(bench.OUT / f"{tag}.csv", rows)
