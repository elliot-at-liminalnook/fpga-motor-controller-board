"""Task physics behind each acceptance number. Hand formulas only. OUR CALCULATION, nothing measured.

Units are SI unless the name says otherwise. Currents are peak phase amperes.
Joints P, arm and H are the project's synthetic examples (revb/profiles.json at e77d0b5), not real motors.
"""
import math

G = 9.80665
KT = dict(P=.02, arm=.05, H=.08)            # N.m per peak phase A
GEAR = dict(P=10, arm=8, H=8)
EFF = dict(P=.7, arm=.8, H=.9)
INERTIA = dict(P=.0005, arm=.05, H=.2)      # at the joint output, kg.m2
ROTOR_SHARE = .1                            # docs/rev-c/EFFORT.md: 10 % of the inertia is the geared rotor
PEAK_A = dict(P=5., arm=30., H=60.)
R_H, L_H = .039 + .005, 16e-6               # winding plus 5 mohm path, contract.json low_inductance
ARM_M, FINGER_M = .4, .035                  # reach, STATUS.md and PROTOCOL.md

# Published measurements by others, collected in docs/independent-commercial/EVIDENCE-MECHANICS.md and EVIDENCE-MOTORS.md
PLANETARY_95 = .39                          # N.m, 95 % of AK80-9 torque errors AFTER a fitted friction model
CABLE_LOSS = .004                           # share of load, single cable stage
TENDON = .0047                              # N.m at 0.14 N.m, project's projection (estimate). Two bearing pulleys only, probably low
TENDON_PACT = .14 * .14 / (1 - .14)         # N.m, 14 % loss measured at a real tendon finger's first joint, one pose, applied to 0.14 N.m
MAGNET_PER_K = .00107                       # torque constant lost per kelvin
HEAVY_LOAD = 8.64                           # N.m, contract.json joint.heavy_bias_Nm
HOLD_LOAD = 17.28                           # N.m, heavy joint holding 30 A

# One criterion for every row that follows a sine, and one margin for every row that needs one.
# LOOSE is the other defensible choice. Rows that change verdict with it say so.
MISS, LOOSE_MISS, LOOSE_MARGIN = .05, .1, 45.


def nm_per_a(j):
    return KT[j] * GEAR[j] * EFF[j]


def hidden(floor):
    """An error is hidden when it is at most a third of one the owner has anyway: sqrt(1+1/9) = 1.054."""
    return floor / 3


# ---- current sensing ---------------------------------------------------------------------------------
def amps(torque, j):
    return torque / nm_per_a(j)


def heavy_offset(floor=PLANETARY_95):
    return amps(hidden(floor), 'H')


def heavy_noise_rms(floor=PLANETARY_95):
    return amps(hidden(floor / 1.96), 'H')   # 95 % band to one standard deviation


def heavy_step(floor=PLANETARY_95):
    return amps(floor, 'H')                  # a step inside the leftover friction cannot be relied on to appear


def finger_offset(loss=TENDON):
    return amps(hidden(loss), 'P')


def finger_noise_rms(limit_n=.025):
    return amps(hidden(limit_n * FINGER_M), 'P')     # PROTOCOL.md job 10: 0.025 N RMS while tracking


def finger_step(newton=.1):
    return amps(newton * FINGER_M, 'P')      # REQUIREMENTS.md's own finger example


def gain_error(kelvin=40.):
    return hidden(MAGNET_PER_K * kelvin)


# ---- current loop ------------------------------------------------------------------------------------
def lag_error(f, bandwidth):
    """Size of 1 - 1/(1+jf/fb): what a first-order loop misses of a sine."""
    return f / math.hypot(f, bandwidth)


def bandwidth_for(f=50., miss=MISS):
    return f * math.sqrt(1 / miss ** 2 - 1)


def loop_delay_for(crossover, margin_deg):
    """Total delay that leaves this phase margin when the loop is an integrator plus delay."""
    return math.radians(90 - margin_deg) / (2 * math.pi * crossover)


