"""The board's real program inside the virtual joint. OUR SIMULATION around our compiled program. SPDX-License-Identifier: MIT

Firmware(old) takes the place of joint/outside/boards.py's StopBoard. The timer chips, the run latch and the wires are modelled as there. Everything the processor does is fw/stopboard.c, compiled for
this computer and fed with RAW readings: timer captures, 12 bit converter counts and moteus bus frames, exactly what fw/board_g474.c reads from the chip. `tape` keeps every reading and every answer, so that emulate.py can give
the same readings to the compiled machine code. Differences to the StopBoard in what surrounds the program: a person presses the start button and the robot computer asks for a start before time zero, and the order to open the brake is repeated until it is obeyed."""
import ctypes as ct, hashlib, math, os, subprocess as sp
from pathlib import Path
from ...bench import bm
from ...joint.outside.boards import StopBoard, T
from ...joint.parts import BranchLines, Lines
HERE = Path(__file__).resolve().parent; WORK = Path(os.environ.get('BOARDFIRMWARE_WORK', bm.TOP / 'build/boardfirmware')); TAU = math.tau; TICK = 5e-4; _lib = {}
J, NF, OWN = 4, 12, 0x60; FLAGS = ['-std=c99', '-O2', '-Wall', '-Wextra', '-Wconversion', '-Werror', '-ffp-contract=off']
WHY = ('', 'joint off its path', 'joint moves faster than ordered', 'joint too fast', 'motor and joint angle disagree', 'drive silent on the bus', 'drive reports a fault', 'branch voltage too high', 'branch current too high', 'angle sensor bad', 'joint outside its range', 'robot computer silent',
       'health wire quiet: brake', 'health wire never started: brake stays closed', 'drive has gone quiet or reports a fault', 'angle signal missing', 'reset lead voltage wrong', "drive's 3.3 V missing at the board", 'brake minus wire carries battery current', 'brake current too high', 'no brake current', 'rail too high', 'branch voltage lost',
       'drive silent on the bus, pulses present', 'clamp on without cause', 'drive ignores the stop wire', 'joint still moves after the stop', 'planned stop: brake', 'processor silent: brakes, then reset, then cut', 'branch cut: brake', 'stored limits damaged', 'angle signal missing', 'nobody asked for a brake: drive off')
STAGE = {0x3c5a96f0: 'off', 0x5a3cf096: 'ready', 0x96f03c5a: 'opening', 0xf0965a3c: 'run', 0xa5c30f69: 'braked', 0xc3a5690f: 'limp', 0x0f69a5c3: 'reset'}; BRANCH = {0x695ac30f: 'off', 0xb42d871e: 'charge', 0x2db41e87: 'on', 0x871eb42d: 'cut', 0x1e872db4: 'drop'}
START, OPEN, STOP, ASK = 0x5354a11f, 0x4f50e200, 0x504c3300, 0x51000000; RUN, LOOP, NO, NC = 1, 8, 32, 64      # orders; bits of Raw.pins
u8, u16, u32, f32 = ct.c_uint8, ct.c_uint16, ct.c_uint32, ct.c_float


class S(ct.Structure):
    def as_dict(self): return {n: getattr(self, n) for n, *_ in self._fields_}
class Cfg(S): _fields_ = [(n, f32) for n in 'track fast over cross volts amps'.split()] + [('ratio', f32 * J), ('r_ohm', f32 * J)] + [(n, f32) for n in 'clamp_on_v clamp_extra_a ratio_low ratio_high hot_a short_a'.split()] + [('lapse_us', u32), ('bus_us', u32), ('joints', u16), ('own_id', u16), ('drive_id', u16 * J), ('charge', u16), ('settle', u16), ('full', u16)]
class Frame(S): _fields_ = [('id', u32), ('us', u32), ('len', u8), ('d', u8 * 64)]
class RawJoint(S): _fields_ = [('edge_us', u32)] + [(n, u16) for n in 'edge_new ang_new ang_period ang_high brake reset logic'.split()]
class Raw(S): _fields_ = [('now_us', u32), ('branch', u16), ('amps', u16), ('v24', u16), ('v12', u16), ('pins', u8), ('n', u8), ('lost', u8), ('spare', u8), ('j', RawJoint * J), ('f', Frame * NF)]
class Out(S): _fields_ = [(n, u8 * J) for n in 'brake_hi brake_lo reset permit stop_ok'.split()] + [(n, u8) for n in 'alive start precharge branch drop answer'.split()] + [('say', u32 * 2)]
class Dj(S): _fields_ = [('stage', u32), ('guard', u32)] + [(n, u16) for n in 'n_health n_silent n_closed n_reset n_good n_open'.split()] + [(n, u8) for n in 'ran kind why cut'.split()]
class Db(S): _fields_ = [('stage', u32), ('guard', u32)] + [(n, u16) for n in 'n_press n_ack n_step'.split()] + [(n, u8) for n in 'ack keep go cutting'.split()]


