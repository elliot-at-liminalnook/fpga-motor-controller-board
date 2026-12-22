"""Break the listed wires, parts and stored numbers of the proposed stop board, one at a time, and ask two questions. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.stopspec.walk            (from independent/commercial, under a minute, writes walk.json)
    bin/light python3 -B -m studies.stopspec.walk --sweep N  (N = 0 to 4: leaves out one safeguard at a time, writes sweep.json)

1. Does the joint still stop when its drive then fails?   2. Does anybody notice the broken part?
A break that answers no to both is a hole. main() exits 1 if there is one. It says nothing about a part that is not in WIRES, PARTS or MEMORY.

OUR SIMULATION of a paper design. It steps the wires, timers, transistors and the small processor's rules every 0.5 ms for ONE loaded joint.
Three layers, kept apart: look() is the hardware and knows what is broken. sense() is what reaches the processor's pins, and SIGNALS names the line of signals.csv for each.
rules() is the processor. It gets those readings, its own orders, its own memory and its stored limits, and nothing else. The first version let it ask for the name of the broken part (review, 2026-12-22).
`SAFEGUARDS` can be switched off one at a time. A test checks that the walk then finds the holes they were there to close.
"""
import fcntl, json, sys, zlib
from dataclasses import astuple, dataclass
from functools import lru_cache
from pathlib import Path
from studies.stopspec import circuits

HERE = Path(__file__).resolve().parent
DT = .5                                                        # ms
L_ = json.loads((HERE / 'limits.json').read_text())['limits']; T = {k: float(v['value']) for k, v in L_.items()}
STORED = {k: T[k] for k in ('health_lapse_ms', 'ask_drive_ms', 'notice_wrong_ms', 'bus_quiet_ms', 'reset_ratio_low', 'reset_ratio_high', 'brake_to_reset_ms', 'reset_to_cut_ms', 'brake_hot_A', 'brake_short_A', 'clamp_extra_A', 'clamp_time_ms', 'clamp_on_V')}     # the numbers rules() works with, in the processor's memory
checksum = lambda table: zlib.crc32(json.dumps(table, sort_keys=True).encode()); GOOD_SUM = checksum(STORED)
SAFEGUARDS = dict(
    reset_readback='read the reset lead\'s voltage while running', second_reset_switch='second reset transistor, worked by the processor directly',
    reset_default_on='reset transistor held on by the drive\'s own 3.3 V', brake_high_switch='second brake switch, on the plus side',
    brake_current='measure brake current at the minus switch', processor_reads_health='processor times the health pulses itself, beside the timer chip',
    hardware_health='timer chip on the health wire', alive_timer='timer chip that watches the processor', branch_switch='electronic switch for the supply branch',
    switch_readback='measure the branch voltage', contactor_loop='loop to the main contactor', start_test='the test at every start',
    host_question='robot computer asks the board a trick question once a second', limits_checksum='checksum over the stored limits, in that answer and at every start', rail_crowbar='fuse and clamp on the 5 V rail')
WIRES = {
    'reset lead': 'drive debug plug pin 2', 'drive 3.3 V lead': 'drive debug plug pin 6', 'lead ground': 'drive debug plug pin 4',
    'stop wire': 'drive AUX1 pin D', 'health wire': 'drive AUX1 pin E', 'brake plus': 'brake coil', 'brake minus': 'brake coil',
    'angle signal': 'output angle chip', 'angle supply': 'output angle chip', 'bus wire': 'CAN', 'drive supply plus': 'branch to drive',
    'drive supply minus': 'drive to star point', 'emergency loop': 'stop button', 'contactor loop': 'main contactor coil'}
HARM = ('open', 'ground', '3.3 V', 'battery')
NORMAL_STATE = (('lead ground', 'ground'), ('drive supply minus', 'ground'), ('angle supply', '3.3 V'))      # that is where they belong
PARTS = {                                                      # part: ways it can break. on/off = stuck that way
    'processor': ('dead, pins let go', 'frozen, pins stay', 'runs but decides nothing'), 'alive timer U1': ('high', 'low'), 'run latch U2': ('high', 'low'),
    'first delay U3': ('high', 'low'), 'second delay U4': ('high', 'low'), 'permit gate U12': ('high', 'low'), 'health timer U5': ('high', 'low'), 'health filter U6': ('high', 'low'),
    'brake gate U7 plus side': ('high', 'low'), 'brake gate U8 minus side': ('high', 'low'), 'brake switch plus Q5': ('on', 'off'), 'brake switch minus Q6': ('on', 'off'),
    'brake clamp D6': ('open', 'short'), 'brake freewheel D5': ('open', 'short'), 'brake current resistor': ('open', 'short'), 'brake': ('does not grip', 'does not open'),
    'reset transistor Q1': ('on', 'off'), 'permit transistor Q2': ('on', 'off'), 'second reset transistor Q3': ('on', 'off'), 'reset resistor 100 ohm': ('open', 'short'), 'reset pull-down 330 kohm': ('open', 'short'),
    'stop wire transistor Q4': ('on', 'off'), 'health pull-down 1 kohm': ('open', 'short'),
    'branch driver U9': ('high', 'low'), 'branch transistors Q7': ('on', 'off'), 'precharge transistor Q9': ('on', 'off'), 'branch current resistor': ('open', 'short'), 'branch output diode': ('open', 'short'),
    'branch fuse': ('open',), 'clamp transistor Q8': ('on', 'off'), 'clamp comparator U10': ('high', 'low'),
    '3.3 V rail': ('high', 'low'), '12 V rail': ('high', 'low'), '24 V brake rail': ('high', 'low'), 'rail clamp': ('open', 'short'), 'angle chip': ('frozen', 'dead'), 'bus chip': ('dead',), 'power watcher U11': ('high', 'low')}
