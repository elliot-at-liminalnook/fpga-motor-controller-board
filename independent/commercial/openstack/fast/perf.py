#!/usr/bin/env python3
"""How long one control cycle takes, and how fast the simulation runs, for 1, 3, 24 and 48 joints. SPDX-License-Identifier: MIT

  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast.perf        about 90 s; writes perf.json

A cycle is what demo/pace.py times: from waking up to the last message handed over. Read the answers, work out the next targets, write the
messages. The step test, stretched to 3 s, four times; the first 50 cycles of each are start-up and left out. No cable, no operating-system
driver. Numbers belong to this computer and its load."""
import json, os, sys, time
import numpy as np
from .. import fast
from ..demo import pace
from . import equal
ROBOTS = {1: "demo/robots/knee1", 3: "demo/robots/leg3", 24: "demo/robots/robot24", 48: "fast/robots/robot48"}; STEP = "demo/scenarios/step.toml"; BUDGET = 2e6


def spread(ns): q = lambda p: round(float(np.percentile(ns, p)) / 1e3, 1); return dict(median_us=q(50), p99_us=q(99), p999_us=q(99.9), worst_us=q(100), over_2_ms=int((ns > BUDGET).sum()), cycles=len(ns))


def main():
    out = {}
    for n, r in ROBOTS.items():
        x = [fast.execute(STEP, r, extra=dict(duration_s=3.))[0] for _ in range(4)]; c = {k: spread(np.concatenate([y["cycle_ns"][k][50:] for y in x])) for k in ("cpu", "wall")}; sim = [y["run_cpu_s"] / y["simulated_s"] for y in x]
        a = equal.python(STEP, r); py = fast.execute(STEP, r, control="python")[0]
        out[n] = dict(robot=r, cycle_processor_time=c["cpu"], cycle_clock_time=c["wall"], start_s=x[0]["start_s"], compiled=dict(processor_s_per_simulated_s=[round(v, 3) for v in sim], times_real_time=round(1 / float(np.median(sim)), 1)), python=dict(processor_s_per_simulated_s=round(a[3] / a[1]["t"][-1], 3)), python_script_on_compiled_robot=dict(processor_s_per_simulated_s=round(py["run_cpu_s"] / py["simulated_s"], 3)))
        print(n, json.dumps(out[n]), flush=True)
    old = {}
    for n in (1, 3, 24): m = pace.cycles(str(fast.STACK / ROBOTS[n])) * 1e6; old[n] = spread(m); print("python cycle", n, old[n], flush=True)
    d = dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast.perf", label="our simulation, timed on this computer", cpu=next(l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), load_average=os.getloadavg()[0], made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), compiled=out, python_cycle_processor_time=old)
    (fast.HERE / "perf.json").write_text(json.dumps(d, indent=1) + "\n")


if __name__ == "__main__": sys.exit(main())
