"""Shared experimental interface for the parallel investigation.

Read-only use of the frozen bench (jobs.py, lab.py, prototype.py, sim/).
Never edit those; ask the integrator. Families implemented in the C++
single-finger bench today: 1 Touch, 2 Fragile, 3 One gram, 4 Hold,
5 Squeeze, 10 Track. Families 6-9 (Lift, Slip, Obstruction, Let go) are
NOT implemented in this bench; see team/manip for the integrated attempt.

Populations (whole devices; never split frames):
  train, tune, development  -> optimizers may use freely
  transfer                  -> adversarial/verification agent only
  choice                    -> candidate selection only (integrator)
  final                     -> NOT allocated yet; created after freezing
"""
from __future__ import annotations
import csv, json, time
from pathlib import Path
import numpy as np
from .. import jobs as j, lab, prototype as p
from ..approach import result

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "revc/out/affordable/team"
BULLETIN = ROOT / "docs/rev-c/force/affordable/team/BULLETIN.md"
FAMILIES = (1, 2, 3, 4, 5, 10)
MOTORS = ("micro", "hpcb", "dc25", "gm28", "roller")  # see motors.drives()
OPTIMIZER_POPS = ("train", "tune", "development")


def devices(pop="development", n=8, start=0):
    """Return n sampled reference devices (Case) from a named population."""
    return [j.sample(j.POP[pop], i) for i in range(start, start + n)]


def reference(case):
    """The $805.02 reference hinge in this bench (legacy rig)."""
    return lab.reference(case)


def cheap(case, motor="gm28", dither=False):
    """Previous agent's best affordable controller (mode 4, staged approach)."""
    q = p.configuration(case, motor)
    return p.respond(q, oscillate=dither, angle=.30)


def family(profile, k):
    """Run one family on one profile. Returns the graded dict (success key)."""
    return result(profile, k)


def scorecard(make, cases, families=FAMILIES):
    """make(case)->Profile. Returns {family: [success per case]} and rows."""
    out = {k: [] for k in families}
    rows = []
    for c in cases:
        q = make(c)
        for k in families:
            try:
                d = result(q, k)
                s = int(d["success"])
            except Exception as e:  # invalid parameter set counts as failure
                d, s = {"error": str(e)[:120]}, 0
            out[k].append(s)
            rows.append(dict(device=c.index, material=c.material, family=k, success=s,
                             peak_N=d.get("peak_N", ""), trip=d.get("trip", "")))
    return out, rows


def retention(ref, alt):
    """Protocol retention: fraction of reference successes the alt also completes.

    ref, alt: {family: [0/1 per matched case]}. Returns per-family dict and mean.
    Families with fewer than 24 reference successes are flagged unresolved.
    """
    fam = {}
    for k in ref:
        r = np.asarray(ref[k]); a = np.asarray(alt[k])
        n = int(r.sum())
        fam[k] = dict(ref_successes=n, retained=(float((r & a).sum() / n) if n else float("nan")),
                      supported=n >= 24, alt_successes=int(a.sum()), cases=len(r))
    vals = [v["retained"] for v in fam.values() if v["ref_successes"]]
    return fam, (float(np.mean(vals)) if vals else float("nan"))


def bootstrap(ref, alt, reps=2000, seed=1):
    """95% interval of mean retention resampling whole devices."""
    rng = np.random.default_rng(seed)
    n = len(next(iter(ref.values())))
    R = {k: np.asarray(v) for k, v in ref.items()}
    A = {k: np.asarray(v) for k, v in alt.items()}
    m = []
    for _ in range(reps):
        ix = rng.integers(0, n, n)
        _, mean = retention({k: R[k][ix] for k in R}, {k: A[k][ix] for k in A})
        m.append(mean)
    return tuple(np.nanpercentile(m, [2.5, 97.5]))


def post(agent, text):
    """Append a dated discovery to the shared bulletin (atomic append)."""
    BULLETIN.parent.mkdir(parents=True, exist_ok=True)
    line = f"- {time.strftime('%H:%M')} **{agent}**: {text.strip()}\n"
    with open(BULLETIN, "a") as f:
        f.write(line)


def save_csv(path, rows):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text(""); return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
