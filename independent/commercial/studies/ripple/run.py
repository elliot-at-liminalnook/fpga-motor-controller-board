"""Every table in RIPPLE.md. Writes results.json and grid.csv here.
Run: bin/light python3 -m studies.ripple.run      (about 20 s, one thread, from independent/commercial)"""
import csv, json, math
import numpy as np
from . import ripple as r

F = r.FREQS
SHOWN = ('EC4pole30', 'M8325s', 'MAD8318', 'H', 'mj5208', 'be8108', 'N34', 'GBM5208')
IRON = ('M8325s', 'MAD8318', 'mj5208', 'be8108')          # outrunners with a core-loss figure
IRONLESS = (('STM51-4Y', 10000), ('STM51-4Y', 4000), ('STM51-8Y', 5000), ('STM51-8Y', 4000))
CHOKE = 33e-6
# kec and full-scale flux density: Table 6 and section IV of the same paper. Sheet permeability 2000 was chosen before this comparison.
# published points read from the plots, Tornello et al. 2024, doi 10.1109/OJIA.2024.3430861, Figs 7(b) and 9(b), +/-0.3 W/kg
TORNELLO = {'fsw_khz': [10, 25, 100, 200], 'FeSi 0.5 mm, 1.0 T, 200 Hz': {'ac': 19.8, 'pwm': [24.0, 22.9, 21.3, 20.9], 'args': (.00026, 200, 1.0, 1.6), 'd': .5e-3},
            'FeCo 0.35 mm, 1.5 T, 200 Hz': {'ac': 9.75, 'pwm': [12.65, 11.95, 11.3, 10.9], 'args': (.000062, 200, 1.5, 2.2), 'd': .35e-3}}


def board_for(m):
    return 'c1' if m['i_cont'] < 9 else 'x1'


def point(m, f, rpm, share=1., bus=None, l_ext=0., board=None):
    bus = bus or m['bus']; iq = m['i_cont'] * share
    v = abs(r.vneed({**m, 'l': m['l'] + l_ext}, rpm, iq, bus)[0]); v = min(v, bus / math.sqrt(3) * .9999)
    x = r.motor_ripple(m, f, v, bus, l_ext); B = r.budget(m)
    b = board or board_for(m); cond, sw = r.drive_loss(b, f, bus, iq)
    d = dict(f_khz=f / 1e3, rpm=rpm, bus=bus, v_share=v / (bus / math.sqrt(3)), i_rms=x['i_rms'], i_pp=x['i_pp'], cu_w=x['cu_w'], fe_w=x['fe_w'], fe_max_w=x['fe_max_w'],
             drive=b, drive_cond_w=cond, drive_sw_w=sw)
    for k in ('low', 'mid', 'high'):
        d[f'torque_left_{k}'] = math.sqrt(max(0, 1 - x[k] / B)); d[f'rise_k_{k}'] = x[k] * m['rth'] if m['rth'] else None
    base = r.base_iron(m, rpm); d['base_iron_w'] = base; d['core_known'] = x['core_known']
    d['torque_left_with_base'] = None if base is None else math.sqrt(max(0, 1 - (base + x['mid']) / B)); d['torque_left_base_only'] = None if base is None else math.sqrt(max(0, 1 - base / B))
    d['nm_lost_mid'] = m['kt'] * m['i_cont'] * (1 - d['torque_left_mid'])
    return d


def exact(m, f, rpm, iq, bus=None, l_ext=0.):
    """Ripple copper heat with winding resistance included. Used for every ironless number: the simple method
    ignores resistance and reads 3% high on the 4.5 uH winding, 27% high on the 18 uH one at 24 kHz."""
    return r.cycle({**m, 'l': m['l'] + l_ext}, f, rpm, iq, bus)['ripple_w']


