#!/usr/bin/env python3
"""Lesson 09 again, for the two-channel board: are fourteen bulk capacitors enough for TWO bridges on ONE bus?

Lesson 09 (run.py, README.md) worked out six Panasonic 100 uF hybrid capacitors for ONE bridge at 30 A all day
and 60 A for 2 seconds. board/dual/circuit.py copied that as "six for each channel" and says of it: "Not re-worked
for two bridges on one bus". This script re-works it. What is new on this board:

  - two bridges on one bus with the second carrier advanced by HALF/2 clocks (a quarter period). Compare
    aligned and half-period offsets too. Test the actual counters with fpga/dual/tests/test_interleave.py.
  - the FPGA centres the three voltages ("min-max injection", fpga/dual/rtl/foc_core2.v), which lesson 09 left out;
  - dead time, asymmetric gate delay and the compare correction while turning;
  - more current: lesson 15 holds 76 A in each channel (trip at 80 A);
  - a battery lead (16 mm2) with a fuse in it.

Every count and value that circuit.py or the FPGA's code holds is read from them when this runs. Every simulated
figure is printed beside a figure worked out another way, with its tolerance. Exit code 1 if a pair disagrees by
more than its tolerance or a must-pass limit is broken.

TDK B40910 (Jan 2025) pp5, 9, 100 uF, 80 V, vibration version.
No guarantee of current sharing or ripple derating at the PWM frequencies.
"""
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "board/channel"))
sys.path.insert(0, str(ROOT / "board/dual"))
import circuit  # noqa: E402

PI = np.pi

# --- Read from the circuit and the FPGA's code ------------------------------------------------------------------
ON_BUS = [(g, value, lib, note) for g, _, lib, value, _, nets, _, note in circuit.PARTS
          if lib.startswith("Device:C") and set(nets.values()) == {"VBUS", "GND"}]
# Leave the two local driver cans out of the sharing budget.
LOCAL = [p for p in ON_BUS if p[3]=="CVM2"]
BULK = [p for p in ON_BUS if p[2] == "Device:C_Polarized" and p not in LOCAL]
CER = [p for p in ON_BUS if "close to half-bridge" in p[3]]
OTHER = [p for p in ON_BUS if p not in BULK and p not in CER]
N_CH = len(circuit.CHANNELS)
N_BULK = len(BULK) // N_CH                     # for each bridge
N_CER = len(CER) // N_CH
BULK_VALUE = BULK[0][1]                        # "100u 80V B40910A0107M100"
assert all(p[1] == BULK_VALUE for p in BULK) and all(p[1] == CER[0][1] for p in CER)
C_HYB = float(re.match(r"([\d.]+)u", BULK_VALUE).group(1)) * 1e-6
V_HYB = float(re.search(r"(\d+)V", BULK_VALUE).group(1))
C_CER_LABEL = float(re.match(r"([\d.]+)u", CER[0][1]).group(1)) * 1e-6
VBUS = circuit.ENTRY["battery_V"]              # 50.4 V, 12 cells full
V_TRIP = circuit.ENTRY["bus_trip_V"]           # 60.3 V
R_BATTERY = circuit.ENTRY["battery_ohm"]       # 0.05 ohm, battery and lead (lesson 15's full battery)
R_FUSE = circuit.ENTRY["fuse_model_ohm"]      # external battery fuse, loss equivalent

_top = (ROOT / "fpga/dual/rtl/dual_top.v").read_text()
HALF = int(re.search(r"parameter HALF = (\d+)", _top).group(1))
DEAD = int(re.search(r"parameter DEAD = (\d+)", _top).group(1))
CLK = 36e6                                     # Hz: sim/14_closed_loop/rig.py, CLK
FSW = CLK / (2 * HALF)                         # 20 kHz
T_DEAD = DEAD / CLK
# pwm3.v interlock + one cycle until first eligible edge, 3 clocks
# turn-on and 29 off in sim/14. Common delay omitted on both bridges.
GAP = DEAD + 1 + 3 - 29
core = (ROOT / 'fpga/dual/rtl/channel_core.v').read_text()
MAX_CORRECTION = int(re.search(r'drive>(\d+)', core)[1])


def corrected(duty, current):
    codes = np.rint(current * (32768 / 165))
    delta = np.clip(np.floor(codes / 16), -MAX_CORRECTION, MAX_CORRECTION)
    return np.clip(duty + delta / HALF, 0, 1)

# --- Operating points ---------------------------------------------------------------------------------------------
I_CONT, I_BURST, T_BURST = 30.0, 60.0, 2.0     # A peak of the phase current, s   [board/features.md row O]
I_HELD, I_TRIP = 76.0, 80.0                    # A                                [sim/15_limits/README.md]
I_BACK = 25.8                                  # A returned to the battery by one channel braking at 60 A  [same]
L_MOTOR = 16e-6                                # H, D5065                         [sim/15_limits/run.py]

