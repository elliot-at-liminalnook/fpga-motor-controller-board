# Dry run of BRINGUP.md stage 8 (full power, both channels)

Read-only walk through `board/dual/BRINGUP.md` lines 445 to 471, checked against
`board/dual/circuit.py`, `board/dual/kicad/dual.kicad_pcb`, `host/motorctl`, the lessons
it cites, and the datasheets in `docs/datasheets/`. Nothing was run, built or simulated.
The figures below come from the files, plus a few lines of hand arithmetic.

**What to take away.** Stage 8 is a table of *limits*. It is not a list of *steps*. It
names no point to probe, gives no expected reading for any step, no current limit to
start from, no stop condition, and nothing on what a wrong reading means. Three of its
figures also contradict each other or the rest of the project:

- The 30 A ceiling (8.3) rounds the wrong way.
- The ceiling is never put into the board: register 32 stays at 70 A.
- The over-voltage test (8.7) cannot be done on the battery the stage says to use.

A corrected stage, as numbered steps, is at the end.

Words used here, beyond BRINGUP.md's own list:

- **Ceiling:** the largest current that may be switched off before the turn-off spike
  plus the bus passes the MOSFET's 100 V.
- **Clamped:** the rotor is held so it cannot turn. The current then makes heat, not
  motion.
- **Register:** a number in the FPGA that the host sets over CAN. Registers 30, 31 and
  32 are the battery-drawing, battery-charging and winding current limits.

---

## 1. Row by row

### 8.1 Hardware trip, thresholds measured again: ±80.2 A (74.6 to 86.0 A)

- **Probe points: reachable.** Motor 1: R42 pad 2 or R43 pad 1 is M1_OC_HI_REF, and
  R44 pad 1 is M1_OC_LO_REF. Motor 2: R91 pad 2 / R92 pad 1, and R93 pad 1. All are
  0603 parts on the top side. Motor 1's are at x 65 to 90 mm, y 89.8 to 95.2 mm; motor
  2's at x 157 to 182 mm. R43 is about 4.5 mm from the module's outline, which runs
  from x 94.1 to 111.9 mm (`layout.py` MODULE, MODULE_SIZE). It is close, but it can be
  reached with a fine probe and a soldering iron. For ground, use pad 2 of R44 or R93.
- **Expected reading: right.** 10k / 18.7k / 10k gives 0.7416 and 0.2584 of the rail,
  which is 2.461 V and 0.857 V on 3.318 V. The scale is 1 / (20 V/V × 0.5 mΩ) = 100 A
  per volt (INA240A1 p5; shunt CSS2H 0.5 mΩ). (2.461 − 1.659) × 100 = 80.2 A. That
  matches.
- **Gaps:**
  - The row does not say to power off and discharge before taking the 1.5 kΩ test
    resistors off (safety rule 1 applies but is not repeated).
  - It does not say which supply to use. Reading the thresholds on the 24 V bench
    supply at stage 4's 1250 mA limit, before the battery is ever joined, is safer.
  - The (upper − lower) / 2 formula hides any lopsidedness. Better: work out each side
    against row 2.10's measured zero, (upper − zero) × 100 and (zero − lower) × 100.
- **What a wrong reading means.**
  - Upper reads about 1.767 V and lower about 1.551 V: a test resistor, or a solder
    bridge, is still across R43 or R92.
  - Readings more than 0.5 % off their stage 2 values: rework damage (an 0603 lifted or
    cracked). Do not apply power to the motor until fixed.
- **Not consistent elsewhere:** `board/features.md` line 182 says the trip "can fall to
  78.16 A". BRINGUP says 74.6 A. The two documents count different tolerances, and one
  should be brought into line with the other.

### 8.2 Winding current (register 32): 70 A after reset; 76 A held in simulation

- **Probe point:** none is named. Register 10 (`iq`, measured) and a DC clamp on a
  phase wire both exist; the row does not say to use either.
- **Expected reading: correct as a quotation.** The reset value is raw 13902, and
  13902 / 32768 × 165 A = 70.0 A (`registers.py`).
