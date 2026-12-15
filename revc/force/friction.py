"""Change only the modeled drive friction at the C clamp, retaining monitors."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np

from .. import dyno
from ..baseline import save, tab
from ..held import canonical, digest, need
from . import C_INPUT, EVIDENCE, OUT
from .settling import series, processor
from .reference import summaries


def run(record=False):
    lossless = [replace(c, loss=False) for c in series()]
    for before, after in zip(series(), lossless, strict=True):
        for axis in (0, 1):
            a, b = before.task(axis).split(), after.task(axis).split()
            need([(k, x, y) for k, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
                 == [(7, "1", "0")], "unmatched loss intervention")
    meta = {"reference": C_INPUT, "method": digest(Path(__file__)), "runs": {}}
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    for controller, one in (("arm", True), ("fpga", False)):
        inputs = list(lossless)
        print("Testing frictionless transmission on", controller, flush=True)
        raw, info = processor(inputs) if one else dyno.execute(inputs, one)
        path = OUT / (controller + "-ideal.txt")
        path.write_text(raw)
        frames = {}
        for c, a, trace in dyno.trace(inputs, raw, one):
            status = dyno.stats(c, a, trace, one)
            print(controller, c.key, a, status["result"], status["off_ms"],
                  status["gain"], status["angle_deg"], status["rms_Nm"], flush=True)
            need(status["result"] == "running" and not status["controller_flag"], "separate a stop from tracking")
            frames[c.key, a] = {key: (1 - 2*a)*np.array([t[field] for t in trace])
                                for key, field in [("load", "load_Nm"), ("speed", "rotor_rad_s"),
                                                   ("seen", "signal_Nm"), ("motor", "motor_Nm"),
                                                   ("wire_A", "wire_A")]}
        for a in (0, 1):
            trio = tuple(frames[c.key, a] for c in inputs)
            for start in (1600, 14400):
                results.extend(summaries(controller, "P", a, trio, start, start+1600))
        meta["runs"][controller] = dict(code=info, trace=digest(path))
    save(EVIDENCE / "frictionless.csv", tab(results), record)
    save(EVIDENCE / "frictionless.json", canonical(meta), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
