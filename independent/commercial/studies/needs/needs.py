"""Requirement challenge: derive, compare, tabulate. OUR CALCULATION unless a cell says otherwise.

From independent/commercial:  bin/light python3 -B -m studies.needs.needs
Writes acceptance.csv, delivered.csv, owner.csv and results.json beside this file. About 2 s. Add --tables to print the report's tables.
"""
import csv, json, math, subprocess, sys
from pathlib import Path
from . import physics as p
from . import acceptance as a

HERE = Path(__file__).resolve().parent
BASE, REPO = HERE.parents[1], HERE.parents[3]
PIN = 'e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'
MOTEUS = BASE / 'vendor/moteus'
SYSTEMS = a.SYSTEMS
RANK = dict(yes=0, partly=1, unknown=2, no=3)


def pinned(path):
    return subprocess.check_output(['git', '-C', str(REPO), 'show', f'{PIN}:{path}'], text=True)


def tsv(name):
    return list(csv.DictReader((HERE / name).read_text().splitlines(), delimiter='\t'))


def exists(ref):
    """^ pinned project file, @ repository file, ~ vendored moteus, otherwise under independent/commercial."""
    if ref[0] == '^':
        return subprocess.run(['git', '-C', str(REPO), 'cat-file', '-e', f'{PIN}:{ref[1:]}'], capture_output=True).returncode == 0
    return ({'@': REPO, '~': MOTEUS}.get(ref[0], BASE) / ref.lstrip('@~')).exists()


def num(x):
    return '' if x is None else 'never' if isinstance(x, float) and math.isinf(x) else f'{x:.4g}'


def acceptance():
    out = []
    for r in a.rows():
        f = a.tightness(r['sense'], r['stated'], r['derived'])
        g = a.tightness(r['sense'], r['stated'], r['other'])
        out.append({**r, 'factor': f, 'verdict': a.verdict(f), 'other_factor': g, 'other_verdict': None if g is None else a.verdict(g)})
    return out


def delivered(table):
    target = {r['id']: r for r in table} | {r['id']: {**r, 'stated': None} for r in a.missing()}
    out = []
    for i, r in target.items():
        cells = a.DELIVERED.get(i, {})
        for s in a.SYSTEMS:
            v, label, src = cells.get(s, (None, 'unknown', ''))
            out.append(dict(id=i, name=r['name'], unit=r['unit'], system=s, value=v, evidence=label, source=src,
                            meets_project=a.meets(r['sense'], r['stated'], v), meets_derived=a.meets(r['sense'], r['derived'], v)))
    return out


def shared(cells):
    """Rows where both moteus as set up and Revision E have enough evidence to decide. The only rows on which their counts may stand side by side."""
    got = {(x['id'], x['system']): x['meets_derived'] for x in cells if x['id'] in DERIVED}
    ids = [i for i in sorted(DERIVED) if all(got[i, s] != 'unknown' for s in ('stock', 'settings', 'reve'))]
    return dict(rows=ids, **{s: dict(meets=sum(got[i, s] == 'yes' for i in ids), misses=[i for i in ids if got[i, s] == 'no']) for s in ('stock', 'settings', 'reve')})


def score(cells):
    """Counts over the acceptance rows with a derived value. Missing numbers N01-N03 are left out. Not a contest: each system is judged on different rows."""
    o = {}
    for s in a.SYSTEMS:
        c = [x for x in cells if x['system'] == s and x['id'][0] == 'A' and x['id'] in DERIVED]
        o[s] = {k: {v: sum(x[k] == v for x in c) for v in ('yes', 'no', 'unknown')} for k in ('meets_project', 'meets_derived')}
    return o


def owner(functions):
    """Weakest answer among the 29 challenges mapped to each of the 21 stable requirement IDs."""
    need = {r['id']: r for r in csv.DictReader(pinned('reve/reference/needs.tsv').splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE)}
    ids = sorted({x for r in need.values() for x in r['requirements'].split()})
    out = []
    for q in ids:
        rows = [f for f in functions if q in need[f['id']]['requirements'].split()]
        d = dict(requirement=q, challenges=' '.join(f['id'] for f in rows))
        for s in a.SYSTEMS:
            v = [(f[s].split()[0], f['id']) for f in rows if f[s] != 'outside']
            w = max(v, key=lambda x: RANK[x[0]]) if v else ('outside', '')
            d[s] = f'{w[0]} {w[1]}'.strip()
        out.append(d)
    return out


def proposal_values():
    """Exact number behind each proposed value, by the key in its 'from' column."""
    d = {r['id']: r['derived'] for r in a.rows() + a.missing()} | {f"{r['id']} other": r['other'] for r in a.rows() if r['other']}
    d['rate local'] = 1e3 * d['A18 other']
    d['N01 loaded'] = 1e3 * p.cutoff_time(load=p.HOLD_LOAD)
    d['travel'] = 1e3 * p.extra_travel(p.cutoff_time(), .028)
    d['drop'] = math.degrees(p.power_off_drop())
    d['pad'] = .02
    d['strength'] = 60 * p.nm_per_a('H')
    return d


