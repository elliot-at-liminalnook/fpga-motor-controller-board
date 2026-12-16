"""'Lean' embedded configuration (simulation): float32 arithmetic, current
loop 5 kHz (inner_div 4), position/velocity loop 5 kHz (outer 1), force
shaping 1 kHz (force_div 5), force sensor 1 kHz (force_period 20), supervisor
on. Scores 8 development devices and counts operations per update.
Usage: python3 -B -m revc.force.affordable.team.embedded.lean [n] [pop]
"""
import json, sys
from ..common import devices, cheap, reference, scorecard, retention, OUT
from .precision import escore
from . import elab

LEAN = dict(law=dict(precision=2, inner_div=4, outer=1, force_div=5, protect=1),
            rig=dict(force_period=20))

# Less aggressive: current loop 10 kHz, position loop 5 kHz, force 1 kHz.
LEAN10K = dict(law=dict(precision=2, inner_div=2, outer=2, force_div=5, protect=1),
               rig=dict(force_period=20))


MOTOR, DITHER = "gm28", False


def guard_for(law, force_limit=6.):
    """Drive-aware supervisor thresholds from declared law constants only.
    The current channel maps to force through newton_A, but on a geared drive
    friction (coulomb + traction F) and dither (dither * newton_A) dominate.
    agree_N: 0.6 N measured fault-free mismatch on gm28 (agree.py) + band + swing.
    implied_limit: 1.5 x force_limit + band + swing."""
    band = law.get("coulomb", 0.) + law.get("traction", 0.) * force_limit
    swing = law.get("dither", 0.) * law["newton_A"]
    return dict(agree_N=max(.9, .6 + band + swing), implied_limit=1.5 * force_limit + band + swing)


def make(c, cfg=LEAN, motor=None):
    q = cheap(c, motor or MOTOR, dither=DITHER).modify(law=cfg["law"], rig=cfg["rig"])
    return q.modify(law=guard_for(q.law)) if cfg["law"].get("protect") else q


def main(n=8, pop="development"):
    cases = devices(pop, n)
    ref, _ = scorecard(reference, cases)
    out = {}
    for name, cfg in (("native_cheap", dict(law={}, rig={})),
                      ("lean_f32", LEAN),
                      ("lean_exact", dict(law=LEAN["law"] | dict(precision=1), rig=LEAN["rig"])),
                      ("lean10k_f32", LEAN10K),
                      ("lean10k_f32_sensor4k", dict(law=LEAN10K["law"], rig={}))):
        alt, _ = escore(lambda c: make(c, cfg), cases)
        fam, mean = retention(ref, alt)
        out[name] = dict(mean_retention=mean, successes={k: v["alt_successes"] for k, v in fam.items()},
                         ref_successes={k: v["ref_successes"] for k, v in fam.items()})
        print(name, json.dumps(out[name]), flush=True)
    cfg = dict(law=LEAN["law"] | dict(precision=1), rig=LEAN["rig"])
    elab.reset()
    y = elab.engine(make(cases[0], cfg), 10)
    cnt = elab.counts()
    out["ops_per_call"] = {ph: {k: v / max(1, cnt[ph]["call"]) for k, v in cnt[ph].items()} for ph in cnt}
    out["calls_per_s"] = {ph: cnt[ph]["call"] / (len(y) / 20000.) for ph in cnt}
    print(json.dumps(out["ops_per_call"]), json.dumps(out["calls_per_s"]))
    tag = "" if MOTOR == "gm28" and not DITHER else f"_{MOTOR}{'_dither' if DITHER else ''}"
    (OUT / "embedded" / f"lean_{pop}_n{n}{tag}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 3:
        MOTOR = sys.argv[3]
    if len(sys.argv) > 4:
        DITHER = sys.argv[4] == "dither"
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8, sys.argv[2] if len(sys.argv) > 2 else "development")
