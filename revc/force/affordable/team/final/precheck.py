"""Pre-freeze check on DEVELOPMENT and CHOICE devices only (never transfer, never final).

  development 16: every candidate under 'bench' and 'rigid' (plan 'check'),
                  to compare with the investigators' posted numbers.
  choice 24:      P_priced vs P_leader_relax under 'bench' and 'rigid' (plan 'choice'),
                  for the nomination rule in NOMINATION.md.
Writes revc/out/affordable/team/final/precheck/<pop><n>/{rows.csv,report.json}.

Run: revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.final.precheck [dev|choice] [workers]
"""
from __future__ import annotations
import json, sys, time
from ... import jobs as J
from . import evaluate as E, bench as B


def go(pop, n, kind, workers):
    out = B.OUT / "precheck" / f"{pop}{n}"
    t0 = time.time()
    rows, rep = E.evaluate(J.POP[pop], n, E.plan(kind, None), workers, out)
    dt = time.time() - t0
    (out / "report.json").write_text(json.dumps(dict(pop=pop, devices=n, seconds=round(dt),
        builds={s: B.build_hash(s) for s in B.SNAPSHOTS}, results=rep), indent=1, default=float))
    for r in rep:
        print(f"{pop}{n} {r['design']:15s} {r['condition']:6s} mean={r['mean']:.3f} "
              f"ci=[{r['ci95'][0]:.3f},{r['ci95'][1]:.3f}] exc={r['exceptions']} trips={r['trips']} "
              f"newpeak={r['new_peak_hazards']} | " +
              " ".join(f"F{k}:{v['alt_successes']}/{v['ref_successes']}k{v['ref_successes'] - v['losses']}"
                       for k, v in r["families"].items()), flush=True)
    print(f"{pop}{n}: {dt:.0f} s", flush=True)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "dev"
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    if which == "dev":
        go("development", 16, "check", w)
    elif which == "choice":
        go("choice", 24, "choice", w)
