"""Six-family scorecards for catalogue drives and single hardware fixes.

Heavy (run through team/q): ~13 configurations x n devices x 0.85 s.
python3 -B -m revc.force.affordable.team.motors.candidates [n] [pop] [start]
Writes revc/out/affordable/team/motors/candidates_<pop><n>.csv and _detail.csv
"""
from __future__ import annotations
import sys, time
import numpy as np
from .. import common as c
from . import drives as D

ENC14 = 2 * np.pi / 16384.


def dith(case, name, force_N, hz=239.):
    """Dither given as contact force (N), converted with the drive's N/A."""
    q = D.make(case, name)
    return dict(dither=min(force_N / q.law["newton_A"], .95 * q.law["max_I"]),
                dither_hz=hz, dither_rad=.3)


def configs():
    """name -> make(case). 'motor enc' = 12-bit magnetic encoder on the motor
    shaft (4096 counts per motor turn), a hardware change, not a stock part."""
    f3 = lambda name, s: dict(dry=D.configure(c.devices("development", 1)[0], *D.catalogue()[name][:2]).world["dry"] * s,
                              per_load=(1 / D.catalogue()[name][0].efficiency - 1) * s)
    return {
        "gm28 (AS5048A 14-bit)": lambda k: D.make(k, "gm28"),
        "gm28 dither 0.3 N": lambda k: D.make(k, "gm28", after=dict(
            dither=.3 / 11.3157, dither_hz=239., dither_rad=.3)),
        "gm22 2204 + AS5600 12-bit": lambda k: D.make(k, "gm22"),
        "gm22 2204 + AS5600, dither 0.3 N": lambda k: D.make(k, "gm22", after=dith(k, "gm22", .3)),
        "gm28 + 5:1 capstan": lambda k: D.make(k, "gm28_cap5"),
        "gm28 + 5:1 capstan, cogging comp 80% (emulated)": lambda k: D.make(
            k, "gm28_cap5", rig=dict(harmonic=.00072 / D.catalogue()["gm28_cap5"][0].mpr / 5)),
        "N20 10:1 + 10:1 capstan + MT6701 motor enc": lambda k: D.make(k, "n20_10x10"),
        "N20 10:1 + 10:1 capstan + MT6701, dither 3 N": lambda k: D.make(k, "n20_10x10", after=dith(k, "n20_10x10", 3.)),
        "N20 10:1 direct drum + MT6701, dither 1 N": lambda k: D.make(k, "n20_10", after=dith(k, "n20_10", 1.)),
        "micro FIT0483 stock": lambda k: D.make(k, "micro"),
        "micro + motor enc": lambda k: D.make(k, "micro", motor_counts=4096),
        "micro + motor enc, dither 8 N": lambda k: D.make(k, "micro", motor_counts=4096,
                                                           after=dith(k, "micro", 8.)),
        "hpcb 150:1 + motor enc, dither 10 N": lambda k: D.make(k, "hpcb", motor_counts=4096,
                                                                after=dith(k, "hpcb", 10.)),
        "micro stock encoder, dither 8 N": lambda k: D.make(k, "micro", after=dith(k, "micro", 8.)),
        "hpcb 150:1 stock encoder, dither 10 N": lambda k: D.make(k, "hpcb", after=dith(k, "hpcb", 10.)),
        "pololu 1000:1 stock, dither 13 N": lambda k: D.make(k, "pololu1000", after=dith(k, "pololu1000", 13.)),
        "hpcb 150:1 + motor enc": lambda k: D.make(k, "hpcb", motor_counts=4096),
        "pololu 1000:1 stock": lambda k: D.make(k, "pololu1000"),
        "sts3215 stock encoder": lambda k: D.make(k, "sts3215"),
        "xl330 stock encoder": lambda k: D.make(k, "xl330"),
        "xl330 + motor enc (hypothetical)": lambda k: D.make(k, "xl330", motor_counts=4096),
    }


def run(n=24, pop="development", start=0, pre=None, only=None, suffix=""):
    """pre: None keeps each device's inherited gear presliding (bench default;
    some devices inherit 0.6-12 um from the reference gear). A number (m)
    forces it on every candidate (hard_share 0); 0 = rigid stick everywhere."""
    cases = c.devices(pop, n, start)
    ref, _ = c.scorecard(c.reference, cases)
    rows, detail = [], []
    for name, mk in configs().items():
        if only and name not in only:
            continue
        t = time.time()
        if pre is not None:
            mk = (lambda f: lambda k: f(k).modify(world=dict(pre=pre, hard_share=0.)))(mk)
        alt, d = c.scorecard(mk, cases)
        fam, mean = c.retention(ref, alt)
        row = dict(config=name, n=n, pop=pop, retention=round(mean, 4),
                   min_family=round(min(v["retained"] for v in fam.values() if v["ref_successes"]), 3),
                   **{f"f{k}": sum(alt[k]) for k in c.FAMILIES},
                   **{f"ref{k}": sum(ref[k]) for k in c.FAMILIES},
                   **{f"ret{k}": round(fam[k]["retained"], 3) for k in c.FAMILIES},
                   seconds=round(time.time() - t, 1))
        rows.append(row)
        detail += [dict(config=name, **r) for r in d]
        print(row, flush=True)
    tag = ("" if pre is None else f"_pre{pre * 1e6:g}") + suffix
    c.save_csv(D.OUT / f"candidates_{pop}{n}{tag}.csv", rows)
    c.save_csv(D.OUT / f"candidates_{pop}{n}{tag}_detail.csv", detail)
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    run(int(a[0]) if a else 24, a[1] if len(a) > 1 else "development",
        int(a[2]) if len(a) > 2 else 0, float(a[3]) * 1e-6 if len(a) > 3 else None)