def lib(*defines):
    """fw/stopboard.c for this computer. defines: SB_OLD_... or SB_PLANT_..., only for the tests."""
    if defines in _lib: return _lib[defines]
    src = [HERE / 'fw' / f for f in ('stopboard.c', 'stopboard.h', 'decide.h', 'host.c')]; h = hashlib.sha256(b''.join(p.read_bytes() for p in src) + repr(defines + tuple(FLAGS)).encode()).hexdigest()[:16]; so = WORK / f'host-{h}.so'; WORK.mkdir(parents=True, exist_ok=True)
    if not so.exists(): t = WORK / f'host.{os.getpid()}'; sp.run(['gcc', *FLAGS, *(f'-D{d}' for d in defines), '-shared', '-fPIC', str(HERE / 'fw/host.c'), '-o', str(t)], check=True); os.replace(t, so)
    L = ct.CDLL(str(so)); L.sbh_size.restype = ct.c_int; L.sb_init.argtypes = [ct.c_void_p, ct.POINTER(Cfg)]; L.sb_step.argtypes = [ct.c_void_p, ct.POINTER(Raw), ct.POINTER(Out)]; L.sbh_dj.restype = ct.POINTER(Dj); L.sbh_dj.argtypes = [ct.c_void_p, ct.c_int]; L.sbh_db.restype = ct.POINTER(Db); L.sbh_db.argtypes = [ct.c_void_p]
    L.sbh_hash.restype = L.sbh_hashed.restype = u32; L.sbh_hash.argtypes = [ct.c_void_p]; L.sbh_sizes.argtypes = [ct.POINTER(ct.c_int)]; n = (ct.c_int * 4)(); L.sbh_sizes(n); assert list(n) == [ct.sizeof(x) for x in (Cfg, Raw, Out, Dj)], (list(n), [ct.sizeof(x) for x in (Cfg, Raw, Out, Dj)]); _lib[defines] = L; return L


def source():
    """Hash of the program. Every stored result carries it, and the test refuses a result of another program."""
    return hashlib.sha256(b''.join((HERE / 'fw' / f).read_bytes() for f in ('stopboard.h', 'decide.h', 'stopboard.c', 'board_g474.c'))).hexdigest()


def config(L=None, **k):
    c = Cfg.from_buffer_copy(Cfg.in_dll(L or lib(), 'sb_default'))
    for a, b in k.items(): setattr(c, a, type(getattr(c, a))(*b) if isinstance(b, (list, tuple)) else b)
    return c


def adc(x, full): return min(4095, max(0, round(x / full * 4095))) if x == x else 0
def order(i, c): import struct; return 0x8000 | i, bytes([1, 0, 10, 0x0c, 6, 0x20]) + struct.pack('<6f', c['pos_rad'] / TAU, c['vel_rad_s'] / TAU, c['ff_nm'], 1., 1., math.nan) + bytes([0x0d, 0x27]) + struct.pack('<f', math.nan) + bytes([0x1c, 4, 1, 0x1d, 0x0d, 0x11, 0, 0x11, 0x0f, 0x19, 0xe0, 3])      # chip.py position() + ASK + our step counter
def answer(i, r): import struct; return i << 8, bytes([0x2c, 4, 1]) + struct.pack('<4f', r.pos_rad / TAU, r.vel_rad_s / TAU, r.torque_nm, r.iq_a) + bytes([0x2d, 0x0d]) + struct.pack('<f', r.bus_v) + bytes([0x21, 0, r.mode & 127, 0x21, 0x0f, min(r.fault, 127), 0x29, 0xe0, 3]) + struct.pack('<I', r.count & 0xffffffff)
def power(i, w): import struct; return i << 8, bytes([0x2d, 7]) + struct.pack('<f', w)
def told(a): import struct; return OWN, struct.pack('<II', a, a ^ 0xffffffff)


class Program:
    """The compiled program and nothing else: raw readings in, orders out."""
    def __init__(self, cfg=None, defines=(), tape=None): self.defines = tuple(defines); self.L = lib(*defines); self.cfg = cfg or config(self.L); self.s = ct.create_string_buffer(self.L.sbh_size()); self.L.sb_init(self.s, self.cfg); self.out = Out(); self.tape = tape
    def step(self, raw):
        self.L.sb_step(self.s, raw, self.out)
        if self.tape is not None: self.tape.append((bytes(raw), bytes(self.out), self.L.sbh_hash(self.s)))
        return self.out
    def joint(self, i=0): return self.L.sbh_dj(self.s, i)[0]
    def branch(self): return self.L.sbh_db(self.s)[0]
    def stage(self, i=0): return STAGE.get(self.joint(i).stage, 'damaged')