def torque(m, f, rpm, budget, usable=1., bus=None, l_ext=0.):
    """Most torque whose mean-current heat plus ripple heat fits the budget and whose voltage fits the drive.
    0.0 means none; None means the voltage or the ripple heat already fails at almost no current."""
    ml = {**m, 'l': m['l'] + l_ext}; bus = bus or m['bus']; top = math.sqrt(budget / 1.5 / m['r'])
    def ok(iq): return r.share(ml, rpm, iq, bus, f) <= usable and 1.5 * m['r'] * iq * iq + exact(m, f, rpm, iq, bus, l_ext) <= budget
    if r.share(ml, rpm, 0., bus, f) > usable: return None
    if ok(top): return top * m['kt']
    if not ok(1e-3): return 0.
    lo, hi = 1e-3, top
    for _ in range(9):
        q = (lo + hi) / 2; lo, hi = (q, hi) if ok(q) else (lo, q)
    return lo * m['kt']


# Stock drives: usable share of the bus at each switching rate, bus V to try, highest electrical Hz (None: no figure found).
# moteus n1/x1: 54 V is the maker's ABSOLUTE maximum, so it leaves nothing for braking. docs/reference/hardware.md, limits.md:38.
# ODrive: data-sheet modulation depth 78% and 99%; 24 kHz and the ~1000-1200 Hz practical limit are its engineer's forum posts.
# VESC 6: 0.95 is the default l_max_duty (0.99 allowed); 200e3 electrical rpm, hw_60_core.h:439-442. Default limit is 100e3.
# Novanta: "Maximum DC Bus voltage utilization" on each product page. The rates are fixed steps, not a range.
MOT_F = np.arange(15e3, 60.1e3, 1e3)
STOCK = {**{f'moteus gain {g}': dict(use={f: r.max_ratio(f, g) for f in MOT_F}, bus=(24., 36., 48., 54.), fe=4000.) for g in (20, 10, 5)},
         'ODrive S1': dict(use={24e3: .78}, bus=(24., 36., 48.), fe=1200.), 'ODrive Pro': dict(use={24e3: .99}, bus=(24., 36., 48.), fe=1200.),
         'VESC 6': dict(use={15e3: .95, 20e3: .95, 25e3: .95, 30e3: .95}, bus=(24., 36., 48.), fe=200e3 / 60),
         'Everest S': dict(use={10e3: .9973, 20e3: .9955, 50e3: .9904, 100e3: .9525}, bus=(24., 36., 48.), fe=None),
         'Capitan': dict(use={20e3: .995, 50e3: .989, 100e3: .9795, 200e3: .96}, bus=(24., 36., 48.), fe=None),
         'Denali': dict(use={20e3: .993, 50e3: .985, 100e3: .925, 200e3: .781}, bus=(24., 36., 48.), fe=None)}


def stock(m, rpm, name, bus, l_ext=0.):
    """What the motor can do on this drive. At each current the fastest rate that still reaches the voltage is
    chosen, because ripple heat always falls with rate; the largest current inside the heat budget is then found."""
    d = STOCK[name]; fe = m['pp'] * rpm / 60; ml = {**m, 'l': m['l'] + l_ext}
    if d['fe'] and fe > d['fe']: return dict(runs=False, why=f"{fe:.0f} Hz electrical, limit {d['fe']:.0f}")
    def rate(iq): return max((f for f, u in d['use'].items() if r.share(ml, rpm, iq, bus, f) <= u), default=None)
    if rate(0.) is None: return dict(runs=False, why=f"wants {r.share(ml, rpm, 0., bus):.0%} of the bus with no load")
    def most(budget):
        def ok(iq): f = rate(iq); return f is not None and 1.5 * m['r'] * iq * iq + exact(m, f, rpm, iq, bus, l_ext) <= budget
        lo, hi = 1e-3, math.sqrt(budget / 1.5 / m['r'])
        if ok(hi): return hi
        if not ok(lo): return 0.
        for _ in range(9):
            q = (lo + hi) / 2; lo, hi = (q, hi) if ok(q) else (lo, q)
        return lo
    f = rate(m['i_cont'])
    return dict(runs=True, f_khz=f and f / 1e3, ripple_w=f and exact(m, f, rpm, m['i_cont'], bus, l_ext), nm_rated=most(r.budget(m)) * m['kt'], nm_mounted=most(m['mounted_w']) * m['kt'])


