#!/usr/bin/env python3
"""How long the test program itself needs for one control cycle, without the simulator. SPDX-License-Identifier: MIT

  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.pace        about 30 s; writes pace.json

Between two waits the program reads the answers, works out the next targets, and sends them through the maker's Python library to a
robot in memory. That stretch is timed in processor time, so other jobs on the computer count less. A real cable adds its own time:
path/realtime.py. The number belongs to this computer."""
import json, os, sys, time
from unittest import mock
import numpy as np
from ..interface import live
from . import scene
from .run import HERE
CYCLE_MS = 2.                                      # 500 Hz, control_hz of every scenario here


def cycles(robot, test="step"):
    """-> processor ms of every cycle after the first 50, start-up left out."""
    at = []; plain = live.MemoryClock.wait_until

    async def wait(self, t): at.append(time.thread_time()); await plain(self, t); at.append(time.thread_time())
    with mock.patch.object(live.MemoryClock, "wait_until", wait): r, _ = scene.execute(test, robot, "real")
    assert r["status"] == "finished", r["why"]
    a = np.array(at); return 1e3 * (a[2:-1:2] - a[1:-2:2])[50:]


def measure(robot):
    m = cycles(robot); return dict(median_ms=round(float(np.median(m)), 3), p99_ms=round(float(np.percentile(m, 99)), 3), over_the_cycle=round(float((m > CYCLE_MS).mean()), 3), cycles=len(m))


def main():
    d = dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.pace", label="our simulation, processor time of the test program on this computer", made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), load_average=os.getloadavg()[0], cycle_ms=CYCLE_MS,
             joints={n: [measure(r) for _ in range(3)] for n, r in ((1, "knee1"), (3, "leg3"), (24, "robot24"))})
    (HERE / "pace.json").write_text(json.dumps(d, indent=1) + "\n"); print(json.dumps(d, indent=1))


if __name__ == "__main__": sys.exit(main())
