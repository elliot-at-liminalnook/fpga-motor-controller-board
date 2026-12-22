"""The chosen settings, all at once, on the chosen motors. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.package.runs PART JOINT      (from independent/commercial) -> runs.json
    PART: confirm brakehard weaken rise limits normal burst regen silence coast encoder brake deadclamp hotstart          JOINT: heavy arm

VENDOR CODE EXECUTED: moteus control firmware (x1 and n1 builds) inside the shared bench. OUR SIMULATION: motor, gears, load, supply, brake and
supervisor. Machinery is reused from studies/faults; only the joints and settings are replaced, in this process.
"""
import copy, json, math, sys, time
import numpy as np
from bench import bm
from studies.faults import defend as df, joints as jt, limits, matrix as mx, nuisance as nu
from studies.package import spec, sweep
HERE = spec.HERE; WHO = 'moteus set up'


def half(m, at):
    """One-number saturation that gives the catalogue torque at `at` amperes."""
    if m['sat'][0] == 'half': return m['sat'][1]
    k = m['kt'] * at / sweep.gf.torque(m, at) - 1; return at / math.sqrt(k) if k > 1e-9 else math.inf


def install():
    for n in ('heavy', 'arm'):
        c = spec.JOINT[n]; m = sweep.MOTORS[c['motor']]; J = jt.JOINTS[n]; L = (m['ld'] + m['lq']) / 2
        path = sweep.R_ON[c['board']] + .0014
        J.update(over={'motor': dict(pole_pairs=m['pp'], r_ohm=m['r'], l_h=L, ld_h=m['ld'], lq_h=m['lq'], kt_nm_a=m['kt'], **({'flux_half_a': half(m, c['i_max'])} if math.isfinite(half(m, c['i_max'])) else {})), 'bridge': {'rds_ohm': path}},
                 vbus=spec.FULL, gear=c['ratio'], rotor_j=m['j'], i_max=c['i_max'], r=m['r'] + path, l=L, kt=m['kt'], pp=m['pp'])
        J['j'] = sweep.JOB[n]['jl']; J['jt'] = J['j'] + m['j'] * c['ratio']**2; J['spec'] = spec.options(n, J['jt'])
        jt.LIMITS[n] = spec.ERR[n]
    jt.settings = lambda J, who, old=jt.settings: J['spec'] if 'spec' in J else old(J, who)
    jt.gains = lambda J, old=jt.gains: spec.motion(J['name'], J['jt']) if 'spec' in J else old(J)


install()
CLAMP = {'bus': {'clamp': {'on_v': spec.CLAMP_ON, 'off_v': spec.CLAMP_OFF, 'r_ohm': spec.CLAMP_OHM, 'delay_s': spec.CLAMP_DELAY}}}
UNITS = 8


def track(r, J, moving, sign=1.):
    t = r.tr['t']; ref = np.array([jt.reference(J, x, moving, sign)[0] for x in t]); k = t > .1; e = r.tr['thl'] - ref
    return float(np.abs(e[k]).max())


def normal(j):
    """Raising and lowering the full load: full and empty battery, then eight varied units (selection stream) with the supervisor watching."""
    J = jt.JOINTS[j]; out = {}
    for v in (spec.FULL, spec.EMPTY):
        for w, s in (('raising', 1.), ('lowering', -1.)):
            r = jt.run_many([jt.case(j, WHO, moving=True, sign=s, more={'bus': {'v': v}})], trace=True)[0]
            if not r.ok: raise RuntimeError(r.err)
            out[f'{j} | {w} | {v:.1f} V'] = dict(code=r['tele_fault'], error_deg=math.degrees(track(r, J, True, s)), i_peak_a=float(np.abs(r.tr['i_peak']).max()), iq_peak_a=float(np.abs(r.tr['iq']).max()), speed=float(np.abs(r.tr['wl']).max()), vbus_max=float(r.tr['vbus'].max()))
    import tempfile
    df.library(); df.library('tap'); cases = []
    with tempfile.TemporaryDirectory(dir=df.BUILD) as d:
        for i in range(UNITS):
            for s in (1., -1.):
                u, sensor = nu.unit('selection', i, j); u['mech']['load'].pop('torque_nm'); u['motor'].pop('theta0_rad'); k = len(cases)
                c = bm.merge(jt.case(j, WHO, moving=True, sign=s, more=bm.merge(df.braked(J), u)), {}); c = bm.merge(c, df.tap(c, d, k)); cases.append(bm.merge(c, df.supervisor(J, d, k, True, False, df.QUICK, df.HELD, sign=s, link=df.LINK, sensor=sensor)))
        rs = jt.run_many(cases, trace=True); logs = [df.log(d, k) for k in range(len(rs))]
    out[f'{j} | varied units with supervisor'] = dict(runs=len(rs), errors=sum(not r.ok for r in rs), own_faults=sum(bool(r['tele_fault']) for r in rs if r.ok), false_stops=sum(x[0] is not None for x in logs), why=sorted({x[1] for x in logs if x[1]}))
    return out


