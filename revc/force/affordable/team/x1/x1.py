"""X1 sensitivity: V2_priced with the Phidgets 3132 hysteresis read as a HALF-width.

ROUND2-REVIEW.md finding X1: the frozen CELL models the listed "hysteresis 390 mg"
as a total width (half-width memory 1.95 mN). If 390 mg is a half-width, memory is
390e-6 kg * 9.80665 = 3.825 mN (the reviewer's value). This script re-scores the
frozen V2_priced with only that one rig field changed, on the SAME 256 devices of
the v2 final (seed from freeze 93d2ec0), and compares it, paired, with the stored
V2_priced and reference rows in team/final2/evidence/rows.csv.gz.

This is a post-hoc sensitivity on a spent population, not a selection: no design
choice follows from it, and the v2 verdict is not replaced. Simulation only.
Run (heavy lane, ~2 min serial):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.x1.x1
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.x1.x1 all wear135
(wear135: the reference rows are the bench rows aliased, v1 convention, as stored.)
"""
from __future__ import annotations
import csv, gzip, json, sys, time
from pathlib import Path
from ... import jobs as J
from ..final import candidates as K1, evaluate as E1
from ..final2 import candidates as C, evaluate as E2

HERE = Path(__file__).resolve().parent
EVID = HERE.parent / "final2" / "evidence" / "rows.csv.gz"
OUT = E2.OUT / "x1"
G = 9.80665
LISTED_KG = 390e-6                     # Phidgets 3132 web page, "hysteresis 390 mg" (via CELL comment)
HALF_WIDTH_N = LISTED_KG * G           # 3.825 mN if the listing is a half-width
SEED = 211201216                       # report.json of the v2 final


def n20_drive_h2(case):
    """v1 leader drive with only the cell's hysteresis memory doubled-reading."""
    return C.n20_drive(case).modify(rig=dict(memory=HALF_WIDTH_N))


def V2_priced_h2(case, condition="bench"):
    return C.calibrated(case, condition, n20_drive_h2, True)


def stored_rows():
    rows = []
    with gzip.open(EVID, "rt") as f:
        for r in csv.DictReader(f):
            r["device"], r["family"] = int(r["device"]), int(r["family"])
            r["index"], r["success"] = int(r["index"]), int(r["success"])
            # The CSV stores a trip as "1.0", which final/evaluate.table() does not
            # count (it accepts 1, 1., "1", True). Convert, or stored trips vanish.
            r["trip"] = 1 if r["trip"] not in ("", "0", "0.0", "False") else ""
            rows.append(r)
    return rows


def main(limit=None, condition="bench"):
    rows = [r for r in stored_rows() if r["condition"] == condition
            and r["design"] in ("reference", "V2_priced")]
    pos = sorted({(r["device"], r["index"]) for r in rows if r["design"] == "V2_priced"})
    if limit:
        pos = pos[:limit]
        rows = [r for r in rows if r["device"] < limit]
    n = len(pos); t0 = time.time()
    for p, i in pos:
        case = J.sample(SEED, i)
        try:
            q, eng = V2_priced_h2(case, condition); err = ""
        except Exception as e:
            q = eng = None; err = "build: " + repr(e)[:110]
        for k in E1.FAMILIES:
            r, e2 = {}, err
            if not e2:
                try:
                    r = E1._result(q, k, eng)
                except Exception as e:
                    e2 = repr(e)[:120]
            rows.append(dict(design="V2_priced_h2", condition=condition, device=p, index=i, family=k,
                             success=int(r.get("success", 0)) if not e2 else 0, exception=e2,
                             trip=r.get("trip", ""), peak_N=r.get("peak_N", "")))
        if p % 32 == 31:
            print(f"{p + 1}/{n} devices {time.time() - t0:.0f} s", flush=True)
    rep = {d: E1.compare(rows, d, condition, n) for d in ("V2_priced", "V2_priced_h2")}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / (f"report_{n}.json" if condition == "bench" else f"report_{n}_{condition}.json")).write_text(json.dumps(dict(seed=SEED, devices=n, condition=condition, memory_N=HALF_WIDTH_N,
                                                         seconds=round(time.time() - t0), results=rep), indent=1))
    for d, r in rep.items():
        print(E2.line(r), flush=True)
    return rep


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "all" else None,
         sys.argv[2] if len(sys.argv) > 2 else "bench")
