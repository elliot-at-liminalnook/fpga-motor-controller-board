"""What physics alone says about each hazard. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.faults.limits      -> limits.json

Hand calculations plus one small model the shared bench cannot do: a transistor that is stuck on while every gate is off.
OUR SIMULATION and ESTIMATES. Budgets (how far is too far) are examples, not safety limits.
"""
import json, math
from pathlib import Path
import numpy as np
from studies.faults import joints as jt
HERE = Path(__file__).resolve().parent
VF = .8
BRAKE = {'heavy': 37.8, 'arm': 7.0}     # N.m at the output. Heavy: docs/rev-c/COAST-ROOM.md assumption. Arm: the same ratio to the load, our choice
FUSE = {10: 115, 15: 340, 20: 520, 30: 1500}   # A2s typical. Littelfuse ATOF 287, revised 08/18/2022, p. 2
FUSE_SOURCE = 'Littelfuse 287 ATOF datasheet rev. 08/18/2022 p. 2 (I2t) and p. 3 (200%: 0.15 to 5 s for 3-40 A); sha256 c02ee0e2..., data/raw/faults'


def friction(J, through): return J['fric'][0] + J['fric'][1] * abs(through)      # `through`: torque passing the gear


def free_fall(J):
    """Unpowered: the gear only passes what turns the rotor, so its load-dependent friction almost vanishes."""
    jr = J['rotor_j'] * J['gear']**2
    return max(0., J['load'] - J['fric'][0]) / (J['j'] + jr * (1 + J['fric'][1]))


def fall(J, brake=None, t_brake=math.inf, v0=0., released=0.):
    """Released load: (travel, top speed). Constant torques, friction opposes the fall. released: speed downward at the start."""
    a = free_fall(J); v = v0 + a * t_brake; x = v0 * t_brake + .5 * a * t_brake**2
    d = (brake + J['fric'][0] - J['load']) / J['jt']
    return x + v * v / 2 / d, v


def react(J, torque, budget, brake_s=None):
    """Longest time a constant extra torque may act from rest so the joint still stops inside `budget` rad.
    Upward: friction and gravity stop it afterwards. Downward with gravity: only a brake stops it, engaging brake_s after the cut."""
    f = friction(J, torque); f0 = J['fric'][0]
    if torque > 0:
        a = (torque - J['load'] - f) / J['jt']; d = (J['load'] + f0) / J['jt']
        return math.inf if a <= 0 else math.sqrt(2 * budget / (a * (1 + a / d))) if d > 0 else 0.
    a = (-torque + J['load'] - f) / J['jt']; tb = brake_s or 0.; g = free_fall(J); db = (BRAKE.get(J['name'], 0) + f0 - J['load']) / J['jt']
    def travel(t):
        v = a * t; x = .5 * a * t * t + v * tb + .5 * g * tb * tb; v += g * tb; return x + v * v / 2 / db
    if db <= 0 or travel(0) > budget: return 0.
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if travel(mid) <= budget else (lo, mid)
    return lo


def runaway(J, up, cut, *, lag=True, brake_s=.02, dt=4e-6):
    """Travel, rad, when a program steers correctly at full voltage from rest and its gates go off after `cut` seconds. Winding resistance and
    inductance, back-EMF, the coupling between the two current axes, source resistance, gear friction, one rigid joint. The drive starts at the
    current that holds the load. lag=False: current appears at once and ignores speed, as our first version assumed."""
    g = .95 / math.sqrt(3); s = 1 if up else -1; R, L, kt, pp, N = J['r'], J['l'], J['kt'], J['pp'], J['gear']; lam = kt / 1.5 / pp; load, f0 = J['load'], J['fric'][0]
    iq = load / N / kt; id_ = w = x = far = t = 0.; bt = BRAKE.get(J['name'], 0.) if load else 0.
    while t < 1.:
        if t < cut:
            we = pp * w * N; vq = s * g * (J['vbus'] - 1.5 * g * s * iq * J['r_src'])
            if lag: iq, id_ = iq + dt * (vq - R * iq - we * (lam + L * id_)) / L, id_ + dt * (we * L * iq - R * id_) / L
            else: iq = s * g * J['vbus'] / (R + 1.5 * g * g * J['r_src'])
            q = kt * iq * N; f = friction(J, q)
        else: q = 0.; f = f0
        hold = f + (bt if t >= cut + brake_s else 0.); net = q - load
        v = w + dt * (net - math.copysign(hold, w or net)) / J['jt'] if w or abs(net) > hold else 0.
        if w * v < 0: v = 0.
        w = v; x += w * dt; t += dt; far = max(far, abs(x))
        if t > cut and w == 0. and (abs(load) <= hold): break
        if far > 1.: break
    return far


def react_full(J, up, budget, **kw):
    """Latest gates-off time that keeps `runaway` inside the budget. 0 if even an instant cut does not."""
    if runaway(J, up, 0., **kw) > budget: return 0.
    lo, hi = 0., .02
    for _ in range(12): mid = (lo + hi) / 2; lo, hi = (mid, hi) if runaway(J, up, mid, **kw) <= budget else (lo, mid)
    return lo