MEMORY = {'memory ' + k: ('far too large', 'zero') for k in STORED}
TROUBLE = {'program frozen': 'outputs stay as they were, pulses end', 'program wrong': 'pushes the wrong way, pulses go on, ignores the stop wire, lies on the bus',
           'transistor shorted': 'ignores reset and stop wire. Only cutting the supply ends the push', 'lets go, pulses go on': 'no torque, the load falls, and the drive still says it is well. It reports its own motor angle truthfully'}
SIGNALS = {                                                    # reading in rules(): its line in signals.csv
    'pulse_age_ms': 'health pulse in', 'brake_A': 'brake current in', 'reset_V': 'reset lead voltage in', 'drive_3V3': 'drive 3.3 V in', 'angle_pulses': 'output angle in', 'angle_moves': 'output angle in', 'bus': 'bus pairs',
    'run': 'run readback in', 'delay_1': 'both delays readback in', 'delay_2': 'both delays readback in', 'branch_V': 'branch volts before and after the switch', 'extra_A': 'branch current in', 'clamp_gate': 'clamp gate and resistor temperature',
    'rail_24_V': 'rails 24 V and 12 V', 'rail_12_V': 'rails 24 V and 12 V'}


@dataclass
class Cmd:                                                     # what the board's processor orders. The last four are used by the start test only
    run: bool = True; brake_hi: bool = True; brake_lo: bool = True; reset: bool = False; permit: bool = True; stop_ok: bool = True; branch: bool = True; contactor: bool = True; toggles: bool = True
    precharge: bool = False; nudge: bool = False; clamp_test: bool = False; watcher_test: bool = False


@dataclass
class Hw:                                                      # state of the timer chips, ms since the input last kept them up
    alive: float = 0.; d1: float = 0.; d2: float = 0.; pulse: float = 0.; latch: bool = True; coil_off: float = 0.; coil_V: float = 8.; needs: float = 0.; loop_off: float = 0.; gone: bool = False


class Mem:                                                     # what the processor remembers between steps
    def __init__(s): s.t = 0.; s.health = s.moved = s.silent = s.extra = s.closed = s.reset = s.cut = s.short = None; s.clamp = False; s.seen = {}
    def note(s, what): s.seen.setdefault(what, round(s.t, 2))


def pairs(broken): return () if broken is None else (broken,) if isinstance(broken[0], str) else tuple(broken)


# ---------------- brake coil: circuits.py's hand formula, within 0.1 % of ngspice ----------------
D6_V, TAU = 68., 1e3 * circuits.coil(80, .5)['l'] / circuits.coil(80, .5)['r']; COIL_R = circuits.coil(80, .5)['r']
@lru_cache(None)
def grip_ms(start_V, against_V):
    """Slow end of the time to 90 % torque, from the volts that were across the coil and the volts now working against its current. D6 sits from the minus wire to ground, so a plus wire that is still live helps the current on."""
    c = [circuits.coil(80, d) for d in circuits.DROP]; f = circuits.math.log
    return 1.2 * (circuits.MAYR[80]['t90'] + max(0., max(1e3 * x['l'] / x['r'] * f((start_V + against_V) / (x['level'] * 8. + against_V)) for x in c)))


