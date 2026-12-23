"""Films a run of the virtual joint. Imports joint/, changes nothing in it. SPDX-License-Identifier: MIT

OUR SIMULATION around the maker's control code, as joint/SPEC.md says. The camera only reads: a filmed run is bit for bit the run without a camera (test).
Wires and lamps are read at every step of the joint's clock, 50 us, so they change at the time the joint changed them. Numbers are kept every 1 ms, every 0.25 ms near the zero moment and at every step from 1 ms before to 5 ms after it."""
import copy, json, math, statistics, time
from pathlib import Path
from ...joint.cases import play, scoring, work
from ...joint.cases.faults import CASES
from ...joint.outside import data as parts
from . import form, tell
BEFORE = 300.                                                      # ms filmed before the zero moment
DEG = 180 / math.pi
QUIET = 2.5                                                        # control periods without a pulse: the wire is silent, and was so since its last pulse


class Film(play.Rig):
    def __init__(self, job, machines, zero, **k):
        self.zero = zero; self.rows, self.when, self.lamps, self.edge, self.told = [], [], {}, [None] * len(machines), None; super().__init__(job, machines, **k)

    def lamp(self, key, t, state):
        a = self.lamps.setdefault(key, []); state = int(bool(state))
        if not a or a[-1][1] != state: a.append((t, state))

    def due(self, t):
        ms = 1e3 * (t - self.zero)
        if ms < -BEFORE: return False
        if not self.when: return True
        gap = 0. if -1. <= ms <= 5. else .25 if -20. <= ms <= 60. else 1.; return 1e3 * (t - self.when[-1]) >= gap - 1e-6

    def step(self):
        t = self.t; super().step(); tn = self.t; b = self.board
        for i, (l, d, o) in enumerate(zip(self.lines, self.drives, self.out)):
            p = f'j{i}.'; s = d.truth(); full = self.m[i]['brake']['nm']; period = self.drives[i].period
            self.lamp(p + 'coil', t, l.coil); self.lamp(p + 'reset', t, l.reset); self.lamp(p + 'stop_wire', t, not l.stop_open); self.lamp(p + 'grips', t, self.brakes[i].now >= .9 * full - 1e-9)      # wires hold from the start of the step
            self.lamp(p + 'motor', tn, s['gates'] >= .5); self.lamps.setdefault(p + 'code', [(0., 0)])                                          # known at its end
            if math.isfinite(s['fault']) and int(s['fault']) != self.lamps[p + 'code'][-1][1]: self.lamps[p + 'code'].append((tn, int(s['fault'])))
            e = o.edge_t
            if e >= 0:
                if e != self.edge[i]: self.lamp(p + 'health', e, 1); self.edge[i] = e
                elif tn - e > QUIET * period: self.lamp(p + 'health', e, 0)
        power = 'power_lost' not in b.fault; self.lamp('branch.watcher', t, power and t - b.fed < 1e-3); self.lamp('branch.acted', t, b.first is not None)
        u = self.supply.truth(); self.lamp('branch.switch', t, self.branch.switch and not u['tripped']); self.lamp('branch.contactor', t, self.branch.contactor); self.lamp('branch.clamp', t, u['clamping'])
        if self.told is None and self.host.at is not None: self.told = self.host.at
        if self.due(tn):
            r = {'branch.volts': u['branch_v'], 'branch.amps': u['batt_a']}
            for i, d in enumerate(self.drives): s = d.truth(); said = self.said[i]; r.update({f'j{i}.angle': DEG * self.link.q[i], f'j{i}.plan': DEG * self.job.plan(i, tn)[0], f'j{i}.amps': s['iq_a'], f'j{i}.said_amps': said.iq_a if said else math.nan, f'j{i}.gear': self.out[i].gear_nm, f'j{i}.brake': self.brakes[i].now, f'j{i}.volts': s['cap_v']})
            self.when.append(tn); self.rows.append(r)


