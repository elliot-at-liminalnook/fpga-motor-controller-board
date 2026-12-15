"""Extend the same P tests to 0.8 s. Check every original frame for identity."""
import argparse
from dataclasses import replace
from pathlib import Path

from .. import dyno, acquired, m4run
from ..held import canonical, data_hash, digest, need
from ..baseline import save
from . import C_INPUT, EVIDENCE, OUT
from .probes import Probe, paired

LENGTH = 16000


class Long(Probe):
    def task(self, axis):
        # Serialize a normal task, retaining the harness's separate duration.
        return Probe.task(replace(self, frames=3200), axis)


def series():
    c = next(c for c in dyno.cases() if c.key == "P_small")
    yield Long(**{**vars(c), "frames": LENGTH}, polarity=1)
    for c in paired():
        if c.motor == "P":
            yield Long(**{**vars(c), "frames": LENGTH})


def processor(batch):
    # All time arithmetic and record sizes have been checked for LENGTH.
    # Only the host test duration guard changes, in a temporary copy.
    inputs = "".join(c.arm() for c in batch)
    need(LENGTH * 8400 < 2**31 and 3500 < LENGTH <= 20000, "timestamp range")
    with m4run.test_program("dyno.cpp", acquired.EXTRA) as (wd, tool, info):
        info['capture'] = acquired.compile_collector(wd, tool)
        live = wd / "m4/live.cpp"
        body = live.read_text()
        need(body.count("frames<=3500") == 1, "duration guard moved")
        live.write_text(body.replace("frames<=3500", f"frames<={LENGTH}"))
        info['long_host'] = digest(live)
        tool(*m4run.CXX, 'm4/dyno.cpp', '-l:libunicorn.so.2', '-o', 'long')
        (wd / 'long.txt').write_text(inputs)
        raw = tool('bash', '-ec', 'exec ./long <long.txt')
    info.update(stimulus=data_hash(inputs.encode()))
    return raw, info


def prefix(path, keys):
    with path.open() as f:
        for line in f:
            label, a, k, _ = line.split(' ', 3)
            if label in keys and int(k) < 3200:
                yield line


def run(record=False):
    batch = list(series())
    meta = {"reference": C_INPUT, "method": digest(Path(__file__)), "frames": LENGTH, "runs": {}}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, one in (("arm", True), ("fpga", False)):
        print("Paired settling traces for", name, flush=True)
        raw, info = processor(batch) if one else dyno.execute(batch, one)
        namepath = OUT / (name + "-long.txt")
        namepath.write_text(raw)
        count = 0
        for c, a, rows in dyno.trace(batch, raw, one):
            need(all(r["active"] and r["task_stop"] < 0 and not r["fault"]
                     for r in rows[3200:]), f"late stop on {name} {c.key} {a}")
            count += len(rows)
        need(count == LENGTH * 6, "long trace length")
        for before, keys in ((OUT.parent / ("dyno-" + name + ".txt"), {"P_small"}),
                             (OUT / (name + "-probes.txt"), {"P_null", "P_inverse"})):
            base = list(prefix(before, keys))
            need(len(base) == len(keys) * 6400 and base == list(prefix(namepath, keys)),
                 f"different original trajectory {name} {keys}")
        meta["runs"][name] = dict(code=info, count=count, trace=digest(namepath))
        print(count, "frames with identical early response", meta["runs"][name]["trace"], flush=True)
    save(EVIDENCE / 'settling.json', canonical(meta), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
