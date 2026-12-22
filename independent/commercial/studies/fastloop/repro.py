"""Re-run part of Revision E's own 60 kHz comparison with its own code. SPDX-License-Identifier: MIT
    studies/fastloop/repro.sh                # sixteen short jobs, then join; writes repro.json and data/raw/fastloop/waves.npz
Source: `git archive e77d0b5` into build/fastloop/src (extract() below). Nothing in it is edited. Same devices, seeds and
scoring as reve/lab/slot_check.py; two of its six devices, so 336 of 1,008 trials per controller. Every row is compared with
the committed reve/evidence/slots_check-trials.csv.gz. The per-pulse torque is kept for the joint models."""
import csv
import gzip
import io
import json
import subprocess as sp
import sys
from itertools import product
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
TOP = HERE.parents[1]
PIN = 'e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'
SRC = TOP / 'build' / 'fastloop' / 'src'
RAW = TOP / 'data' / 'raw' / 'fastloop'
IDS = (3480, 3481)
MOTORS = ('M83', 'MJ', 'BW', 'GBM', 'D50', 'D63', 'N34', 'MAD')
MODES = {'before1': 'earlier 20 kHz', 'rapid1': 'revised 20 kHz', 'late_full': '60 kHz, extra delay', 'fast_full': '60 kHz fast'}


def extract():
    if not (SRC / 'reve/controller/carrier.h').exists():
        SRC.mkdir(parents=True, exist_ok=True)
        tar = sp.run(['git', '-C', str(TOP.parents[1]), 'archive', PIN, 'reve', 'revb', 'revc', 'revd', 'docs/rev-c', 'docs/rev-e'], check=True, capture_output=True).stdout
        sp.run(['tar', '-x', '-C', str(SRC)], input=tar, check=True)


def part(index, motor):
    extract()
    sys.path.insert(0, str(SRC))
    from reve.lab import slot_search as ss, regulation_check as rc, slots as s, couple as c, terminal as t, regulation as g
    from reve.lab import edge_search as es
    live, info = ss.environment()
    wires, cl, lib, obs = live
    allm = s.fit.methods()
    meth = {k: allm[k] for k in ('fast_full', 'late_full')}
    settings = {n: rc.code_to_set(n) for n in ss.BASE}
    lot = 'challenge'
    waves, meta = {}, []

    def block(a):
        i, k, stage = a
        j = list(c.DUTY).index(k)
        reader = c.s.USERS[(i + j) % 4]
        fit = c.s.setup(wires, k, reader, lot, i)
        h, d = t.power(stage, lot, i), t.capture(lot, i)
        r = c.p.rng(lot, i, 'mechanics', 9016)
        pos, phase = r.uniform(0., 2. * np.pi), r.uniform(0., 2. * np.pi)
        out = []
        from dataclasses import replace
        for kind, b, issue in rc.tasks(k, i, reader, j):
            if kind not in es.CASES:
                continue
            x = c.prepare(wires, lot, i, replace(b, initial=pos, phase=phase), fit)
            rows = ss.compare_full(cl, lib, x, h, d, meth, settings, obs, kind)
            out += rows
            if stage == es.STAGES[(i + j) % 3]:            # one bridge per device and motor is enough for the joint models
                for n, st in settings.items():
                    z, w, _ = g.run(cl, x, h, st, ec_method, d, obs)
                    waves[f'{i}/{k}/{kind}/{n}'] = np.repeat(w['torque'], 3).astype('f4')
                for n, m in meth.items():
                    z, w, v = s.run(lib, x, h, d, m, settings['rapid1'], guide=obs)
                    waves[f'{i}/{k}/{kind}/{n}'] = v['torque'].ravel().astype('f4')
                meta.append(dict(index=i, motor=k, condition=kind, target=x.b.amp * x.d.m.K, K=x.d.m.K, amp=x.b.amp, v0=x.b.angle, phase=phase, L=float(c.learn.winding(k).Lq), R=float(c.learn.winding(k).R), bus=x.b.voltage))
        return out
    ec_method = es.CHOICES['charge']
    rows = []
    for stage in es.STAGES:
        rows += block((index, motor, stage))
    RAW.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(RAW / f'part_{index}_{motor}.npz', **waves)
    (RAW / f'part_{index}_{motor}.json').write_text(json.dumps(dict(rows=rows, meta=meta, compiler=info['compiler']['compiler'], cases=list(es.CASES)), default=float))
    print(index, motor, len(rows), flush=True)


def join():
    parts = [json.loads((RAW / f'part_{i}_{k}.json').read_text()) for i, k in product(IDS, MOTORS)]
    rows, meta, cases = [r for p in parts for r in p['rows']], [r for p in parts for r in p['meta']], parts[0]['cases']
    waves = {}
    for i, k in product(IDS, MOTORS):
        waves.update(np.load(RAW / f'part_{i}_{k}.npz'))
    np.savez_compressed(RAW / 'waves.npz', **waves)
    # row by row against the committed table
    old = list(csv.DictReader(io.StringIO(gzip.open(SRC / 'reve/evidence/slots_check-trials.csv.gz', 'rt').read())))
    ident = lambda r: (str(r['index']), r['motor'], r['stage'], r['condition'], r['mode'])
    ref = {ident(r): r for r in old if r['condition'] in cases}
    keys = [k for k in rows[0] if k in old[0]]
    worst, differ, verdict = 0., 0, 0
    for r in rows:
        q = ref[ident(r)]
        verdict += str(int(r['good'])) != q['good']
        for k in keys:
            try:
                a, b = float(r[k]), float(q[k])
            except (TypeError, ValueError):
                differ += str(r[k]) != q[k]
                continue
            worst = max(worst, abs(a - b) / max(1e-12, abs(b), 1e-6))
    res = dict(pin=PIN, command='studies/fastloop/repro.sh', kind='project code and project plant, re-run by us', devices=list(IDS), rows=len(rows), columns=keys,
               text_cells_differing=differ, verdicts_differing=verdict, worst_relative_difference=worst, compiler=parts[0]['compiler'], keys=list(rows[0]), scores={}, committed_subset={}, committed_full={}, trials_kept=meta)
    flag = 'good'
    for m in MODES:
        res['scores'][m] = {k: sum(int(float(r[flag])) for r in rows if r['mode'] == m and r['condition'] == k) for k in cases} | {'n_each': sum(r['mode'] == m for r in rows) // len(cases)}
        res['scores'][m]['total'] = sum(int(float(r[flag])) for r in rows if r['mode'] == m)
        res['committed_full'][m] = sum(int(float(q[flag])) for q in ref.values() if q['mode'] == m)
    (HERE / 'repro.json').write_text(json.dumps(res, indent=0, default=float) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'trials_kept'}, indent=0, default=float))


if __name__ == '__main__':
    join() if sys.argv[1] == 'join' else part(int(sys.argv[1]), sys.argv[2])
