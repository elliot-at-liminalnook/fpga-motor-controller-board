"""The tables of topics/BENCHDAY.md, made from the stored result. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.report            puts them between the marks in the page. tests/test_benchday.py compares page and result"""
import json, re
from pathlib import Path
from . import steps
from .score import DRIVE
HERE = Path(__file__).resolve().parent; PAGE = HERE.parents[3] / 'docs/independent-commercial/topics/BENCHDAY.md'
WORDS = dict(r_ohm='Winding resistance', kt='Torque per ampere', rotor_j='Rotor inertia', f0='Fixed gear friction', f1='Friction that grows with load', play='Play', stiffness='Gear stiffness', brake_nm='Brake torque, where it slipped', brake_held='Brake torque it held (a lower limit)', arm_nm='Arm weight torque', arm_j='Arm inertia', brake_ms='Brake delay', ratio='Gear ratio', beta='Flange against motor torque')
READ = dict(holding_current_a='Holding current, A', behind_plan_mm='Furthest behind the plan, mm', planned_stop_mm='Planned stop, mm', silent_off_ms='Silent computer: drive lets go, ms', silent_mm='Silent computer: hand moves, mm', peak_v='Highest voltage, V')
load = lambda s: json.loads((HERE / f'results/{s}.json').read_text()); pc = lambda x: f'{100 * x:.1f} %'


SAYS = {'drive misreads': 'Drive misreads its current', 'drive deaf': 'Drive ignores silence'}
def share(x): return f"{100 * x['at_least']:.1f} to {100 * x['at_most']:.0f} %"


def kinds(r):
    k = r['summary']['kinds']; H = ['right refusal', 'stopped, wrong suspect', 'cannot tell', 'silent']; out = ['| Hidden trouble | Machines | Stopped, right suspect named | Stopped, wrong suspect | "Cannot tell" | Passed: missed |', '|---|---:|---:|---:|---:|---:|']
    for n in sorted(k, key=lambda n: (n in DRIVE, n)): out += [f"| {SAYS.get(n, n.capitalize())}{' *' if n in DRIVE else ''} | {sum(k[n].values())} | " + ' | '.join(str(k[n].get(h, 0)) for h in H) + ' |'] if n != 'healthy' else []
    return '\n'.join(out + ['', '\\* Here "right" means that the kit said the advice to buy is overturned.'])


def counts(r):
    s = r['summary']; h = s['kinds'].get('healthy', {}); f = lambda x: f"{x['bad']} of {x['machines']}. The true share may be {share(x)}"
    return '\n'.join([f"- **Healthy machines: {sum(h.values())}.** Passed {h.get('right pass', 0)}, \"cannot tell\" {h.get('cannot tell', 0)}, stopped for nothing {h.get('needless stop', 0)}. Not passed: {f(s['healthy_not_passed'])}.",
        f"- **Trouble that passed unnoticed:** {f(s['trouble_passed'])}.", f"- **Machines with at least one value outside its stated range:** {f(s['machines_with_a_wrong_value'])}. Among the healthy ones {f(s['healthy_with_a_wrong_value'])}.",
        f"- **Arm lifted in step 7 although a part was bad:** {f(s['lifted_with_trouble'])}.", f"- **Advice to buy overturned although the drive was good:** {f(s['overturned_for_nothing'])}."])


def first(r=None):
    """The set before, and what it got wrong."""
    rows = load('confirmation-first')['rows']; bad = [x for x in rows if x['kind'] not in ('healthy', *DRIVE)]; row = lambda name, x: f"| {name} | {len(x)} |"; W = lambda h: [x for x in bad if x['how'] == h]
    return '\n'.join(['| In the first 95 | Machines |', '|---|---:|', row('Trouble passed unnoticed', W('silent')), row('Trouble answered with "cannot tell"', W('cannot tell')), row('Trouble stopped with the wrong suspect', W('stopped, wrong suspect')), row('Arm lifted although a part was bad', [x for x in bad if x['locked']]), row('A value outside its stated range', [x for x in rows if any(not v['right'] for v in x['values'].values())]), row('Healthy, but "cannot tell"', [x for x in rows if x['kind'] == 'healthy' and x['how'] == 'cannot tell'])])


def values(r):
    out = ['| Value | Machines | Middle error | Worst error | Typical stated range | Truth outside the range |', '|---|---:|---:|---:|---:|---:|']; v = r['summary']['values']
    for k, w in WORDS.items():
        if k in v: x = v[k]; out.append(f"| {w} | {x['stated']} | {pc(x['middle_error']) if x['middle_error'] is not None else '-'} | {pc(x['worst_error']) if x['worst_error'] is not None else '-'} | ±{pc(x['middle_range'])} | {x['wrong']} |")
    return '\n'.join(out)


def locked(r):
    p = json.loads((HERE.parents[1] / 'joint/predictions/first-heavy-joint.json').read_text())['predictions']; ok = [x for x in r['rows'] if x['kind'] == 'healthy' and x['locked']]; out = [f'| Reading | Locked range | Inside, of {len(ok)} healthy joints |', '|---|---:|---:|']
    for k, w in READ.items(): n = [x['locked'][k][1] for x in ok if k in x['locked']]; out.append(f"| {w} | {p[k]['low']:g} to {p[k]['high']:g} | {n.count('inside')} |")
    return '\n'.join(out)


def plan(r=None):
    out = ['| | Step | Moves? | Must have passed | Shows |', '|---:|---|---|---|---|']
    for n, s in enumerate(steps.LIST): out.append(f"| {n} | {s.title} | {'**yes**' if s.moves else 'no'} | {', '.join(str([x.id for x in steps.LIST].index(i)) for i in s.needs) or '-'} | {s.shows} |")
    return '\n'.join(out)


def marks(r=None):
    M = json.loads((HERE / 'marks.json').read_text())['pass']; out = ['| Part | Passes at | Because |', '|---|---|---|']
    for k, m in M.items(): out.append(f"| {dict(WORDS, brake_nm='Brake torque').get(k)} | " + (f"at least {m['low']:g}" if m['high'] == 99 else f"up to {m['high']:g}" if not m['low'] else f"{m['low']:g} to {m['high']:g}") + f" {m['unit']} | {m['why']} |")
    return '\n'.join(out)


def overturn(r=None): return '\n'.join(['| If the bench shows | Then |', '|---|---|'] + [f"| {x['when'][0].upper() + x['when'][1:]} | {x['means']} |" for x in json.loads((HERE / 'marks.json').read_text())['overturn']])


def tables(stream='confirmation'): r = load(stream); return {f.__name__: f(r) for f in (kinds, counts, first, values, locked, plan, marks, overturn)}
def place(text, t):
    for k, v in t.items():
        text, n = re.subn(rf'(<!-- {k} -->\n).*?(\n<!-- end {k} -->)', lambda m: m[1] + v + m[2], text, flags=re.S)
        if n != 1: raise SystemExit(f'the page has {n} places for {k}')
    return text


if __name__ == '__main__': PAGE.write_text(place(PAGE.read_text(), tables())); print('page updated')
