"""Price whole robots built from bought or custom drives, with ranges.

    bin/light python3 -B architecture/model.py       (from independent/commercial)

Reads prices.csv (low, likely, high for every line) and audit.json (the project's
own card costs). Writes model.json. All output is an ESTIMATE. Each line is drawn
once per trial and used in every system, so shared uncertainty cancels.
Every separate heavy drive, custom or bought, is charged the same fan. "custom as
costed" is the exception: it repeats the project's own bill, which has none.
Not included, because it is the same for all: battery, host, structure, skin,
safety assessment of the finished robot.
"""
import csv, json, math, random
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = {r['id']: r for r in csv.DictReader((HERE / 'prices.csv').read_text().splitlines())}
A = json.loads((HERE / 'audit.json').read_text())
LIKELY = {k: float(r['likely']) for k, r in P.items()}
MIX = {'24': (8, 8, 8), '48': (16, 16, 16), '48 hands': (24, 16, 8)}   # finger, arm, heavy
SYSTEMS = {  # finger, arm, heavy, one plain sentence
    'moteus': ('c1', 'r4', 'x1', 'moteus everywhere, small supervisor per branch'),
    'smart': ('rs00', 'rs02', 'rs04', 'RobStride integrated actuators everywhere'),
    'smart rs03': ('rs00', 'rs02', 'rs03', 'the same with RobStride 03 on heavy joints, which cannot hold their rated load standing'),
    'sto': ('c1', 'r4', 'everest', 'certified torque-off drive on heavy joints, moteus elsewhere'),
    'g431': ('g431', 'r4', 'x1', 'bare ST boards on fingers, moteus elsewhere'),
    'servo+smart': ('servo', 'rs02', 'rs04', 'bus servos on fingers, RobStride on arms and heavy joints'),
    'servo+moteus': ('servo', 'r4', 'x1', 'bus servos on fingers, moteus on arms and heavy joints'),
    'custom lean': ('custom', 'custom', 'custom', 'custom cards with the same small supervisor'),
    'custom as costed': ('rev', 'rev', 'rev', "the project's custom cards, protection on every motor"),
    'custom per motor': ('rev', 'rev', 'rev', 'the same with the fan every other separate heavy drive is charged'),
    'moteus per motor': ('c1', 'r4', 'x1', "moteus with the project's protection adapter on every motor"),
    'moteus x1 arms': ('c1', 'x1', 'x1', 'moteus with the 54 V x1 on arms instead of the 44 V r4.11'),
}
INTEGRATED = {'servo', 'rs00', 'rs02', 'rs03', 'rs04'}
# Drives with a way to be stopped one at a time without their processor, docs VETO.md. RobStride: no schematic found. Bus servos: not checked.
STOP = {'c1': ('stop_lead',), 'r4': ('stop_lead',), 'x1': ('stop_lead',), 'g431': ('stop_lead', 'stop_solder'),
        'everest': ('stop_lead',), 'custom': ('stop_card',)}
STOP_STEP = {'1x24': 1., '10x24': .5, '100x24': .4}     # price against order size, from the reset lead in studies/mincustom: 9.8, 4.9, 4.0 USD
SECOND = ('rs04', 'stop_lead', 'stop_solder', 'stop_card', 'stop_out', 'h_stop', 'proto_stop')   # added later, own random stream
TIER = {'c1': (69, 65, 61), 'r4': (94, 86, 78), 'x1': (175, 165, 155)}


def near(table, robots, joints):
    """Card costs were computed at fixed order sizes. Interpolate on log(motors ordered), within 24..12000."""
    pts = sorted({int(k.split('x')[0]) * 24: v for k, v in table.items() if k.endswith('x24')}.items())
    n = min(max(robots * joints, pts[0][0]), pts[-1][0])
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if a <= n <= b:
            t = math.log(n / a) / math.log(b / a)
            mix = lambda p, q: p + t * (q - p)
            return {k: mix(x[k], y[k]) for k in x} if isinstance(x, dict) else mix(x, y)


def cards_needed(f, a, h):
    """60 A branches: eight fingers, four arms or two heavy joints each. See supervisor.py."""
    return math.ceil(f / 8) + math.ceil(a / 4) + math.ceil(h / 2)