# TDK B40910 p9. Frequency, temperature and aging require bench confirmation.
ESR_HYB = 0.022      # ohm maximum at 100 kHz, 20 C, assumed at other frequencies
RATING_HYB = 3.2     # A RMS at 100 kHz, 125 C
FACTOR_HYB = 0.80    # engineering allowance for the PWM spectrum, no manufacturer guarantee
ESL_BULK = 5e-9      # H per can: assumed
L_TRACE = 10e-9      # H, copper between a bridge's cans and its half-bridges: assumed, as lesson 09
HEAT_CAP_CAN = 2.0   # J/K for one can: assumed
# C1210J155K1RACAUTO, maker simulation page 2, roughly -66% at 50.4 V
# and -72% at 60.3 V. Also screen .30 uF (~.42 x .90 x .85 rounded
# down), and retain the earlier .65 uF model. These are not guarantees.
C_CER = .50e-6
ESR_CER = 0.035      # ohm near 20 kHz: read by eye in lesson 09
ESL_CER = 1e-9       # H: assumed

# --- Copper and lead: ASSUMED. Nothing is measured; the layout (board/dual/layout.py) is not finished ---------------
# The battery joins the bus between the two bridges (layout.py: "The battery comes in at the middle of the top edge").
# Bus copper from one bridge's cans to the other's: a plane over a ground plane. Hand formula for two flat sheets:
# mu0 x gap x length / width. Length 106 mm between tiles,
# width 28 mm between capacitor rows, 0.99 mm core per manufacturing.py

L_LINK = 4e-7 * PI * .99e-3 * 106e-3 / 28e-3
R_LINK = 1.7e-8 * 106e-3 / (28e-3 * 35e-6)      # ohm, 1 oz copper (layout.py STACK, In2), cold
# Battery lead: 1 m loop per BATTERY.md. 10 mm centre spacing assumed.
LEAD_LEN, LEAD_GAP, LEAD_RADIUS = 0.50, 10e-3, np.sqrt(16e-6 / PI)
L_LEAD = 4e-7 * (np.log(LEAD_GAP / LEAD_RADIUS) + 0.25) * LEAD_LEN
R_SUPPLY = R_BATTERY + R_FUSE

F_FUND = 400.0                                 # Hz electrical: 50 switching periods a turn, as lesson 09
SPP = 4 * HALF                                 # samples in a switching period: two for each FPGA clock (13.9 ns)
PERIODS = int(round(FSW / F_FUND))
N = PERIODS * SPP
T = np.arange(N) / (N * F_FUND)
PHASES = (0.0, -2 * PI / 3, 2 * PI / 3)
M_MAX = 2 / np.sqrt(3)                         # the deepest the centred PWM goes without distortion

results = []
rms = lambda x: float(np.sqrt(np.mean(np.square(x))))


def check(name, sim, hand, tol, unit=""):
    diff = abs(sim - hand) / abs(hand)
    ok = diff <= tol
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name:62s} sim {sim:8.3f}  hand {hand:8.3f} {unit:6s} diff {diff:5.1%}  tol {tol:.0%}")


def verdict(name, value, limit, unit, must_pass=True):
    ok = value <= limit
    if must_pass:
        results.append(ok)
    tag = ("PASS" if ok else "FAIL") if must_pass else ("ok  " if ok else "OVER")
    print(f"{tag}  {name:62s} {value:8.2f} against {limit:6.2f} {unit}")
    return ok


# --- 1. The current the bridges take from the bus ---------------------------------------------------------------
def duties(th, m):
    """The FPGA's duties: three sine waves, moved together so the largest and smallest sit evenly about the middle."""
    u = np.array([m * np.sin(th + p) for p in PHASES])
    return 0.5 + 0.5 * (u - (u.max(axis=0) + u.min(axis=0)) / 2)


def bus_current(m, phi, ipk, angle=0.0, shift=0.0, dead=False, l_motor=None, speed=1):
    """Simulated: one bridge's bus current, sample by sample, as pwm3.v makes it. The counter runs 0 -> HALF -> 0,
    a top switch is on while the counter is below its compare value, and a new value is taken only at counter 0.
    angle: where this motor is in its turn. shift: this bridge's counter, moved by a part of a period."""
    x = T * FSW + shift
    counter = 1 - np.abs(2 * (x % 1.0) - 1)                        # 0 at the start of a period, 1 in the middle
    th = 2 * PI * F_FUND * speed * T + angle
    # the angle the compare value was worked out for: the middle of the period it is held for. (The FPGA works a
    # period ahead for this reason, sim/15_limits finding 5; without it the voltage trails by 3.6 degrees here.)
    th_held = 2 * PI * F_FUND * speed * (np.floor(x) + 0.5 - shift) / FSW + angle
    d = duties(th_held, m)
    if dead:
        # Estimate correction from the held fundamental current. The
        # bridge rig tests sampling lag, quantisation and feedback.
        d = [corrected(dk, ipk * np.sin(th_held + p - phi)) for dk,p in zip(d,PHASES)]
    i_in = np.zeros(N)
    s = [counter < dk for dk in d]
    s_mean = (s[0].astype(float) + s[1] + s[2]) / 3
    for sk, p in zip(s, PHASES):
        i = ipk * np.sin(th + p - phi)
        if l_motor:                                                # the winding's own ripple, as lesson 09
            v = (VBUS * (sk - s_mean)).reshape(-1, SPP)
            v = v - v.mean(axis=1, keepdims=True)
            rip = np.cumsum(v, axis=1) / (SPP * FSW) / l_motor
            i = i + (rip - rip.mean(axis=1, keepdims=True)).ravel()
        if dead:
            k = round(GAP * FSW * SPP / CLK)
            high = sk & np.roll(sk, k)                             # each switch turns on late by the dead time
            low = ~sk & np.roll(~sk, k)
            # with both off the winding's current finds a diode: the top one (to the bus) if it flows out of the motor
            sk = high | (~high & ~low & (i < 0))
        i_in += sk * i
    return i_in


