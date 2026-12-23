"""The virtual joint plays the hardware, in a process of its own. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.rig SEALED.json          talks JSON lines on standard input and output

Label: the maker's control source with our patches EXECUTED on this computer; motor, gear, brake, supply, arm and sensors are OUR SIMULATION (joint/). Out go only things a bench shows: the drive's answers, two sensors, and refusals.
joint/ is imported unchanged. What this file adds stands around its parts: the hand switch for the brake, the planted troubles, and a drive library with the voltage answer (build.py)."""
import copy, ctypes as C, dataclasses, json, math, sys
import numpy as np
from ...joint import core, host
from ...joint.cases import play, work
from ...joint.image import level1
from ...joint.outside import build as outside
from ...joint.parts import Board, BranchLines, DriveIn, DriveOut, Fault, Lines
from . import build, player
from .steps import SAY_NOTHING
level1.library = lambda board: build.SO                            # in this process only
MS = 1e-3; COLS = 't mode fault pos vel iq id vq vd volt power ta angle tf force coil'.split(); HANG = -math.pi / 2; STEP = 1e-4      # exchange step, twice the joint's own: SPEC.md found 0.15 mm in 103 between the two. The locked readings keep the joint's step


class BenchDrive(level1.ImageDrive):
    """ImageDrive that also gives the voltage answers, with the planted troubles around it."""
    def __init__(self, m, more):
        super().__init__(m['joint'], seed=m['seed']); self.more = more; self.door.bd_volts.argtypes = [C.c_void_p]; self.v5 = np.zeros(6); self.door.bd_swap(int(more.get('swap', 0))); self.door.bd_gain.argtypes = [C.c_double]; self.door.bd_gain(more.get('reads', 1.)); more.get('deaf') and self.door.joint_permit(1e4); g = m['joint']['gear']; self.N, self.K = g['ratio'], g['k_nm_rad']; self.slid = 0.; self.g = 0.; self.w = 0.; self.fast = 0
    # deaf: the drive holds on to an order for 10 s instead of our 20 ms
    def report(self):
        r = super().report()
        if r is not None: self.door.bd_volts(self.v5.ctypes.data); r.vd, r.vq, r.power, r.id_a, _, r.raw_v = self.v5.tolist()
        return r
    def advance(self, t_end, x):
        o = self.more; h = t_end - self.t
        if 'slip' in o: x = dataclasses.replace(x, q=x.q + self.slid)
        if 'soft_rad' in o: x = dataclasses.replace(x, q=x.q + o['soft_rad'] * math.tanh(self.g / o['soft_nm']))      # a second spring in series that gets stiff
        y = super().advance(t_end, x); g = y.gear_nm; self.g += min(1., h / 5e-4) * (g - self.g)
        if 'slip' in o and abs(g) > o['slip']: self.slid += math.copysign((abs(g) - o['slip']) / self.K, g); g = math.copysign(o['slip'], g)
        if 'ripple_nm' in o: g -= o['ripple_nm'] * .5 * (1 + math.sin(o['ripple_n'] * x.q)) * math.tanh(x.qd / .05)
        if 'magnet' in o:                                          # slips each time the shaft has gone fast and turns round
            w = super().truth()['rotor_rad_s']; self.fast = max(self.fast, abs(w))
            if w * self.w < 0 and self.fast > 40.: self.inject('enc_jump', True, o['magnet']); self.fast = 0.
            self.w = w or self.w
        return DriveOut(g, y.branch_a, y.cap_v, y.edge_t)


class Hand(Board):
    """No stop board: a switch box for the brake coil, thrown by the program that plays the steps. Writes the log."""
    def __init__(self): super().__init__(); self.first = None; self.coil = False; self.rows = []; self.last = None; self.sense = (None,) * 4
    def start(self, i): pass
    def release(self, i): pass
    def step(self, h, x):
        a, f = x.angle[0], x.force[0]; self.sense = (a and a[1], f and f[1], a and a[0], f and f[0])
        for r in x.replies: self.last = dict(t=x.t, mode=r.mode, fault=r.fault, pos=r.pos_rad, vel=r.vel_rad_s, iq=r.iq_a, id=r.id_a, vq=r.vq, vd=r.vd, volt=r.raw_v, power=r.power, ta=a[0] if a else math.nan, angle=a[1] if a else math.nan, tf=f[0] if f else math.nan, force=f[1] if f else math.nan, coil=float(self.coil)); self.rows.append([self.last[c] for c in COLS])
        return [Lines(coil=self.coil, reset=False, stop_open=False)], BranchLines()


class Script:
    """In the place of the robot computer: sends the player's frames, one a millisecond."""
    def __init__(self, hand): self.hand, self.p = hand, None; self.k = 0; self.seen = None; self.done = True
    def play(self, p, t): self.p, self.done, self.k = p, False, round(t / MS); self.seen = None; self.hand.last = None
    def hear(self, t, stop, replies): pass
    def orders(self, t, said, angles):
        if self.done or t < self.k * MS - 1e-9: return []
        self.k += 1; r = self.hand.last; new = r if r is not self.seen else None; self.seen = r; f = self.p.next(new, *self.hand.sense)
        if f is None: self.done = True; self.hand.coil = False; return []
        self.hand.coil = bool(f[7])
        if f[6] == SAY_NOTHING: return []
        z = self.p.zero[0]; p = f[0] + z if f[0] == f[0] else math.nan
        c = dict(mode='stop' if f[6] == 0 else 'position', joint=0) if f[6] == 0 else dict(mode='position', pos_rad=p, vel_rad_s=f[1], ff_nm=f[2], kp_scale=f[3], kd_scale=f[4], max_torque_nm=f[5], joint=0)
        return [(0, t + host.BUS_S, dict(c, joint_rad=math.nan, joint_rad_s=math.nan))]


