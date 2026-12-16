"""Identity and agreement check: embed2 snapshot vs the frozen final snapshot.

With all embed2 fields at default, every readout shared with the final snapshot
must be bit-identical (same P_priced profile, same frames). Also reports the
float32 / grid variants' largest force deviation from the frozen trace.
Usage: python3 -B -m revc.force.affordable.team.embed2.identity POP START N
"""
from __future__ import annotations
import json, sys
import numpy as np
from ... import jobs as J
from ..final import candidates as K, bench as FB
from . import bench as B
from .evalx import ARMS

JOBS = ((3, 1), (4, 0), (5, 0))


def compare(pop="development", start=0, n=2, arms=("f32_12_4k", "f32_12_1k", "f32_6_1k", "f32_4_1k", "f32_3_500")):
    out = []
    for i in range(start, start + n):
        case = J.sample(J.POP[pop], i)
        q, _ = K.P_priced(case)
        e = B.from_final(q)
        for job, ch in JOBS:
            a = FB.run(q, q.device.inputs(job, ch))
            b = B.run(e, e.device.inputs(job, ch))
            same = all(np.array_equal(a[k], b[k]) for k in a.dtype.names)
            row = dict(device=i, job=job, change=ch, identical=bool(same))
            for arm in arms:
                c = B.run(e.modify(law=ARMS[arm]), e.device.inputs(job, ch))
                row[arm + "_maxdF_mN"] = 1e3 * float(np.max(np.abs(c.actual - a.actual)))
                row[arm + "_maxdff_um_s"] = 1e6 * float(np.max(np.abs(c.rx_ff - b.rx_ff)))
            out.append(row)
    return out


if __name__ == "__main__":
    pop, start, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    rows = compare(pop, start, n)
    p = B.OUT / f"identity_{pop}_{start}_{n}.json"
    p.write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r)