def confirm(j, units=24):
    """Healthy lifts and drops on fresh confirmation units with everything as chosen: does anything stop? Run once, after the settings were fixed."""
    import tempfile
    J = jt.JOINTS[j]; df.library(); df.library('tap'); rs, logs = [], []
    for lo in range(0, units, 6):
        with tempfile.TemporaryDirectory(dir=df.BUILD) as d:
            cases = []
            for i in range(lo, lo + 6):
                for s in (1., -1.):
                    u, sensor = nu.unit('confirmation', 500 + i, j); u['mech']['load'].pop('torque_nm'); u['motor'].pop('theta0_rad'); k = len(cases); c = bm.merge(jt.case(j, WHO, moving=True, sign=s, more=bm.merge(df.braked(J), u)), {}); c = bm.merge(c, df.tap(c, d, k)); cases.append(bm.merge(c, df.supervisor(J, d, k, True, False, df.QUICK, df.HELD, sign=s, link=df.LINK, sensor=sensor)))
            r = jt.run_many(cases, trace=True); rs += r; logs += [df.log(d, k) for k in range(len(r))]
    return {f'{j} | confirmation units': dict(units=units, runs=len(rs), errors=sum(not r.ok for r in rs), own_faults=sum(bool(r['tele_fault']) for r in rs if r.ok), false_stops=sum(x[0] is not None for x in logs))}


TRY = dict(position=(.075, .1, .15, .2, .25, .3, .4, .5), speed=(2., 3., 4., 5., 6., 7., 8., 10., 12., 14.))


def limits_(j):
    """Smallest error limits that never stop a healthy joint, found by asking the drive itself: 8 varied units and the plain joint, both directions.
    The true motor speed is NOT enough: the drive judges its own speed estimate, which jumps when the gear play closes."""
    J = jt.JOINTS[j]; free = {'servo.fault_position_error': 1e6, 'servo.fault_velocity_error': 1e6}; plants = [{}]; least = {}
    for i in range(8): u, _ = nu.unit('development', i, j); u['mech']['load'].pop('torque_nm'); u['motor'].pop('theta0_rad'); plants.append(u)
    for name, key in (('position', 'servo.fault_position_error'), ('speed', 'servo.fault_velocity_error')):
        for lim in TRY[name]:
            rs = jt.run_many([jt.case(j, WHO, moving=True, sign=s, more=bm.merge(u, {'options': {**free, key: lim}})) for u in plants for s in (1., -1.)])
            if all(r.ok for r in rs) and not any(r['tele_fault'] for r in rs): least[name] = lim; break      # a drive that gives up at speed can also end the bench run
    return {j: dict(units=9, stream='development', smallest_clean=least, limits=spec.ERR[j], factor=[spec.ERR[j][0] / least['position'], spec.ERR[j][1] / least['speed']])}