CARD = json.loads((BASE / 'architecture/supervisor.json').read_text())
SUP, RESET, STO = CARD['frozen_drive'], CARD['joint_stop']['time_s'], CARD['frozen_drive']['certified_drive_s']
LOWER = CARD['lowering']['speed_that_keeps_driver_alive_rad_s']
STOPS = (('Reset wire on a moteus board, typical parts', RESET, RESET + .02), (f'Certified drive, {1e3 * STO:.1f} ms', STO, STO + .02),
         ('Supply cut by the supervisor card, two heavy joints', SUP['torque_gone_s'], .028), ('Certified drive, 50 ms', .05, .07))


def stops():
    """Every time here starts when somebody notices the fault. `left` is what the 5 mm limit leaves for noticing."""
    whole, loaded = p.cutoff_time(), p.cutoff_time(load=p.HOLD_LOAD)
    a, wake = p.fault_accel(), SUP['joint_speed_that_keeps_driver_alive_rad_s']
    out = [dict(stop=n, torque_ends_ms=1e3 * t, left_ms=1e3 * (whole - t), left_loaded_ms=1e3 * (loaded - t), travel_if_noticed_at_once_mm=1e3 * p.stuck_travel(t, b)) for n, t, b in STOPS]
    return dict(limit_ms=1e3 * whole, limit_loaded_ms=1e3 * loaded, limit_arm_ms=1e3 * p.cutoff_time(j='arm'), four_arm_card_ms=1e3 * SUP['torque_gone_four_arm_branch_s'],
                absolute_5mm_ms_by_start_speed={str(v): 1e3 * p.cutoff_time(speed=v) for v in (0, 1, 4, 12)}, stops=out,
                supply_cut_fails_when_lowering_above_rad_s=LOWER, card_only_below_rad_s=wake, card_only_if_fault_starts_below_rad_s=wake - a * whole,
                hand_mm_when_card_must_have_noticed=1e3 * p.ARM_M * a * (whole - SUP['torque_gone_s']) ** 2 / 2,
                extra_mm_by_start_speed={str(v): 1e3 * p.extra_travel(whole, .028, speed=v) for v in (0, 4, 12)},
                extra_mm_loaded=1e3 * p.extra_travel(loaded, .028, load=p.HOLD_LOAD), healthy_stop_mm_from_12_rad_s=1e3 * p.stuck_travel(0., .028, speed=12.),
                healthy_drop_mm=1e3 * p.ARM_M * p.power_off_drop())


FREEZES = (('Pushing at 60 A from rest, no load', dict()), ('Same, 17.3 N.m load pushing the same way', dict(load=p.HOLD_LOAD)), ('Same, already turning at 12 rad/s', dict(speed=12.)),
           ('Holding 90 % of what 30 A can hold', dict(amps=30., load=-.9 * p.HOLD_LOAD)), ('Holding 1 % more than 30 A can hold', dict(amps=30., load=-1.01 * p.HOLD_LOAD)))


def freezes():
    return [dict(case=n, **{f'{q} pole pairs': p.frozen(q, **k) for q in (7, 20)}) for n, k in FREEZES]


def sensitivity():
    return dict(
        balance_passes_by_delay_ms={str(m): p.balances(m / 1e3) for m in (1, 10, 40, 80, 100)},
        reference_four_times_better_adds_pct=100 * (math.hypot(1, .25) - 1),
        contact_ms_by_limit_n={str(l): 1e3 * p.contact_delay(l) for l in (5, 7, 10, 15, 20)},
        heavy_offset_ma_by_leftover_friction={str(f): 1e3 * p.heavy_offset(f) for f in (.0346, .1, .2, .39)},
        verdict_flips_with_other_choice=[r['id'] for r in acceptance() if r['other_verdict'] and r['other_verdict'] != r['verdict']],
        bandwidth_hz_by_miss={str(m): p.bandwidth_for(miss=m) for m in (.05, .1, .17, .2)},
        stiffness_khz_by_tip_n_per_m={str(k): 1e-3 * p.stiffness_rate(k) for k in (1000., 2500., 5000., 7500.)},
        skew_us_by_pair_stiffness={str(k): 1e6 * p.skew(pair_stiffness=k) for k in (1080., 11400., 52400., 200000.)},
        gear_resonance_hz={str(k): p.gear_resonance(k) for k in (243, 1614, 21762)},
        carrier_khz_for_5pct_ripple_heat={f'{l} uH': 1e-3 * p.carrier_for(l * 1e-6) for l in (8.8, 16)},
        cutoff_ms_by_travel_mm={str(m): 1e3 * p.cutoff_time(m / 1e3) for m in (1, 5, 10, 25)})


DERIVED = {r['id'] for r in a.rows() if r['derived'] is not None}


