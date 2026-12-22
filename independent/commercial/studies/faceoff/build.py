"""Build the face-off libraries into build/faceoff. SPDX-License-Identifier: MIT
    bin/light python3 -m studies.faceoff.build
Vendor code is only compiled by adapters/*/build.sh. One exception, listed in CONTROLLERS.md: the SimpleFOC adapter is
compiled a second time with the USER SKETCH's shunt constant changed, for the matched-electronics comparison alone."""
import json
import subprocess as sp
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parents[1]
ROOT = TOP.parents[1]
OUT = TOP / 'build' / 'faceoff'
OLD = 'b4a964611aa18faf94900b588df1fafdd03a2535'
NEW = 'e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'
STAGE = dict(gap_s=180e-9, q_c=128e-9, drop_v=.9)      # stage 'S', CSD19532Q5B: reve/lab/learn.py STAGES at NEW
TARGETS = {'c1': 'moteus/libmoteus.so', 'n1': 'moteus/libmoteus_n1.so', 'x1': 'moteus/libmoteus_x1.so', 'vesc6': 'vesc/libvesc.so', 'edu': 'vesc/libvesc_edu.so',
           'odrive': 'odrive/libodrive56.so', 'sfoc': 'simplefoc/libsimplefoc.so', 'reve_heavy': 'reve/reve_heavy.so', 'reve_small': 'reve/reve_small.so',
           'new_heavy': 'faceoff/new_heavy.so', 'new_small': 'faceoff/new_small.so', 'match': 'faceoff/match.so', 'sfoc_m': 'faceoff/sfoc_m.so'}


def git(*a):
    return sp.run(['git', '-C', str(ROOT), *a], check=True, capture_output=True).stdout


def headers(pin, names, where):
    where.mkdir(parents=True, exist_ok=True)
    for n in names:
        spec = f'{pin}:reve/controller/{n}'
        body = git('show', spec)
        if sp.run(['git', 'hash-object', '--stdin'], input=body, capture_output=True, check=True).stdout != git('rev-parse', spec):
            raise RuntimeError('header differs from the pin: ' + n)
        (where / n).write_bytes(body)


def profile(where):
    ev = lambda n: json.loads(git('show', f'{NEW}:reve/evidence/{n}.json'))['results']
    pick = ev('regulation')['picked']['mode']
    s = ev('regulation')['settings'][pick]
    d = ev('direction')
    m = d['methods'][d['winner']['mode']]
    assert pick == 'rapid1' and s['shift'] == 1
    w = s['profile']['weights']
    f = lambda x: f'{float(x)!r}f'
    text = [f'static const float TAPS[]={{{",".join(f(x / sum(w)) for x in w)}}};', f'#define PROFILE_HZ {s["profile"]["regulator"]["hz"]}', f'#define PROFILE_LIMIT {s["limit"]}']
    text += [f'#define {k} {f(v)}' for k, v in dict(M_UPDATE=m['alpha'], M_TREND=m['beta'], M_AHEAD=m['ahead'], M_WEIGHT=min(1., sum(w)), M_BLEND=m['phase'], M_CHANGE=m['change'], M_HISTORY=m['arc'],
                                                   M_QUIET=m['quiet'], H_GAIN=m['align'], H_VOLT=m['voltage'], H_SLOPE=m['slope']).items()]
    text += [f'#define M_OPTIONS {m["options"]}u', f'#define STAGE_GAP {STAGE["gap_s"]}', f'#define STAGE_COSS {2 * STAGE["q_c"] / 50}', '#define STAGE_SLEW 0.f  /* the bench switches a remaining step instantly */', f'#define STAGE_DROP {STAGE["drop_v"]}f']
    (where / 'profile.h').write_text('\n'.join(text) + '\n')


def cc(src, out, inc, *extra):
    sp.run(['gcc', '-std=gnu11', '-O2', '-ffp-contract=off', '-Wall', '-Wextra', '-shared', '-fPIC', *[f'-I{i}' for i in inc], f'-I{TOP / "bench"}', *extra, str(src), '-o', str(out), '-lm', '-ldl'], check=True)


def build():
    n, o = OUT / 'new', OUT / 'old'
    headers(NEW, [x + '.h' for x in 'vector observe current angle track field cycle motion forecast orient regulate edge commutation'.split()], n)
    headers(OLD, ['vector.h', 'observe.h', 'current.h', 'angle.h', 'track.h'], o)
    profile(n)
    cc(HERE / 'reve_new.c', OUT / 'new_heavy.so', [n], f'-DREVE_PIN="{NEW}"')
    cc(HERE / 'reve_new.c', OUT / 'new_small.so', [n], f'-DREVE_PIN="{NEW}"', '-DREVE_SMALL')
    cc(HERE / 'reve_match.c', OUT / 'match.so', [o], f'-DREVE_PIN="{OLD}"')
    a, t = TOP / 'adapters' / 'simplefoc', OUT / 'sfoc_src'
    t.mkdir(exist_ok=True)
    text = (a / 'adapter.cpp').read_text()
    was, now = 'SHUNT = 0.003, GAIN = 64.0 / 7.0;', 'SHUNT = 0.01 / (64.0 / 7.0), GAIN = 64.0 / 7.0;'
    assert text.count(was) == 1
    (t / 'adapter.cpp').write_text(text.replace(was, now))
    sh = (a / 'build.sh').read_text().replace('"$here/adapter.cpp"', f'"{t}/adapter.cpp"').replace('$o/libsimplefoc.so', f'{OUT}/sfoc_m.so')
    sh = sh.replace('here=$(cd "$(dirname "$0")" && pwd)', f'here={a}')
    sp.run(['sh', '-c', sh], check=True, stdout=sp.DEVNULL)
    for k, so in TARGETS.items():
        cc(HERE / 'layer.c', OUT / f'fo_{k}.so', [], f'-DTARGET="{TOP / "build" / so}"')
    return sorted(p.name for p in OUT.glob('*.so'))


if __name__ == '__main__':
    print(build())
