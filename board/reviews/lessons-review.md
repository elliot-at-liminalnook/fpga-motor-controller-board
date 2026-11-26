# Review of lessons 03 to 09

Written 2026-11-25 by a reviewer who wrote none of them. Read-only: no
lesson, script or board file was changed. Each `run.py` was run once
(all seven exit 0). The main hand calculations were worked again from
first principles, and cited figures were looked up in the datasheet
text.

**What to take away:** no lesson has a factor-of-two or unit error in
its checked arithmetic. The serious problems are of another kind: two
conclusions that leave out something the robot will actually do (60 A
with the motor held still; current ripple against the overcurrent
trip), several checks that cannot fail, and figures that now differ
between lessons.

"Circular" below means: the hand figure and the simulated figure come
from the same formula or the same inputs, so their agreeing shows only
that the script adds up correctly.

## Findings, worst first

| # | Lesson | What is wrong | How I know | The fix |
|---|---|---|---|---|
| 1 | 06 | **"Use 2 seconds, not 3" holds only while the motor turns.** The burst is worked out with `heat_turning(60)` = 8.28 W per MOSFET. A balancing robot spends its time near standstill, where the lesson's own `heat_still` applies: 60² × 4.9 mΩ × 1.75 × 0.5 = 15.4 W each, shared. | My sum, with the lesson's one-store figures (12.53 °C/W, 3.19 s): steady would be 50 + 15.4 × 12.53 = 243 °C; from the 78 °C start, 125 °C is reached after −3.19 × ln((243−125)/(243−78)) = **1.07 s**; from the held-still 98 °C start, **0.65 s**. The chain model will give about two thirds of those (as 2.1 is to 3.1). If one MOSFET takes it all, less than half again. | Add a "60 A, held still" row to check 3 and to the take-away. STATUS.md's "60 A lasts about 2 seconds" should say "about 2 s turning, under 1 s held still". |
| 2 | 08 | **The 0.7 V trip "clears 60 A ... with 7 % to spare" ignores current ripple.** 7 % is 4.3 A (earliest trip 64.3 A at 150 °C). | Lesson 10's script (in progress) prints "a swing of 12 A inside each PWM period", "60 A peak plus half of a 12 A swing is 66 A". 66 A is above 64.3 A, and the ripple peak lasts far longer than the 4 µs deglitch. Ripple does not appear anywhere in lesson 08, including "does not cover". | Redo the table with 60 A + half the ripple. At 150 °C the next setting, 0.8 V (earliest 73 A, latest 220 A), is the lowest that clears 66 A. Or accept 0.7 V up to about 140 °C and say so. Owner's call; the sentence "clears 60 A up to 150 °C" should go either way. |
| 3 | 06 | **The package heat capacity is higher than solid copper.** `C_PACKAGE = 5e-3 * 6e-3 * 1e-3 * 4.0e6`. The same file gives copper as `COPPER_HEAT = 3.45e6`. A package is silicon, moulding plastic and a thin copper frame; all three are below copper. | The lesson's own table: "every heat capacity x 0.5 ... 1.1 s". Burst time is proportional to this guess. Check 4 already shows the model is too slow: 10 ms pulse, "model reaches 0.099 ... the curve reads about 0.60". | Use a figure no higher than about 2 to 2.5 MJ/m³/°C (assumed, say so), or better, fit the store to datasheet figure 1. Expect the 2.1 s to fall to roughly 1.2 to 1.5 s. |
| 4 | 06 | **Check 4 passes at the one point that cannot fail.** Four points of the datasheet curve are printed; only "1 s pulse, share of 0.8 C/W reached sim 1.000 hand 1.000" is checked. Any single store reaches 1.000 after 1 s. The other three are off by 17×, 6× and 1.5× and are not checked. | Output of `run.py`. | Either check all four (it will fail, which is the honest result) or print it as INFO, not PASS. |
| 5 | 04 | **"Voltage not to pass: 80 V" is the gate driver's absolute maximum, not a working limit.** DRV8353 SLVSDY6A page 10: "Power supply pin voltage (VM) −0.3 80 V"; page 11: recommended 9 to 75 V. STATUS.md and bom.md already use 75 V. | Datasheet text, pages 10 and 11. | Use 75 V: time to reach it (75 − 50.4) × 880 µF / 10 A = **2.16 ms** (not 2.6); energy ½ × 880 µF × (75² − 50.4²) = **1.36 J** (not 1.70); flywheel stopped from **497 rpm** (not 557). |
| 6 | 03, 05 against 10 | **Lessons 03 and 05 treat the slow filter as usable for current. Lesson 10 finds it is not.** 03: "the slow setting suits times when the current changes slowly". 05 check 4 runs the loop on it. Lesson 10's script: "the slow filter setting cannot be used for current on this board. It needs 117 us to settle and a whole PWM period is 50 us." | Low-side shunts carry current only while the low switch is on (decision 3). 03 and 05 feed the filter a continuous signal. | Add one line to 03 and 05 "does not cover" pointing to lesson 10. Lesson 05 check 4 then tests a setting the board cannot use; say so. |
| 7 | 05, 08, datasheet log against 10 | **Full scale of the current reading has two values.** 05: "Full scale: +/-165 A" at gain 20. 08: "at gain 40 the amplifier's output covers ±82.5 A". Lesson 10's script: gain 20 "reads to +/-140 A", gain 40 "stops at +/-70 A" (the amplifier's output stops short of its supply). | Three outputs side by side. | Use lesson 10's 140 A and 70 A in 05, 08 and `board/datasheet-log.md` line 87, once lesson 10 cites its page. Lesson 05 "Things to try" says gain 40 gives ±82 A: same fix. |
| 8 | 08 | **The simulation is circular.** The model's capacitors are made from the datasheet charges ("Gate-to-drain capacitor 174 pF = Qgd / 50 V"), and the hand figure is Qgd / IDRIVE. Rise time 29.95 ns against 29.71 ns shows only that ngspice integrates a constant capacitor. | README, "The simulation" table. | An independent check: the datasheet's own switching times (FET page 3 lists turn-on delay, rise, turn-off delay and fall at a stated gate resistance), predicted by the same hand method. Or TI's own SPICE model of the MOSFET, which needs the owner's permission to download. |
| 9 | 06 | **Checks 0 and 1 are circular.** Check 1 compares a 200 s simulation of a resistor chain with "frame + watts × 12.53". A chain's steady state is the sum of its resistances whatever the capacities. Tolerance 0.1 %, difference 0.00 %. | `run.py` lines under "1. steady". | Keep it as a wiring test and say so, as lesson 04 does for its run 1 ("It tests nothing subtle"). The independent check is datasheet figure 1 (finding 4). |
| 10 | 09 | **Check 2 (where the ripple goes) uses the same impedance formulas on both sides,** and its tolerances sit just above the gaps: "2b ... diff 19.7% tol 25%", "2c ... diff 15.6% tol 25%", "2a diff 9.6% tol 15%". The README is honest about why (one tone against many). | `network()` and `split_hand()` in `run.py`. | It is a consistency check, not evidence. Say so. The conclusion (3.3 A against 0.45 A) does not need it. An independent check would be ngspice on the same three-branch circuit. |
| 11 | 05 | **Tolerance set just above the gap.** "time to reach 63 % sim 145.27 hand 159.15 diff 8.72% (allowed 10.0%)". The script already prints the better hand figure: "with the delay counted by hand: 150.6 us". | Output. | Check against 150.6 µs (gap 3.5 %) with 5 % allowed. Keep 159 µs as the "no delay" figure for information. |
| 12 | 05 | **Check 4 is check 2 printed again** (145.2732 both times). It cannot tell the slow filter from the fast one. The README explains why the number is the same, but it is still listed as a PASS. | Output. | Check the overshoot instead (10.4 % against 2.7 %), or print it as INFO. |
| 13 | 09 | **Panasonic figures could not be verified here.** 3.5 A, 15 mΩ, the 0.85 factor "also at 40 kHz", 1.25 × surge: the catalogue is cited with a URL, but no copy holding "EEHZS1K101" is in the datasheet folder, so none of it was checked by this review. The whole recommendation (2.47 A against 2.98 A, 17 % margin) rests on the 0.85. | `grep` of the scratch folder. | Someone re-reads page 42's frequency table. If 40 kHz has a higher factor the margin grows; if the rating is quoted for a different ambient, it changes. |
| 14 | 09 | **All six cans are assumed to share equally.** Each half-bridge's pulses are drawn nearest its own two cans, through the least copper. | `network()` divides by `n_bulk`. Not in "does not cover". | Add it to "does not cover". With 17 % margin per can, unequal sharing can use it up. |
| 15 | 08 | **Stale statement about `make check`.** "`make check` does not run this lesson yet: the Makefile was not changed." The Makefile now runs every `sim/*/run.py`. | `Makefile` line 3. | Delete the line in lesson 08. |
| 16 | 07 | **The model is home-made, and the hand figure was refined until it matched** (`hand_light` has a "second pass" for losses). Agreement within 2 % shows the two are consistent, not that the chip behaves so. The README says "It is not TI's model of the chip", which is honest. | `run.py`. | Nothing to change in the numbers. Put the sentence in the take-away, since the 37 kHz finding is the headline. |
| 17 | 05 | **"The first is √3 times the second" sits directly under a table of R and L.** It is true of voltage. For resistance and inductance measured between two wires the factor is 2. A newcomer will apply √3 to the 39 mΩ. | Text under "The numbers". | "A voltage between two wires is √3 times the voltage from one wire to neutral. A resistance or inductance between two wires is twice." |
| 18 | 08 | **"51.2 V" appears unexplained** in "51.2 V × 174 pF / (3686 + 174) pF". The bus is 50.4 V everywhere else. | Presumably 50.4 V plus the 0.8 V diode drop. | Say so in the line. |
| 19 | 03 | **"open, it still has about 6 pF across it."** The datasheet figure is "Cio(off) Switch input and output capacitance 5V 6 pF" (SCES323, page 7): each terminal to ground, not across the switch. The result is the same to four figures, because 6 pF in series with 15 nF is 6 pF. | Datasheet text. | Reword. Also quoted at 5 V, the board runs at 3.3 V (the lesson says this). |
| 20 | 03 | **The fault example uses 16 µH (one winding), lesson 08 uses 32 µH** for a short between two leads: 3.15 A/µs against 1.6 A/µs. Both are labelled, but a reader meets two rates for "a fault". | 03 "Why no single setting is right"; 08 "Deglitch". | In 03 use two windings in series: 50.4 V / 32 µH = 1.6 A/µs, 25 A in 16 µs. |

