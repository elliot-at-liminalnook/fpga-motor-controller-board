#!/usr/bin/env python3
"""The drive's own over-current trip: what current it acts at, and whether a lower setting beats a stuck drive. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.resetstop.trip      (from independent/commercial, about 2 min, writes trip.json)

The gate-driver chip watches the voltage across each transistor that is on. Too much for 4 us and it switches all six off by itself,
without the processor. The level is a saved setting, drv8323_conf.vds_lvl_mv. HAND CALCULATION from data-sheet limits, then OUR
SIMULATION (stuck drive on the shared bench). The bench has no switching noise, so it cannot say whether a low level trips by mistake.

Chip: DRV8353 SLVSDY6A p. 16 (levels with limits, delay), p. 51 (action), p. 61-62 (registers). DRV8323 SLVSDJ3D p. 17-18, 49, 60-61.
Default levels and mode: vendor/moteus/fw/drv8323.h:305-319. Level tables: fw/drv8323.cc:351-359.
"""
import json, math
from pathlib import Path
from bench import bm
from studies.faults import joints as jt
HERE = Path(__file__).resolve().parent
# mV: (lowest, highest) trip voltage. DRV8353 limits are published. DRV8323 (c1) publishes typical values only, so 20% either way is OUR GUESS.
L53 = {60: (.041, .072), 70: (.051, .084), 80: (.061, .096), 90: (.071, .108), 100: (.081, .115), 200: (.18, .22), 300: (.27, .33), 400: (.36, .44), 500: (.45, .55),
       600: (.54, .66), 700: (.63, .77), 800: (.72, .88), 900: (.81, .99), 1000: (.9, 1.1), 1500: (1.35, 1.65), 2000: (1.8, 2.2)}
L23 = {v: (.8e-3 * v, 1.2e-3 * v) for v in (60, 130, 200, 260, 310, 450, 530, 600, 680, 750, 940, 1130, 1300, 1500, 1700, 1880)}
# Resistance of one transistor when on: typical at 25 C, and the most at 125 C. x1: FDMT80080DC data sheet p. 2, both published.
# n1: 1.9 mohm typical and its rise with heat are the maker's reading of the data sheet (fw/moteus_hw.cc:429,468-469); 2.43 mohm maximum at 25 C is a
# distributor's figure (data/raw/buildopen/jlc). c1: 14.7 mohm from fw/moteus_hw.cc:509-542; maximum taken as 1.3 x typical, ESTIMATE. Toshiba's own sheets were refused to us.
FET = {'heavy': (1.06e-3, 2.22e-3), 'arm': (1.9e-3, 2.43e-3 * (1 + .0053 * 100)), 'finger': (14.7e-3, 1.3 * 14.7e-3 * (1 + .0073 * 100))}
LEVEL = {'heavy': L53, 'arm': L53, 'finger': L23}
DEFAULT = {'heavy': 700, 'arm': 700, 'finger': 940}
SHUNT = {'heavy': 5e-4, 'arm': 5e-4, 'finger': 2e-3}       # fw/bldc_servo_structs.h:513
FILTER, REACT = 4e-6, 2e-6       # 4 us filter (typical value only), then driver delay and emptying the gate (electrical.json, about 1 to 3 us)
MARGIN = 1.2                     # OUR CHOICE: lowest possible trip at least this far above the largest normal current in motor.json


def amps(joint, mv): (lo, hi), (cold, hot) = LEVEL[joint][mv], FET[joint]; return lo / hot, hi / cold


def choose(joint, normal): return next(v for v in LEVEL[joint] if amps(joint, v)[0] >= MARGIN * normal)


def hand(joint, trip, start=0.):
    """Winding current under 95% voltage from standstill: exponential towards V / R. Returns time to the trip level and current when the gates are off."""
    J = jt.JOINTS[joint]; end = .95 * J['vbus'] / math.sqrt(3) / J['r']; tau = J['l'] / J['r']
    if trip >= end: return dict(reached_s=None, final_a=end)
    # The winding current points between two phases at the worst rotor angle, so the busiest phase carries only cos 30 degrees of it.
    late = trip / math.cos(math.pi / 6); worst = tau * math.log((end - start) / (end - late)) if late < end else None
    t = tau * math.log((end - start) / (end - trip)); return dict(reached_s=t, worst_angle_s=worst, off_a=end - (end - start) * math.exp(-(t + FILTER + REACT) / tau), final_a=end)


