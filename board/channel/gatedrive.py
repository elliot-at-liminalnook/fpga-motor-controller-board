#!/usr/bin/env python3
"""Can the gate driver feed the MOSFETs' gates, and how hot does that make it? A hand calculation.

Every time a MOSFET switches on, the gate driver fills its gate with charge ("gate charge", Qg). The high-side
gates are filled from the driver's charge pump (pin VCP), the low-side ones from its own regulator (pin VGLS).
Each has a limit on the current it can give, and every milliamp it gives is drawn from the battery supply and
mostly turned into heat inside the driver chip, because the supply is at 50 V and a gate needs only 10 V.

The D2PAK MOSFET chosen on 2026-11-27 (../decisions.md, 29) needs about 2.5 times the gate charge of the part
before it, so this was worked out that day. The method and every equation are TI's own: DRV8353 datasheet
SLVSDY6A, section 9.2.1.2 (pages 68, 70 and 71). Figures marked [assumed] have no datasheet behind them.

Not covered: the heat the driver gets from its surroundings beyond the "ambient" figure (the MOSFETs are a few
centimetres away); the board's real thermal resistance, which TI says "is highly dependent on the PCB design"
(page 71); the 3.3 V load, which nobody has added up yet.
"""
import sys

# ---- MOSFET: Infineon IPB027N10N5, Final Data Sheet Rev. 2.4 page 4, table 5 (since 2026-11-30, decisions.md 34)
QG_TYP, QG_MAX = 112e-9, 139e-9      # C, total gate charge to a 10 V gate ("defined by design, not subject to production test")
QG_KTT_MAX = 153e-9                  # C, the CSD19536KTT's maximum (2026-11-27 to 11-30), for comparison (SLPS540C page 3)
QG_OLD_MAX = 62e-9                   # C, the CSD19532Q5B's maximum, for comparison (sim/08, SLPS414B page 3)
# ---- gate driver: TI DRV8353RS, SLVSDY6A
I_PUMP = 25e-3                       # A, what VCP and VGLS can each give with VM at 15 V or more (page 12, the test conditions of VCP/VGLS)
I_VM = 13e-3                         # A, VM operating supply current, maximum, at 48 V (page 12)
I_VDRAIN = 4e-3                      # A, VDRAIN operating supply current, maximum, at 48 V (page 12); not in TI's sum on page 70
THETA_JA = 24.7                      # C/W, junction to ambient, RGZ package (page 11); TI's own example on page 71 uses 26.6
T_WARN_MIN = 130.0                   # C, thermal warning, lowest (page 16); the absolute limit is 150 (page 11)
# ---- this board
V_BUS = 50.4                         # V, 12 cells fully charged; VM, VDRAIN and VIN are all on it (circuit.py)
F_PWM = 20e3                         # Hz                                                          [assumed, placeholder, as thermal.py]
SWITCHING = 3                        # TI's multiplier for sinusoidal drive, all three phases switching (page 68, equation 12)
I_3V3 = 0.100                        # A drawn from the driver's 3.3 V regulator                    [assumed: TI's example, page 71]
EFFICIENCY = 0.86                    # of that regulator                                           [assumed: TI's example, page 71]
T_AMBIENT = 60.0                     # C round the driver, inside the robot                       [assumed: TI's example, page 71]

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def driver(qg, f_pwm=F_PWM):
    """(charge pump current, {part: watts}, junction temperature) by TI's equations 12, 26 to 32."""
    i_gate = SWITCHING * qg * f_pwm                               # eq. 12: each of VCP and VGLS
    watts = {"charge pump (VCP)": i_gate * (V_BUS + V_BUS),       # eq. 26
             "low-side regulator (VGLS)": i_gate * V_BUS,         # eq. 27
             "own supply (VM)": I_VM * V_BUS,                     # eq. 28
             "VDRAIN pin": I_VDRAIN * V_BUS,                      # page 12; TI's sum leaves it out
             "3.3 V regulator": 3.3 * I_3V3 / EFFICIENCY - 3.3 * I_3V3}   # eq. 29, 30
    return i_gate, watts, T_AMBIENT + THETA_JA * sum(watts.values())     # eq. 31, 32


print("Gate drive: the driver's charge pump and its temperature (hand calculation, TI's method)")
for label, qg in (("IPB027N10N5, typical", QG_TYP), ("IPB027N10N5, maximum", QG_MAX), ("CSD19536KTT (until 2026-11-30), maximum", QG_KTT_MAX),
                  ("CSD19532Q5B (until 2026-11-27), maximum", QG_OLD_MAX)):
    i, w, tj = driver(qg)
    print(f"        {label}: {qg * 1e9:.0f} nC -> {i * 1e3:.1f} mA from each of VCP and VGLS; "
          + ", ".join(f"{k} {v:.2f}" for k, v in w.items()) + f" = {sum(w.values()):.2f} W; junction {tj:.0f} C")
i, w, tj = driver(QG_MAX)
report(abs(i - 3 * 139e-9 * 20e3) < 1e-6 and i < I_PUMP,
       f"charge pump: 3 x 139 nC x 20 kHz = 8.3 mA by hand, against the {I_PUMP * 1e3:.0f} mA VCP and VGLS can give: computed {i * 1e3:.1f} mA")
by_hand = 60 + 24.7 * (8.34e-3 * 100.8 + 8.34e-3 * 50.4 + 13e-3 * 50.4 + 4e-3 * 50.4 + 0.054)
report(abs(tj - by_hand) < 0.5, f"by hand: 60 + 24.7 x (8.34 mA x 100.8 V + 8.34 mA x 50.4 V + 13 mA x 50.4 V + 4 mA x 50.4 V + 0.054 W) = {by_hand:.0f} C; computed {tj:.0f} C")
report(tj < T_WARN_MIN, f"driver junction at {F_PWM / 1e3:.0f} kHz, maximum gate charge: {tj:.0f} C, under the lowest thermal-warning point {T_WARN_MIN:.0f} C by {T_WARN_MIN - tj:.0f} C")
f = F_PWM
while driver(QG_MAX, f)[2] < T_WARN_MIN and driver(QG_MAX, f)[0] < I_PUMP:
    f += 1e3
print(f"        The switching frequency could rise to about {(f - 1e3) / 1e3:.0f} kHz before the driver reaches {T_WARN_MIN:.0f} C (or its charge pump its limit),")
print(f"        on these assumptions. For comparison, the old part at 40 kHz: {driver(QG_OLD_MAX, 40e3)[2]:.0f} C.")
print("        Assumed, with no datasheet: 20 kHz, 100 mA from the 3.3 V regulator at 86 %, 60 C round the driver.")
print("        Not covered: the board's real thermal resistance (TI: 'highly dependent on the PCB design', page 71).")
sys.exit(0 if ok else 1)