## Lesson by lesson

### 03 Switchable filter

Checked: 1/(2π × 1 kΩ × 1 nF) = 159.2 kHz; 16 nF gives 9.95 kHz; share
at 20 kHz 0.992 and 0.445; 7.5/1007.5 = 0.7 %. All correct. Datasheet:
on-resistance 7.5 Ω typical, 15 Ω maximum at 3 V (page 7) supported;
6 pF supported with the wording caveat (finding 19). The hand figures
(textbook RC) and ngspice are independent enough; 2 % tolerance is not
stretched. "Does not cover" is thorough. Not covered and should be:
that on this board the signal is only present while the low switch is
on (finding 6).

### 04 Brake resistor

Checked: 10/880 µF = 11.36 V/ms; 1.698 J; flywheel 49.3 J; disc 1 kg,
9 cm across = 0.00101 kg·m²; 557 rpm; on-share 0.69; cycle 0.35 + 0.78
ms. All correct. Run 1 is circular and the lesson says so plainly.
Run 2 is a fair test (the hand method uses a mid-band average, the
simulation does not). No datasheet figures are claimed. Problem:
finding 5. Also: 880 µF is the reference board's value; our board has
200 µF fitted and 600 µF proposed (lesson 09), so every time in the
lesson is 1.5 to 4 times too long for our board. The lesson calls it a
placeholder; it should give the 600 µF figures now that they exist.