def ironless():
    """Everything the report says about the one ironless motor. Exact method throughout."""
    out = {'choke_uh': 1e6 * CHOKE, 'by_rate': [], 'stock': [], 'choke_peak_nm': {}}
    for k, rpm in IRONLESS:
        m = r.MOTORS[k]; row = dict(motor=k, rpm=rpm, electrical_hz=m['pp'] * rpm / 60, bus_share=r.share(m, rpm, m['i_cont'], 48.), budget_w=r.budget(m), rows=[])
        for f in (24e3, 30e3, 60e3, 100e3, 200e3):
            for le in (0., CHOKE):
                row['rows'].append(dict(f_khz=f / 1e3, choke=bool(le), ripple_w=exact(m, f, rpm, m['i_cont'], 48., le), nm_rated=torque(m, f, rpm, r.budget(m), l_ext=le), nm_mounted=torque(m, f, rpm, m['mounted_w'], l_ext=le)))
        out['by_rate'].append(row)
        for n, d in STOCK.items():
            for bus in d['bus']:
                for le in (0., CHOKE): out['stock'].append(dict(motor=k, rpm=rpm, drive=n, bus=bus, choke=bool(le), **stock(m, rpm, n, bus, le)))
    m = r.MOTORS['STM51-4Y']
    for n, sat in (('Vishay IHLP6767GZ', 9.), ('Codaca CPD3119', 21.5), ('Codaca CPEX4141L', 54.)): out['choke_peak_nm'][n] = min(1.04, sat * m['kt'])
    return out


def best_rate(m, rpm, load, board, iron):
    """Rate with least motor plus drive-switching heat, and what missing it costs."""
    fs = np.arange(10e3, 101e3, 1e3); v = abs(r.vneed(m, rpm, m['i_cont'] * load)[0]); t = []
    for f in fs:
        x = r.motor_ripple(m, f, v); t.append(x['cu_w'] + iron * x['fe_w'] + r.drive_loss(board, f, m['bus'], m['i_cont'] * load)[1])
    j = int(np.argmin(t)); at = lambda k: float(t[int(k - 10)] - t[j])
    return dict(khz=float(fs[j] / 1e3), watts=float(t[j]), extra_w={k: at(k) for k in (15, 24, 30, 60, 100)}, within_1w=[float(fs[i] / 1e3) for i in (lambda q: (q[0], q[-1]))(np.flatnonzero(np.array(t) <= t[j] + 1))])


def worst_rpm(m):
    """Speed at which ripple copper is largest without running out of bus, unloaded."""
    return m['bus'] / math.sqrt(3) * .97 / (m['pp'] * r.flux(m)) * 30 / math.pi


