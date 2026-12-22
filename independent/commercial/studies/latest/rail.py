"""Does a neighbour that stops pulling, or a branch that is cut off, break our own clamp design? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.latest.rail          (from independent/commercial, about 40 s) -> rail.json

OUR SIMULATION, prompted by Revision E's HUB.md (commit ce934366). Circuit: rail.c. Parts, motors and capacitors: studies/package/supply.py and
studies/regen/bus.py as they stood 2026-12-22 (hashes in rail.json). Currents are peak phase amperes. No hardware.
A leg here is the package's heavy joint braking at the drive's 60 A limit from 12 rad/s; an arm is its arm joint at 20 A from 5 rad/s.
"""
import ctypes as ct, hashlib, json, subprocess as sp, sys
from math import sqrt
from pathlib import Path
from studies.package import supply
from studies.regen import bus
from .pin import num, pick, table
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; LIB = TOP / 'build/latest_rail.so'; MB, MG = 8, 3; NEVER = 1e9
class Group(ct.Structure): _fields_ = [(k, ct.c_double) for k in 'n kt r i w j t_on t_off pull'.split()]
class Branch(ct.Structure): _fields_ = [(k, ct.c_double) for k in 'c r l t_cut body clamp_r on off delay tvs_n tvs_vbr tvs_rd own_n own_vbr own_rd v_min v_max'.split()] + [('g', Group * MG)]
class Par(ct.Structure): _fields_ = [(k, ct.c_double) for k in 'vs rb lb t_open diode c0 clamp_r on off delay nb tend dt'.split()] + [('b', Branch * MB)]
class Res(ct.Structure): _fields_ = [(k, ct.c_double) for k in 'main_peak t_peak low batt_J in_J out_J stored_J loss_J'.split()] + [('peak', ct.c_double * MB), ('clamp_J', ct.c_double * (MB + 1)), ('clamp_W', ct.c_double * (MB + 1)), ('tvs_J', ct.c_double * MB), ('end', ct.c_double * MB), ('t46', ct.c_double), ('off_at', ct.c_double * MB)]


def build():
    LIB.parent.mkdir(exist_ok=True); src = HERE / 'rail.c'
    if not LIB.exists() or LIB.stat().st_mtime < src.stat().st_mtime: sp.run(['gcc', '-O2', '-Wall', '-shared', '-fPIC', '-o', str(LIB), str(src), '-lm'], check=True)
    f = ct.CDLL(str(LIB)).rail; f.argtypes = [ct.POINTER(Par), ct.POINTER(Res), ct.POINTER(ct.c_double), ct.c_int]; return f


V = 37.8; CELL = supply.KEEP[V]; X1 = bus.NOMINAL_C['x1'] * CELL; LEG = supply.brake('heavy'); ARM = supply.brake('arm')
V_MIN = 10.                                                                                  # lowest supply of the x1 and n1, moteus docs/reference/hardware.md:20-21. ASSUMED: below it the drives stop and stay off
def power(j): return bus.power(j, j['i'])


def group(j, n, pull=0., t_on=0., t_off=NEVER): return Group(n, j['kt'], j['r'], j['i'], j['w'], j['j'], t_on, t_off, pull)


def branch(*groups, drives=None, ohm=supply.OHM, on=V + supply.CLAMP_ON, cut=NEVER, body=0., dead=False, per_drive=supply.PER_DRIVE, warm=85., lets_go=0.):
    """lets_go: volts above which the drives switch off and stay off (their servo.max_voltage), 0 for never. One branch: its joints, capacitors of its drives, clamp and diodes. Diodes: SMCJ40A, highest breakdown, warm."""
    n = drives or sum(g.n for g in groups); d = supply.diodes(supply.TVS[V], warm); own = bus.robot(V)
    return Branch(n * X1, .012, 1e-6, cut, body, 0. if dead else ohm, on, on - 1., 5e-6, n * per_drive, d['tvs_vbr'], d['tvs_rd'], n, own['own_vbr'], own['own_rd'], V_MIN, lets_go, (Group * MG)(*groups))


