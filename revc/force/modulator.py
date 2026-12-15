"""Compare pulse rounding with error feedback in actual emulated control code."""
import argparse
import csv
from pathlib import Path

import numpy as np

from ..held import need, digest, canonical
from ..baseline import save, tab
from . import EVIDENCE, HERE
from .current import evaluate, grid
from .emulate import edit, rig
from .sampling import trials, clock_screen

ORIGINAL = """    out->pulse[0]=(unsigned)(out->vu*s->half+.5f);
    out->pulse[1]=(unsigned)(out->vv*s->half+.5f);
    out->pulse[2]=(unsigned)(out->vw*s->half+.5f);"""


def carry(wd):
    func = wd / "m4/step.c"
    edit(func, "float d_i,q_i;", "float d_i,q_i,fraction[3];")
    edit(wd / "m4/execute.hpp", "sizeof(History)==40", "sizeof(History)==52")
    edit(func, ORIGINAL, (HERE/"carry.inc").read_text().rstrip())


def subsets():
    yield [c for c in grid() if c.half_codes in (0, .5)]
    for k, load in enumerate((1.,2.,4.)):
        yield list(trials(k, load, timings=((7, 1680), (6, 2068), (14, 2016))))


def run(record=False):
    previous = {}
    for source in ("current", "sampling"):
        with (EVIDENCE / (source + ".csv")).open() as f:
            for row in csv.DictReader(f):
                previous[row["case"], int(row["axis"])] = row
    rows = []
    with rig(carry) as (execute, info):
        groups = []
        for batch in subsets():
            print("Testing carry on", len(batch), "pairs from", batch[0].key, flush=True)
            raw, entry = execute(batch)
            groups.append(entry)
            for r in evaluate(batch, raw):
                clock_screen(r)
                before = previous[r["case"], r["axis"]]
                for k in ("target_gf", "sine_gf", "samples", "shift", "carrier", "half_codes"):
                    need(float(before[k]) == r[k], "changed reference in carry trial")
                r["prior_rms_gf"] = float(before["rms_gf"])
                r["prior_instructions"] = int(before["worst_instruction_count"])
                rows.append(r)
            del raw
    need(len(rows) == 44, "carry coverage")
    save(EVIDENCE / "carry.csv", tab(rows), record)
    save(EVIDENCE / "carry.json", canonical(dict(groups=groups, code=info, method=digest(Path(__file__)),
        kernel=digest(HERE / "carry.inc"), fixture=digest(HERE / "emulate.py"))), record)
    for x in (0., .5):
        for n in (6, 7, 14):
            sub = [r for r in rows if r["half_codes"] == x and r["samples"] == n and r["sine_gf"] == 1.]
            print(n, x, "mean before/after",
                  *(np.mean([r[k] for r in sub]) for k in ("prior_rms_gf", "rms_gf")),
                  "lowest assumed margin", min(r["at_two_ticks"] for r in sub))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