def shoot(job, machines, zero, end=None, settle=0., **k):
    """One run -> (Result of joint/, the camera, why it ended early or None)."""
    with Film(job, [copy.deepcopy(m) for m in machines], zero, **k) as f:
        try:
            r = f.run(end)
            if settle and r.stopped_t is not None and r.stopped_t + settle > f.t: r = f.run(r.stopped_t + settle)
            return r, f, None
        except RuntimeError as e:                                  # the motor model gives up when a falling arm spins it far too fast. joint/cases/play.py treats it the same way
            return play.types.SimpleNamespace(trace=f.trace.table(), log=f.board.log, stopped_t=f.board.first, machines=f.m, peak_v=f.supply.top, job=f.job, t_fault=zero, recorder=f.rec), f, str(e)[-200:]


def develop(role, name, shot, zero, faults=(), asked=None):
    """One filmed run as an entry of the recording."""
    r, f, early = shot; ms = lambda t: round(round(1e3 * (t - zero) / form.T_STEP) * form.T_STEP, 4); step = lambda k: form.CHANNELS[k if k.startswith('branch.') else k.split('.', 1)[1]]['step']
    run = dict(role=role, name=name, t=form.pack([1e3 * (t - zero) for t in f.when], form.T_STEP), data={k: form.pack([x[k] for x in f.rows], step(k)) for k in f.rows[0]})
    lamps = {k: [[ms(t), s] for t, s in v] for k, v in f.lamps.items()}; codes = {k: lamps.pop(k) for k in list(lamps) if k.endswith('.code')}; run['lamps'] = lamps; n = len(f.m)
    run['events'] = tell.story(lamps, codes, [(ms(t), i, w) for t, i, w in r.log], faults=[(ms(x.t), x) for x in faults], asked=None if asked is None else ms(asked), told=None if f.told is None else ms(f.told), n=n); run['numbers'] = []; run['end'] = None
    if early: run['note'] = 'The motor model gave up here, because the falling arm spun the motor too fast. The film ends.'
    return run


def stamp(): return time.strftime('%Y-%m-%d %H:%M', time.gmtime())


def number(name, value, unit, digits=1): return dict(name=name, value=round(float(value), 4), unit=unit, digits=digits)


BEYOND, OFF, MOVED = 'further than a healthy stop of the same machine', 'away from the same run with nothing broken', 'moved after the zero moment, planned movement included'


def judge(run, r, good, zero, joint=0, free=None):
    """Distances and the outcome, by the same scorer as topics/VIRTUALJOINT.md. The first number is the damage: against a healthy stop where somebody stopped the arm, against the unbroken run where nobody did. The whole way comes after it, because the plan is in it."""
    z = scoring.score(r, good, joint=joint, t0=zero); a = []; acted = r.stopped_t is not None and r.stopped_t >= zero - 1e-9
    if acted and good is not None and good is not r: a.append(number(BEYOND, z['beyond_healthy_mm'], 'mm'))
    if not acted and free is not None:
        T, R = free.trace, r.trace; k = (R['t'] >= zero) & (R['t'] <= T['t'][-1]); a.append(number(OFF, 1e3 * r.machines[joint]['load']['hand_m'] * abs(R[f'j{joint}.q'][k] - play.np.interp(R['t'][k], T['t'], T[f'j{joint}.q'])).max(), 'mm'))
    run['numbers'] = [*a, number(MOVED, z['moved_mm'], 'mm')]; run['end'] = 'stopped and held' if z['held'] else 'NOT stopped' if acted else 'nobody stopped it'
    if acted: ending(run, r, joint, zero, z['held'])
    return z


LAST, SWAY = 50., 1.                                               # ms, mm: what the hand still does in the last LAST ms, told from SWAY on