def update_rate_for(crossover, margin_deg):
    """One period to compute plus half a period of hold: total delay = 1.5 T."""
    return 1.5 / loop_delay_for(crossover, margin_deg)


def electrical_rate(joint_speed=24., gear=8, pairs=20, per_cycle=10):
    return joint_speed * gear * pairs / (2 * math.pi) * per_cycle


def margin_nominal(keep_deg=30., inductance_left=.52):
    """Margin to design in so keep_deg is left when inductance falls to this share. Delay-limited loop."""
    return 90 - (90 - keep_deg) * inductance_left


def sample_slip(joint_speed=12., hold_a=30., allowed=None):
    """Seconds the current sample may slip against the switching pattern. Slope during a zero vector."""
    slope = (KT['H'] / 1.5 * joint_speed * GEAR['H'] + R_H * hold_a) / L_H
    return (allowed or heavy_offset()) / slope


def ripple(bus, inductance, carrier, volts, n=360, m=2000):
    """RMS phase current ripple for centre-aligned sine PWM with a peak phase voltage, averaged over a turn.
    Exact integral of the switched phase voltage on m points per carrier."""
    import numpy as np
    x = (np.arange(m) + .5) / m
    tri = np.abs(2 * x - 1)                                      # low in the middle: high side on around the centre
    th = 2 * np.pi * (np.arange(n) + .5) / n
    duty = np.stack([.5 + volts / bus * np.cos(th - k * 2 * np.pi / 3) for k in range(3)])
    s = (tri[None, None] < duty[..., None]).astype(float) * bus
    u = s[0] - s.mean(0)                                         # phase to floating neutral
    u -= u.mean(1, keepdims=True)
    i = np.cumsum(u, 1) / m / carrier / inductance
    i -= i.mean(1, keepdims=True)
    return float(np.sqrt((i ** 2).mean()))


def carrier_for(inductance, bus=42., hold_a=30., volts=6.4, extra=.05):
    """Lowest carrier at which ripple adds this share to the copper loss of the hold."""
    one = ripple(bus, inductance, 1e3, volts)                    # ripple falls exactly as 1/carrier
    return 1e3 * one / (hold_a / math.sqrt(2) * math.sqrt(extra))


# ---- touch and motion --------------------------------------------------------------------------------
def contact_peak(mass, wall, speed, retreat, delay, trigger=2.):
    """Peak force when a rigid mass hits a spring and a steady retreat force starts `delay` after `trigger`."""
    w = math.sqrt(wall / mass)
    s = trigger / wall * w / speed
    if s >= 1:
        return speed * math.sqrt(wall * mass)
    t = math.asin(s) / w + delay
    if t >= math.pi / 2 / w:
        return speed * math.sqrt(wall * mass)
    x, v, e = speed / w * math.sin(w * t), speed * math.cos(w * t), retreat / wall
    return wall * (math.hypot(x + e, v / w) - e)


def contact_delay(limit=10., j='H', wall=25000., speed=.12):
    mass, retreat = INERTIA[j] / ARM_M ** 2, PEAK_A[j] * nm_per_a(j) / ARM_M
    f = lambda d: contact_peak(mass, wall, speed, retreat, d)
    if f(0) > limit:
        return None
    if f(1.) <= limit:
        return math.inf
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) <= limit else (lo, mid)
    return lo


def reaction_time(limit=10., miss=MISS):
    """Worst joint and wall in the contract, less the lag of a loop at the derived bandwidth."""
    return min(contact_delay(limit, j, k) for j in ('arm', 'H') for k in (2500., 25000.)) - 1 / (2 * math.pi * bandwidth_for(miss=miss))