def write(name, rows):
    with (HERE / name).open('w', newline='') as f:
        w = csv.DictWriter(f, rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows([{k: num(v) if isinstance(v, (int, float)) else (f'{v[1]:.4g} after detection' if v[0] == 'after' else f'{v[1]:.4g} to {v[2]:.4g}' if v[0] == 'range' else '/'.join(map(num, v))) if isinstance(v, tuple) else '' if v is None else v for k, v in r.items()} for r in rows])


def build():
    t = acceptance()
    d, f = delivered(t), tsv('functions.tsv')
    counts = {}
    for r in t:
        counts[r['verdict']] = counts.get(r['verdict'], 0) + 1
    cells = {}
    for s in a.SYSTEMS:
        c = [r[s].split()[0] for r in f]
        cells[s] = {k: c.count(k) for k in ('yes', 'partly', 'no', 'unknown', 'outside')}
    return t, d, f, owner(f), dict(
        label='our calculation', pin=PIN, command='bin/light python3 -B -m studies.needs.needs', verdicts=counts,
        numbers=score(d), shared=shared(d), functions=cells, stops=stops(), frozen_processor=freezes(), sensitivity=sensitivity(), missing=a.missing(), proposal_exact=proposal_values())


def tables():
    """The report's tables, so that no number in them is typed by hand."""
    show = lambda v: '' if v is None else f'{v:,.0f}' if abs(v) >= 1000 else f'{v:.3g}'
    t, d, f, _, r = build()
    out = ['| | Number | Project | Derived | Verdict | Under another choice |', '|---|---|---:|---:|---|---|']
    for x in t:
        say = lambda v, f: v.replace(' than needed', '').capitalize() + ('' if f is None or v == 'physically derived' else f" ×{max(f, 1 / f):.2g}")
        other = '' if x['other'] is None else f"{show(x['other'])}, {say(x['other_verdict'], x['other_factor']).lower()}: {x['other_case']}"
        out.append(f"| {x['id']} | {x['name']}, {x['unit']} | {show(x['stated'])} | {show(x['derived']) or 'none'} | {say(x['verdict'], x['factor'])} | {other} |")
    q = r['stops']
    out += ['', '| Stop | Torque ends after the fault is noticed | Left for noticing | Left with a load pushing | Hand travel if noticed at once |', '|---|---:|---:|---:|---:|']
    out += [f"| {x['stop']} | {x['torque_ends_ms']:{'.1f' if x['torque_ends_ms'] > .1 else '.2f'}} ms | " + ' | '.join(f'{v:.1f} ms' if v > 0 else 'nothing' for v in (x['left_ms'], x['left_loaded_ms'])) + f" | {x['travel_if_noticed_at_once_mm']:.0f} mm |" for x in q['stops']]
    out += ['', '| Processor hangs while the motor is | 7 pole pairs | 20 pole pairs |', '|---|---:|---:|']
    far = lambda z: f"{z['farthest_mm']:.0f} mm, then holds" if z['settled'] else 'keeps moving'
    out += [f"| {x['case']} | {far(x['7 pole pairs'])} | {far(x['20 pole pairs'])} |" for x in r['frozen_processor']]
    letter = dict(executed='E', documented='D', simulated='S', calculated='C')
    need = {q['id']: q['topic'] for q in csv.DictReader(pinned('reve/reference/needs.tsv').splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE)}
    cell = lambda c: ' '.join([c.split()[0], *(letter[c.split()[1]] for _ in [0] if len(c.split()) > 1)])
    out += ['', '| | Challenge | Stock | Settings | Patched | + Supervisor | Certified | Rev. E |', '|---|---|---|---|---|---|---|---|']
    out += [f"| {x['id']} | {need[x['id']]} | " + ' | '.join(cell(x[s]) for s in SYSTEMS) + ' |' for x in f]
    out += ['', '| | Proposed requirement | Value | Applies to |', '|---|---|---:|---|']
    out += [f"| {x['id']} | {x['requirement']} | {x['value']} {x['unit']} | {x['applies to']} |" for x in tsv('proposed.tsv')]
    return out


def main():
    if '--tables' in sys.argv:
        return print('\n'.join(tables()))
    t, d, f, o, r = build()
    write('acceptance.csv', t)
    write('delivered.csv', d)
    write('owner.csv', o)
    (HERE / 'results.json').write_text(json.dumps(r, indent=1) + '\n')
    for x in t:
        print(f"{x['id']} {x['name'][:44]:44} {num(x['stated']):>7} {num(x['derived']):>8} {x['unit']:12} {num(x['factor']):>7} {x['verdict']:20} {num(x['other_factor'])} {x['other_verdict'] or ''}")
    print(json.dumps({k: r[k] for k in ('verdicts', 'numbers', 'shared', 'functions', 'stops', 'frozen_processor', 'sensitivity', 'proposal_exact')}, indent=1))


if __name__ == '__main__':
    main()
