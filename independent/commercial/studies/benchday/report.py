"""The tables of topics/BENCHDAY.md, made from the stored result. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.report            puts them between the marks in the page.
    python3 -B -m independent.commercial.studies.benchday.report FOLDER     one day's verdict in words
 tests/test_benchday.py compares page and result"""
import json, re, sys
from pathlib import Path
from . import steps
from .score import DRIVE
HERE = Path(__file__).resolve().parent; PAGE = HERE.parents[3] / 'docs/independent-commercial/topics/BENCHDAY.md'
WORDS = dict(r_ohm='Winding resistance', kt='Torque per ampere', rotor_j='Rotor inertia', f0='Fixed gear friction', f1='Friction that grows with load', play='Play', stiffness='Gear stiffness', brake_nm='Brake torque, where it slipped', brake_held='Brake torque it held (a lower limit)', arm_nm='Arm weight torque', arm_j='Arm inertia', brake_ms='Brake delay', ratio='Gear ratio', beta='Motor torque against flange', drive="Drive's torque against the weighed arm", flange='Flange against the weighed arm')
READ = dict(holding_current_a='Holding current, A', behind_plan_mm='Furthest behind the plan, mm', planned_stop_mm='Planned stop, mm', silent_off_ms='Silent computer: drive lets go, ms', silent_mm='Silent computer: hand moves, mm', peak_v='Highest voltage, V')
load = lambda s: json.loads((HERE / f'results/{s}.json').read_text()); pc = lambda x: f'{100 * x:.1f} %'


STOP_NM = 84      # joint/outside/PARTS.md, our simulation
SAYS = {'drive misreads': 'Drive misreads its current', 'drive deaf': 'Drive ignores silence'}
def share(x): return f"{100 * x['at_least']:.1f} to {100 * x['at_most']:.0f} %"


def kinds(r):
    k = r['summary']['kinds']; H = ['right refusal', 'stopped, wrong suspect', 'cannot tell', 'silent']; out = ['| Hidden trouble | Machines | Stopped, right suspect named | Stopped, wrong suspect | "Cannot tell" | Passed: missed |', '|---|---:|---:|---:|---:|---:|']
    for n in sorted(k, key=lambda n: (n in DRIVE, n)): out += [f"| {SAYS.get(n, n.capitalize())}{' *' if n in DRIVE else ''} | {sum(k[n].values())} | " + ' | '.join(str(k[n].get(h, 0)) for h in H) + ' |'] if n != 'healthy' else []
    return '\n'.join(out + ['', '\\* Here "right" means that the kit said the advice to buy is overturned.'])


def brakes(r):
    """The brakes of all machines whose arm was lifted, healthy or not, from the hidden truth."""
    z = [x['values'] for x in r['rows'] if x.get('lifted')]; nm, ms = ([v[k]['truth'] for v in z if k in v] for k in ('brake_nm', 'brake_ms')); return f"- **Brakes under a lifted arm, {len(z)} machines, large and slight troubles included:** the weakest held {min(nm):.1f} N·m, the slowest reached 2 N·m after {max(ms):.1f} ms."


def counts(r):
    s = r['summary']; h = s['kinds'].get('healthy', {}); f = lambda x: f"{x['bad']} of {x['machines']}. The true share may be {share(x)}"
    return '\n'.join([f"- **Healthy machines: {sum(h.values())}.** Passed {h.get('right pass', 0)}, \"cannot tell\" {h.get('cannot tell', 0)}, stopped for nothing {h.get('needless stop', 0)}. Not passed: {f(s['healthy_not_passed'])}.",
        f"- **Large trouble that passed unnoticed:** {f(s['trouble_passed'])}. That holds for this mix of kinds and sizes only.", f"- **Machines with at least one value outside its stated range:** {f(s['machines_with_a_wrong_value'])}. Among the healthy ones {f(s['healthy_with_a_wrong_value'])}.",
        f"- **Arm lifted to level although a part was bad:** {f(s['lifted_with_trouble'])}.", brakes(r), f"- **Advice to buy overturned although the drive was good:** {f(s['overturned_for_nothing'])}."])


def rounds(r):
    """Three sets of machines, each played once under frozen rules. Troubles far outside the healthy range only."""
    out = ['| Troubles far outside the healthy range | First 95 | Second 95 | Third, counts now |', '|---|---:|---:|---:|']; R = [load('confirmation-first')['rows'], load('confirmation-second')['rows'], [x for x in r['rows'] if not x.get('slight')]]; bad = lambda x: x['kind'] != 'healthy'
    for name, base, hit in (('Trouble passed unnoticed', bad, lambda x: x['how'] == 'silent'), ('Trouble answered with "cannot tell"', bad, lambda x: x['how'] == 'cannot tell'), ('Trouble stopped with the wrong suspect', bad, lambda x: x['how'] == 'stopped, wrong suspect'), ('Arm lifted to level although a part was bad', bad, lambda x: bool(x['locked'])),
                            ('Healthy, but stopped', lambda x: not bad(x), lambda x: x['how'] == 'needless stop'), ('Healthy, but "cannot tell"', lambda x: not bad(x), lambda x: x['how'] == 'cannot tell'), ('A value outside its stated range', lambda x: True, lambda x: any(not v['right'] for v in x['values'].values()))):
        out.append(f'| {name} | ' + ' | '.join(f'{sum(hit(x) for x in z if base(x))} of {sum(map(base, z))}' for z in R) + ' |')
    return '\n'.join(out)


