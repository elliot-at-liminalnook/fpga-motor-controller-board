"""Check coil pulse compatibility and the delay budget of a separate support."""
import argparse
import csv
from dataclasses import replace
import math
import subprocess as sp

from . import coast_room as coast
from .held import HERE, ROOT, EVIDENCE, need, canonical, digest, data_hash
from .baseline import rounded, tab, save

DATA = ROOT / 'docs/datasheets/revc'
PAPERS = {'mayr-8981': coast.support.SOURCES['mayr-8981'],
          'roba-sbc': '5fc79fbed030df3fecdfae4589308a8c0591d6b16c11ace4bf893cdd06bf0c80',
          'roba-dc': '85c0be0954ed0fb43a8ea58c478d5702ce079f0b1531f7143639a40f96cadfb6'}
SIZES = (40, 50, 60, 70, 80, 90, 100)
# Mean mechanical separation time t2 from Mayr Cobot B.8981.EN page 18.
T2 = dict(zip(SIZES, (25, 25, 35, 50, 70, 70, 70), strict=True))
BRAKES = coast.support.BRAKES


def source():
    for name, sha in PAPERS.items():
        need(digest(DATA/(name + '.pdf')) == sha, 'Changed manufacturer sheet ' + name)

    def page(name, n):
        raw = sp.check_output(['pdftotext', '-layout', '-f', str(n), '-l', str(n),
                               str(DATA/(name + '.pdf')), '-']).decode()
        return ' '.join(raw.split())

    c = page('mayr-8981', 18)
    need('25 25 35 50 70 70 70' in c and '50 50 70 100 140 140 140' in c, 'Coil pulse table')
    need('6 – 10 times longer' in page('mayr-8981', 21), 'Diode reference')
    need('Cycle frequency 4/min max.' in page('roba-sbc', 2) and
         'max. 7 ms' in page('roba-sbc', 3), 'Module cover text')
    need('150 ms, 450 ms' in page('roba-dc', 9), 'Switch reference')
    # The embedded Pilz pages have nonstandard text encoding. Their manual
    # readings, including 8 ms on PDF page 71, are tied to the exact hash.


def off_requirement(size, pull_ms, hold_ms=0., release_V=24., keep_V=8.):
    """Minimum OFF time from the paper's average-power condition only."""
    need(size in SIZES and min(pull_ms, hold_ms) >= 0. and min(keep_V, release_V) > 0.
         and all(math.isfinite(x) for x in (pull_ms, hold_ms, release_V, keep_V)), 'Coil ratings')
    b = BRAKES[size]
    on = b['pull_W'] * (release_V / 24.)**2
    keep = b['open_W'] * (keep_V / 8.)**2
    energy_mJ = on * pull_ms + keep * hold_ms
    return max(0., energy_mJ / b['open_W'] - pull_ms - hold_ms)


def possible(t2, variability):
    """Even the wider [2 t2, 3 t2] window can lack a robust fixed pulse."""
    need(t2 > 0. and 0. <= variability < 1., 'Separation range')
    return 2. * t2 * (1.+variability), 3. * t2 * (1.-variability)


def coils():
    for k in SIZES:
        b = BRAKES[k]
        pulse = b['pull_ms']
        need(pulse == 2.*T2[k], 'Earlier release assumption')
        lo, hi = possible(T2[k], 0.)
        lower, upper = possible(T2[k], .2)
        need(abs(lower - upper) < 1.e-10, 'Timing intersection')
        idle = off_requirement(k, pulse)
        need(abs(off_requirement(k, pulse, 5000.) - idle) < 1.e-8, 'Nominal hold cancellation')
        yield rounded(dict(size=k, release_ms=T2[k], guideline_ms=pulse, end_ms=hi,
            robust_edge_ms=lower, positive_width=int(upper > lower + 1.e-9),
            switch150_at_mean=int(lo <= 150 <= hi), sbc_range_at_mean=int(hi >= 100 and lo <= 2500),
            sbc_range_at_edge=int(100 <= lower <= 2500),
            pull_A=b['pull_W']/24., hold_A=b['open_W']/8., pull_J=b['pull_W']*pulse*.001,
            minimum_off_ms=idle, at_edge_off_ms=off_requirement(k, lower),
            at_150_off_ms=off_requirement(k, 150.),
            plus5pct_5s_ms=off_requirement(k, pulse, 5000., 25.2, 8.4)))


def requirement(p, load, e, room):
    """Necessary torque for this particular sufficient energy inequality."""
    need(room > 0. and e >= 0. and load >= 0., 'Energy limit')
    free = p.moment(math.sqrt(2.*e/coast.J_OUT), load/coast.J_OUT) + p.slack
    return (e + load*room)/(room-free) if free < room else None


