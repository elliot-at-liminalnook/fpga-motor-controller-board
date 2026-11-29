#!/usr/bin/env python3
"""Appendage board: the arithmetic behind architecture.md.

Each figure is worked out two ways where that is possible, and the two
are compared. Lines marked FINDING report something that does not fit;
they are results, not failures. The script exits non-zero if a PASS
line fails. Run from the project root: python3 board/appendage/budget.py
"""
import math
import sys

ok = True


def check(name, a, b, tol, unit=""):
    """Two ways of getting the same number must agree within tol."""
    global ok
    diff = abs(a - b) / abs(b)
    good = diff <= tol
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}: {a:.4g} against {b:.4g} {unit} "
          f"(difference {100 * diff:.2f} %, tolerance {100 * tol:.0f} %)")


def limit(name, value, lim, unit="", below=True):
    """A figure must stay on the right side of a limit."""
    global ok
    good = value <= lim if below else value >= lim
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}: {value:.4g} {unit}, "
          f"{'at most' if below else 'at least'} {lim:.4g}")


# --- Figures and where each comes from ---------------------------------
V_FULL = 50.4          # V, 12 cells full                [board/features.md row N]
I_CONT, I_PEAK = 30.0, 60.0   # A, phase current amplitude  [features.md row O]
N_CH = 4               # channels on the board           [features.md row L]
V_CEILING = 75.0       # V, gate driver recommended max  [board/STATUS.md]
SLEW_LIMIT = 2.0       # V/us on VDRAIN                  [DRV8353 SLVSDY6A page 10]
RDS_COOL, HOT = 4.9e-3, 1.75  # ohm max, rise at 125 C   [board/channel/README.md, Heat]
C_CH = 6 * 100e-6 + 6 * 1.0e-6  # F per channel: lesson 09's proposed set [sim/09 run.py]
L_LEAD = 4e-7 * (math.log(6 / 0.89) + 0.25) * 0.30  # H, lesson 09's assumed lead
R_SUPPLY = 0.05        # ohm, battery plus lead: assumed, as lesson 09
V_DIODE = 0.7          # V, a silicon diode's drop: ASSUMED, general figure
FPGA_IO = 75           # "General IO 75": Sipeed wiki, Tang Primer 25K page
RHO_CU = 1.72e-8 * (1 + 0.0039 * 60)  # ohm.m at 80 C: general figures, assumed
T_CU = 35e-6           # m, "1 oz" copper: ASSUMED, on every layer

print("== 1. FPGA pins ==")
HEADER = ["+3V3_F", "GND_F", "PWM_AH_F", "PWM_AL_F", "PWM_BH_F", "PWM_BL_F", "PWM_CH_F",
          "PWM_CL_F", "EN_F", "nFAULT_F", "SCLK_F", "MOSI_F", "MISO_F", "CS_DRV_F",
          "CS_ADC_F", "CS_ADC2_F", "PHASE_FILTER_F", "CURR_FILTER_F", "GND_F", "GND_F"]
signals = [n for n in HEADER if not n.startswith(("GND", "+3V3"))]
check("1a. signals on the channel header, counted against listed", len(signals), 6 + 2 + 3 + 3 + 2, 0.0)
ENC, LIMIT, BRAKE = 2 * 3, 1, 1          # two encoders of 3 wires, limit switch, holding brake
BOARD = {"CAN": 2, "identity chip": 2, "stop line: read and request": 2,
         "status lights": 3, "power switch, bus good, brake resistor on": 3}


def need(n, scheme):
    per = len(signals) + ENC + LIMIT + BRAKE
    shared = sum(BOARD.values())
    if scheme >= 1:      # SCLK and MOSI shared by all channels
        per -= 2; shared += 2
    if scheme >= 2:      # slow signals through a 4-wire expander: limit, brake, filters, lights, power status
        per -= LIMIT + BRAKE + 2
        shared += 4 - BOARD["status lights"] - BOARD["power switch, bus good, brake resistor on"]
    if scheme >= 3:      # three switch commands per channel, not six
        per -= 3
    return n * per + shared


NAMES = ["A. every signal on its own pin", "B. A with SCLK and MOSI shared",
         "C. B with slow signals through an expander", "D. C with three switch commands per channel"]
for n in (4, 3):
    for s, name in enumerate(NAMES):
        v = need(n, s)
        print(f"{'FITS   ' if v <= FPGA_IO else 'FINDING'}  {n} channels, {name}: {v} pins of {FPGA_IO}"
              + ("" if v <= FPGA_IO else f" ({v - FPGA_IO} too many)"))
check("1b. scheme A, 4 channels, added up by hand", need(4, 0), 4 * (16 + 6 + 1 + 1) + 12, 0.0)
limit("1c. scheme D, 4 channels (the only one that fits)", need(4, 3), FPGA_IO, "pins")

