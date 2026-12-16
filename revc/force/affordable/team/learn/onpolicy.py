"""On-policy data for the learned residual (covariate-shift test).

The residual network in smallres.py was trained on runs where the controller
closed the loop on the RAW cheap reading. Deployed inside the loop, it sees runs
shaped by the bank estimate instead. Here we regenerate the train-population runs
with the per-device bank running in the loop (team/learn/sim copy), using each
device's original station calibration, and save them as motor tag 'gm28b'.
Usage: python3 -B -m revc.force.affordable.team.learn.onpolicy START N
"""
import sys, time
import numpy as np
from .. import common as c
from . import gen, est as E, bench as B, closed as C
from .... import finger


def build(start, n):
    cals = E.cal_of(E.load("train", motor="gm28s"))
    rows, meta = {}, []
    t0 = time.time()
    for case in c.devices("train", n, start):
        q = B.wrap(gen.profile(case, "gm28s")).modify(law=C.bank_law(case.index, cals))
        runs = []
        tgt = gen.excitation(np.random.default_rng([case.index, 1, 7]))
        u = finger.schedule(len(tgt) / finger.FS, target=tgt, surface=case.gap,
                            withdraw=(tgt == 0.).astype(float) * (np.arange(len(tgt)) > 1000))
        runs.append(("rand", 0, B.run(q, u)))
        for k in (1, 2, 4, 5, 10):
            runs.append(("job", k, B.engine(q, k)))
        for ch in (0, 1):
            runs.append(("job", 30 + ch, B.engine(q, 3, ch)))
        for kind, job, y in runs:
            rec = gen.summarize(y)
            meta.append((case.index, case.material, kind, job, len(rec["force"])))
            for k, v in rec.items():
                rows.setdefault(k, []).append(v)
    arr = {k: np.concatenate(v) for k, v in rows.items()}
    seg = np.array([[m[0], m[3], m[4]] for m in meta])
    name = f"gm28b_train_{start}_{n}_none.npz"
    np.savez_compressed(gen.OUT / name, seg=seg, mats=np.array([m[1] for m in meta]),
                        kinds=np.array([m[2] for m in meta]), **arr)
    print(name, len(arr["force"]), f"{time.time() - t0:.1f}s")


if __name__ == "__main__":
    build(int(sys.argv[1]), int(sys.argv[2]))