### 05 Motor plant

Checked: λ = 0.031/(1.5 × 7) = 2.952 mWb; from 270 RPM/V with 1/√3:
2.917 mWb; top speed 29.1 V / λ / 7 = 13 445 RPM; Kp, Ki; 80.6 mA per
step; 1.5 × I² × R = 53 W and 211 W; 28.5° per period. All correct, and
the amplitude conventions are consistent throughout. ODrive's page
supports every motor figure, including "Phase-neutral" for 39 mΩ and
16 µH. The lesson is unusually honest about what each check is worth.
Problems: findings 6, 7, 11, 12, 17. No citation, and labelled so: the
1.65 V centre. DRV page 42 shows "VVREF / 2", so this can now be cited.
The section "The test loop" holds five ideas; it is the longest stretch
without a take-away.

### 06 Heat path

Checked: hole wall area, 190 °C/W per hole, 7.6 for 25; pad 4.13; total
12.53 °C/W; 2.21 W and 8.28 W; 3.1 s one-store. Arithmetic correct.
Datasheet: 4.9 mΩ maximum (page 3), 0.8 °C/W (page 3), Qgd 8.7 nC, 400 A
pulse (page 1) all supported; the 0.3 A gate current matches lesson 08's
IDRIVEP 0100b = 300 mA (DRV page 13). Check 2 (area time against the
sum of C × R²) is a real, independent check. Problems: findings 1, 3,
4, 9. Tolerance: 15 % allowed on check 3 where the gaps are 1.2 % and
3.9 %; 6 % would do. Writing: "junction" is explained; "solve_ivp",
"Radau" are code only. Not in "does not cover": solder and contact
resistances either side of the pad; switching loss leaving out the
diode's stored charge (lesson 08 gives 249 nC).

