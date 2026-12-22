#!/usr/bin/env python3
"""What the motor, the supply and the joint do when all six transistors go off. SPDX-License-Identifier: MIT

    RTIMEOUT=280 bin/light python3 -B -m studies.resetstop.motor     (from independent/commercial, about 2 min, writes motor.json)

OUR SIMULATION on the shared bench. The controller is moteus code executed on a simulated motor (c1 finger, n1 arm, x1 heavy).
Joints, brakes and friction are studies/faults/joints.py and limits.py. Every number is the worst of the electrical angles tried.
"""
import json, math
from pathlib import Path
from bench import bm
from studies.faults import joints as jt, limits
HERE = Path(__file__).resolve().parent
OFF = 15e-6                       # electrical.json, typical chain
# Ceramic capacitors on the board's own supply (nets.json) and the share left at working voltage. 40% is an ESTIMATE, as in REGEN.md.
CAP = {'finger': 12 * 4.7e-6, 'arm': 40 * 4.7e-6, 'heavy': 36 * 4.7e-6}; KEEP = .4
ANGLES = 12


def electrical(joint, sign, cut=None, speed=1., frozen=None, keep=KEEP):
    """Shaft held at top joint speed (or still), current at its limit in either direction, transistors off at one of 12 angles.
    cut: the supply leaves this long after the stop request. frozen: the drive sticks at full voltage this long before the stop."""
    J = jt.JOINTS[joint]; so, _ = jt.adapter(J, 'moteus stock'); w = speed * J['speed'] * J['gear']; turn = 2 * math.pi / J['pp'] / w if w else .012; t = .16; rows = []; c_f = CAP[joint] * keep if cut is not None else J['c_f']
    # Trace rows and window samples are averages over one control period (33 to 67 us), so a row that contains the cut reads low. The current
    # before the cut therefore comes from a window that ends at the cut; peak current and supply voltage are the solver's own maxima.
    for k in range(ANGLES):
        ts = t + k * turn / ANGLES
        more = bm.merge(J['over'], {'config': {'i_max_a': J['i_max']}, 'bus': {'v': J['vbus'], 'r_ohm': J['r_src'], 'c_f': J['c_f'], 'local_c_f': c_f}, 'options': {'servo.fet_junction_hot_start': 0},
                                    'windows': [{'t0': ts - 1e-3, 't1': ts}, {'t0': ts + 5e-4, 't1': ts + .004}],
                                    'faults': [{'t': ts, 'type': 'ext_off', 'delay_s': OFF}] + ([{'t': ts, 'type': 'supply_cut', 'delay_s': cut}] if cut is not None else []) + ([{'t': ts - frozen, 'type': 'hang_full', 'value': sign}] if frozen else [])})
        if not w: more = bm.merge(more, {'motor': {'theta0_rad': 2 * math.pi * k / ANGLES / J['pp']}})
        r = bm.run(bm.case(so, J['motor'], speed=w, iq=sign * J['i_max'], duration=ts + .004, more=more))
        if r.err: raise RuntimeError(r.err)
        b, a = r['windows']; i = math.hypot(b['iq'], b['id'])
        if not frozen and i < .85 * J['i_max']: raise RuntimeError(f'{joint}: only {i:.1f} A before the cut, wanted {J["i_max"]}')
        late = r['gates_off_t'] - ts        # the bench acts on its own switching steps, so this is OFF or up to one half-period later
        if not OFF - 1e-7 <= late <= OFF + 34e-6: raise RuntimeError(f'{joint}: gates went off {1e6 * late:.1f} us after the request')
        rows.append(dict(before_cut_a=i, gates_off_us=1e6 * late, peak_a=r['i_peak_a'], left_after_500us_a=max(abs(a['iq_min']), abs(a['iq_max'])), bus_v=r['vbus_max']))
    return {k: max(x[k] for x in rows) for k in rows[0]}


def decay(joint, i):
    """Hand calculation: time for a stuck drive's current to die into a battery that is still connected."""
    J = jt.JOINTS[joint]; return J['l'] * i / (2 / 3 * J['vbus'])


