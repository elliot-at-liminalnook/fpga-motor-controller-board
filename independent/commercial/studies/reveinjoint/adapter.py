"""Revision E's newest committed control loop as a library for the joint. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.reveinjoint.adapter        from the repository root, some seconds

PROJECT CODE EXECUTED: every header of reve/controller at commit PIN, and their own per-carrier sequence reve/lab/short_case.h, unchanged. ../weakout/reve_now.c converts units; it is copied to build/ and changed there as SWAP says."""
import hashlib, json, os, subprocess as sp
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; ROOT = TOP.parents[1]; OUT = TOP / 'build/reveinjoint'; PIN = '00001f2e'; SRC = OUT / 'src'
SWAP = [('#include "plan_d50.h"', '#include "plan_m83.h"'),                                                                    # their profile for exactly this motor
        ('t->phase_sign = 1; t->max_step = .2f;', 't->phase_sign = 1;'),                                                         # their own limit for a jump of the shaft, 0.059 rad in 50 us, stays
        ('p->cycle.drive.ceiling = 72; p->cycle.drive.bus_max = (float)c->v_max_v;', 'p->cycle.drive.ceiling = 72; p->cycle.drive.bus_max = 47.8f;'),      # the same highest voltage as the bought drive's setting
        ('word.header.permit = age <= C.watchdog_s;', 'word.header.permit = lease && age <= C.watchdog_s;'), ('.permit = age <= C.watchdog_s, .count', '.permit = lease && age <= C.watchdog_s, .count'),
        ('static double center, raw, plant;', 'static double center, raw, plant; static int lease = 1;'),
        ('void weak_plant(double share)', 'void joint_lease(int yes) { lease = yes; }\nvoid joint_limit(double times) { plan.margin *= (float)times; }\nvoid weak_plant(double share)')]
show = lambda p: sp.run(['git', '-C', str(ROOT), 'show', f'{PIN}:{p}'], check=True, capture_output=True).stdout
sha = lambda b: hashlib.sha256(b).hexdigest()


def sources():
    """{name: bytes} of their files at the pin."""
    names = sorted(x for x in sp.run(['git', '-C', str(ROOT), 'ls-tree', '--full-tree', '--name-only', PIN, 'reve/controller/'], check=True, capture_output=True, text=True).stdout.split() if x.endswith('.h')); return {**{'controller/' + Path(n).name: show(n) for n in names}, 'lab/short_case.h': show('reve/lab/short_case.h')}


def text():
    t = (HERE.parent / 'weakout/reve_now.c').read_text()
    for a, b in SWAP:
        if t.count(a) != 1: raise RuntimeError(f'reve_now.c changed, substitution no longer fits: {a}')
        t = t.replace(a, b)
    return t


def build():
    """-> path of the library. Compiled once for each state of the sources."""
    f = sources(); t = text(); plan = (HERE / 'plan_m83.h').read_bytes(); key = sha(b''.join(k.encode() + v for k, v in f.items()) + t.encode() + plan)[:12]; so = OUT / f'reve-{key}.so'
    for k, v in f.items():
        p = SRC / k; p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_bytes() != v: q = p.with_suffix(f'.{os.getpid()}'); q.write_bytes(v); q.replace(p)
    if not so.exists():
        c = OUT / f'reve-{key}.c'; q = c.with_suffix(f'.{os.getpid()}'); q.write_text(t); q.replace(c); tmp = OUT / f'{os.getpid()}.tmp'
        sp.run(['gcc', '-std=c11', '-O2', '-ffp-contract=off', '-Wall', '-shared', '-fPIC', f'-I{TOP / "bench"}', f'-I{SRC}', f'-I{HERE}', f'-DREVE_PIN="{PIN}"', str(c), '-o', str(tmp), '-lm'], check=True); tmp.replace(so)
    return so


def receipt(): f = sources(); return dict(commit=PIN, **{k: sha(f[k]) for k in ('controller/advance.h', 'controller/prepared.h', 'controller/inspect.h', 'controller/sender.h', 'lab/short_case.h')}, profile=sha((HERE / 'plan_m83.h').read_bytes()))


if __name__ == '__main__': print(build()); print(json.dumps(receipt(), indent=1))
