"""Families 6-9 on manip's NEW REDUCED two-finger model, fresh objects (simulation).

Thin wrapper (manip files are read-only to the integrator's freeze engineer):
it calls team/manip/score.run with the variants 'ref' (reference-like finger)
and 'lead_tilt' (the leader: N20 10:1 + 10:1 capstan, MT6701, Phidgets-class
cell, tare, 22 deg tilt, step placement; MANIP.md) on an object/device draw
whose seed is the final commit seed, and writes to this run's output folder
instead of revc/out/affordable/team/manip.

Caveats (MANIP.md): this is a separate reduced model, not the C++ single-finger
bench; it does not model relax=1 / creep or the priced spring/flexure
mechanics, so it scores the leader family of designs, not each final
candidate. manip.model.objects() only knows the optimizer namespaces, so the
draw uses the 'development' namespace with the never-used commit seed (manip
did the same for its 'fresh' checks with --seed 1). Bootstrap resamples cases.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
from ..manip import score as S

VARIANTS = ("ref", "lead_tilt")


def main(seed, n=128, out=None):
    o, res = S.run(list(VARIANTS), n, "development", (6, 7, 8, 9), seed=int(seed), relax=0.)
    summ = S.retention(res)
    for v in summ:
        summ[v]["ci95"] = S.bootstrap(res, v)
    rec = dict(model="manip reduced two-finger model (NEW, not the C++ bench)", seed=int(seed),
               namespace="development", n=n, variants=list(VARIANTS), retention=summ,
               unconditioned={v: {k: int(res[v][k]["success"].sum()) for k in res[v]} for v in res})
    if out is not None:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "manip.json").write_text(json.dumps(rec, indent=1, default=float))
    print(json.dumps(rec["retention"]["lead_tilt"], default=float))
    return rec


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 128,
         sys.argv[3] if len(sys.argv) > 3 else None)