def hand(joint, sign, i):
    """Winding energy 3/4 L I^2 all goes to the board's capacitors; the turning motor adds its power while current decays."""
    J = jt.JOINTS[joint]; e = .75 * J['l'] * i**2; c = CAP[joint] * KEEP; t = J['l'] * i / (2 / 3 * J['vbus']); push = J['kt'] * i * J['speed'] * J['gear'] * t / 2
    line = math.sqrt(3) * J['kt'] / 1.5
    return dict(winding_mj=1e3 * e, decay_s=t, bus_alone_v=math.sqrt(J['vbus']**2 + 2 * max(0., e - sign * push) / c), line_emf_at_top_speed_v=line * J['speed'] * J['gear'],
                output_speed_where_diodes_brake=J['vbus'] / line / J['gear'], top_speed=J['speed'])


def travel(joint):
    """Joint at top speed and already going the bad way when the transistors go off. Closed form, constant torques."""
    J = jt.JOINTS[joint]; v = J['speed']; f = J['fric'][0]; out = {}
    if not J['load']:
        d = f / J['jt']; return {'no brake': dict(deg=math.degrees(v * v / 2 / d), s=v / d, note='friction only, no wall'), 'free travel in 15 us, deg': math.degrees(v * 15e-6)}
    for name, tb in (('no brake', None), ('brake after 10 ms', .01), ('brake after 20 ms', .02), ('brake after 50 ms', .05)):
        if tb is None: up = v * v / 2 / ((J['load'] + f) / J['jt']); out[name] = dict(up_deg=math.degrees(up), down_deg=None, note='downward it never stops'); continue
        x, top = limits.fall(J, limits.BRAKE[joint], tb, v); out[name] = dict(down_deg=math.degrees(x), top_speed=top)
    x, top = limits.fall(J, limits.BRAKE[joint], .02); out['from rest, brake after 20 ms'] = dict(down_deg=math.degrees(x), top_speed=top)
    # Same torque for both, gravity helping. The first report set 15 us with gravity beside 15 ms without it.
    for n, t in (('15 us', 15e-6), ('61 us', 61e-6), ('15 ms', 15e-3)): out[f'speed gained in {n} at the current limit, gravity helping, rad/s'] = (J['kt'] * J['i_max'] * J['gear'] + J['load']) / J['jt'] * t
    return out


def runaway(joint, detect, full=False, dt=1e-6):
    """From rest, a drive that keeps pushing one way until it is noticed: at the current limit, or at full voltage that turns with the rotor
    (a live controller gone wrong; a frozen output cannot do this, bench/README.md). Then it coasts. No friction while pushing, so an upper bound."""
    J = jt.JOINTS[joint]; v = x = i = 0.; top = .95 * J['vbus'] / math.sqrt(3)
    if not full: a = J['kt'] * J['i_max'] * J['gear'] / J['jt']; v, x = a * detect, a * detect**2 / 2
    else:
        d = 0.                         # current along the magnet grows with speed and eats voltage, so it cannot be left out
        for _ in range(round(detect / dt)):
            w = v * J['gear']; we = J['pp'] * w; d, i = d + dt * (we * J['l'] * i - J['r'] * d) / J['l'], i + dt * (top - J['r'] * i - we * J['l'] * d - J['kt'] / 1.5 * w) / J['l']
            v += dt * J['kt'] * i * J['gear'] / J['jt']; x += v * dt
    out = dict(speed_rad_s=v, moved_before_cut_deg=math.degrees(x), energy_j=J['jt'] * v * v / 2, tip_m_s=v * J['arm_m'])
    if not J['load']: out['coast_if_nothing_in_the_way_deg'] = math.degrees(v * v / 2 / (J['fric'][0] / J['jt']))
    return out


