"""Extract the pinned controller headers unchanged and build two current ranges.

SPDX-License-Identifier: MIT. Run: python3 adapters/reve/build.py
"""
from pathlib import Path
import subprocess as sp

PIN = 'b4a964611aa18faf94900b588df1fafdd03a2535'
HERE = Path(__file__).resolve().parent
TOP = HERE.parents[1]
ROOT = TOP.parents[1]
OUT = TOP / 'build' / 'reve'
HEADERS = ('vector.h', 'observe.h', 'current.h', 'angle.h', 'track.h')


def git(*args, **kw):
    return sp.run(['git', '-C', str(ROOT), *args], check=True, capture_output=True, **kw).stdout


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for name in HEADERS:
        spec = f'{PIN}:reve/controller/{name}'
        body = git('show', spec)
        # Same content hash as the pinned tree, or stop.
        if git('hash-object', '--stdin', input=body) != git('rev-parse', spec):
            raise RuntimeError('header differs from the pin: ' + name)
        (OUT / name).write_bytes(body)
    made = {}
    for tag, extra in (('reve_heavy', []), ('reve_small', ['-DREVE_SMALL'])):
        so = OUT / (tag + '.so')
        sp.run(['gcc', '-std=c11', '-O2', '-ffp-contract=off', '-Wall', '-Wextra', '-shared', '-fPIC',
                f'-I{OUT}', f'-I{TOP / "bench"}', f'-DREVE_PIN="{PIN}"', *extra,
                str(HERE / 'reve_adapter.c'), '-o', str(so), '-lm'], check=True)
        made[tag] = str(so)
    return made


if __name__ == '__main__':
    print(build())