class Firmware(StopBoard):
    """`old`: the StopBoard whose parts, readings and tolerances are taken over."""
    def __init__(self, old, defines=(), tape=None, clock0=0, settle=0, start=None, **cfg):
        self.__dict__.update(old.__dict__); n = len(old.j); L = lib(*defines); lim = old.lim; self.log, self.first, self.clock0 = [], None, clock0
        r = [x['ratio'] for x in self.said]; self.p = Program(config(L, joints=n, ratio=(r + [1.] * J)[:J], r_ohm=([x['r'] for x in self.said] + [0.] * J)[:J], settle=settle, track=lim['track'], fast=lim['fast'], over=lim['over'], cross=lim['cross'], volts=lim['volts'], amps=lim['amps'], **cfg), defines, tape)
        self.box = []; self.k = 0; self.want = [False] * n; self.asked = self.stopped = False; self.was = [('run', 0)] * n; self.edge = [None] * n; self.ang = [None] * n; self.o = Out(); self.pulse = [-1.] * n; self.trusted = [False] * n; self.held = None; self.bwas = 'on'; self.before = []
        self.rest = start or [0.] * n                                                  # the angle chips pulse before time zero too: the resting joint's angle, without sensor noise
        for q in range(700):                                                           # before time zero: the board wakes, a person presses and releases the start button, the robot computer asks for a start, the branch is charged
            self.odd = q % 2; raw = self.raw(None, -.35 + q * TICK, run=q > 362, pressed=40 <= q < 300, volts=37.8 if q > 420 else 0.); f = [told(START)] if q == 360 else []; self.fill(raw, f); self.p.step(raw)
        assert self.p.stage() == 'ready', self.p.stage(); self.o = Out.from_buffer_copy(self.p.out)

    def us(self, t): return (round(t * 1e6) + 400000 + self.clock0) & 0xffffffff
    def fill(self, raw, frames):
        raw.n = min(len(frames), NF); raw.lost = min(255, max(0, len(frames) - NF))
        for f, x in zip(raw.f, frames): f.id, d = x[:2]; f.len = len(d); f.us = x[2] if len(x) > 2 else raw.now_us; f.d[:len(d)] = d
    def raw(self, x, t, run=True, loop=True, volts=0., pressed=False):
        r = Raw(); r.now_us = self.us(t); F = self.fault; pin = self.pins() if self.pins and x else {}; amps = x.branch_a * (1 + self.err[0]) if x else 0.; volts = x.branch_v * (1 + self.err[1]) if x else volts
        r.branch, r.amps, r.v24, r.v12 = adc(volts, 66.), adc((0. if amps != amps else amps) + 165., 330.), adc(24., 40.), adc(12., 20.); r.pins = run | 2 * self.d1_on | 4 * self.d2_on | 8 * loop | 16 * bool(pin.get('clamp_gate', False)) | (NO if pressed else NC)
        for i in range(len(self.j)):
            j = r.j[i]; e = self.pulse[i]; j.edge_new = e >= 0 and e != self.edge[i]; self.edge[i] = e; j.edge_us = self.us(max(e, -.3)); a = x.angle[i] if x else (t, self.rest[i]) if self.odd else None
            if a and a[0] != self.ang[i]: self.ang[i] = a[0]; j.ang_new = 1; j.ang_period = 42500; j.ang_high = round((round(a[1] / TAU * 4096) % 4096 + 16) * 42500 / 4119)
            l = self.lines[i]; j.brake = adc(self.brakes[i]()['brake_a'] if self.brakes and l.coil else .84 * l.coil, 6.6); j.reset = adc(0. if l.reset or F.get('reset_open') == i else 3.3 * self.pull, 6.6) if volts > 8 else 0; j.logic = adc(3.3, 6.6) if volts > 8 else 0
        return r

    def release(self, i): self.want[i] = True; self.j[i].released = 0.
    def start(self, i): pass                                                            # done before time zero
    def step(self, h, x):
        t, F = x.t, self.fault; dead, frozen, blank = 'processor_dead' in F or 'power_lost' in F, 'processor_frozen' in F, 'processor_confused' in F; n = len(self.j)
        for a, c in x.orders: self.box.append((*order(self.p.cfg.drive_id[c.get('joint', 0)], c), self.us(a)))
        if 'bus_deaf' not in F:
            for r in x.replies: i, d = answer(self.p.cfg.drive_id[getattr(r, 'joint', 0)], r); self.box.append((i, d, (self.us(r.t) + 300) & 0xffffffff))
            if x.replies and self.pins: self.box.append(power(0x20, self.pins().get('neighbour_a', 0.) * x.branch_v))
        if x.stop_asked and not self.stopped: self.stopped = True; self.box.append(told(STOP))
        for i in range(n):
            hum = F.get('health_open') == i and self.noise_v > self.schmitt and not (self.lines[i].reset or self.lines[i].stop_open)
            if not self.wired or hum: self.pulse[i] = t
            elif F.get('health_open') != i: self.pulse[i] = max(self.pulse[i], x.edge_t[i])
        live = [t - e <= self.lapse and e >= 0 for e in self.pulse]
        while self.kr * TICK <= t + 1e-9:
            self.kr += 1
            if dead or frozen: self.box.clear(); continue
            self.fed = t
            if blank: self.box.clear(); continue
            if any(self.want[i] and self.p.stage(i) == 'ready' for i in range(n)): self.box.append(told(OPEN | sum(w << i for i, w in enumerate(self.want))))
            raw = self.raw(x, t, run=self.latch and 'power_lost' not in F, loop='button' not in F); self.fill(raw, self.box); self.box.clear(); self.o = Out.from_buffer_copy(self.p.step(raw)); self.news(t)
        if blank and math.floor(t) > math.floor(F['processor_confused']) and 'asked' not in F: F['asked'] = 1; self.latch = False; self.note(t, None, 'wrong answer to the robot computer: everything stops')
        # ---- timer chips, as in boards.py: nothing below asks the processor
        if self.latch and t - self.fed > self.alive: self.latch = False; self.note(t, None, 'processor silent: brakes, then reset, then cut')
        if 'button' in F and self.latch: self.latch = False; self.note(t, None, 'stop button')
        on = 'power_lost' not in F; run = self.latch and on
        if not on and self.first is None: self.note(t, None, 'board has no power')
        self.run_off = None if run else t if self.run_off is None else self.run_off; self.d1_on = on and (run or t - self.run_off < self.d1)
        self.d1_off = None if self.d1_on else t if self.d1_off is None else self.d1_off; self.d2_on = on and (self.d1_on or t - self.d1_off < self.d2)
        for i, l in enumerate(self.lines):
            o = self.o; pin = lambda b: bool(b) and not dead
            l.coil = run and pin(o.brake_hi[i] and o.brake_lo[i]) and live[i]; self.trusted[i] |= self.p.stage(i) == 'run'
            if (dead or frozen) and self.trusted[i] and run and not live[i] and not self.j[i].told: self.j[i].told.add('chip'); self.note(t, i, 'health wire quiet: brake')
            l.reset = (not (self.d1_on and pin(o.permit[i])) or pin(o.reset[i])) and F.get('reset_open') != i; l.stop_open = not (self.d1_on and pin(o.stop_ok[i])) and F.get('stop_wire_grounded') != i
        self.branch.switch = self.d2_on and pin(self.o.branch); loop = not pin(self.o.drop)
        self.loop_off = None if loop else t if self.loop_off is None else self.loop_off; self.branch.contactor = loop or t - self.loop_off < self.cont; return self.lines, self.branch

    def news(self, t):
        """The log, from the program's own state."""
        for i in range(len(self.j)):
            d = self.p.joint(i); s = STAGE.get(d.stage, 'damaged'); was, why = self.was[i]
            if s == 'run' and not self.trusted[i]: self.note(t, i, 'started')
            if d.why and d.why != why: self.note(t, i, WHY[d.why])
            if s == 'reset' and was not in ('reset', 'ready'): self.note(t, i, 'reset')
            self.was[i] = (s, d.why)
        b = BRANCH.get(self.p.branch().stage, 'damaged')
        if b != self.bwas: self.note(t, None, {'cut': 'supply cut', 'drop': 'main contactor dropped'}.get(b, b)); self.bwas = b
    def seen(self): return []
    def inject(self, kind, on=True, value=0.):
        if kind == 'limits_huge' and on:
            for k in ('track', 'fast', 'over', 'cross', 'volts', 'amps'): setattr(self.p.cfg, k, 1e9)
        else: super().inject(kind, on, value)


def fit(rig, **k):
    """Puts the program into a joint that is ready to run: the plain one of core.py or the one of cases/play.py, whose board sits inside a wrapper."""
    new = Firmware(getattr(rig.board, 'inner', rig.board), **{'start': list(rig.job.q0), **k})
    if hasattr(rig.board, 'inner'): rig.board.inner = new
    else: rig.board = new
    return new