def stiffness_rate(tip=5000., damping=.7, j='arm', lever=ARM_M, miss=MISS):
    """Local loop rate that holds a tip stiffness on the bare rotor inertia with a factor of two in hand.
    Delay-limited damping: kd < J*(pi/2)/delay. Total delay = 1.5 T + current loop lag."""
    rotor = ROTOR_SHARE * INERTIA[j]
    kd = 2 * damping * math.sqrt(tip * lever ** 2 * rotor)
    delay = rotor * math.pi / 2 / (2 * kd) - 1 / (2 * math.pi * bandwidth_for(miss=miss))
    return 1.5 / delay


def torque_bandwidth(stance=.2, miss=MISS):
    """A 0.2 s push is half of a 2.5 Hz sine. Bandwidth that misses this share of it."""
    return bandwidth_for(1 / (2 * stance), miss)


def gear_resonance(k, j='H'):
    """Rotor against the output through the gear spring."""
    a, b = ROTOR_SHARE * INERTIA[j], (1 - ROTOR_SHARE) * INERTIA[j]
    return math.sqrt(k * (a + b) / (a * b)) / (2 * math.pi)


def gear_resonance_locked(k, j='H'):
    return math.sqrt(k / (ROTOR_SHARE * INERTIA[j])) / (2 * math.pi)


# ---- coordination ------------------------------------------------------------------------------------
def planned_rate(amplitude=.15, hz=2.65, floor_rms=.727e-3):
    """Command rate at which straight-line interpolation error (a*T^2/8) is hidden under a cable arm's own error."""
    a_rms = amplitude * (2 * math.pi * hz) ** 2 / math.sqrt(2)
    return 1 / math.sqrt(8 * hidden(floor_rms) / a_rms)


def skew(force=1., pair_stiffness=11400., speed=1.):
    """Late limb carries on at `speed`: force = stiffness * speed * skew."""
    return force / (pair_stiffness * speed)


def misses_not_excluded(epochs, confidence=.95):
    """Largest miss rate still compatible with zero misses."""
    return 1 - (1 - confidence) ** (1 / epochs)


def epochs_for(rate, confidence=.95):
    return math.ceil(math.log(1 - confidence) / math.log(1 - rate))


# ---- statistics --------------------------------------------------------------------------------------
def binomial_lower(k, n, confidence=.95):
    """One-sided exact lower limit on a success rate."""
    tail = lambda p: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if tail(mid) < 1 - confidence else (lo, mid)
    return lo


def passes_needed(n, floor, confidence=.95):
    return next((k for k in range(n + 1) if binomial_lower(k, n, confidence) >= floor), None)


# ---- strength ----------------------------------------------------------------------------------------
def jump(height=.3, stroke=.25, lever=.2):
    """Take-off with steady acceleration. Speed at the joint, push time, and joint torque per kg on that leg."""
    v = math.sqrt(2 * G * height)
    return dict(joint_rad_s=v / lever, push_s=2 * stroke / v, nm_per_kg=(G + v * v / (2 * stroke)) * lever, hold_nm_per_kg=G * lever)


# ---- balancing ---------------------------------------------------------------------------------------
BALANCE_GAINS = (-24.367, -4.374, -.316, -1.392)     # best of a 36-point search on a 0.3 m pendulum


def balances(delay, length=.3, gains=BALANCE_GAINS, start_deg=3., grip=.6, dt=5e-4, seconds=6.):
    """Point mass on a wheel base with limited grip, state feedback acting `delay` late.
    True when it meets contract.json tasks.balance: under 15 deg, back within 2 deg after 1 s, under 0.5 m of travel."""
    lag = round(delay / dt)
    old, th, w, x, v = [0.] * lag, math.radians(start_deg), 0., 0., 0.
    for i in range(round(seconds / dt)):
        u = -(gains[0] * th + gains[1] * w + gains[2] * x + gains[3] * v)
        old.append(max(-grip * G, min(grip * G, u)))
        w += dt * (G * math.sin(th) - old[i] * math.cos(th)) / length
        th, v = th + dt * w, v + dt * old[i]
        x += dt * v
        if abs(math.degrees(th)) > (15 if i * dt < 1 else 2) or abs(x) > .5:
            return False
    return True


