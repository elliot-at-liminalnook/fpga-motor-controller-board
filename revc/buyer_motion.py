"""Replace the old measurement floor in the commercial motion comparison.

The upper envelope is a necessary condition for motion. It does not add
a thermal rating or grant extra current to a joint.
"""
import argparse
from dataclasses import replace
import csv
from functools import lru_cache
from itertools import product
import math

from . import buyer_interface as face, buyer_rates as rates, rail_choice as rail
from .baseline import rounded, save, tab
from .held import HERE, EVIDENCE, canonical, digest, data_hash, need

ac = rates.ac
c = rates.c
RECORDS = ('commercial', 'buyer-heavy', 'buyer-pulse', 'buyer-windows',
           'rail-choice-commercial', 'installed-loads')
SOURCE = ('buyer_motion.py', 'buyer_interface.py', 'buyer_rates.py', 'commercial.py',
          'junction.py', 'harness.py', 'actuator.py', 'rail_choice.py',
          '../revb/profiles.json', 'reference/mjbots/points.json', 'reference/conductors.csv',
          'evidence/buyer-interface.json')


@lru_cache(maxsize=512)
def usable(name, hz, gain=20):
    return math.sqrt(3.) * face.limit(name, hz, gain)['phase_V_per_bus_V']


def floor_only(hz):
    return 1. - 2.4e-6 * hz


def historical(folder=EVIDENCE):
    """Do not overwrite any prior heat or power result. Correct the voltage condition alone."""
    results = []
    for group in RECORDS:
        with (folder / (group + '.csv')).open() as file:
            rows = list(csv.DictReader(file))
        cases = []
        for j, row in enumerate(rows, 2):
            model = row.get('model', 'x1')
            if model not in face.FAMILY:
                need(group == 'installed-loads' and model in ('m4', 'ecp'), 'Unknown source')
                continue
            if group == 'buyer-windows':
                # The thermal calculation is unchanged. Rebuild all the voltage checks.
                k, g, n = row['job'], int(row['gear']), int(row['cells'])
                lead = rates.line(k, g, row['placement'])
                need(abs(lead * 1000. - float(row['phase_mohm'])) < 1.e-6, 'Lead or harness changed')
                for hz in range(15000, 30001, 250):
                    axis = motor(k, g, lead, floor_only(hz))
                    low = .95 * ac.PACKS[n][0]
                    prior = low - axis.vbus(axis.target('peak'), c.PROF[k]['speed'])
                    new = low - (low - prior) * axis.util / usable(model, hz)
                    cases.append((j, hz, prior, new))
                continue
            if group == 'commercial':
                hz = int(row['Hz'])
                low = float(row['V'])
                required = math.sqrt(3.) * float(row['req_V_peak'])
                prior = low - required / floor_only(hz)
                need(abs(float(row['ideal_available_V']) * math.sqrt(3.) -
                         low * floor_only(hz)) < 2.e-6, 'Old commercial assumption')
            elif group == 'installed-loads':
                # Worst-case bound for a set of drives. The largest required
                # voltage is no more than the highest local rail less the
                # minimum old margin, even if they refer to different drives.
                hz = int(row['rate'])
                low = float(row['local_max_V'])
                prior = float(row['headroom_V'])
            elif group == 'rail-choice-commercial':
                hz = int(row['hz'])
                low = float(row['min_V']) * .95
                prior = float(row['headroom_V'])
            else:
                hz = int(row['rate_Hz'])
                low = .95 * ac.PACKS[int(row['cells'])][0]
                prior = float(row['min_rail_margin_V'])
            new = prior - (low - prior) * (floor_only(hz) / usable(model, hz) - 1.)
            cases.append((j, hz, prior, new))
        n, hz, before, now = min(cases, key=lambda p: p[3])
        results.append(rounded(dict(source=group, archived_rows=len(rows), tested=len(cases),
            line_at_min=n, hz_at_min=hz, prior_there_V=before, corrected_min_V=now,
            largest_reduction_V=max(prior - new for _, _, prior, new in cases),
            sign_changes=sum((p >= 0) != (q >= 0) for _, _, p, q in cases),
            method='lower bound' if group == 'installed-loads' else 'voltage only')))
    return results


def motor(k, gear, lead, fraction, corner='nominal'):
    data = c.PROF[k]
    return ac.Axis(k, reduction=gear / data['gear'], corner=corner,
                   series=rates.j.PATH_R[k] + lead - data['R'], util=fraction)