def overlap(da, db, apart):
    """Part of a period for which two pulses are both on: lengths da and db, centres 'apart' of a period from each other.
    apart 0: the shorter of the two. Otherwise the piece the two windows share, counted by hand from their ends."""
    if apart == 0:
        return np.minimum(da, db)
    return sum(np.maximum(0, np.minimum(da / 2, apart + k + db / 2) - np.maximum(-da / 2, apart + k - db / 2)) for k in (-1, 0, 1))


def hand_ms(th, sets, apart=0.0):
    """Hand method, lesson 09's, for any number of bridges. No waveform: duties and currents, angle by angle.
    Bus current = sum of (switch state x phase current). Its square, averaged over a switching period: a state
    squared is itself, so it averages to the duty d. Two pulses centred on the same moment overlap for the shorter
    of the two: min(d1, d2). Pulses of two bridges whose counters are 'apart' of a period from each other: overlap().
    sets: for each bridge (duties, currents). Returns rms ripple and steady part."""
    sq, dc = 0.0, 0.0
    flat = [(n, dk, ik) for n, (d, i) in enumerate(sets) for dk, ik in zip(d, i)]
    for a, (na, da, ia) in enumerate(flat):
        sq = sq + da * ia**2
        dc = dc + da * ia
        for nb, db, ib in flat[a + 1:]:
            both = overlap(da, db, apart if na != nb else 0)
            sq = sq + 2 * both * ia * ib
    return float(np.sqrt(max(np.mean(sq) - np.mean(dc) ** 2, 0.0))), float(np.mean(dc))


TH = np.linspace(0, 2 * PI, 3600, endpoint=False)


def one(m, phi, ipk=1.0, angle=0.0, dead=False):
    d = duties(TH + angle, m)
    i = [ipk * np.sin(TH + angle + p - phi) for p in PHASES]
    if dead:      # hand: with both switches off the current's direction decides, so a duty loses or gains t_dead / period
        d = [corrected(dk, ik) - np.sign(ik) * GAP * FSW / CLK for dk, ik in zip(d, i)]
    return d, i


print(f"Read from board/dual/circuit.py: {len(BULK)} bulk capacitors \"{BULK_VALUE}\" ({N_BULK} for each of {N_CH} bridges), "
      f"{len(CER)} ceramics \"{CER[0][1]}\" beside the half-bridges")
print(f"   also across the bus, left out of the sums (they are behind more copper): "
      + ", ".join(sorted({f"{sum(q[1] == p[1] for q in OTHER)} x {p[1]}" for p in OTHER})))
print(f"   battery {VBUS} V, {R_BATTERY} ohm; trip {V_TRIP} V. From fpga/dual/rtl/dual_top.v: HALF {HALF}, DEAD {DEAD} "
      f"-> {FSW / 1e3:.0f} kHz, dead time {T_DEAD * 1e9:.0f} ns")
ok = abs((len(BULK)+len(LOCAL)) * C_HYB - circuit.ENTRY["bus_F"]) < 1e-9 and N_BULK == circuit.BULK_CAPS
results.append(ok)
print(f"{'PASS' if ok else 'FAIL'}  the parts drawn add up to circuit.py's own bus figure: {(len(BULK)+len(LOCAL)) * C_HYB * 1e6:.0f} uF against {circuit.ENTRY['bus_F'] * 1e6:.0f} uF")

print("\n1. Ripple current into the bus capacitors")
print("   one bridge, with the FPGA's centred PWM (lesson 09 had plain sine waves):")
MS = np.linspace(0.1, M_MAX, 10)
PHIS = np.radians([0, 30, 60, 90, 120, 180])
worst_diff, worst_dc = 0, 0
for phi in PHIS:
    for m in MS:
        i_in = bus_current(m, phi, 1.0)
        hand, dc = hand_ms(TH, [one(m, phi)])
        worst_diff = max(worst_diff, abs(i_in.std() - hand) / hand)
        worst_dc = max(worst_dc, abs(i_in.mean() - 0.75 * m * np.cos(phi)), abs(dc - 0.75 * m * np.cos(phi)))
for name, val, tol in ((f"1a. ripple rms, {len(MS) * len(PHIS)} cases, worst disagreement, sim against hand", worst_diff, 0.02),
                       ("1b. steady current against 0.75 x depth x cos(angle), per amp", worst_dc, 0.005)):
    ok = val <= tol
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name:62s} {val:7.2%}  tol {tol:.1%}")
fine_m = np.linspace(0.05, M_MAX, 111)
hand_fine = np.array([hand_ms(TH, [one(m, 0.0)])[0] for m in fine_m])
M_WORST, K_WORST = fine_m[hand_fine.argmax()], hand_fine.max()
print(f"   worst case: depth {M_WORST:.2f}, current in step with voltage: {K_WORST:.3f} A rms per amp of phase peak "
      f"(lesson 09, sine waves: 0.459 at 0.61). Centring does not change it.")