def burst(j):
    """200 ms at the current the peak need asks for, motor driven at a set speed: standing and at top speed on an empty battery. Normal and bad-day motor."""
    J = jt.JOINTS[j]; c = spec.JOINT[j]; m = sweep.MOTORS[c['motor']]; job = sweep.JOB[j]; out = {}; so, _ = jt.adapter(J, WHO)
    d = next(x for x in sweep.DRIVES if x[:3] == (c['board'], c['cooling'], c['pwm']))
    for case, k in (('expected', sweep.NOMINAL), ('bad day', sweep.BAD)):
        q = sweep.joint(j, m, c['ratio'], spec.CELLS, d, k); ask = max(q['burst_A'], q['move_A'])
        hot = 1.2145 if case == 'expected' else 1.2145 * 1.3       # copper at 95 C, then 30% more resistance
        for where, w, i in (('standing', 0., q['burst_A']), ('top speed, empty battery', job['w'] * c['ratio'], ask)):
            f = bm.merge(J['over'], {'motor': {'r_ohm': m['r'] * hot, 'kt_nm_a': m['kt'] * k['kt']}, 'bus': {'v': spec.EMPTY if w else spec.FULL, 'c_f': J['c_f'], 'r_ohm': J['r_src']}})
            f = bm.merge(f, J['spec']); f = bm.merge(f, {'commands': [{'t': 0, 'mode': 'current', 'iq_a': q['hold_A']}, {'t': .1, 'mode': 'current', 'iq_a': i}]})
            r = jt.run_many([bm.case(so, J['motor'], speed=w, duration=.3, more=f)], trace=True)[0]
            if not r.ok: raise RuntimeError(r.err)
            t = r.tr['t'] > .15; motor = float(r.tr['torque'][t].mean()); g = sweep.FRAME; out[f'{j} | {case} | {where}'] = dict(asked_a=i, got_a=float(r.tr['iq'][t].mean()), i_peak_a=float(r.tr['i_peak'][t].max()), torque_nm=motor,
                joint_nm=(motor * c['ratio'] - g['fix'] * k['friction']) / (1 + g['load'] * k['friction']), need_nm=job['peak'], code=r['tele_fault'], fet_max_C=float(r.tr['t_fet'].max()))
    return out


def regen(j):
    """The battery opens at the start of a full-load drop. One drive alone with its own capacitors: the harshest case for a single joint; the shared branch is in supply.json."""
    J = jt.JOINTS[j]; out = {}; p = spec, None
    from studies.package import supply
    part = supply.TVS[spec.FULL]; dio = lambda T, n=supply.PER_DRIVE: {'bus': {'sink': dict(n=n, vbr_v=part[2] * (1 + part[5] / 100 * (T - 25)), rd_ohm=(part[3] - part[2]) / part[4])}}
    fixes = {'nothing': {}, 'clamp': CLAMP, 'clamp dead, warm diodes': dio(85.), 'clamp and diodes': bm.merge(CLAMP, dio(85.))}
    for name, m in fixes.items():
        for mode, x in (('settings as chosen', {}), ('the drive never trips on voltage', {'options': {'servo.max_voltage': 90.}})):
            if name != 'clamp dead, warm diodes' and x: continue
            r = jt.run_many([jt.case(j, WHO, moving=True, sign=-1., more=bm.merge(bm.merge(m, x), {'faults': [{'t': jt.T0, 'type': 'bus_refuse'}]}))], trace=True)[0]
            if not r.ok: out[f'{j} | {name} | {mode}'] = dict(error=r.err); continue
            ref = np.array([jt.reference(J, t, True, -1.)[0] for t in r.tr['t']]); out[f'{j} | {name} | {mode}'] = dict(vbus_max=r['vbus_max'], limit_v=54., code=r['tele_fault'], drop_deg=math.degrees(float(np.max(ref - r.tr['thl']))), i_peak_a=float(r.tr['i_peak'].max()), clamp=r.get('clamp'), sink=r.get('sink'))
    return out


def share(j, ohm):
    """The clamp that one joint of a branch would need for itself, so that one drive in the bench sees the voltage of a full branch (supply.py: two legs, two arms)."""
    from studies.package import supply
    b = supply.brake(j); return ohm * supply.returned(supply.brake('heavy'), supply.brake('arm')) / supply.bus.power(b, b['i'])