# ---------------- the processor's rules while running ----------------
def rules(m, c, s, lim, on):
    """m: readings (SIGNALS). c: its orders. s: its memory. lim: its stored limits. on(name): is that safeguard built in? Nothing here knows what is broken."""
    t = s.t
    def close(): c.brake_hi = c.brake_lo = False
    def reset(): c.reset = True; c.permit = c.stop_ok = False; s.reset = t if s.reset is None else s.reset
    def lasts(name, now, ms):                                                                   # has `now` been true for ms?
        setattr(s, name, (t if getattr(s, name) is None else getattr(s, name)) if now else None); return now and t - getattr(s, name) >= ms
    says = m['bus']; pulses_end = on('processor_reads_health') and m['pulse_age_ms'] > lim['health_lapse_ms']
    if pulses_end: close()
    if lasts('health', pulses_end, lim['ask_drive_ms']) and s.reset is None:
        if says and says['state'] == 'running': s.note('health pulses missing but the drive answers')
        elif not (says and says['state'] == 'stopped' and not c.stop_ok): s.note('drive has gone quiet or reports a fault'); reset()
    moves = (m['angle_pulses'] and m['angle_moves']) or bool(says and says['moves'])              # the output angle, and the motor angle the drive reports
    if lasts('moved', moves, lim['notice_wrong_ms']) and s.reset is None: s.note('joint does not do as ordered'); close(); reset()
    if not m['angle_pulses']: s.note('angle signal missing'); close()
    if on('reset_readback') and not c.reset and m['branch_V'] > 20:
        if m['delay_1'] and not lim['reset_ratio_low'] <= m['reset_V'] / 3.3 <= lim['reset_ratio_high']: s.note('reset lead voltage wrong'); close()
        if not 2.9 < m['drive_3V3'] < 3.6: s.note("drive's 3.3 V missing at the board"); close()
    if on('brake_current') and c.brake_lo and m['run']:
        if m['brake_A'] > lim['brake_short_A']: s.note('brake minus wire carries battery current'); close(); s.short = t
        elif m['brake_A'] > lim['brake_hot_A']: s.note('brake current too high'); close()
        elif m['brake_A'] < .4: s.note('no brake current'); close()
    if s.short is not None and t - s.short >= 1: c.branch = False
    if m['rail_24_V'] > 28: s.note('24 V rail too high'); close()
    if m['rail_12_V'] > 14: s.note('12 V rail too high'); close(); s.clamp = True
    if on('switch_readback') and c.branch and m['branch_V'] < 20: s.note('branch voltage lost'); close()
    if lasts('silent', not says and m['pulse_age_ms'] <= lim['health_lapse_ms'], lim['bus_quiet_ms']): s.note('drive silent on the bus, pulses present'); close()
    if (m['clamp_gate'] and m['branch_V'] < lim['clamp_on_V'] - 1.5) or lasts('extra', m['extra_A'] > lim['clamp_extra_A'], lim['clamp_time_ms']): s.clamp = True; s.note('clamp on without cause')
    if s.clamp: close(); reset()
    # a pause: brakes first, then the stop wire. Pulses that go on after that mean the drive does not obey
    if lasts('closed', not c.brake_lo, lim['brake_to_reset_ms']):
        c.stop_ok = False
        if t - s.closed >= lim['brake_to_reset_ms'] + 1 and m['pulse_age_ms'] < DT and s.reset is None: s.note('drive ignores the stop wire'); reset()
        if not m['angle_pulses'] and s.reset is None: reset()                                   # cannot see whether the joint still pushes, so assume it does
    # after a reset: did it work? If not, cut the branch. If that fails too, drop the main contactor.
    # A joint that falls until its brake grips looks the same as one that is pushed, so a loaded joint gets its branch cut either way
    if s.reset is not None and t - s.reset >= lim['reset_to_cut_ms']:
        blind = not m['angle_pulses'] and s.closed is not None and t - s.closed >= lim['brake_to_reset_ms']
        if blind or s.clamp or (m['reset_V'] > .99 and on('reset_readback')) or m['pulse_age_ms'] < DT or (moves and t - s.reset >= lim['reset_to_cut_ms'] + 5): c.branch = False
    if not c.branch:
        s.cut = t if s.cut is None else s.cut
        if on('switch_readback') and m['branch_V'] > 20 and t - s.cut >= 1: s.note('branch switch did not open'); c.contactor = False