def steps():
    # Delays *before* the coil de-energizes. Do not add the 3 ms twice.
    return [('best_external', 0.), ('earlier', .003), ('cover_only', .007),
            ('appendix_only', .008), ('external_and_appendix', .011)]


def delays():
    # The worst sample is the same after a delay change because the energy
    # bound grows monotonically. Both orientations have their own maxima.
    with (EVIDENCE / 'coast-room-cuts.csv').open() as f:
        for r in csv.DictReader(f):
            if not r['catch'].endswith('_late') or r['gravity_Nm'] != '17.28':
                continue
            size, ratio = map(int, r['catch'].split('_')[0].split('x'))
            base = coast.path(size=size, ratio=ratio)
            e = float(r['max_energy_J'])
            load = coast.GRAVITY
            limit = math.radians(15.)
            start = replace(base, wait=base.wait - .003)
            elapsed = start.latest(coast.J_OUT, load, limit, e)
            latest = '' if elapsed is None else (elapsed-start.wait)*1000.
            for label, delay in steps():
                p = replace(start, wait=start.wait + delay)
                d = p.reach(coast.J_OUT, load, e)
                required = requirement(p, load, e, limit)
                need((d <= limit) == (required is not None and p.brake >= required),
                     'Disagreement on response requirement')
                if label == 'earlier':
                    need(abs(math.degrees(d) - float(r['excursion_deg'])) < 2.e-6,
                         'Prior cut mismatch')
                angle = p.moment(math.sqrt(2.*e/coast.J_OUT), load/coast.J_OUT)
                room = limit*(1.-load/p.brake) - e/p.brake - angle
                yield rounded(dict(model=r['catch'], gear=int(r['gear']), trial=r['trial'], axis=r['axis'],
                    event=r['event'], timing=label, before_coil_ms=delay*1.e3,
                    total_wait_ms=p.wait*1.e3, full_ms=(p.wait+p.rise)*1.e3, energy_J=e,
                    brake_Nm=p.brake, threshold_Nm=required if required is not None else '',
                    max_external_ms=latest, room_for_path_deg=math.degrees(room),
                    travel_deg=math.degrees(d), within_15deg=int(d <= limit),
                    proxy=coast.band(p, coast.J_OUT, load, e, d)))


def no_response():
    """Only a sensitivity study. Never infer a specific module's timing under fault."""
    for k, ratio in [(80, 12), (90, 10), (100, 10)]:
        b = BRAKES[k]
        for scale in (1., 6., 10.):
            # Stretch both times together only as an illustration. This is
            # not a manufacturer minimum response or a specified fault curve.
            x = coast.path('mean', k, ratio, 0.)
            q = replace(x, wait=x.wait*scale, rise=x.rise*scale)
            j = coast.J_OUT + x.reflected
            for w in (0., 1.5):
                y = coast.support.arrest(j, coast.GRAVITY, w, q.brake, q.wait, q.rise)
                d0 = w*q.wait + .5*coast.GRAVITY/j*q.wait**2
                need(abs(y.brake_J - (.5*j*w*w + coast.GRAVITY*y.angle)) < 1.e-9, 'Work')
                yield rounded(dict(size=k, initial_rad_s=w, timing_multiplier=scale, rise_ms=q.rise*1000.,
                    wait_ms=q.wait*1000., before_torque_deg=math.degrees(d0),
                    constant_load_deg=math.degrees(y.angle), ratio=ratio,
                    first_rpm=b['first_rpm'], peak_rpm=y.speed*ratio*60./math.tau,
                    band_check=int(y.speed*ratio*60./math.tau < b['first_rpm'])))


def verify(record=False):
    source()
    sets = dict(coils=list(coils()), response=list(delays()), slow=list(no_response()))
    need([len(r) for r in sets.values()] == [7, 360, 18], 'Scope change')
    meta = dict(papers=PAPERS, inputs={x: digest(HERE/x) for x in (
        'brake_interface.py', 'coast_room.py', 'support.py', 'reference/brakes.csv',
        'evidence/coast-room-cuts.csv', 'evidence/coast-room.json')}, tables={})
    for key, rows in sets.items():
        s = tab(rows)
        meta['tables'][key] = {'sha256': data_hash(s.encode()), 'rows': len(rows)}
        save(EVIDENCE / ('brake-interface-' + key + '.csv'), s, record)
    save(EVIDENCE / 'brake-interface.json', canonical(meta), record)
    print('Checked seven coil sizes and 360 timing cases. No independently verified release or catch.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', action='store_true', required=True)
    parser.add_argument('--record', action='store_true')
    verify(parser.parse_args().record)
