"""The one fault list. It never names a drive, and every drive gets it unchanged. SPDX-License-Identifier: MIT

A Case is one or more faults that strike at the same moment t0. Times inside a Case are counted from t0; draw() in play.py picks t0 over the whole job.
Values are in the units of KINDS. `spread` is the range a value is drawn from for each machine: OUR CHOICE, wide on purpose, with the study it came from in `source`.
A part that cannot do a fault raises KeyError. That is counted as "not tested", never as "passed".
"""
import math
from dataclasses import dataclass, replace
from ..parts import Fault
TURN = math.tau; PP = 20                                           # one motor turn; magnet pairs of the heavy joint's motor (outside/data.py)
# part -> kind -> what it means. A new controller implements the 'drive' rows in Drive.inject. Rows marked * are done by play.py around ANY drive, so nobody has to implement them.
KINDS = {
    'drive': {'hang': 'program frozen, timers keep their last output', 'hang_full': 'program frozen with full voltage on the motor; value: +1 lifts, -1 lowers', 'guard_dead': 'the drive\'s own watchdog does nothing', 'clock_stop': 'main clock stopped: transistors stay as they are', 'main_stuck': 'only the fast control interrupt still runs', 'limit_lost': 'current limit in memory 100 times too high, and every order also asks for value N.m at the motor', 'crash': 'program resets itself, outputs off',
              'enc_freeze': 'motor angle reading stands still', 'enc_jump': 'motor angle reading off by value, rad at the motor shaft', 'enc_noise': 'motor angle noise, rad rms at the motor shaft',
              'phase_sensor_dead': 'one current reading says zero; value: channel', 'current_stuck': 'one current reading keeps its last value; value: channel', 'reads': 'the first current reading is stuck at the raw count value, of 4096', 'current_scaled': 'all current readings times value', 'current_drift': 'one current reading runs away by value, A/s',
              'wrong_volts': 'the stage puts out value x 95 % of full voltage, whatever was asked; + lifts', 'volts_share': 'the stage puts out only this share of what was asked', 'volts_believed': 'the program itself works out value x full voltage and believes it', 'stage_ignores_off': 'the output stage keeps going when the program says off. Reset and supply cut still act',
              'winding_hot': 'winding jumps to value, deg C', 'health_stuck': '* health wire looks healthy for ever', 'health_broken': '* health wire goes quiet', 'stop_broken': '* stop wire opens', 'stop_stuck': '* stop wire cannot open', 'reset_broken': '* reset lead does nothing',
              'mute': '* the drive answers nothing', 'reply_stuck': '* the drive repeats its last answer', 'order_misread': '* the drive takes every position order off by value, rad at the motor shaft', 'lead_cut': '* supply wire of this drive broken',
              'gear_slip': '* the gear passes no more than value, N.m at the joint', 'gear_broken': '* motor and joint are no longer connected'},
    'bus': {'lost': 'this share of orders never arrives anywhere', 'late': 'orders arrive value s late', 'repeat': 'the last order is sent again and again', 'wrong': 'orders ask for value rad more at the joint, and everybody hears that', 'drift': 'orders run away smoothly by value, rad/s at the joint, and everybody hears that'},
    'host': {'silent': 'the robot computer sends nothing'},
    'supply': {'battery_refuses': 'the battery takes no current back', 'battery_lost': '* battery disconnected from the branch', 'clamp_dead': 'the braking resistor does not switch on', 'clamp_stuck': 'it is on all the time', 'switch_stuck': 'the branch switch never opens', 'sag': '* battery voltage falls to value V', 'short': 'value ohm across the branch'},
    'neighbour': {'power': '* the other drives on the branch take value W; negative: they brake'},
    'brake': {'no_grip': 'no friction', 'weak': 'friction times value', 'minus_stuck_on': 'the switch between coil and ground stays on: the current dies slowly, so it grips late', 'plus_stuck_on': 'the switch between 24 V and coil stays on: 24 V instead of 8 V while open', 'does_not_open': 'it grips all the time', 'coil_open': 'coil wire broken: it closes by itself'},
    'angle': {'freeze': 'joint angle reading stands still', 'dead': 'no more readings', 'offset': 'reading off by value, rad', 'noise': '* noise, rad rms'},
    'force': {'freeze': 'joint force reading stands still', 'dead': 'no more readings', 'offset': 'reading off by value, N.m'},
    'board': {'processor_dead': 'the watcher program is dead, timer chips live', 'processor_frozen': 'it stopped, its pins stay as they were', 'processor_confused': 'it runs and decides nothing', 'power_lost': 'the board has no power', 'limits_huge': 'its stored limits are far too large', 'lines_stuck': '* every wire of the stop board stays as it is'}}