SIZE = {'slipping coupling': ('gives way at ', '.0f', ' N·m', 1), 'weak brake': ('holds ', '.1f', ' N·m', 1), 'slow brake': ('', '.0f', ' ms to 90 %', 1e3), 'loose magnet': ('slips ', '.1f', ' mrad', 1e3), 'noisy supply': ('jumps by ', '.0f', ' W', 1), 'bent flange': ('', '.0f', ' % off', 100), 'weak magnets': ('', '.0f', ' % weak', 100), 'wide play': ('', '.0f', ' mrad', 1e3), 'drive misreads': ('', '.0f', ' % off', 100)}


def slight(r):
    """Troubles just outside the healthy range."""
    from .hidden import SLIGHT; rows = [x for x in r['rows'] if x.get('slight')]; out = ['| Trouble, drawn from | Machines | Named | "Cannot tell" | Wrong suspect | Passed | Arm lifted | Sizes that passed |', '|---|---:|---:|---:|---:|---:|---:|---|']
    num = lambda k, x: format(SIZE[k][3] * (abs(x - 1) if '%' in SIZE[k][2] and 'ms' not in SIZE[k][2] else abs(x)), SIZE[k][1])
    for k in sorted({x['kind'] for x in rows}):
        z = [x for x in rows if x['kind'] == k]; named = [x for x in z if x['answer'] == 'STOP' and k in x['suspects']]; n = lambda h: sum(x['how'] == h and x not in named for x in z); lo, hi = sorted(((1 + s if ' off' in SIZE[k][2] else s) for s in SLIGHT[k]), key=lambda x: float(num(k, x))); a, _, b, _ = SIZE[k]; out.append(f"| {k.capitalize()}: {a}{num(k, lo)} to {num(k, hi)}{b} | {len(z)} | {len(named)} | {n('cannot tell')} | {n('stopped, wrong suspect')} | {n('silent')} | {sum(x['lifted'] for x in z)} | {', '.join(num(k, x['planted']) for x in sorted(z, key=lambda x: float(num(k, x['planted']))) if x['how'] == 'silent') or '-'} |")
    return '\n'.join(out)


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


def overturn(r=None): return '\n'.join(['| If the bench shows | Then | Can this kit find it on hardware today? |', '|---|---|---|'] + [f"| {x['when'][0].upper() + x['when'][1:]} | {x['means']} | {x['hardware'].capitalize()} |" for x in json.loads((HERE / 'marks.json').read_text())['overturn']])


def tables(stream='confirmation'): r = load(stream); return {f.__name__: f(r) for f in (kinds, counts, rounds, slight, values, locked, plan, marks, overturn)}
def place(text, t):
    for k, v in t.items():
        text, n = re.subn(rf'(<!-- {k} -->\n).*?(\n<!-- end {k} -->)', lambda m: m[1] + v + m[2], text, flags=re.S)
        if n != 1: raise SystemExit(f'the page has {n} places for {k}')
    return text


def plain(folder):
    """One day's verdict in words. Reads only what the kit got."""
    from . import judge; d = judge.load(folder); o = judge.verdict(d); M = json.loads((HERE / 'marks.json').read_text())['pass']; W = dict(WORDS, brake_nm='Brake torque'); out = [o['evidence'], f"Answer: {o['answer']}" + (f"   suspects: {', '.join(o['suspects'])}" if o['suspects'] else ''), *('  seen: ' + x[0] for x in o['seen']), '']
    for k, m in o['marks'].items(): out.append(f"{W[k]:32s} " + (f"{o['values'][k][0]:9.4g} +- {o['values'][k][1]:7.2g} {(M[k]['unit'].split(' /')[0] + (', held, did not slip' if k == 'brake_nm' and not o['facts'].get('brake_slipped') else ''))[:38]:38s}" if k in o['values'] else f"{'not stated: ' + o['withheld'][k] if k in o['withheld'] else 'not measured':60s}") + f' {m}')
    out += ['', f"Arm may be lifted for the last step: {'yes' if judge.may_lift(o) else 'NO'}", f"Highest flange torque seen: {o['facts'].get('held_nm', float('nan')):.0f} N.m. A planned stop can put {STOP_NM} N.m on the coupling: prove it to that before the last step. This kit cannot see one that gives way in between", *(['Step 4 ended the day: suspect the BRAKE first, whatever the list above says'] if d['why'].get('grip') not in (None, 'x') and 'not done' not in str(d['why'].get('grip')) else []), f"Locked prediction: {o['prediction']}", *(f"  {READ.get(k, k)}: {x['read']:.4g} against {x['low']:g} to {x['high']:g}, {x['mark']}" for k, x in o['locked'].items()), *o['advice']]; return '\n'.join(out)


if __name__ == '__main__' and len(sys.argv) > 1: print(plain(sys.argv[1]))
elif __name__ == '__main__': PAGE.write_text(place(PAGE.read_text(), tables())); print('page updated')
