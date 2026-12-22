"""The winding check by hand: when can it see a fault at all? SPDX-License-Identifier: MIT

The check adds up what the winding should need (resistance x 1.2 x current, inductance, magnets x speed) and compares it with the volts applied. With I amps, w electrical
rad/s, psi the magnet strength and R the set-up resistance, steady, no torque lost, the unexplained volts are
    a slipped angle d      psi w 2 sin(d/2) turned against .2 R I (the check assumes a warm winding)
    resistance x k         (k - 1.2) R I
    magnets left at m      (1 - m) psi w, and .2 R I the same way
and the room is   new: 1.5 V + .1 psi w + .3 R I      old: 150 psi + .3 R I
"""
import math
MOTOR = {'M8325s': (.024, .083 / 1.5 / 20, 20, 15), 'be8108': (.091, .06148 / 1.5 / 21, 21, 15)}      # R, psi, pole pairs, gear
def room(m, i, w, old=False): R, p, *_ = MOTOR[m]; return .3 * R * i + (150 * p if old else 1.5 + .1 * p * abs(w))
def slip_speed(m, d, i, old=False):
    """Slowest joint speed, rad/s, at which a slip of d is always outside the room, leaving out .2 R I. None: at no speed."""
    R, p, pp, N = MOTOR[m]; g = 2 * math.sin(d / 2) - (0 if old else .1); return None if g <= 0 else ((150 * p if old else 1.5) + .3 * R * i) / p / g / pp / N
def resistance_factor(m, i, old=False): R, p, *_ = MOTOR[m]; return 1.5 + (150 * p if old else 1.5) / (R * i)      # at standstill
def magnet_speed(m, left, i, old=False): R, p, pp, N = MOTOR[m]; g = 1 - left - (0 if old else .1); return None if g <= 0 else ((150 * p if old else 1.5) + .5 * R * i) / p / g / pp / N      # .3 room and .2 the wrong way


if __name__ == '__main__':
    for m, i in (('M8325s', 14), ('M8325s', 40), ('be8108', 8)):
        f = lambda x: 'never' if x is None else f'{x:.1f}'
        for old in (False, True): print(m, i, 'A', 'old' if old else 'new', 'slip', {d: f(slip_speed(m, d, i, old)) for d in (.2, .4, .8, 1.57, 3.14)}, 'R x', f(resistance_factor(m, i, old)), 'magnets', {x: f(magnet_speed(m, x, i, old)) for x in (.9, .75, .5)})