- **Error: it conflicts with 8.1 and 8.3.**
  - Lesson 15 (README lines 132 to 133) says that with register 32 at 70 A, the worst
    peak in a winding was 76 A. That is above the trip's low corner of 74.6 A. On a
    board at that corner, 70 A trips the board.
  - 70 A is also more than twice 8.3's ceiling. Until the gate drivers' registers are
    written, register 32 must be set **down** before any current flows (see 8.3).
- **The angle matters, and the row does not say so.** The trip watches each winding.
  Register 10 is the current vector's size. The two are equal only when the rotor is
  clamped where one winding carries the whole current (lesson 15, line 23). Where two
  windings share, each carries about 0.87 of it. So read the largest phase-wire current
  on the clamp, not register 10 alone.

### 8.3 Current until the drivers' registers are written: 30 A on 50.4 V

- **Rounding error.**
  - (100 V − 50.4 V) / 1.67 V per A = 29.7 A. Printed as 30 A, which rounds up past
    the limit: 30 × 1.67 + 50.4 = 100.5 V. It should round down, to 29 A.
  - The figure has no margin at all against the 100 V V(BR)DSS minimum (IPB027N10N5
    p4, measured at VGS = 0 V, ID = 1 mA). The breakdown voltage changes with
    temperature (the datasheet's diagram 15, p9). That curve was not read numerically
    here.
- **It ignores the bus rising.**
  - Braking lifts the bus. Lesson 15 measured 52.2 V on a full battery, which gives
    (100 − 52.2) / 1.67 = 28.6 A.
  - At the over-voltage trip's top, 63.1 V, the ceiling is 22 A. The hazards table
    already says this, but 8.3 does not.
- **It ignores ripple.** The current switched off is the peak, not the average.
  Lesson 15 saw 6 A of ripple and overshoot on top of 70 A.
- **Error in "What stands in the way today"** (line 54): it says "no more than 30 A on
  the battery". The spike comes from the current switched in a phase. The battery's
  current is much smaller: lesson 15 says 60 A in the motor at a standstill takes under
  5 A from the battery. The limit is on **winding (phase) current**, not battery
  current.
- **Never put into the board.** Nothing in stage 8 says to run
  `limits --winding <ceiling>`. Register 32 stays at 70 A after every power-up and every
  load of the FPGA (`can_regs2.v` reset, `registers.py` RESET). So the ceiling is
  written on paper only.
- **Stage 6.8 and 8.3 contradict each other.**
  - Row 6.8 says "V/A × 86 A + 63.1 V must stay under 100 V before stage 8". That needs
    0.43 V/A or less. The hand estimate is 1.67 V/A. As written, stage 8 could never
    start.
  - Either 6.8's rule is the gate for lifting register 32 toward the trip, and the
    ceiling governs below it, or stage 8 is blocked. The document must say which.
- **Residual risk, not stated.**
  - A fault that drives the current up to the trip (80 to 86 A) is switched off far
    above the ceiling, whatever register 32 says. At 1.67 V/A that is a spike of about
    144 V on top of the bus.
  - The datasheet does give a single-pulse avalanche energy: 502 mJ at ID = 100 A,
    RGS = 25 Ω (IPB027N10N5 p3). *Avalanche* means the MOSFET breaks down and absorbs
    the spike as heat for a moment.
  - The stray energy at 86 A on the assumed 10 nH is ½ L I² = 37 µJ.
  - The project's rule treats 100 V as a hard line and does not count on avalanche.
    Whether to count on it is a decision for the owner, not for this procedure.
  - Also, BRINGUP line 397 says the real trip is "first met for real in stage 8". Under
    the 8.3 ceiling, it is not.

### 8.4 Current held in both motors at once: about 35 A

- **Ambiguous.** Lesson 09's dual result (`sim/09_bus_capacitors/DUAL.md` lines 8 to
  9 and 84) is **about 35 A in each channel, both at once, all day**. Above it, the
  limit is seconds. It is not 35 A in total. Reword.
- **Probe point:** none is named. Use a clamp on one phase wire of each motor, plus
  register 10 of each channel.
- **No stop condition.** Under the 8.3 ceiling (at most 29 A) this row cannot bind.
  Say so, so the reader does not go looking for it.