class Joint:
    """One joint with one broken thing. `broken` is (name, how), a tuple of two such pairs, or None. `off` is a set of safeguards left out."""
    def __init__(self, broken=None, trouble=None, off=()):
        self.b, self.trouble, self.off = pairs(broken), None, set(off); self.later = trouble; self.hw, self.c, self.mem = Hw(), Cmd(), Mem(); self.fried = self.pressed = False; self.t = 0.
        self.lim = {k: 1e9 if ('memory ' + k, 'far too large') in self.b else 0. if ('memory ' + k, 'zero') in self.b else x for k, x in STORED.items()}

    seen = property(lambda self: self.mem.seen)
    def is_(self, name, *how): return any(n == name and h in how for n, h in self.b)
    def has(self, s): return s not in self.off

    # ---------------- wires, switches and voltages at this instant ----------------
    def look(self):
        b, h, c, on = self.is_, self.hw, self.c, self.has; v = {}
        stuck = lambda part, x: True if b(part, 'high', 'on') else False if b(part, 'low', 'off') else x
        rail_high = b('3.3 V rail', 'high') or b('brake plus', '3.3 V'); crowbar = on('rail_crowbar') and not b('rail clamp', 'open')      # Q5 pushes 24 V into the 3.3 V rail when the brake plus wire touches it
        logic_dead = b('3.3 V rail', 'low') or b('12 V rail', 'low') or b('rail clamp', 'short') or b('lead ground', '3.3 V') or b('drive supply minus', '3.3 V') or b('branch fuse', 'open') or (rail_high and crowbar)    # crowbar blows the fuse: no power is the safe side. The 12 V rail feeds the 5 V and 3.3 V ones
        mad = rail_high and not crowbar                                                            # worst case: every output stuck at 'run'
        mcu = not (b('processor', 'dead, pins let go', 'frozen, pins stay') or logic_dead or mad); v['mcu'] = mcu
        out = lambda x: x if b('processor', 'frozen, pins stay') else mcu and x                     # a dead processor lets its pins go and pull-downs win. A frozen one leaves them
        alive = stuck('alive timer U1', (h.alive <= T['alive_lapse_ms']) if on('alive_timer') else True)
        estop = b('emergency loop', 'battery') or not (self.pressed or b('emergency loop', 'open', 'ground', '3.3 V')); power_ok = stuck('power watcher U11', not logic_dead and not c.watcher_test)
        run = stuck('run latch U2', h.latch and alive and estop and power_ok) and not logic_dead
        d1 = stuck('first delay U3', run or h.d1 < T['brake_to_reset_ms']) and not logic_dead
        d2 = stuck('second delay U4', d1 or h.d2 < T['reset_to_cut_ms']) and not logic_dead
        if mad: run = d1 = d2 = True
        v |= dict(alive=alive, run=run, d1=d1, d2=d2)
        # supply branch
        gate = stuck('branch driver U9', d2 and (out(c.branch) or mad))
        around = stuck('precharge transistor Q9', d2 and out(c.precharge))                          # 15 ohm round the switch. Worst case: counted as full supply
        sw = (stuck('branch transistors Q7', gate) or around if on('branch_switch') else True) or b('drive supply plus', 'battery')   # battery touching the drive's plus wire goes round the switch
        loop = (mad or not mcu or c.contactor or b('contactor loop', 'ground', '3.3 V', 'battery') or not on('contactor_loop')) and not b('contactor loop', 'open'); v['loop'] = loop
        contactor = loop or h.loop_off < T['contactor_ms']                                         # its contacts open this long after its coil loses power
        bat = contactor and not b('branch fuse', 'open') and not b('branch current resistor', 'open') and not b('branch output diode', 'short') and not b('drive supply plus', 'ground') and not b('drive supply minus', 'battery') and not b('lead ground', 'battery')   # a short to ground opens the branch switch, or the fuse if that has failed
        v['branch'] = sw and bat; v['v_branch'] = 37.8 if v['branch'] else 0.
        powered = v['branch'] and not b('drive supply plus', 'open', '3.3 V') and not b('drive supply minus', 'open'); v['powered'] = powered
        # battery voltage on a signal pin of the drive kills its processor. Worst case: outputs stay on, reset is ignored
        if any(h == 'battery' and n in ('reset lead', 'drive 3.3 V lead', 'stop wire', 'health wire') for n, h in self.b): self.fried = True
        d33 = 3.3 if powered and not self.fried and not b('drive 3.3 V lead', 'ground') else 0.     # the drive's own 3.3 V
        v3 = 0. if b('drive 3.3 V lead', 'open', 'ground') else 3.3 if b('drive 3.3 V lead', '3.3 V') else 37.8 if b('drive 3.3 V lead', 'battery') else d33; v['v3d'] = v3
        # reset lead: 25 to 55 kohm pull-up in the drive, 330 kohm to ground on the board, both transistors through one 100 ohm resistor
        q2 = stuck('permit transistor Q2', stuck('permit gate U12', d1 and (out(c.permit) or mad))); q1 = stuck('reset transistor Q1', (v3 > 2.5 and not q2) if on('reset_default_on') else False)
        q3 = stuck('second reset transistor Q3', out(c.reset)) if on('second_reset_switch') else False
        pull = (q1 or q3) and not b('reset resistor 100 ohm', 'open') or b('reset pull-down 330 kohm', 'short'); good = d33 if b('reset pull-down 330 kohm', 'open') else d33 * 330 / (330 + 40)
        if b('reset lead', 'ground'): nd = nb = 0.
        elif b('reset lead', '3.3 V'): nd = nb = 3.3
        elif b('reset lead', 'battery'): nd = nb = 37.8
        elif b('reset lead', 'open'): nd, nb = d33, 0.
        else: nd = nb = 0. if pull else good
        v |= dict(nrst=nb, q1=q1, q3=q3, pull=pull)
        # stop wire: the drive runs only while it is low
        q4 = stuck('stop wire transistor Q4', d1 and (out(c.stop_ok) or mad))
        sd = 3.3 if b('stop wire', 'open', '3.3 V') else 0. if b('stop wire', 'ground') or q4 else 3.3
        # drive
        shorted = self.trouble == 'transistor shorted' or self.fried; reset = nd < .99 and not self.fried
        if reset: h.gone = True
        alive_drive = powered and not self.fried and d33 > 2.5 and not reset
        obeys = self.trouble in (None, 'lets go, pulses go on') and sd > 1.65; limp = self.trouble == 'lets go, pulses go on'
        push = powered and (shorted or (alive_drive and self.trouble in ('program frozen', 'program wrong')))
        hold = alive_drive and self.trouble is None and not obeys
        pulses = alive_drive and self.trouble in (None, 'program wrong', 'lets go, pulses go on') and not obeys
        turns = push or not (hold or self.grips()) or (c.nudge and hold and not self.grips()); v['turns'] = turns      # pushed, falling, or moved on purpose by the start test
        answers = alive_drive and self.trouble != 'program frozen' and not b('bus wire', *HARM) and not b('bus chip', 'dead')
        v |= dict(push=push, hold=hold, pulses=pulses, bus=dict(state='fault' if shorted else 'stopped' if obeys else 'running', moves=bool(turns and limp)) if answers else None)
        # health receiver
        at_board = pulses and not b('health wire', *HARM) and not b('health filter U6', 'high', 'low') and not b('health pull-down 1 kohm', 'short'); v['edge'] = at_board
        healthy = stuck('health timer U5', h.pulse <= T['health_lapse_ms']) if on('hardware_health') else True
        v['healthy_hw'] = healthy and not logic_dead or mad
        # clamp: 1 ohm across the branch
        v['clamp_gate'] = stuck('clamp comparator U10', out(c.clamp_test)); v['clamp_A'] = v['v_branch'] / 1. if stuck('clamp transistor Q8', v['clamp_gate']) or b('12 V rail', 'high') else 0.   # 12 V running away over-drives both gates: worst case both transistors stay on
        # brake
        rail24 = 37.8 if b('24 V brake rail', 'high') else 0. if b('24 V brake rail', 'low') else 24.; v |= dict(rail24=rail24, rail12=37.8 if b('12 V rail', 'high') else 12.)
        full = b('brake switch plus Q5', 'on') or b('brake gate U7 plus side', 'high')                 # stuck on, it no longer cuts 24 V down to an average of 8 V
        hi = stuck('brake switch plus Q5', stuck('brake gate U7 plus side', run and out(c.brake_hi)) or mad) and rail24 > 0 and not logic_dead
        if not on('brake_high_switch'): hi = not logic_dead
        lo = ((stuck('brake switch minus Q6', (stuck('brake gate U8 minus side', run and out(c.brake_lo) and v['healthy_hw']) or mad or b('12 V rail', 'high')) and not logic_dead)) and not b('brake current resistor', 'open')) or b('brake clamp D6', 'short')
        plus_bat = b('brake plus', 'battery') and v['branch']; minus_bat = b('brake minus', 'battery') and v['branch']
        feed = (hi and not b('brake plus', 'open', 'ground') and not b('brake freewheel D5', 'open', 'short')) or plus_bat   # without D5 the current dies between the 200 Hz pulses and the brake lets go: ASSUMED
        back = lo or b('brake minus', 'ground', '3.3 V'); coil = feed and back and not b('brake minus', 'open', 'battery')
        if minus_bat: coil = True                                                                  # current runs backwards into the 24 V rail. A coil does not mind which way
        v['coil_to_V'] = 0. if not coil else 37.8 - 24. if minus_bat else 37.8 if plus_bat else rail24 if full else rail24 / 3
        seen = lo and not b('brake current resistor', 'open', 'short') and not b('brake clamp D6', 'short')          # the resistor sits under Q6. D6 goes round both
        v['brake_A'] = 0. if not seen else 100. if minus_bat else h.coil_V / COIL_R if coil and not b('brake minus', 'ground', '3.3 V') else 0.      # battery straight through Q6: far above any coil current
        v |= dict(coil=coil, hi=hi, lo=lo, logic_dead=logic_dead)
        v['against_V'] = .8 if back else D6_V - (37.8 if plus_bat else rail24 if hi else 0.)            # minus side still closed: the current dies slowly through a diode
        return v

    def grips(self): return self.is_('brake', 'does not open') or (self.hw.coil_off > 0 and self.hw.coil_off >= self.hw.needs and not self.is_('brake', 'does not grip'))

    def sense(self, v):
        """What reaches the processor's pins. Every key has its line of signals.csv in SIGNALS."""
        b = self.is_; angle = not b('angle chip', 'dead') and not b('angle signal', *HARM) and not b('angle supply', 'open', 'ground', 'battery') and not v['logic_dead']
        return dict(pulse_age_ms=self.hw.pulse, brake_A=v['brake_A'], reset_V=v['nrst'], drive_3V3=v['v3d'], angle_pulses=angle, angle_moves=angle and v['turns'] and not b('angle chip', 'frozen'), bus=v['bus'], run=v['run'], delay_1=v['d1'], delay_2=v['d2'], branch_V=v['v_branch'],
                    extra_A=0. if b('branch current resistor', 'open', 'short') else v['clamp_A'], clamp_gate=v['clamp_gate'], rail_24_V=v['rail24'], rail_12_V=v['rail12'])      # extra_A: branch current above what the drives report on the bus

    def decide(self, v):
        self.mem.t = self.t
        if v['mcu'] and not self.is_('processor', 'runs but decides nothing'): rules(self.sense(v), self.c, self.mem, self.lim, self.has)

    def advance(self, v):
        h = self.hw; h.alive = 0. if v['mcu'] and self.c.toggles else h.alive + DT
        h.d1 = 0. if v['run'] else h.d1 + DT
        h.d2 = 0. if v['d1'] else h.d2 + DT
        h.pulse = 0. if v['edge'] else h.pulse + DT
        h.loop_off = 0. if v['loop'] else h.loop_off + DT
        if v['coil']: h.coil_off = 0.; h.coil_V += (v['coil_to_V'] - h.coil_V) * DT / TAU
        else:
            if h.coil_off == 0.: h.needs = grip_ms(round(h.coil_V, 1), round(v['against_V'], 1))
            h.coil_off += DT

    def step(self):
        v = self.look(); was = astuple(self.c); self.decide(v)
        if astuple(self.c) != was: v = self.look()
        if not v['run']: self.hw.latch = False                                                   # stays off until somebody starts again
        self.advance(v); self.t += DT; return v

    def go(self, ms=150., at=10.):
        """Run for `ms` after the drive's trouble starts at `at`. Returns when the push ended, by what, and when the brake gripped."""
        end = grip = by = None; v = self.look()
        while self.t < (at + ms if self.later else ms):
            if self.later and self.t >= at and self.trouble is None: self.trouble = self.later
            v = self.step()
            if self.t > at:
                if v['push']: end = by = None
                elif end is None: end = self.t - at; by = 'nothing pushes' if self.trouble == 'lets go, pulses go on' else 'supply cut' if not v['powered'] else 'reset'
                if self.grips(): grip = self.t - at if grip is None else grip
                elif self.hw.coil_off == 0.: grip = None
                if self.later and None not in (end, grip) and self.t - at > max(end, grip) + 8: break
        return dict(push_ends_ms=end, by=by, brake_grips_ms=grip, noticed=dict(self.seen), stopped_itself=not v['hold'] and not v['push'], branch_cut=not v['powered'], final=v)


