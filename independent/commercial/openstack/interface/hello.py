#!/usr/bin/env python3
"""One command, no hardware, about ten seconds:

    python3 independent/commercial/openstack/interface/hello.py

The same script moves a simulated arm three ways, and the results are compared. SPDX-License-Identifier: MIT"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path[0] = str(Path(__file__).resolve().parents[4])
import numpy as np
from independent.commercial.openstack.interface import live, run


def picture(t, ask, got, rows=9, cols=64):
    """A small text plot in degrees: . target, o arm."""
    k = np.linspace(0, len(t) - 1, cols).astype(int); a, b = np.degrees(ask[k]), np.degrees(got[k]); hi, lo = 22., -2.; g = [[" "] * cols for _ in range(rows)]
    for x, s in ((a, "."), (b, "o")):
        for i, v in enumerate(x):
            if np.isfinite(v): g[int(np.clip((hi - v) / (hi - lo) * (rows - 1) + .5, 0, rows - 1))][i] = s
    return "\n".join(f"{hi - (hi - lo) * i / (rows - 1):6.0f} |" + "".join(r) for i, r in enumerate(g)) + f"\n   deg +{'-' * cols}  0 to {t[-1]:.1f} s    . target   o arm"


frames = []
for level, text in (("joint", "Our short model of drive, motor and gear."), ("switch", "The drive maker's own control code, on a detailed simulated motor."), ("real", "The path a real drive will use: the maker's Python library. A simulated arm stands in for the cable.")):
    print(f"\n{text}"); r, tr = run.execute("hello", level); run.show(r); frames.append(live.spoken(Path(r["folder"]) / "frames.txt"))
    if level == "joint": print(picture(tr["t"], tr["seen/knee/ask_rad"], tr["seen/knee/q_rad"]))
print(f"\nThe first and third runs exchanged {'exactly the same' if frames[0] == frames[2] else 'DIFFERENT'} messages, byte for byte.")
print("Now change deg(20) in scripts/hello.py and run this again. Try deg(120): the program will refuse, and say why.")
sys.exit(frames[0] != frames[2])