def drive_price(kind, count, p):
    """Published quantity step, plus the drawn departure from the likely price."""
    if kind in TIER:
        one, ten, hundred = TIER[kind]
        step = hundred if count >= 100 else ten if count >= 10 else one
        return step + p[kind] - LIKELY[kind]
    return p[{'servo': 'servo_F'}.get(kind, kind)]


def robot(name, mix, robots, p=LIKELY, stops=False):
    """Recurring cost of one robot, by group. stops: also one stop per joint on every drive that has a path for it."""
    kinds, count = SYSTEMS[name][:3], MIX[mix]
    n = sum(count); loaded = count[1] + count[2]; scale = n / 24
    g = dict.fromkeys(('drives and actuators', 'motors and gears', 'position sensors', 'force sensors and their electronics',
                       'supervisor cards and clamps', 'brakes', 'wiring, bus and main power', 'mounts and fans',
                       'labour', 'spares', 'landed cost'), 0.)
    custom = kinds[0] in ('custom', 'rev'); each = name == 'moteus per motor'
    lean = near(A['custom_lean'], robots, n)
    region = A['totals']['region']
    volume = near({f'{k}x24': v['region'] for k, v in A['as_costed'].items()}, robots, n) - A['as_costed']['1']['region']
    for job, kind, q in zip('FAH', kinds, count):
        g['force sensors and their electronics'] += q * p['force_' + job]
        if kind == 'custom':
            g['drives and actuators'] += q * lean[{'F': 'P', 'A': 'arm', 'H': 'H'}[job]] * p['card_scale']
        elif kind == 'rev':
            one = region['cards'][{'F': 'P-m4', 'A': 'arm-m4', 'H': 'H-m4'}[job]]
            g['drives and actuators'] += q * (one + volume / 24) * p['card_scale']
        else:
            g['drives and actuators'] += q * drive_price(kind, robots * sum(c for c, k in zip(count, kinds) if k == kind), p)
            if kind == 'g431': g['drives and actuators'] += q * p['g431_fw']
            if not each: g['force sensors and their electronics'] += q * p['adc']         # the adapter reads the sensors
            if job != 'F' and not each: g['supervisor cards and clamps'] += q * p['bank']
        if kind not in INTEGRATED:
            g['motors and gears'] += q * p['motor_' + job]
            g['position sensors'] += q * (p['enc_two'] if kind == 'rev' else p['enc_out'] + (p['enc_chip'] if kind == 'custom' else 0))
        else:
            g['wiring, bus and main power'] -= q * p['leads']
        if job == 'H' and kind not in INTEGRATED and name != 'custom as costed': g['mounts and fans'] += q * p['fan']
        if stops and kind in STOP and not each:
            g['supervisor cards and clamps'] += q * (p['stop_out'] + near(STOP_STEP, robots, n) * sum(p[k] for k in STOP[kind]))
        if job != 'F':
            g['brakes'] += q * (p['brake_motor'] if kind not in INTEGRATED else p['brake_arm_out' if job == 'A' else 'brake_heavy_out'])
    if kinds[0] == 'rev' or each:                      # one coil card per loaded joint is part of the project's total
        g['supervisor cards and clamps'] = scale * (region['lines']['second brake coil cards'] + region['lines']['second brake coil services']
                                                    + 180 + 96 + 208)          # sink, permission ports, release converters
        if each: g['supervisor cards and clamps'] += n * near({f'{k}x24': v['adapter_each'] for k, v in A['as_costed'].items()}, robots, n)
    else:
        s = cards_needed(*count)
        g['supervisor cards and clamps'] += s * (near(A['supervisor'], robots, n) * p['sup_scale'] + p['resistor'])
    if custom:
        g['wiring, bus and main power'] += math.ceil(n / 4) * p['gateway']
    else:
        if not each: g['force sensors and their electronics'] += math.ceil(n / 4) * p['hub']
        on_can = n - (count[0] if kinds[0] == 'servo' else 0)
        g['wiring, bus and main power'] += (math.ceil(on_can / 3) + (math.ceil(count[0] / 8) if kinds[0] == 'servo' else 0)) * p['port']
        if kinds[0] == 'servo': g['wiring, bus and main power'] += math.ceil(count[0] / 8) * p['servo_rail']
    g['wiring, bus and main power'] += scale * (p['harness'] + p['main'])
    g['mounts and fans'] += n * p['mount']
    g['labour'] = n * p['minutes'] / 60 * p['labour_rate']
    g['spares'] = p['spares'] * (g['drives and actuators'] + g['supervisor cards and clamps'])
    g['landed cost'] = (p['landed'] - 1) * (sum(g.values()) - g['labour'])
    g['total'] = sum(g.values())
    return g