# ---------------- the test at every start, and the question once a second ----------------
def host_answer(broken, off=()):
    """The robot computer's trick question. The board must answer with a decision, and with the checksum of the limits it is using."""
    x = Joint(broken, None, off); return None if x.is_('processor', 'runs but decides nothing') else checksum(x.lim) if x.has('limits_checksum') else GOOD_SUM


def start_test(broken, off=()):
    """List of checks that fail. The processor orders each combination in turn and compares what its pins read (sense) with what a good board reads."""
    if 'start_test' in off: return []
    bad = []
    def j(settle=5., pressed=False, **cmd):
        x = Joint(broken, None, off); x.c = Cmd(**cmd); x.pressed = pressed; x.hw.latch = cmd.get('run', True)
        if not x.hw.latch: x.hw.d1 = x.hw.d2 = 1e3
        for _ in range(int(settle / DT)): x.advance(x.look())
        v = x.look(); return x.sense(v) | dict(starts=v['mcu'])
    def want(name, ok):
        if not ok: bad.append(name)
    base = j(150.); has = lambda s: s not in off; none, good = (lambda m: m['brake_A'] < .4), (lambda m: .4 <= m['brake_A'] <= T['brake_hot_A'])
    if not base['starts']: return ['board does not start']
    if host_answer(broken, off) != GOOD_SUM and (host_answer(broken, off) is not None or has('host_question')): bad.append('answer to the trick question, with the checksum of the limits')
    if host_answer(broken, off) is None: return bad
    dark = j(20., run=False, branch=False)
    want('branch voltage is zero before switch-on', not has('switch_readback') or dark['branch_V'] < 5); want('no 3.3 V from the drive before switch-on', dark['drive_3V3'] < 1)
    want('precharge alone brings the branch up', not has('switch_readback') or j(branch=False, precharge=True)['branch_V'] > 20); want('branch voltage stays without precharge', not has('switch_readback') or base['branch_V'] > 20)
    want('main contactor drops when asked', not has('contactor_loop') or not has('switch_readback') or j(20., contactor=False)['branch_V'] < 5)
    want('drive answers on the bus', base['bus']); want('reset lead sits at the right voltage', not has('reset_readback') or T['reset_ratio_low'] <= base['reset_V'] / 3.3 <= T['reset_ratio_high'])
    want('second reset transistor silences the drive', not has('second_reset_switch') or not j(reset=True)['bus']); want('permit gate alone silences the drive', not has('reset_default_on') or not j(permit=False)['bus'])
    want('pulses arrive', base['pulse_age_ms'] <= T['health_lapse_ms'])
    s = j(stop_ok=False); want('opening the stop wire ends the pulses', s['pulse_age_ms'] > T['health_lapse_ms']); want('and then the timer chip cuts the brake current', not has('hardware_health') or not has('brake_current') or none(s))
    want('run drops when the processor falls silent', not j(4 * T['alive_lapse_ms'], toggles=False)['run'])
    late = j(70., toggles=False); want('both delays pass in turn and cut the branch', not late['delay_1'] and not late['delay_2'] and (not has('switch_readback') or late['branch_V'] < 5))
    early = first_lapse(broken, off); want('reset comes with the first delay, before the supply cut', (not has('reset_default_on') or early['reset_V'] < .99) and early['branch_V'] > 20)
    if has('brake_current'):
        want('brake current flows and is not too high', good(base)); want('minus switch alone stops it', none(j(brake_lo=False))); want('plus switch alone stops it', not has('brake_high_switch') or none(j(brake_hi=False)))
    want('a small motion shows at the output angle', base['angle_pulses'] and j(nudge=True)['angle_moves'])
    want('brake holds against that motion, let go by either switch alone', not any(j(130., nudge=True, **{k: False})['angle_moves'] for k in ('brake_lo', 'brake_hi') if k == 'brake_lo' or has('brake_high_switch')))
    want('clamp draws its current for 1 ms and stops', base['extra_A'] < 1 and not base['clamp_gate'] and j(clamp_test=True)['extra_A'] > T['clamp_extra_A'])
    want('power watcher drops run when its test input is pulled', not j(watcher_test=True)['run']); want('stop button pressed once a day drops run', not j(pressed=True)['run'])
    want('24 V and 12 V rails in range', 20 < base['rail_24_V'] < 28 and 10 < base['rail_12_V'] < 14)
    return bad