check(f"1c. one bridge at {I_HELD:.0f} A, worst depth", bus_current(M_WORST, 0.0, I_HELD).std(), K_WORST * I_HELD, 0.02, "A rms")
check(f"1d. the same with the {T_DEAD * 1e9:.0f} ns dead time", bus_current(M_WORST, 0.0, I_HELD, dead=True).std(),
      hand_ms(TH, [one(M_WORST, 0.0, I_HELD, dead=True)])[0], 0.02, "A rms")

print("   two bridges on one bus, both at worst depth, 1 A each. The angle between the two motors is swept:")
ANGLES = np.radians(np.arange(0, 360, 15))
wave1 = bus_current(M_WORST, 0.0, 1.0)
table = {}
for label, shift in (("aligned comparison (counters together)", 0.0), ("counters half a period apart", 0.5), ("counters a quarter period apart", 0.25)):
    sim = np.array([(wave1 + bus_current(M_WORST, 0.0, 1.0, angle=a, shift=shift)).std() for a in ANGLES])
    hand = np.array([hand_ms(TH, [one(M_WORST, 0.0), one(M_WORST, 0.0, angle=a)], apart=shift)[0] for a in ANGLES])
    table[label] = (sim, hand)
    check(f"1e. {label}: worst angle", sim.max(), hand.max(), 0.02, "A rms")
    check(f"1f. {label}: all angles alike", rms(sim), rms(hand), 0.02, "A rms")
together, halfp, quarter = (table[k][0] for k in table)
A_WORST = ANGLES[together.argmax()]
print(f"INFO  counters together: the two ripples ADD in full when the motors are at the same angle ({together.max():.3f} = 2 x {K_WORST:.3f}).")
print(f"INFO  averaged over every angle between the motors: {rms(together):.3f}. The angle hardly matters: the ripple is tied to the counters,")
print(f"INFO     not to the motors. Two ripples that had nothing to do with each other would give {K_WORST * np.sqrt(2):.3f}.")
print(f"INFO  counters half a period apart: worst {halfp.max():.3f}. No help: most of the ripple is at twice the switching frequency,")
print(f"INFO     and half a period is one whole turn of that.")
print(f"INFO  counters a QUARTER period apart (dual_top.v): worst {quarter.max():.3f}, {1 - quarter.max() / together.max():.0%} less; "
      f"{quarter.max() / K_WORST:.2f} times one bridge alone")
wave = {i: bus_current(M_WORST, 0.0, i) for i in (I_CONT, I_BURST, I_HELD)}
harsh = {i: bus_current(M_WORST, 0.0, i, dead=True, l_motor=L_MOTOR) for i in (I_CONT, I_BURST, I_HELD)}
for i in wave:
    print(f"INFO  both bridges at {i:.0f} A, in step: {2 * wave[i].std():.1f} A rms into the bus; with dead time and the motor's own ripple "
          f"(16 uH): {2 * harsh[i].std():.1f} A rms")


# --- 2. Where that current goes -----------------------------------------------------------------------------------
def branches(f, lead=True, l_link=L_LINK, l_trace=L_TRACE, esr_cer=ESR_CER, c_cer=C_CER):
    """Impedance of each path. A bridge has its ceramics and its cans; half the bus copper joins it to the middle,
    where the battery lead leaves."""
    w = 2j * PI * f
    z_cer = (esr_cer + w * ESL_CER + 1 / (w * c_cer)) / N_CER
    z_bulk = w * l_trace + (ESR_HYB + w * ESL_BULK + 1 / (w * C_HYB)) / N_BULK
    z_half = (R_LINK + w * l_link) / 2
    z_sup = R_SUPPLY + w * L_LEAD if lead else np.full(np.shape(f), 1e12 + 0j)
    return z_cer, z_bulk, z_half, z_sup