def report_travel(J):
    """Most a frozen output can move a joint at rest, degrees: half an electrical turn, gear play, and wind-up at the largest static gear torque
    this fault gave (both sides of gravity: twice the load plus friction)."""
    return 180 / J['pp'] / J['gear'] + math.degrees(J['lash'] + 2 * (J['load'] + J['fric'][0]) / J['k'])


def short_brake(J, w):
    """Rotor torque with all three low transistors on, at rotor speed w: kt^2/1.5 x w R / (R^2 + (p w L)^2)."""
    return J['kt']**2 / 1.5 * w * J['r'] / (J['r']**2 + (J['pp'] * w * J['l'])**2)


def one_switch(J, w=None, *, load=0., t_end=.4, dt=1e-6, vbus=None, three=False):
    """Leg A stuck to ground, every other gate off, body diodes active. Rotor at imposed speed w, or driven by `load` (rotor N.m).
    Returns mean torque over the last whole electrical turns, or the final rotor speed. three=True: all three legs stuck, for checking."""
    p, lam, L, R, V = J['pp'], J['kt'] / 1.5 / J['pp'], J['l'], J['r'], vbus or J['vbus']
    Jr = J['jt'] / J['gear']**2; free = w is None; w = 0. if free else w; th = 0.; i = [0., 0., 0.]; st = [2, 2, 2] if three else [2, 0, 0]
    ph = (0., -2 * math.pi / 3, 2 * math.pi / 3); T = []; peak = 0.
    for _ in range(int(t_end / dt)):
        e = [-p * w * lam * math.sin(p * th + a) for a in ph]
        # node voltages of conducting legs. State 2 stuck to ground, -1 low diode, +1 high diode, 0 open
        v = [0. if s == 2 else -VF if s == -1 else V + VF if s == 1 else None for s in st]
        on = [k for k in range(3) if v[k] is not None]
        vn = sum(v[k] - e[k] - R * i[k] for k in on) / len(on)
        for k in range(3):
            if v[k] is None:
                o = vn + e[k]
                if o < -VF: st[k] = -1
                elif o > V + VF: st[k] = 1
                continue
            new = i[k] + dt * (v[k] - e[k] - R * i[k] - vn) / L if len(on) > 1 else 0.
            if (st[k] == -1 and new < 0) or (st[k] == 1 and new > 0): new = 0.; st[k] = 0
            i[k] = new
        s = sum(i); live = [k for k in range(3) if st[k]]
        for k in live: i[k] -= s / len(live)
        tq = -p * lam * sum(i[k] * math.sin(p * th + ph[k]) for k in range(3)); T.append(tq); peak = max(peak, max(map(abs, i)))
        if free: w += dt * (tq + load) / Jr
        th += dt * w
    if free: return dict(speed=w, peak_a=peak)
    n = max(1, int(2 * math.pi / p / abs(w) / dt)); m = len(T) // 2 // n * n
    return dict(torque=float(np.mean(T[-m:])), peak_a=peak)


