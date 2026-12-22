"""Paper design of one supervisor card per supply branch: cut, clamp, drop the brakes, and hold each drive in reset.

    bin/light python3 -B architecture/supervisor.py  (from independent/commercial)

Our calculation and OUR SIMULATION from datasheet limits. Nothing was built.
Each datasheet number carries document and page in FACTS. Writes supervisor.json.
"""
import csv, itertools, json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
TI = 'data/raw/architecture/'
FACTS = {  # name: (value, unit, document, page)
    'cut_command_s': (1e-6, 's', 'TI TPS4811-Q1 SLUSEE5E, INP low to gate pulled down, maximum at 47 nF', 10),
    'cut_enable_s': (5e-6, 's', 'TI TPS4811-Q1 SLUSEE5E, EN low to gate pulled down, maximum', 10),
    'cut_short_s': (1.6e-6, 's', 'TI TPS48111-Q1 SLUSEE5E, short-circuit propagation, maximum', 10),
    'driver_supply_A': (700e-6, 'A', 'TI TPS4811-Q1 SLUSEE5E, total quiescent current, maximum', 8),
    'comparator_s': (55e-9, 's', 'TI TLV3202, propagation delay over temperature, maximum', 5),
    'clamp_driver_s': (13e-9, 's', 'TI UCC27517, propagation delay, typical', 1),
    'switch_ohm': (4.9e-3, 'ohm', 'TI CSD19532Q5B, maximum on-resistance at 10 V, 25 C', 3),
    'diode_V': (1.0, 'V', 'TI CSD19532Q5B, body diode forward voltage at 17 A, maximum', 3),
    'gate_driver_dead_V': (5.4, 'V', 'TI DRV832x Rev D, VM undervoltage turns all six transistors off, minimum. Fitted on moteus c1. Kept as the slow case for every branch', 17),
    'other_driver_dead_V': (8.0, 'V', 'TI DRV8353, same function, minimum. Fitted on moteus x1 and r4.11 (studies/mincustom/nets.json)', 15),
    'one_shot_s': (1e-3, 's', 'TI SN74LVC1G123, 1 ms design example with 10 kilohm', 15),
    'cut_after_reset_s': (3e-3, 's', 'our simulation, studies/resetstop/motor.json: a supply cut must follow a reset by 3 ms or a stuck drive pushes the rail over 200 V', 0),
    'contactor_s': (10e-3, 's', 'Sensata GIGAVAC GV21, release time', 2),
    'regen_clamp_V': (2.5, 'V', 'ODrive Regen Clamp page, turns on when output exceeds input by up to', 0),
    'sto_s': (6.3e-3, 's', 'Novanta Everest XCR safe-torque-off page (drives.novantamotion.com/evs-xcr), reaction time, upper limit. This is the version priced. The NET version says 4.8 ms', 0),
    'reset_lead_s': (44e-6, 's', 'our simulation of an isolated lead on the drive reset pin, typical parts: studies/mincustom/spice.json. 90 us with slow parts. About 15 us with a bare switch, 61 us with worst data-sheet leakage, no guaranteed maximum: studies/resetstop/electrical.json', 0),
    'brake_hold_V': (8.0, 'V', 'mayr B.8981.EN, holding voltage of ROBA-servostop sizes 40 to 100', 15),
    'mayr_brake_s': (20e-3, 's', 'mayr ROBA-servostop size 70 and 80, 90% torque with DC-side switching, project brakes.csv', 0),
}
F = {k: v[0] for k, v in FACTS.items()}

# Branch and load, all project values unless marked.
FULL, FLOOR = 37.8, 26.1               # nine cells, charged and lowest hub voltage
CLAMP_ON, CLAMP_OFF = 42.0, 41.0       # our choice: 2 V under the 44 V limit of moteus-r4.11
R_CLAMP = 1.5                          # our choice
REGEN = 250.2                          # W returned by one heavy joint, docs/rev-e/COMMERCIAL.md
BANK = 8 * 150e-6                      # F per loaded drive in the project adapter. Drives' own capacitors come on top
REACTION = 5e-6                        # our allowance for divider filter, comparator, driver and transistor
HEAVY = dict(kt=.08, r=.039, gear=8, eff=.9, j=.2, speed=12., load=17.28)
ARM = dict(kt=.05, r=.10, gear=8, eff=.8, j=.05, speed=5., load=3.2, peak=30)       # revb/profiles.json
BRAKE = 4 * 8 * .9                     # N.m at the joint from one mayr size 80 motor brake, 4 N.m through 8:1 and 90% gears. PROTECTION.md assumes 37.8, the fault tree 30
LOWER = 6.25                           # rad/s, the lowering speed when the faults in studies/faults/limits.py arrive


