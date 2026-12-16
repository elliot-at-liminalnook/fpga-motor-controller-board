"""Tightened current-vs-force agreement threshold (simulation).
agree_N 0.9 N (fault-free worst sustained mismatch 0.64 N, agree.py) vs 2.5 N:
false alarms on 16 dev devices x families 1,2,4,5,10, and detection of
force-sensor offsets -0.5/-1/-1.5 N injected at 0.9 s in Hold (4 devices).
Usage: python3 -B -m revc.force.affordable.team.embedded.tighten
"""
import json
import numpy as np
from ..common import devices, cheap, OUT
from . import elab
from .protect import profile, metrics


def main():
    out = {}
    for agree in (2.5, .9):
        alarms = 0
        for c in devices("development", 16):
            q = cheap(c, "gm28").modify(law=dict(protect=1, agree_N=agree))
            for k in (1, 2, 4, 5, 10):
                alarms += int(np.max(elab.engine(q, k).guard) > 0)
        det = {}
        for size in (-.5, -1., -1.5):
            ms = [metrics(profile(c, 4, size, at=.9, law=dict(agree_N=agree)), 4, .9) for c in devices("development", 4)]
            det[size] = dict(detected=sum(m["detect_ms"] >= 0 for m in ms), of=len(ms),
                             detect_ms=[round(m["detect_ms"], 1) for m in ms],
                             final_N=[round(m["final_N"], 3) for m in ms], success=sum(m["success"] for m in ms))
        out[agree] = dict(false_alarm_runs=alarms, runs=80, offsets=det)
        print(agree, json.dumps(out[agree]), flush=True)
    (OUT / "embedded" / "tighten.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
