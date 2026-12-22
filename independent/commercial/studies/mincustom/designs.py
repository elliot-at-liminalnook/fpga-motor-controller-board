"""Cost, effort and risk score of three minimal custom boards against Revision E as costed.

    bin/light python3 -B -m studies.mincustom.designs     (from independent/commercial, about 5 s)

Every cost, hour and risk weight is an ESTIMATE. The risk figures are our judgment made explicit, so that you can change
them. Only the ranking is meant to be used, and only where it survives the random changes made here. Writes designs.json.
"""
import csv, json, random
from pathlib import Path
from studies.mincustom.spice import DETECT, LIKELY_DETECT

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
SP = json.loads((HERE / 'spice.json').read_text()); AUDIT = json.loads((ROOT / 'architecture/audit.json').read_text())
BOM = list(csv.DictReader((HERE / 'bom.csv').read_text().splitlines()))
SETUP = 273.                          # USD per order and design. Fitted to the project's cost code: 124.23 at 7 cards, 85.95 at 1,400
AREA = {'A-hub': 50, 'A-tail': 2, 'S-lead': 1, 'Clamp': 20, 'B': 42, 'C': 31}    # cm2, estimates. S-lead: angle sensor to watcher
PCB = {'A-hub': .1, 'A-tail': .1, 'S-lead': .1, 'Clamp': .15, 'B': .2, 'C': .35}               # USD per cm2. C: six layers, heavy copper
QTY = (5, 50, 500)


SETUP_BY = {'A-tail': 60., 'S-lead': 60.}   # leads share the hub's order and panel. Our estimate


def price(design, n):
    """USD for one board when n are ordered. Parts interpolated between 5, 50 and 500 on a log scale."""
    import math
    x = math.log10(max(5, min(500, n)) / 5); i = min(int(x), 1); f = x - i; cols = ('usd5', 'usd50', 'usd500')
    parts = sum(int(r['qty']) * (float(r[cols[i]]) * (1 - f) + float(r[cols[i + 1]]) * f) for r in BOM if r['design'] == design)
    y = .95                                                                    # project yield
    return (parts + AREA[design] * PCB[design]) / y + SETUP_BY.get(design, SETUP) / n


# Engineering hours: design, layout, firmware, tests on real hardware. low, likely, high.
# keep: hours to maintain it in ONE year, for every option. architecture/prices.csv h_custom_keep covers three years (300, 900, 2400), so it is divided
# by three. The small boards' figures are our judgment. The fork is set at two thirds of Revision E because most of its firmware stays the maker's.
EFFORT = {
    'A': dict(hours=(120, 260, 600), money=(1500, 4000, 9000), keep=(20, 60, 150)),
    'A + clamp': dict(hours=(170, 360, 800), money=(3000, 7000, 15000), keep=(30, 80, 200)),
    'B': dict(hours=(150, 350, 900), money=(2000, 6000, 15000), keep=(30, 80, 200)),            # architecture/prices.csv h_super, proto_super. Includes sensors
    'A + B': dict(hours=(220, 500, 1250), money=(3000, 9000, 22000), keep=(40, 120, 300)),
    'C + hub + clamp': dict(hours=(620, 1340, 3100), money=(12000, 32000, 85000), keep=(75, 200, 530)),
    'Revision E as costed': dict(hours=(1150, 2850, 6900), money=(17000, 56000, 155000), keep=(100, 300, 800)),   # architecture/prices.csv
}
RATE = 100.                           # USD an hour, project estimate


LAND = 1.1 * 1.1                      # 10% spares and 10% shipping on every board, as in architecture/model.py
BOUGHT = {'r4': (94, 86, 78), 'x1': (175, 165, 155)}                              # architecture/model.py TIER. Arms use r4, heavy joints x1


def per_robot(option, robots):
    """USD added to a 24-joint robot of moteus drives that has only a main contactor and fuses: no watcher, clamp or extra capacitors.
    8 finger, 8 arm, 8 heavy joints. One hub per 8 joints. 7 supply branches, 6 of them with joints that can return energy."""
    p = lambda d, k: k * price(d, k * robots)
    bank = 16 * 20.                                                              # extra capacitors beside loaded drives, architecture/prices.csv
    angle = p('S-lead', 24)
    a = p('A-hub', 3) + p('A-tail', 24) + angle + bank; clamp = p('Clamp', 6)
    if option == 'A': return LAND * a
    if option == 'A + clamp': return LAND * (a + clamp)
    if option == 'B': return LAND * (p('B', 7) + angle + bank)
    if option == 'A + B': return LAND * (p('A-tail', 24) + p('B', 7) + angle + bank)              # the branch cards also feed the reset tails
    if option == 'C + hub + clamp':                                               # fork replaces 8 r4 on arms and 8 x1 on heavy joints. Fingers keep tails
        tier = 2 if 8 * robots >= 100 else 1 if 8 * robots >= 10 else 0
        return LAND * (p('A-hub', 3) + p('A-tail', 8) + angle + clamp + bank + p('C', 16) - 8 * (BOUGHT['r4'][tier] + BOUGHT['x1'][tier]))
    robot = json.loads((ROOT / 'architecture/model.json').read_text())['robots']; k = min((1, 10, 100), key=lambda r: abs(r - robots))
    key = next(q for q in robot if q.replace(' ', '') == f'24|{k}'); base = robot[key]
    card = 7 * (AUDIT['supervisor']['1x24' if k == 1 else '10x24' if k == 10 else '100x24'] + 25)               # card and resistor
    return base['custom as costed']['likely'] - (base['moteus']['likely'] - LAND * (card + bank))