print("== 2. Power entry ==")
K = 1.5 / math.sqrt(3)   # battery amps per amp of phase amplitude, at most
p_max = 1.5 * (V_FULL / math.sqrt(3)) * I_CONT
check("2a. battery current per channel at 30 A, from power against from the ratio", p_max / V_FULL, K * I_CONT, 0.001, "A")
i_cont, i_peak = N_CH * K * I_CONT, N_CH * K * I_PEAK
print(f"INFO  four channels: {i_cont:.0f} A all day, {i_peak:.0f} A for 2 s; crude sum of phase amplitudes {N_CH * I_CONT:.0f} A")
print(f"INFO  a diode at {N_CH * I_CONT:.0f} A: {V_DIODE * N_CH * I_CONT:.0f} W; at {i_cont:.0f} A: {V_DIODE * i_cont:.0f} W")
for n in (4, 6):
    r = RDS_COOL * HOT / n
    print(f"INFO  {n} MOSFETs side by side, hot: {1e3 * r:.2f} mOhm, {i_cont**2 * r:.1f} W at {i_cont:.0f} A, "
          f"{i_cont**2 * r / n:.1f} W each; {N_CH * I_CONT:.0f} A: {(N_CH * I_CONT)**2 * r:.1f} W")
C_BUS = N_CH * C_CH
z0 = math.sqrt(L_LEAD / C_BUS)
i_ring = V_FULL / z0
print(f"INFO  bus capacitance {1e6 * C_BUS:.0f} uF, lead {1e9 * L_LEAD:.0f} nH, ringing impedance {1e3 * z0:.1f} mOhm")
print(f"INFO  plug-in with no resistance: {i_ring:.0f} A peak, {i_ring / C_BUS / 1e6:.2f} V/us, bus rings towards {2 * V_FULL:.0f} V")
print(f"INFO  plug-in with {R_SUPPLY} ohm: {V_FULL / R_SUPPLY:.0f} A peak, {V_FULL / R_SUPPLY / C_BUS / 1e6:.2f} V/us")
R_PRE = 100.0
tau = R_PRE * C_BUS
# energy in the resistor two ways: half C V squared, and adding up i^2 R over time
e_hand = 0.5 * C_BUS * V_FULL**2
dt, e_num, v = tau / 20000, 0.0, 0.0
for _ in range(200000):
    i = (V_FULL - v) / R_PRE
    e_num += i * i * R_PRE * dt
    v += i * dt / C_BUS
check("2b. heat in the pre-charge resistor, summed against half C V squared", e_num, e_hand, 0.01, "J")
limit("2c. slew rate on VDRAIN with pre-charge", V_FULL / R_PRE / C_BUS / 1e6, SLEW_LIMIT, "V/us")
print(f"INFO  pre-charge through {R_PRE:.0f} ohm: {V_FULL / R_PRE:.2f} A at first, time constant {tau:.2f} s, wait {5 * tau:.1f} s")

print("== 3. Brake resistor ==")
ON, OFF, TRIP, TOL = 60.0, 56.0, 68.0, 0.03
limit("3a. full battery stays under the switch-off voltage at its lowest", V_FULL, OFF * (1 - TOL), "V")
limit("3b. the over-voltage stop at its highest stays under the ceiling", TRIP * (1 + TOL), V_CEILING, "V")
limit("3c. switch-on at its highest stays under the stop at its lowest", ON * (1 + TOL), TRIP * (1 - TOL), "V")
print(f"INFO  10 A coming back (lesson 04's example) raises this bus at {10 / C_BUS / 1e3:.1f} V/ms (lesson 04, 880 uF: 11.4)")
print(f"INFO  50 A more than the resistor takes: {TRIP} V to {V_CEILING} V in {(V_CEILING - TRIP) * C_BUS / 50 * 1e3:.2f} ms")

print("== 4. Shared supply copper ==")
W, PITCH, LAYERS = 20e-3, 50e-3, 2
r_seg = RHO_CU * PITCH / (W * T_CU * LAYERS)
i1 = K * I_CONT
end = [3 * i1, 2 * i1, 1 * i1]
p_end = 2 * sum(r_seg * i * i for i in end)
p_mid = 2 * 2 * (0.5 * r_seg * (2 * i1)**2 + r_seg * i1**2)
print(f"INFO  one 50 mm stretch, 20 mm wide, two layers of 35 um: {1e3 * r_seg:.3f} mOhm; cross-section {1e6 * W * T_CU * LAYERS:.1f} mm2")
print(f"INFO  entry at one end: {p_end:.1f} W in both rails, {1e3 * r_seg * sum(end):.0f} mV lost per rail, {end[0] / (1e6 * W * T_CU * LAYERS):.0f} A/mm2")
print(f"INFO  entry in the middle: {p_mid:.1f} W in both rails, {2 * i1 / (1e6 * W * T_CU * LAYERS):.0f} A/mm2")
check("4a. middle entry against end entry, heat ratio by hand (1.5 / 14 parts)", p_mid / p_end, (2 * (0.5 * 4 + 1)) / (9 + 4 + 1), 0.001)

print("== 5. Board size ==")
# The channel board (board/channel/layout.py, W and H): 164 by 65 mm since the FPGA block came onto it on 2026-11-28
# (decisions.md, 31); 154 by 65 with the D2PAK MOSFETs (decisions.md, 29); 154 by 50 before.
CHANNEL_W, CHANNEL_H = 164, 65
for name, w, h in (("A. column of four", 30 + CHANNEL_W + 30, 4 * CHANNEL_H), ("B. two by two", 2 * CHANNEL_W + 30, 2 * CHANNEL_H + 30)):
    print(f"INFO  {name}: {w} by {h} mm, {w * h / 100:.0f} cm2")

sys.exit(0 if ok else 1)