def one_off(name, p=LIKELY, stops=False):
    """Development, tooling and three years of upkeep that do not repeat per robot."""
    kinds = SYSTEMS[name][:3]
    c = (p['h_stop'] * p['rate_eng'] + p['proto_stop'] if stops and set(kinds) & set(STOP) and name != 'moteus per motor' else 0) + p['fixture'] + p['h_super'] * p['rate_eng'] + p['proto_super']
    if kinds[0] in ('custom', 'rev'):
        c += (p['h_custom'] + p['h_custom_keep']) * p['rate_eng'] + p['proto_custom']
    if 'g431' in kinds:
        c += p['h_g431'] * p['rate_eng']
    return c


def draw(rng):
    return {k: rng.triangular(float(r['low']), float(r['high']), float(r['likely'])) for k, r in P.items()}


def draws(n, seed):
    """n trials. Lines in SECOND come from their own stream, so adding them left every earlier draw unchanged."""
    a, b = random.Random(seed), random.Random(seed + 1); out = []
    tri = lambda rng, r: rng.triangular(float(r['low']), float(r['high']), float(r['likely']))
    for _ in range(n):
        d = {k: tri(a, r) for k, r in P.items() if k not in SECOND}
        out.append(d | {k: tri(b, P[k]) for k in SECOND})
    return out


def pct(v, q):
    v = sorted(v); x = q * (len(v) - 1); i = int(x)
    return v[i] + (x - i) * (v[min(i + 1, len(v) - 1)] - v[i])


def band(v): return [pct(v, .05), pct(v, .5), pct(v, .95)]


def spread(mix, robots, trials=2000, seed=20261221, stops=False):
    trial = draws(trials, seed)
    cost = {s: [robot(s, mix, robots, p, stops)['total'] for p in trial] for s in SYSTEMS}
    ref = cost['custom lean']
    return {s: dict(likely=robot(s, mix, robots, stops=stops)['total'], p5_p50_p95=band(v),
                    minus_custom_lean=band([x - y for x, y in zip(v, ref)]),
                    cheaper_than_custom_lean=sum(x < y for x, y in zip(v, ref)) / trials) for s, v in cost.items()}


def tornado(s, ref, mix, robots, top=10):
    """Move one line from its low to its high value, all others likely. Bigger swing, bigger influence."""
    f = lambda p: robot(s, mix, robots, p)['total'] - (robot(ref, mix, robots, p)['total'] if ref else 0)
    rows = []
    for k, r in P.items():
        a, b = (f(LIKELY | {k: float(r[e])}) for e in ('low', 'high'))
        rows.append(dict(line=k, at_low=a, at_high=b, swing=abs(b - a)))
    return sorted(rows, key=lambda r: -r['swing'])[:top]


TRY = lambda limit=5000: (*range(1, 101), *range(110, 1001, 10), *range(1100, limit + 1, 100))


def first_win(s, mix, p=LIKELY, limit=5000, stops=False, extra=None, ref='custom lean'):
    """Smallest robot count at which custom's saving repays its extra one-off cost, or None."""
    if extra is None: extra = one_off(ref, p, stops) - one_off(s, p, stops)
    return next((n for n in TRY(limit) if n * (robot(s, mix, n, p, stops)['total'] - robot(ref, mix, n, p, stops)['total']) >= extra), None)


