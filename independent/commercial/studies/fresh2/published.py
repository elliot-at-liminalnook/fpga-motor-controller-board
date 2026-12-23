"""25 numbers of RECOMMENDATION.md and WHERE-CUSTOM.md, worked out again from the stored result files. SPDX-License-Identifier: MIT

    bin/light python3 -B studies/fresh2/published.py            prints the table, writes results/numbers.json

Each row holds the sentence as published, what the stored rows give, and our verdict. The verdict is a person's reading; the numbers are computed.
`published` is looked up in the page: a row says "page changed" when the sentence is no longer there. Reading stored results again cannot show
that a simulation was right. It shows only whether the page says what the simulation gave."""
import csv, gzip, io, json, subprocess as sp, sys
from pathlib import Path
TOP = Path(__file__).resolve().parents[2]; ROOT = TOP.parents[1]; DOC = ROOT / 'docs/independent-commercial'; OUT = Path(__file__).resolve().parent / 'results/numbers.json'
_c = {}
R, W = 'RECOMMENDATION.md', 'WHERE-CUSTOM.md'


def J(f):
    if f not in _c: _c[f] = json.loads((TOP / f).read_text())
    return _c[f]


def reve(path):
    """A file of the Revision E team. From the folder, else from Git; None when this copy does not hold it."""
    p = ROOT / path
    b = p.read_bytes() if p.exists() else sp.run(['git', 'show', f'HEAD:{path}'], cwd=ROOT, capture_output=True).stdout
    return list(csv.DictReader(io.StringIO((gzip.decompress(b) if path.endswith('.gz') else b).decode()))) if b else None


def shares(case, time):
    d = J('studies/shake/results.json')['cases'][case][time]['share']; return [round(100 * d[k]) for k in ('stock', 'custom', 'sense', 'fork')]


def months(who, what, hours='15'): return [round(x) for x in J('studies/schedule/results.json')['by_weekly_hours'][hours]['months'][who][what]]


def heavy(way, field, sides=('reversed', 'forward')): return [J('studies/weakout/results/faults.json')['heavy_all_shares'][way][s][field] for s in sides]


def by_share(ratio, way, share): return J('studies/weakout/results/faults.json')['tables'][ratio][way][share]['past_plan_mm'][1]
def early(ratio, way, share): return J('studies/currentcheck/results/partial.json')['gears'][ratio][way][share]['worst_past_plan_mm']


def catches():
    t = reve('reve/evidence/rack_budget_fresh-summary.csv')
    return None if t is None else {r['action']: int(r['captured']) for r in t if r['action'] in ('wait10', 'wait20', 'wait30', 'corner110_80_10')}


def believed(way):
    a = J('studies/weakout/results/faults.json')['heavy_all_shares'][way + ', program believes it']; n = sum(a[s]['noticed_by_drive'] for s in a); return [n, sum(a[s]['runs'] for s in a)]


