"""Open up the project's $9,913 / $10,879 / $11,591 totals, line by line.

    bin/light python3 -B architecture/audit.py       (from independent/commercial)

Runs the project's OWN cost code, exported from the pinned commit with read-only
git into build/architecture/pin, and writes audit.json. Nothing is repriced: this
file only regroups the project's numbers, except the block marked LEAN, which
deletes named functions from the project's custom card and reprices the remainder
with the same project code.
"""
import io, json, subprocess, sys, tarfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIN = 'b4a964611aa18faf94900b588df1fafdd03a2535'
OUT = HERE / 'audit.json'
ORDERS = (1, 2, 5, 10, 20, 50, 100, 200, 500)

# Which function each named adapter part serves.
ROLE = {'branch switch': 'entry', 'signed supply sensing': 'services', 'independent allowance': 'services',
        'monitor': 'watch', 'clock veto': 'watch', 'window trip': 'protection', 'cross-check': 'protection',
        'storage': 'storage'}
# Functions one supervisor per supply branch can provide instead of one per motor.
SHARED = {'branch switch', 'monitor', 'clock veto', 'window trip', 'cross-check',
          'independent allowance', 'signed supply sensing'}


def pinned():
    where = HERE.parent / 'build/architecture/pin'
    if not (where / 'revc/economics.py').exists():
        where.mkdir(parents=True, exist_ok=True)
        blob = subprocess.run(['git', '-C', str(ROOT), 'archive', PIN, 'revc', 'revb/profiles.json'],
                              check=True, capture_output=True).stdout
        with tarfile.open(fileobj=io.BytesIO(blob)) as t:
            t.extractall(where, filter='data')
    sys.path.insert(0, str(where))
    from revc import installed_choice, robot_bill
    return installed_choice, robot_bill


def adapter_functions(w, boards, parts):
    """Split the 24 adapters by function. Fees follow feeders and joints, area and test minutes."""
    out = Counter()
    for b in boards:
        info = next(x for x in w['made'] if x['board'] == b.name)
        n = info['starts']
        joints = {g: float(w['BLOCKS'][g]['joints']) for g in b.blocks}
        feeders = {g: float(w['BLOCKS'][g]['feeders']) for g in b.blocks}
        area = {g: float(w['BLOCKS'][g]['cm2']) for g in b.blocks}
        for u in b.materials:
            g = ROLE[u.role]
            joints[g] = joints.get(g, 0) + u.qty * int(w['JOINTS'][u.part]['joints'])
            feeders[g] = feeders.get(g, 0) + 1
        area['storage'] = area.get('storage', 0) + 1.44 * b.storage
        area['entry'] += .60 * b.cutoff
        spread = info['lot_assembly_USD'] - info['feeders_USD']
        for g in set(joints) | set(area):
            if g in w['BLOCKS']:
                out[g] += n * (float(w['BLOCKS'][g]['USD']) + float(w['BLOCKS'][g]['test_minutes']) * .75)
            out[g] += n * .10 * area.get(g, 0)
            out[g] += info['feeders_USD'] * feeders.get(g, 0) / sum(feeders.values())
            out[g] += spread * joints.get(g, 0) / sum(joints.values())
        for p in parts:
            if p['board'] == b.name:
                out[ROLE[p['role']]] += p['lot_USD']
    return out


def card(w, board, starts):
    p = w.STANDARD
    d = board.estimate(p)
    named = sum(u.qty * starts * w.piece(u.part, starts * u.qty, p)[1] for u in board.materials)
    fees = sum(sum(w.assembly(d, q, 1).values()) for q in w.lots(starts))
    each = d['area_cm2'] * p.board_per_cm2 + d['missing_USD'] + d['test_minutes'] * p.labor_hour / 60
    return dict(each_USD=(named + fees) / starts + each, area_cm2=d['area_cm2'], solder_joints=d['solder_joints'])


def lean_cards(w, rb, need):
    """LEAN: the project's custom card without the per-motor supervisor. Same prices, fees, 95% yield."""
    out = {}
    for b in w.boards(rb.Robot('region'))[:3]:
        keep = tuple(u for u in b.materials if u.role not in SHARED) + (w.Use('motion network', 'TCAN1042HGVDRQ1'),)
        groups = tuple(g for g in b.blocks if g in ('local', 'power-light', 'power-heavy', 'services', 'feedback'))
        lean = w.Board(b.name, b.units, groups, keep, b.storage, b.bank, 0)
        starts = w.budget(need, w.STANDARD, 1)
        c = card(w, lean, starts)
        out[b.name.split('-')[0]] = c | dict(per_good_USD=c['each_USD'] * starts / need)
    return out


