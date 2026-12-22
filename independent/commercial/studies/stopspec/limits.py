"""One table of every limit and time on the stop board, and the order they must come in. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.stopspec.limits      (from independent/commercial, after circuits. Writes limits.json)

Every other file here reads limits.json. Nothing else may hold its own copy of a number. `ORDER` is what must stay true when one is changed.
kinds: vendor code executed, our simulation, documented by vendor, estimate, choice.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = json.loads((HERE / 'circuits.json').read_text()); B, D = C['brake'], C['delays']
big, slow, small = B['size 80, SMCJ58A clamp'], B['size 80, diode only'], B['size 50, SMCJ58A clamp']


def row(value, unit, what, source, kind, low=None, high=None): return dict(value=value, low=value if low is None else low, high=value if high is None else high, unit=unit, what=what, source=source, kind=kind)


LIMITS = {
 # volts on a supply branch, nine cells
 'battery_full_V': row(37.8, 'V', 'nine full cells', 'PACKAGE', 'choice'),
 'clamp_on_V': row(40.8, 'V', 'braking resistor switches on. Off again 1 V lower', 'studies/package/supply.py CLAMP_ON', 'choice', 40.4, 41.2),
 'clamp_peak_V': row(42.3, 'V', 'highest branch voltage with the 1.0 ohm clamp, every drive braking at its limit', 'studies/package/supply.json rows 9', 'our simulation'),
 'diode_conducts_V': row(44.4, 'V', 'lowest SMCJ40A at a drive starts to conduct, 25 C', 'Vishay SMCJ p. 2', 'documented by vendor', 44.4, 49.1),
 'drive_burns_V': row(44.8, 'V', 'drive starts to burn energy in the motor: 3 V under its setting', 'moteus fw/bldc_servo_structs.h:518-526', 'choice'),
 'drive_max_voltage_V': row(47.8, 'V', 'servo.max_voltage on x1 and n1: battery + 10 V, as GUARD ran it. PACKAGE now says the same', 'GUARD, ENGINE voltage list', 'choice'),
 'drive_check_V': row(45.8, 'V', "guard check inside the drive: full battery + 8 V", 'GUARD', 'choice'),
 'supply_gap_V': row(2.5, 'V', 'drive reports this much more than the board measures, for 5 ms: its supply wire is cut', 'this study, not simulated on a joint', 'choice'),
 'dead_clamp_peak_V': row(52.9, 'V', 'highest with a dead clamp, warm diodes', 'studies/package/supply.json rows 9', 'our simulation', 50.1, 52.9),
 'drive_limit_V': row(54., 'V', 'x1 and n1. The c1 has 51 V: feed it from its own 24 V', 'moteus docs/reference/hardware.md', 'documented by vendor'),
 # health and stop wires
 'health_gap_ms': row(.103, 'ms', 'longest quiet spell of a healthy drive', 'FAULTWIRE', 'vendor code executed'),
 'health_lapse_ms': row(.23, 'ms', 'pulses missing this long: brakes close. 200 kohm, 1 nF, factor 1.15 read by eye from SN74LVC1G123 fig. 8-5, 25% allowed', 'this study', 'estimate', .17, .29),
 'ask_drive_ms': row(3., 'ms', 'then reset, unless the drive has answered that it is well', 'GUARD', 'choice'),
 'stop_wire_ms': row(.14, 'ms', 'stop wire opened to transistors off, x1, at most', 'FAULTWIRE', 'vendor code executed'),
 'notice_wrong_ms': row(12., 'ms', 'watcher finds a drive that pushes wrongly', 'GUARD', 'our simulation', 3.5, 12.),
 'bus_quiet_ms': row(8., 'ms', 'no answer on the bus, pulses present: pause', 'PROTECTION', 'our simulation'),
 'host_quiet_ms': row(100., 'ms', 'no word from the robot computer: pause', 'GUARD', 'our simulation'),
 # brake current and clamp, as the processor reads them
 'brake_hot_A': row(1.45, 'A', 'brake current above this while holding: plus side stuck at 24 V. Healthy is 0.84 A, stuck is 2.5 A. Not checked in the first 0.6 s after opening', 'mayr B.8981.EN p. 15: 8 V and 24 V into 9.55 ohm', 'choice'),
 'brake_short_A': row(5., 'A', 'above this only the battery can feed it: cut the branch', '37.8 V into 9.55 ohm is 4.0 A', 'choice'),
 'clamp_extra_A': row(20., 'A', 'branch current above what the drives report. The clamp draws 37.8 A', 'this study, spread of the reports not studied', 'choice'),
 'clamp_time_ms': row(20., 'ms', 'that long: the clamp is stuck on. By hand it has burned 29 J, against the 50 to 72 J it is rated for', 'this study', 'choice'),
 # reset lead
 'reset_acts_ms': row(C['reset']['typical']['second_transistor']['sim_us'] / 1e3, 'ms', 'order to reset accepted by the drive', 'circuits.json', 'our simulation', high=C['reset']['slow parts']['default_on_path']['sim_us'] / 1e3),
 'reset_ratio_low': row(.83, '', 'lowest healthy share of the 3.3 V on the reset lead', 'circuits.json, 3% taken off', 'choice'),
 'reset_ratio_high': row(.955, '', 'highest healthy share', 'circuits.json, 3% added', 'choice'),
 'ground_shift_V': row(C['reset']['typical']['largest_ground_shift']['sim_V'], 'V', "board ground this far above the drive's: reset no longer sure", 'circuits.json', 'our simulation'),
 # order of a stop when the board's processor is dead
 'alive_lapse_ms': row(3., 'ms', 'processor silent: run drops, brakes close', 'this study', 'choice', 2.25, 3.75),
 'brake_grip_ms': row(big['grips_ms'][1], 'ms', 'mayr size 80, order to 90% torque, slow end', 'circuits.json from mayr B.8981.EN p. 15, 18', 'our simulation', big['grips_ms'][0], big['grips_ms'][1]),
 'brake_grip_slow_ms': row(slow['grips_ms'][1], 'ms', 'same, when only the plus-side switch opens', 'circuits.json', 'our simulation', slow['grips_ms'][0], slow['grips_ms'][1]),
 'brake_to_reset_ms': row(45., 'ms', 'then every drive is reset', 'circuits.json', 'our simulation', D['shortest']['first_ms'], D['longest']['first_ms']),
 'reset_to_cut_ms': row(4., 'ms', 'then the branch switch opens. Never under 3 ms', 'circuits.json, RESETSTOP', 'our simulation', min(x['gap_ms'] for x in D.values()), max(x['gap_ms'] for x in D.values())),
 'contactor_ms': row(12., 'ms', 'main contactor lets go', 'SHORT, Sensata GV24 p. 2', 'documented by vendor'),
 # release
 'brake_open_ms': row(140., 'ms', '24 V on the coil, then a third of it. One brake at a time', 'mayr B.8981.EN p. 18', 'documented by vendor'),
 'brake_settle_ms': row(600., 'ms', 'no motion until the coil current has fallen to its holding level', 'hand calculation in the test', 'estimate'),
 'precharge_ms': row(110., 'ms', '15 ohm into 2.4 mF, to 95%', 'MINCUSTOM', 'our simulation'),
}
ORDER = [  # (this one at its high end, must stay below this one at its low end, why)
 ('battery_full_V', 'clamp_on_V', 'the clamp must not burn the battery'), ('clamp_on_V', 'clamp_peak_V', ''), ('clamp_peak_V', 'diode_conducts_V', 'the clamp works before the diodes'),
 ('clamp_peak_V', 'drive_burns_V', ''), ('clamp_peak_V', 'drive_check_V', 'braking must not trip healthy drives'), ('drive_max_voltage_V', 'drive_limit_V', ''), ('dead_clamp_peak_V', 'drive_limit_V', 'a dead clamp must not kill a drive'),
 ('health_gap_ms', 'health_lapse_ms', 'a healthy drive must not lapse'), ('health_lapse_ms', 'ask_drive_ms', ''), ('ask_drive_ms', 'bus_quiet_ms', ''),
 ('brake_grip_ms', 'brake_to_reset_ms', 'the drive holds until the brake grips'), ('reset_acts_ms', 'reset_to_cut_ms', 'reset first, supply second'), ('brake_open_ms', 'brake_settle_ms', '')]
CURRENTS = json.loads((HERE.parent / 'short/branch.json').read_text())['branches']


def broken_orders(limits=None):
    x = limits or LIMITS; gap = x['drive_max_voltage_V']['value'] - x['drive_check_V']['value']
    return ([] if gap >= 1.99 else ['drive_max_voltage_V 2 V above drive_check_V: burning would hide a cut supply wire']) + [f'{a} < {b}: {why}' for a, b, why in ORDER if not x[a]['high'] < x[b]['low']] + ([] if x['reset_to_cut_ms']['low'] >= 3 else ['reset_to_cut_ms at least 3 ms (RESETSTOP)'])


if __name__ == '__main__':
    d = dict(label='choices and copied results, each with its source', limits=LIMITS, branch={k: {n: v[n] for n in ('joints', 'peak_A_all_joints', 'sense_ohm', 'switch_trips_A', 'fuse')} for k, v in CURRENTS.items()}, conflicts=broken_orders())
    (HERE / 'limits.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps({k: (v['low'], v['value'], v['high']) for k, v in LIMITS.items()}, indent=0)); print('conflicts:', d['conflicts']); sys.exit(bool(d['conflicts']))