def brakehard(j):
    """The drive brakes at its current limit at job speed and the battery opens. Maker's code, one joint with its share of the branch clamp: 1.5 ohm (first version) and 1.0 ohm. Also at 1.5 times job speed."""
    J = jt.JOINTS[j]; so, _ = jt.adapter(J, WHO); i, w = spec.JOINT[j]['i_max'], sweep.JOB[j]['w'] * J['gear']; out = {}
    for ohm in (1.5, 1.0):
        for k in (1., 1.5):
            c = {'bus': {'clamp': dict(CLAMP['bus']['clamp'], r_ohm=share(j, ohm)), 'v': spec.FULL, 'c_f': J['c_f'], 'r_ohm': J['r_src']}, 'faults': [{'t': .1, 'type': 'bus_refuse'}], 'commands': [{'t': 0, 'mode': 'current', 'iq_a': 0.}, {'t': .08, 'mode': 'current', 'iq_a': -i}]}
            f = bm.merge(bm.merge(J['over'], J['spec']), c); r = jt.run_many([bm.case(so, J['motor'], speed=w * k, duration=.16, more=f)], trace=True)[0]
            if not r.ok: out[f'{j} | {ohm:g} ohm | {k:g} x speed'] = dict(error=r.err); continue
            t = (r.tr['t'] > .13) & (r.tr['t'] < .16); out[f'{j} | {ohm:g} ohm | {k:g} x speed'] = dict(vbus_max=r['vbus_max'], vbus_settled=float(r.tr['vbus'][t].mean()), iq_a=float(r.tr['iq'][t].mean()), id_a=float(r.tr['id'][t].mean()) if 'id' in r.tr else None, code=r['tele_fault'], clamp_share_ohm=share(j, ohm))
    return out


def weaken(j):
    """Field weakening (servo.fw.enable, off as delivered): extra current against the magnets lets the motor turn faster on the same battery. How much torque current does the
    drive really get at top speed on an empty battery, with and without? Motor turned at a set speed, bad-day and expected motor."""
    J = jt.JOINTS[j]; so, _ = jt.adapter(J, WHO); m = sweep.MOTORS[spec.JOINT[j]['motor']]; out = {}; d = next(x for x in sweep.DRIVES if x[:3] == ('x1', 'fan_12v', 20000))
    for cells, n in ((9, 14.), (8, 14.), (8, 13.5)):
        for case, k in (('expected', sweep.NOMINAL), ('bad day', sweep.BAD)):
            q = sweep.joint(j, m, n, cells, d, k); ask = max(q['burst_A'], q['move_A'])
            for fw in (0, 1):
                for sp in (1., 1.1, 1.2):
                    f = bm.merge(J['over'], {'motor': {'r_ohm': m['r'] * 1.2145 * k['r'], 'kt_nm_a': m['kt'] * k['kt']}, 'bus': {'v': cells * 2.9 * .95, 'c_f': J['c_f'], 'r_ohm': J['r_src']}})
                    f = bm.merge(bm.merge(f, J['spec']), {'options': {'servo.fw.enable': fw, 'servo.max_velocity': 100.}, 'commands': [{'t': 0, 'mode': 'current', 'iq_a': 0.}, {'t': .05, 'mode': 'current', 'iq_a': ask}]})
                    r = jt.run_many([bm.case(so, J['motor'], speed=sweep.JOB[j]['w'] * n * sp, duration=.25, more=f)], trace=True)[0]; key = f"{j} | {cells} cells | {n:g}:1 | {case} | {sp:g} x speed | {'field weakening' if fw else 'as delivered'}"
                    if not r.ok: out[key] = dict(error=r.err); continue
                    t = r.tr['t'] > .15; out[key] = dict(asked_a=ask, got_a=float(r.tr['iq'][t].mean()), share=float(r.tr['iq'][t].mean()) / ask, i_peak_a=float(r.tr['i_peak'][t].max()), torque_nm=float(r.tr['torque'][t].mean()), code=r['tele_fault'])
    return out


