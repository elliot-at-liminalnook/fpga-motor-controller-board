"""What a shorted transistor or a frozen processor does to the joint once the gates are off.

    bin/light python3 -B studies/faulttree/bridge.py      (from independent/commercial)

OUR SIMULATION. Star motor, six switches with body diodes, battery behind a branch switch.
Heavy example joint: bench/motors.json case H, gear 8 and link inertia from the project. Writes bridge.json.
Left out: magnetic saturation, winding heating, transistor and wire melting, fuse, gear play. Gear friction is zero unless given.
"""
import json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = json.loads((HERE.parents[1] / 'bench/motors.json').read_text())['H']
GEAR, LINK, VBAT, BANK, DUMP = 8, .2, 37.8, 1.2e-3, 1.5     # link inertia, supply and resistor from architecture/supervisor.py
J = LINK + H['rotor_j'] * GEAR ** 2
R, L, PP, KT = H['r_ohm'] + H['path_ohm'], H['l_h'], H['pole_pairs'], H['kt_nm_a']
FLUX = KT / (1.5 * PP)
SHIFT = (0., -2 * math.pi / 3, 2 * math.pi / 3)


def node(v, i, vbus, gh, gl, dt, c=1e-6, gd=200., vd=.8, leak=.01):
    """Next node voltage: small capacitor, switch conductances and piecewise linear diodes, solved implicitly."""
    a, b = c / dt + gh + gl + leak, c / dt * v - i + gh * vbus + leak * vbus / 2
    x = b / a
    if x > vbus + vd: x = (b + gd * (vbus + vd)) / (a + gd)
    elif x < -vd: x = (b - gd * vd) / (a + gd)
    return x


