"""Makers' own control code braking a joint whose battery has just been disconnected. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.regen.vendor_check      (from independent/commercial, about 30 s) writes vendor.json

VENDOR CODE EXECUTED for the controller. Motor, bridge, bus capacitor, diodes and mechanics are OUR SIMULATION
(our own copy of the shared bench, private_bench.py, which adds diodes on the bus and removes a false alarm that stopped 23 runs).
Two kinds of supply: 'diode' can feed the bus but refuses returned current (bench supply, ideal diode, regen clamp input);
'open' is disconnected at the instant braking starts (contactor, fuse or battery-management switch opens).
Every moteus x1, n1, c1 and r5 carries its own suppressor diode; runs include it (highest breakdown voltage in its datasheet) unless they say 'no board diode'.
"""
import json, math, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
TOP = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(TOP))
from bench import bm
from studies.regen import private_bench as pb, bus

KT, W0, T0 = .08, 96., .02          # H motor, 12 rad/s at the joint through 8:1
J = .2 / 64 + 3.125e-4               # joint inertia .2 kg m2 (architecture/supervisor.py) seen by the rotor, plus the rotor
QUIET = {'servo.cooldown_cycles': 64.}
SOAK = {**QUIET, 'servo.max_regen_power_W': 0., 'servo.max_current_desired_rate': 1e6}
TRIP = {25.2: 34., 33.6: 40., 37.8: 44., 50.4: 53.}         # settings alone: at least 5 V above a full battery, as the maker asks, except at 50.4 V where there is no room
BACKUP = {25.2: 40., 33.6: 50.}                              # with diodes fitted: above what the warm diodes hold, so the joints keep braking and the trip is only a backup
X1, N1 = 'libmoteus_x1', 'libmoteus_n1'
# name: (library, options, controller current limit A, how the braking request is made)
SETUPS = {
    'moteus x1 stock, no board diode': (X1, {}, 60, 'torque'),
    'moteus n1 stock, no board diode': (N1, {}, 60, 'torque'),
    'moteus x1 stock': (X1, {}, 60, 'torque'),
    'moteus n1 stock': (N1, {}, 60, 'torque'),
    'moteus x1 quiet fault': (X1, QUIET, 60, 'torque'),
    'moteus n1 quiet fault': (N1, QUIET, 60, 'torque'),
    'moteus x1 quiet + lower trip': (X1, QUIET, 60, 'torque'),
    'moteus n1 quiet + lower trip': (N1, QUIET, 60, 'torque'),
    'moteus x1 diodes + backup trip': (X1, QUIET, 60, 'torque'),
    'moteus n1 diodes + backup trip': (N1, QUIET, 60, 'torque'),
    'moteus x1 regen limit only': (X1, {'servo.max_regen_power_W': 0.}, 100, 'torque'),
    'moteus x1 soak 60 A': (X1, SOAK, 60, 'torque'),
    'moteus x1 soak 100 A': (X1, SOAK, 100, 'torque'),
    'moteus n1 soak 100 A': (N1, SOAK, 100, 'torque'),
    'moteus x1 timeout as shipped': (X1, {}, 60, 'silence'),
    'moteus x1 timeout shorts windings': (X1, {'servo.timeout_mode': 15.}, 60, 'silence'),
    'VESC stock': ('libvesc', {}, 60, 'current'),
    'VESC regen cut-off on': ('regen:vesc', {}, 60, 'current'),
    'ODrive 0.5.6 stock': ('libodrive56', {'bEMF_FF_enable': 1, 'dc_max_negative_current_a': -.01}, 60, 'current'),
    'ODrive 0.5.6, regen trip off': ('libodrive56', {'bEMF_FF_enable': 1}, 60, 'current'),
    'ODrive 0.5.6, 2 ohm brake resistor': ('regen:odrive', {'bEMF_FF_enable': 1, 'brake_resistance': 2.}, 60, 'current'),
    'ODrive 0.5.6, 2 ohm brake resistor + voltage ramp': ('regen:odrive', {'bEMF_FF_enable': 1, 'brake_resistance': 2.}, 60, 'current'),
}


