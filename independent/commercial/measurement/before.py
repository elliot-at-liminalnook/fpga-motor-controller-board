"""Work out the danger of a test BEFORE power goes on. OUR HAND CALCULATION, not a safety certificate. SPDX-License-Identifier: MIT

    bin/light python3 -B -m measurement.before supply_v=24 supply_a=0.5 drive_limit_a=2 r_ohm=0.047 kt_nm_a=0.0273 gear=9 arm_m=0.3 bus_c_f=0.0022 safe_v=30 motion_j=0.1 max_force_n=5

Every number is yours to supply. It ignores gear loss, wiring and magnetic saturation, all of which lower the real force.
"""
import math, sys

NEED = ('supply_v', 'supply_a', 'drive_limit_a', 'r_ohm', 'kt_nm_a', 'gear', 'arm_m', 'bus_c_f', 'safe_v', 'motion_j', 'max_force_n')


def danger(**k):
    miss = [x for x in NEED if x not in k]
    if miss: return dict(stop=['missing: ' + ', '.join(miss)])
    force = lambda i: i * k['kt_nm_a'] * k['gear'] / k['arm_m']
    from_supply = math.sqrt(k['supply_v'] * k['supply_a'] / (1.5 * k['r_ohm']))      # a stalled motor turns all the power into heat: P = 1.5 R I^2, peak phase current
    room = .5 * k['bus_c_f'] * (k['safe_v']**2 - k['supply_v']**2); stop = []
    if force(k['drive_limit_a']) > k['max_force_n']: stop.append(f"the drive's own limit of {k['drive_limit_a']:g} A allows {force(k['drive_limit_a']):.3g} N at the tip, above your {k['max_force_n']:g} N")
    if k['motion_j'] > room: stop.append(f"stopping returns up to {k['motion_j']:.3g} J, but the capacitor has room for only {room:.3g} J")
    if k['supply_v'] > 24: stop.append('the plan stops at 24 V')
    if k['safe_v'] > 30: stop.append('safe_v may not be above 30 V')
    return dict(stop=stop, supply_alone_allows_a=from_supply, supply_alone_allows_n=force(from_supply), drive_limit_n=force(k['drive_limit_a']), energy_room_j=room)


if __name__ == '__main__':
    r = danger(**{a: float(b) for a, _, b in (x.partition('=') for x in sys.argv[1:])})
    for k, v in r.items(): print(k, v)
    print('DO NOT START' if r['stop'] else 'Numbers are inside your limits. The written steps and the checks at the bench still apply')
    sys.exit(bool(r['stop']))
