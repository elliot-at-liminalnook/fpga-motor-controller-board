"""Lean schedule + supervisor on the N20 10:1 + 10:1 capstan drive with
dither 3 N (motors' model, read-only import; adversary's best candidate as of
17:10), rigid gear stick. Simulation, development devices.
Usage: python3 -B -m revc.force.affordable.team.embedded.n20 [n]
"""
import json, sys
from ..common import devices, reference, scorecard, retention, OUT
from ..motors import drives as D, candidates as MC
from .precision import escore
from .lean import LEAN10K, LEAN, guard_for


def base(c):
    q = D.make(c, "n20_10x10", after=MC.dith(c, "n20_10x10", 3.))
    return q.modify(world=dict(pre=0., hard_share=0.))


def main(n=16):
    cases = devices("development", n)
    ref, _ = scorecard(reference, cases)
    out = {}
    arms = {"native": lambda c: base(c)}
    for name, cfg in (("lean10k", LEAN10K), ("lean5k", LEAN)):
        def mk(c, cfg=cfg):
            q = base(c).modify(law=cfg["law"], rig=cfg["rig"])
            return q.modify(law=guard_for(q.law))
        arms[name] = mk
    for name, mk in arms.items():
        alt, _ = escore(mk, cases)
        fam, mean = retention(ref, alt)
        out[name] = dict(mean_retention=mean, successes={k: v["alt_successes"] for k, v in fam.items()},
                         ref_successes={k: v["ref_successes"] for k, v in fam.items()})
        print(name, json.dumps(out[name]), flush=True)
    q = base(cases[0])
    out["guard_thresholds"] = guard_for(q.law)
    out["newton_A"] = q.law["newton_A"]
    print(out["guard_thresholds"], q.law["newton_A"])
    (OUT / "embedded" / f"n20_development_n{n}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 16)
