"""Tables for docs/independent-commercial/CONTROLLERS.md, generated from results/*.json. SPDX-License-Identifier: MIT
    bin/light python3 -m studies.faceoff.report            # print
    bin/light python3 -m studies.faceoff.report write      # refresh the tables inside the document
"""
import math
import random
from bench import bm
from studies.faceoff import run, setups as su, timing as tm

MS = ('P', 'H', 'M83', 'mj5208')


def med(v):
    v = sorted(x for x in v if x is not None)
    return v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2 if v else math.nan


def sel(rows, **k):
    return [r for r in rows if all(r.get(a) == b for a, b in k.items())]


def errs(rows, key, what='err'):
    return [abs(r['cur'][key][what]) if r['cur'][key].get('live') else math.inf for r in rows]


def n(x, d=0):
    return 'off' if x == math.inf else '-' if x is None or x != x else f'{x:.{d}f}'


def md(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head), *['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]])


def ma(x):
    return n(1e3 * x if x not in (None, math.inf) else x, 1 if x is not None and x < .01 else 0)


def passes(r):
    c = r['cur']
    ok = lambda k, a, lim: c[k].get('live') and abs(c[k][a]) <= c[k][lim]
    return dict(mean=all(ok(k, 'err', 'lim') for k in ('hold/fine', 'hold/load')), turn=all(ok(k, 'err', 'lim') for k in ('turn/fine', 'turn/load')), fast=all(ok(k, 'err', 'lim') for k in ('fast/fine', 'fast/load')),
                wander=all(ok(k, 'band', 'band_lim') for k in ('hold/fine', 'hold/load', 'turn/fine', 'turn/load')))


def dyn(z):
    return [r for r in z if 'bw_load' in r]


def main_table(motor, tuning='tuned'):
    rows, conf, fine = [], run.load('confirm'), run.load('fine')
    for b in su.BOARDS:
        z = sel(conf, board=b, motor=motor, tuning=tuning)
        if not z:
            if tuning != 'long':
                rows.append([su.NAMES[b], 'supply too high for board'] + [''] * 11)
            continue
        d, f = dyn(z), sel(fine, board=b, motor=motor, tuning=tuning)
        y = sel(conf, board=b, motor='M83', tuning=tuning)
        rows.append([su.NAMES[b], ma(max(errs(z, 'hold/fine'))), ma(max(errs(z, 'turn/fine'))), ma(max(errs(z, 'fast/fine'))), ma(med(errs(z, 'hold/fine', 'band'))), ma(med(errs(z, 'turn/fine', 'band'))),
                     f"{sum(r.get('passed', 0) for r in f)}/{len(f)}", n(med([r['bw_load'] for r in d])), n(med([r['bw_rest'] for r in d])), n(min((r['pm_load'] or 0) for r in d)), n(100 * max(r['over'] for r in d)),
                     n(1e3 * (med([r['settle'] for r in d]) or math.nan), 1), n(1e6 * med([r['first'] for r in d])), ma(max(errs(y, 'turn/fine'))) if y else 'n/a'])
    return md(['Controller', 'Worst mean error, still (mA)', 'same, turning', 'same, fast', 'Wander, still (mA RMS)', 'same, turning', 'Small steps passed', 'Response, loaded (Hz)', 'Response, no load (Hz)', 'Margin (deg)', 'Overshoot (%)', 'Settle (ms)', 'First reaction (us)', 'Low-inductance motor M83: worst mean error, turning (mA)'], rows)


def pass_table(tuning):
    conf, fine, rows = run.load('confirm'), run.load('fine'), []
    for b in su.BOARDS:
        line = [su.NAMES[b]]
        for m in MS:
            z = sel(conf, board=b, motor=m, tuning=tuning)
            if not z:
                line.append('n/a')
                continue
            p, d, f = [passes(r) for r in z], dyn(z), sel(fine, board=b, motor=m, tuning=tuning)
            t = lambda k: '%d' % sum(bool(x[k]) for x in p)
            dy = sum(bool(r['bw_load'] and r['bw_load'] >= 1000 and (r['pm_load'] or 0) >= 45 and r['over'] <= .15) for r in d)
            line.append(f"{t('mean')}/{t('turn')}/{t('fast')}/{t('wander')} of {len(z)}, {dy} of {len(d)}")
        rows.append(line)
    return md(['Controller', *MS], rows)


def cross(xs, ys, lim):
    """First crossing by straight-line interpolation of log noise. '<' if already over at the smallest."""
    if ys[0] > lim:
        return f'<{xs[0]:g}'
    for a, b, p, q in zip(xs, xs[1:], ys, ys[1:]):
        if q > lim:
            return f'{math.exp(math.log(a) + (math.log(b) - math.log(a)) * (lim - p) / (q - p)):.1f}'
    return f'>{xs[-1]:g}'


def noise_table():
    data, rows = run.load('noise'), []
    for b in su.BOARDS:
        line = [su.NAMES[b]]
        for m in ('P', 'M83', 'mj5208'):
            for fix in (0, 1):
                z = sel(data, board=b, motor=m, fix=fix)
                if not z:
                    line.append('n/a' if not su.usable(b, m) else 'built in')
                    continue
                y = [med([r['band_hold'] for r in sel(z, noise=x)]) for x in run.NOISE]
                c, k = cross(run.NOISE, y, bm.MOTORS[m]['band_a']), 1e3 * z[0]['code_a']
                line.append(f"{c} ({c[0] if c[0] in '<>' else ''}{float(c.strip('<>')) * k:.0f} mA)")
        rows.append(line)
    return md(['Controller', 'P', 'P, averaged', 'M83', 'M83, averaged', 'mj5208', 'mj5208, averaged'], rows)


def step_noise_table():
    data, rows = run.load('noise'), []
    for b in su.BOARDS:
        line = [su.NAMES[b]]
        for m in ('P', 'M83', 'mj5208'):
            z = [r for r in sel(data, board=b, motor=m, fix=0) if 'step_pass' in r]
            if not z:
                line.append('n/a')
                continue
            good = [x for x in run.NOISE if all(r['step_pass'] for r in sel(z, noise=x))]
            line.append('none' if not good else f'{good[0]:g} to {good[-1]:g}' if good[-1] < run.NOISE[-1] or good[0] > run.NOISE[0] else 'all')
        rows.append(line)
    return md(['Controller', 'P, 5 mA', 'M83, 50 mA', 'mj5208, 50 mA'], rows)


def fix_table(m):
    data, rows = run.load('fixes'), []
    for b in su.BOARDS:
        for f, name in (('none', 'none, 35 K warmer'), ('zero', 'zero retaken warm'), ('fraction', 'zero kept to a fraction of a code'), ('average', '8 readings averaged'), ('gain', 'higher amplifier gain'), ('timing', 'reading moved'), ('encoder', 'encoder table'), ('deadtime', 'dead-time correction'), ('all', 'all of these')):
            z = sel(data, board=b, motor=m, fix=f)
            if not z:
                continue
            d = dyn(z)
            rows.append([su.NAMES[b] if f == 'none' else '', name, ma(med(errs(z, 'hold/fine'))), ma(med(errs(z, 'turn/fine'))), ma(med(errs(z, 'hold/fine', 'band'))), ma(med(errs(z, 'turn/fine', 'band'))), n(med([r['bw_rest'] for r in d])) if d else ''])
    return md(['Controller', 'Change', 'Typical error, still (mA)', 'turning', 'Wander, still', 'turning', 'Response, no load (Hz)'], rows)


def fix_short(m):
    """Before -> after for the change that addresses each miss."""
    data, rows = run.load('fixes'), []
    for b in su.BOARDS:
        get = lambda f, k, w: med(errs(sel(data, board=b, motor=m, fix=f), k, w)) if sel(data, board=b, motor=m, fix=f) else None
        if get('none', 'hold/fine', 'err') is None:
            continue
        bw = lambda f: med([r['bw_rest'] for r in dyn(sel(data, board=b, motor=m, fix=f))]) if sel(data, board=b, motor=m, fix=f) else None
        arrow = lambda f, k, w: f"{ma(get('none', k, w))} to {ma(get(f, k, w))}" if get(f, k, w) is not None else f"{ma(get('none', k, w))}, no change needed"
        last = lambda k, w: ma(get('all', k, w)) if get('all', k, w) is not None else '-'
        rows.append([su.NAMES[b], arrow('zero', 'hold/fine', 'err'), arrow('timing', 'turn/fine', 'err') if b != 'sfoc' else f"{ma(get('none', 'turn/fine', 'err'))}, waiting cannot help", arrow('average', 'hold/fine', 'band'), arrow('encoder', 'turn/fine', 'band'),
                     f"{n(bw('none'))} to {n(bw('deadtime'))}" if bw('deadtime') else f"{n(bw('none'))}, built in", ' / '.join((last('hold/fine', 'err'), last('turn/fine', 'err'), last('hold/fine', 'band'), last('turn/fine', 'band')))])
    return md(['Controller', 'Error, still: zero retaken warm', 'Error, turning: reading moved', 'Wander, still: average 8', 'Wander, turning: encoder table', 'No-load response (Hz): dead-time correction', 'All changes: errors still / turning, wander still / turning'], rows)


def tuning_table():
    conf, rows = run.load('confirm'), []
    for b in su.BOARDS:
        line = [su.NAMES[b]]
        for m in ('mj5208', 'P'):
            y = [dyn(sel(conf, board=b, motor=m, tuning=t)) for t in ('maker', 'tuned')]
            line += [' to '.join(n(med([r['bw_load'] or 100 for r in z])) for z in y), ' to '.join(n(min((r['pm_load'] or 0) for r in z)) for z in y)]
        rows.append(line)
    return md(['Controller', 'mj5208: response (Hz), maker to best setting', 'margin (deg)', 'P: response (Hz)', 'margin (deg)'], rows)


def boot(v, reps=2000):
    g = random.Random(5)
    m = sorted(sum(g.choice(v) for _ in v) / len(v) for _ in range(reps))
    return sum(v) / len(v), m[int(.025 * reps)], m[int(.975 * reps)]


def matched_table(m):
    data, rows = run.load('matched'), []
    ref = {r['unit']: r for r in sel(data, board='Revision E law', motor=m)}
    for b in su.MATCH:
        z = sel(data, board=b, motor=m)
        d = dyn(z)
        pair = lambda k, w: boot([1e3 * (abs(r['cur'][k][w]) - abs(ref[r['unit']]['cur'][k][w])) for r in z if r['cur'][k].get('live')]) if any(r['cur'][k].get('live') for r in z) else (math.nan,) * 3
        ci = lambda t: '-' if b == 'Revision E law' else f'{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}]'
        rows.append([b, ma(med(errs(z, 'hold/fine'))), ma(med(errs(z, 'turn/fine'))), ma(med(errs(z, 'hold/fine', 'band'))), ma(med(errs(z, 'turn/fine', 'band'))), ci(pair('hold/fine', 'err')), ci(pair('turn/fine', 'band')), n(med([r['bw_load'] for r in d])), n(med([r['bw_rest'] for r in d])), n(min(r['pm_load'] or 0 for r in d))])
    return md(['Control code', 'Typical error, still (mA)', 'turning', 'Wander, still', 'turning', 'Error, still, minus Revision E (mA) [95%]', 'Wander, turning, minus Revision E (mA) [95%]', 'Response, loaded (Hz)', 'no load', 'Margin (deg)'], rows)


def pair_table():
    """Same simulated unit under both controllers: bought drive minus Revision E e77d0b5, mean and 95 % interval over units."""
    conf, rows = run.load('confirm'), []
    for b in su.BOARDS:
        if b == 'reve_new':
            continue
        line = [su.NAMES[b]]
        for m in ('mj5208', 'M83'):
            z, ref = sel(conf, board=b, motor=m, tuning='tuned'), {r['unit']: r for r in sel(conf, board='reve_new', motor=m, tuning='tuned')}
            for k, w in (('hold/fine', 'err'), ('turn/fine', 'err'), ('hold/fine', 'band')):
                t = boot([1e3 * (abs(r['cur'][k][w]) - abs(ref[r['unit']]['cur'][k][w])) for r in z]) if z else None
                line.append(f'{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}]' if t else 'n/a')
        rows.append(line)
    return md(['Minus Revision E, e77d0b5 (mA)', 'mj5208 error, still', 'mj5208 error, turning', 'mj5208 wander', 'M83 error, still', 'M83 error, turning', 'M83 wander'], rows)


def joint_table():
    import json
    rows = []
    d = json.loads((run.RES / 'joints.json').read_text())['rows']
    f = lambda x: '-' if x is None else f'{1e3 * x:.1f}' if abs(x) < .0995 else f'{1e3 * x:.0f}'
    for gear, m in dict.fromkeys((r['gear'], r['motor']) for r in d):
        z = [r for r in d if (r['gear'], r['motor']) == (gear, m)]
        pick = {r['board']: r for r in z}
        old = [r for b, r in pick.items() if b[:4] != 'reve']
        new = pick['reve_new']
        from studies.faceoff.joints import convert
        after = [max(errs(sel(run.load('fixes'), board=b, motor=m, fix='all'), k)[u] for k in ('hold/fine', 'turn/fine') for u in range(4)) for b in pick if b[:4] != 'reve']
        after = [convert(gear, m, a, 0)[0] for a in after]
        g = lambda k: f"{f(min(r[k] for r in old))} to {f(max(r[k] for r in old))}"
        rows.append([f"{z[0]['joint']}, {m}", g('worst_hold_nm'), g('worst_turn_nm'), g('warm_nm'), g('wander_nm'), f'{f(min(after))} to {f(max(after))}', f"{f(max(new['worst_turn_nm'], new['worst_hold_nm']))} / {f(new['warm_nm'])}", f"{f(z[0]['friction_light_nm'])} / {f(z[0]['friction_work_nm'])}"])
    return md(['Joint', 'Bought drives: worst error, still (mN.m)', 'turning', '35 K warmer', 'wander', 'after all cheap changes', 'Revision E, e77d0b5: worst cold / 35 K warmer', 'Friction, unloaded / working'], rows)


def large_table():
    data, rows = run.load('large'), []
    for b in su.BOARDS:
        line = [su.NAMES[b]]
        for m in ('M83', 'mj5208'):
            for t in (0, 1):
                z = sel(data, board=b, motor=m, table=t)
                line.append('n/a' if not z else f"{100 * med([r['torque_frac'] for r in z]):.0f}%" if all(r['cur'].get('live') for r in z) else 'off')
        rows.append(line)
    return md(['Controller', 'M83', 'M83, table', 'mj5208', 'mj5208, table'], rows)


def signed(z, key):
    v = [1e3 * r['cur'][key]['err'] for r in z if r['cur'][key].get('live')]
    return f'{max(v, key=abs):+.0f}' if len(v) == len(z) and v else 'off'


def instant_table():
    """What each board's reading instant and lag probably are, and what the coast test found."""
    data, rows = run.load('delay'), []
    for b in ('c1', 'n1', 'x1', 'vesc6', 'edu', 'odrive', 'sfoc'):
        p = run.picks()[b]
        g = p.get('M83', p['mj5208']).get('csa_gain', su.BOARDS[b]['gain'])
        z = [r['delay_ns'] for r in data if r['board'] == b and r['gain'] == g and r['stream'] == 'confirmation']
        us = lambda v: ' / '.join(f'{x / 1e3:.2f}' for x in v)
        rows.append([su.NAMES[b], f'{g:.0f}', us(tm.CAPTURE[b]), us([tm.lag_ns(b, g, c) for c in (0, 1, 2)]), us([tm.late_ns(b, g, c) for c in (0, 1, 2)]), f'{min(z) / 1e3:.2f} to {max(z) / 1e3:.2f}' if z else 'not run'])
    return md(['Board', 'Amplifier gain', 'Reading taken after the PWM centre (us): least / likely / most', 'Lag of driver, amplifier and filter (us)', 'Reading too old by (us)', 'Extra delay the coast test found (us)'], rows)


def clock_table():
    data, rows = run.load('clock'), []
    for b in ('c1', 'n1', 'x1', 'vesc6', 'odrive', 'reve', 'reve_new'):
        f = lambda c, l, v: signed(sel(data, board=b, case=c, lead_ns=l, moved=v), 'turn/fine') if sel(data, board=b, case=c, lead_ns=l, moved=v) else '-'
        rows.append([su.NAMES[b], f(0, 0, 0), f(1, 0, 0), f(2, 0, 0), f(1, 350, 0), f(1, 1000, 0), f(1, 0, 1), f(1, 350, 1), f(1, 1000, 1)])
    return md(['Controller', 'Least lag', 'Likely lag', 'Most lag', 'Likely, shunt lead 0.35 us', 'Likely, shunt lead 1 us', 'Likely, reading moved', 'lead 0.35 us, moved', 'lead 1 us, moved'], rows)


def load_table():
    """Before and after all changes, small and large current, both speeds; and units inside the limit at both currents."""
    data, rows = run.load('fixes'), []
    for b in ('c1', 'n1', 'x1', 'vesc6', 'odrive', 'reve'):
        z = {f: sel(data, board=b, motor='M83', fix=f) for f in ('none', 'all')}
        good = lambda k: f"{sum(bool(passes(r)[k]) for r in z['all'])} of {len(z['all'])}"
        rows.append([su.NAMES[b]] + [f"{ma(med(errs(z['none'], k)))} to {ma(med(errs(z['all'], k)))}" for k in ('turn/fine', 'turn/load', 'fast/fine', 'fast/load')] + [good('turn'), good('fast')])
    return md(['Controller', '96 rad/s, 50 mA', '96 rad/s, 12 A', '192 rad/s, 50 mA', '192 rad/s, 12 A', 'Units inside the limit after, 96 rad/s', 'same, 192 rad/s'], rows)


def matched_load_table():
    data, rows = run.load('matched'), []
    ref = {r['unit']: r for r in sel(data, board='Revision E law', motor='M83')}
    for b in su.MATCH:
        z = sel(data, board=b, motor='M83')
        line = [b]
        for k in ('hold/load', 'turn/load', 'fast/load'):
            t = boot([1e3 * (abs(r['cur'][k]['err']) - abs(ref[r['unit']]['cur'][k]['err'])) for r in z])
            line += [ma(med(errs(z, k))), '-' if b == 'Revision E law' else f'{t[0]:+.0f} [{t[1]:+.0f}, {t[2]:+.0f}]']
        rows.append(line)
    return md(['Control code, 12 A', 'Typical error, still (mA)', 'minus Revision E [95%]', 'turning', 'minus Revision E [95%]', 'fast', 'minus Revision E [95%]'], rows)


def tables():
    return {'instants': instant_table(), 'clock': clock_table(), 'load M83': load_table(), 'fix M83': fix_short('M83'), 'main': main_table('mj5208'), 'pass': pass_table('tuned'), 'matched M83': matched_table('M83'),
            'matched load': matched_load_table(), 'noise': noise_table(), 'joints': joint_table(), 'large': large_table()}


def longer():
    """Printed, not in the document."""
    return {'pairs': pair_table(), 'steps': step_noise_table(), 'tuning': tuning_table(), 'matched mj5208': matched_table('mj5208'), 'fix P': fix_short('P'), 'fix mj5208': fix_short('mj5208'), 'main M83': main_table('M83'), 'M83, long dead time': main_table('M83', 'long')}


def fill(text):
    """Replace what stands between <!-- table NAME --> and <!-- end --> with today's table."""
    import re
    t = tables()
    return re.sub(r'(<!-- table ([^>]+?) -->\n).*?(<!-- end -->)', lambda m: m[1] + t[m[2]] + '\n' + m[3], text, flags=re.S)


if __name__ == '__main__':
    import sys
    from pathlib import Path
    if sys.argv[1:] == ['write']:
        p = Path(__file__).resolve().parents[4] / 'docs' / 'independent-commercial' / 'CONTROLLERS.md'
        p.write_text(fill(p.read_text()))
        raise SystemExit
    for k, v in {**tables(), **longer()}.items():
        print(f'\n## {k}\n{v}')