def bus(c, seconds, v0=FULL, regen=0., load=0., clamp=True, dump=False, delay=REACTION, dt=1e-6):
    """Isolated bus capacitor after the branch opens. Constant power in or out, resistor switched with delay."""
    v = v0; on = dump; want = [(0., dump)]; peak = v0; heat = 0.; t = 0.; dead = None
    while t < seconds:
        ask = True if dump else (v >= CLAMP_ON if not want[-1][1] else v > CLAMP_OFF) and clamp
        if ask != want[-1][1]: want.append((t + delay, ask))
        for when, state in want:
            if when <= t: on = state
        i = (regen - load) / max(v, 1.) - (v / R_CLAMP if on else 0.)
        heat += (v * v / R_CLAMP if on else 0.) * dt
        v = max(0., v + i / c * dt); t += dt; peak = max(peak, v)
        if dead is None and v <= F['gate_driver_dead_V']: dead = t
    return dict(peak_V=peak, dead_s=dead, resistor_J=heat, end_V=v)


def lowering_W(speed, j=HEAVY):
    """Watts a joint returns while its drive lowers the rated load at a steady speed: load power less winding heat. Gear loss ignored."""
    iq = j['load'] / (j['kt'] * j['gear'])
    return j['load'] * speed - 1.5 * j['r'] * iq * iq


def lowering_speed(volts, j=HEAVY):
    """Slowest lowering that holds the rail at `volts` across the drain resistor."""
    return (volts ** 2 / R_CLAMP - lowering_W(0., j)) / j['load']


def fault(seconds, j=HEAVY, peak=60):
    """Speed and travel added from rest by full wrong torque with gravity helping."""
    a = (j['kt'] * peak * j['gear'] * j['eff'] + j['load']) / j['j']
    return a * seconds, .5 * a * seconds ** 2


def fall(seconds=0., j=HEAVY, brake_s=None, speed=0.):
    """Degrees moved before the brake holds: a fault of `seconds`, free fall until the brake lands, then braking.
    speed: how fast the joint was already lowering, rad/s."""
    t = F['mayr_brake_s'] if brake_s is None else brake_s; w, x = fault(seconds, j); x += speed * seconds; w += speed; g = j['load'] / j['j']
    x += w * t + .5 * g * t * t; w += g * t
    return math.degrees(x + w * w / (2 * (BRAKE - j['load']) / j['j']))


def rise(c, p, v0, v1): return .5 * c * (v1 ** 2 - v0 ** 2) / p          # constant power into a capacitor
def dump_time(c, volts=None): return R_CLAMP * c * math.log(FULL / (volts or F['gate_driver_dead_V']))
def drain_time(c, p): return .5 * c * (FULL ** 2 - F['gate_driver_dead_V'] ** 2) / p


def branch_current(iq, m, kt, r, gear, v=FLOOR, eff=.95):
    """Battery-side amperes of one joint: shaft power plus winding heat, over drive efficiency (our estimate)."""
    return (kt * iq * m * gear + 1.5 * r * iq * iq) / eff / v


# ---- fault tree ---------------------------------------------------------------------------
# Failures per billion hours. ESTIMATES, order of magnitude only. No maker data was read.
FIT = {
    'cut transistor shorted (any of 4)': (8, 40, 200), 'cut driver stuck on': (2, 10, 50),
    'latch or one-shot stuck at run': (2, 10, 50), 'supervisor program keeps permission wrongly': (20, 100, 1000),
    'output sensor reads plausibly wrong': (20, 100, 500), 'main contactor welded': (10, 100, 1000),
    'brake converter or switch stuck released': (5, 30, 150), 'brake worn or oily': (50, 300, 3000),
    'clamp fails open': (5, 30, 150),
}


def cuts(tree):
    """Minimal cut sets of a nested ('or'|'and', ...) tree."""
    if isinstance(tree, str): return {frozenset([tree])}
    kids = [cuts(t) for t in tree[1:]]
    sets = set().union(*kids) if tree[0] == 'or' else {frozenset().union(*c) for c in itertools.product(*kids)}
    return {s for s in sets if not any(o < s for o in sets)}