### 07 Buck regulator

Checked: on-time 651 and 912 ns; 100.8 kHz; ripple (50.4 − 3.31) × 651
ns / 330 µH = 93 mA; boundary 46 mA; 37 kHz at 15 mA from charge per
pulse; feedback ripple 93 mA × 1 Ω × 0.755 = 70 mV; 20 kHz at about
8 mA. All correct. Datasheet: equation 8 constant (page 49), 400 ns
(page 49), 25 mV (page 47), 0.41 to 0.61 A (page 17), 350 mA (page 21),
LM5008A named (page 46), bias current 100 µA (page 17) against 100 nA
(page 49): all as the lesson says. The LM5008A pages were not checked.
Problems: finding 16 only. Best-supported lesson of the seven.

### 08 Dead time and overcurrent

Checked: 8.7 nC / 0.3 A = 29 ns; 1.74 V/ns; bump = IDRIVEP × RG (the
argument that the pushed current equals IDRIVEP is right); 31 µJ, 1.2 W;
every row of the VDS table; 0.25 V / 0.5 mΩ = 500 A; all four register
words bit by bit (0x400, 0x343, 0x543, 0x12A). All correct. Datasheet:
VDS levels and ±10 % (page 16), SEN_LVL (page 16), "SP input" wording
(page 51), deglitch (pages 16, 50), dead time and TDRIVE (page 13),
IDRIVEN 0011b = 300 mA and ISTRONG 2 A (page 14), Qg(th) 9.5, Qgs 13,
RG 1.2/2.4, 84 S, 249 nC (FET page 3) all supported. Problems: findings
2, 8, 15, 18. Tolerance: 10 % on the reset case for an 8 % gap, with a
physical reason given. The take-away is supported, apart from the 7 %.
Part A is long: "handshake", "TDRIVE" and the settings table are three
ideas in two sections.

### 09 Bus capacitors

