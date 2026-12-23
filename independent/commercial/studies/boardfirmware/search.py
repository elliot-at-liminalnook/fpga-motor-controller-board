"""Runs fw/search.c: every order of inputs on the compiled decide functions, one joint and two joints, and once for each planted mistake (cutting first needs a second joint to show). OUR PROGRAM executed; waiting times shortened. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.boardfirmware.search      -> results/search.json   (about a minute)"""
import json, subprocess as sp, tempfile
from .board import HERE, WORK, source
PLANTS = ('SB_OLD_LOOP', 'SB_OLD_BLIND', 'SB_PLANT_REOPEN', 'SB_PLANT_NOPERSON', 'SB_PLANT_CUTFIRST', 'SB_OLD_READY', 'SB_OLD_WARM', 'SB_OLD_PUSH')


def run(*defines):
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        sp.run(['gcc', '-O3', '-w', *(f'-D{x}' for x in defines), str(HERE / 'fw/search.c'), '-o', f'{d}/s'], check=True); r = sp.run([f'{d}/s'], capture_output=True, text=True)
    if r.returncode > 1: raise RuntimeError(r.stdout[-300:] + r.stderr[-300:])
    return json.loads(r.stdout)


def main():
    r = dict(what='every order of inputs, waiting times cut to 1 to 3 steps', label='our program executed', program_sha256=source(), one=run(), two=run('TWO'), planted={})
    for p in PLANTS: r['planted'][p] = [x['name'] for x in run(p, 'FIRST', *(['TWO'] if p == 'SB_PLANT_CUTFIRST' else []))['properties'] if x['broken']]
    (HERE / 'results/search.json').write_text(json.dumps(r, indent=1) + '\n'); return r


if __name__ == '__main__':
    r = main()
    for k in ('one', 'two'): print(k, r[k]['states'], r[k]['steps'], r[k]['states_by_stage'], r[k]['states_by_branch'], [x['name'] for x in r[k]['properties'] if x['broken']])
    print(json.dumps(r['planted'], indent=1))