def run(branches, t_open=NEVER, refuses=1., tend=.06, trace=0, **k):
    p = Par(V, .03, 1e-6, t_open, refuses, bus.robot(V)['c0'] * CELL / bus.KEEP[V], 0., 0., 0., 0., len(branches), tend, 1e-7, (Branch * MB)(*branches))
    for a, b in k.items(): setattr(p, a, b)
    r = Res(); buf = (ct.c_double * ((2 + len(branches)) * trace))() if trace else None
    if build()(ct.byref(p), ct.byref(r), buf, trace): raise ValueError('bad case')
    n = len(branches); pk = list(r.peak)[:n]; out = dict(volts=max([r.main_peak, *pk]), low=r.low, by_branch=pk, clamp_J=list(r.clamp_J)[:n + 1], clamp_W=list(r.clamp_W)[:n + 1], diode_J=sum(r.tvs_J), over_46_V_ms=None if r.t46 < 0 else r.t46 * 1e3, drives_off_ms=[None if x < 0 else x * 1e3 for x in list(r.off_at)[:n]], end=list(r.end)[:n],
        balance_J=r.batt_J + r.in_J - r.out_J - r.loss_J - sum(r.clamp_J) - sum(r.tvs_J) - r.stored_J, moved_J=r.in_J + r.out_J)
    if trace: w = 2 + n; out['trace'] = [list(buf[w * k:w * k + w]) for k in range(trace)]
    return out


# ---- by hand -----------------------------------------------------------------------------------------------------------
def hand(watts, ohm, on=V + supply.CLAMP_ON, vs=V):
    """A clamp of R ohm holds its threshold only while it can burn what comes back: on^2 / R > watts. Otherwise the supply climbs to sqrt(watts * R)."""
    return max(on + supply.ripple(vs), sqrt(max(0., watts) * ohm))
def largest_ohm(watts, on=V + supply.CLAMP_ON): return on * on / watts


# ---- Revision E's own case, on this circuit ----------------------------------------------------------------------------
def watts(p, pull=0., t_on=0., t_off=NEVER): return Group(1, abs(p), 0., 1., 1., NEVER, t_on, t_off, pull)      # a joint of fixed power
def theirs(ohm, vanish=True):
    """HUB.md rows 18, 21, 22: 42 V, 15 mohm, 800 uF, clamp on the common node on at +2.35 V, off at +0.75 V, 2 us. Their drives' own watts go in (hub-axes, rail_J over the 30 ms return), so this tests our circuit, not our motor."""
    ax = pick(table('hub-axes'), id=18); w = [num(r, 'rail_J') / .030 for r in ax]; none = (0., .022, 2.7e-6, NEVER, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0)
    b = [Branch(528e-6, *none[1:], (Group * MG)(watts(p, 1. if p > 0 else 0., .002, .002 if vanish and p > 0 else NEVER))) for p in w]
    return run(b, tend=.032, vs=42., rb=.015, c0=800e-6, clamp_r=ohm, on=44.35, off=42.75, delay=2e-6), -sum(p for p in w if p < 0)


def rule():
    """One line against all of Revision E's hub runs with a brake: does sqrt(gross watts x ohm) above the switch-on voltage tell which runs climb past the normal switching band (45.6 V)?"""
    ax = {}; miss = []; n = climb = found = 0; groups = {}; low = 0.
    for x in table('hub-axes'): ax.setdefault(x['id'], []).append(x)
    for r in table('hub-cases'):
        ohm = num(r, 'bus_brake') or 0.; p = sum(-num(x, 'rail_J') for x in ax.get(r['id'], []) if (num(x, 'rail_J') or 0.) < 0) / .030
        if r['code'] != '0' or r['slices'] != '100' or ohm <= 0 or p <= 0: continue
        n += 1; want, got = sqrt(p * ohm) > 44.35, num(r, 'maximum') > 45.6
        groups.setdefault((r['kind'], r['run'], ohm), []).append(want == got); climb += got; found += got and want; low = max(low, num(r, 'maximum') - sqrt(p * ohm)) if got else low
        if want != got: miss.append(dict(id=r['id'], motor=r['kind'], run=r['run'], ohm=ohm, hand_V=sqrt(p * ohm), theirs_V=num(r, 'maximum')))
    h = [r for r in table('hub-cases') if r['run'] == 'vanish' and r['code'] == '0' and num(r, 'bus_brake') == 2.]
    return dict(runs=n, agree=n - len(miss), climbing=climb, climbing_found=found, reads_low_by_up_to_V=low, false_alarms=len(miss) - (climb - found), always_saying_holds_scores=n - climb, groups=len(groups), groups_misjudged=sum(not all(g) for g in groups.values()), misses=miss, neighbour_stops_2_ohm={f"{k}, speed screen {'passed' if e == '1' else 'refused'}": max(num(r, 'maximum') for r in h if (r['kind'], r['eligible']) == (k, e)) for k, e in sorted({(r['kind'], r['eligible']) for r in h})})