def ending(run, r, joint, zero, held):
    """A film ends, a fall does not. Says so, so that nobody takes the distance at the last picture for the whole one."""
    T = r.trace; k = T['t'] >= T['t'][-1] - 1e-3 * LAST; q = T[f'j{joint}.q'][k]; mm = 1e3 * r.machines[joint]['load']['hand_m'] * float(q.max() - q.min()); run['last_mm'] = round(mm, 4); end = 1e3 * (float(T['t'][-1]) - zero)
    if mm < SWAY: return
    way = f'{mm:.0f} mm in the last {LAST:.0f} ms'
    if held: run['note'] = f'When the film ends the motor shaft stands still. The hand still sways on the gear: {way}.'; return
    run['note'] = ' '.join(x for x in (run.get('note'), f'The hand is still moving when the film ends, {end:.0f} ms after the zero moment: {way}. So the whole way may be longer. The model has no end stop, a real joint has one.') if x)


TABLE = Path(play.__file__).resolve().parent / 'results/level1-confirmation.json'


def typical(case, machine=None, rows=None, here=None):
    """One sentence: where this run stands among all machines with the same fault. rows: those of the published table, or some of our own. here: what a run on the nominal machine gave, mm. None: the table does not have the fault."""
    rows = [x for x in json.loads(TABLE.read_text())['faults'] if x['case'] == case and x['off'] == 'nothing'] if rows is None else rows; seen = [x for x in rows if x['outcome'] in ('stopped', 'not stopped')]; unseen = [x for x in rows if x['outcome'] in ('missed', 'no effect')]
    if not seen + unseen: return None
    mine = next((x for x in rows if x['machine'] == machine), None); quiet = mine in unseen if mine else not seen; group, key, words = (unseen, 'off_path_mm', OFF) if quiet else (seen, 'beyond_healthy_mm', BEYOND); v = sorted((x[key] for x in group), reverse=True); mid = statistics.median(v); rest = len(seen + unseen) - len(group)
    more = '' if not rest else f' On {rest} more the arm was stopped.' if quiet else f' On {rest} more nobody noticed the fault.'; who = f'{len(group)} machines with this fault' + (' that nobody stopped' if quiet else ''); tail = f'{more} Each machine has its own job and moment.'
    if not mine: return f'The nominal machine. On {who} the middle is {mid:.1f} mm {words}, the worst {v[0]:.1f} mm.' + (' This film goes further than all of them.' if here is not None and not quiet and here > v[0] else '') + tail
    place = 1 + sum(x > mine[key] for x in v); return (f'The worst of {who}.' if place == 1 else f'Place {place} of {who}, 1 is the worst.') + f' The middle is {mid:.1f} mm {words}' + ('.' if place == 1 else f', the worst {v[0]:.1f} mm.') + tail


NEAR = Path(__file__).resolve().parent / 'neighbours.json'


def neighbours(case, units, stream='confirmation', of=16):
    """For a film that leaves out the planned stop of its table row: the same case on the other machines without that stop, measured as the film is. Two runs a machine, about 5 s. Kept in neighbours.json."""
    kept = json.loads(NEAR.read_text()) if NEAR.exists() else {}; rows = {x['machine']: x for x in kept.get(case, [])}
    for s in play.strikes(stream, of)[units]: b = play.Bay(stream, s); r = b.go(faults=play.aim(CASES[case], s, stream)); z = scoring.score(r, b.stop(s.t), t0=s.t); rows[s.unit] = dict(case=case, machine=s.unit, outcome='stopped' if z['held'] else 'not stopped' if r.stopped_t is not None else 'missed', beyond_healthy_mm=round(z['beyond_healthy_mm'], 4), moved_mm=round(z['moved_mm'], 4))
    kept[case] = [rows[k] for k in sorted(rows)]; NEAR.write_text(json.dumps(kept, indent=1) + '\n'); return kept[case]


