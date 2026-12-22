"""Build this study's libraries into build/fastloop. SPDX-License-Identifier: MIT
    bin/light python3 -B -m studies.fastloop.build
Needs build/moteus, build/vesc and build/bench from adapters/*/build.sh and bench/Makefile."""
import json
import subprocess as sp
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parents[1]
OUT = TOP / 'build' / 'fastloop'
PIN = 'e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'
STAGE = dict(gap_s=180e-9, q_c=128e-9, drop_v=.9)      # stage 'S', CSD19532Q5B: reve/lab/learn.py STAGES at the pin
HEADERS = 'vector observe current angle track field cycle motion forecast orient regulate edge commutation carrier'.split()
# fl_ keeps these apart from build/faceoff/reve*.so: the bench finds adapters by file name and refuses duplicates.
INNER = {'n1': 'moteus/libmoteus_n1.so', 'c1': 'moteus/libmoteus.so', 'x1': 'moteus/libmoteus_x1.so', 'vesc': 'vesc/libvesc.so', 'smoke': 'bench/smoke.so',
         'reve': 'fastloop/fl_reve.so', 'reve_small': 'fastloop/fl_reve_small.so'}


def git(*a):
    return sp.run(['git', '-C', str(TOP.parents[1]), *a], check=True, capture_output=True).stdout


def profile():
    ev = lambda n: json.loads(git('show', f'{PIN}:reve/evidence/{n}.json'))['results']
    pick = ev('regulation')['picked']['mode']
    s, d, c = ev('regulation')['settings'][pick], ev('direction'), ev('carrier')['fits']
    m = d['methods'][d['winner']['mode']]
    assert pick == 'rapid1' and s['shift'] == 1 and [p['mode'] for p in ev('slots')['picked']] == ['fast_full', 'late_full']
    w = s['profile']['weights']
    f = lambda x: f'{float(x)!r}f'
    arr = lambda n, v: f'static const float {n}[]={{{",".join(map(f, v))}}};'
    text = [arr('TAPS', [x / sum(w) for x in w]), arr('FAST', c['fast_full']['taps']), arr('LATE', c['late_full']['taps']), f'#define FAST_HZ {float(c["fast_full"]["hz"])}', f'#define LATE_HZ {float(c["late_full"]["hz"])}',
            f'#define PROFILE_HZ {float(s["profile"]["regulator"]["hz"])}', f'#define PROFILE_LIMIT {s["limit"]}']
    text += [f'#define {k} {f(v)}' for k, v in dict(M_UPDATE=m['alpha'], M_TREND=m['beta'], M_AHEAD=m['ahead'], M_WEIGHT=min(1., sum(w)), M_BLEND=m['phase'], M_CHANGE=m['change'], M_HISTORY=m['arc'],
                                                   M_QUIET=m['quiet'], H_GAIN=m['align'], H_VOLT=m['voltage'], H_SLOPE=m['slope']).items()]
    return '\n'.join(text + [f'#define M_OPTIONS {m["options"]}u', f'#define STAGE_GAP {STAGE["gap_s"]}', f'#define STAGE_COSS {2 * STAGE["q_c"] / 50}', '#define STAGE_SLEW 0.f  /* the bench switches a remaining step instantly */', f'#define STAGE_DROP {STAGE["drop_v"]}f']) + '\n'


def cc(src, name, *extra):
    sp.run(['gcc', '-std=gnu11', '-O2', '-ffp-contract=off', '-Wall', '-Wextra', '-shared', '-fPIC', f'-I{OUT / "hdr"}', f'-I{TOP / "bench"}', *extra, str(HERE / src), '-o', str(OUT / name), '-lm', '-ldl'], check=True)


def build():
    h = OUT / 'hdr'
    h.mkdir(parents=True, exist_ok=True)
    for n in HEADERS:
        (h / f'{n}.h').write_bytes(git('show', f'{PIN}:reve/controller/{n}.h'))
    (h / 'profile.h').write_text(profile())
    for name, more in (('fl_reve.so', []), ('fl_reve_small.so', ['-DSMALL'])):
        cc('carrier.c', name, f'-DREVE_PIN="{PIN}"', '-DVARIANT=1u', *more)
    for k, so in INNER.items():
        cc('outer.c', f'o_{k}.so', f'-DINNER="{TOP / "build" / so}"')


if __name__ == '__main__':
    build()
    print(sorted(p.name for p in OUT.glob('*.so')))
