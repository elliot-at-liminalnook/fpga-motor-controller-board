"""Bootstrap 95% intervals (whole devices, team/common.bootstrap) for evalx CSVs.
Usage: python3 -B -m revc.force.affordable.team.embed2.ci TAG POP ARM[,ARM...]"""
import csv, glob, json, sys
from collections import defaultdict
import numpy as np
from .. import common as c
from . import bench as B

tag, pop, arms = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
rows = []
for p in sorted(glob.glob(str(B.OUT / "runs" / f"{tag}_{pop}_*.csv"))):
    rows += list(csv.DictReader(open(p)))
S = {(r["arm"], int(r["device"]), int(r["family"])): int(r["success"]) for r in rows}
devs = sorted({d for a, d, k in S if a == "reference"})
fams = (1, 2, 3, 4, 5, 10)
ref = {k: [S[("reference", d, k)] for d in devs] for k in fams}
out = {}
for a in arms:
    alt = {k: [S[(a, d, k)] for d in devs] for k in fams}
    _, mean = c.retention(ref, alt)
    lo, hi = c.bootstrap(ref, alt)
    out[a] = dict(mean=mean, lo=lo, hi=hi)
    print(a, round(mean, 4), round(lo, 4), round(hi, 4))
(B.OUT / f"ci_{tag}_{pop}.json").write_text(json.dumps(out, indent=1))
