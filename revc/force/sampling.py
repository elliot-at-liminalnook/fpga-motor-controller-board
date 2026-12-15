"""Challenge current acquisition with three preloads and two input noise levels."""
import argparse
from pathlib import Path

from ..baseline import save, tab
from ..held import need, canonical, digest
from . import EVIDENCE, GF, OUT
from .current import Trial, evaluate
from .emulate import rig

TIMINGS = ((7,1680), (5,1680), (6,1344), (6,2064), (6,2068), (6,2072), (10,1680), (14,2016))


def trials(index, preload, peak_gf=1., timings=TIMINGS):
    for n, shift in timings:
        for amp in (0., .5):
            c = Trial(motor="P", label=f"t{index}_{n}_{shift}_{int(amp*2)}", polarity=1,
                      loss=False, frames=4800, conversions=n, sample_shift=shift, half_codes=amp)
            yield Trial(**{**vars(c), "weight": preload*.035/c.rating,
                          "amplitude": peak_gf*GF*.035/c.rating})


def clock_screen(row):
    # The model schedules the midpoint of the last aperture ahead of the
    # boundary. Reserve 13 ADC clocks and C's 300-clock service estimate.
    budget = row["shift"] + 8400//(2*row["samples"]) - 52 - 300
    row.update(ticks_after_reserves=budget, at_two_ticks=budget-2*row["worst_instruction_count"])


def run(record=False):
    rows = []
    with rig() as (execute, info):
        groups = []
        # Check ordinary 7-sample input through the generalized timing code.
        from .current import grid
        original = [next(c for c in grid() if c.label == "adc1_0")]
        raw, check = execute(original)
        with (OUT / "arm-adcs.txt").open() as f:
            ref = "".join(r for r in f if r.startswith(original[0].key+" "))
        need(ref == raw and raw, "changed single-axis capture sequence")
        info["control"] = check
        for k, force in enumerate((1., 2., 4.)):
            print("One gram at", force, "N", flush=True)
            batch = list(trials(k, force))
            raw, entry = execute(batch)
            groups.append(entry)
            for r in evaluate(batch, raw):
                clock_screen(r)
                rows.append(r)
                if not r["axis"]:
                    print(r["case"], r["rms_gf"], r["avg_error_gf"], r["gain"], r["at_two_ticks"], flush=True)
            del raw
    need(len(rows) == 3 * 2 * 2 * len(TIMINGS), "missing arm test")
    save(EVIDENCE / "sampling.csv", tab(rows), record)
    save(EVIDENCE / "sampling.json", canonical(dict(groups=groups, code=info,
         method=digest(Path(__file__)), fixture=digest(Path(__file__).with_name("emulate.py")))), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
