"""Protection study (simulation): injected faults with and without the supervisor.

Faults (rig fault field, from fault_at seconds, magnitude fault_size):
  1 learned correction + fault_size A      2 learned correction NaN
  3 force reading frozen (fresh stamps)    4 force reading offset fault_size N
  5 force samples stop (dropout)           6 learned correction +-fault_size A square 200 Hz
  7 encoder frozen                         8 permission withdrawn
  9 permission withdrawn for 50 ms then restored (no manual reset)
Supervisor fields are in team/embedded/sim/law.def (protect=1 enables).

Usage: python3 -B -m revc.force.affordable.team.embedded.protect [n_devices]
"""
from __future__ import annotations
import json, sys
import numpy as np
from ..common import devices, cheap, save_csv
from . import elab
from .elab import OUT as DIR
from ... import jobs as j

SCENARIOS = [
    ("none", 0, 0.),
    ("excess_corr_2A", 1, 2.0), ("excess_corr_-2A", 1, -2.0),
    ("nan_corr", 2, 0.), ("square_corr_1A", 6, 1.0),
    ("force_stuck", 3, 0.), ("force_offset_-0.5N", 4, -.5), ("force_offset_-3N", 4, -3.),
    ("force_offset_+3N", 4, 3.), ("force_dropout", 5, 0.), ("encoder_frozen", 7, 0.),
    ("permission_off", 8, 0.), ("permission_glitch", 9, 0.),
]


def profile(c, fault=0, size=0., at=.9, protect=1, motor="gm28", law=None, rig=None):
    q = cheap(c, motor)
    return q.modify(rig=dict(fault=fault, fault_size=size, fault_at=at) | (rig or {}),
                    law=dict(protect=protect) | (law or {}))


def metrics(q, k, at):
    try:
        y = elab.engine(q, k)
    except Exception as e:
        return dict(error=str(e)[:80], success=0)
    d = j.grade(k, y, q.device.gap)
    t = np.arange(len(y)) / j.HZ
    after = t >= at
    g = np.asarray(y.guard)
    first = np.flatnonzero((g > 0) & after)
    first_any = np.flatnonzero(g > 0)
    inhib = np.flatnonzero((g >= 3) & after)
    out = dict(success=int(d["success"]), trip=d.get("trip", ""),
               peak_after_N=float(np.max(y.actual[after])) if after.any() else 0.,
               peak_N=float(np.max(y.actual)),
               max_learned_A=float(np.nanmax(np.abs(y.learned))) if np.isfinite(y.learned).any() else float("nan"),
               guard_final=int(g[-1]), cause=int(np.max(y.alert)),
               false_alarm=int(len(first_any) > 0 and t[first_any[0]] < at),
               detect_ms=float((t[first[0]] - at) * 1e3) if len(first) else -1.,
               q_after_inhibit_A=float(np.max(np.abs(y.q[inhib[0] + 40:]))) if len(inhib) and inhib[0] + 40 < len(y) else -1.,
               final_N=float(np.mean(y.actual[-200:])))
    return out


AT = {4: .9, 5: .65}   # inside the 1 N hold and the 4 N plateau


def run(n=4, families=(4, 5), law=None, rig=None, tag=""):
    rows = []
    for c in devices("development", n):
        for k in families:
            for name, fault, size in SCENARIOS:
                for prot in (0, 1):
                    m = metrics(profile(c, fault, size, at=AT[k], protect=prot, law=law, rig=rig), k, AT[k])
                    rows.append(dict(device=c.index, family=k, scenario=name, protect=prot, **m))
                    print(json.dumps(rows[-1]), flush=True)
    save_csv(DIR / f"protect_n{n}{tag}.csv", rows)
    return rows


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    if len(sys.argv) > 2 and sys.argv[2] == "lean":
        from .lean import LEAN10K
        law = {k: v for k, v in LEAN10K["law"].items() if k != "protect"}  # protect set per row
        run(n, law=law | dict(agree_N=.93, implied_limit=9.33), rig=LEAN10K["rig"], tag="_lean10k")
    else:
        run(n)
