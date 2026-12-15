"""Pair the original Revision C tone with zero and inverted changes.

The archived Exercise requires a positive test size. Only the stimulus
sign changes here. The two C++ dynamometers, firmware and RTL are intact.
Use separate raw paths so that the original traces remain reproducible.
"""
from dataclasses import dataclass, replace
import argparse
from pathlib import Path

from .. import dyno
from ..held import canonical, data_hash, digest, need
from ..baseline import save
from . import C_INPUT, EVIDENCE, OUT


@dataclass(frozen=True)
class Probe(dyno.Exercise):
    polarity: int = 0

    def task(self, axis):
        fields = super().task(axis).split()
        need(len(fields) == 14 and self.polarity in (-1, 0, 1), "bad tone polarity or input schema")
        fields[3] = str(float(fields[3]) * self.polarity)
        return " ".join(fields) + "\n"

    def reference(self, k, a):
        return dyno.Exercise.reference(replace(self, amplitude=self.amplitude * self.polarity), k, a)


def paired():
    for c in dyno.cases():
        if c.label == 'small':
            for lab, sign in (("null", 0), ("inverse", -1)):
                yield Probe(**{**vars(c), "label": lab}, polarity=sign)


def run(record=False):
    cases = list(paired())
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"reference": C_INPUT, "method": digest(Path(__file__)), "runs": {}}
    for name, one in (("arm", True), ("fpga", False)):
        print("Running common-input controls for", name, flush=True)
        raw, info = dyno.execute(cases, one)
        count = 0
        for case, axis, rows in dyno.trace(cases, raw, one):
            end = rows[-1]
            need(end["active"] and not end["fault"] and end["task_stop"] == -1,
                 f"probe halted {case.key} {axis}")
            count += len(rows)
        need(count == 38400, "probe rows")
        meta["runs"][name] = dict(code=info, count=count, trace=data_hash(raw.encode()))
        (OUT / (name + "-probes.txt")).write_text(raw)
        print(count, "frames", meta["runs"][name]["trace"], flush=True)
    save(EVIDENCE / 'probes.json', canonical(meta), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