VOLT, BOTH, NEW, EARLY = 'moteus, check and voltage rule', 'moteus, check and both rules', 'Revision E newest, monitor', 'Revision E early'
HOLDS, COND, NOT = 'holds', 'condition missing', 'does not hold'
# page, sentence as published, function that gives the stored value, verdict, remark
ROWS = [
    (R, '| Bought drives plus our add-ons | 94% | 59% |', lambda: [shares('base', 'as_drawn')[0], shares('base', 'free_time')[0]], HOLDS, ''),
    (R, '| Revision E | 1% | 21% |', lambda: [shares('base', 'as_drawn')[1], shares('base', 'free_time')[1]], HOLDS, ''),
    (R, 'bought drives win 53% with free time and Revision E 28%', lambda: [round(100 * J('studies/weakout/results/credit.json')['cases']['both']['free_time']['share'][k]) for k in ('stock', 'custom')], HOLDS, ''),
    (R, 'In 83 to 85% of these draws the leg moves further', lambda: sorted({round(100 * v) for v in J('studies/shake/results.json')['common']['beyond_allowance']['leg'].values()}), HOLDS, ''),
    (R, '**Expect about 33 months to a tested two-joint arm, against 70 with Revision E.**', lambda: [months('moteus', 'arm')[1], months('custom', 'arm')[1]], HOLDS, ''),
    (R, 'Eight trials in ten fell between 24 and 53 months for moteus, and 52 and 95 for Revision E', lambda: [months('moteus', 'arm')[::2], months('custom', 'arm')[::2]], HOLDS, ''),
    (R, '| 8 | 5 / 33 months | 59 / 128 months |', lambda: [months(w, k, '8')[1] for w, k in (('moteus', 'first'), ('custom', 'first'), ('moteus', 'arm'), ('custom', 'arm'))], HOLDS, ''),
    (R, 'about $31,000 and 43 months with moteus, or $48,000 and 99 months with Revision E', lambda: [round(J('studies/schedule/results.json')['routes'][w][k][1], -3 if 'cash' in k else 0) for w in ('moteus', 'custom') for k in ('cash_to_24', 'months_to_24')], HOLDS, ''),
    (R, '**Closed actuators cost $3,000 to $3,900 less for 24 joints.**', lambda: (lambda r: [round(r['moteus']['likely'] - r[w]['likely']) for w in ('smart', 'servo+smart')])(J('architecture/model.json')['with_joint_stops']['24 | 1']), HOLDS, ''),
    (R, 'the worst simulated hand end 77 mm past its plan with 15:1 gears', lambda: dict(brake_20_ms=[early('15:1', 'as sold', '0.3'), early('15:1', 'Revision E', '0.3')], brake_32_ms=[by_share('15:1', 'moteus, check at 2', '-0.3'), by_share('15:1', EARLY, '-0.3')]), COND,
     'The 77 mm needs a 20 ms brake. A later study with a 32 ms brake, the slow end of what our stop boards allow, gives 124 mm on other machines. The "within 4 mm" beside it comes from that later study'),
    (W, 'With 8:1 gears, 128 and 134 mm.', lambda: dict(brake_20_ms=[early('8:1', 'as sold', '0.3'), early('8:1', 'Revision E', '0.3')], brake_32_ms=[by_share('8:1', 'moteus, check at 2', '-0.3'), by_share('8:1', EARLY, '-0.3')]), COND, 'Also with a 20 ms brake. The later study with 32 ms gives 159 and 165 mm'),
    (R, 'Each noticed all 960 faults on a falling joint', lambda: dict(noticed=[sum(heavy(w, 'noticed_by_drive')) for w in (VOLT, NEW)], runs=sum(heavy(VOLT, 'runs')), lowering=sum(x['lower'][1] for x in heavy(VOLT, 'by_motion')), machines=heavy(VOLT, 'machines')), COND, 'Only 320 of the 960 runs lower the load. The others hold or lift it. They come from 60 machines, and from one form of the fault: with half the asked output instead, the same page has Revision E miss 3 of 18'),
    (W, 'the joint turned up to 86 mm further along its path, against 8 mm on Revision E', lambda: [max(x[1] for x in heavy(w, 'beyond_stop_mm')) for w in (VOLT, NEW)], NOT, 'Our own stored runs hold a worse one: 102 mm on moteus. The 86 and 8 come from a reviewer whose runs are not in the table'),
    (R, 'both miss about half the cases where the program believes its own wrong voltage', lambda: {w: believed(w) for w in (VOLT, BOTH, NEW)}, COND, 'True for the voltage rule alone. With both of our rules, as in the virtual joint, moteus noticed 197 of 240 and missed 18%'),
    (W, '52 mm on moteus as sold, 19 mm with our check, 17 mm on Revision E', lambda: [early('15:1', w, '1') for w in ('as sold', 'current check 2', 'Revision E')], COND, 'The row does not say that this too is a 20 ms brake'),
    (W, 'At half voltage: 45, 39 and 17 mm', lambda: [early('15:1', w, '0.5') for w in ('as sold', 'current check 2', 'Revision E')], HOLDS, ''),
    (W, 'It stopped 1 of 400 healthy x1 machines', lambda: (lambda s: [[s['score']['boards']['x1']['2 x, 2'][k] for k in ('any', 'of')], [s['more']['x1, own motors'][k] for k in ('any', 'of')]])(J('studies/currentcheck/results/stops.json')), COND, 'The limit was chosen on the first 200. The honest count is 0 of 200 fresh ones, which still allows 1.5%'),
    (R, 'the hand goes 71 to 106 mm past its path with the 24 to 32 ms brake', lambda: [round(J('studies/guardpack/results/again.json')['brake'][w][b]) for w in ('moteus', 'reve') for b in ('24', '32', '20')], HOLDS, 'Six machines. The virtual joint gives other numbers because it counts from a planned stop'),
    (R, 'Revision E noticed a sensor 3 A wrong in 48 of 48 simulated runs, and moteus in none', lambda: {k: v['by_fault']['current offset 3 A'] for k, v in J('studies/guardpack/results/again.json')['score'].items()}, COND,
     'Only with limits fitted to each drive. With one shared set, Revision E also sees 0 of 48. With its best limits moteus saw 1 of 48. 48 runs are 8 machines'),
    (R, 'noticed half of 160 simulated faults within 0.063 ms', lambda: [J('studies/revenew/review.json')['notice'][k] for k in ('median_us', 'cases', 'longest_ms')], HOLDS, ''),
    (R, 'Our outside board takes 9 to 65 ms', lambda: [x[1] for x in heavy('moteus, check and outside sensors', 'notice_ms')], NOT, 'That range is for a slipped angle sensor in an early study. For weak wrong voltages the outside board took up to 367 ms, and missed one of 960'),
    (R, 'The outside board stopped 3 of them', lambda: [J('studies/guardpack/results/counting.json')[k] for k in ('arms', 'hours_each')] + [J('studies/guardpack/results/counting.json')['card_stops_by_reason']['31']], HOLDS, ''),
    (R, 'caught 159 of 160 legs when it engaged within 10 ms, 98 at 20 ms and 17 at 30 ms', catches, COND, 'For the nominal spring and damper. With 10% more stiffness and 20% less damping the same page gives 111 of 160 at 10 ms'),
    (R, 'Without one, even a perfect drive passed 0 of 24 gentle-force tests', lambda: {r['joint']: [r['ok'], r['n']] for r in J('studies/quiethw/need.json')['rows'] if r['kind'] == 'perfect' and r['loop'] == 'none'}, COND, 'For a cable finger with friction. A finger without friction passed 22 of 24 without a force sensor'),
    (W, 'It passed 46 of 48 simulated fingers in one noise test and 40 of 48 in another', lambda: (lambda n: [sum(r['ok'] for r in n['deciding'] if r['cell'].startswith('new at every')), sum(r['ok'] for r in n['deciding'] if r['cell'].startswith('repeats')), next(r['ok'] for r in n['rows'] if r['case'] == 'with the amplifier')])(J('studies/forkspec/noise.json')), HOLDS, '')]


def work():
    out = []
    for page, said, f, verdict, note in ROWS:
        there = said in (DOC / page).read_text(); v = f(); out.append(dict(page=page, published=said.strip('*| '), stored=v, verdict='no source in this copy' if v is None else verdict if there else 'page changed', remark=note))
    return out


def main():
    rows = work(); count = {v: sum(r['verdict'] == v for r in rows) for v in dict.fromkeys(r['verdict'] for r in rows)}
    for r in rows: print(f"{r['verdict']:18} {r['published'][:88]:88} {json.dumps(r['stored'])[:150]}")
    print(count); OUT.parent.mkdir(exist_ok=True); OUT.write_text(json.dumps(dict(command='bin/light python3 -B studies/fresh2/published.py', label='stored results read again; no simulation was repeated', count=count, rows=rows), indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__': main()