def runaway_bench(joint, detect):
    """The same current-limited case on the shared bench: moteus code in current mode, free rotor, gear play, spring and friction."""
    J = jt.JOINTS[joint]; so, _ = jt.adapter(J, 'moteus stock'); t = .02
    mech = bm.joint('planetary', J['j'], load_nm=0., rotor_j=J['rotor_j'], ratio=J['gear'], fric_fixed_nm=J['fric'][0], fric_load=0., k_nm_rad=J['k'], backlash_rad=J['lash']); mech['mech']['rotor_j'] = J['rotor_j']
    f = bm.merge(bm.merge(J['over'], mech), {'bus': {'v': J['vbus'], 'c_f': J['c_f'], 'r_ohm': J['r_src']}, 'config': {'i_max_a': J['i_max'], 'watchdog_s': 1.}, 'options': {'servo.fet_junction_hot_start': 0},
        'commands': [{'t': 0, 'mode': 'current', 'iq_a': 0.}, {'t': t, 'mode': 'current', 'iq_a': J['i_max']}], 'faults': [{'t': t + detect, 'type': 'ext_off', 'delay_s': OFF}]})
    r = bm.run(bm.case(so, J['motor'], free=True, duration=t + detect + .001, more=f))
    if r.err: raise RuntimeError(r.err)
    return dict(speed_rad_s=r['speed_max_out'], moved_before_cut_deg=math.degrees(r['theta_out_end'] - r['faults'][0]['travel_out_rad']))


def crossover(joint, limit):
    """Share of the marked capacitance at which a normal-current stop with the supply cut at the same moment just reaches the maker's limit."""
    a, b = .2, 1.
    if electrical(joint, -1, OFF, keep=a)['bus_v'] < limit: return dict(share=None, note='below the limit even at 20%')
    for _ in range(6): c = (a + b) / 2; a, b = (c, b) if electrical(joint, -1, OFF, keep=c)['bus_v'] > limit else (a, c)
    return dict(share=(a + b) / 2)


LIMIT = {'finger': 51., 'arm': 54., 'heavy': 54.}      # vendor docs/reference/hardware.md:17-21


def restart(joint):
    """Reset loses whole motor turns. If the computer repeats its old position, the drive goes to the wrong turn."""
    J = jt.JOINTS[joint]; return dict(one_motor_turn_at_output_deg=360 / J['gear'], most_turns_wrong_in_120_deg=int(120 / (360 / J['gear'])))


def main():
    out = {'label': 'our simulation, moteus code executed on a simulated motor; travel is a hand calculation', 'off_delay_s': OFF, 'share_of_capacitance_kept': KEEP}
    for j in jt.JOINTS:
        o = out[j] = dict(board=jt.BOARD[j][1], supply_v=jt.JOINTS[j]['vbus'], board_capacitance_f=CAP[j], travel=travel(j), restart=restart(j))
        for sign, n in ((1, 'driving'), (-1, 'braking')):
            for tag, cut in (('battery connected', None), ('supply cut at the same moment', OFF), ('supply cut 1 ms later', 1e-3), ('supply cut 3 ms later', 3e-3)): o[f'{n}, {tag}'] = electrical(j, sign, cut)
            o[f'{n}, hand'] = hand(j, sign, o[f'{n}, supply cut at the same moment']['before_cut_a'])
        for sp, n in ((0., 'at rest'), (1., 'at top speed')):
            for tag, cut in (('battery connected', None), ('supply cut at the same moment', OFF), ('supply cut 1 ms later', 1e-3), ('supply cut 3 ms later', 3e-3)): o[f'frozen at full voltage for 15 ms, {n}, {tag}'] = electrical(j, 1, cut, sp, .015)
        o['share of capacitance where normal current reaches the limit'] = crossover(j, LIMIT[j])
        o['runaway'] = {f'{1e3 * d:g} ms': {'current limit': runaway(j, d), 'current limit, bench': runaway_bench(j, d), 'full voltage': runaway(j, d, True)} for d in (.0015, .006, .015)}
        o['stuck-drive current gone after, hand, s'] = decay(j, max(o[f'frozen at full voltage for 15 ms, {n}, battery connected']['before_cut_a'] for n in ('at rest', 'at top speed')))
        print(j, json.dumps(o), flush=True)
    (HERE / 'motor.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__': main()