def run(short=(), speed=0., load=0., frozen=None, cut=None, dump=False, seconds=.05, angle=0., dt=.5e-6, iq=0., hold_speed=False, friction=0.):
    """short: e.g. ('ah', 'bl') = phase A upper and phase B lower. frozen: (volts, electrical angle) of a stuck PWM vector.
    speed and load are at the joint. load pushes in the positive direction. cut: time the branch opens.
    friction: constant drag at the joint in N.m, which also holds it still."""
    th, w = angle, speed * GEAR * PP
    i = [-iq * math.sin(th + s) for s in SHIFT]
    v, vbus, turned, n = [VBAT / 2] * 3, VBAT, 0., int(seconds / dt)
    peak, tq_sum, low, high, heat = 0., 0., 0., 0., 0.
    gs = 1 / .003
    for k in range(n):
        t = k * dt
        out = []
        for p in range(3):
            if frozen:
                v[p] = VBAT / 2 + frozen[0] * math.cos(frozen[1] + SHIFT[p])
            else:
                x = 'abc'[p]
                v[p] = node(v[p], i[p], vbus, gs if x + 'h' in short else 0., gs if x + 'l' in short else 0., dt)
        e = [-FLUX * w * math.sin(th + s) for s in SHIFT]
        star = (sum(v) - sum(e)) / 3
        for p in range(3): i[p] = (i[p] + dt / L * (v[p] - star - e[p])) / (1 + dt * R / L)
        if cut is not None and t >= cut and not frozen:     # isolated bank takes diode and shorted-switch current
            into = 0.
            for p in range(3):
                x = 'abc'[p]
                into -= gs * (vbus - v[p]) if x + 'h' in short else 0.
                into += 200. * max(0., v[p] - vbus - .8)
            vbus = max(0., vbus + dt / BANK * (into - (vbus / DUMP if dump else 0.)))
        motor = -PP * FLUX * sum(i[p] * math.sin(th + SHIFT[p]) for p in range(3))
        joint = motor * GEAR
        if not hold_speed:
            net, k_w, was = joint + load, dt / J * GEAR * PP, w
            if friction and abs(w + k_w * net) <= k_w * friction: w = 0.
            else: w += k_w * (net - math.copysign(friction, was if was else net) if friction else net)
            if friction and was * w < 0: w = 0.
        th += w * dt; turned += w * dt / (GEAR * PP)
        peak = max(peak, max(map(abs, i))); low, high = min(low, turned), max(high, turned)
        if k >= n // 2:
            tq_sum += joint
            for p in range(3):                                  # resistance plus diodes and the shorted switches
                x = 'abc'[p]; drop = max(0., v[p] - vbus - .8) * 200. * (v[p] - vbus) + max(0., -.8 - v[p]) * 200. * -v[p]
                heat += R * i[p] ** 2 + (0. if frozen else drop) + (gs * (vbus - v[p]) ** 2 if x + 'h' in short else 0.) + (gs * v[p] ** 2 if x + 'l' in short else 0.)
    return dict(moved_deg=math.degrees(turned), min_deg=math.degrees(low), max_deg=math.degrees(high), end_speed=w / GEAR / PP,
                peak_A=peak, end_A=max(map(abs, i)), mean_joint_Nm=tq_sum / (n - n // 2), mean_loss_W=heat / (n - n // 2), bus_V=vbus)


def contactor_limit(stop=.042, **how):
    lo, hi = 0., FULL
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if travel(stop, torque=m, dt=1e-4, **how)['total_deg'] < 10 else (lo, m)
    return lo


def turn(speed): return 2 * math.pi / (speed * GEAR * PP)        # seconds per electrical turn
def half_turn_deg(): return 180 / PP / GEAR
def two_short_amps(): return VBAT / (2 * R + 2 * .003)
def time_to_move(deg, torque=KT * 60 * GEAR * .9, inertia=J): return math.sqrt(2 * math.radians(deg) * inertia / torque)


def moved_in(seconds, torque=KT * 60 * GEAR * .9, inertia=J): return math.degrees(.5 * torque / inertia * seconds ** 2)


HOLD_A = 30.
HELD = KT * HOLD_A * GEAR                                       # N.m at the joint that a 30 A vector holds
def drag(motor_side):
    """Planetary gear friction in N.m at the joint, from the CALCULATED motor-side torque (current x motor constant x ratio), not from the load.
    Published measurement, AK80-9, arXiv 2110.01562, as in bench/joints.json. From a load, use .4057 + .0965 x load."""
    return .37 + .088 * motor_side


def frozen_hold(rise, seconds=.3, friction=0.):
    """Processor freezes while holding HELD, then the load becomes rise x HELD. Negative movement is the load falling."""
    return run(frozen=(HOLD_A * R, math.pi / 2), iq=HOLD_A, load=-rise * HELD, seconds=seconds, dt=4e-6, friction=friction)


FULL = KT * 60 * GEAR * .9
LOAD = 17.28                                                    # N.m of gravity on the heavy joint, architecture/supervisor.py
STOPS = dict(gate_veto_1ms=.001, reset_lead_44us=.000044, certified_6_3ms=.0063, power_cut_card_8ms=.008, modules_contactor_42ms=.042, certified_50ms=.050)   # 6.3 ms: the Everest XCR that is priced


def travel(stop, speed=0., torque=FULL, brake=30., notice=.010, brake_delay=.020, friction=1., dt=1e-5, brake_after_cut=False, load=0.):
    """Degrees moved from the fault until the joint is at rest. The brake is dropped when the fault is noticed, or, if it is fed from
    the cut supply, when torque ends. load: gravity helping the movement, N.m. 0 is a level joint. The brake must exceed it.
    A supply cut is taken to end torque on time, which it does not when the joint is lowering fast (architecture/supervisor.py)."""
    if brake + friction <= load: raise ValueError('nothing stops this joint: the brake is weaker than the load')
    lands = notice + brake_delay + (stop if brake_after_cut else 0.)
    w, x, t, end = speed, 0., 0., math.inf
    while t < 2. and (t < notice + stop or w > 0 or load > friction and t < lands):      # a loaded joint starts to fall by itself
        if t < notice + stop: end = w
        drive = torque if t < notice + stop else 0.
        hold = friction + (brake if t >= lands else 0.)
        w = max(0., w + dt * (drive + load - hold) / J); x += w * dt; t += dt
    return dict(total_deg=math.degrees(x), speed_when_torque_ends=end, at_rest=w <= 0)


def report():
    vq = 60 * R                                                    # stuck vector that was giving 60 A at rest
    worst_two = max((run(('ah', 'bl'), angle=a * math.pi / 6, seconds=.06, dt=1e-6) for a in range(12)), key=lambda d: max(d['max_deg'], -d['min_deg']))
    out = dict(label='our simulation', half_electrical_turn_at_joint_deg=half_turn_deg(), two_short_current_hand_A=two_short_amps(),
        gates_off_healthy_12=run(speed=12., hold_speed=True), one_short_at_rest_loaded=run(('ah',), load=17.28, seconds=.02),
        gates_off_at_rest_loaded=run(load=17.28, seconds=.02),
        one_short_drag={str(s): run(('ah',), speed=s, hold_speed=True, seconds=4 * turn(s)) for s in (3., 6., 12.)},
        one_short_drag_after_cut_12=run(('ah',), speed=12., hold_speed=True, cut=0., dump=True, seconds=20 * turn(12.)),
        two_short_from_rest_worst=worst_two, two_short_rotor_held=run(('ah', 'bl'), hold_speed=True, seconds=.02),
        two_short_after_cut=run(('ah', 'bl'), angle=0., cut=.005, dump=True, seconds=.06),
        frozen_pwm_from_rest=run(frozen=(vq, math.pi / 2), angle=0., iq=60., seconds=.3, dt=2e-6),
        frozen_pwm_at_12=run(frozen=(vq + FLUX * 12 * GEAR * PP, math.pi / 2), angle=0., speed=12., iq=60., seconds=.3, dt=2e-6),
        frozen_while_holding=dict(held_Nm=HELD, friction_Nm=drag(HELD), slips_above_with_friction=1 + drag(HELD) / HELD,
            moved_deg_in_300ms={f'{k:g}': dict(no_friction=frozen_hold(k)['moved_deg'], with_friction=frozen_hold(k, friction=drag(HELD))['moved_deg']) for k in (.8, .95, 1.05, 1.15, 1.3)}),
        travel_with_gravity_helping=dict(note='as travel_to_rest, but with 17.28 N.m of gravity pushing the same way as the fault. A 30 N.m brake then has 12.7 N.m to spare. A 17 N.m brake cannot hold this load',
            deg={f'from {w:g} rad/s': {k: travel(s, w, load=LOAD)['total_deg'] for k, s in STOPS.items()} for w in (0., 4., 12.)},
            brake_fed_from_the_cut_supply={f'from {w:g} rad/s': {k: travel(STOPS[k], w, brake_after_cut=True, load=LOAD)['total_deg'] for k in ('power_cut_card_8ms', 'modules_contactor_42ms')} for w in (0., 4., 12.)},
            speed_when_torque_ends_from_rest={k: travel(s, load=LOAD)['speed_when_torque_ends'] for k, s in STOPS.items()},
            torque_simply_lost={f'{w:g}': travel(0., w, torque=0., notice=0., load=LOAD)['total_deg'] for w in (0., 4., 12.)},
            most_torque_the_contactor_keeps_inside_10_deg_Nm={name: dict(brake_dropped_on_notice=contactor_limit(load=g), brake_fed_from_the_cut_supply=contactor_limit(load=g, brake_after_cut=True)) for name, g in dict(gravity_helping=LOAD, gravity_opposing=-LOAD).items()},
            ms_to_10_deg=1e3 * time_to_move(10, FULL + LOAD)),
        travel_to_rest=dict(note='LEVEL joint: full wrong torque, 10 ms to notice, then the stop path. Brake 20 ms after notice. 1 N.m friction, no gravity. Brake torques assumed',
            deg={f'{name} from {w:g} rad/s': {k: travel(s, w, brake=br)['total_deg'] for k, s in STOPS.items()} for name, br in dict(brake_30Nm=30., brake_17Nm=17., no_brake=0.).items() for w in (0., 4., 12.)},
            brake_fed_from_the_cut_supply_30Nm={f'from {w:g} rad/s': {k: travel(STOPS[k], w, brake_after_cut=True)['total_deg'] for k in ('power_cut_card_8ms', 'modules_contactor_42ms')} for w in (0., 4., 12.)},
            speed_when_torque_ends_from_rest={k: travel(s)['speed_when_torque_ends'] for k, s in STOPS.items()},
            normal_stop_no_fault={f'{w:g}': travel(0., w, torque=0.)['total_deg'] for w in (4., 12.)},
            most_torque_the_contactor_keeps_inside_10_deg_Nm=dict(brake_dropped_on_notice=contactor_limit(), brake_fed_from_the_cut_supply=contactor_limit(brake_after_cut=True)), full_torque_Nm=FULL),
        full_wrong_torque=dict(ms_to_10_deg=1e3 * time_to_move(10), deg_moved={k: moved_in(t) for k, t in dict(
            gate_veto_1ms=.011, certified_6_3ms=.0163, power_cut_card_8ms=.018, modules_contactor=.052, certified_50ms=.060, person_500ms=.5).items()},
            note='level joint, movement before torque ends only; see travel_to_rest and travel_with_gravity_helping. 10 ms to notice (our assumption) plus the stop path. 10 ms contactor plus 32 ms drain for the modules, from supervisor.json'))
    return out


if __name__ == '__main__':
    def r(x): return {k: r(v) for k, v in x.items()} if isinstance(x, dict) else float(f'{x:.4g}') if isinstance(x, float) else x
    d = r(report()); (HERE / 'bridge.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d, indent=1))