def speed(axis, amps, rail_low, power, lead):
    """Voltage and motor-terminal power caps. Ignore thermal, speed and switching faults."""
    need(amps > 0. and power > 0. and 0. <= lead <= axis.series, 'Invalid envelope')
    voltage = axis.limit_speed(amps, rail_low)
    copper = 1.5 * (axis.R + lead) * amps**2
    slope = axis.K * axis.G * amps
    power_speed = max(0., (power - copper) / slope)
    cap = min(voltage, power_speed)
    if voltage:
        need(abs(axis.vbus(amps, voltage) - rail_low) < 1.e-9, 'Voltage boundary')
    if power_speed:
        need(abs(slope * power_speed + copper - power) < 1.e-8, 'Transfer boundary')
    return voltage, power_speed, cap


@lru_cache(maxsize=4)
def line(gear, layout):
    return rates.line('H', gear, layout)


def planned_limit(axis, bus, fraction):
    """Steady speed clamp with field weakening off, calibrated Kv and zero filter lag."""
    # Motor velocity coefficient in rev/min per volt for the modeled peak torque constant.
    kv = 1.5 / math.sqrt(3.) * 60. / (math.tau * axis.K)
    phase_V_per_Hz = .57735 * 60. / kv
    return .5 * fraction * bus * math.tau / (axis.G * phase_V_per_Hz)


def rate_band(axis, amps, low, full, lead, gain, w, position=True):
    """Admissible even Hz from independent power and duty inequalities at fixed speed."""
    cfg = face.limit('x1', 30000, gain)
    need(0. < low <= full and 0. <= lead <= axis.series and w >= 0. and amps > 0., 'Motion request')
    if amps > cfg['max_A']:
        return None
    v = math.hypot(*axis.voltage(amps, w))
    minimum = v / (.57735 * low)
    if position:
        minimum = max(minimum, w / planned_limit(axis, low, 1.))
    slow = (1.5 * (axis.R + lead) * amps**2 + axis.K * axis.G * amps * w)
    lo = max(15000, 2 * math.ceil(15000 * slow / c.power_limit('x1', full, 30000)))
    hi = min(30000, 2 * math.floor((1. - minimum) / (8.e-6 * cfg['settle_us'])))
    return (lo, hi) if lo <= hi else None


def peak_rate(axis, amps, low, full, lead, gain):
    if not rate_band(axis, amps, low, full, lead, gain, 0.):
        return '', ''
    l, h = 0., 100.
    need(not rate_band(axis, amps, low, full, lead, gain, h), 'Speed bound')
    for _ in range(40):
        w = (l + h) / 2.
        if rate_band(axis, amps, low, full, lead, gain, w):
            l = w
        else:
            h = w
    return l, rate_band(axis, amps, low, full, lead, gain, l)[0]


def point(gear, cells, hz, gain, corner, layout='local_bus', case='peak'):
    v = rail.LIMITS[str(cells)]
    model = 'x1'
    low = v.low * .95
    hi = v.full
    lead = line(gear, layout)
    cfg = face.limit(model, hz, gain)
    axis = motor('H', gear, lead, usable(model, hz, gain), corner)
    i = axis.target(case)
    target = axis.base['speed']
    power = c.power_limit(model, hi, hz)
    before = replace(axis, util=floor_only(hz))
    old = speed(before, i, low, power, lead)
    voltage, transfer, actual = speed(axis, i, low, power, lead)
    # Check an alternative interpretation using the synthesized drive voltage
    # rather than the terminal voltage for the electrical power comparison.
    internal = speed(axis, i, low, power, axis.series)[2]
    planner = planned_limit(axis, low, cfg['fraction'])
    planned = min(actual, planner)
    at_target = low - axis.vbus(i, target)
    at_double = low - axis.vbus(i, 2 * target)
    valid = i <= cfg['max_A']
    return rounded(dict(cells=cells, low_V=low, full_V=hi, gear=gear, layout=layout, load=case,
        lead_mohm=lead*1.e3, corner=corner, hz=hz, gain=gain, fraction=cfg['fraction'],
        sample_mA=cfg['mA_per_code'], required_A=i, ceiling_A=cfg['max_A'], in_range=int(valid),
        margin_12_V=at_target, margin_24_V=at_double, transfer_W=power,
        voltage_speed=voltage, transfer_speed=transfer, earlier_speed=old[2],
        electrical_speed=actual if valid else '', including_drive_speed=internal if valid else '',
        planner_cap=planner, position_speed=planned if valid else '',
        position_normal=int(valid and planned >= target), position_fast=int(valid and planned >= 2*target),
        normal_fit=int(valid and actual >= target), fast_fit=int(valid and actual >= 2*target),
        earlier_fast_fit=int(valid and old[2] >= 2*target),
        first_limit='current' if not valid else 'supply' if voltage < transfer else 'power'))