NOT_SEEN = ('or', 'supervisor program keeps permission wrongly', 'output sensor reads plausibly wrong')
BRANCH = ('or', 'cut transistor shorted (any of 4)', 'cut driver stuck on', 'latch or one-shot stuck at run')
TREES = {
    'torque stays after a bad drive, branch cut only': ('or', NOT_SEEN, BRANCH),
    'torque stays after a bad drive, main contactor as second cut': ('or', NOT_SEEN, ('and', BRANCH, 'main contactor welded')),
    'load falls when the branch is cut': ('or', 'brake worn or oily', 'brake converter or switch stuck released'),
    'rail passes the drive limit when the battery path opens': ('or', 'clamp fails open'),
}


def chance(tree, hours, level=1):
    """Chance that a cut set is already failed when needed: rate x exposure / 2, product inside a set, sum of sets."""
    total = 0.
    for s in cuts(tree):
        q = 1.
        for e in s: q *= FIT[e][level] * 1e-9 * hours / 2
        total += q
    return total


def false_trips(cards=7, hours=2000., fit=(150, 500, 3000)):
    """Whole-robot stops a year from card parts failing toward off. Estimated failures per billion hours per card."""
    return [cards * hours * f * 1e-9 for f in fit]


def tree_report(life=10000., shift=8., seen=.9):
    """Five years at 2,000 h. A start-up test opens the cut, fires the clamp and pulls each brake against the motor."""
    out = {}
    for k, t in TREES.items():
        row = dict(cut_sets=sorted([sorted(s) for s in cuts(t)], key=lambda s: (len(s), s)))
        for i, name in enumerate(('low', 'likely', 'high')):
            untested = chance(t, life, i); tested = seen * chance(t, shift, i) + (1 - seen) * untested
            row[name] = dict(never_tested=untested, tested_every_start=tested)
        out[k] = row
    return out