# ---- stopping ----------------------------------------------------------------------------------------
def fault_accel(j='H', load=0.):
    """Joint acceleration with full motor torque and a load pushing the same way."""
    return (PEAK_A[j] * nm_per_a(j) + load) / INERTIA[j]


def cutoff_time(travel=.005, j='H', lever=ARM_M, load=0., speed=0.):
    """Time a drive stuck at full torque needs to move the hand this far.
    With speed=0 it is also the EXTRA travel over a healthy joint at any speed, because the start speed adds equally to both."""
    a = fault_accel(j, load)
    return (math.sqrt(speed ** 2 + 2 * a * travel / lever) - speed) / a


def stuck_travel(off, brake_on, brake=30., j='H', lever=ARM_M, speed=0., load=0.):
    """Whole hand travel to rest: full torque until `off`, coast until `brake_on`, then brake. The load pushes the same way throughout."""
    a, g, b = fault_accel(j, load), load / INERTIA[j], (brake - load) / INERTIA[j]
    v, c = speed + a * off, brake_on - off
    w = v + g * c
    return lever * (speed * off + a * off ** 2 / 2 + v * c + g * c * c / 2 + w * w / (2 * b))


def extra_travel(off, brake_on, **k):
    """Beyond a healthy stop that begins at the same instant with the same brake."""
    return stuck_travel(off, brake_on, **k) - stuck_travel(0., brake_on, **k)


def frozen(pairs, amps=60., speed=0., load=0., seconds=.8, dt=4e-6, j='H', lever=ARM_M):
    """Processor hangs and the timer repeats its last switch timings: a voltage that stands still while the rotor moves.
    Starts with current `amps` making torque at `speed`. No friction, cogging, supply limit or driver protection.
    Winding in the stator frame. Positive load pushes the way the motor was pushing. Returns the hand's movement."""
    flux, n, k = KT[j] / 1.5 / pairs, pairs * GEAR[j], nm_per_a(j)
    a, b, th, w, hi, lo, late, peak = 0., amps, 0., speed, 0., 0., None, 0.
    va, vb = -n * speed * L_H * amps, R_H * amps + n * speed * flux
    for i in range(round(seconds / dt)):
        c, s, e = math.cos(n * th), math.sin(n * th), n * w * flux
        a += dt / L_H * (va - R_H * a + e * s)
        b += dt / L_H * (vb - R_H * b - e * c)
        w += dt * (k * (b * c - a * s) + load) / INERTIA[j]
        th += dt * w
        hi, lo, peak = max(hi, th), min(lo, th), max(peak, math.hypot(a, b))
        if late is None and abs(th) * lever >= .005:
            late = 1e3 * (i + 1) * dt
    return dict(farthest_mm=1e3 * lever * max(hi, -lo), five_mm_ms=late, settled=abs(w) < .05, peak_a=peak)


def frozen_bound(pairs, j='H', lever=ARM_M):
    """Hand rule for a freeze at rest, unloaded: the rotor is pulled a quarter electrical turn and can at most overshoot by as much again."""
    return 1e3 * lever * math.pi / pairs / GEAR[j]


def stop_time(speed=12., brake_on=.028, brake=30., load=17.28, j='H'):
    """Brake closes, then slows a joint that gravity is pushing."""
    return brake_on + speed * INERTIA[j] / (brake - load)


def power_off_drop(brake_on=.028, brake=30., load=HOLD_LOAD, j='H'):
    """Radians a held load falls, from power off until the brake has stopped it."""
    a, b = load / INERTIA[j], (brake - load) / INERTIA[j]
    return a * brake_on ** 2 / 2 + (a * brake_on) ** 2 / (2 * b)


def overvoltage_time(start, limit, watts, farads):
    return .5 * farads * (limit ** 2 - start ** 2) / watts


def current_fault_time(r=R_H, l=L_H, constants=10):
    return constants * l / r
