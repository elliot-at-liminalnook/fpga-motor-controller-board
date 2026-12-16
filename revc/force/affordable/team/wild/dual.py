"""Dual-range force pickup: does a soft, stop-limited low stage remove the
hysteresis cliff found by the sensing investigator (2 mN ok, 5 mN kills Squeeze)?

Same material in both stages: hysteresis fraction h = memory / 5 N full scale;
the low stage (range dual_N) gets dual_memory = h * dual_N. Noise and gain are
the reference bridge's, so only hysteresis differs (a deliberately narrow test).
Light job per variant:
  team/run python3 -B -m revc.force.affordable.team.wild.dual <motor> <memory_N> <dual_N> <pop> <n>
"""
from __future__ import annotations
import sys, json
from ..common import devices, retention, save_csv, OUT
from .trim import micro, wild, score

DEST = OUT / "wild" / "dual"


def make(motor, memory, dual_N, beam_k=0.):
    """beam_k > 0 adds the sensing investigator's LINEAR sensing-spring
    compliance (team/sensing/compliance.beam) at every force: a pessimistic
    stand-in for a soft low stage, which in reality goes stiff at its stop."""
    dither = motor == "micro"
    rig = dict(memory=memory)
    if dual_N:
        rig |= dict(dual_N=dual_N, dual_memory=memory / 5.0 * dual_N)
    if not beam_k:
        return lambda c: micro(c, motor, dither, rig=rig)
    from ..sensing.compliance import beam
    return lambda c: micro(c, motor, dither, rig=rig).modify(world=beam(c, beam_k))


def main(motor, memory, dual_N, pop="development", n=24, beam_k=0.):
    cases = devices(pop, n)
    sc, rows = score(make(motor, memory, dual_N, beam_k), wild, cases)
    tag = f"{motor}_mem{memory:g}_dual{dual_N:g}{f'_beam{beam_k:g}' if beam_k else ''}_{pop}{n}"
    DEST.mkdir(parents=True, exist_ok=True)
    save_csv(DEST / f"{tag}.csv", rows)
    (DEST / f"{tag}.json").write_text(json.dumps(sc))
    ref = {int(k): v for k, v in json.loads((OUT / "wild" / f"trim_{pop}{n}_reference.json").read_text()).items()}
    fam, mean = retention(ref, sc)
    print(tag, round(mean, 3), {k: (v["alt_successes"], round(v["retained"], 2)) for k, v in fam.items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], float(a[1]), float(a[2]), a[3] if len(a) > 3 else "development", int(a[4]) if len(a) > 4 else 24,
         float(a[5]) if len(a) > 5 else 0.)