def report():
    branch = {'two heavy at 60 A': 2 * branch_current(60, 12, .08, .039, 8), 'four arms at 30 A': 4 * branch_current(30, 5, .05, .1, 8),
              'eight fingers at 5 A': 8 * branch_current(5, 2, .02, .35, 10)}
    top = max(branch.values()); banks = {'fingers and small': 470e-6, 'two loaded drives': 2 * BANK, 'four loaded drives': 4 * BANK}
    hold = 1.5 * HEAVY['r'] * 30 ** 2
    discharge = {k: dict(hand_s=dump_time(c), simulated=bus(c, 2.5 * dump_time(c), dump=True)) for k, c in banks.items()}
    slow = {'heavy joint stalled at 30 A': drain_time(2 * BANK, hold), 'finger stalled at 2 A': drain_time(470e-6, 1.5 * .35 * 4)}
    clampcase = bus(470e-6, 20e-3, regen=2 * REGEN)
    single = bus(470e-6, 20e-3, regen=2 * REGEN, clamp=False)
    worst = max(discharge[k]['hand_s'] for k in ('fingers and small', 'two loaded drives'))
    emf = HEAVY['kt'] * HEAVY['speed'] * HEAVY['gear'] * 2 / 3 * math.sqrt(3)      # peak line-to-line volts at 12 rad/s
    chain = {'permission lapses (one-shot)': F['one_shot_s'], 'cut opens': F['cut_command_s'], 'rail falls below the gate driver limit': worst}
    stop = sum(chain.values()); four = stop + discharge['four loaded drives']['hand_s'] - worst
    held = F['one_shot_s'] + F['reset_lead_s']                                       # dead supervisor, then reset on the drive
    lower = bus(2 * BANK, .1, regen=lowering_W(HEAVY['speed']), dump=True)
    bom = list(csv.DictReader((HERE / 'supervisor_bom.csv').read_text().splitlines()))
    cost = {k: sum(int(r['qty']) * float(r[k]) for r in bom) for k in ('low', 'likely', 'high')}
    standby = {'cut driver': FULL * F['driver_supply_A'], 'processor, logic, bus listener (estimate)': .25, 'comparators and dividers (estimate)': .02}
    conduction = {f'{a} A': a * a * (F['switch_ohm'] / 4 + .5e-3) for a in (10, 30, 60)}
    return dict(
        label='our calculation and our simulation from datasheet limits', facts={k: dict(value=v[0], unit=v[1], source=v[2], page=v[3] or None) for k, v in FACTS.items()},
        branch_A=branch, card_rating_A=60, cards_24_joints=dict(fingers=1, arms=2, heavy=4),
        clamp=dict(no_clamp_time_to_54V_s=rise(470e-6, REGEN, FULL, 54.), two_joints_no_clamp_time_to_44V_s=rise(470e-6, 2 * REGEN, FULL, 44.),
                   room_after_clamp_on_s=rise(470e-6, 2 * REGEN, CLAMP_ON, 44.), hand_peak_V=math.sqrt(CLAMP_ON ** 2 + 2 * 2 * REGEN * REACTION / 470e-6),
                   simulated=clampcase, simulated_without_clamp_peak_V=single['peak_V'], sink_W_at_42V=CLAMP_ON ** 2 / R_CLAMP, resistor_A=CLAMP_ON / R_CLAMP,
                   motion_energy_J_per_heavy_joint=.5 * HEAVY['j'] * HEAVY['speed'] ** 2),
        discharge=discharge, cut_without_discharge_s=slow,
        frozen_drive=dict(motor_line_voltage_at_full_speed_V=emf, chain_s=chain, torque_gone_s=stop, torque_gone_four_arm_branch_s=four, joint_speed_that_keeps_driver_alive_rad_s=HEAVY['speed'] * F['gate_driver_dead_V'] / emf, certified_drive_s=F['sto_s'], with_DRV8353_as_on_x1_and_r4_11_s={k: F['one_shot_s'] + F['cut_command_s'] + dump_time(c, F['other_driver_dead_V']) for k, c in (('two heavy', 2 * BANK), ('four arms', 4 * BANK))}, added_joint_speed_rad_s=fault(stop)[0],
                          brake_90pct_s=stop + F['mayr_brake_s'], arm_added_speed_rad_s=fault(four, ARM, ARM['peak'])[0], arm_added_travel_deg=math.degrees(fault(four, ARM, ARM['peak'])[1]),
                          travel_until_brake_holds_deg={'torque simply lost': fall(), 'reset lead after a dead supervisor': fall(held), 'certified drive input': fall(F['sto_s']), 'branch cut and drain': fall(stop)}),
        lowering=dict(watts_at_12_rad_s=lowering_W(HEAVY['speed']), hand_rail_V=math.sqrt(R_CLAMP * lowering_W(HEAVY['speed'])), simulated=lower, brake_hold_V=F['brake_hold_V'],
                      travel_until_brake_holds_from_6_25_rad_s_deg={'torque simply lost': fall(speed=LOWER), 'reset lead after a dead supervisor': fall(held, speed=LOWER), 'certified drive input': fall(F['sto_s'], speed=LOWER), 'branch cut': None},
                      speed_that_keeps_driver_alive_rad_s={'DRV832x, 5.4 V': lowering_speed(F['gate_driver_dead_V']), 'DRV8353 on x1 and r4.11, 8.0 V': lowering_speed(F['other_driver_dead_V'])}),
        cut_as_backup_to_reset=dict(torque_gone_s=stop + F['cut_after_reset_s'], added_joint_speed_rad_s=fault(stop + F['cut_after_reset_s'])[0], travel_until_brake_holds_deg=fall(stop + F['cut_after_reset_s'])),
        joint_stop=dict(time_s=F['reset_lead_s'], with_dead_supervisor_s=held, added_joint_speed_rad_s=fault(held)[0], needs_the_rail_to_fall=False),
        stuck_cut=dict(resistor_W_on_battery=FULL ** 2 / R_CLAMP, energy_J_until_contactor_opens=FULL ** 2 / R_CLAMP * (10e-3 + F['contactor_s'])),
        losses_W=dict(standby=standby, standby_total=sum(standby.values()), conduction=conduction, brake_coil_each=6.7),
        card_cost_USD=cost, card_cost_per_motor_24=cost['likely'] * 7 / 24, modules_only_per_branch_USD=dict(
            contactor=63.84, regen_clamp=89.0, teensy=31.5, relay_logic_and_wiring_estimate=60., total=63.84 + 89 + 31.5 + 60),
        per_joint_cards_24=dict(cards=17, extra_USD=(17 - 7) * cost['likely']), fault_tree=tree_report(), false_trips_per_robot_year_low_likely_high=false_trips(), failures_per_1e9_h_estimates=FIT)


def rounded(x):
    if isinstance(x, dict): return {str(k): rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rounded(v) for v in x]
    return float(f'{x:.4g}') if isinstance(x, float) else x


if __name__ == '__main__':
    d = rounded(report())
    (HERE / 'supervisor.json').write_text(json.dumps(d, indent=1) + '\n')
    d.pop('facts'); print(json.dumps(d, indent=1))