LABELS = [dict(what='Drive', label="vendor code executed: the maker's moteus control source with our repairs, compiled for this computer. Its 200 µs guard timer and reset wire are our model"), dict(what='Motor, gear, arm, brake, supply, sensors, both boards', label='our model. Maker\'s numbers where published, the rest is an estimate: joint/outside/PARTS.md'), dict(what='Gear friction, play and stiffness, battery and cable', label='estimate')]


def recording(name, title, look, runs, machines, zero_is, made, view=(-20, 150), beside=None, typical=None):
    joints = [dict(name='arm' if len(machines) == 1 else f'arm {i + 1}', hand_m=m['load']['hand_m'], joined_to=None, angle_from='level') for i, m in enumerate(machines)]
    return form.check(dict(format=form.FORMAT, kind='simulation', name=name, title=title, look=look, zero_is=zero_is, evidence=LABELS, made=made, view=list(view), beside=beside, typical=typical, joints=joints, channels=form.CHANNELS, lamps=form.LAMPS, runs=runs))


def trio(name, title, look, job, m, t, faults=(), ask=None, near=None, end=None, settle=0., zero_is='the fault', made=None, view=(-20, 150), free=True, joint=0, main='This run', beside=None, typical=None):
    """The run, the same machine's healthy stop, and the same machine with nothing broken. ask: when a stop is ordered in the run itself, s."""
    k = dict(near=near, end=end, settle=settle); mode = dict(stop_at=ask) if ask is not None else {}; a = shoot(job, m, t, faults=faults, **mode, **k); at = ask if ask is not None else t; runs = [develop('main', main, a, t, faults, ask)]
    b = a if not faults and ask is not None else shoot(job, m, t, stop_at=at, **k); c = shoot(job, m, t, **k) if free else None
    z = judge(runs[0], a[0], b[0], t, joint, c and c[0])
    if b is not a: runs.append(develop('healthy stop', 'Healthy stop', b, t, asked=at)); judge(runs[-1], b[0], None, t, joint)
    if c: runs.append(develop('nothing broken', 'Nothing broken', c, t)); runs[-1]['end'] = 'finished its work' if c[0].stopped_t is None else 'stopped for nothing'
    return recording(name, title, look, runs, m, zero_is, {**(made or {}), 'made_utc': stamp()}, view, beside, typical), z


def from_table(name, unit, case, stream='confirmation', of=16, asks=True, **k):
    """The run behind one row of joint/cases/results/level1-confirmation.json: the same machine, moment and fault size. asks=False leaves out the planned stop that follows the fault there."""
    s = play.strikes(stream, of)[unit]; m = play.machine(stream, unit, s.state); c = CASES[case]; f = play.aim(c, s, stream); ask = None if math.isnan(c.ask_stop) or not asks else s.t + c.ask_stop
    rows = None if asks or math.isnan(c.ask_stop) else json.loads(NEAR.read_text())[case]; said = typical(case, unit, rows)
    return trio(name, typical=said, job=work.JOBS[s.job], m=[m], t=s.t, faults=f, ask=ask, near=work.NEAR.get(s.state), end=s.t + play.AFTER, settle=play.SETTLE, made=dict(row=dict(case=case, machine=unit, stream=stream), job=s.job, state=s.state, at_s=s.t), **k)


def nominal(name, case, job='lower', at=.75, **k):
    """The nominal machine, as `joint.run one` does it."""
    f = [play.replace(x, name=case, t=at) for x, _ in CASES[case].faults] if case else []; ask = at if not case else None if math.isnan(CASES[case].ask_stop) else at + CASES[case].ask_stop
    r, z = trio(name, typical='The nominal machine.', job=work.JOBS[job], m=[parts.heavy()], t=at, faults=f, ask=ask, made=dict(row=None, case=case, job=job, state='nominal machine', at_s=at), zero_is='the fault' if case else 'the planned stop', **k)
    r['typical'] = typical(case, here=z.get('beyond_healthy_mm')) if case else r['typical']; return r, z