### 8.5 Battery current drawing (register 30): under 83 A warm; 47 A / 95 A at the corner

- **Missing fact: register 30 is 0 after reset, which means no limit.** This comes
  from `registers.py` line 73 and `controller.py` `set_battery_limits`. 8.6 says this
  for register 31; 8.5 does not say it for register 30.
- **It is per channel.** Two channels each set to X can draw 2X together. The row does
  not say so.
- **No value is given.** The prose says `limits --draw ...` and leaves it blank.
- **A tighter limit than the fuse is missing:** the 6 mm² battery and phase leads are
  rated 54 A (Stäubli p11, via `features.md` line 182 and `decisions.md` 42 g), well
  under the fuse's 83 A.
- **The 47 A and 95 A corner figures belong to 60 A per channel.** Under the 8.3
  ceiling they do not apply. Lesson 15's 30 A channel took roughly 15 A from the
  battery at the corner (61.7 − 47).
- **Probe point: reachable.** A DC clamp round the battery lead, which is soldered
  into J15 at (98, 6.5) mm. The FPGA's own estimate of battery current has never been
  checked against a measurement. Stage 8 is where to compare the two.

### 8.6 Battery current charging (register 31): 0 = no limit; braking returns up to 26 A

- **Right as written.** No value is given to set, though.
  - It should be the battery's own charge rating, from the battery's data sheet, and
    no more than 26 A.
  - Lesson 15's 26 A is for braking at 60 A from top speed. With the ceiling, expect
    less.
- **Stop condition missing.**
  - While braking, the bus should rise by only about the battery current × the
    battery's resistance. Lesson 15 saw +1.8 V at 26 A on 0.05 Ω.
  - If the bus keeps climbing toward 58 V, the battery is refusing charge: its own
    protection may have opened. Send `clear` at once.
  - Never open the isolator switch or pull the plug while a motor turns. With the
    battery's path open, the bus is pumped up through the MOSFETs' diodes, and nothing
    on the board holds it (`circuit.py` block 4; FPGA_MUST back_emf_line_peak_V).

### 8.7 Over-voltage trip: 60.6 V (58.2 to 63.1 V)

- **Expected reading: right.** OV_TRIP_REF = 3.318 × 23.7k / 33.7k = 2.333 V. The
  divider ratio is (41.2k + 41.2k + 3.3k) / 3.3k = 25.97, giving 60.6 V.
- **Probe points: reachable,** but the parts are not named in row 2.11, and should be.
  - OV_TRIP_REF: R45 pad 2, R46 pad 1 or C53 pad 1 for motor 1; R94 pad 2, R95 pad 1
    or C112 pad 1 for motor 2.
  - OV_SENSE: R151 pad 1 for motor 1, R157 pad 1 for motor 2.
  - TRIP: U20 pin 5 (M1_TRIP) and U41 pin 5 (M2_TRIP).
- **Error: it cannot be done as written.**
  - Stage 8's supply is the battery, at most 50.4 V full. It never reaches 58.2 V.
  - The equipment list has no supply that reaches 63.1 V. Supply 1 is "24 V at 1.5 A".
- **What happens when it trips.** The over-voltage comparator's output is on the same
  net as the current comparators (U17 pins 1, 2, 13, 14 are all M1_OC_N). An
  over-voltage therefore sets the same latch, and TRIP stays high until `clear`. The
  bridge does not need to run for the test.
- **Correction: move the test.** Do it at the end of stage 4: module fitted, bridges
  asleep, no motor, on an adjustable supply that reaches 64 V.
  - Raise the supply slowly from 55 V at the 300 mA limit.
  - TRIP should go high between 58.2 and 63.1 V.
  - Do not go above 63.5 V. The surge diode SMBJ58A starts conducting from 64.4 V at
    1 mA (Vishay SMBJ p2), and 63.1 V is the design's top corner.
  - At 63.5 V the gate drivers' VM is inside its 75 V recommended maximum (DRV8353
    p11).