def first_lapse(broken, off):
    """Processor falls silent. The readings 1.5 ms after the first delay ends: reset should be on and the branch still up."""
    x = Joint(broken, None, off); x.c = Cmd(toggles=False); down = 0.
    for _ in range(int(300 / DT)):
        v = x.look(); x.advance(v); down = down + DT if not v['d1'] else 0.
        if down >= 1.5: break
    return x.sense(x.look())


# ---------------- the walk ----------------
def faults(): return [f for f in [(w, h) for w in WIRES for h in HARM] + [(p, h) for p, hs in (PARTS | MEMORY).items() for h in hs] if f not in NORMAL_STATE]


@lru_cache(None)
def unbroken(off): return {t: Joint(None, t, off).go() for t in TROUBLE}
def lost(r): return r['push_ends_ms'] is None or r['brake_grips_ms'] is None


def judge(broken, off=()):
    normal = unbroken(tuple(off)); x = Joint(broken, None, off); alone = x.go(60.); at_once = bool(alone['noticed']) or alone['stopped_itself']; first = min(alone['noticed'].values(), default=None)
    when_fails = [10.] + ([first - 1] if first and first > 11 else []) + ([300.] if not at_once and abs(x.hw.coil_V - 8) > .4 else [])      # the worst moment for the drive to fail is just before somebody notices
    if 'host_question' not in off and host_answer(broken, off) != GOOD_SUM: at_once = True; alone['noticed']['wrong answer to the trick question'] = 1000.
    out = {}; dead = not Joint(broken, None, off).go(8.)['final']['powered']                      # the break itself took the drive's power away
    for t, n in normal.items():
        worst = None
        for at in when_fails:
            r = Joint(broken, t, off).go(at=at); gone = lost(r) and not (dead and r['brake_grips_ms'] is not None)
            weaker = not lost(r) and not lost(n) and not dead and (r['push_ends_ms'] > n['push_ends_ms'] + 5 or r['brake_grips_ms'] > n['brake_grips_ms'] + 5 or (r['by'] == 'supply cut' and n['by'] == 'reset'))
            k = 2 if gone else 1 if weaker else 0
            if worst is None or k > worst[0]: worst = k, dict(push_ends_ms=r['push_ends_ms'], by=r['by'], brake_grips_ms=r['brake_grips_ms'], verdict=('kept', 'weaker', 'lost')[k])
        out[t] = worst[1]
    tests = start_test(broken, off); v = [x['verdict'] for x in out.values()]
    when = 'at once' if at_once else 'when it next moves' if broken == ('angle chip', 'frozen') else 'at the next start' if tests else 'never'
    return dict(broken=broken[0], how=broken[1], stop='lost' if 'lost' in v else 'weaker' if 'weaker' in v else 'kept', noticed=when, by=list(alone['noticed']) or (['joint stops by itself'] if alone['stopped_itself'] else tests[:2]), after=out)


