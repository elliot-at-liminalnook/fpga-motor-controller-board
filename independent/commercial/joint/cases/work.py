"""The one list of healthy work. No drive is named. SPDX-License-Identifier: MIT

Everything here is a day's work for the joint: nothing is broken, so every stop is a false stop. Sizes are OUR CHOICE unless a source is given.
Moves start at 0.55 s because the drive's speed ceiling climbs slowly after power-up (SPEC.md). Pushes are torques at the joint: 0.4 m x force."""
import copy, math
from dataclasses import dataclass
from ..host import Job
from ..outside import data
T0 = .55
bump = lambda t0, dur, nm, n=24: [(t0 + k * dur / n, 0, nm * math.sin(math.pi * (k + .5) / n)) for k in range(n)] + [(t0 + dur, 0, 0.)]      # a push that comes and goes, in steps
hit = lambda t0, nm, rise=.004, stay=.1: [(t0 + k * rise / 4, 0, nm * (k + 1) / 4) for k in range(4)] + [(t0 + stay, 0, 0.)]                    # a contact that arrives fast
J = lambda name, q0, *moves, end, push=(): Job(name, [q0], [list(moves)], end, push=list(push))
JOBS = {'lower': J('lower', .5, (T0, .4, -.5), end=1.15), 'raise': J('raise', -.5, (T0, .4, .5), end=1.15), 'short': J('short', .1, (.12, .15, 0.), end=.3),      # 1 rad in 0.4 s: 4.7 rad/s at the peak
        'hold': J('hold', .3, end=.9), 'hold hanging': J('hold hanging', -1.4, end=.9), 'creep down': J('creep down', .2, (T0, .6, .1), end=1.25), 'fast down': J('fast down', .5, (T0, .3, -.5), end=1.05), 'fast up': J('fast up', -.5, (T0, .3, .5), end=1.05),
        'there and back': J('there and back', .3, (T0, .3, -.3), (.9, .3, .3), end=1.3), 'start and stop': J('start and stop', .3, (T0, .12, .2), (.72, .12, .1), (.89, .12, .2), (1.06, .12, .3), end=1.25),
        'hard work': J('hard work', -.5, (T0, .3, .5), end=1.05, push=bump(T0, .25, -10.)),                                   # fast up while something pushes back with 25 N. By hand 38 of the 60 A, friction left out
        'overload': J('overload', -.5, (T0, .25, .5), end=1., push=bump(T0, .2, -20.)),                                      # MORE THAN THE DRIVE CAN DO, see OVER
        'person pushes down': J('person pushes down', .2, end=1.15, push=bump(.6, .3, -20.)), 'person lifts': J('person lifts', .2, end=1.15, push=bump(.6, .3, 20.)), 'lower onto a table': J('lower onto a table', .4, (T0, .4, 0.), end=1.15, push=hit(.85, 12.)), 'knock while lifting': J('knock while lifting', -.4, (T0, .4, .4), end=1.15, push=hit(.72, -15., stay=.03))}
OVER = ('overload',)                                               # was 'full effort' in the healthy list until the first joined run: the current sat at its 60 A limit and the hand fell 42 to 64 mm behind its plan on all 6 machines looked at, with the board's motion limits wide open. A stop there is right, so it is played and shown, but not counted as a false stop
WORK = [n for n in JOBS if n != 'short' and n not in OVER]          # what faults and false stops are drawn over


def _heat(m, c, fric):
    """Winding at c degrees, the drive's own errors of set-up kept (outside/data.py hot). fric: friction times this, ESTIMATE of cold or warm grease."""
    j = m['joint']; o, w = j['config'], j['motor']; data.hot(j, c, (1 + o['r_err']) * (w['r_ohm'] + data.PATH) / data.R_SET - 1, (1 + o['kt_err']) * w['kt_nm_a'] / data.KT25 - 1); j['gear']['fric_fixed_nm'] *= fric; j['gear']['fric_load'] *= fric


def _volts(m, v): m['supply']['volts'] = v; m['joint']['bus_supply']['v'] = v
LOW = 28.8                                                         # nine cells at 3.2 V. ESTIMATE of nearly empty
FULL = 37.8; COLD, HOT = -10., 110.                                # nine full cells (outside/data.py battery); C, 110 is the ceiling of topics/LEGRATIO.md
STATES = {'as built': lambda m: None, 'cold, battery full': lambda m: (_heat(m, COLD, 1.6), _volts(m, FULL)), 'hot': lambda m: _heat(m, HOT, .8), 'battery low': lambda m: _volts(m, LOW), 'hot, battery low': lambda m: (_heat(m, HOT, .8), _volts(m, LOW)), 'neighbours brake': lambda m: None, 'neighbours work': lambda m: None}
NEAR = {'neighbours brake': lambda t: -500. if .6 <= t % .3 + .6 < .7 else 100., 'neighbours work': lambda t: 900. if t % .2 < .08 else 50.}      # W on the branch, over and over


def state(m, name): m = copy.deepcopy(m); STATES[name](m); return m


@dataclass(frozen=True)
class Shift:
    """One healthy run: which job in which state."""
    job: str; state: str


def shifts(i):
    """What machine i does: every job once, each in another state. Seven machines cover every pair."""
    s = list(STATES); return [Shift(j, s[(i + k) % len(s)]) for k, j in enumerate(WORK)]