def held(way, notice=None):
    """Share of the push removed, against a contactor alone, when every option takes the same time to notice. 0.9: one failure in ten is never noticed."""
    ms = f'{round((notice or LIKELY_DETECT) * 1e3)} ms'; none = SP['torque_gone']['contactor alone, 10 ms release plus 32 ms drain']
    return round(.9 * (1 - SP['torque_gone'][way]['with_detection_rad_s'][ms] / none['with_detection_rad_s'][ms]), 3)


def push_row(notice=None):
    r, c, g = (held(w, notice) for w in ('reset line', 'branch cut and drain (architecture study)', 'gate input inside a forked drive'))
    return dict(zip(EFFORT, (r, r, c, r, g, g)))


PUSHES = 'Drive program or encoder fails and pushes'
# Share of each hazard removed, 0 to 1, beyond a main contactor and fuses. First row computed from the simulation, the rest judged.
HAZARD = {                                                       # weight: how much it matters to a robot builder, judged
    PUSHES:                                                    (.30, push_row()),
    'Transistor or driver chip fails':                         (.08, dict(zip(EFFORT, (.1, .1, .6, .6, .1, .8)))),
    'Returned energy with the battery path open':              (.20, dict(zip(EFFORT, (.2, .9, .9, .9, .9, .9)))),
    'Hard short in a drive or branch cable':                   (.08, dict(zip(EFFORT, (0, 0, .9, .9, 0, .8)))),
    'Load falls when power goes':                              (.15, dict(zip(EFFORT, (.8, .8, .8, .8, .8, .8)))),
    'One bad drive stops its neighbours':                      (.07, dict(zip(EFFORT, (.9, .9, .2, .8, .9, .9)))),
    # The first version gave the stock drive nothing here. Its driver chip has its own trip, set by one saved value (topics/RESETSTOP.md), so every
    # moteus option gets part credit: 189-360 A in a hard short at the low setting, against 168 A on the changed board and 517 A or more as shipped.
    'Very fast overcurrent in the motor wires':                (.05, dict(zip(EFFORT, (.5, .5, .5, .5, .7, .8)))),
    'Force limit must act without waiting for the bus':        (.07, dict(zip(EFFORT, (.4, .4, .2, .4, .5, .8)))),
}


# Likely runaways and dropped loads in 500 hours for the whole robot, copied from studies/faulttree/results.json on 2026-12-21 23:50 UTC (another
# judged study: 45 of its 53 inputs are judgment). Unlike our own points, these count harm an option ADDS: first-build bugs, dead stops, false stops.
FT_COLUMNS = {'A': 'reset', 'A + clamp': 'reset', 'B': 'cut', 'A + B': 'reset', 'C + hub + clamp': 'port', 'Revision E as costed': 'custom'}
FT = {'24 joints': dict(bare=(.163, .00662), reset=(.0373, .0697), cut=(.0367, .174), port=(.0416, .0687), custom=(.0522, .0698)),
      '1 joint': dict(bare=(.0294, .000389), reset=(.00963, .0114), cut=(.00952, .0114), port=(.014, .0116), custom=(.0245, .012))}


def from_tree(size, drops):
    """The same hazard row, from the fault tree: one minus events left over events on bare drives. Negative means the option adds more than it removes."""
    n = lambda k: FT[size][k][0] + (FT[size][k][1] if drops else 0)
    return {o: 1 - n(c) / n('bare') for o, c in FT_COLUMNS.items()}


VIEWS = {'as scored: risk removed only': None}
for size in FT:
    for drops in (False, True): VIEWS[f"{size}: {'runaways and dropped loads' if drops else 'runaways'}, including those an option causes"] = from_tree(size, drops)


def removed(option, weights=None, bend=None, push=None):
    w = weights or {h: v[0] for h, v in HAZARD.items()}; t = sum(w.values())
    share = lambda h, v: push[option] if push and h == PUSHES else v[1][option]
    return 100 * sum(w[h] * min(1, share(h, v) * (bend[h, option] if bend else 1)) for h, v in HAZARD.items()) / t