def walk(off=()): return [judge(f, off) for f in faults()]
def hidden_pairs(rows):
    """Two breaks that nobody notices while running, both present before the next start. Which of these take the stop away?"""
    quiet = [(r['broken'], r['how']) for r in rows if r['noticed'] != 'at once' and r['stop'] != 'lost' and r['broken'] != 'angle chip']; bad = []; n = 0
    for i, a in enumerate(quiet):
        for b in quiet[i + 1:]:
            if a[0] == b[0]: continue
            n += 1
            if any(lost(Joint((a, b), t).go()) for t in TROUBLE): bad.append((a, b))
    say = lambda w: ' + '.join(f'{p}: {h}' for p, h in w); missed = [say(w) for w in bad if not start_test(w)]
    return dict(tried=n, stop_lost=len(bad), which=[say(w) for w in bad], found_by_the_start_test=len(bad) - len(missed), missed_by_the_start_test=missed)


def holes(rows): return [r for r in rows if r['stop'] == 'lost' and r['noticed'] == 'never']


ORDER = dict(stop=('kept', 'weaker', 'lost'), noticed=('at once', 'when it next moves', 'at the next start', 'never'))
def rank(r): return ORDER['stop'].index(r['stop']), ORDER['noticed'].index(r['noticed'])
def worse(new, old): return any(a > b for a, b in zip(rank(new), rank(old)))