def report():
    out = {'label': 'our hand calculation and our simulation', 'fuse_source': FUSE_SOURCE}
    for n, J in jt.JOINTS.items():
        r = {}; f = J['fric'][0]; full = .95 * J['vbus'] / math.sqrt(3) / J['r']
        normal = 1.5 * J['r'] * J['i_max']**2 + J['kt'] * J['i_max'] * J['speed'] * J['gear']           # W: peak force at top speed
        lim = normal / J['vbus']; held = math.sqrt(J['vbus'] * lim / 1.5 / J['r'])
        # Source resistance also limits: duty x the sagged bus drives the winding. Power balance solved for the winding current.
        g = .95 / math.sqrt(3); real = g * J['vbus'] / (J['r'] + 1.5 * g * g * J['r_src'])
        r['stuck_at_full_voltage'] = dict(ideal_a=full, with_source_resistance_a=real, output_nm=J['kt'] * J['gear'] * real, supply_a=1.5 * g * real,
                                          winding_w=1.5 * J['r'] * real**2, normal_peak_a=J['i_max'])
        r['supply_limit'] = dict(needed_for_normal_work_a=lim, stalled_current_at_that_limit_a=held, times_normal_peak=held / J['i_max'], output_nm=held * J['kt'] * J['gear'])
        r['fuse_melt_s'] = {f'{a} A': i2 / (1.5 * g * real)**2 for a, i2 in FUSE.items() if a >= lim}
        e = .5 * J['c_f'] * J['vbus']**2; m = J['j'] / J['arm_m']**2
        r['after_supply_cut'] = dict(stored_j=e, speed_from_rest_at_most_rad_s=math.sqrt(2 * e / J['jt']), force_on_wall_at_most_n=math.sqrt(2 * e * jt.WALL_K) if J['wall'] else None,
                                     lift_at_most_deg=math.degrees(e / (J['load'] + f)), line_emf_at_top_speed_v=math.sqrt(3) * J['kt'] / 1.5 * J['speed'] * J['gear'])
        r['after_supply_cut']['drain_through_1.5_ohm_ms'] = 1e3 * 1.5 * J['c_f'] * math.log(J['vbus'] / 5.4)     # to the DRV832x undervoltage stop, 5.4 V (architecture/supervisor.py)
        r['held_vector_travel_deg'] = 180 / J['pp'] / J['gear']        # a frozen output pulls the rotor at most half an electrical turn
        if J['load']:
            r['turned_off'] = dict(friction_nm=f, load_nm=J['load'], holds=f >= J['load'], accel_rad_s2=free_fall(J),
                                   drop_deg={f'{ms} ms': math.degrees(.5 * free_fall(J) * (ms / 1e3)**2) for ms in (5, 10, 20, 50, 100)},
                                   total_drop_with_brake_deg={f'{ms} ms': math.degrees(fall(J, BRAKE[n], ms / 1e3)[0]) for ms in (10, 20, 40, 80)})
            tl = (J['load'] - f) / (1 + J['fric'][1]) / J['gear']; w = np.linspace(.5, 2000, 40000); hold = np.array([short_brake(J, x) for x in w]); k = np.nonzero(hold >= tl)[0]
            one = one_switch(J, load=tl)
            r['windings_shorted'] = dict(sinks_at_output_rad_s=float(w[k[0]] / J['gear']) if len(k) else None, most_torque_output_nm=float(hold.max() * J['gear']))
            r['one_low_switch_stuck_on'] = dict(sinks_at_output_rad_s=one['speed'] / J['gear'], peak_a=one['peak_a'])
        drag = {f"{x:g} rad/s": one_switch(J, x * J['gear'], t_end=max(.03, 6 * math.pi / J['pp'] / (x * J['gear']))) for x in (J['speed'] / 4, J['speed'])}
        r['one_low_switch_drag'] = {k: dict(output_nm=v['torque'] * J['gear'], peak_a=v['peak_a'], three_switches_nm=-short_brake(J, float(k.split()[0]) * J['gear']) * J['gear']) for k, v in drag.items()}
        top = J['kt'] * J['gear']
        r['react_s'] = {f'{b} deg, {lab}': dict(up=react(J, i * top, math.radians(b)), down=react(J, -i * top, math.radians(b), .02) if J['load'] else None)
                        for b in (2, 5, 15) for lab, i in (('drive at its current limit', J['i_max']), ('program wrong, full voltage while still commutating', real))}
        r['steering_runaway_s'] = {f'{b} deg': dict(up=react_full(J, True, math.radians(b)), down=react_full(J, False, math.radians(b)) if J['load'] else None) for b in (2, 5, 15)}
        r['steering_runaway_s']['5 deg, current at once'] = dict(up=react_full(J, True, math.radians(5), lag=False), down=react_full(J, False, math.radians(5), lag=False) if J['load'] else None)
        # The best this brake can do: joint already lowering at mid-motion speed, power gone at once, brake grips 20 ms later. With torque held at the motor's limit instead, no wait.
        if J['load']:
            v = 1.875 * J['amp'] / J['dur']; x, top_v = fall(J, BRAKE[n], .02, v)
            r['stop_while_lowering'] = dict(speed_rad_s=v, travel_deg=math.degrees(x), top_speed_rad_s=top_v, brake_at_once_deg=math.degrees(fall(J, BRAKE[n], 0., v)[0]), double_brake_deg=math.degrees(fall(J, 2 * BRAKE[n], .02, v)[0]))
        # Contact: force after closing at top speed with the drive already off, then the static push at the limit.
        if J['wall']:
            jr = J['jt'] / J['arm_m']**2; F = J['i_max'] * top * (1 - J['fric'][1]) / J['arm_m']
            r['contact'] = dict(coasting_impact_n=J['speed'] * J['arm_m'] * math.sqrt(jr * jt.WALL_K), push_at_current_limit_n=F, push_stuck_full_n=F * real / J['i_max'],
                                push_at_supply_limit_n=F * held / J['i_max'], quarter_period_ms=1e3 * math.pi / 2 * math.sqrt(jr / jt.WALL_K))
        ew = J['kt'] * J['speed'] * J['gear']; ib = min(J['i_max'], ew / 3 / J['r']); p_back = ew * ib - 1.5 * J['r'] * ib**2      # largest power a braking motor can return
        r['refused_regeneration'] = dict(power_w=p_back, to_plus_8V_s=.5 * J['c_f'] * ((J['vbus'] + 8)**2 - J['vbus']**2) / p_back if p_back > 0 else None,
                                         most_energy_j=.5 * J['jt'] * J['speed']**2, bus_if_all_stored_v=math.sqrt(J['vbus']**2 + J['jt'] * J['speed']**2 / J['c_f']))
        out[n] = r
    return out


if __name__ == '__main__':
    d = report(); (HERE / 'limits.json').write_text(json.dumps(d, indent=1, default=float) + '\n'); print(json.dumps(d, indent=0, default=lambda x: round(float(x), 4)))
