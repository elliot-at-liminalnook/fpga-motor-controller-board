"""Gated creep on motors' geared drives with a 12-bit MOTOR-shaft encoder and a
dither sized to the static band (motors candidates.py configs, read-only),
rigid gear stick (pre=0). usage: N START POP DRIVE FAMILIES KIS TAG"""
import sys, time, csv
from .. import common
from ..motors import drives as D
from ..motors.candidates import dith
from . import scan, bench
n, start, pop, drive = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
fams = tuple(int(x) for x in sys.argv[5].split(",")); kis = [float(x) for x in sys.argv[6].split(",")]; tag = sys.argv[7]
DITHER_N = {"micro": 8., "hpcb": 10.}
ref = set()
for fn in bench.OUT.glob(f"ref_[0-9]*.csv" if pop == 'development' else f"ref_{pop}_*.csv"):
    for r in csv.DictReader(open(fn)):
        if int(float(r["success"])): ref.add((int(r["device"]), int(r["family"])))
cases = common.devices(pop, n, start); rows = []; t0 = time.time()
for ki in kis:
    def make(k):
        q = D.make(k, drive, motor_counts=4096, after=dith(k, drive, DITHER_N[drive]))
        q = q.modify(world=dict(pre=0., hard_share=0.))
        return bench.wrap(q).modify(law=dict(creep_ki=ki, creep_max=.001, creep_vfc=1.5, creep_vmin=.0002))
    r = scan.card(make, cases, families=fams, label=f"{drive}+enc+dither:gated{ki}")
    for x in r: x.update(creep_ki=ki)
    rows += r
    ret = {k: "%d/%d" % (sum(1 for x in r if x["family"] == k and x["success"] and (x["device"], k) in ref),
                         sum(1 for x in r if x["family"] == k and (x["device"], k) in ref)) for k in fams}
    print(drive, ki, scan.summary(r), "ret", ret, f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(bench.OUT / f"{tag}.csv", rows)