- **The equipment table needs a new row:** a supply that reaches 64 V. Also afterwards:
  - The bus is then holding 2.5 J at 63.1 V.
  - The 100 Ω discharge resistor first takes 63.1² / 100 = 40 W, for about 0.13 s.
  - Its power rating is "no reference, a bench tool" in the equipment table. A 5 W
    wire-wound type is a reasonable choice, but that is a judgment, not a source.

### 8.8 At a standstill, 60 A in the motor takes under 5 A from the battery

- **Contradicts 8.3.** 60 A is twice the ceiling. As a stage 8 step it must use
  currents at or under the ceiling.
- **Useful as a check, if restated.** Per channel, clamped:

      battery current ≈ 1.5 × I² × R / V_bus  + the board's own

  where R is the winding's resistance including the board, as measured in stage 7.
  - The 1.5 is the clamped heat sum: one winding carries I and two carry I/2.
  - With lesson 15's 42.2 mΩ on 50.4 V: 0.13 A at 10 A, 0.50 A at 20 A, 0.78 A at
    25 A. On 24 V: 0.26 A, 1.05 A and 1.65 A.
  - 60 A gives 4.5 A, which agrees with lesson 15's "under 5 A".
- **What a wrong reading means.** A battery current several times this figure, with
  the windings' current right, points to shoot-through or a bridge switching badly
  (repeat stage 5.8 and 5.10). The windings' current reading wrong against the clamp
  points to the current scale.

### 8.9 Heat: 60 A held only with the frame at 50 °C; 76 A short-term

- **No frame on the bench.** The stage names none. Lesson 23
  (`sim/23_thermal_dual/README.md`) says the bare board in still air holds **about
  23 A in both channels** for as long as wanted. It also says a 70 A burst from a board
  at 60 °C lasts about 6 s bare. Stage 8 does not cite lesson 23.
- **"Watch the MOSFETs' temperature" gives no way to do it.** There is no temperature
  register (`registers.py`).
  - Use a meter on M1_TEMP_FET at **R36 pad 2**, and M2_TEMP_FET at **R85 pad 2**. Both
    are in the logic area (y 95.5 mm).
  - Do not probe at TH1 or TH2. They sit at y 23 mm, between the phase-A and phase-B
    MOSFET columns, beside switching phase copper.
- **Expected readings** (TDK NTC B57330V2103F260, R/T 8509, p6, with 10 kΩ R36 to
  3.318 V):

  | At the thermistor | TEMP_FET |
  |---|---|
  | 25 °C | 1.659 V |
  | 40 °C | 1.221 V |
  | 50 °C | 0.975 V |
  | 60 °C | 0.770 V |
  | 70 °C | 0.605 V |
  | 80 °C | 0.474 V |
  | 100 °C | 0.294 V |

  The part's resistance is ±1 % and its B25/85 ±1 % (NTC p2).
- **Row 2.12 is stale.** It says "circuit.py names no thermistor part". It now does
  (`circuit.py` line 271; datasheet log line 1763).
- **What the thermistor misses.** It reads the board near phases A and B, not a
  junction.
  - Phase C's MOSFETs are 18 mm away (Q5/Q6 at x 52.5 mm against TH1 at x 34.5 mm).
  - The junction leads the board by seconds: lesson 06 has 90 % of the rise in 7.8 s.
  - A clamped test that puts the heat in phase C is read late. Add an IR thermometer or
    a thermocouple on the hottest MOSFET's tab to the equipment list.
- **Stop condition: none is given.** Proposed, as this procedure's choice (no
  reference): stop a step when TEMP_FET falls below 0.770 V (60 °C at the thermistor),
  or the tab reads 80 °C. Wait for it to come back under 40 °C (above 1.221 V) before
  the next step.

### The prose under the table

- **"Go up in steps".** No step size, no time per step and no start value are given.
  Lesson 15 used 20, 40, 60, 70, 76, 86 A. That is unusable here because of the 8.3
  ceiling.
- **"Set registers 30 and 31 before the motor is allowed to spin".** It leaves out
  register 32, and it leaves out channel 2.
  - All three registers return to their reset values on every power-up or FPGA load.
  - The motor file from stage 7 (`load motor1.json`) also has to be loaded again after
    each power-up.
  - Stage 7 only gives the command for channel 1. Motor 2 must be identified too
    (`--channel 2 ... --save motor2.json`) before stage 8 can run "both channels".
