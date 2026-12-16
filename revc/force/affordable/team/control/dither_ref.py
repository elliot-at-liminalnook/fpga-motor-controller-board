"""Comparison baseline on the frozen bench: mode 4 with and without the previous
dither (112 mA, 239 Hz) on brushed drives, family 3, with heat/motion proxies."""
import sys, time
from .. import common
from . import scan

scan.frozen()
n, start = int(sys.argv[1]), int(sys.argv[2])
import os
cases = common.devices(os.environ.get("POP", "development"), n, start)
rows = []
t0 = time.time()
for m in ("micro", "hpcb"):
    for d in (False, True):
        r = scan.card(lambda c: common.cheap(c, m, dither=d), cases, families=(3,), label=f"{m}:dither{int(d)}")
        for x in r: x.update(motor=m, dither=int(d))
        rows += r
        print(m, d, scan.summary(r), "pass", [x["device"] for x in r if x["success"]], f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(scan.bench.OUT / f"dither_ref_{os.environ.get('POP','development')}_{start}_{n}.csv", rows)