def sweep():
    for cells, gear, gain, corner, layout, case in product(
            (8, 9, 10), (8, 12), (10, 20, 40), ('nominal', 'high_drop', 'saturated'),
            ('local_bus', 'central'), ('continuous', 'peak')):
        cases = [point(gear, cells, hz, gain, corner, layout, case)
                 for hz in range(15000, 30001, 250)]
        valid = [r for r in cases if r['in_range']]
        best = max(valid or cases, key=lambda r: r['electrical_speed'])
        before = max(cases, key=lambda r: r['earlier_speed'])
        ranked = max(valid or cases, key=lambda r: r['position_speed'])
        lead = line(gear, layout)
        axis = motor('H', gear, lead, 1., corner)
        v = rail.LIMITS[str(cells)]
        def band_at(w):
            return rate_band(axis, axis.target(case), v.low * .95, v.full, lead, gain, w)
        wmax, freq = peak_rate(axis, axis.target(case), v.low * .95, v.full, lead, gain)
        if valid:
            checked = point(gear, cells, freq, gain, corner, layout, case)
            need(abs(checked['position_speed'] - wmax) < 1.e-6 and
                 wmax >= ranked['position_speed'] - 1.e-6, 'Independent rate optimization')
        for w, label in ((12, 'position_normal'), (24, 'position_fast')):
            band = band_at(w)
            need(all(r[label] == bool(band and band[0] <= r['hz'] <= band[1]) for r in cases),
                 'Forward speed disagrees with inverse frequency interval')
        aggregate = {key: best[key] for key in ('cells', 'gear', 'gain', 'corner', 'layout',
                                                 'load', 'required_A', 'ceiling_A', 'sample_mA')}
        aggregate.update(refined_rad_s=round(wmax, 7) if valid else '', refined_hz=freq,
                         min_12_hz=(band_at(12) or ('', ''))[0], max_12_hz=(band_at(12) or ('', ''))[1],
                         min_24_hz=(band_at(24) or ('', ''))[0], max_24_hz=(band_at(24) or ('', ''))[1],
                         old_best_hz=before['hz'], old_best_rad_s=before['earlier_speed'],
                         new_best_hz=best['hz'] if valid else '', new_best_rad_s=best['electrical_speed'],
                         alternate_rad_s=max((r['including_drive_speed'] for r in valid), default=''),
                         position_hz=ranked['hz'] if valid else '', position_rad_s=ranked['position_speed'],
                         position_normal_rates=sum(r['position_normal'] for r in cases),
                         position_fast_rates=sum(r['position_fast'] for r in cases),
                         first_limit=best['first_limit'], normal_rates=sum(r['normal_fit'] for r in cases),
                         fast_rates=sum(r['fast_fit'] for r in cases),
                         lost_fast_rates=sum(r['earlier_fast_fit'] - r['fast_fit'] for r in cases))
        yield aggregate, cases


def verify(record=False):
    changes = historical()
    need([r['tested'] for r in changes[:5]] == [780, 732, 120, 5490, 32], 'Scope changed')
    need(changes[-1]['tested'] == 576, 'Installed load coverage')
    need(all(r['sign_changes'] == 0 and r['corrected_min_V'] > .001 for r in changes),
         'Investigate historical voltage classification')
    totals, selected = [], []
    for summary, cases in sweep():
        totals.append(summary)
        if summary['gain'] == 20 and summary['corner'] == 'nominal' and summary['layout'] == 'local_bus':
            selected.extend(cases)
    need(len(totals) == 216 and len(selected) == 732, 'Motion envelope')
    info = dict(inputs={p: digest(HERE / p) for p in SOURCE}, reference=face.REV,
                archived={p: digest(EVIDENCE / (p + '.csv')) for p in RECORDS}, results={})
    for key, rows in [('history', changes), ('best', totals), ('sweep', selected)]:
        s = tab(rows)
        info['results'][key] = {'rows': len(rows), 'sha256': data_hash(s.encode())}
        save(EVIDENCE / ('buyer-motion-' + key + '.csv'), s, record)
    save(EVIDENCE / 'buyer-motion.json', canonical(info), record)
    print('Corrected', sum(r['tested'] for r in changes), 'historical voltage tests.',
          len(totals) * 61, 'speed cases. No thermal or safety credit.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record', action='store_true')
    verify(cli.parse_args().record)