def equal(mix='24', trials=2000):
    """moteus against custom with the same fan, at each level of protection, with and without the extra supply capacitors."""
    bare = lambda p: p | {'bank': 0.}; out = {}; trial = draws(trials, 20261221)
    for label, s, ref, stops in (('one card per branch', 'moteus', 'custom lean', False), ('branch card plus a stop per joint', 'moteus', 'custom lean', True),
                                 ('the same, x1 on arms', 'moteus x1 arms', 'custom lean', True), ('protection on every motor', 'moteus per motor', 'custom per motor', False)):
        rows = out[label] = {}
        for caps, f in (('capacitors on both', lambda p: p), ('no extra capacitors on moteus', bare)):
            if caps[0] == 'n' and s == 'moteus per motor': continue           # the adapter contains its capacitors
            gap = lambda n, p: robot(s, mix, n, f(p), stops)['total'] - robot(ref, mix, n, f(p), stops)['total']
            rows[caps] = dict(moteus=robot(s, mix, 1, f(LIKELY), stops)['total'], custom=robot(ref, mix, 1, f(LIKELY), stops)['total'],
                              custom_saves_per_robot={n: gap(n, LIKELY) for n in (1, 10, 100)}, moteus_cheaper_at_10=sum(gap(10, p) < 0 for p in trial) / trials,
                              robots_to_repay={str(x): first_win(s, mix, f(LIKELY), stops=stops, extra=x, ref=ref) for x in (25000, 100000, 251000, 390000)})
    return out


def dear_actuators(mix='24'):
    """CubeMars list prices in the integrated-actuator row: AK40-10 99.90, AK70-10 398.90, AK10-9 698.90 to 798.90."""
    out = {}
    for heavy in (698.9, 798.9):
        p = LIKELY | {'rs00': 99.9, 'rs02': 398.9, 'rs04': heavy}
        out[str(heavy)] = dict(total=robot('smart', mix, 1, p)['total'], robots_to_repay=first_win('smart', mix, p))
    return out


def crossover(mix, trials=250):
    trial = draws(trials, 7); out = {}
    for s in ('moteus', 'sto', 'smart', 'servo+moteus', 'servo+smart'):
        v = [first_win(s, mix, p) for p in trial]
        ok = sorted(x for x in v if x)
        out[s] = dict(likely=first_win(s, mix), wins_by_100=sum(x <= 100 for x in ok) / trials,
                      wins_by_1000=sum(x <= 1000 for x in ok) / trials, never_by_5000=1 - len(ok) / trials)
    return out


def one_off_grid(mix='24'):
    """Robots to repay a chosen extra one-off cost, likely prices. None: not within 5,000."""
    test = TRY(); out = {}
    for s in ('moteus', 'sto', 'smart', 'servo+smart'):
        save = [(n, n * (robot(s, mix, n)['total'] - robot('custom lean', mix, n)['total'])) for n in test]
        out[s] = {str(x): next((n for n, v in save if v >= x), None) for x in (25000, 50000, 100000, 200000, 390000)}
    return out


def adapter_grid():
    """Project's own totals. Robots to repay an extra one-off cost, against the adapter price per motor."""
    rows = []
    for adapter in (0, 25, 50, 75, 100, 125, 158.41):
        row = dict(adapter_USD=adapter)
        for nre in (50000, 100000, 300000):
            row[str(nre)] = None
            for n in range(1, 5001):
                k = {f'{q}x24': v for q, v in A['as_costed'].items()}
                a = near(k, n, 24)
                if n * (a['buy'] + 24 * (adapter * a['adapter_each'] / A['adapter_USD_per_motor'] - a['adapter_each']) - a['region']) >= nre:
                    row[str(nre)] = n; break
        rows.append(row)
    return rows


def stripped(mix='24', robots=10, drive=60.):
    """Weakest assumption for the integrated actuators: what if their motors were sold without the drive?
    Price each bare motor at the integrated actuator less `drive` dollars and give custom that motor."""
    p = LIKELY | {'motor_F': LIKELY['rs00'] - drive, 'motor_A': LIKELY['rs02'] - drive, 'motor_H': LIKELY['rs04'] - drive}
    gap = robot('smart', mix, robots, p)['total'] - robot('custom lean', mix, robots, p)['total']
    base = robot('smart', mix, robots)['total'] - robot('custom lean', mix, robots)['total']
    count = MIX[mix]
    spend = sum(q * LIKELY['motor_' + j] for q, j in zip(count, 'FAH')) * LIKELY['landed']
    return dict(smart_minus_custom_as_priced=base, smart_minus_custom_stripped=gap, uniform_motor_discount_to_tie=-base / spend,
                robots_to_repay_stripped=first_win('smart', mix, p))