def split(i1, i2, fmax=5e6, **kw):
    """Simulated: every harmonic of both bridges' currents through the network of three junctions (bridge 1, bridge 2,
    the middle), solved as three equations for each frequency."""
    f = np.fft.rfftfreq(N, T[1])
    keep = (f > 0) & (f < fmax)
    s1, s2 = np.fft.rfft(i1 - np.mean(i1))[keep], np.fft.rfft(i2 - np.mean(i2))[keep]
    zc, zb, zh, zs = branches(f[keep], **kw)
    y = np.zeros((keep.sum(), 3, 3), complex)
    y[:, 0, 0] = y[:, 1, 1] = 1 / zc + 1 / zb + 1 / zh
    y[:, 2, 2] = 2 / zh + 1 / zs
    y[:, 0, 2] = y[:, 2, 0] = y[:, 1, 2] = y[:, 2, 1] = -1 / zh
    v = np.linalg.solve(y, np.stack([s1, s2, np.zeros_like(s1)], axis=1)[:, :, None])[:, :, 0]

    def back(x):
        full = np.zeros(N // 2 + 1, complex)
        full[keep] = x
        return np.fft.irfft(full, N)
    return {"bulk1": back(v[:, 0] / zb), "bulk2": back(v[:, 1] / zb), "cer1": back(v[:, 0] / zc), "cer2": back(v[:, 1] / zc),
            "lead": back(v[:, 2] / zs), "link": back((v[:, 1] - v[:, 2]) / zh), "v1": back(v[:, 0]), "v2": back(v[:, 1])}


def split_hand(i1, i2, f_tone, in_step):
    """Hand: all the ripple as one tone. Split the two currents into a part the bridges share and a part in which
    they differ. The shared part sees, at each bridge, its capacitors beside (half the bus copper + twice the lead).
    The differing part sees its capacitors beside half the bus copper alone: the middle does not move.
    in_step: the two ripples rise and fall together (motors at the same angle); otherwise one of them is zero."""
    zc, zb, zh, zs = branches(np.array([f_tone]))
    zc, zb, zh, zs = zc[0], zb[0], zh[0], zs[0]
    par = lambda *z: 1 / sum(1 / x for x in z)
    shared, differ = ((i1 + i2) / 2, (i2 - i1) / 2) if in_step else (i2 / 2, i2 / 2)
    z_shared, z_differ = par(zc, zb, zh + 2 * zs), par(zc, zb, zh)
    v2, v1 = shared * z_shared + differ * z_differ, shared * z_shared - differ * z_differ
    return abs(v1 / zb), abs(v2 / zb), abs(2 * shared * z_shared / (zh + 2 * zs)), abs(v2)


spec = np.abs(np.fft.rfft(wave[I_CONT] - wave[I_CONT].mean())) * np.sqrt(2) / N
freq = np.fft.rfftfreq(N, T[1])
bands = [np.sqrt((spec[(freq > (k - 0.5) * FSW) & (freq < (k + 0.5) * FSW)] ** 2).sum()) for k in range(1, 9)]
F_TONE = FSW * (1 + int(np.argmax(bands)))
F_SLOW = 200e3
print("\n2. How the ripple divides between the two bridges' capacitors and the battery lead")
print("   A consistency check, not evidence (as lesson 09 says of its own): both sides use the same impedances,")
print("   the hand side at one frequency by series and parallel sums, the simulation at every harmonic by solving the network.")
print("   share of the ripple's power near each multiple of 20 kHz: "
      + ", ".join(f"{k}x {(b / wave[I_CONT].std()) ** 2:.0%}" for k, b in enumerate(bands[:4], 1))
      + f". The hand method puts it all at {F_TONE / 1e3:.0f} kHz.")
print(f"   ASSUMED: battery lead {LEAD_LEN * 100:.0f} cm of twin 16 mm2 wire, {L_LEAD * 1e9:.0f} nH by formula; battery, lead and fuse {R_SUPPLY * 1e3:.1f} mOhm;")
print(f"   bus copper between the two rows of cans {L_LINK * 1e9:.1f} nH and {R_LINK * 1e3:.1f} mOhm by formula; cans to their half-bridges {L_TRACE * 1e9:.0f} nH")

zero = np.zeros(N)
CASES = {      # name: (bridge 1's current, bridge 2's, the two in step?)
    f"both at {I_CONT:.0f} A, motors at the same angle": (wave[I_CONT], wave[I_CONT], True),
    f"bridge 2 alone at {I_BURST:.0f} A, bridge 1 idle": (zero, wave[I_BURST], False),
}
for label, (i1, i2, in_step) in CASES.items():
    sim = split(i1, i2, fmax=F_SLOW)
    h1, h2, hs, hv = split_hand(i1.std(), i2.std(), F_TONE, in_step)
    print(f"   {label}, harmonics up to {F_SLOW / 1e3:.0f} kHz:")
    check("   2a. bridge 2's own cans, all together", rms(sim["bulk2"]), h2, 0.15, "A rms")
    check("   2b. bridge 1's cans, all together", rms(sim["bulk1"]), h1, 0.15, "A rms")
    check("   2c. battery lead (ripple only)", rms(sim["lead"]), hs, 0.25, "A rms")
    check("   2d. bus ripple at bridge 2", rms(sim["v2"]), hv, 0.25, "V rms")
    full = split(i1, i2)
    print(f"INFO     every harmonic to 5 MHz: bridge 2's cans {rms(full['bulk2']):.2f} A, bridge 1's {rms(full['bulk1']):.2f} A, "
          f"lead {rms(full['lead']):.2f} A, ceramics at bridge 2 {rms(full['cer2']):.2f} A, bus {np.ptp(full['v2']):.1f} V peak to peak")
alone = split(zero, wave[I_BURST])
share = rms(alone["bulk1"]) / (rms(alone["bulk1"]) + rms(alone["bulk2"]))
print(f"INFO  one bridge running alone: the idle bridge's cans take {share:.0%} of the work (half would be perfect sharing).")
far = split(zero, wave[I_BURST], l_link=5 * L_LINK)
print(f"INFO     if the bus copper between them were five times worse ({5 * L_LINK * 1e9:.0f} nH): "
      f"{rms(far['bulk1']) / (rms(far['bulk1']) + rms(far['bulk2'])):.0%}, and bridge 2's cans carry {rms(far['bulk2']) / N_BULK:.2f} A each, not {rms(alone['bulk2']) / N_BULK:.2f}")

# --- 3. Resonances --------------------------------------------------------------------------------------------------
print("\n3. Resonances (frequencies where two parts trade energy and the ripple grows)")
f_scan = np.logspace(3, 7, 40001)
f_res = lambda l, c: 1 / (2 * PI * np.sqrt(l * c))


def seen(mode, **kw):
    """Impedance bridge 2 works into, for the part the bridges share ("shared") or the part in which they differ."""
    zc, zb, zh, zs = branches(f_scan, **kw)
    return np.abs(1 / (1 / zc + 1 / zb + 1 / (zh + 2 * zs if mode == "shared" else zh)))


def peak_between(z, lo, hi):
    sel = (f_scan > lo) & (f_scan < hi)
    return f_scan[sel][np.argmax(z[sel])], z[sel].max()


# 3a. each bridge's ceramics against the copper to its own cans (lesson 09's 620 kHz).
l_path = L_TRACE + ESL_BULK / N_BULK + ESL_CER / N_CER
f1, z1 = peak_between(seen("shared"), 2e5, 5e6)
check("3a. a bridge's ceramics with the copper to its cans", f1 / 1e3, f_res(l_path, N_CER * C_CER) / 1e3, 0.10, "kHz")
q1 = np.sqrt(l_path / (N_CER * C_CER)) / (ESR_CER / N_CER + ESR_HYB / N_BULK)
print(f"INFO     {f1 / FSW:.0f} times 20 kHz; impedance peaks at {z1:.3f} ohm; sharpness (Q) by hand {q1:.1f}. Unchanged from lesson 09: each bridge has its own.")
# 3b. NEW: one bridge's cans against the other's, through the bus copper between them.
c_bank = N_BULK * C_HYB
l_loop = L_LINK + 2 * (L_TRACE + ESL_BULK / N_BULK)
r_loop = R_LINK + 2 * ESR_HYB / N_BULK
f2, q2 = f_res(l_loop, c_bank / 2), np.sqrt(l_loop / (c_bank / 2)) / r_loop
print(f"INFO  3b. NEW: one bridge's cans against the other's, round the bus copper: {f2 / 1e3:.0f} kHz by hand, Q {q2:.2f} "
      f"({'under 0.5: no ringing' if q2 < 0.5 else 'over 0.5: it can ring a little'})")
print(f"INFO     that is {f2 / FSW:.1f} times 20 kHz, near the third multiple, which carries {(bands[2] / wave[I_CONT].std()) ** 2:.0%} of the ripple's power. It is only")
print("INFO     pushed when the two bridges differ, and it is inside the 'every harmonic' figures of part 2. No hand check of its size.")
# 3c. all the cans against the battery lead.
for length in (LEAD_LEN, 1.0, 3.0):
    l = L_LEAD * length / LEAD_LEN
    f3, q3 = f_res(l, N_CH * c_bank), np.sqrt(l / (N_CH * c_bank)) / (R_SUPPLY + ESR_HYB / (N_CH * N_BULK))
    print(f"INFO  3c. all {N_CH * N_BULK} cans with a {length:.1f} m lead ({l * 1e9:.0f} nH): {f3 / 1e3:.1f} kHz by hand, Q {q3:.2f} (under 0.5 means no ringing)")
loop = np.abs(R_SUPPLY + 2j * PI * f_scan * L_LEAD + branches(f_scan)[2] / 2 + branches(f_scan)[1] / N_CH)   # lead, bus copper, all the cans
check("3c. the loop of lead and all cans: where its impedance is least", peak_between(1 / loop, 1e3, 1e5)[0] / 1e3,
      f_res(L_LEAD, N_CH * c_bank) / 1e3, 0.05, "kHz")

# --- 4. Heating of the cans against the rating ------------------------------------------------------------------------
print("\n4. Current in each can against the provisional ripple allowance (TDK B40910 p9, frequency factor assumed)")
LIMIT = RATING_HYB * FACTOR_HYB
print(f"   {RATING_HYB} A at 100 kHz and 125 C, times {FACTOR_HYB} for 20 to 40 kHz = {LIMIT:.2f} A each, all day")


def per_can(i1, i2, **kw):
    out = split(i1, i2, **kw)
    return max(rms(out["bulk1"]), rms(out["bulk2"])) / N_BULK


p30 = per_can(wave[I_CONT], wave[I_CONT])
verdict(f"both at {I_CONT:.0f} A all day, motors at the same angle, per can", p30, LIMIT, "A rms")
p30h = per_can(harsh[I_CONT], harsh[I_CONT], lead=False)
# Continuous alignment remains a failed stress condition wherever over
# budget. The hardware now latches both channels off on either wrong
# peak, with a one-period detection interval. See test_interleave.py.
verdict("alignment fault sustained, dead time and ripple, no lead", p30h, LIMIT, "A rms", must_pass=False)
print(f"INFO  one aligned period at this RMS deposits {1e6*p30h**2*ESR_HYB/FSW:.2f} uJ per can. "
      "Illustration only, excludes current decay and the fault transient.")

def spectrum_sweep(c_cer):
    """Use symmetry of the lead-open network and Parseval to check both banks."""
    freq = np.fft.rfftfreq(N, T[1])
    keep = (freq > 0) & (freq < 5e6)
    zc, zb, zh, _ = branches(freq[keep], lead=False, c_cer=c_cer)
    # Common mode sees only the local capacitors. Opposite excitation
    # puts the centre of the symmetric link at virtual ground.
    same = 1 / (1 + zb / zc)
    diff = 1 / (1 + zb / zc + zb / zh)
    near, far = (same + diff) / 2, (same - diff) / 2

    def spec(m, phi, amps, angle, shift, speed=1):
        cur = bus_current(m, phi, amps, angle, shift, True, L_MOTOR, speed)
        return np.fft.rfft(cur)[keep] * np.sqrt(2) / (N * N_BULK)

    def mag(z):
        return np.sqrt(np.sum(np.abs(z)**2, axis=-1))

    depths = [.2, .4, M_WORST, .6, .8, 1., M_MAX]
    modes = [(m, phi, I_CONT) for m in depths for phi in (0., PI, PI/2, -PI/2)]
    modes += [(M_WORST, 0., I_CONT / 2), (0., 0., 0.)]
    a = np.stack([spec(*point, 0., 0.) for point in modes])
    aligned = per_can(harsh[I_CONT], harsh[I_CONT], lead=False, c_cer=c_cer)
    print(f"INFO  {c_cer*1e6:.2f} uF per ceramic, aligned {aligned:.3f} A vs {LIMIT:.2f} A "
          f"({'FAIL if sustained' if aligned>LIMIT else 'within budget'})")
    check("4c. aligned, independent modal solve vs three-node solve",
          mag(same * a[modes.index((M_WORST, 0., I_CONT))]), aligned, 1e-6, "A rms")
    own, cross = near*a, far*a
    # Expand |own + far*b|^2. Avoid a 30 x 12499 array per angle.
    own_ms = mag(own)**2
    cross_ms = mag(cross)**2
    own_dot = (own.conj()*far).copy()
    cross_dot = (cross.conj()*near).copy()
    worst = 0
    count = 0
    for point in modes:
        for angle in ANGLES if point[2] else [0.]:
            for speed in (1, 2) if point[2] else (1,):
                b = spec(*point, angle, .25, speed)
                ms = np.array([own_ms + mag(far*b)**2 + 2*(own_dot @ b).real,
                               cross_ms + mag(near*b)**2 + 2*(cross_dot @ b).real])
                banks = np.sqrt(np.maximum(ms, 0))
                count += len(a)
                if banks.max() > worst:
                    bank, j = np.unravel_index(banks.argmax(), banks.shape)
                    worst = banks.max()
                    case = modes[j], point, angle, speed, bank
    first, second, angle, speed, bank = case
    ref = per_can(bus_current(*first, dead=True, l_motor=L_MOTOR),
                  bus_current(*second, angle, .25, True, L_MOTOR, speed), lead=False, c_cer=c_cer)
    check("4d. worst sampled stagger, modal vs three-node solve", worst, ref, 1e-6, "A rms")
    print(f"INFO  {count} pairs, depth / current lag (rad) / A peak: {tuple(map(float,first))}, {tuple(map(float,second))}, "
          f"400 and {speed*400} Hz, offset {np.degrees(angle):.0f} deg, bank {bank+1}")
    return worst


p_stagger = max(spectrum_sweep(c) for c in (.65e-6, C_CER, .30e-6))
verdict("quarter-period stagger with dead time and ripple, open lead", p_stagger, LIMIT, "A rms")

p_one = per_can(zero, wave[I_CONT])
print(f"INFO  one bridge alone at {I_CONT:.0f} A: {p_one:.2f} A in each of its own cans. Lesson 09 had 2.47 A: the other bridge's cans now help.")
# The largest current both bridges may hold all day, as far as the cans go: scale the 30 A case (the network is linear).
i_all_day = I_CONT * LIMIT / p_stagger
print(f"INFO  linear extrapolation of worst stagger sample {i_all_day:.0f} A, no rating inferred")
print(f"INFO  so at {I_CONT:.0f} A a can that takes more than {LIMIT / p_stagger:.2f} times its even share is over this budget. Sharing between cans is not modelled.")
heat = lambda a: a * a * ESR_HYB
base = heat(p30)
for name, i1, i2 in ((f"bridge 1 at {I_CONT:.0f} A, bridge 2 at {I_BURST:.0f} A (lesson 15's run)", wave[I_CONT], wave[I_BURST]),
                     (f"both at {I_BURST:.0f} A", wave[I_BURST], wave[I_BURST]),
                     (f"both at {I_HELD:.0f} A, the most the board holds", wave[I_HELD], wave[I_HELD])):
    a = per_can(i1, i2)
    rise = (heat(a) - base) * T_BURST / HEAT_CAP_CAN
    verdict(f"{name}: per can (over is allowed for seconds)", a, LIMIT, "A rms", must_pass=False)
    verdict(f"   for {T_BURST:.0f} s: extra warming of a can (assumed {HEAT_CAP_CAN:.0f} J/K), {heat(a):.2f} W against {base:.2f} W", rise, 5.0, "K")
    print(f"INFO     by this sum it would take {5.0 * HEAT_CAP_CAN / (heat(a) - base):.0f} s to warm a can 5 K, if it lost no heat")
# Hand figure for the heat: the can's share of the ripple squared, times its resistance.
hand_a = split_hand(wave[I_HELD].std(), wave[I_HELD].std(), F_TONE, True)[1] / N_BULK
check(f"4a. heat in one can, both at {I_HELD:.0f} A (harmonics to 200 kHz)", heat(per_can(wave[I_HELD], wave[I_HELD], fmax=F_SLOW)), heat(hand_a), 0.30, "W")
# With the counters a quarter period apart (dual_top.v). The part of the ripple the two bridges then have
# against each other runs from one to the other through the bus copper, and through neither's cans.
def apart_per_can(fmax):
    return max(max(rms(o["bulk1"]), rms(o["bulk2"])) / N_BULK
               for o in (split(wave1, bus_current(M_WORST, 0.0, 1.0, angle=a, shift=0.25), fmax=fmax) for a in ANGLES[::2]))


worst_apart = apart_per_can(5e6)
# Hand: two parts. The 40 kHz tone is now equal and opposite in the two bridges (a quarter period is half a turn of
# it): it sees each bridge's cans beside half the bus copper. What is left when the two are added (part 1) is
# shared evenly by all the cans. The two parts are at different frequencies, so their squares add.
zc_, zb_, zh_, _ = (z[0] for z in branches(np.array([F_TONE])))
opposite = bands[1] / I_CONT * abs(1 / (1 / zc_ + 1 / zb_ + 1 / zh_) / zb_) / N_BULK
hand_apart = float(np.hypot(opposite, quarter.max() / (N_CH * N_BULK)))
check("4b. counters a quarter period apart: per can, per amp (to 200 kHz)", apart_per_can(F_SLOW), hand_apart, 0.30, "A rms")
print(f"INFO     with every harmonic to 5 MHz it is {worst_apart:.3f}: the rest is each bridge's own local resonance, which moving the counters does not cancel")
print(f"INFO  with the counters a quarter period apart: {worst_apart * I_CONT:.2f} A per can at {I_CONT:.0f} A (worst angle), "
      f"{worst_apart * I_HELD:.2f} A at {I_HELD:.0f} A; all day both could hold about {LIMIT / worst_apart:.0f} A as far as the cans go")

# --- 5. The bus voltage: ripple against the trip and the cans' voltage rating -----------------------------------------
print("\n5. Bus voltage with the ripple on top")
out = split(harsh[I_HELD], harsh[I_HELD])
pk = max(np.abs(out["v1"]).max(), np.abs(out["v2"]).max())
hand_pk = np.sqrt(2) * split_hand(wave[I_HELD].std(), wave[I_HELD].std(), F_TONE, True)[3]
print(f"INFO  both at {I_HELD:.0f} A: the bus swings {pk:.1f} V either side of its average (one tone by hand: {hand_pk:.1f} V; the rest is the local resonance)")
v_brake = VBUS + N_CH * I_BACK * R_BATTERY
print(f"   braking: {N_CH} x {I_BACK} A back into {R_BATTERY} ohm lifts the bus to {v_brake:.1f} V by hand (lesson 15 measured 52.2 V with one channel braking)")
verdict(f"braking bus plus the {I_HELD:.0f} A ripple's peak, under the {V_TRIP} V trip", v_brake + pk, V_TRIP, "V")
verdict(f"the trip level plus that peak, under the cans' {V_HYB:.0f} V", V_TRIP + pk, V_HYB, "V")
for c in (.65e-6, C_CER, .30e-6):
    for shift in (0., .25):
        trial = split(harsh[I_HELD], bus_current(M_WORST,0.,I_HELD,shift=shift,dead=True,l_motor=L_MOTOR),
                      c_cer=c,lead=False)
        peak = max(np.max(np.abs(trial[key])) for key in ("v1","v2"))
        verdict(f"{c*1e6:.2f} uF, stagger {shift:.2f}, brake + open lead ripple", v_brake+peak, V_TRIP, "V")
low = split(harsh[I_HELD], harsh[I_HELD], esr_cer=0.005)
tight = split(harsh[I_HELD], harsh[I_HELD], l_trace=2e-9)
print(f"INFO  that peak is as good as its guesses: {np.abs(low['v2']).max():.1f} V if the ceramics' resistance at resonance is 5 mOhm, not 35; "
      f"{np.abs(tight['v2']).max():.1f} V if the copper to the cans is 2 nH, not 10")
print(f"INFO  the trip has {V_TRIP - v_brake:.1f} V above the braking bus; the peak may be {(V_TRIP - v_brake) / pk:.1f} times what is worked out here")

# --- Plot ----------------------------------------------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
for label, (sim, hand) in table.items():
    line, = ax1.plot(np.degrees(ANGLES), hand, label=f"{label} (hand)")
    ax1.plot(np.degrees(ANGLES), sim, "o", color=line.get_color())
ax1.axhline(K_WORST, color="gray", ls=":", lw=1)
ax1.text(2, K_WORST + 0.01, "one bridge alone", fontsize=8, color="gray")
ax1.set(xlabel="angle between the two motors (degrees)", ylabel="ripple into the bus, A rms per amp of phase peak",
        title="Two bridges on one bus (dots: simulated)", ylim=(0, 1.0))
ax1.legend(fontsize=8)
amps = np.linspace(0, I_TRIP, 50)
ax2.plot(amps, amps * p30 / I_CONT, label="counters together, motors at the same angle (aligned comparison)")
ax2.plot(amps, amps * worst_apart, label="counters a quarter period apart, worst angle (dual_top.v)")
ax2.axhline(LIMIT, color="red", ls="--", lw=1, label=f"provisional budget, {LIMIT:.2f} A")
for i in (I_CONT, I_BURST, I_HELD):
    ax2.axvline(i, color="gray", lw=0.5, ls=":")
ax2.set(xlabel="phase current in BOTH bridges, A peak (dotted: 30, 60, 76 A)", ylabel="current in each can, A rms",
        title="Each of the twelve main cans against its rating")
ax2.legend(fontsize=8)
fig.tight_layout()
fig.savefig(HERE / "dual_bus_capacitors.png", dpi=100)

print()
print("ALL PASS" if all(results) else "SOMETHING FAILED")
sys.exit(0 if all(results) else 1)