- **Field weakening is in "Not covered", but not in the steps.** It is 0 after reset
  (register 6 bits 15:8). The steps must say to leave it at 0. Above it, back-EMF can
  pass 58 V, which is the FPGA_MUST rule.
- **"From here the supply is the battery".** The clamped current steps put almost no
  power into the bus: under 2 A at 24 V for 25 A (see 8.8).
  - They can be done on bench supply 1 at 24 V. There the ceiling is 45 A, and the
    supply's current limit is a second guard. This needs a supply good for about 3 A
    rather than the 1.5 A listed.
  - The battery is needed only for spinning and braking.
- **Missing: how to join the battery.**
  - Required: pre-charge through 1 Ω or more (REQUIRED_OFF_BOARD). With 1 Ω and
    1.26 mF the bus is 99 % up in about 6 ms. With a larger resistor it takes longer.
  - Close the main contact only when the bus, measured at F1 pad 2 (VBUS) to J16,
    reads within 1 V of the battery.
  - Unplug the FPGA programmer first. `circuit.py` OPEN says its USB ground joins the
    computer's ground to the battery's negative.
- **Missing: the scope point for the spike.** The spike should be measured on a
  low-side MOSFET's own drain tab (Q2: M1_PH_A) against its source pins (GND), with the
  probe's short ground spring.
  - The motor pad (row 6.8) adds the pad's and the wire's inductance to what is
    measured.
  - Repeat at each current step, to check that the volts per ampere stay a straight
    line.

---

## 2. Every gap or error, with the correction