def rise(j):
    """The encoder freezes at four moments of a lift, with the supervisor, the stop order and the brake. Three-quarters of the way up nothing notices."""
    out = {}
    for f in (.25, .5, .75, .85):
        w = df.layered(j, WHO, [dict(moving=True, sign=1., frac=f)], 'encoder frozen', df.QUICK, df.HELD, angles=1, extra={'bus': {'local_c_f': .4 * 470e-6}}, after=.6)
        out[f'{j} | frozen at {f:.0%} of the lift'] = {k: w.get(k) for k in ('out_rad', 'back_rad', 'forward_rad', 'end_speed', 'still_moving', 'trip_s', 'tripped', 'runs', 'why', 'code', 'i_peak_a')}
    return out


def silence(j):
    """The computer goes quiet: for good, or for a pause. Three things the drive can do, at three waits."""
    J = jt.JOINTS[j]; out = {}; tf = jt.T0 + .5 * J['dur']
    for mode in (10, 0, 15):
        for wait in (.02, .05):
            for way, s, mv in (('holding', 1., False), ('raising', 1., True), ('lowering', -1., True)):
                m = {'config': {'watchdog_s': wait}, 'options': {'servo.timeout_mode': mode}}
                kw = dict(moving=mv, sign=s, hold=0. if mv else jt.HOLDS[0], duration=tf + .6)
                base, r = jt.run_many([jt.case(j, WHO, more=bm.merge(m, x), **kw) for x in ({}, {'faults': [{'t': tf, 'type': 'host_loss'}]})], trace=True)
                q = mx.measure(r, base, tf, J); out[f'{j} | mode {mode} | wait {1e3 * wait:.0f} ms | silent for good | {way}'] = {k: q.get(k) for k in ('error', 'out_rad', 'forward_rad', 'back_rad', 'end_speed', 'i_peak_a', 'code')}
                if mode == 10:
                    for gap in (.02, .03, .045):
                        r = jt.run_many([jt.case(j, WHO, more=bm.merge(m, {'faults': [{'t': tf, 'until': tf + gap, 'type': 'host_loss'}]}), **kw)], trace=True)[0]
                        back = math.degrees(abs(float(r.tr['thl'][-1] - base.tr['thl'][-1]))); out[f'{j} | mode 10 | wait {1e3 * wait:.0f} ms | pause {1e3 * gap:.0f} ms | {way}'] = dict(code=r['tele_fault'], end_error_deg=back, peak_error_deg=math.degrees(float(np.abs(r.tr['thl'] - base.tr['thl']).max())))
    return out


def coast(j):
    """Lost commands with the drive's delivered slowing-down limit, 50 motor turns/s2, against the chosen one. Everything else as chosen."""
    J = jt.JOINTS[j]; out = {}; tf = jt.T0 + .5 * J['dur']; chosen = J['spec']['options']['servo.default_accel_limit']
    for a in (50., chosen):
        for way, s in (('raising', 1.), ('lowering', -1.)):
            m = {'options': {'servo.default_accel_limit': a}}
            b, r = jt.run_many([jt.case(j, WHO, moving=True, sign=s, duration=tf + .6, more=bm.merge(m, x)) for x in ({}, {'faults': [{'t': tf, 'type': 'host_loss'}]})], trace=True)
            q = mx.measure(r, b, tf, J); out[f'{j} | {a:g} turns/s2 | {way}'] = dict(on_deg=math.degrees(max(q['forward_rad'], q['back_rad'])), beyond_deg=math.degrees(q['out_rad']), hand_deg=math.degrees(abs(q['speed_at'])**2 / 2 / (a * math.tau / J['gear']) + abs(q['speed_at']) * .05), i_peak_a=q['i_peak_a'], code=q['code'])
    return out


