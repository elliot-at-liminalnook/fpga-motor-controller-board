#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Tune every finger option with the same search budget, choose on separate units, report on unseen ones.

One job = one option, one task, one spring, one search seed. Each job: 160 random laws on 4 development
units, best 40 on 16, 80 local refinements on 16, best 10 on 48 selection units. The spring is a part, so
one spring is chosen per option from the selection scores summed over all tasks. Key options are searched
four times with different random laws and development units, to show how much luck the search carries.
Confirmation: 128 units (seed 909), scored once by `collect`.

  tune.py work SECONDS [WORKERS]   do unfinished jobs, stop starting new ones after SECONDS
  tune.py status                   how many are left
  tune.py collect                  choose springs, score the confirmation units, write results.json (repeat it if the 120 s limit stops it)
"""
import json, os, sys, time
from multiprocessing import Process
import numpy as np
from model import *

SPACE = dict(ki=(1e-3, .1), kp=(.02, 3), kx=(200, 3e4), kd=(1, 200), fc=(.3, 1.1), va=(4e-3, .05), thr=(.02, 3), est=(5e-5, 4e-3), react=(.05, 3))
SPRINGS = (2e3, 2e4); JOBS = ROOT / "build/fingers2"; CONF, N_CONF = 909, 128
at = lambda ts, dl=None, noise=None: dict(over=dict(Ts=ts * 1e-3, delay=(dl or ts) * 1e-3), **(dict(sens=dict(snoise=noise * 1e-3)) if noise else {}))
# name: (drive, pad sensor, dither allowed, changes). Force-sensor noise per reading grows as the square root of the
# sampling rate above 1 kHz (2 mN, then 4 and 6.3), so a faster loop gets no free averaging.
VARIANTS = {
    "xl330/pad+dither": ("xl330", 1, 1, {}), "gl30_bought/pad+dither": ("gl30_bought", 1, 1, {}), "gl30_custom/pad+dither": ("gl30_custom", 1, 1, {}),
    "gl30_bought/pad+dither@0.25ms": ("gl30_bought", 1, 1, at(.25, noise=4)), "gl30_custom/pad+dither@0.25ms": ("gl30_custom", 1, 1, at(.25, noise=4)),
    "xl330/pad": ("xl330", 1, 0, {}), "xl330/none": ("xl330", 0, 0, {}), "xl330/pad+dither slope 140": ("xl330_slope140", 1, 1, {}),
    "xl330/pad+dither@1ms": ("xl330", 1, 1, at(1)), "xl330/pad+dither@2ms, 10.2 ms late": ("xl330", 1, 1, at(2, 10.2)), "xl330/pad+dither@10ms": ("xl330", 1, 1, at(10)),
    "sts3215/none": ("sts3215", 0, 0, {}), "sts3215/pad+dither": ("sts3215", 1, 1, {}), "xm430/none": ("xm430", 0, 0, {}), "xm430/pad+dither": ("xm430", 1, 1, {}),
    "gl30_bought/none": ("gl30_bought", 0, 0, {}), "gl30_custom/none": ("gl30_custom", 0, 0, {}), "gl30_bought/pad": ("gl30_bought", 1, 0, {}), "gl30_custom/pad": ("gl30_custom", 1, 0, {}),
    "gl30_bought/pad+dither, 16.5 mA noise": ("gl30_bought_n16", 1, 1, {}), "gl30_bought/pad+dither, 47 mA noise": ("gl30_bought_n47", 1, 1, {}),
    "gl30_bought/pad+dither@0.25ms, 16.5 mA noise": ("gl30_bought_n16", 1, 1, at(.25, noise=4)), "gl30_bought/pad+dither@0.25ms, 47 mA noise": ("gl30_bought_n47", 1, 1, at(.25, noise=4)),
    "gl30_custom/pad+dither@0.1ms": ("gl30_custom", 1, 1, at(.1, noise=6.3)),
}
KEY = list(VARIANTS)[:5]; SEEDS = 4
ONE = ("xl330/pad+dither", "gl30_bought/pad+dither", "gl30_bought/pad+dither@0.25ms")      # also one controller for all eight tasks
key = lambda g: (-g[0], g[1])


def laws(seed, n, dither):
    r = np.random.default_rng(seed); out = []
    for _ in range(n):
        l = {k: float(np.exp(r.uniform(np.log(lo), np.log(hi)))) for k, (lo, hi) in SPACE.items()}
        d = float(np.exp(r.uniform(np.log(.1), np.log(2)))); off = r.uniform() < .25; dn = float(r.integers(1, 4))
        out.append(dict(l, dith=d if dither and not off else 0.0, dn=dn))
    return out


def grade(task, v, law, ks, us):
    """Passes and mean badness. task may be a tuple: then one law must serve them all."""
    kind, sensor, _, kw = VARIANTS[v]
    r = [score(t, *build(kind, u, sensor, ks, **kw), u, Law(**law)) for t in ((task,) if isinstance(task, str) else task) for u in us]
    return sum(x[0] for x in r), float(np.mean(np.minimum([x[1] for x in r], 5)))


def search(v, task, ks, seed):
    dither = VARIANTS[v][2]; t0 = time.time(); dev, sel = units(101 + 1000 * seed, 16), units(202, 48); tk = TASKS if task == "all" else task
    if task == "slip" and not VARIANTS[v][1]: return dict(selection=0, note="no signal to detect a slip with")
    L0 = laws(7 + 1000 * seed, 160, dither); g = [grade(tk, v, l, ks, dev[:4]) for l in L0]
    pool = [(key(grade(tk, v, L0[i], ks, dev)), L0[i]) for i in sorted(range(len(L0)), key=lambda i: key(g[i]))[:40]]
    r = np.random.default_rng(8 + 1000 * seed)
    for best, kids, wide in ((6, 8, .25), (4, 8, .15)):
        for _, l in sorted(pool, key=lambda p: p[0])[:best]:
            for _ in range(kids):
                x = {k: a if k == "dn" else a * float(np.exp(r.normal(0, wide))) for k, a in l.items()}; pool.append((key(grade(tk, v, x, ks, dev)), x))
    fin = [p[1] for p in sorted(pool, key=lambda p: p[0])[:10]]; s = [grade(tk, v, l, ks, sel) for l in fin]; j = min(range(len(fin)), key=lambda i: key(s[i]))
    return dict(selection=s[j][0], badness=s[j][1], law=fin[j], s=round(time.time() - t0, 1))


def jobs():
    out = [(v, t, k, 0) for v in VARIANTS for t in TASKS + (("slip_firm",) if v == "xl330/none" else ()) for k in SPRINGS]
    out += [(v, "all", k, 0) for v in ONE for k in SPRINGS]
    return out + [(v, t, k, s) for s in range(1, SEEDS) for v in KEY for t in TASKS for k in SPRINGS]

path = lambda j: JOBS / ("%s_%s_%g_%d.json" % (j[0].replace("/", "-").replace(" ", ""), *j[1:]))


def worker(end):
    for j in jobs():
        p = path(j); c = p.with_suffix(".claim")
        if time.time() > end: return
        if p.exists() or (c.exists() and time.time() - c.stat().st_mtime < 900): continue
        try:
            c.unlink(missing_ok=True); os.close(os.open(c, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        t = p.with_suffix(".tmp"); t.write_text(json.dumps(dict(job=j, **search(*j)))); t.replace(p); c.unlink(missing_ok=True)


def work(seconds, n=1):
    JOBS.mkdir(parents=True, exist_ok=True); L(); end = time.time() + seconds
    if n == 1: return worker(end)
    ps = [Process(target=worker, args=(end,)) for _ in range(n)]; [p.start() for p in ps]; [p.join() for p in ps]


def confirm(v, t, law, ks, us, save=None):
    if save is not None and save.exists():
        r = json.loads(save.read_text())
        if r["law"] == law and r["of"] == len(us): return r
    r = _confirm(v, t, law, ks, us)
    if save is not None: save.write_text(json.dumps(r))
    return r


def _confirm(v, t, law, ks, us):
    kind, sensor, _, kw = VARIANTS[v]; x = [score(t, *build(kind, u, sensor, ks, **kw), u, Law(**law)) for u in us]; w = [int(a) for a, _ in x]
    return dict(passed=sum(w), of=len(us), wins=w, by_contact=[sum(w[i::4]) for i in range(4)], median_badness=float(np.median([b for _, b in x])), law=law)


def collect():
    us = units(CONF, N_CONF); out = {}; one = {}
    for v in VARIANTS:
        runs = []
        for s in range(SEEDS if v in KEY else 1):
            ts = TASKS + (("slip_firm",) if v == "xl330/none" else ()); got = {k: {t: path((v, t, k, s)) for t in ts} for k in SPRINGS}
            if not all(p.exists() for g in got.values() for p in g.values()): print("unfinished", v, s); continue
            got = {k: {t: json.loads(p.read_text()) for t, p in g.items()} for k, g in got.items()}; sel = {k: sum(g[t]["selection"] for t in TASKS) for k, g in got.items()}
            ks = max(SPRINGS, key=lambda k: sel[k])
            runs.append(dict(search=s, spring=ks, selection={str(k): x for k, x in sel.items()}, tasks={t: confirm(v, t, g["law"], ks, us, path((v, t, ks, s)).with_suffix(".conf")) if "law" in g else dict(passed=0, of=N_CONF, wins=[0] * N_CONF, note=g["note"]) for t, g in got[ks].items()}))
        if runs: out[v] = runs; print(f"{v:44s}", [round(100 * np.mean([r["tasks"][t]["passed"] for t in TASKS]) / N_CONF, 1) for r in runs], [r["spring"] for r in runs], [r_ for r_ in (runs[0]["tasks"][t]["passed"] for t in TASKS)], flush=True)
    for v in ONE:
        g = {k: path((v, "all", k, 0)) for k in SPRINGS}
        if all(p.exists() for p in g.values()):
            g = {k: json.loads(p.read_text()) for k, p in g.items()}; ks = max(SPRINGS, key=lambda k: g[k]["selection"])
            one[v] = dict(spring=ks, tasks={t: confirm(v, t, g[ks]["law"], ks, us, path((v, "all-" + t, ks, 0)).with_suffix(".conf")) for t in TASKS}); print("one controller", v, [one[v]["tasks"][t]["passed"] for t in TASKS])
    json.dump(dict(label="our simulation", units=dict(development=16, selection=48, confirmation=N_CONF, confirmation_seed=CONF), laws_per_spring=240, springs_n_per_m=SPRINGS, results=out, one_controller=one),
              open(HERE / "results.json", "w"), separators=(",", ":"), sort_keys=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["work"]: work(float(a[1]), int(a[2]) if len(a) > 2 else 1)
    elif a[:1] == ["collect"]: collect()
    else: j = jobs(); print(sum(path(x).exists() for x in j), "of", len(j), "done")