# ---- our package -------------------------------------------------------------------------------------------------------
BODY = 1.                                                                                    # V, CSD19532Q5B built-in diode at 17 A, maximum, TI data sheet p. 3 as cited in architecture/supervisor.py
PAIR = lambda **k: branch(group(LEG, 2, t_on=.001), group(ARM, 2, t_on=.001), **k)                                 # PACKAGE.md: two heavy and two arm joints on a branch
LIMB = lambda **k: branch(group(LEG, 4, t_on=.001), group(ARM, 2, t_on=.001), **k)                                 # ROBOTPACK.md: one branch per limb; a leg has four heavy joints
ARMS = lambda **k: branch(group(ARM, 6, t_on=.001), **k)
STOP = .002                                                                                  # braking starts at 1 ms, the neighbour stops pulling at 2 ms
def puller(stop=STOP, **k): return branch(group(LEG, 2, 1., 0., stop), group(ARM, 2, 1., 0., stop), **k)


def fast(j, k): return dict(j, w=j['w'] * k)


def layouts(speed=1., ohm=None, lets_go=0.):
    """Every published case as (branches, watts for the hand value, ohms, note). speed: times job speed. lets_go: see branch()."""
    leg, arm = fast(LEG, speed), fast(ARM, speed); c = dict(lets_go=lets_go)
    def mk(nl, na, pull=None, ohm_=None, **k):
        g = [group(leg, nl, 1., 0., pull), group(arm, na, 1., 0., pull)] if pull is not None else [group(leg, nl, t_on=.001), group(arm, na, t_on=.001)]
        return branch(*[x for x in g if x.n], ohm=ohm_ or ohm or supply.OHM, **c, **k)
    pair, limb, arms = (lambda **k: mk(2, 2, **k)), (lambda **k: mk(4, 2, **k)), (lambda **k: mk(0, 6, **k)); puller = lambda stop=STOP, **k: mk(2, 2, pull=stop, **k)
    p, q, a = 2 * power(leg) + 2 * power(arm), 4 * power(leg) + 2 * power(arm), 6 * power(arm)
    return {'three branches brake, one pulls, supply refuses current': ([pair(), pair(), pair(), puller(NEVER)], None, 1., ''),
        'the pulling branch stops ': ([pair(), pair(), pair(), puller()], .75 * p, 1., ''),
        'same, and one braking branch has a dead clamp': ([pair(dead=True), pair(), pair(), puller()], p, 1., ''),
        'all four brake, one clamp dead, branches joined': ([pair(dead=True), pair(), pair(), pair()], p * 4 / 3, 1., ''),
        'one braking branch is cut off, its clamp works': ([pair(cut=STOP), pair(), pair(), puller()], p, 1., ''),
        'one braking branch is cut off, its clamp is dead': ([pair(cut=STOP, dead=True), pair(), pair(), puller()], None, 1., 'two faults: diodes only'),
        'same two faults, but the branch was opened by its transistor switch': ([pair(cut=STOP, body=BODY, dead=True), pair(), pair(), puller()], None, 1., "current still leaves through the transistor's built-in diode"),
        'only one clamp on the whole robot, neighbour stops': ([pair(), pair(dead=True), pair(dead=True), puller(dead=True)], 3 * p, 1., 'one clamp card instead of four'),
        'leg branch of four heavy joints is cut off while braking, 1.0 ohm': ([limb(cut=STOP), limb(), arms(), arms()], q, 1., ''),
        'same, opened by the transistor switch': ([limb(cut=STOP, body=BODY), limb(), arms(), arms()], None, 1., ''),
        'same, branches still joined': ([limb(), limb(), arms(), arms()], (2 * q + 2 * a) / 4, 1., ''),
        'leg branch of four heavy joints cut off, 0.5 ohm': ([limb(cut=STOP, ohm_=.5), limb(ohm_=.5), arms(), arms()], q, .5, '')}