def deadclamp(j):
    """The battery opens while lowering and the clamp is dead. Diodes hold the voltage, the supervisor sees it, stops the joint and drops the brake."""
    from studies.package import supply
    part = supply.TVS[spec.FULL]; sink = {'bus': {'sink': dict(n=supply.PER_DRIVE, vbr_v=part[2] * (1 + part[5] / 100 * 60.), rd_ohm=(part[3] - part[2]) / part[4])}}
    df.FAULTS['battery opens'] = ({'type': 'bus_refuse'}, {}); out = {}
    for f in (.5, .7):
        w = df.layered(j, WHO, [dict(moving=True, sign=-1., frac=f)], 'battery opens', df.QUICK, df.HELD, angles=1, extra=sink, after=.6)
        out[f'{j} | lowering at {f:.0%}'] = {k: w.get(k) for k in ('vbus_max', 'out_rad', 'back_rad', 'end_speed', 'trip_s', 'why', 'code', 'i_peak_a')}
    return out


def hotstart(j):
    """How much current a drive gives right after power-up with the maker's cautious start, asked for the bad-day burst for 2 s, turning slowly."""
    J = jt.JOINTS[j]; so, _ = jt.adapter(J, WHO); i = spec.JOINT[j]['i_max']; f = bm.merge(bm.merge(J['over'], {'bus': {'v': spec.FULL, 'c_f': J['c_f'], 'r_ohm': J['r_src']}}), J['spec'])
    f = bm.merge(f, {'options': {'servo.fet_junction_hot_start': 1}, 'commands': [{'t': 0, 'mode': 'current', 'iq_a': i}]}); r = jt.run_many([bm.case(so, J['motor'], speed=20., duration=2., more=f)], trace=True)[0]
    if not r.ok: raise RuntimeError(r.err)
    t, q = r.tr['t'], np.abs(r.tr['iq']); return {f'{j} | asked {i:g} A': {f'{a:g} s': float(q[(t > a - .02) & (t <= a)].mean()) for a in (.05, .1, .2, .5, 1., 2.)}}


def encoder(j):
    """The motor encoder slips or freezes, with the supervisor, the stop order and the brake. Also a silent host and a frozen processor."""
    got = df.table(j, 'stack', {f'{w} | {n}': ((w,), dict(who=WHO, name=n, quick=df.QUICK, held=df.HELD, after=.6, angles=2, extra={'bus': {'local_c_f': .4 * 470e-6}})) for w in jt.ways(j) for n in (df.SLIP, 'encoder frozen', 'encoder dead, flagged', 'frozen processor')})
    return {k: {q: v.get(q) for q in ('out_rad', 'back_rad', 'forward_rad', 'end_speed', 'trip_s', 'why', 'code', 'i_peak_a', 'vbus_max', 'runs', 'tripped', 'still_moving', 'hot_s')} for k, v in got.items()}


def brake(j):
    """The same stops with the weaker brake ARCHITECTURE.md costs (28.8 N.m), while lowering."""
    old = limits.BRAKE[j]; limits.BRAKE[j] = 28.8 if j == 'heavy' else 7. * 28.8 / 37.8
    try: got = df.table(j, 'stack', {f"{limits.BRAKE[j]:.1f} N.m | lowering | {n}": (('lowering',), dict(who=WHO, name=n, quick=df.QUICK, held=df.HELD, after=.6, angles=2)) for n in (df.SLIP, 'frozen processor')})
    finally: limits.BRAKE[j] = old
    return {k: {q: v.get(q) for q in ('out_rad', 'back_rad', 'end_speed', 'still_moving', 'runs')} for k, v in got.items()}


PARTS = {'confirm': confirm, 'brakehard': brakehard, 'weaken': weaken, 'rise': rise, 'hotstart': hotstart, 'coast': coast, 'deadclamp': deadclamp, 'brake': brake, 'limits': limits_, 'normal': normal, 'burst': burst, 'regen': regen, 'silence': silence, 'encoder': encoder}


def main(part, j):
    t = time.time(); got = PARTS[part](j); jt.save(HERE / 'runs.json', part, got, label='our simulation; moteus control firmware executed. Angles in rad unless named deg, currents peak phase A')
    for k, v in got.items(): print(k, {a: round(b, 3) if isinstance(b, float) else b for a, b in v.items() if b is not None})
    print(part, j, f'{time.time() - t:.0f} s')


if __name__ == '__main__': main(*sys.argv[1:3])