| # | Where | Kind | Gap or error | Correction |
|---|---|---|---|---|
| G1 | stage 8 as a whole | gap | A limits table, not steps: no probe points, no expected readings, no stop conditions, no meaning of wrong readings | Replace by the step table in section 3 |
| G2 | 8.3 | error | 29.7 A rounded up to 30 A, which puts the spike past 100 V | Round down: 29 A at 50.4 V; 28 A allowing for the 52.2 V braking bus; less the ripple at the edge |
| G3 | 8.3 / prose | error | The ceiling is never set: register 32 stays at its reset 70 A | First step of every session: `limits --winding <ceiling − ripple>` on **both** channels, read back with `limits` |
| G4 | "What stands in the way today", line 54 | error | "no more than 30 A on the battery" | "no more than the ceiling in a winding (phase current), peak; battery current is far lower" |
| G5 | 6.8 against 8.3 | error | 6.8's rule (≤ 0.43 V/A) blocks stage 8 outright; 8.3 allows 30 A | State that 6.8's rule gates raising register 32 toward the trip; below it the ceiling, worked out from the measured V/A, governs |
| G6 | 8.2 against 8.1 | error | 70 A + 6 A ripple (lesson 15) reaches the trip's low corner of 74.6 A | Say so. When the drivers are written, set register 32 to (the measured trip − the measured ripple − a margin), not 70 A |
| G7 | 8.1 / features.md | inconsistency | Trip low corner 74.6 A here, 78.16 A in features.md | Bring one into line with the other |
| G8 | 8.4 | ambiguous | "35 A in both motors at once" | "about 35 A in each motor, both at once, all day; above it, seconds" (lesson 09 DUAL) |
| G9 | 8.5 | gap | Register 30 is 0 = no limit after reset; it is per channel; no value given; the 54 A wire rating is not listed | Add each. Suggested start: `--draw 20` per channel (a choice, no reference) |
| G10 | 8.6 | gap | No value to set; no stop condition on a rising bus | `--charge` = the battery's own charge rating, at most 26 A. Stop (`clear`) if the bus rises more than 3 V above the battery while braking. Never open the isolator with a motor turning |
| G11 | 8.7 | error | Cannot be done on a 50.4 V battery; no supply over 24 V is listed | Move the test to stage 4 on a supply that reaches 64 V. Raise slowly from 55 V, stop at 63.5 V. Probe TRIP at U20/U41 pin 5. Then discharge |
| G12 | 2.11 (used by 8.7) | gap | Probe parts not named | R45/R46/C53 (motor 1), R94/R95/C112 (motor 2) for OV_TRIP_REF |
| G13 | 8.8 | error | 60 A is twice the 8.3 ceiling | Restate as the formula 1.5 I² R / V_bus, applied at the ceiling's steps |
| G14 | 8.9 | gap | No frame or heatsink is defined; lesson 23 (bare board ~23 A both channels) is not cited | Add lesson 23. Bare-board steps short (2 s), with a cool-down between |
| G15 | prose "watch the MOSFETs' temperature" | gap | No method | Meter at R36 pad 2 / R85 pad 2; the table in 8.9; stop below 0.770 V (60 °C, a choice) |
| G16 | 2.12 | stale | "circuit.py names no thermistor part" | It names B57330V2103F260. Expected 1.659 V at 25 °C, ±1 % parts (TDK NTC p2, p6) |
| G17 | thermistor placement | gap | TH1/TH2 sit between phases A and B; phase C's heat is read late | IR thermometer or thermocouple on the hottest tab (equipment row) |
| G18 | prose | gap | Registers and the motor file reset at every power-up; stage 7 identifies channel 1 only | `load motor1.json`, `load motor2.json`, then `limits ...`, then `limits` to read back, on each channel at every power-up |
| G19 | prose | gap | Field weakening not fixed at 0 in the steps | "Leave field weakening at 0 (reset value) throughout stage 8" |
| G20 | prose | gap | No pre-charge method, no "ready" reading | Bus at F1 pad 2 to J16 within 1 V of the battery before closing the main contact |
| G21 | prose | gap | The programmer's ground joins the computer to the battery (`circuit.py` OPEN) | Unplug the programmer before joining the battery |
| G22 | prose | gap | No step size, time or start value | Section 3: 5, 10, 15, 20, 25 A, 2 s each |
| G23 | prose / equipment | gap | Clamped steps need no battery, but the equipment allows only 1.5 A on the bench | Do the clamped steps on supply 1 at 24 V with a 3 A limit (ceiling 45 A there). The battery only for spinning |
| G24 | 6.8 / stage 8 | gap | The spike is measured at the motor pad, which adds lead inductance | Measure at a low-side MOSFET's tab against its source, with a ground spring. Repeat at each step |
| G25 | 8.3 | not stated | A fault reaching the trip switches 80 to 86 A off, far above the ceiling, whatever register 32 says | State it as the remaining risk. Avalanche (502 mJ single pulse, IPB027N10N5 p3) is an owner's decision, not relied on here |
| G26 | stage 6 prose, line 397 | error | "first met for real in stage 8" | Under the ceiling, the real trip is not met in stage 8 either; it is met only after the drivers are written |

---

## 3. Stage 8 rewritten as steps

**Before the stage, in the equipment table:**

- an adjustable supply that reaches 64 V (only if the test in G11 is not already done
  in stage 4);
- supply 1 able to give 3 A at 24 V;
- an IR thermometer or a thermocouple;
- the DC clamp (100 A);
- the rotor clamp.

**Ceiling.** C is the ceiling worked out from stage 6.8's measured volts per ampere,
V/A:

    C = floor((100 V − bus_max) / V/A) − ripple at the edge

where bus_max is the battery's full voltage plus 1.8 V of braking rise (lesson 15). With
the hand estimate of 1.67 V/A on 50.4 V that is 28 A, less ripple. The steps below
assume **25 A** (a choice). Use a smaller C if 6.8 measured worse.

