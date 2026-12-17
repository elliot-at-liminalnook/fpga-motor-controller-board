"""Summarize family 7b (slip that needs recovery) from saved manip2 pickles.

python3 -B -m revc.force.affordable.team.manip2.summarize2 dev128_s4_f7b transfer160
"""
import json, pickle, sys
from pathlib import Path
import numpy as np
from .score2 import OUT


def load(tag):
    return {p.stem: pickle.loads(p.read_bytes()) for p in sorted((OUT / tag).glob("*.pkl"))}


def f7b(tag, key="7b"):
    res = {v: r[key] for v, r in load(tag).items() if key in r}
    out = {}
    for v, r in res.items():
        succ = r["success"]; feas = r["feasible"]
        slipped = np.isfinite(r["onset_s"])
        lat = r["latency_ms"][slipped & np.isfinite(r["latency_ms"])]
        row = dict(cases=len(succ), success=int(succ.sum()), feasible=int(feas.sum()),
                   success_of_feasible=int((succ & feas).sum()),
                   success_manip_convention=int(r["success_manip_conv"].sum()),
                   slipped=int(slipped.sum()), detected=int((r["detected"] & slipped).sum()),
                   false_alarms=int(r["false_alarm"].sum()),
                   latency_ms_median=float(np.median(lat)) if len(lat) else None,
                   latency_ms_p95=float(np.percentile(lat, 95)) if len(lat) else None,
                   slide_mm_median=float(np.median(r["slide_mm"])),
                   slide_le2mm=int((r["slide_mm"] <= 2).sum()),
                   peak_over_7p5=int((r["peak_N"] > 7.5).sum()),
                   squeeze_at_event_median=float(np.median(r["N_event"])))
        for ref in ("ref", "ref_fixed"):
            if ref in res:
                R = res[ref]["success"]
                row[f"retained_vs_{ref}"] = float((R & succ).sum() / max(R.sum(), 1))
                row[f"gains_vs_{ref}"] = int((succ & ~R).sum())
        out[v] = row
    (OUT / tag / f"f{key}_summary.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        print("==", tag)
        for key in ("7b", "7c"):
            for v, row in f7b(tag, key).items():
                print(key, f"{v:16s}", " ".join(f"{k}={(round(x, 3) if isinstance(x, float) else x)}" for k, x in row.items()))