@dataclass(frozen=True)
class Spread:                      # how a value differs from machine to machine
    lo: float; hi: float; either: bool = False; whole: bool = False      # either: random sign. whole: a whole number lo..hi


@dataclass(frozen=True)
class Case:
    name: str; group: str; faults: tuple; source: str = 'new here'; ask_stop: float = math.nan; at: float = math.nan; before: bool = False      # at: a fixed moment instead of a drawn one. ask_stop: a planned stop is ordered this long after the fault, negative: before it. For broken stop parts, which matter only then. before: a joint angle sensor that slipped while the power was off, so the arm really stands where the slipped sensor says the job begins
    @property
    def layers(self): return len(self.faults)


def F(part, kind, value=0., spread=None, until=math.inf): return Fault('', 0., part, kind, value=value, until=until), spread


ASK = .05; MID = .015; CH = Spread(0, 2, whole=True); HALF = Spread(.02, math.pi / PP, either=True)
FROZEN, IGNORES, STRONG, WEAK = F('drive', 'hang'), F('drive', 'stage_ignores_off'), F('drive', 'wrong_volts', 1., Spread(.5, 1., either=True)), F('drive', 'wrong_volts', .15, Spread(.05, .3, either=True))
NO_GRIP, WATCHER, J_FROZEN = F('brake', 'no_grip'), F('board', 'processor_dead'), F('angle', 'freeze'); REFUSES, CLAMP, NEAR = F('supply', 'battery_refuses'), F('supply', 'clamp_dead'), F('neighbour', 'power', -600., Spread(-900., -300.), until=.15)
_ = [
    Case('motor angle sensor frozen', 'motor angle', (F('drive', 'enc_freeze'),), 'studies/watcher, guard, guardpack'),
    Case('motor angle sensor slipped', 'motor angle', (F('drive', 'enc_jump', math.pi / 2 / PP, HALF),), 'studies/guardpack: up to half a magnet pair'),
    Case('motor angle sensor wrong by one magnet pair', 'motor angle', (F('drive', 'enc_jump', TURN / PP, Spread(TURN / PP, TURN / PP, either=True)),)),
    Case('motor angle sensor noisy', 'motor angle', (F('drive', 'enc_noise', .01, Spread(.003, .02)),)),
    Case('one current sensor dead', 'current', (F('drive', 'phase_sensor_dead', 0., CH),), 'studies/guard, guardpack, currentcheck'),
    Case('one current sensor stuck', 'current', (F('drive', 'current_stuck', 0., CH),), 'studies/guardpack, currentcheck'),
    Case('one current sensor stuck near its end', 'current', (F('drive', 'reads', 4000., Spread(3500., 4095., whole=True)),), 'studies/currentcheck: stuck at the top'),
    Case('current sensors read too little', 'current', (F('drive', 'current_scaled', .5, Spread(.3, .7)),), 'studies/guardpack, currentcheck'),
    Case('one current sensor drifts', 'current', (F('drive', 'current_drift', 50., Spread(20., 100., either=True)),), 'studies/guardpack has fixed offsets of 3 to 12 A'),
    Case('weak wrong voltage', 'voltage', (WEAK,), 'studies/weakout'),
    Case('strong wrong voltage', 'voltage', (STRONG,), 'studies/faultwire/live.py, weakout'),
    Case('wrong share of the voltage asked for', 'voltage', (F('drive', 'volts_share', .4, Spread(.1, .7)),)),
    Case('wrong voltage that the program believes', 'voltage', (F('drive', 'volts_believed', .2, Spread(.05, .5, either=True)),), 'studies/weakout'),
    Case('drive program frozen', 'program', (FROZEN,), 'studies/watcher, watchdog, faultwire'),
    Case('program frozen at full voltage', 'program', (F('drive', 'hang_full', 1., Spread(1., 1., either=True)),), 'studies/faults, watcher'),
    Case('drive clock stopped', 'program', (F('drive', 'clock_stop'),), 'studies/watchdog'),
    Case('drive crashes in motion', 'program', (F('drive', 'crash'),), 'studies/recover'),
    Case('drive dead at start', 'program', (F('drive', 'crash'),), at=.01),
    Case('drive main loop stuck', 'program', (F('drive', 'main_stuck'),), 'studies/faultwire/live.py'), Case('current limit lost and wild orders', 'program', (F('drive', 'limit_lost', 40., Spread(20., 60., either=True)),), 'studies/currentcheck: limit in memory 100 times higher'),
    Case('robot computer silent', 'messages', (F('host', 'silent'),), 'studies/faults, guard'),
    Case('orders lost', 'messages', (F('bus', 'lost', .3, Spread(.1, .5)),)),
    Case('orders late', 'messages', (F('bus', 'late', .02, Spread(.005, .05)),)),
    Case('one order repeated for ever', 'messages', (F('bus', 'repeat'),)),
    Case('wrong orders, heard by all', 'messages', (F('bus', 'wrong', .2, Spread(.05, .3, either=True)),)),
    Case('orders drift away', 'messages', (F('bus', 'drift', .5, Spread(.2, 1., either=True)),), 'found by a reviewer: every rule compares the joint with its order'),
    Case('drive is one motor turn off', 'messages', (F('drive', 'order_misread', TURN, Spread(TURN, TURN, either=True)),), 'studies/recover: wrong turn count after a restart'),
    Case('drive answers nothing', 'messages', (F('drive', 'mute'),), 'studies/guard: bus cable cut'),
    Case('drive repeats its last answer', 'messages', (F('drive', 'reply_stuck'),)),
    Case('drive supply wire cut', 'supply', (F('drive', 'lead_cut'),), 'studies/watcher, guard'),
    Case('battery lost', 'supply', (F('supply', 'battery_lost'),), 'studies/faults, regen'),
    Case('battery sags', 'supply', (F('supply', 'sag', 20., Spread(12., 28.)),)),
    Case('branch pulled down by a neighbour', 'supply', (F('neighbour', 'power', 6000., Spread(2000., 12000.)),)),
    Case('short circuit on the branch', 'supply', (F('supply', 'short', .1, Spread(.02, .5)),), 'topics/STOPBOARD.md'),
    Case('battery refuses while neighbours brake', 'supply', (REFUSES, NEAR), 'studies/package/supply.py, regen'),
    Case('clamp dead while neighbours brake', 'supply', (CLAMP, NEAR)), Case('clamp stuck on', 'supply', (F('supply', 'clamp_stuck'),)),
    Case('winding hot', 'machine', (F('drive', 'winding_hot', 150., Spread(120., 200.)),), 'studies/guardpack: resistance x1.5'),
    Case('gear slips', 'machine', (F('drive', 'gear_slip', 8., Spread(4., 14.)),)),
    Case('coupling broken', 'machine', (F('drive', 'gear_broken'),)),
    Case('brake does not grip', 'stop parts', (NO_GRIP,), 'topics/STOPBOARD.md', ASK), Case('brake minus switch stuck on', 'stop parts', (F('brake', 'minus_stuck_on'),), 'topics/STOPBOARD.md', ASK), Case('brake plus switch stuck on', 'stop parts', (F('brake', 'plus_stuck_on'),), 'topics/STOPBOARD.md', ASK), Case('brake weak', 'stop parts', (F('brake', 'weak', .3, Spread(.2, .5)),), 'topics/STOPBOARD.md', ASK),
    Case('health wire broken', 'stop parts', (F('drive', 'health_broken'),), 'studies/guard, faultwire', ASK), Case('health wire stuck healthy', 'stop parts', (F('drive', 'health_stuck'),), 'topics/FAULTWIRE.md', ASK),
    Case('stop wire broken', 'stop parts', (F('drive', 'stop_broken'),), 'topics/STOPBOARD.md', ASK), Case('stop wire stuck at run', 'stop parts', (F('drive', 'stop_stuck'),), 'topics/STOPBOARD.md', ASK),
    Case('reset lead broken', 'stop parts', (F('drive', 'reset_broken'),), 'topics/STOPBOARD.md', ASK), Case('watcher dead', 'stop parts', (WATCHER,), 'studies/watcher', ASK), Case('watcher program frozen', 'stop parts', (F('board', 'processor_frozen'),), 'topics/STOPBOARD.md', ASK), Case('watcher decides nothing', 'stop parts', (F('board', 'processor_confused'),), 'topics/STOPBOARD.md', ASK), Case('watcher limits far too large', 'stop parts', (F('board', 'limits_huge'),), 'topics/STOPBOARD.md', ASK),
    Case('stop board loses power', 'stop parts', (F('board', 'power_lost'),), 'topics/STOPBOARD.md', ASK), Case('branch switch stuck closed', 'stop parts', (F('supply', 'switch_stuck'),), 'topics/STOPBOARD.md', ASK), Case('stop board stuck at run', 'stop parts', (F('board', 'lines_stuck'),), 'topics/STOPBOARD.md', ASK),
    Case('output stage ignores off', 'stop parts', (IGNORES,), 'studies/currentcheck: driver ignores off', ASK),
    Case('brake closes by itself', 'brake in the way', (F('brake', 'coil_open'),), 'its coil wire breaks'), Case('brake never opened', 'brake in the way', (F('brake', 'does_not_open'),), at=0.),
    Case('joint angle sensor slipped by one motor turn while off', 'slipped while off', (F('angle', 'offset', TURN / 15, Spread(TURN / 15 - .05, TURN / 15 + .05, either=True)),), 'found by a reviewer. 15: the gear', at=0., before=True), Case('joint angle sensor slipped otherwise while off', 'slipped while off', (F('angle', 'offset', .2, Spread(.1, .3, either=True)),), at=0., before=True),
    Case('joint angle sensor frozen', 'joint sensors', (J_FROZEN,), 'studies/guard', ASK), Case('joint angle sensor dead', 'joint sensors', (F('angle', 'dead'),), 'topics/STOPBOARD.md', ASK), Case('joint angle sensor slipped', 'joint sensors', (F('angle', 'offset', .1, Spread(.03, .4, either=True)),), 'studies/guard: 0.1 rad', ASK),
    Case('joint angle sensor noisy', 'joint sensors', (F('angle', 'noise', .01, Spread(.003, .05)),), ask_stop=ASK), Case('joint force sensor frozen', 'joint sensors', (F('force', 'freeze'),), 'studies/forcesensor', ASK), Case('joint force sensor dead', 'joint sensors', (F('force', 'dead'),), 'studies/forcesensor', ASK),
    Case('frozen, health wire stuck healthy', 'pairs', (FROZEN, F('drive', 'health_stuck'))), Case('frozen, own watchdog dead', 'pairs', (FROZEN, F('drive', 'guard_dead')), 'as sold: studies/faultwire'), Case('frozen, output stage ignores off', 'pairs', (FROZEN, IGNORES)),
    Case('frozen, watcher dead', 'pairs', (FROZEN, WATCHER)), Case('strong wrong voltage, watcher decides nothing', 'pairs', (STRONG, F('board', 'processor_confused'))), Case('weak wrong voltage, watcher limits far too large', 'pairs', (WEAK, F('board', 'limits_huge'))), Case('frozen, stop board stuck at run', 'pairs', (FROZEN, F('board', 'lines_stuck'))), Case('frozen, brake does not grip', 'pairs', (FROZEN, NO_GRIP)), Case('frozen, brake minus switch stuck on', 'pairs', (FROZEN, F('brake', 'minus_stuck_on'))), Case('frozen, brake plus switch stuck on', 'pairs', (FROZEN, F('brake', 'plus_stuck_on'))), Case('frozen, joint angle sensor frozen', 'pairs', (FROZEN, J_FROZEN)),
    Case('frozen, own watchdog dead, reset lead broken', 'pairs', (FROZEN, F('drive', 'guard_dead'), F('drive', 'reset_broken')), 'three layers'),
    Case('strong wrong voltage, output stage ignores off', 'pairs', (STRONG, IGNORES)), Case('strong wrong voltage, reset lead broken', 'pairs', (STRONG, F('drive', 'reset_broken'))), Case('program frozen at full voltage, own watchdog dead, reset lead broken', 'pairs', (F('drive', 'hang_full', 1., Spread(1., 1., either=True)), F('drive', 'guard_dead'), F('drive', 'reset_broken')), 'three layers'), Case('strong wrong voltage, joint angle sensor frozen', 'pairs', (STRONG, J_FROZEN)),
    Case('weak wrong voltage, watcher dead', 'pairs', (WEAK, WATCHER)), Case('weak wrong voltage, joint angle sensor frozen', 'pairs', (WEAK, J_FROZEN)), Case('motor angle frozen, one current sensor dead', 'pairs', (F('drive', 'enc_freeze'), F('drive', 'phase_sensor_dead', 0., CH))),
    Case('motor angle slipped, joint angle sensor frozen', 'pairs', (F('drive', 'enc_jump', math.pi / 2 / PP, HALF), J_FROZEN)), Case('gear slips, joint angle sensor frozen', 'pairs', (F('drive', 'gear_slip', 8., Spread(4., 14.)), J_FROZEN)), Case('drive supply wire cut, brake weak', 'pairs', (F('drive', 'lead_cut'), F('brake', 'weak', .3, Spread(.2, .5)))),
    Case('neighbours brake, battery refuses, clamp dead', 'pairs', (NEAR, REFUSES, CLAMP), 'studies/package/supply.py dead clamp'),
    *(Case(f'{n}, during a planned stop', 'during a stop', f, 'new here: a stop is already going on when it breaks', -MID) for n, f in (('drive program frozen', (FROZEN,)), ('program frozen at full voltage', (F('drive', 'hang_full', 1., Spread(1., 1., either=True)),)), ('strong wrong voltage', (STRONG,)), ('motor angle sensor frozen', (F('drive', 'enc_freeze'),)), ('battery lost', (F('supply', 'battery_lost'),)), ('stop board loses power', (F('board', 'power_lost'),)), ('clamp dead while neighbours brake', (CLAMP, NEAR)))),
]
CASES = {c.name: c for c in _}
ALONE = ('gear slips', 'coupling broken', 'brake does not grip', 'frozen, stop board stuck at run', 'frozen, brake does not grip', 'gear slips, joint angle sensor frozen')      # nothing is left that could hold the arm, so no rule can stop it. Counted apart
LEVEL0 = ('motor angle sensor frozen', 'motor angle sensor slipped', 'one current sensor stuck near its end', 'weak wrong voltage', 'strong wrong voltage', 'drive program frozen', 'drive main loop stuck', 'current limit lost and wild orders', 'robot computer silent', 'battery refuses while neighbours brake', 'brake weak', 'health wire stuck healthy', 'drive program frozen, during a planned stop')      # what level 0 can plant and is slow enough to be worth choosing: each of its faults once, and one supply fault, two broken stop parts, one fault within a stop
FAULTS = {c.name: replace(c.faults[0][0], name=c.name, t=.75, note=c.source) for c in _ if c.layers == 1 and math.isnan(c.at) and not c.ask_stop < 0}      # single faults with a fixed moment, for run.py