| # | Do | Probe / read | Expect | Stop if | A wrong reading means |
|---|---|---|---|---|---|
| 8.0 | Power off, discharge (< 1 V), remove the two 1.5 kΩ test resistors | meter, bus at F1 pad 2 to J16 | < 1 V | — | — |
| 8.1 | Supply 1, 24 V, 1250 mA limit. Read the thresholds | R42 pad 2 and R44 pad 1 (motor 1); R91 pad 2 and R93 pad 1 (motor 2); ground at R44/R93 pad 2 | 2.461 V and 0.857 V; within 0.5 % of the stage 2 readings | either is 1.767 / 1.551 V, or off by > 0.5 % | test resistor or bridge left; rework damage |
| 8.2 | Load the design; on each channel `load motorN.json`, `limits --winding 25 --draw 20 --charge <battery's rating, ≤ 26>`, then `limits` | host | windings 25.0 A; drawing 20 A; charging as set; field weakening none | anything else | not written; repeat; check CAN |
| 8.3 | Clamp motor 1's rotor. Supply 1 raised to a 3 A limit. `torque 5 --seconds 2` on channel 1 | clamp on each phase wire; register 10; supply current; TEMP_FET at R36 pad 2 | largest phase ≈ 5 A (≈ 4.3 A if two windings share); supply current rise ≈ 1.5 × 5² × R / 24 V + stage 5's rise | supply in its limit; status tripped; phase clamp > 1.1 × the target | shoot-through or a bad gate (repeat 5.8, 5.10); current scale wrong |
| 8.4 | Repeat at 10, 15, 20, 25 A, 2 s each. Wait between steps until TEMP_FET > 1.221 V (under 40 °C) | the same, plus the scope on Q2's tab against its source | supply rise 0.26, 0.59, 1.05, 1.65 A at 42.2 mΩ (scale by stage 7's R); spike ≈ V/A × I | TEMP_FET < 0.770 V (60 °C), or a tab over 80 °C; spike + 24 V > 90 V; a trip | spike V/A not a straight line: the stray inductance is not what 6.8 found; recompute C |
| 8.5 | Same on channel 2 (R85 pad 2, Q8's tab) | as 8.3, 8.4 | as 8.3, 8.4 | as 8.3, 8.4 | as 8.3, 8.4 |
| 8.6 | Both channels clamped at once, 25 A each, 2 s | both clamps; both TEMP_FET | supply rise ≈ the sum of the two | as above | — |
| 8.7 | Supply off, discharge. Unplug the programmer. Join the battery: battery fuse, isolator open, pre-charge ≥ 1 Ω | meter at F1 pad 2 to J16 | rises to within 1 V of the battery, then close the main contact | bus not rising: open the isolator | a reversed battery destroys the board: check polarity first |
| 8.8 | Unclamp motor 1. Re-check `limits` on both channels (the board was powered down). Spin gently: `speed <low> --limit 10 --seconds 3` | clamp on the battery lead; register 28; register 10 | register 28 ≈ 2409 codes at 50.4 V (20.9 mV a code); battery current well under 20 A | the bus rises above the battery's voltage + 3 V while slowing; battery current > the `--draw` setting | battery refusing charge; the FPGA's battery estimate is wrong |
| 8.9 | Raise speed and current in steps, up to C. Never field weakening. Brake by asking for zero speed, never by opening the isolator | the same, plus TEMP_FET | the bus rises ≤ about 2 V on braking | as 8.8; TEMP_FET < 0.770 V | as 8.8 |
| 8.10 | Same for motor 2, then both | as 8.8, 8.9 | 8.4 of BRINGUP (35 A each) cannot bind under C | as above | — |

The over-voltage test belongs in stage 4 (G11), and the winding current above C waits
until the FPGA writes the drivers' registers ("What stands in the way today").

---

## 4. What this dry run does not cover

- **No board exists, and nothing was run.** Every expected figure is the design's, or
  hand arithmetic from it.
- **Some proposed figures are this review's own choices, with no reference:** the step
  sizes, the 2 s steps, the 25 A working C, the 60 °C, 80 °C and 40 °C temperature
  lines, the 3 V bus-rise stop, and the 20 A draw limit.
- **Not read numerically:** IPB027N10N5 diagram 15 (breakdown against temperature,
  p9). The heatsink lesson 23 assumes was not re-derived.
- **The FPGA's battery-current estimate** (registers 30, 31) was not traced through the
  Verilog. Whether it is per channel by measurement or by calculation was taken from
  `controller.py` and `registers.py` only.
- **The LM339LV's pin functions** were taken from the nets in `circuit.py` (which pin
  is on which net), not checked against the LM339LV datasheet.
- **Whether R43 and R92 can really be reworked** with the module in place depends on
  the module's overhang and the spacer height. That was not measured from Sipeed's
  drawing.