def case(name, v, brake_a=60., supply='diode', c=470e-6, dur=.16):
    lib, opt, lim, how = SETUPS[name]
    if lib.startswith('regen:'): lib = str(pb.wrap()[lib[6:]])
    if 'lower trip' in name: opt = {**opt, 'servo.max_voltage': TRIP[v], 'servo.flux_brake_margin_voltage': 1. if v > 50 else 3.}
    if 'backup trip' in name: opt = {**opt, 'servo.max_voltage': BACKUP[v]}
    if 'voltage ramp' in name: opt = {**opt, 'ramp_start': v + 2, 'ramp_end': v + 8}
    if 'cut-off on' in name: opt = {**opt, 'regen_cut_start': v + 2, 'regen_cut_end': v + 8}
    sink = {}
    if 'moteus' in name and 'no board diode' not in name:
        _, _, hi, vc, ic, _ = bus.TVS_BOARD['x1']; sink = {'n': 1, 'vbr_v': hi, 'rd_ohm': (vc - hi) / ic}     # x1 and n1 carry the same part
    if 'diodes +' in name: d = bus.tvs(v, 4, temp=85.); sink.update(n2=4, vbr2_v=d['tvs_vbr'], rd2_ohm=d['tvs_rd'])      # four at this drive, highest breakdown, already at 85 C
    f = (lambda a: {'mode': 'impedance', 'kp_nm_rad': 0, 'kd_nm_s_rad': 0, 'ff_nm': -a * KT, 'max_torque_nm': 8}) if how != 'current' else (lambda a: {'mode': 'current', 'iq_a': -a})
    odd = {'board': {'csa_gain': 20}, 'config': {'current_bw_hz': 0}} if 'odrive' in lib else {}
    if how == 'silence':    # host sends one torque command with damping, then nothing; the drive's own timeout acts at T0
        odd = {'host_hz': 0, 'config': {'watchdog_s': T0, 'kp_nm_rad': 1., 'kd_nm_s_rad': .05}}
        cmds = [{'t': 0, 'mode': 'velocity', 'vel_rad_s': W0}]
    else:
        cmds = [{'t': 0, **f(0)}, {'t': T0, **f(brake_a)}, {'t': T0 + 2 * W0 * J / max(brake_a, 1) / KT, **f(0)}]
    # the shaft keeps its speed until T0 by its inertia: no load, no friction, so every joule is accounted for
    return bm.case(lib, 'H', speed=W0, free=True, duration=dur, more=bm.merge({
        'bus': {'v': v, 'r_ohm': .02, 'c_f': c, 'refuse_regen': 1, 'sink': sink}, 'mech': {'rotor_j': J}, 'config': {'i_max_a': lim},
        'motor': {'l_h': 16e-6}, 'options': opt, 'commands': cmds,
        'faults': [{'t': T0, 'type': 'supply_cut'}] if supply == 'open' else []}, odd))


SHARE = {v: (bus.robot(v)['c0'] + 4 * bus.robot(v)['cb']) / 8 for v in bus.SYSTEMS.values()}     # whole 24-joint robot's capacitance divided by its 8 heavy joints


