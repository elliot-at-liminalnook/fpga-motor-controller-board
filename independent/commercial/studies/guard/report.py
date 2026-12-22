"""Prints the tables of GUARD.md from results/. The test checks that every row printed here stands in the report. SPDX-License-Identifier: MIT"""
from independent.commercial.studies.guard import sim as S, study as Y
NAME = {'old': 'Watcher as first tested', 'a': 'a. Watcher, mistakes fixed', 'b': "b. Checks in the drive, card on wires", 'c': 'c. Output angle sensor only', 'd': 'd. Graded card, every rule', 'f': 'f. b, c and d combined', 'e': 'e. f on Revision E'}
SHOW = {'motor angle sensor slips': 'Motor angle sensor slips', 'motor angle sensor freezes': 'Motor angle sensor freezes', 'processor freezes': 'Processor freezes', 'stuck at full voltage': 'Stuck at full voltage, lifting', 'stuck at full voltage, reversed': 'Stuck at full voltage, lowering', 'program runs but adds wrong torque': 'Program runs, wrong torque', 'one current reading dead': 'One current reading dead',
        'drive supply wire cut': 'Drive supply wire cut', 'bus cable cut': 'Bus cable cut', 'host stops': 'Host stops', "card's own sensor slips": "Card's own sensor slips", "card's own sensor freezes": "Card's own sensor freezes", 'fault wire breaks': 'Fault wire breaks, drive healthy'}
f = lambda v: 'never' if v is None else f'{v:.0f}' if v >= 9.95 else f'{v:.1f}'


def one_in(share): return f'1 in {round(1 / share, -1 if share < .01 else 0):,.0f}'
def line(n, x, m):
    r, p, h = x['torque_removed'], x['pauses'], x['falls_if_brakes_dead']
    return f"| {n} | {r['count']} on {r['machines']} | {one_in(r['share_of_machines_upper_95'])} | {f(r['per_500h'])} | {f(p['per_500h'])} ({f(p['upper_95'])}) | {f(h['per_500h'])} |"
def table(name, who): d = S.load(name); return [line(NAME[a], d['arrangements'][a], d['machines']) for a in who]
def stops(): return table('third_all', ('old', 'a', 'b', 'c', 'd', 'f'))
def both(): return table('third_sum', 'bf')
STRESS = {'hard': 'Pushes twice as hard', 'loss1': '1 message in 100 lost', 'loss3': '3 messages in 100 lost', 'loss10': '1 message in 10 lost', 'block': 'Bus blocked 20 ms at a time', 'cold': 'Friction starts 3 times nominal, not 1.5', 'brake': 'Brake takes 40 ms', 'wire5': 'Fault wire opens for 5 ms, once an hour', 'wire20': 'Fault wire opens for 20 ms, once an hour', 'hot60': 'Winding resistance up to 60% too high', 'hot100': 'Winding resistance up to 100% too high'}
def stress(): d = S.load('third_stress')['conditions']; return [f'| {n} | ' + ' | '.join(f"{d[k]['arrangements'][a]['torque_removed']['count']} / {d[k]['arrangements'][a]['pauses']['count']}" for a in 'abf') + ' |' for k, n in STRESS.items()]
def margins(): d = S.load('margins')['conditions']; return [f"| {k} | {x['runs']} | {x['stops']} | {100 * max(x['winding_share_of_limit']):.0f}% | {100 * max(x['current_sum_share_of_limit']):.0f}% | {max(x['joint_speed_rad_s']):.0f} |" for k, x in d.items()]


def notice(name='third_heavy'):
    t = S.load(name)['table']; out = []
    for k, n in SHOW.items(): out.append(f'| {n} | ' + ' | '.join(f"{f(t[a][k]['notice_worst_ms'])}" + ('' if t[a][k]['noticed'] == t[a][k]['runs'] else f" ({t[a][k]['runs'] - t[a][k]['noticed']}/{t[a][k]['runs']} missed)") for a in 'abcdfe') + ' |')
    return out


def travel(name='third_heavy', arrs='abcdfe'):
    t = S.load(name)['table']; return [f'| {n} | ' + ' | '.join('{} / {} / {}'.format(*(f(t[a][k][m]) for m in ('hold_mm', 'lift_mm', 'lower_mm'))) for a in arrs) + ' |' for k, n in SHOW.items()]
def arm():
    t = S.load('third_arm')['table']; return [f'| {n} | ' + ' | '.join(f"{f(t[a][k]['notice_worst_ms'])}" + ('' if t[a][k]['noticed'] == t[a][k]['runs'] else f" ({t[a][k]['runs'] - t[a][k]['noticed']}/{t[a][k]['runs']} missed)") + ' | ' + '{} / {} / {}'.format(*(f(t[a][k][m]) for m in ('hold_mm', 'lift_mm', 'lower_mm'))) for a in 'df') + ' |' for k, n in SHOW.items()]
TABLES = dict(stops=stops, both=both, stress=stress, margins=margins, notice=notice, travel=travel, arm=arm)


if __name__ == '__main__':
    for k, g in TABLES.items():
        try: print(k + '\n' + '\n'.join(g()), '\n')
        except FileNotFoundError as e: print('missing', e.filename)
