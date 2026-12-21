"""What does a catalog current number buy on the C tasks?

Read commercial limits as necessary conditions. Test voltage occupancy,
control power transfer, heat and energy separately. Do not infer a
protection function or a continuous joint rating from a missing limit.
"""
import argparse
import csv
from functools import lru_cache
import json
from math import isfinite, sqrt

from .records import check, receipt, csv_text, compare, ROOT, EVIDENCE
from .sources import REFERENCE, entries

CATALOG = REFERENCE/'drives.csv'
PROFILES = ROOT/'revb/profiles.json'
THERMAL = ROOT/'revc/evidence/buyer-heavy.csv'
FIT = ROOT/'revc/reference/mjbots/points.json'
H = json.loads(PROFILES.read_text())['H']
DUTY = (6, 8, 9, 10, 11, 12)
POWER = {'c1': (28, 41, 250, 150, 30),
         'n1': (36, 44, 1333, 667, 20),
         'x1': (36, 44, 1000, 500, 15)}


@lru_cache
def catalog():
    sources = entries('systems')
    with CATALOG.open() as f:
        rows = list(csv.DictReader(f))
    result = {}
    for r in rows:
        key = r['id']
        check(key and key not in result and None not in r and None not in r.values(), key)
        for n in ('source', 'price_source', 'option_source'):
            for item in filter(None, r[n].split('+')):
                check(item in sources, f'Unknown source {item}')
        for k in r:
            if k.startswith('USD') or k.endswith(('_V', '_A', '_s', '_g', '_USD')):
                r[k] = float(r[k]) if r[k] else None
                check(r[k] is None or (isfinite(r[k]) and r[k] >= 0), f'{key} {k}')
        check(0 < r['min_V'] < r['ceiling_V'] and r['USD1'] > 0 and
              r['peak_A'] >= max(r['free_A'] or 0, r['managed_A'] or 0) > 0, key)
        result[key] = r
    return result


def price(key, count):
    check(type(count) is int and count > 0, 'positive order count')
    r = catalog()[key]
    return next(r['USD'+str(n)] for n in (100, 40, 10, 1)
                if n <= count and r['USD'+str(n)] is not None)


def s1_peak(trip):
    # Piecewise digitization of ODrive's graph. Do not use the tail above Vmax.
    check(12 <= trip <= 50.5, 'trip outside specified S1 input range')
    return 80 - max(0., trip-36) * 40/15


def mj_limit(model, bus, pwm_kHz=None):
    v0, v1, p0, p1, nominal = POWER[model]
    f = nominal if pwm_kHz is None else pwm_kHz
    check(10 <= bus <= catalog()[model]['ceiling_V'] and 15 <= f <= 60, model)
    return (p0 + max(0., min(1., (bus-v0)/(v1-v0)))*(p1-p0))*f/nominal


def reconstruction(model, bus, pwm_kHz, table):
    # Use the inspected firmware's 30 kHz breakpoints. Independent from
    # mj_limit's published figures rounded to the nearest watt.
    d = table[model]
    lo, hi = d['V_l'], d['V_h']
    z = min(hi, max(lo, bus))
    return ((d['P_l_W']*(hi-z) + d['P_h_W']*(z-lo))/(hi-lo))*pwm_kHz/30


def power(iq, speed=H['speed'], cable=0.):
    """Signed motor terminal input with an optional phase lead in ohms."""
    return 1.5*(H['R']+cable)*iq**2 + H['kt']*H['gear']*iq*speed


def windows():
    for d in catalog().values():
        for n in DUTY:
            low = 2.9*n*.95
            full = 4.2*n
            for extra in (0., .5, 2.):
                for source, rise in [('local placeholder', 0.), ('clamp', 2.50)]:
                    top = full + rise + extra
                    reserve = d['ceiling_V'] - top
                    valid = low >= d['min_V'] and reserve >= 0
                    lim = (s1_peak(top) if d['id'] == 's1' else d['peak_A']) if valid else None
                    verdict = ('low rail' if low < d['min_V'] else 'high rail' if not valid
                               else 'unmatched convention' if d['id'] == 'mkvi'
                               else 'below request' if lim < H['peak'] else 'screen only')
                    yield dict(drive=d['id'], cells=n, low_V=round(low, 4), full_V=round(full, 4),
                               source=source, extra_V=extra, assumed_trip_V=round(top, 4),
                               room_V=round(reserve, 4),
                               published_peak_A=round(lim, 3) if valid else None, result=verdict)