def one(a):
    name, v, amps, supply, *rest = a; c = rest[0] if rest else 470e-6; fast = bool(rest)
    k = case(name, v, amps, supply, c)
    if fast and 'moteus' in name: k['options'] = {**k['options'], 'servo.max_current_desired_rate': 1e6}      # worst: full current flowing when it trips
    r = bm.run(k, trace=True, exe=pb.build())
    if not r.ok:
        return dict(setup=name, battery_V=v, brake_A=amps, supply=supply, bus_uF=c * 1e6, fast_current=fast, error=r.err or 'refused')
    t, b, w = r.tr['t'], r.tr['vbus'], r.tr['w']
    stop = [k for k in range(len(t)) if t[k] > T0 and w[k] < 1.]
    end = stop[0] if stop else len(t) - 1
    trip = next((float(t[k] - T0) for k in range(len(t)) if t[k] > T0 and r.tr['tele_fault'][k]), None)
    k = next((k for k in range(len(t)) if t[k] > T0 and r.tr['tele_fault'][k]), None)
    return dict(setup=name, battery_V=v, brake_A=amps, supply=supply, bus_uF=c * 1e6, fast_current=fast, peak_V=float(b[:end + 1].max()), low_V=float(b[:end + 1].min()), reported_fault=r['tele_fault'], trip_s=trip, bus_at_trip_V=None if k is None else float(b[k]), q_current_at_trip_A=None if k is None else float(r.tr['iq'][k]),
                gates_off_s=None if r['disabled_t'] is None else r['disabled_t'] - T0, speed_left_rad_s=float(w[end]), peak_phase_A=r['i_peak_a'],
                board_diode_J=r.get('sink', {}).get('energy_j', 0.), board_diode_W=r.get('sink', {}).get('peak_w', 0.), added_diodes_J=r.get('sink', {}).get('energy2_j', 0.), brake_resistor_J=r.get('sink', {}).get('brake_j', 0.),
                capacitor_J=.5 * c * (float(b[:end + 1].max())**2 - v * v))


def main():
    vs = tuple(bus.SYSTEMS.values()); ok = lambda n, v: 'backup trip' not in n or v in BACKUP
    jobs = [(n, v, 60., s) for n in SETUPS for v in vs for s in (('diode', 'open') if 'regen limit' in n or 'soak' in n else ('open',)) if ok(n, v)]     # elsewhere both supplies gave the same result: nothing draws power
    jobs += [(n, 33.6, 20., 'diode') for n in SETUPS if SETUPS[n][3] != 'silence']
    # the same with only this joint's share of a robot's capacitance, and full current already flowing when the drive trips
    jobs += [(n, v, a, 'open', SHARE[v]) for n in SETUPS if 'lower trip' in n or 'backup trip' in n or n in ('moteus x1 stock', 'moteus n1 stock', 'VESC stock', 'VESC regen cut-off on', 'ODrive 0.5.6, regen trip off', 'ODrive 0.5.6, 2 ohm brake resistor', 'ODrive 0.5.6, 2 ohm brake resistor + voltage ramp')
             for v in vs if ok(n, v) for a in ((40., 50., 60.) if 'moteus' in n else (60.,))]
    with ThreadPoolExecutor(1) as ex:
        rows = list(ex.map(one, jobs))
    for r in rows:
        print(f"{r['setup']:34s} {r['battery_V']:5.1f} {r['brake_A']:3.0f} {r['supply']:5s} {r['bus_uF']:.0f}uF", r.get('error') or
              f"peak {r['peak_V']:6.1f} low {r['low_V']:5.1f} fault {r['reported_fault']:2d} trip {r['trip_s']} off {r['gates_off_s']} w {r['speed_left_rad_s']:.1f} ipk {r['peak_phase_A']:.0f}", flush=True)
    rnd = lambda x: float(f'{x:.5g}') if isinstance(x, float) else x
    (Path(__file__).parent / 'vendor.json').write_text(json.dumps(dict(label='vendor code executed; motor, bus and mechanics are our simulation',
        bus='470 uF unless bus_uF says otherwise, zero harness inductance; diode = source feeds but refuses returned current, open = source disconnected when braking starts', joint='H motor, 96 rad/s, inertia 0.0034375 kg m2 at the rotor, no friction',
        rows=[{k: rnd(v) for k, v in r.items()} for r in rows]), indent=1) + '\n')


if __name__ == '__main__':
    main()