def supervisor_card(w, need):
    """The bought system's small card priced by the project's own board model, as a cross-check.
    TI TPS48111, one-shot, latch, UCC27517, 24 V buck, extra brake outputs and connectors are the added allowance."""
    U = w.Use
    b = w.Board('supervisor', 1, ('entry', 'watch', 'brake'),
                (U('switch and clamp', 'CSD19532Q5B', 6), U('monitor', 'MSPM0G3507SPTR'), U('compare', 'TLV3202AIDGKR', 2),
                 U('link', 'TCAN1042HGVDRQ1'), U('current', 'INA241A3IDGKR'), U('current', 'CSS2H-3920R-L500F')), 0, 'ZS', 0)
    starts = w.budget(need, w.STANDARD, 1)
    c = card(w, b, starts)
    extra = 4.50 + 1.5 + 1.0 + 5. + 9. + 10.
    return dict(each_USD=c['each_USD'] * starts / need + extra * starts / need, area_cm2=c['area_cm2'], added_allowance_USD=extra)


def run():
    ic, rb = pinned()
    w, e = rb.w, rb.e
    doc = dict(pin=PIN, label="project's own cost code executed; every input price is a project estimate or dated listing",
               totals={}, custom_lean={}, supervisor={}, as_costed={})
    for name in ('region', 'pair', 'buy'):
        s = rb.Robot(name)
        boards, parts, products = w.manufacture(s, 1)
        old = rb.replace(s, paired=False, extra_W=0.)
        base = e.services(old)
        inst = e.install(old, 1)
        total = ic.price(name, 1)
        full = rb.price(s, 1)
        lines = Counter()
        for r in base:
            if r['area'] in ('harness', 'links', 'infrastructure', 'mount'):
                lines[r['area']] += r['USD']
        lines['installation labour'] = inst['labor_USD']
        lines['gateways'] = inst['gateway_USD']
        lines['motor cards'] = inst['custom_USD']
        lines['external adapters'] = inst['adapter_USD']
        lines['purchased drives and fans'] = inst['finished_USD']
        lines['second brake coil cards'] = full['secondary_board_USD']
        lines['second brake coil services'] = full['secondary_services_USD']
        lines['wire resizing and rerouting'] = total['drive_USD'] - sum(lines.values())
        doc['totals'][name] = dict(total_USD=total['drive_USD'], adapter_USD=total['adapter_USD'], lines=dict(lines),
                                   labour_minutes=inst['labor_minutes'],
                                   cost_kinds={k: sum(b['lot_' + k + '_USD'] for b in boards)
                                               for k in ('material', 'unlisted', 'laminate', 'test', 'assembly')},
                                   cards={b['board']: b['per_good_USD'] for b in boards},
                                   services={r['item']: r['USD'] for r in base},
                                   sensors_USD=inst['instrument_USD'], motors_USD=inst['other_USD'] - 800.)
        if name == 'buy':
            made = [b for b in boards if not b['board'].startswith('gateway')]
            fun = adapter_functions(dict(BLOCKS=w.BLOCKS, JOINTS=w.JOINTS, made=made), w.boards(s)[:3], parts)
            doc['adapter_by_function_USD_per_motor'] = {k: v / 24 for k, v in sorted(fun.items(), key=lambda t: -t[1])}
            doc['adapter_USD_per_motor'] = total['adapter_USD'] / 24
            doc['products'] = [{k: p[k] for k in ('product', 'per_robot', 'unit_USD', 'lot_USD')} for p in products]
    c, b = doc['totals']['region']['cards'], doc['totals']['buy']['cards']
    price = {p['product']: p['unit_USD'] for p in doc['products']}
    doc['marginal_drive_USD'] = {
        'P': dict(custom=c['P-m4'] - b['P-c1'], bought=price['moteus-c1']),
        'arm': dict(custom=c['arm-m4'] - b['arm-x1'], bought=price['moteus-x1']),
        'H': dict(custom=c['H-m4'] - b['H-x1'], bought=price['moteus-x1'] + price['x1-12V-fan'])}
    for n in ORDERS:
        doc['as_costed'][n] = {k: ic.price(k, n)['drive_USD'] for k in ('region', 'pair', 'buy')} | dict(
            adapter_each=ic.price('buy', n)['adapter_USD'] / 24)
        for axes in (24, 48):
            doc['custom_lean'][f'{n}x{axes}'] = {k: v['per_good_USD'] for k, v in lean_cards(w, rb, n * axes // 3).items()}
            doc['supervisor'][f'{n}x{axes}'] = supervisor_card(w, n * axes * 7 // 24)['each_USD']
    doc['supervisor_card'] = supervisor_card(w, 7)
    p = w.STANDARD
    doc['process'] = dict(assembly_yield=p.good, labour_USD_h=p.labor_hour, spare_kits=p.spare_kits, board_USD_cm2=p.board_per_cm2)
    return doc


def rounded(x):
    if isinstance(x, dict): return {str(k): rounded(v) for k, v in x.items()}
    if isinstance(x, list): return [rounded(v) for v in x]
    return round(x, 4) if isinstance(x, float) else x


if __name__ == '__main__':
    doc = rounded(run())
    OUT.write_text(json.dumps(doc, indent=1) + '\n')
    for k in ('totals', 'adapter_by_function_USD_per_motor', 'marginal_drive_USD', 'as_costed', 'supervisor_card'):
        print(k, json.dumps(doc[k], indent=1))
    print({k: doc['custom_lean'][k] for k in ('1x24', '10x24', '100x24')}, {k: doc['supervisor'][k] for k in ('1x24', '10x24', '100x24')})