def main():
    out = {'label': 'our simulation and arithmetic; drive loss is a reimplementation of the maker\'s fitted model',
           'command': 'bin/light python3 -m studies.ripple.run', 'grid': [], 'motors': {}}
    for k in SHOWN:
        m = r.MOTORS[k]; rc = r.core_resistance(m)
        out['motors'][k] = dict(cls=m['class'], core_ohm=rc, budget_w=r.budget(m), top_rpm=worst_rpm(m), rise_rated_k=r.budget(m) * m['rth'] if m['rth'] else None)
        for name, rpm, sh in (('hold', 0, 1.), ('work', m['rpm'], 1.), ('top', worst_rpm(m), .05)):
            for f in F:
                d = point(m, f, rpm, sh); o = r.output_ripple(m, f, d['i_pp'])
                out['grid'].append(dict(motor=k, case=name, **d, **o))
    # best rate for motor plus drive: drive size, load and doubled iron loss all move it
    out['best'] = [dict(motor=k, board=b, load=l, iron=q, **best_rate(r.MOTORS[k], r.MOTORS[k]['rpm'], l, b, q))
                   for k in IRON for b in (('c1', 'n1', 'x1') if r.MOTORS[k]['i_cont'] < 20 else ('n1', 'x1')) for l in (1., .5) for q in (1, 2)]
    # fixes
    fx = out['fixes'] = []
    for k, f, bus in (('M8325s', 15e3, None), ('MAD8318', 15e3, None), ('EC4pole30', 30e3, None)):
        m = r.MOTORS[k]; rpm = m['rpm']; row = lambda name, d, extra=0.: fx.append(dict(motor=k, fix=name, f_khz=d['f_khz'], motor_w=d['cu_w'] + d['fe_w'], cu_w=d['cu_w'], share_of_budget=(d['cu_w'] + d['fe_w']) / r.budget(m), inductor_w=extra, drive_sw_w=d['drive_sw_w']))
        row('none', point(m, f, rpm)); row('60 kHz', point(m, 60e3, rpm)); row('100 kHz', point(m, 100e3, rpm))
        if k == 'M8325s': row('+10 uH, 2 mohm', point(m, f, rpm, l_ext=10e-6), 1.5 * .002 * m['i_cont']**2)
        elif k == 'EC4pole30': row('+10 uH, 2 mohm', point(m, f, rpm, l_ext=10e-6), 1.5 * .002 * m['i_cont']**2)
        need = abs(r.vneed(m, rpm, m['i_cont'])[0]) * math.sqrt(3) / .92
        if need < m['bus']:
            row(f'bus {need:.0f} V', point(m, f, rpm, bus=need))
            t = m['bus'] / need; row(f'{t:.2f}x turns', point(r.rewind(m, t), f, rpm))
    out['l_min_uh_times_a'] = {f'{b:.0f} V': {f'{f/1e3:.0f} kHz': 1e6 * r.l_min(f, b, 1.) for f in F} for b in (24, 36, 48)}
    out['l_i_product'] = {k: 1e6 * r.MOTORS[k]['l'] * r.MOTORS[k]['i_cont'] for k in (*SHOWN, 'STM51-8Y', 'STM51-4Y')}
    # accuracy
    ac = out['accuracy'] = []
    for k in ('M8325s', 'H', 'mj5208', 'EC4pole30', 'STM51-8Y', 'STM51-4Y'):
        m = r.MOTORS[k]
        for f in F:
            c = r.cycle(m, f, m['rpm'], m['i_cont'])
            ac.append(dict(motor=k, f_khz=f / 1e3, centre_sample_error_ma=1e3 * (c['sampled_iq'] - c['iq']), per_100ns_ma=1e3 * r.timing_error(m, m['rpm']), ripple_w=c['ripple_w'], peak_a=c['peak']))
    out['noise_ma'] = {f'{f/1e3:.0f} kHz': 1e3 * .36 * math.sqrt(2 / 3) * math.sqrt(2 * 90 / f) for f in (7.5e3, 15e3, 20e3, 30e3, 60e3, 100e3)}
    out['usable_bus'] = {f'gain {g}': {f'{f/1e3:.0f} kHz': r.max_ratio(f, g) for f in F if 15e3 <= f <= 60e3} for g in r.SETTLE}
    out['ironless'] = ironless()
    out['rate_gain'] = {k: {f'{f/1e3:.0f} kHz': dict(torque_left=d['torque_left_mid'], with_measured_drag=d['torque_left_with_base'], drive_sw_w=d['drive_sw_w'], nm=d['torque_left_mid'] * r.MOTORS[k]['kt'] * r.MOTORS[k]['i_cont'], nm_with_drag=None if d['torque_left_with_base'] is None else d['torque_left_with_base'] * r.MOTORS[k]['kt'] * r.MOTORS[k]['i_cont'])
                        for f in (15e3, 30e3, 60e3, 100e3) for d in [point(r.MOTORS[k], f, r.MOTORS[k]['rpm'])]} for k in SHOWN if point(r.MOTORS[k], 15e3, r.MOTORS[k]['rpm'])['core_known']}
    out['tone_at_carrier'] = {}   # ripple current at the carrier itself (audible below about 20 kHz) against all ripple, 15 kHz
    for k in ('M8325s', 'mj5208'):
        m = r.MOTORS[k]
        for c, rpm in (('hold', 0), ('work', m['rpm'])):
            w = r.wave(abs(r.vneed(m, rpm, m['i_cont'])[0]), m['bus']); u = m['bus'] / 15e3 / m['l']
            out['tone_at_carrier'][f'{k}/{c}'] = dict(at_f_a=w['at_f'] * u, at_2f_a=w['at_2f'] * u, all_a=w['rms'] * u)
    # iron-loss trend check
    ex = out['iron_check'] = {}
    for k, t in TORNELLO.items():
        if k == 'fsw_khz': continue
        e = np.array(t['pwm']) - t['ac']
        pr = np.array([r.core_check(*t['args'], 1e3 * f, t['d']) for f in TORNELLO['fsw_khz']])
        ex[k] = dict(predicted_w_kg=pr.round(2).tolist(), measured_over_predicted=(e / pr).round(2).tolist(), excess_w_kg=e.round(2).tolist(), relative_to_10khz=(e / e[0]).round(2).tolist(), percent_over_sine=(100 * e / t['ac']).round(1).tolist())
    ex['our skin factor, 0.20 mm'] = [round(r.skin(2e3 * f) / r.skin(20e3), 2) for f in TORNELLO['fsw_khz']]
    # drive-loss comparison with the maker's table
    out['drive_check'] = [dict(board=b, khz=f / 1e3, amps=i, model_w=sum(r.drive_loss(b, f, 36, i)), table_w=float(r.mpat_loss(b, f, 36, i))) for b, i in (('c1', 7), ('n1', 15), ('x1', 20)) for f in (15e3, 30e3, 60e3)]
    (r.HERE / 'results.json').write_text(json.dumps(out, indent=1) + '\n')
    with open(r.HERE / 'grid.csv', 'w', newline='') as h:
        w = csv.DictWriter(h, list(out['grid'][0]), lineterminator='\n'); w.writeheader()
        w.writerows([{k: (f'{v:.5g}' if isinstance(v, float) else v) for k, v in g.items()} for g in out['grid']])
    return out


