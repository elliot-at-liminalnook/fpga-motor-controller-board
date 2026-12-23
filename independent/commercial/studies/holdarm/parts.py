"""Things that can hold an arm AFTER the gears, with their sources, and the hand sums for them. SPDX-License-Identifier: MIT

Every rating here is a maker's paper number with its page, or marked [est]. Nothing was bought or measured.
Torques are at the joint. A brake on a belt counts with the belt's ratio."""
import math
G, J, HAND = 17.28, .18, .4                                         # the example arm of joint/outside/data.py: N.m level, kg m2, m
SRC = {
    'mayr': 'ROBA-servostop catalogue P.898000.V06.EN: Classic p. 4 (torque, weight), Lean p. 6, switching times and friction work p. 10; torque +75 %, "very likely, not guaranteed". Read 2026-12-22',
    'kendrion': 'INTORQ BFK458 operating instructions BA 14.0168 06/2021, table 1 (torque) and table 10 p. 29 (times); weight from the maker\'s product page of BFK458-12. Read 2026-12-22',
    'ato': 'ato.com product pages of the power-off brakes ATO-POB-S080, -S110 and -S150, read 2026-12-22. The page gives "closing" and "disconnection" times and does not say which one is the grip: both are used',
    'khk': 'KHK catalogue 2025, other products, ratchets SRT and pawls SRT-C: tooth strength and weight. Read 2026-12-22', 'zoro': 'zoro.com listings of KHK SRT1-100 and SRT4-40, search result of 2026-12-22, page itself refused us',
    'ace': 'ACE miniature shock absorbers MC150 to MC600, capacity chart, issue 7.2014', 'belt': 'cord strength: Optibelt ALPHA FLEX 5M steel cord, 15 mm: 995 N allowed (search extract of the maker\'s sheet, 2026-12-22). Tooth strength not checked. Pulley 90 teeth 5M: 143.24 mm, GBP 27 (beltingonline.com), belt $41 (motion.com)',
    'spring': 'gas spring 15-6 V 160 60, 50 to 400 N, EUR 40.50, shop.lesjofors.com, read 2026-12-23. 13.8 N.m needs about 230 N on a 60 mm lever. The mass of 0.6 kg with bracket is [est]. Its lever does not follow cos q over the whole range: the +-10 % is [est]',
    'rev': 'joint/outside/data.py: REV kit $100, 0.581 kg, socket 250 N.m'}
STRONG = 1.75                                                      # a mayr brake may pull this much more than its number
CLAMP = (24.28 / 20., 31.85 / 20.)                                 # our 68 V coil clamp and the maker's +-20 % make size 80 grip in 24.3 to 31.9 ms instead of 20: studies/stopspec/circuits.json. The same factor is taken for the other sizes [est]


def brake(nm, t90_ms, ratio=1., kg=0., usd=None, j=0., spread=CLAMP, strong=STRONG, k=(4e4, 4e4), play=(0., 0.), drag=0.): return dict(kind='brake', k=k, play=play, drag=drag, nm=nm * ratio, grip_s=(1e-3 * t90_ms * spread[0], 1e-3 * t90_ms * spread[1]), strong=strong, j=j * ratio**2, kg=kg, usd=usd)


BELT = dict(k=(4800., 9600.)); GEAR = dict(k=(807., 2421.), play=(.002, .030), drag=.61)
WAYS = {
    'nothing after the gears': dict(kind='none', kg=0., usd=0.),
    # k: stiffness between holder and joint, N.m/rad, play in rad, drag: friction while open. Belt [calc]: Habasit 5M-S 15 mm, 1120 N at 0.4 % (search extract), 0.15 m free, 71.6 mm radius: 9,600; half to one [est]. Gear: the joint's own estimates
    # direct: on the output shaft
    'brake on the joint, mayr Classic 120': brake(30., 80., kg=2.66, j=182e-6),
    'brake on the joint, Kendrion BFK458-12': brake(32., 53., kg=3.5, spread=(1., 1.2), strong=1.3),          # its spread is [est]; its own table already uses a fast switch-off
    'brake on the joint, ATO 30 N.m': brake(30., 1., kg=1.8, usd=150., spread=(60., 140.), strong=1.3),         # spread of torque [est]
    # on a 5:1 toothed belt from the joint
    'brake on a 5:1 belt, mayr Lean 80': brake(5.5, 20., 5., .57 + .45, j=44.09e-6, **BELT),
    'brake on a 5:1 belt, mayr Lean 90': brake(7.9, 30., 5., .76 + .45, j=83.46e-6, **BELT),
    'brake on a 5:1 belt, ATO 8 N.m': brake(8., 1., 5., 1.2 + .45, 149. + 95., spread=(40., 80.), strong=1.3, **BELT),
    # a second gear of the motor's kind with its own small brake: a second path without a motor
    'second gear with its own brake': brake(4., 20., 15., .581 + .52, j=25.6e-6 + 1e-5, **GEAR),
    'second gear, ATO 3.2 N.m brake': brake(3.2, 1., 15., .581 + .51, 100. + 133., spread=(40., 60.), strong=1.3, j=3e-5 + 1e-5, **GEAR),          # rotor inertia [est]
    'ratchet and pawl, KHK SRT3-50': dict(kind='ratchet', teeth=50, nm=229., fall_s=(.010, .025), kg=2.54 + .23 + .3, usd=None),
    'spring takes 80 % of the load': dict(kind='spring', share=.8, kg=.6, usd=None, price='EUR 41 + fittings'),
    'counterweight takes 80 %': dict(kind='weight', share=.8, arm_m=.15),
    'end stops with dampers, ACE MC600': dict(kind='stop', below=.12, stroke=.25, usd=None, kg=.5)}
BELT_KG = .45                                                      # [est] two pulleys and belt, large one in aluminium


def falls(a, v, t): return v * t + .5 * a * t * t, v + a * t


def drop(nm, grip_s, seen_s, v0=0., extra=0., share=0., delay=.75):
    """Hand sum: how far the joint gets, in rad, when nothing holds it from t = 0 and the brake is ordered at seen_s. A brake is nothing for delay x grip_s (mayr: t11 15 of t90 20 ms) and full after that.
    Level arm, gravity constant, v0 downwards. extra: torque that still helps, for example a gear that slips at 8 N.m."""
    net = G * (1 - share) - extra; x, v = falls(net / J, v0, seen_s + delay * grip_s)
    late = (1 - delay) * grip_s; a2 = (net - .5 * nm) / J; y, v = falls(a2, v, late)          # the rise: half torque on average
    if nm <= net: return math.inf
    return x + y + .5 * v * v / ((nm - net) / J)


def sink(way): return max(way['play']) + 1.3 * G / min(way['k'])         # rad: how far the arm may sink onto a holder that is good: its play, and its give under the load with 1.3 to spare


def counterweight(share=.8, arm_m=.15): m = share * G / 9.81 / arm_m; return dict(kg=m, j=m * arm_m**2)


def stop_energy(q0, q1, v0=0.): return G * (math.sin(q0) - math.sin(q1)) + .5 * J * v0 * v0                        # J that a damper has to take when the arm falls from q0 to q1


def knock(v, k=3000., j=J): return v * math.sqrt(k * j)            # N.m when an arm turning at v is caught by something with stiffness k that does not slip: a pawl