def stuck(joint, trip, speed=0., hold=.015, angles=12, iq=None):
    """Drive jams at full voltage at one of 12 rotor angles; gates go off FILTER + REACT after any phase first passes `trip`. Worst case returned."""
    J = jt.JOINTS[joint]; so, _ = jt.adapter(J, 'moteus stock'); w = speed * J['speed'] * J['gear']; turn = 2 * math.pi / J['pp'] / w if w else 0.; rows = []; iq = J['i_max'] if iq is None else iq
    for k in range(angles):
        t = .05 + k * turn / angles
        def go(delay, end, trace=False):
            more = bm.merge(J['over'], {'config': {'i_max_a': J['i_max']}, 'bus': {'v': J['vbus'], 'r_ohm': J['r_src'], 'c_f': J['c_f']}, 'options': {'servo.fet_junction_hot_start': 0},
                'faults': [{'t': t, 'type': 'hang_full', 'value': 1}] + ([{'t': t, 'type': 'ext_off', 'delay_s': delay}] if delay else [])})
            if not w: more = bm.merge(more, {'motor': {'theta0_rad': 2 * math.pi * k / angles / J['pp']}})
            r = bm.run(bm.case(so, J['motor'], speed=w, iq=iq, duration=t + end, more=more), trace=trace)
            if r.err: raise RuntimeError(r.err)
            return r
        r = go(None, hold, {'t0': t - 1e-3}); on = r.tr['t'] >= t - 1e-9; T = r.tr['t'][1] - r.tr['t'][0]; hit = (r.tr['i_peak'] >= trip) & on
        if not hit.any(): rows.append(dict(tripped=0, reached_s=math.inf, peak_a=float(r.tr['i_peak'][on].max()), bus_v=r['vbus_max'])); continue
        a = max(0., r.tr['t'][hit.argmax()] - t); b = a + T
        for _ in range(6):           # home in on the moment inside one control period
            c = (a + b) / 2; p = go(c, c + 2 * T, {'t0': t - 1e-3}).tr; a, b = (a, c) if p['i_peak'][p['t'] >= t - 1e-9].max() >= trip else (c, b)
        r = go(b + FILTER + REACT, b + .003, {'t0': t - 1e-3}); on = r.tr['t'] >= t - 1e-9
        rows.append(dict(tripped=1, reached_s=b, peak_a=float(r.tr['i_peak'][on].max()), bus_v=r['vbus_max'], end_a=float(r.tr['i_peak'][-1])))
    return dict(tripped=sum(x['tripped'] for x in rows), of=angles, reached_s=max(x['reached_s'] for x in rows) if all(x['tripped'] for x in rows) else None, peak_a=max(x['peak_a'] for x in rows),
                bus_v=max(x['bus_v'] for x in rows), left_a=max(x.get('end_a', math.nan) for x in rows) if all(x['tripped'] for x in rows) else None)


def main():
    m = json.loads((HERE / 'motor.json').read_text()); out = {'label': 'trip current: hand calculation from data-sheet limits. Stuck drive: our simulation. No measurement, no switching noise', 'filter_s': FILTER, 'react_s': REACT, 'margin': MARGIN}
    for j in jt.JOINTS:
        normal = max(m[j][f'{n}, battery connected']['peak_a'] for n in ('driving', 'braking')); worst = max(m[j][f'frozen at full voltage for 15 ms, {n}, battery connected']['peak_a'] for n in ('at rest', 'at top speed'))
        s = choose(j, normal); o = out[j] = dict(board=jt.BOARD[j][1], normal_peak_a=normal, stuck_15ms_peak_a=worst, default_mv=DEFAULT[j], default_a=amps(j, DEFAULT[j]), chosen_mv=s, chosen_a=amps(j, s),
            other_settings_a={v: amps(j, v) for v in LEVEL[j] if v <= DEFAULT[j]}, lowest_shunt_trip_a=.25 / SHUNT[j])
        for tag, a in (('earliest', amps(j, s)[0]), ('latest', amps(j, s)[1])):
            o[f'chosen, {tag}'] = dict(trip_a=a, hand=hand(j, a), **{n: stuck(j, a, v) for n, v in (('at rest', 0.), ('at top speed', 1.))})
        o['default, earliest'] = dict(trip_a=amps(j, DEFAULT[j])[0], **{n: stuck(j, amps(j, DEFAULT[j])[0], v) for n, v in (('at rest', 0.), ('at top speed', 1.))})
        o['from no current, at rest'] = dict(hand=hand(j, amps(j, s)[1]), bench=stuck(j, amps(j, s)[1], iq=0.))
        print(j, json.dumps(o), flush=True)
    (HERE / 'trip.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__': main()