Checked: the closed form's maximum by calculus: depth 0.613, 0.4595 A
per amp, so 13.8 A at 30 A; steady current 0.75 × m × I; lead 259 nH;
resonances 127.7 kHz, about 620 kHz, 22.1 and 12.8 kHz; Q 0.18 and
0.40; 3.2 W, 0.37 W, 0.09 W, 0.28 K. All correct. Section 1 is the best
check in the set: a waveform, a duty-only hand method and a published
formula, three ways. Problems: findings 10, 13, 14. The ordinary
electrolytics' 0.45 A and 0.3 Ω are labelled unverified, properly.
Terms: "harmonic" is used ("every harmonic") without being explained.

### 10 Current sensing

Present as `run.py` only, no README yet. Not reviewed. Its output is
used above where it disagrees with earlier lessons.

## Disagreements between lessons, and with the board

| Quantity | One place | Another place |
|---|---|---|
| Highest bus voltage | 04: 80 V "not to pass"; `features.md` row N | STATUS.md, bom.md: 75 V ceiling. DRV page 11: 75 V recommended, page 10: 80 V absolute |
| 60 A burst | `features.md` row O and `thermal.py` line 76: "a few seconds"; `thermal.py`: "about three" | 06, 09, STATUS.md: 2 s. This review: under 1 s held still (finding 1) |
| Current full scale | 05, datasheet log: ±165 A (gain 20); 08: ±82.5 A (gain 40) | 10: ±140 A and ±70 A |
| Amplifier gain in use | 03, 05: 10 mV per amp (gain 20) | 08 argues from gain 40. Not decided anywhere |
| Slow current filter | 03, 05: a usable setting | 10: cannot be used with low-side shunts |
| Regulator frequency | decision 7: "about 100 kHz"; `circuit.py` line 145 note: "about 100 kHz"; STATUS.md feature row: "hand calculation. Not simulated" | 07: about 37 kHz at 15 mA; simulated. Decision 21 picked up the two part values but decision 7 was not corrected |
| Bulk capacitors | `circuit.py` line 117: two "100u 100V" | 09: six 80 V hybrids. STATUS.md lists this as open |
| Bus capacitance for braking | 04: 880 µF | board: 200 µF; proposed: 600 µF |
| Switching heat per edge | 06 and `thermal.py`: Qgd time only (29 ns) | 08: current time plus voltage time (41 ns): 1.4 times more |
| Fault current rise | 03: 3.15 A/µs (16 µH) | 08: 1.6 A/µs (32 µH) |
| Highest phase voltage | 05: 29.1 V (needs space-vector modulation) | 09: plain sine PWM, 25.2 V at depth 1.0 |
| Top speed with good current readings | 05: 13 445 RPM | 10: about 7 072 RPM with centred PWM and three readings |
| Working assumptions | `docs/system-map.md`: 24 V, 10 A | everywhere else: 50.4 V, 30/60 A |
| Switching frequency | 20 kHz in every lesson | consistent, and labelled a placeholder each time. 02 and the system map say it is "likely to rise"; every heat and ripple figure moves with it |

On-resistance (4.0 typical, 4.9 mΩ maximum, × 1.75 at 125 °C) and the
motor constants are the same everywhere they appear.

## What this review did not cover

- **Lesson 10**, beyond reading its printed output.
- **The LM5008A, ISO776x and ADS7038 pages** cited in lesson 07, and the
  Panasonic and KEMET figures in lesson 09. Only the DRV8353,
  CSD19532Q5B and SN74LVC1G66 texts and ODrive's page were opened.
- **Curves read by eye** (on-resistance against temperature, the pulse
  curve, the ceramic's capacitance against voltage) were not re-read.
- **The scripts line by line.** Lessons 05, 07 and 09 were read for
  their constants and hand methods; the plotting and the second half of
  09's `run.py` were not read.
- **The ripple figure in finding 2** is lesson 10's, not mine. I did
  not derive it.
- **The chain-model burst times in findings 1 and 3** are scaled from
  the one-store figures by hand. They were not simulated.
- **`board/channel`**: nothing was run there. `circuit.py` was searched
  for values only.
- **Lessons 01 and 02**, and whether the lessons agree with them.
- Whether any of this matches a real board. Nothing has been built.