class Bench(core.Rig):
    def __init__(self, sealed):
        m, o = sealed['machine'], sealed['more']; m['supply']['volts'] = m['joint']['bus_supply']['v'] = o['bench_v']; m['supply'].setdefault('batt_ohm', .03); self.hand = Hand(); job = host.Job('bench', [HANG], [[]], end=math.inf, release=math.inf); w = o.get('jump_w'); near = (lambda t: w * math.copysign(1, math.sin(math.tau * o['jump_hz'] * t)) * (.5 + .5 * math.sin(7.3 * t))) if w else (lambda t: 0.)
        p = outside([m], near); p['board'] = self.hand
        if 'flange' in o: p['forces'][0].scale *= o['flange']
        super().__init__(job, machines=[m], drive=lambda x: BenchDrive(x, o), neighbour_w=near, parts=p, h=STEP); self.supply.inject('battery_refuses'); self.host = self.script = Script(self.hand);      # a bench supply gives and does not take
        self.trace.step = lambda t, row: self.spy(t); self.truth = dict(brake_at_2nm=[], slid=0.); self.was = 9.
    def spy(self, t):                                              # for the scorer, never sent
        b = self.brakes[0].now
        if b >= 2. > self.was: self.truth['brake_at_2nm'].append(t)
        self.was = b; self.truth['slid'] = self.drives[0].slid
    def play(self, frames, limits, zero):
        a, n = Player(frames, limits, zero), len(self.hand.rows); self.script.play(a, self.t)
        while not self.script.done: self.step()
        for _ in range(int(.03 / self.h)): self.step()             # brake falls in, nothing is asked
        return dict(rows=self.hand.rows[n:], why=a.why)


class Player(player.Player): pass


def weigh(sealed):
    """The owner's scale and ruler: the arm's weight x distance with 0.75 % scatter (one sigma), stated as +-1.5 %. ESTIMATE: 5 g in 4 kg and 3 mm in 400 would be better than that."""
    g = np.random.default_rng([sealed['machine']['seed'], 1789]); x = sealed['machine']['load']['gravity_nm'] * (1 + .0075 * float(np.clip(g.standard_normal(), -2, 2))); return [x, .015 * x]


def readings(sealed, what):
    """The work of the locked prediction, with the joint's own stop board and robot computer, on the hidden machine. Only what a bench can read comes back: the joint sensor, the drive's answers, wires and a voltmeter."""
    m, o = copy.deepcopy(sealed['machine']), sealed['more']; m['brake'].pop('squeezed', None); T = .75; f = dict(silent=[Fault('s', T, 'host', 'silent')], full=[Fault('r', .1, 'supply', 'battery_refuses')]).get(what, []); job = work.JOBS['hold' if what == 'hold' else 'lower']
    m['supply']['neighbour_w'] = ('rest',); log = []
    class Tap(BenchDrive):
        def report(self):
            r = super().report()
            if r is not None: log.append((self.t, r.mode, r.iq_a, r.raw_v))
            return r
    with core.Rig(job, machines=[m], drive=lambda x: Tap(x, o), faults=f, stop_at=T if what == 'stop' else None) as r:
        seen, pins, step = [], [], r.board.step
        def look(h, x):
            y = step(h, x); a = x.angle[0]
            if a and (not seen or a[0] != seen[-1][0]): seen.append((a[0], a[1], job.plan(0, a[0])[0]))
            pins.append((x.t, x.branch_v, float(y[0][0].coil))); return y
        r.board.step = look; out = r.run(); g = np.array([(t, d) for t, d in zip(out.trace['t'], out.trace['j0.gates'])]); off = g[(g[:, 0] >= T) & (g[:, 1] < .5), 0]
    p = np.array(pins)[::5]; return dict(angle=seen, answers=log, wires=p.tolist(), motor_wires_quiet_ms=1e3 * float(off[0] - T) if len(off) and what in ('stop', 'silent') else None, stopped=out.stopped_t)      # motor_wires_quiet: a scope probe on one motor wire


def main():
    sealed = json.loads(open(sys.argv[1]).read()); b = Bench(copy.deepcopy(sealed)); say = lambda d: print(json.dumps(d), flush=True)
    for line in sys.stdin:
        q = json.loads(line)
        try:
            if q['op'] == 'hello': say(dict(made_by='virtual joint', cols=COLS))
            elif q['op'] == 'play': say(b.play([[math.nan if x is None else x for x in f] for f in q['frames']], {k: tuple(v) if isinstance(v, list) else v for k, v in q['limits'].items()}, q['zero']))
            elif q['op'] == 'reading': say(readings(sealed, q['what']))
            elif q['op'] == 'weigh': say(dict(arm=weigh(sealed)))
            elif q['op'] == 'truth_to': open(q['path'], 'w').write(json.dumps(b.truth)); say(dict(ok=1))      # the scorer's program asks, after the kit has closed its verdict
            else: say(dict(refused='unknown'))
        except (RuntimeError, KeyError) as e: say(dict(refused=f'the bench broke down: {type(e).__name__}', rows=b.hand.rows[-2000:], why='broke down'))


if __name__ == '__main__': main()