if __name__ == '__main__':
    o = main()
    print('motor       case  ' + ''.join(f'{f/1e3:>16.0f}k' for f in F))
    for k in SHOWN:
        for c in ('hold', 'work', 'top'):
            g = [x for x in o['grid'] if x['motor'] == k and x['case'] == c]
            print(f'{k:11s} {c:5s}' + ''.join(f"{x['i_rms']:5.2f}A{x['cu_w']:5.1f}+{x['fe_w']:4.1f}W" for x in g), f"v{g[0]['v_share']:.2f} fe_max {g[0]['fe_max_w']:.1f}")
    for x in o['best']: print(x)
    for x in o['ironless']['by_rate']:
        print({a: b for a, b in x.items() if a != 'rows'}); [print('   ', y) for y in x['rows']]
    for x in o['ironless']['stock']: print(x)
    for x in o['fixes']: print({a: (round(b, 3) if isinstance(b, float) else b) for a, b in x.items()})
    for x in o['accuracy']: print({a: (round(b, 2) if isinstance(b, float) else b) for a, b in x.items()})
    for k in ('motors', 'l_min_uh_times_a', 'l_i_product', 'noise_ma', 'usable_bus', 'iron_check', 'drive_check', 'rate_gain'): print(k, json.dumps(o[k])[:3000])