def name(r): return f"{r['broken']}: {r['how']}"


def split(rows, memory):
    r = [x for x in rows if (x['broken'] in MEMORY) == memory]; return dict(tried=len(r), stop={k: sum(x['stop'] == k for x in r) for k in ORDER['stop']}, noticed={k: sum(x['noticed'] == k for x in r) for k in ORDER['noticed']})


def main():
    normal = {t: {k: v for k, v in Joint(None, t).go().items() if k not in ('final', 'noticed', 'stopped_itself')} for t in TROUBLE}; rows = walk(); lists = {}
    for r in rows: lists.setdefault(r['stop'], {}).setdefault(r['noticed'], []).append(name(r))
    d = dict(label='our simulation of a paper design. One loaded joint, one broken thing, then one drive failure', nothing_broken=normal, broken_things=len(rows), holes=len(holes(rows)),
             counts={k: {n: len(x) for n, x in v.items()} for k, v in lists.items()}, lists=lists, start_test_passes_when_healthy=start_test(None) == [],
             wires_and_parts=split(rows, False), stored_limits=split(rows, True), stored_limits_lost=[name(r) for r in rows if r['broken'] in MEMORY and r['stop'] == 'lost'], hidden_pairs=hidden_pairs(rows), rows=rows)
    (HERE / 'walk.json').write_text(json.dumps(d, indent=1, default=str) + '\n')
    print(json.dumps({k: v for k, v in d.items() if k != 'rows'}, indent=1)); return 1 if d['holes'] else 0


def sweep(share):
    """Leave out one safeguard at a time. What gets worse is what it is there for. share: every fifth safeguard, so that jobs side by side stay short. Merges into sweep.json."""
    base = {name(r): r for r in walk()}; out = {}
    for s in list(SAFEGUARDS)[share::5]:
        w = walk((s,)); say = lambda r: f"{name(r)} ({base[name(r)]['stop']}, {base[name(r)]['noticed']} -> {r['stop']}, {r['noticed']})"
        out[s] = dict(what=SAFEGUARDS[s], holes=[name(r) for r in holes(w)], stop_newly_lost=[name(r) for r in w if r['stop'] == 'lost' and base[name(r)]['stop'] != 'lost'], worse=[say(r) for r in w if worse(r, base[name(r)])])
    f = HERE / 'sweep.json'
    with open(HERE / 'walk.py') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX); old = json.loads(f.read_text()) if f.exists() else {}; old.update(out); f.write_text(json.dumps({s: old[s] for s in SAFEGUARDS if s in old}, indent=1) + '\n')
    print(json.dumps({k: (v['holes'], len(v['stop_newly_lost']), len(v['worse'])) for k, v in out.items()}, indent=1)); return 0


if __name__ == '__main__': sys.exit(sweep(int(sys.argv[2])) if '--sweep' in sys.argv else main())