def rates():
    data = json.loads(FIT.read_text())['devices']
    for model, (*_, nominal) in POWER.items():
        for n in DUTY:
            for f in sorted({15, 17, 20, 24, 30, nominal}):
                v = 4.2*n
                published = mj_limit(model, v, f)
                cap = reconstruction(model, v, f, data)
                check(abs(cap-published) < 0.51, 'power model conflict')
                # Normalized comparison, omit winding power as a separate extra charge.
                yield dict(model=model, cells=n, volts=round(v, 3), rate_kHz=f,
                           default=int(f == nominal), transfer_W=round(cap, 3),
                           manual_W=round(published, 3), base_request_W=round(power(60), 4),
                           gap_W=round(cap-power(60), 4),
                           within_peak=int(catalog()[model]['peak_A'] >= 60))


def headroom_us(start_V, end_V, effective_uF, watts):
    """Constant-power injection into an ideal capacitor with no sink."""
    check(min(start_V, end_V, effective_uF, watts) > 0, 'positive rail and power required')
    return max(0., (end_V**2-start_V**2)*effective_uF/(2*watts))


def sink(cells, count):
    # Static rejection if the resistor cannot carry power even at 100% duty.
    # Reverse flow assumed blocked upstream. No incidental loads or wire drop.
    bus = round(4.2*cells, 6)
    on = bus+2.5
    branch_W = count * -power(-60.)
    gross_W = count*H['kt']*H['peak']*H['gear']*H['speed']
    low, nominal = cells*2.9*.95, cells*3.7
    cap = on**2/2
    return dict(cells=cells, branches=count, V=bus, clamp_on_V=on,
                gross_W=round(gross_W, 4), required_W=round(branch_W, 4),
                low_2ohm_W=round(low**2/2,4), nominal_2ohm_W=round(nominal**2/2,4),
                instantaneous_2ohm_W=round(cap, 4),
                max_R_by_nominal_V_ohm=round(nominal**2/gross_W,5),
                max_R_by_low_V_ohm=round(low**2/gross_W,5),
                min_R_by_high_V_and_80A_ohm=round(on/80,5),
                duty=round(branch_W/cap, 5),
                resistor_on_A=round(on/2, 4),
                average_return_A=round(branch_W/on, 4),
                heat_in_10ms_J=round(branch_W*.010, 4),
                max_per_second_by_50W_only=round(50/(branch_W*.010), 5),
                extra_half_V_us_at_470uF=round(headroom_us(on, on+.5, 470., branch_W), 4),
                max_delay_us_to_S1_60A_at_470uF=round(headroom_us(on, 43.5, 470., branch_W), 4))


def thermal_check():
    with THERMAL.open() as f:
        rows = list(csv.DictReader(f))
    chosen = [r for r in rows if r['layout']=='local_bus' and r['gear']=='8' and
              r['cells']=='10' and float(r['ambient_C'])==40.]
    check(chosen, 'missing thermal benchmark')
    for r in chosen:
        calc = power(60, cable=float(r['lead_mohm'])/1000)
        check(abs(calc-float(r['input_peak_W'])) < .001 and
              abs(mj_limit('x1', 42, float(r['rate_Hz'])/1000)-float(r['capacity_W'])) < .001, r)
    return [dict(hz=int(r['rate_Hz']), heat_W=float(r['drive_W']),
                 held_junction_C=float(r['hold_junction_C']), fit=bool(int(r['both'])))
            for r in chosen]


def run(record=False):
    thermal = thermal_check()
    fits = [r['hz'] for r in thermal if r['fit']]
    check(fits == list(range(16500, 17751, 250)), fits)
    outputs = []
    for name, rows in [('drive-window', list(windows())), ('drive-rate', list(rates())),
                       ('drive-sink', [sink(n, m) for n in DUTY for m in (1, 2, 4, 8)])]:
        file = EVIDENCE/(name+'.csv')
        compare(file, csv_text(rows), record)
        outputs.append(file)
    values = dict(motor_peak_W=round(power(60), 4), motor_return_W=round(-power(-60), 4),
                  ten_cell_x1_steady_and_moving=thermal, limitations=[
                  'No thermal proof, board, firmware execution or pulse qualification.',
                  'Trip placeholders and assumed 470 uF represent scenarios only.',
                  'VESC peak convention unresolved. Do not compare as phase amplitude.'])
    receipt('buy', [__file__, CATALOG, REFERENCE/'systems.tsv', PROFILES,
                    FIT, THERMAL, EVIDENCE/'systems-sources.json'], values, record, outputs)
    print(len(catalog()), 'commercial screens, x1 10S matched C rates in Hz', fits)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record', action='store_true')
    run(ap.parse_args().record)
