"""Build the quiet-current study's programs into build/quiethw. SPDX-License-Identifier: MIT
The task law and drive wrapper of studies/tasks are used as they stand, with a few exact text replacements listed
here, so that with every new option at zero the behaviour is the published one (a test checks that).
Run from independent/commercial: bin/light python3 -B -m studies.quiethw.build"""
import os, subprocess as sp
from pathlib import Path

HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; OUT = TOP / 'build' / 'quiethw'; TASKS = TOP / 'studies' / 'tasks'
# kp: share of the present force error added at once. fc: low-pass on the force word used by kp, Hz (0 = none).
LAW = [('X(prof, 0)', 'X(kp, 0) X(prof, 0)'),
       ('(p.sens ? I : 0)', '(p.sens ? I + p.kp * (F - Fm) * p.arm : 0)')]
# shunt: ohms fitted in place of the c1's 2 mOhm. The firmware is told through its own setting servo.current_sense_ohm,
# except by w_shunt_untold, a planted mistake for the tests.
WRAP = [('"../../bench/bm_ext.h"', f'"{TOP}/bench/bm_ext.h"'),
        ('static void board(bm_board *b) { in->board(b); }', 'static double shunt, soldered; static void board(bm_board *b) { in->board(b); soldered = b->shunt_ohm; if (shunt > 0) b->shunt_ohm = shunt; }'),
        ('return in->init(b, c); }', 'bm_board z = *b; if (shunt > 0) z.shunt_ohm = soldered; return in->init(&z, c); }'),
        ('static int option(const char *k, double v) {', 'static int option(const char *k, double v) { if (!std::strcmp(k, "w_shunt")) { shunt = v; return in->set_option("servo.current_sense_ohm", v); } if (!std::strcmp(k, "w_shunt_untold")) { shunt = v; return 0; } ')]
DRIVES = {'reve_small': 'reve/reve_small', 'moteus': 'moteus/libmoteus'}
FLAGS = '-std=c++17 -O2 -ffp-contract=off -Wall -Wextra -Wno-misleading-indentation -shared -fPIC'.split()


def edit(text, pairs):
    for a, b in pairs:
        if text.count(a) != 1: raise SystemExit(f'studies/tasks changed: {a!r} found {text.count(a)} times')
        text = text.replace(a, b)
    return text


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'law.hpp').write_text(edit((TASKS / 'law.hpp').read_text(), LAW)); (OUT / 'wrap.cpp').write_text(edit((TASKS / 'wrap.cpp').read_text(), WRAP))
    def cc(src, name, *more): t = OUT / f'.{name}.{os.getpid()}'; sp.run(['g++', *FLAGS, *more, str(src), '-o', str(t), '-ldl'], check=True); t.rename(OUT / name)
    cc(HERE / 'sim.cpp', 'sim.so', f'-I{OUT}', f'-I{TOP}/bench')
    for n, p in DRIVES.items():
        so = TOP / 'build' / f'{p}.so'
        if so.exists(): cc(OUT / 'wrap.cpp', f'task_{n}.so', f'-DINNER="{so}"')
        else: print('missing', so)


if __name__ == '__main__': main()
