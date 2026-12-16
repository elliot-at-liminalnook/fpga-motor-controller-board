"""Timing screens on the embedded bench (simulation, development devices).

  inner_div  current loop every k x 50 us (20, 10, 5 kHz), outer every 4 kHz
  jitter     outer update executed 0..J ticks (50 us each) late, uniformly
  latency    force sample delivered L ticks late (rig latency field)

Usage: python3 -B -m revc.force.affordable.team.embedded.timing [n] [which]
"""
from __future__ import annotations
import json, sys, time
from ..common import devices, cheap, reference, scorecard, retention, save_csv
from .precision import escore
from .elab import OUT as DIR


def variants(which):
    if which in ("all", "inner"):
        # outer counts inner updates: keep 4 kHz force law (outer*inner_div = 5 ticks)
        yield "inner_20k", dict(law=dict(precision=1))
        yield "inner_10k_outer_5k", dict(law=dict(precision=1, inner_div=2, outer=2))
        yield "inner_10k_outer_3.3k", dict(law=dict(precision=1, inner_div=2, outer=3))
        yield "inner_5k_outer_5k", dict(law=dict(precision=1, inner_div=4, outer=1))
    if which in ("all", "jitter"):
        for jt in (1, 2, 4):
            yield f"jitter_{jt * 50}us", dict(law=dict(precision=1, jitter_ticks=jt))
    if which in ("all", "skip"):
        for sp in (.01, .05, .2, .5):
            yield f"skip_{int(sp * 100)}pct", dict(law=dict(precision=1, skip_prob=sp))
        for sp in (.05, .2):
            yield f"lean10k_skip_{int(sp * 100)}pct", dict(law=dict(precision=2, inner_div=2, outer=2, force_div=5,
                                                              skip_prob=sp), rig=dict(force_period=20))
    if which in ("all", "slow"):
        for fd in (20, 40):   # force_div is limited to 1..64 in EServo
            yield f"split_force_{4000 // fd}Hz", dict(law=dict(precision=1, force_div=fd))
    if which in ("all", "split"):
        for fd in (2, 4, 8, 16):
            yield f"split_force_{4000 // fd}Hz", dict(law=dict(precision=1, force_div=fd))
        yield "split_force_1000Hz_sensor_1kHz", dict(law=dict(precision=1, force_div=4), rig=dict(force_period=20))
        yield "split_force_500Hz_sensor_500Hz", dict(law=dict(precision=1, force_div=8), rig=dict(force_period=40))
    if which in ("all", "latency"):
        for lt in (2, 5, 10, 20):
            yield f"force_latency_{lt * 50}us", dict(rig=dict(latency=lt))


def main(n=8, which="all"):
    cases = devices("development", n)
    ref, _ = scorecard(reference, cases)
    summary, rows = {}, []
    for name, mod in variants(which):
        def mk(c, mod=mod):
            q = cheap(c, "gm28")
            return q.modify(law=mod.get("law"), rig=mod.get("rig"))
        t = time.time()
        alt, r = escore(mk, cases)
        fam, mean = retention(ref, alt)
        summary[name] = dict(mean_retention=mean,
                             successes={k: x["alt_successes"] for k, x in fam.items()},
                             ref_successes={k: x["ref_successes"] for k, x in fam.items()},
                             seconds=round(time.time() - t, 1))
        print(name, json.dumps(summary[name]), flush=True)
        rows += [dict(variant=name, **x) for x in r]
    save_csv(DIR / f"timing_{which}_n{n}.csv", rows)
    (DIR / f"timing_{which}_n{n}.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8, sys.argv[2] if len(sys.argv) > 2 else "all")
