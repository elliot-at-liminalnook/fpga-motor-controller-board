#!/usr/bin/env python3
"""How long from sampling the motor currents to new PWM values, and how stale is each reading? A hand calculation.

board/channel/fpga-plan.md, step 2. The FPGA sits beside the converter, so nothing here crosses the isolators.

Sources (PDF pages):
  ADC   TI ADS7038, SBAS979C. Its timing tables are given at AVDD = 5 V; this board runs it at 3.3 V. Unverified at 3.3 V.
  AMP   TI INA240, SBOS662C (the A1, gain 20)
  The filter values are circuit.py's (decisions.md, 8). The motor is the ODrive D5065 (docs/system-map.md).
Figures marked [proposal] are choices made here, not yet in any design. [graph] was read off a datasheet picture.

Not covered: the FPGA's own pin delays against the converter's data-valid time (16 ns, ADC page 7); the converter's
behaviour at 3.3 V; a measurement of any of this.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# ---- converter (ADC)
T_CONV_MAX = 600e-9        # s, conversion time, most (page 7)
T_CYCLE_MIN = 1e-6         # s, one reading at the least: 1000 kSPS (page 6)
T_CS_HIGH_MIN = 200e-9     # s (page 6)
SCLK_MAX = 60e6            # Hz (page 6)
FRAME_CLOCKS = 12          # clocks for one 12-bit result (pages 18, 19)
# "On-the-fly" mode (page 26): the first 5 bits sent in a frame pick the NEXT input; that input is sampled when chip
# select rises at the end of the frame, and its result comes out in the frame after. One input at a time: the part
# has one multiplexer and one converter (pages 13, 14), so ONE part never samples two inputs at the same instant.
# Two parts sharing a chip select do.
# ---- amplifier (AMP), page 5
AMP_BANDWIDTH = 400e3      # Hz, typical, all gains
AMP_EDGE_UPSET = 2e-6      # s for the output to recover after a PWM edge                       [graph: figures 7-21, 7-22, page 9]
T_ACQ_MIN = 300e-9         # s the converter must look at its input before sampling (ADC page 6)
# ---- filter between amplifier and converter (circuit.py)
R_FILTER, C_FAST, C_SLOW = 1e3, 1e-9, 1e-9 + 15e-9
# ---- motor and bus
V_BUS, R, L, I_PEAK = 50.4, 0.039, 16e-6, 60.0
# ---- the FPGA's side                                                                         [proposal]
CLK = 36e6                 # Hz, as the trial build
SCLK_DIV = 2               # converter clock = CLK / 2 = 18 MHz
CS_HIGH_CLOCKS = 22        # 611 ns: no shorter than the conversion, to be safe; the datasheet asks only for 200 ns
SUM_STEPS = 66             # steps of the current-loop sum (fpga/trial)
T_PWM = 50e-6

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


us = 1e6
print("Loop timing: from the sampling instant to new PWM values (hand calculation)")
frame = FRAME_CLOCKS * SCLK_DIV / CLK
cs_high = CS_HIGH_CLOCKS / CLK
cycle = frame + cs_high
report(CLK / SCLK_DIV <= SCLK_MAX and cs_high >= max(T_CS_HIGH_MIN, T_CONV_MAX) and cycle >= T_CYCLE_MIN,
       f"converter limits: clock {CLK / SCLK_DIV / 1e6:.0f} MHz (at most {SCLK_MAX / 1e6:.0f}); chip select high {cs_high * 1e9:.0f} ns (conversion takes up to {T_CONV_MAX * 1e9:.0f}); "
       f"one reading every {cycle * us:.2f} us (no faster than {T_CYCLE_MIN * us:.0f})")
# Two converters share one chip select (the owner's choice, 2026-11-28): A on one and B on the other are sampled at
# the same instant, 0, the PWM counter's top. C is read by the first converter one cycle later, as a cross-check
# only: the loop uses C = -(A + B). Each result comes out in the frame after its sample.
ab_in = cs_high + frame
last_in = cycle + cs_high + frame
total = last_in + (SUM_STEPS + 2) / CLK
print(f"        A and B sampled together at 0, their results in at {ab_in * us:.2f} us; C (cross-check) sampled at {cycle * us:.2f} us, in at {last_in * us:.2f} us; "
      f"the sum takes {SUM_STEPS + 2} clocks = {(SUM_STEPS + 2) / CLK * us:.2f} us")
report(total <= T_PWM / 4, f"new PWM values ready {total * us:.1f} us after the sampling instant; they are used from the next valley, {T_PWM / 2 * us:.0f} us after it. "
       f"Allowed here: a quarter period, {T_PWM / 4 * us:.1f} us, so half the wait is spare")
found = re.search(r"reg \[(\d+):0\] oh;", open(os.path.join(HERE, "trial", "rtl", "foc_core.v")).read())
report(found and int(found.group(1)) + 1 == SUM_STEPS, f"the sum's length used here ({SUM_STEPS} steps) is the trial design's ({int(found.group(1)) + 1 if found else '?'}); trial/check.py times it in simulation")

print("How stale and how uneven the readings are")
# A PWM edge upsets the amplifier for a while. The nearest edge to the top of the counter is (1 - duty) x half a period away.
clear = AMP_EDGE_UPSET + R_FILTER * C_FAST + T_ACQ_MIN
duty_max = 1 - clear / (T_PWM / 2)
duty_check = 1 - (clear + cycle) / (T_PWM / 2)
print(f"        a switching edge upsets the amplifier for about {AMP_EDGE_UPSET * us:.0f} us [graph]; with the fast filter and the converter's {T_ACQ_MIN * 1e9:.0f} ns look "
      f"that is {clear * us:.1f} us to keep clear: sampling at the top of the counter works up to a duty of about {100 * duty_max:.0f} % "
      f"({100 * duty_check:.0f} % if the cross-check reading of C is to be clean too)")
# While the PWM counter is near its top all three phases are tied to the same rail, so each current slides at
# (back-EMF + I x R) / L. Back-EMF is the voltage the turning motor makes; at a duty of d its peak is about
# d x V_BUS / sqrt 3. The slide lasts as long as the phases stay tied, which is why the duty limit above is used.
slope_still = I_PEAK * R / L
slope_fast = (duty_max * V_BUS / math.sqrt(3) + I_PEAK * R) / L
lag = 1 / (2 * math.pi * AMP_BANDWIDTH) + R_FILTER * C_FAST
print(f"        slopes: held still {I_PEAK:.0f} A x {R * 1e3:.0f} mohm / {L * us:.0f} uH = {slope_still / us:.2f} A/us; "
      f"at {100 * duty_max:.0f} % duty ({duty_max * V_BUS / math.sqrt(3):.1f} V + {I_PEAK * R:.1f} V) / {L * us:.0f} uH = {slope_fast / us:.2f} A/us")
print(f"        fast filter: every reading lags the current by {1 / (2 * math.pi * AMP_BANDWIDTH) * us:.1f} us (amplifier) + {R_FILTER * C_FAST * us:.0f} us (filter) = {lag * us:.1f} us: "
      f"{slope_still * lag:.1f} A held still, {slope_fast * lag:.1f} A at speed. The same for all three, so sampling {lag * us:.1f} us late removes it")
print(f"        slow filter ({R_FILTER * C_SLOW * us:.0f} us): longer than the time the phases stay tied at speed, so it smears the ripple; not for this loop")
SENSE_LIMIT = 5.0          # A: how far A + B + C may be from zero before it counts as a fault (fpga/trial)   [placeholder]
print(f"        A and B: sampled by one shared chip-select edge, so no time apart by design. How far apart two chips really sample is not in the datasheet pages read: unverified")
print(f"        before this choice (one converter, A then B then C) they were {slope_fast * cycle:.1f} and {slope_fast * 2 * cycle:.1f} A apart at speed")
late = slope_fast * cycle
report(late <= 0.5 * SENSE_LIMIT, f"the cross-check: C is read {cycle * us:.2f} us after A and B, so at speed A + B + C is off zero by up to {late:.1f} A with nothing wrong; "
       f"that is within half the {SENSE_LIMIT:.0f} A fault limit")
sys.exit(0 if ok else 1)