def cases():
    o = {}
    for name, (b, watts_, ohm, note) in layouts().items():
        r = run(b); real = run(layouts(lets_go=46.)[name][0])
        o[name] = dict(volts=r['volts'], hand=None if watts_ is None else hand(watts_, ohm), returned_W_per_live_clamp=watts_, over_46_V_ms=r['over_46_V_ms'], volts_if_drives_let_go_at_46=real['volts'], drives_let_go_ms=min([x for x, v in zip(real['drives_off_ms'], real['by_branch']) if x is not None and v > 46], default=None),
                       most_J_in_one_clamp=max(r['clamp_J']), diode_J=r['diode_J'], balance_J=r['balance_J'], moved_J=r['moved_J'], note=note)
    return o


FASTER = ('the pulling branch stops ', 'same, and one braking branch has a dead clamp', 'one braking branch is cut off, its clamp works', 'all four brake, one clamp dead, branches joined')
def faster(speed=1.5, limit=46.):
    """The pair-branch cases again above job speed. Volts the supply would reach if the drives did not let go, and the largest clamp in steps of 0.05 ohm that stays under their limit."""
    go = lambda o, k: run(layouts(speed, o)[k][0])['volts']; steps = [round(1. - .05 * n, 2) for n in range(11)]
    one = {k: next((o for o in steps if go(o, k) < limit), None) for k in FASTER}
    return dict(speed=speed, volts={f'{o:g} ohm': {k: go(o, k) for k in FASTER} for o in (1., .75, .5)}, largest_ohm_under_46_V=one)


def thresholds():
    """The lowest clamp switches first and burns its neighbours' energy too, until the voltage reaches the next one. Offsets are our guess at comparator spread."""
    out = {}
    for name, j in (('every drive at its limit', 1.), ('half current', .5), ('a quarter of the current', .25)):
        leg, arm = dict(LEG, i=LEG['i'] * j), dict(ARM, i=ARM['i'] * j)
        for d in (0., .4, .8):
            b = [branch(group(leg, 2), group(arm, 2), on=V + 3. - (d if k == 0 else -d)) for k in range(4)]; r = run(b, t_open=0., tend=.12 / j); out[f'{name}, one clamp {d:g} V low and three {d:g} V high'] = dict(volts=r['volts'], most_J_in_one_clamp=max(r['clamp_J']), all_J=sum(r['clamp_J']), returned_W=4 * (2 * power(leg) + 2 * power(arm)))
    return out


def study():
    sha = lambda q: hashlib.sha256((TOP / q).read_bytes()).hexdigest()[:16]; p, limb = 2 * power(LEG) + 2 * power(ARM), 4 * power(LEG) + 2 * power(ARM)
    t = {}
    for o, row in ((2., 21), (1., 22)): r, back = theirs(o); t[f'{o:g} ohm'] = dict(ours=r['volts'], theirs=num(pick(table('hub-cases'), id=row)[0], 'maximum'), hand=max(44.35, sqrt(back * o)))
    r, _ = theirs(2., vanish=False); t['2 ohm, neighbour keeps pulling'] = dict(ours=r['volts'], theirs=num(pick(table('hub-cases'), id=18)[0], 'maximum'))
    return dict(label='our simulation', used={q: sha(q) for q in ('studies/package/supply.py', 'studies/regen/bus.py', 'studies/regen/bus.c', 'studies/gearing/catalog.py')}, returned_W=dict(leg=power(LEG), arm=power(ARM), pair_branch=p, leg_limb_branch=limb),
        largest_clamp_ohm=dict(pair_branch=largest_ohm(p), leg_limb_branch=largest_ohm(limb)), revision_e_case=t, one_line_rule=rule(), cases=cases(), at_1_5_times_job_speed=faster(), thresholds=thresholds())


if __name__ == '__main__':
    rnd = lambda x: {k: rnd(v) for k, v in x.items()} if isinstance(x, dict) else round(x, 3) if isinstance(x, float) else x
    d = rnd(study()); (HERE / 'rail.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d, indent=0))