def one_off(option, pick=1, rate=RATE): e = EFFORT[option]; return (e['hours'][pick] + e['keep'][pick]) * rate + e['money'][pick]


def table():
    out = {}
    for o, e in EFFORT.items():
        r = removed(o); months = (e['hours'][1] + e['keep'][1]) / 160
        rec = {n: per_robot(o, n) for n in (1, 10, 100)}
        prog = {n: one_off(o) + n * rec[n] for n in rec}
        out[o] = dict(risk_removed_points=r, engineering_hours=e['hours'], upkeep_hours=e['keep'][1], engineering_months=months, prototypes_USD=e['money'],
                      one_off_USD=[one_off(o, k) for k in range(3)], added_per_robot_USD=rec, total_program_USD=prog,
                      points_per_1000_USD={n: 1000 * r / prog[n] for n in prog}, points_per_engineering_month=r / months)
    return out


def steps():
    """What each step up buys, in points per extra 1,000 USD at ten robots and per extra engineering month."""
    t = table(); out = {}
    for a, b in (('A', 'A + clamp'), ('A + clamp', 'A + B'), ('A + clamp', 'C + hub + clamp'), ('A + clamp', 'Revision E as costed'), ('A + B', 'Revision E as costed')):
        dr = t[b]['risk_removed_points'] - t[a]['risk_removed_points']; dc = t[b]['total_program_USD'][10] - t[a]['total_program_USD'][10]
        dm = t[b]['engineering_months'] - t[a]['engineering_months']
        out[f'{a} -> {b}'] = dict(points=dr, extra_USD_10_robots=dc, points_per_1000_USD=1000 * dr / dc, points_per_month=dr / dm)
    return out


def shake(trials=4000, seed=20261221, push=None):
    """Random hazard weights (any mix), coverage within 30 percent, cost and hours across their ranges. Share of trials each option wins."""
    rng = random.Random(seed); wins = {k: dict.fromkeys(EFFORT, 0) for k in ('most risk removed', 'points per dollar, 10 robots', 'points per month')}
    rec = {o: per_robot(o, 10) for o in EFFORT}
    for _ in range(trials):
        w = {h: rng.expovariate(1) for h in HAZARD}; bend = {(h, o): rng.uniform(.7, 1.3) for h in HAZARD for o in EFFORT}; u = rng.random()
        r = {o: removed(o, w, bend, push) for o in EFFORT}
        tri = lambda t: rng.triangular(t[0], t[2], t[1])
        hours = {o: tri(e['hours']) + tri(e['keep']) for o, e in EFFORT.items()}
        cost = {o: hours[o] * RATE + tri(e['money']) + 10 * rec[o] * rng.uniform(.8, 1.6) for o, e in EFFORT.items()}
        for k, score in (('most risk removed', r), ('points per dollar, 10 robots', {o: r[o] / cost[o] for o in r}), ('points per month', {o: r[o] / hours[o] for o in r})):
            wins[k][max(score, key=score.get)] += 1
    return {k: {o: n / trials for o, n in v.items()} for k, v in wins.items()}


def three_years(option):
    e = EFFORT[option]; return (e['hours'][1] + 3 * e['keep'][1]) * RATE + e['money'][1]


def report():
    boards = {d: {n: price(d, n) for n in QTY} for d in AREA}; H = AUDIT['totals']['region']['cards']['H-m4']; lean = AUDIT['custom_lean']
    boards['A-set: one hub, eight reset leads, eight angle leads'] = {n: price('A-hub', n) + 8 * (price('A-tail', 8 * n) + price('S-lead', 8 * n)) for n in QTY}
    boards['Revision E heavy card as costed, 8 in one robot'] = {8: H}
    boards['Revision E heavy card without repeated protection'] = {8: lean['1x24']['H'], 40: lean['5x24']['H'], 400: lean['50x24']['H']}
    return dict(label='estimate', board_USD_by_quantity=boards, options=table(), steps=steps(), hazards={h: dict(weight=v[0], share_removed=v[1]) for h, v in HAZARD.items()},
                one_off_with_three_years_upkeep_USD={o: three_years(o) for o in EFFORT},
                points_by_time_to_notice={f'{round(x * 1e3)} ms': {o: removed(o, push=push_row(x)) for o in EFFORT} for x in DETECT},
                points_when_added_risk_counts={k: {o: removed(o, push=v) for o in EFFORT} for k, v in VIEWS.items()},
                most_risk_removed_when_added_risk_counts={k: shake(push=v)['most risk removed'] for k, v in VIEWS.items()},
                wins_when_judgments_are_shaken=shake())


def rounded(x):
    if isinstance(x, dict): return {str(k): rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rounded(v) for v in x]
    return float(f'{x:.4g}') if isinstance(x, float) else x


if __name__ == '__main__':
    d = rounded(report()); (HERE / 'designs.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d, indent=1))
