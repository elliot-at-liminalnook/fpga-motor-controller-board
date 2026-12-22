"""Print every table FASTLOOP.md quotes, from the tracked result files. SPDX-License-Identifier: MIT
    bin/light python3 -B -m studies.fastloop.tables"""
import collections
import json
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
load = lambda n: json.loads((HERE / n).read_text())
SHORT = ('Rev E 60 kHz fast', 'Rev E 60 kHz delayed', 'Rev E revised 20 kHz', 'moteus n1 60 kHz, fast settings', 'moteus n1 30 kHz', 'moteus n1 20 kHz, as calibrated', 'moteus x1 15 kHz', 'moteus c1 60 kHz, fast settings', 'VESC 6, tuned', 'VESC 6, as detected')


def verdicts(part):
    """Per drive: tests run, strict passes, task passes, and what failed the task check."""
    out = collections.OrderedDict()
    for r in part:
        d = out.setdefault(r['drive'], dict(run=0, screen=0, task=0, over_20a=0, failed=[]))
        if 'board' in r.get('why', ''):
            d['over_20a'] += 1
            continue
        d['run'] += 1
        d['screen'] += bool(r.get('screen'))
        d['task'] += bool(r.get('task'))
        if not r.get('task'):
            d['failed'].append(r['joint'] + '/' + r['test'] + (f"/unit {r['unit']}" if 'unit' in r else ''))
    return out


def flips(part, a='Rev E 60 kHz fast', b='Rev E revised 20 kHz', key='task'):
    """Cases where drive a passes and b does not, and the reverse."""
    t = {(r['joint'], r['test'], r.get('unit'), r['drive']): bool(r.get(key)) for r in part}
    k = sorted({x[:3] for x in t}, key=str)
    return [x for x in k if t.get((*x, a)) and not t.get((*x, b))], [x for x in k if t.get((*x, b)) and not t.get((*x, a))]


def shaker(rows):
    """By motor and motion: torque error over the torque something outside must supply."""
    g = collections.defaultdict(list)
    for r in rows:
        if r['condition'] in ('vibrate', 'collision'):
            g[r['condition'], r['mode'], r['motor']].append((r['error_rms_nm'] / r['shaker_rms_nm'], r['shaker_max_nm'] / r['hold_nm']))
    return {k: [st.mean(x) for x in zip(*v)] for k, v in g.items()}


FAST, LATE, SLOW = SHORT[:3]
DIRECT = ('dd_light', 'dd_low', 'dd_mj', 'dd_mj_short')


def excited(rows, ratio=2., floor=2.):
    """Tests that really load the loops differently: 20 kHz motor torque error over `floor` % RMS and `ratio` times the fast loop's."""
    e = {(x['joint'], x['test'], x['drive']): x.get('motor_rms', 0) for x in rows}
    return sorted((j, t) for j, t, d in e if d == SLOW and e[j, t, d] > floor and e[j, t, d] > ratio * e[j, t, FAST])


def grid_of(rows, side, top, cell):
    return {(x[side], x[top], x['drive']): cell(x) for x in rows}


def main():
    r, w, p = load('results.json'), load('waves.json'), load('repro.json')
    for part in ('grid', 'units'):
        print('\n' + part)
        for d, v in verdicts(r[part]).items():
            print(d.ljust(36), {k: x for k, x in v.items() if k != 'failed'}, v['failed'])
        for d in dict.fromkeys(x['drive'] for x in r[part]):
            if d != 'Rev E 60 kHz fast':
                for key in ('task', 'screen'):
                    f = flips(r[part], b=d, key=key)
                    print('  fast passes', key, 'and', d, 'does not:', len(f[0]), '| reverse:', len(f[1]), f if len(f[0]) + len(f[1]) < 6 else '')
    print('\nforce')
    for x in r['grid']:
        if x['drive'] in SHORT and x['ok']:
            print(x['joint'].ljust(16), x['test'].ljust(10), x['drive'].ljust(33), 'force rms %.2f max %.1f %%' % (x['force_rms'], x['force_max']), '| motor rms %.1f' % x['motor_rms'], '| peak %.2f ideal %.2f N' % (x['peak_n'], x['peak_ideal_n']), x['screen'], x['task'])
    print('\ntests that load the project\'s loops differently', excited(r['grid']))
    mark = lambda x: 'fail' if not x['ok'] else f"{x['force_rms']:.0f}{'' if x['task'] else 'X'}"
    for part, side, top in (('sweep', 'joint', 'shake_nm'), ('vary', 'joint', 'change'), ('strong', 'joint', 'unit')):
        print('\n' + part, '(force error % RMS, X = task failed)')
        g = grid_of(r[part], side, top, mark)
        for a, b in dict.fromkeys(k[:2] for k in g):
            print(' ', a.ljust(16), str(b).ljust(22), ' | '.join(f'{d[:22]} {g[a, b, d]}' for d in SHORT if (a, b, d) in g))
    print('\nnoise')
    for d in dict.fromkeys(x['drive'] for x in r['noise']):
        for c in (.6, 2.06, 4.7):
            k = [x for x in r['noise'] if x['drive'] == d and x['codes'] == c]
            print(' ', d, c, 'of', len(k), 'task', sum(bool(x.get('task')) for x in k), 'strict', sum(bool(x.get('screen')) for x in k), 'without strong shake', len([x for x in k if x['test'] != 'shake_strong']), sum(bool(x.get('task')) for x in k if x['test'] != 'shake_strong'), sum(bool(x.get('screen')) for x in k if x['test'] != 'shake_strong'))
    print('\nafter a 1 m/s hit')
    for x in r['grid']:
        if x['test'] == 'hit' and x['drive'] in SHORT and x['ok']:
            print(x['joint'].ljust(16), x['drive'].ljust(33), 'first %.0f/%.0f N second %.0f/%.0f N settle %.0f/%.0f ms hand %.0f um' % (x['peak_n'], x['peak_ideal_n'], x['second_n'], x['second_ideal_n'], x['settle_ms'], x['settle_ideal_ms'], x['hand_um']))
    print('\nstiff')
    for x in r['stiff']:
        print(x['joint'].ljust(12), x['drive'].ljust(33), x['best_hz'], x.get('hum_pct'), x.get('knock_mrad'), x.get('stiffness_nm_rad'))
    print('\nwaves', w['trials'])
    for x in w['counts']:
        if x['rotor_scale'] == 1 or 'damped' in x['wall']:
            print(x['rotor_scale'], x['joint'].ljust(19), x['wall'].ljust(12), x['mode'].ljust(10), x['passed'])
    s = shaker(w['rows'])
    for c in ('vibrate', 'collision'):
        print(c, 'outside torque over held torque:', {k[2]: round(v[1], 1) for k, v in s.items() if k[0] == c and k[1] == 'fast_full'})
        for m in ('before1', 'rapid1', 'late_full', 'fast_full'):
            print('  error/outside %', m, {k[2]: round(100 * v[0], 2) for k, v in s.items() if k[:2] == (c, m)})
    print('\nreproduced', p['rows'], p['verdicts_differing'], p['worst_relative_difference'], {k: v['total'] for k, v in p['scores'].items()}, p['committed_full'])


if __name__ == '__main__':
    main()