def capability():
    """Does the bought actuator reach the project's joint numbers? Speeds in rpm, torques in N.m at the joint.
    No-load speed is scaled with supply voltage, which is a hand estimate. Needs are b4a9646:revb/profiles.json."""
    rpm = 60 / (2 * math.pi)
    speed = {v: 195 * v / 48 for v in (37.8, 26.1)}; four = {v: 200 * v / 48 for v in (37.8, 26.1)}
    return dict(
        heavy_need=dict(rated=17.28, peak=34.56, speed_rpm=12 * rpm), rs04=dict(rated_at_50rpm=40, rated_locked=28.5, peak=120, no_load_rpm_at_48V=200, no_load_rpm_full_battery=four[37.8],
                    no_load_rpm_empty_battery=four[26.1], supply_V_for_12_rad_s_unloaded=48 * 12 * rpm / 200),
        rs03=dict(rated_at_100rpm=21, rated_locked=13, peak=60, no_load_rpm_at_48V=195,
                    no_load_rpm_full_battery=speed[37.8], no_load_rpm_empty_battery=speed[26.1], supply_V_for_12_rad_s_unloaded=48 * 12 * rpm / 195),
        arm_need=dict(rated=3.2, peak=9.6), rs02=dict(rated=7, peak=17), finger_need=dict(rated=.28, peak=.7),
        rs00=dict(rated=5, peak=14), xl330=dict(stall_at_5V=.52), xc330=dict(stall_at_5V=.93))


def rounded(x):
    if isinstance(x, dict): return {str(k): rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rounded(v) for v in x]
    return round(x, 3 if abs(x) < 10 else 1) if isinstance(x, float) else x


def report():
    d = dict(label='estimate', trials=2000, systems={k: v[3] for k, v in SYSTEMS.items()}, robots={}, with_joint_stops={}, groups={}, one_off={})
    for mix in MIX:
        for n in (1, 10, 100):
            d['robots'][f'{mix} | {n}'] = spread(mix, n)
        d['with_joint_stops'][f'{mix} | 1'] = spread(mix, 1, stops=True)
        d['groups'][mix] = {s: robot(s, mix, 1) for s in SYSTEMS}
    trial = draws(2000, 3)
    d['one_off'] = {s: dict(likely=one_off(s), likely_with_joint_stops=one_off(s, stops=True), p5_p50_p95=band([one_off(s, p) for p in trial])) for s in SYSTEMS}
    d['equal_terms_24'] = equal(); d['dear_actuators_24'] = dear_actuators()
    d['sensitivity'] = {'servo+smart total': tornado('servo+smart', None, '24', 1), 'moteus minus custom lean': tornado('moteus', 'custom lean', '24', 10),
                        'servo+smart minus custom lean': tornado('servo+smart', 'custom lean', '24', 10)}
    d['crossover'] = {m: crossover(m) for m in ('24', '48')}
    d['capability'] = capability()
    d['stripped_motor_case'] = stripped()
    d['one_off_grid'] = one_off_grid()
    d['project_adapter_grid'] = adapter_grid()
    return rounded(d)


if __name__ == '__main__':
    d = report()
    (HERE / 'model.json').write_text(json.dumps(d, indent=1) + '\n')
    for k, v in d['robots'].items():
        print(k)
        for s, r in v.items(): print(f"  {s:17s} {r['likely']:9.0f}  {r['p5_p50_p95']}  vs lean {r['minus_custom_lean']}  P(cheaper) {r['cheaper_than_custom_lean']}")
    for k in ('equal_terms_24', 'dear_actuators_24', 'one_off', 'crossover', 'capability', 'stripped_motor_case', 'one_off_grid', 'project_adapter_grid'): print(k, json.dumps(d[k]))
    for k, v in d['sensitivity'].items(): print(k, [(r['line'], round(r['swing'])) for r in v])
    print(json.dumps(d['groups']['24'], indent=0))
