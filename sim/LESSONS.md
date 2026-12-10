# The lessons, one page each (2026-12-10)

For each lesson: the question, the answer in numbers, what it proves about the two-channel board, what it does not cover, known errors (from `board/reviews/hand-calcs-2026-12-10.md`) and its last recorded status. Written by reading only; no lesson was re-run.

# Lesson 01: one half-bridge (sim/01_half_bridge)

**Question.** A half-bridge connects a motor wire either to the bus or to
ground, never in between. A half-bridge is two switches stacked between the
bus and ground. Does the motor current follow the *average* of that square
wave? On this board, how much current does that give, how big is the saw-tooth
on top of it (the ripple), and does the ripple's peak stay under the board's
over-current trip at 79.7 A?

**Answer in numbers.**
- Teaching case (README, 24 V, 70 % duty, 0.5 ohm, 500 uH): 9.22 A simulated
  against 9.60 A by hand (4 % low, explained by dead time and switch
  resistance). Ripple: 0.512 A simulated, 0.504 A by hand.
- This board (DUAL.md: 50.4 V bus, 20 kHz, 417 ns dead time, test motor
  39 mohm / 16 uH). Dead time takes 0.43 V from each leg. With the rotor held
  still, the settings that give 90.2 A without dead time give only 76.2 A
  with it, so it costs 13.5 A. Held still, the ripple is 4.6 A peak to peak,
  so 76 A peaks at 78.3 A, 1.4 A under the trip.
- Turning at the worst speed, the ripple is bus / (12 x L x f): 13.1 A at
  50.4 V and 15.7 A at 60.3 V. At the 70 A limit after reset, the peak is
  76.6 A at 50.4 V and 77.9 A at 60.3 V. At 76 A it would be 82.6 A, which
  trips. That is why the limit is 70 A.
- One PWM step is 0.88 A with the rotor held still. The FPGA samples the
  current within 0.03 A of its average.

**What it proves about this board.** With nominal parts, the 70 A limit after
reset stays under the trip while the motor turns, and 76 A stays under it
only while the rotor is held still. Dead time is large compared with this
motor's small voltage, so the current loop has to correct for it. The sample
point is right. A motor with less than 12.9 uH per winding needs a limit
below 70 A. Nothing in the FPGA or the host enforces that today (proposed to
the owner, not decided).

**What it does not cover.** Real switching edges, ringing and diode recovery.
Heat (the 2.7 mohm on-resistance is the 25 C figure). The bus capacitors, and
the second channel on the same bus. A rotor that really turns (part 3 puts in
the motor's voltage by hand). The current loop's own overshoot. Other
motors. The gate driver's own dead time and delay: its settings are not
written yet, so it runs on its reset values (100 ns). The trip's full
accuracy: only the shunt (1 %) and the amplifier gain (0.2 %) are counted.

**Known errors (board/reviews/hand-calcs-2026-12-10.md: 37 figures
re-derived, 36 agree, 1 wrong).** Finding 3 says the 10k / 18.7k / 10k trip
divider moves the trip by "about another 1 %", and leaves it out. With the
board's 1 % resistors it can move the trip by 1.59 % (79.73 A down to
78.46 A). Stacked with the shunt and the gain, the lowest trip is 77.50 A,
against a 77.85 A peak at 70 A and 60.3 V. That leaves -0.35 A of room, so the
script's printed "ENOUGH" and DUAL.md's "still room, about 0.9 A, no fault"
do not hold at the worst corner. At 50.4 V there is still +0.95 A. The
lessons-dual review adds two more things that shrink the room: the
comparator's offset (about 0.3 A) and an over-voltage level that can reach
63.1 V. It also notes that dual.py:40 gives the driver's reset dead time as
"not looked up"; it is 100 ns (SLVSDY6A p62). No scripted PASS/FAIL depends
on these figures. A note in a printed message is all that changes.

**Status (2026-12-10, nothing rerun for this summary).** run.py (the teaching
case) is part of `make check`. Its last result is not recorded here, and the
README's figures are within its tolerances. dual.py (the board figures) is
**not** in `make check` (Makefile line 3 runs only sim/*/run.py), so the
board claims are not rerun by the check. Its plot is dated 2026-12-10 14:54,
which shows it ran today. Its pass/fail result was not recorded and was not
rerun here. Open items: add dual.py to `make check`; correct finding 3's
trip-room sum; the owner decides the inductance-based limit (register 32).

---

# Lesson 02: gate drive (sim/02_gate_drive)

**The question.** A MOSFET's gate is a capacitor. Heat is made while the MOSFET switches,
because voltage and current overlap. Does the gate drive move enough charge, fast enough,
to keep that heat small? On this board, is the drive also gentle enough not to break
other rules?

**The answer in numbers.**
- README (a made-up MOSFET, 24 V, 10 A). A 2.4 A gate drive switches in a few ns:
  0.07 W at 20 kHz. A 24 mA drive (about what a logic pin gives) is 100 times slower:
  6.7 W at 20 kHz. Hand and simulation agree within 6 % (the check allows 10 %).
- DUAL.md (the real IPB027N10N5 MOSFET and DRV8353RS gate driver, 50.4 V, 76 A).
  The driver runs at the settings it wakes with (1000 mA in, 2000 mA out), because
  the FPGA never writes to it (`cs_drv_n = 2'b11`). At those settings switching heat
  is 1.8 W, against 25.7 W for carrying 76 A. At lesson 08's advice (300/300 mA) it
  is 8.2 W. Hand and simulation agree within 2.3 %.
- Two rules fail at the wake-up settings. The gate of the MOSFET that is held off is
  lifted by 1.80 V; the limit is 1.55 V (an estimate for a hot, worst-case part). Turning
  off 80 A through an assumed 10 nH puts 197 V (simulated) across a 100 V MOSFET.
  At 300/300 mA the spike is 95 V, but the gate takes up to 469 ns to empty, longer than
  the FPGA's 417 ns dead time. No setting in the table passes all three rules.

**What it proves about this board.** The driver is strong enough: switching heat is
small next to conduction heat. It also shows the board as drawn should not run at high
current until the FPGA writes the two driver registers (words `16'h1B43` and `16'h2643`
proposed). The settings are the owner's choice, and they cost heat (up to 6.4 W more
per MOSFET).

**What it does not cover.**
- Capacitances are taken as fixed. The real gate-to-drain one changes about 35-fold
  with voltage. So the heat figures are upper estimates.
- The 10 nH stray inductance is assumed, not taken from the layout. The spike verdict
  rests on it.
- No source-leg inductance, no damping of ringing, no radio noise.
- Diode stored charge is from a datasheet line at a much slower edge. Not verified.
- The 1.55 V hot least threshold is a scaled estimate with no datasheet curve.
- The "switching under a fifth of conduction heat" rule has no reference.
- Whether the heat fits is lesson 06's question. Nothing is measured on a board.

**Known errors (board/reviews/hand-calcs-2026-12-10.md: 25 figures re-derived, 22 agree,
3 judged wrong).**
1. Bump on the held-off gate: 1.80 V is only a ceiling. With the gate's own RC filtering
   the 23.6 ns edge, the model gives about 1.43 V at 1.8 ohm, under 1.55 V. So the
   "850 mA" limit does not follow. Caveat: the real gate-to-drain capacitance near 0 V is
   much larger, which could make the real bump worse; the lesson should say so.
2. Avalanche energy: 32 uJ (0.64 W) counts only the inductor's stored energy. The bus
   keeps feeding energy during avalanche: 64 to 81 uJ per edge, 1.3 to 1.6 W. This
   makes the lesson's conclusion stronger.
3. Time for the gate to empty: the worst case used the typical threshold. With the least
   threshold it is about 490 ns (508 ns hot) at 300 mA, not 469 ns; 73.5 to 76 ns at 2 A.
No pass/fail verdict changes from these three. The overall FAIL stands on the 197 V spike.

**Status.** README check (`run.py`): passes, as printed in the README. Two-channel check
(`dual.py`): fails by design (exits 1) until the FPGA writes the driver's settings. Last
changed in git 2026-12-10 (f89fa19); reviewed 2026-12-10. Not rerun for this summary.

---

# Lesson 03: switchable current filter (one-page summary)

Sources: `sim/03_switchable_filter/README.md`, `DUAL.md`, and
`board/reviews/hand-calcs-2026-12-10.md`. Nothing was rerun for this summary.

## The question
Each phase-current reading goes through a 1 kOhm resistor into a capacitor.
A **low-pass filter** like this smooths out ripple but delays the reading.
An **analog switch** (SN74LVC1G66) can add 15 nF beside the 1 nF. What does
each setting cost and gain? And on the two-channel board, is the slow
setting a fair trade?

## The answer in numbers
| | Fast (1 nF) | Slow (16 nF) |
|---|---|---|
| Delay to 63 % of a step | 1.0 us | 16 us |
| Cutoff | 159 kHz (157.5 on dual board) | 9.95 kHz |
| 10 mV, 20 kHz ripple that gets through | 9.9 mV | 4.4 mV |
Simulation and hand figures agree within 0.7 %. The tolerance is 2 %.

On the two-channel board (DUAL.md):
- **Overcurrent trip.** Before the audit, a shorted motor wire on the slow
  setting reached **491 A** before the gates went off. Now the trip
  comparators have their own fixed 1 kOhm / 1 nF filter, and the same fault
  stops at **132 to 133 A on either setting**. The MOSFET's short-pulse
  limit is 664 A.
- **Reading error.** The FPGA reads at one moment, timed for the fast
  filter. At 11,000 rpm and 60 A, the fast setting is 0.32 A off and the
  slow setting 3.44 A off. The slow setting is worse, not better.
- **Low reading.** The 100 kOhm across the switch makes the fast setting
  read 1 % low above 105 Hz. This is a known cost.
- **Changing setting at speed.** One reading is about 2.4 A off. It does
  not trip.

## What it proves about THIS board
The filter values in `board/dual/circuit.py` behave as calculated. The slow
setting no longer delays the overcurrent trip. As the FPGA is written now
(one `SAMPLE_LAG` for both settings), the slow setting gives no benefit.
Amplifier noise (34 mA) is already below one converter step (81 mA), so
the slow setting has nothing to hide.

## What it does not cover
- Switching spikes. These are the slow setting's only plausible use, and
  no lesson simulates them.
- Ripple shaped as a triangle. The single-board lesson uses a sine.
- A running control loop.
- The MOSFET turn-off at 132 A.
- Part tolerances.
- Phase C timing.
- The gate driver's own overcurrent check. It is worked by hand only, from
  a datasheet page that gives two values.
- Switch leakage. Taken from the datasheet; not measured.

## Known errors (hand-calcs review, 2026-12-10)
The review re-derived 25 figures and all 25 agreed. It judged one point
wrong in the lesson: **the switch on-resistance is cited outside its test
condition.** The 7.5 ohm typical and 15 ohm maximum (SCES323R p7) hold only
with the signal at a supply rail. This signal sits near 1.65 V, mid-rail,
so the figure that applies is ron(p): 11.5 ohm typical, **25 ohm maximum**.
The typical curve gives about 9 ohm at 1.65 V.

At 25 ohm the slow cutoff is about 9.74 kHz. That is 2.1 % under the hand
figure, just outside the 2 % tolerance. No pass/fail changes, because the
simulation uses 7.5 ohm.

To fix: the README's "Things to try" (15 ohm called the maximum),
dual.py's `SW_RON` comment, and DUAL.md's tolerances note.

## Status
- **Passes.** The README's six checks pass (within 2 %).
- `dual.py` reports **25 checks, none failing**. This is the rewired
  circuit after the 2026-12-10 audit.
- The result is as recorded in the docs. It was not rerun on 2026-12-10.

---

# Lesson 04: brake resistor (sim/04_brake_resistor)

## The question
When the motor brakes it works as a generator and pushes current back into
the **bus** (the supply rail and its capacitors). If nothing takes that
current, how fast does the bus voltage rise, and what stops it passing its
limit? Part 1 (README.md, run.py) asks this in general and sizes a brake
resistor. Part 2 (DUAL.md, dual.py) asks it for the two-channel board, which
has **no brake resistor** (the owner cut it, `board/features.md`).

## The answer in numbers
- Part 1, general example (880 uF, 10 A back, starting at 50.4 V): the bus rises
  11.4 V per ms and reaches 75 V in 2.16 ms. A 4 ohm resistor switched in at
  60 V and out at 56 V holds the bus in that band, burning about 580 W.
- Part 2, this board, battery joined (50.4 V, 0.05 ohm): both channels braking
  at 76 A from 12,900 rpm return 5,558 W, about 100 A into the battery; the bus
  rises to 55.4 V. No trip.
- Part 2, nothing to take it (full or unplugged battery): only the
  **over-voltage trip** (a comparator that stops the bridge) protects the board.
  Worst case, both trips at their highest level (63.1 V): the bus peaks at
  **67.5 V**, 7.5 V under the 75 V ceiling. The surge diode takes 0.24 J at
  22 % of its rating. Before the 2026-12-10 audit gave each comparator its own
  fast 1 nF divider, the same case reached 82.7 V.

## What it proves about this board
With a battery that can take the current, the board is safe without a brake
resistor. With nothing to take it, the trip as drawn now keeps the bus under
75 V across the whole braking range (20 A to 76 A a channel). The bus
capacitors alone hold only about 0.66 J up to the trip, against 91 J in a rotor
at top speed, so the trip does the work, not the capacitors.

## What it does not cover
Speed held fixed; bridges averaged (no PWM ripple or dead time, so a false
trip from ripple through the 1 nF filter is not tested); FPGA limits
(registers 31 and 32) left out; one motor only; field weakening, where the
motor charges the bus through the diodes whatever the bridge does; no real
battery datasheet (whether a pack accepts 100 A); bench-supply capacitance;
the bulk capacitors' surge rating above 35 C; surge diode read by eye from
graphs; trip band ignores drift with heat and age; the 2 us logic delay is an
allowance, not a sum. Part 1's values are examples, not real parts.

## Known errors (hand-calcs review, 2026-12-10)
17 figures re-derived, 15 agree, 1 judged wrong:
- "The trip would be reached only if the battery and its lead had more than
  **0.107 ohm**" uses 60.3 V, the trip level at a rail of exactly 3.3 V. The
  board's lowest trip level is 58.2 V, so for every board to be safe the
  battery and lead need under about **0.082 ohm**. At the real nominal level
  (60.6 V, 3.318 V rail) it is 0.111 ohm.
- Same cause: "4.9 V under the trip's middle level" should be **5.2 V**. The
  2.8 V margin to the lowest level is right.
- No pass/fail changes: dual.py already checks against 58.2 V. Only the
  printed note in dual.py (lines 399-401) and DUAL.md prose (lines 120-122)
  need correcting.
- Open point (not an error): 100 A into the battery is over the 83 A the fuse
  carries warm; register 31 defaults to 0, no charging limit.

## Status
Passes, as recorded in the docs (not re-run for this summary). Part 1: all 9
comparisons within tolerance (largest gap 0.32 %). Part 2: 16 checks, none
failing, after the 2026-12-10 update (before it, 4 failed on the changed
circuit). Last changed 2026-12-10 (commit f89fa19).

---

# Lesson 05: motor plant (sim/05_motor_plant)

**Question.** Can a current loop be tested before any hardware exists? The test uses the motor written down as a few equations (the "plant") and a model of how the board measures current (shunt, amplifier, filter, converter). On the two-channel board (dual.py, DUAL.md), the lesson also asks whether 76 A can be held under the 80 A over-current trip.

**Answer in numbers.**
- run.py (earlier board, 30 A): the loop holds 29.995 A, inside one converter step of 80.6 mA. It reaches 63 % in 145.3 us, against 150.6 us by hand. Top speed is 13,554 rpm, against 13,445 by hand (0.8 %). The two ways of getting flux linkage (lambda) give 2.952 and 2.917 mWb, 1.2 % apart.
- dual.py (this board, 76 A): the loop holds 75.988 A. Top speed is 13,183 rpm at 50.4 V and 9,507 rpm at 36 V, both within 0.01 % of the hand figure. With the switching modelled and the rotor held, the current swings 4.53 A within each period. The winding peaks at 78.24 A and the comparators see 77.76 A, against a trip at 79.73 A.
- Room under the trip at 76 A: 1.97 A with every part at its printed value. DUAL.md says 0.20 A with the parts at their worst. With the motor winding 80 C hotter there is no room: it trips (worked by hand only). At 70 A, the FPGA's limit after reset, DUAL.md gives 6.29 A of room.

**What it proves about THIS board.** A PI controller using this board's real part values holds 76 A to within one converter step, on both filter settings. A PI controller corrects in proportion to the error and also keeps a running total of it; the part values are read from board/dual/circuit.py and channel_core.v. The shunt in the motor wire makes the slow filter usable for current. The FPGA's zero reading is needed: without it the loop settles about 0.12 A further off. The pacing of the target (8 A a period) is what keeps doubled gains under the trip; the filter is not. **Conclusion: 76 A holds only with typical parts and a cool motor. 70 A is the figure to rely on.**

**What it does not cover.** It does not run the FPGA's own code (that is lessons 14 to 16), its fixed-point arithmetic, or its feed-forward. The swing while the motor turns is not worked out (lesson 15 saw 76 A peaks with 70 A set). Left out of the trip budget: the comparators' and latch's delay, noise, a hot MOSFET, and the diode during dead time. Also left out: real switching edges, the amplifier's rejection of the 50 V jumps, phase C, the shared bus and the other channel, motor saturation, temperature and cogging. The inertia is assumed. Nothing has been measured.

**Known errors (board/reviews/hand-calcs-2026-12-10.md: 25 figures re-derived, 20 agree, 3 wrong).**
1. **Part 5, room at 76 A with the parts at their worst: the PASS becomes a FAIL.** The worst-case count leaves out two errors of the INA240 amplifier: its reference accuracy (0.165 A) and its input offset (0.05 A). The FPGA's zero reading removes them from the loop but not from the trip. The trip can fall to about 77.94 A, against 77.96 A seen. That is about -0.02 A of room, or -0.12 A if the converter's non-linearity is counted at both readings. DUAL.md's "0.20 A" should read "none". At 70 A there are still about 5.97 A of room. With 0.1 % divider resistors the room at 76 A is still about 1.0 A.
2. **Part 4, out of date with the circuit.** dual.py feeds the comparators the converter's switchable filter. Since the 2026-12-10 change, circuit.py gives the comparators their own fixed 1 k / 1 nF filter. Every verdict stands. Paced, the comparators see about 76.0 A, the right number for the wrong reason. With doubled gains they see about 100.8 A, not 98 A; it still trips.
3. **Part 2, a 44 mA gap left unexplained.** 40 mA of it comes from rounding the zero reading (code 2049.503 is reported as 2050). The model holds about 12 mA low, not 56 mA. The figure that DUAL.md calls 121 mA should be 157 mA. The rounding depends on the assumed converter supply current. No PASS/FAIL changes.

**Status.** DUAL.md (13:54, 2026-12-10) reports 34 checks, all passing, and run.py's checks also pass. Not rerun for this summary, because that work was read-only. Neither error 1 nor error 2 has been fixed in dual.py yet. Once error 1 is fixed, the "parts at their worst, 76 A" line should fail.

---

# Lesson 06: the heat path, over time

Sources: `sim/06_heat_path/README.md` (single channel, `run.py`), `sim/06_heat_path/DUAL.md` (two-channel board, `dual.py`), `board/reviews/hand-calcs-2026-12-10.md`. Nothing was run for this summary.

**Question.** How hot does a MOSFET's junction get, and how fast, when the controller carries a large current for a long time? The junction is the working silicon inside the MOSFET. Our limit is 125 °C; the datasheet allows 175 °C. The heat runs from the junction through the D2PAK tab and 90 plated holes, then through copper on the back and an insulating pad, into a frame held at 50 °C. The lesson treats that path as three heat stores in a chain. The resistances add up to 3.74 °C/W, which means every watt raises the junction 3.74 °C above the frame.

**Answer in numbers** (IPB027N10N5, frame at 50 °C, steady temperature):
- Single-channel `run.py`, 60 A: 71 °C with the motor turning, 80 °C held still with the pair sharing, 110 °C held still with one MOSFET taking it all. It is 90 % of the way there after 7.8 s.
- Two-channel `dual.py`, which counts more of the heat and uses the real 1 A / 2 A gate drive: 60 A gives 70 / 92 / 120 °C. 76 A held still with lesson 15's motor gives **115 °C** (112 °C with the resistance following temperature), and needs the frame under 60 °C. 70 A and 76 A with one MOSFET taking it all reach 143 and 158 °C, both over the limit.
- If the gate drive is 0.3 A (lesson 08's recommendation), 76 A held still reaches 150 °C.

**What it proves about this board.** The answer rests on the assumed figures. On those, 60 A can last indefinitely, and 76 A held still with lesson 15's motor stays about 10 °C under the limit. That holds only while the frame stays at 50 °C. The hole count and copper areas are measured from the board file, not assumed. 42 lines pass in `dual.py`, with 6 OPEN findings. The most important OPEN finding: nothing on the board acts on overheating, because the FPGA does not read the thermistors yet.

**What it does not cover.** None of this is measured. Hole plating (25 µm), the pad (0.5 mm, 3 W/m/K), the heat capacities and the frame temperature are all assumed. Halving or doubling any of the first three, or a frame at 75 °C, takes 76 A over 125 °C (133 to 165 °C). Other gaps:
- The frame's own warming is not modelled. Both channels put about 105 W into it at 76 A.
- Each MOSFET is modelled alone, with no heat from its neighbours.
- Stray inductance at the switching edges is not modelled.
- Bursts shorter than about 0.1 s are out of scope. The model is too slow there: check 4 matches 0 of 4 points on the datasheet's pulse curve.
- The case where two windings share the current (89.6 A), slow turning, and the shunt's own temperature are not covered.

**Known errors** (hand-calcs review: 42 figures re-derived, 40 agree, 2 wrong):
1. `run.py` `heat_still` (line 139) has no switching term. `heat_turning` does have one. The README says only "part of the switching heat" is left out, when for the held-still cases all of it is (about 4.6 W at 60 A with 0.3 A gate drive). The shared case should read about 97 °C, not 80 °C.
2. For the one-takes-all case, the two reviewers disagree. One counts that MOSFET's switching heat as well: 20.7 W, about 127 °C, so the "110 °C, never past 125 °C" claim fails at a share near 1. The other says a literal 100 % duty never switches, so 110 °C stands.
Neither error changes a PASS or FAIL, because both sides of each check use the same formula. Neither changes the two-channel result, because `dual.py` already counts this heat. Suggested fix: change the README wording, or mark it as superseded by DUAL.md. (The review's 06 entries cover only README/`run.py`, none on `dual.py`.)

**Status.** According to the docs: README checks 0 to 3d pass, and check 4 (the datasheet pulse curve) is reported, not pass/fail, with 0 of 4 points agreeing. `dual.py` has 42 passes, 0 FAIL and 6 OPEN, and is run by `make check` since 2026-12-10. The last commit touching the lesson is f89fa19, 2026-12-10. Not re-run for this summary (read-only), so the pass status is as documented, not verified today.

---

# Lesson 07: the buck regulator (`sim/07_buck_regulator`)

**The question.** Does a *constant on-time* buck regulator (a step-down
switcher with no clock, which fires each time its feedback pin falls to
a reference) get the ripple it needs at that pin to work, and what
frequency does it really run at? First asked of the 3.3 V regulator
inside the single-channel board's DRV8353 (README.md); redone for the
two-channel board in DUAL.md.

**The answer in numbers.**
- Old board (README): about 70 mV ripple at the feedback pin against
  25 mV least allowed. The rail ran at 3.317 V. At the board's 15 mA
  load the regulator ran at about 37 kHz, not the 100 kHz in decision 7.
  It found an inductor rated too low (now 0.75 A) and a current-limit
  resistor ten times too small (now 1.1 MΩ).
- Two-channel board (DUAL.md): the DRV8353 regulators are not used. Both
  are shut down (RT/SD to ground) and cost about 11 mW together. The same
  question is asked of the LM5164 that makes 12 V from the battery: 18.4
  mV at the pin with the battery empty (36 V), against TI's 12 mV
  minimum. Coil peak at most 998 mA against a limit of at least 1.25 A.
  On a quiet board (41 mA) the pulses come at 57 kHz, or 28 kHz as pairs,
  with 14 to 22 mV of ripple on the 12 V rail.

**What it proves about this board.** The two unused regulators are shut
down the way the datasheet says, and every pin is inside its rating. The
12 V regulator gets enough feedback ripple at every battery voltage. Its
coil is not driven to the current limit in normal running. The model's
arithmetic agrees with the hand figures, mostly within 2 %.

**What it does not cover.** Nothing is measured; no board exists. The
model is written from the datasheet, not TI's own model, and the hand
figures were refined until the two agreed. So agreement shows the
arithmetic is consistent, not that the real chip behaves this way.
Typical values only (the reference alone is ±1.5 %). The chip's sleep
between pulses is not modelled. Start-up, current limit and heat are
left to lesson 17. The datasheet does not say what to do with the other
pins of a regulator that is not used (logged as "no reference, design
decision"). It is not known whether quiet-board pulses come singly or in
pairs; that depends on the real capacitance. The 12 V ripple is not
followed on to the 5 V and 3.3 V rails or the current readings.

**Known errors (hand-calcs review, 2026-12-10).** None. Of 43 figures
re-derived independently, 41 agreed, and the lesson was judged wrong on
none. An older review (lessons-dual-2026-12-10.md, item
docs-or-check-17) said dual.py was not in `make check`. That is now
fixed: Makefile line 4 runs every `sim/*/dual.py`. Small open notes in
DUAL.md: the dormant regulators' VCC capacitors are exactly the 470 nF
minimum (a 1 µF part would remove the question). The 4 V bus ripple is
an allowance, not yet redone for two bridges.

**Status.** DUAL.md records `dual.py` passing, 90 PASS, 0 FAIL, exit
code 0, on 2026-12-10, and three planted faults each caught. Both
`run.py` and `dual.py` are in `make check`. Not re-run for this summary
(read-only).

---

# Lesson 08: dead time and overcurrent (summary)

Sources: `sim/08_dead_time_and_overcurrent/README.md` (one channel), `DUAL.md` (the two-channel board), `board/reviews/hand-calcs-2026-12-10.md` (the lesson 08 entries). Nothing was re-run for this summary.

## The question
The gate driver (DRV8353RS) has two protections of its own. One is **dead time**: a short wait so that both MOSFETs of a half-bridge are never on together. Both on together is **shoot-through**, a short across the battery. The other is a **VDS trip**: the driver measures the voltage across each MOSFET that is on and shuts down if it is too high. The question: which register settings make these protections work with the IPB027N10N5 MOSFETs, and does the two-channel board actually use those settings?

## The answer in numbers
- Gate currents: 300 mA in and 300 mA out (the driver's reset value is 1 A in and 2 A out). At 300 mA the phase node rises in about 79 ns at 50.4 V. The **bump** (the voltage the edge pushes onto the gate that should stay off) is 0.54 V at worst, against a lowest threshold of 2.2 V. A threshold is the gate voltage at which a MOSFET starts to conduct.
- At the reset setting the worst bump is **1.80 V**. That is over half of the 2.2 V cold threshold, and over the 1.06 V estimated at 175 C. By a straight line between the 25 C and 125 C figures, it crosses the threshold from about 87 C. A typical part has 1.1 V.
- Dead time: the FPGA waits 417 ns (15 clocks at 36 MHz), and the driver can add its own 400 ns. Diode heat while both are off: 1.17 W per half-bridge at 76 A, or about 2.2 W if the two waits add up (unverified).
- VDS level: the lesson chose 0.5 V, but for this 80 A board it should be **0.6 V (word 0x329)**. At 0.5 V a hot MOSFET trips at 79 A, which is below the board's own trip at 79.7 A. At 0.6 V the earliest trip is 94.8 A and the latest 283 A, against the MOSFET's 664 A pulse rating. The VDS trip protects against short circuits only. It does not limit current.
- Gate supply: 9.0 mA against 25 mA at 20 kHz.
- Five register words, written after **every** enable: the driver resets its registers whenever it sleeps (DRV p53).

## What it proves about THIS board
The FPGA never writes the driver's registers: `dual_top.v` holds `cs_drv_n = 2'b11`. So both drivers run on their reset values. That means 1 A and 2 A gate currents, retry after a trip, and a trip that stops only one half-bridge. The worst-case bump fails both of the lesson's rules. No circuit change is needed. The fix is in the FPGA: write the five words listed in DUAL.md, "The change proposed". In the hand-over simulation at 76 A, no current crosses through the low-side MOSFET in any case. Sim and hand figures agree within 1.2 %.

## What it does not cover
- Nothing is measured.
- Stray inductance is assumed to be 10 nH, so the spike figures (199 V as built, 81 V proposed) are only indicative.
- The body diode's stored charge is left out.
- The gate capacitances are treated as constant (see the errors below).
- It is not known how the driver's handshake and its own dead time combine with the FPGA's 417 ns.
- Current flowing into the bridge is covered by a symmetry argument only, not simulated.
- A short inside the bridge (2.18 J in the bus plus the battery) is not worked out.
- Tolerances of the trip resistors are not counted.
- Whether the FPGA can read back the register words at 9 MHz, and whether a register writer fits in the FPGA (98 % full), is not checked.

## Known errors (hand-calc review, 2026-12-10: 20 figures re-checked, 14 agree, 4 wrong)
1. **The dead-time rule is wrong and should FAIL with the proposed settings.** The lesson used Qgs / IDRIVEN = 123 ns. That is the wrong quantity: Qgs is the charge put in to carry 100 A, not the charge to take out of a full gate. The right quantity is (full charge - charge to threshold) / 300 mA, which is 257 to 418 ns. Twice that is 514 to 835 ns, more than the FPGA's 417 ns. As built, at 2 A, it is 63 ns and passes. The same error is in README.md lines 50 and 272 (the "400 ns is twice 123 ns" reasoning). With the proposed settings, safety then rests on the driver's handshake, which is unverified.
2. **The rise times at 60.3 V and 36 V are off by more than the tolerance.** The model treats the gate-drain capacitance as constant. The datasheet's own curve gives about -16 % at 60.3 V (about 78 ns, not 93.9 ns) and about +25 % at 36 V (about 72 ns, not 56.6 ns). The 50.4 V figures stand.
3. **The gap with both gates off is shorter, and the diode heat lower.** With the proposed settings the gap is about 240 to 250 ns, not 278 ns, and the heat per edge about 18.5 to 19.1 uJ, not 21.1 uJ. The model used the gate capacitance measured at 50 V for a gate whose drain is near 0 V. No verdict changes.
4. **The un-held bump at 60.3 V is overstated.** The lesson gives 3.38 V and "5 A for a moment". The datasheet curve gives about 2.0 to 2.1 V, and at most 2.9 V. The conclusion that the driver's hold is needed still stands, but because of minimum-threshold and hot parts.
- The 02_gate_drive review also says DUAL.md's 469 ns figure for the 300/300 mA row should read about 490 to 510 ns.

## Status
`dual.py` ends with SOMETHING FAILED: 3 checks fail and 49 pass. This is on purpose: the registers are not written. Last committed 2026-12-10 (f89fa19). Per error 1, a fourth check should also fail with the proposed settings. It still shows PASS, and the table has not been corrected. Whether `run.py` (one channel) passes is not stated in the README, and it was not re-run here.

---

# Lesson 09: bus capacitors (sim/09_bus_capacitors)

## The question
The bridges take current from the battery in sharp pulses, 20,000 times a second.
The battery lead has **inductance** (it resists fast changes of current), so it cannot
supply those pulses. Capacitors on the board must. The pulsing part is the **ripple
current**, measured as **RMS** (the steady current that would heat a part as much).
Ripple heats a capacitor, so each one has a ripple rating. The question: how many
bulk capacitors ("cans") of which kind does the board need, and how hard can both
motors be driven before the cans are over their rating?

## The answer in numbers
- One bridge makes 0.459 A RMS of ripple per amp of peak phase current, at its worst
  speed (where it uses 0.61 of the bus voltage). Hand method and simulation agree within 0.6 %.
- At 30 A: 13.8 A of ripple. The two "100 uF" ordinary electrolytics first drawn would carry
  3.3 A each against about 0.45 A. That rating comes from unverified search snippets, but a
  sevenfold gap is not close.
- The fix: Panasonic EEHZS1K101UP/UV hybrid cans (100 uF, 80 V, 15 mOhm). Rating
  3.5 A x 0.85 = 2.98 A each. Six per bridge, twelve on the board.
- Two-channel board (DUAL.md): both PWM counters run in step, so the two ripples **add in
  full** (0.919 A per amp, twice one bridge). Each can carries 2.47 A at 30 A in both motors
  (2.52 A with dead time and motor ripple), against 2.98 A: 18 % margin.
  **Limit: about 35 A all day in both motors.**
- Both at 60 A: 4.94 A per can. Both at 76 A: 6.25 A per can, 0.59 W. Fine for seconds
  (about 0.5 K warming in 2 s), not for long.
- Moving one counter by a quarter period would cut the ripple by about 79 % (0.196 A per amp).
  This is proposed but not made. It could put switching noise on the current readings.
- Bus swing at 76 A: 2.6 V. Braking bus 53.0 V + 2.6 V = 55.6 V, below the 60.3 V trip.

## What it proves about this board
- Twelve hybrid cans are enough for 30 A all day in both channels, if the cans share evenly.
- Nothing on the board stops 60 A or 76 A being held. Register 32 resets to 70 A with no time
  limit. The cans allow about 35 A. This is an open owner decision
  (decisions.md 41 k; check.py [14] is reported as FAIL/OPEN for this gap).
- 80 V cans sit close to the 75 V braking ceiling. This is also an owner's decision.

## What it does not cover
- How ripple is shared between the cans in one row (each row is treated as one lump). Only
  1.18 x the even share would take a can over its rating.
- Nothing is measured. The 30 cm lead, the 10 nH of copper, the can inductance and the bus copper
  are guesses or formulas, and the layout is not finished. The 620 kHz ringing (Q about 5) depends on them.
- Heat around the cans beside the MOSFETs, and how long they last. The 2 J/K is assumed.
- Real switching edges and spikes. The current in the ceramics has no hand figure. Section 2's
  current split is a consistency check, not evidence.
- The other capacitors on the bus, and battery voltages other than 50.4 V.

## Known errors (hand-calcs review, 2026-12-10)
19 figures re-derived, 18 agree, 1 judged wrong:
- **Status only, not the number.** DUAL.md ("not re-read ... unverified", lines about 141-149) and
  dual.py (docstring lines 19-21; comment line 74; print line 387; plot label line 468) still call
  the 2.98 A / 15 mOhm / 80 V rating unverified. It has since been read in
  docs/datasheets/panasonic_zsu.pdf p2 (0.85 applies at 20-30 and 30-50 kHz). datasheet-log.md
  closes the item. decisions.md 41 k still says the catalogue "could not be downloaded".
  This is a documentation fix. No PASS/FAIL result changes.
- The ceramics' 1 uF at 50 V and 35 mOhm are still read by eye from curves. They carry under
  0.1 A at 40 kHz, so no verdict moves.
- (Fixed already: the README now says shared-PWM ripples add in full, as lessons-dual docs-or-check-8 asked.)

## Status
Not run for this summary (read-only). Last record: DUAL.md says dual.py prints 30 PASS and
exits 1 on any failure. dual_bus_capacitors.png was regenerated 2026-12-10 14:54. run.py (the
one-bridge lesson) runs in about 3 s. Committed in f89fa19 (2026-12-10). Passes as last recorded.
The board-level limit it exposes is still open.

---

# Lesson 10: current sensing (summary)

Sources: `sim/10_current_sensing/README.md` (old one-channel prototype), `DUAL.md` (this board), `board/reviews/hand-calcs-2026-12-10.md`. Nothing was run for this summary.

## The question
Can the board measure each motor phase current accurately enough, often enough, and over the whole speed range, for the controller to steer on it?

## The answer in numbers (two-channel board, DUAL.md)
- Chain: 0.5 mOhm four-terminal shunt in each motor wire, INA240A1 amplifier (x20), 1 kOhm / 1 nF filter (+15 nF switchable), two ADS7038 converters per channel.
- Range -160 to +145 A; one count (one step of the converter's number) = 80.6 mA. Gain 20 is the only INA240 gain that fits (gain 50 stops at +58 A).
- Hardware trip +/-79.7 A, inside the range; the 76 A the board holds also fits.
- Amplifier offset +/-50 mA (old board: +/-6 A). Largest error at full current: the shunt's 1 %, 0.76 A.
- Readings settle 4.46 us after a switching edge; the chain shows current 1.40 us late.
- The two readings the current loop uses (A and B, taken at one instant) are within 0.24 A at 60 A; all three settled up to 72 % of full voltage, and A/B still within 0.40 A at full voltage.
- Phase C is read 1.97 us later: 2.1 A off at 60 A, 7500 rpm. The loop does not use C.
- The 100 kOhm that keeps the 15 nF charged costs 1 % (0.59 A at 60 A) while turning. The slow filter reads the true average but 16 us late (7.5 deg at 11 000 rpm).

## What it proves about THIS board
The old prototype's blind spot (no trustworthy current above about 53-70 % of full voltage, because the shunt sat under the low-side MOSFET) is gone: with shunts in the motor wires the current is always visible. The netlist check confirms the gate driver's amplifiers are tied off and that each amplifier input touches only its shunt's sense pad (a proper Kelvin connection, which rules out the 14 % copper error the old board could have).

## What it does not cover
The INA240's output jump at each switching edge (lesson 11; the largest thing missing); the INA240 at 3.3 V (table is for 5 V); its real, slower step response; the other channel's switching; ringing; what the sampling capacitor holds between readings (0.67 A is the worst case); the 100 kOhm/15 nF in the time simulation; the closed loop; field weakening; the routed layout; shunt heating (datasheet not read); noise.

## Known errors (hand-calcs review, 2026-12-10)
1. **Rail is 3.318 V, not 3.3 V.** dual.py hard-codes VS = 3.3. At the board's real nominal rail the trip is +/-80.16 A (not 79.73), one count 80.95-81.01 mA (not 80.57), range +145.9 / -160.9 A. No PASS/FAIL changes (hand and sim share the assumption), but the FPGA's fixed amps-per-count would carry a 0.5 % gain error. The regulator's +/-2 % reference tolerance spreads the trip over about 78.6-81.8 A, and nobody carries that yet.
2. **"The trip is 16 us slower in the slow setting" is stale.** Since the audit fix, the comparators read their own fixed 1 kOhm / 1 nF filter from the amplifier output, not the switched ADC filter. Trip delay is the same in both settings. Text in DUAL.md (section 2) and dual.py's FINDING string should be corrected. No PASS/FAIL changes.

## Status
- README.md (old prototype, `run.py`): not in `make check`.
- DUAL.md (`dual.py`, run by `make check`): **FAILS** as of 2026-12-10, 68 pass / 1 fail. The failure is a real fault in FPGA code, not the circuit: `fpga/dual/rtl/channel_core.v` line 35 still has `C_LATE = 27` (5.3 us) where the converter link samples C 1.97 us after A and B (should be 10). No false stop is expected, but it uses 4.3 A of the 5 A sum-check margin. Lessons 14 and 15 must be rerun after the fix.

---

# Lesson 11: measuring current in the motor wire

Sources: `sim/11_inline_current_sensing/README.md`, `DUAL.md`,
`board/reviews/hand-calcs-2026-12-10.md`. Nothing was run for this summary.

## The question
If the current-sense resistor (the **shunt**, 0.5 mΩ) sits in the motor
wire instead of under the low-side MOSFET, with one INA240A1 amplifier
(gain 20) per phase, can every phase current be read in every PWM period,
at every speed? And what does it cost in range, accuracy, heat and voltage
margin?

## The answer in numbers
- Range −160 A to +145 A; one converter count = 81 mA; amplifier offset
  50 mA max (lesson 10's was 6 A); noise 0.42 counts r.m.s.
- The reading is 1.40 µs late: 0.79° at top speed (0.93° with slow settling).
- Every phase is read at every duty up to 100 %, **on one condition**: read
  each phase at whichever quiet moment (middle or start of the period) is
  further from its own last switching edge. Read only at the middle, the
  edge disturbance needs 6.1 µs of blanking, so readings fail above 75 % duty,
  no better than lesson 10.
- Shunt heat 1.8 W worst (60 A held still) against a 6 W rating.
- Thinnest margin: amplifier common-mode (the voltage both inputs ride at)
  80 V recommended vs. a 75 V bus ceiling: 5 V.

## What it proves about THIS board (DUAL.md, two-channel board)
- Parts are fine: range −160/+145 A, trip at ±79.73 A, shunt 2.9 W at 76 A
  held still, voltage margin widened to about 13-14 V.
- **The FPGA does not meet the condition.** It reads A and B once, 1.61 µs
  after the middle. Above 79.5 % duty (~8 000 RPM on a full battery) a
  reading can be 1.4 A off at 12 200 RPM and up to 22 A at the very top.
- **The trip may fire falsely.** The same edge disturbance at the trip
  comparators makes current flowing in look ~7-11 A larger for ~2 µs, so
  76 A held still or 70 A turning could trip with no real overcurrent.
- Both rest on one datasheet picture (INA240 SBOS662C p9, figs 7-21/7-22)
  read by eye, part gain not stated. If it is the gain-200 part, both
  effects are ten times smaller. Must be measured on the first board.

## What it does not cover
Switch-node ringing (eats the voltage margin); the real edge disturbance
on our board; disturbance from other phases' edges; one converter reading
three phases 2.1 µs apart (up to ~8 A); the slow filter setting; the 3.3 V
supply (datasheet table is at 5 V, assumed same); shunt derating and its
terminal temperature; Kelvin layout; the FPGA change to read at both
moments (proposed, not designed; a start-of-period reading is 25 µs older).

## Known errors (hand-calc review, 2026-12-10: 18 re-derived, 15 agree, 4 wrong)
1. **Trip dip from two close edges is ~11 A, not 8.3 A.** Safe current into
   the bridge falls from ~71 A to ~68.5 A; the "lower FPGA limit" option from
   ~65 A to ~62 A turning. The 24.3 kΩ / ±90.5 A option still clears (87.2 A).
   No PASS/FAIL changes, a design choice does.
2. **Phase lag 0.916° should be ~0.942°** (and −0.140° → −0.113°): the check
   leaves out the 100 kΩ / 15 nF branch drawn on the board. Off by more than
   its 0.02° tolerance; ~0.03 A in practice. Hand and sim share the same
   simplified model, so the pass proves little.
3. **Trip comparators watch their own fixed 1 kΩ/1 nF (M<n>_TRIP_x),** not
   the converter's filtered signal. No 0.99 % loss; trip at ~79.7 A, not
   80.5 A. Wording is out of date.
4. **Bus after both channels trip: ~66.4 V worst, not 65.77 V** (uses 1.5·I²
   where an unbalanced set gives 2·I²; ~67.0 V with low electrolytics).
   Margin to 80 V ~13 V, not 14 V. Hand and sim share the assumption.

## Status (as recorded, 2026-12-10; not re-run)
- `run.py` (single-channel): all checks pass (STATUS.md, 2026-11-27).
- `dual.py` (two-channel board): **FAILS 3 checks, exits 1**: FPGA reading
  change of 22 A vs. one count allowed; 76 A held still flowing in passes
  the trip for 1.75 µs; 70 A turning for 1.24 µs. Under `make check` since
  2026-12-10, so `make check` fails on this lesson. The failures are the
  cautious reading of an unverified figure, not a confirmed fault.

---

# Lesson 12: power on (sim/12_power_on)

**The question.** What happens when the board is switched on? On the old one-channel board, does the button, battery switch and hold gate start the board and keep it on? On the two-channel board, where all of that was cut on 2026-12-09, what happens when the battery is simply plugged in?

**The answer in numbers.**
- *One channel (README.md, run.py).* As first drawn it could not stay on. The hold gate pulled `ON_REQ` low as soon as 3.3 V came up, so the board switched on 22 times in the first second (run A). A diode fixed it (run B). The FPGA takes over after 4.07 s, so the button must be held for about 4 s. Letting go at 2 s switches the board off (run C).
- *Two channels (DUAL.md, dual.py), with the battery circuit.py assumes (50.4 V, 0.05 ohm, 0.5 m lead).* The inrush (the rush of current into empty capacitors) peaks at 784 A by hand and 787 A simulated. That puts 30 A²s on the fuse, 0.6 % of what melts it. The bus peaks at 50.4 V, under the 80 V limit. It rises at 0.64 V/µs, under 2 V/µs. With typical MOSFETs the gates reach 1.51 V (high side) and 1.29 V (low side), under the 2.2 V least threshold, so no current flows through a leg. With the worst MOSFET on a 100 °C board, 6.0 A flows for 0.18 ms. The lesson reads the MOSFET's limit as 19 A.
- *Stiff sources.* At 20 milliohm or less, the margin on the MOSFETs is gone. The bus stays under 80 V only while source plus lead resistance is more than 9.64·√L − 1.5 milliohm (4.9 milliohm at 0.45 µH). A bench supply with no source resistance can push the bus to 86 V. A 5 ohm pre-charge resistor cures all of it: 10 A of inrush, and 0.71 V on the gates.

**What it proves about THIS board.** With a 50 milliohm battery, plugging in is safe. The fuse, the 80 V parts and the gate driver's VDRAIN pin all stay inside their limits, and typical MOSFETs stay off. It also proves that the cut parts (button, TPS4811 switch, hold gate) are absent from circuit.py. The one-channel results apply only to the old board.

**What it does not cover.** The 0.05 ohm battery is an assumption with no datasheet behind it. Three values are read by eye from the MOSFET datasheet: the Crss curve, how the threshold falls with heat, and the safe operating area. The current law just above threshold is good to a factor of two at best. dual.py does not compare its peaks with the capacitors' 100 V surge rating or 100 A inrush rating. Also not covered: a bouncing plug, plugging in while the motor turns, reverse polarity, the regulators' start (lesson 17), FPGA pins while it loads (lesson 20), the spread of the driver's 150 kilohm, layout inductance and the spark. On the old board, the regulators were not simulated (the 3.3 V delay of 6 ms was a guess).

**Known errors (hand-calcs review 2026-12-10: 22 figures re-derived, 17 agree, 3 where the lesson was judged wrong).**
1. *The threshold's fall with heat is understated.* The review says it falls by about 0.61 V from 25 to 100 °C, so the least threshold is about 1.59 V hot, not 1.65 V. The hot worst-case leg current by hand becomes about 9.5 A, not 7.1 A. That is outside the row's 30 % tolerance. The "factor of three to spare" shrinks to about 2.4, and the stiff-source edge moves to higher resistance.
2. *The safe operating area at 25 V is read too low.* The review reads about 95 A for 100 µs, so the MOSFET stands about 26.6 A, not 19 to 20 A. This error is conservative and roughly cancels error 1. The "MOSFET stands" column in the stiff-source table is about 25 % low.
3. *The worst-case Crss scale is too small.* The lesson uses 1.48. The review says about 1.75 (datasheet Crss 93/53, Qgd 34/23; neither maximum is production-tested). With 1.75 the worst gate reaches about 2.44 V. Then even at 25 °C, 2.3 to 2.5 A flows, and the 100 °C, 50 milliohm row reaches about 25 A, over the SOA reading. This points the same way as the lesson's own proposal: a pre-charge step or gate-to-source resistors.
None of the three has been corrected in the lesson yet.

**Status.** DUAL.md says `python3 dual.py` ends with exit code 0 (32 PASS). It was not re-run for this summary (read-only). The files were last committed on 2026-12-10 (f89fa19), and dual.png is dated 2026-12-10. The PASS rests on the 1.48 Crss scale and the 1.65 V hot threshold, both judged wrong above. With the corrected figures, the worst-case rows would probably fail or have no margin left. No 12_power_on target was found in the Makefile.

---

# Lesson 13: over-voltage ladder (sim/13_overvoltage_ladder)

**Question.** If a motor is braking and the battery stops taking current (its fuse or its protection opens, or the plug is pulled), the braking power can only go into the bus capacitors. Does the bus stay under 80 V? 80 V is the limit of the gate drivers (DRV8353 p10) and of the bulk capacitors (Panasonic ZSU p2). The "bus" is the board's supply rail.

**Answer in numbers (two-channel board as drawn, DUAL.md).**
- There is no brake resistor. The only thing that acts is each channel's over-voltage trip, a comparator that switches that bridge off and keeps it off. It now has its own divider with a 1 nF filter (3.2 µs lag) and 0.1 % resistors. Trip level 60.6 V, between 58.2 and 63.1 V over the tolerances.
- Worst peak, case C (both motors braking at 76 A, trip at its highest, surge diode at its latest): **68.0 V simulated, 68.2 V by hand, 12.0 V under 80 V.** Both motors at 80 A (the overcurrent trip): 68.4 V. One motor at 60 A: 62.5 V. Both at 60 A: 64.3 V.
- Before the 2026-12-10 audit the comparator read the converter's 100 nF reading (317 µs lag). The trip came 8 to 14 V late and case C reached **81.1 V**, over the limit.
- A motor spun with the bridges off charges the bus to its own voltage: 56.6 V at 15,600 rpm. That would reach 80 V at 21,600 rpm.

**What it proves about this board.**
- The audit's fix (decisions.md 41 j) keeps the bus under 80 V for lesson 15's motor, at any braking current up to the 80 A overcurrent trip.
- The protection steps are in order. The trip's highest level (63.1 V) is 1.3 V under the surge diode's earliest start (64.4 V). The trip's lowest level (58.2 V) is 2.8 V above the bus during hard braking with a battery connected (55.4 V), so normal braking does not trip it. Both margins are small.
- After a trip the bus stays charged at about 68 V. Nothing on the board discharges it quickly.

**What it does not cover.**
- The FPGA's control loop. Braking is modelled as a constant power, so 68.0 V is an upper bound, not a prediction.
- One channel tripping before the other.
- Other motors, braking above 12,900 rpm (field weakening), and currents above 80 A. For a trip at standstill at 80 A, the limit is a motor of up to 149 µH per phase.
- Heat in the surge diode beyond one rough check. The ceramic bus capacitors. Resistor drift with heat and age. Worst-case delays (only typical delays are given in the datasheets).
- Over-speed with the bridges off is not limited by any part. The FPGA must enforce that limit (decisions.md 41 d).

**Known errors (hand-calcs review, 2026-12-10).** 26 figures re-derived, 23 agree, 2 judged wrong. Neither changes a PASS/FAIL result.
1. Item 6 says that before the audit the bus just reached 80 V at **63 A per motor**. The reviewers found **about 67 to 68 A** (medium confidence). The hand sum treats the bus rise in the first stage as a straight line. With the old 317 µs filter, that puts the gates-off voltage about 0.6 to 0.7 V too high. This only affects the retired circuit.
2. Item 7 says the largest filter that keeps case C under 80 V is **99.9 nF**. The reviewers found **about 105 to 110 nF** (medium confidence). The cause is the same straight-line error, and it errs on the safe side. The 1 nF design choice is unaffected.

**Status.** DUAL.md reports **23 PASS, 0 FAIL** on the circuit as drawn, using the 0.1 % parts. It was last committed on 2026-12-10 (f89fa19). This summary did not re-run it. Note that board/features.md (line 124) and decisions.md (line 1362) still say dual.py was not re-run after the audit. Either those notes are out of date or DUAL.md is, and one run would settle which. The original single-board lesson (README.md, run.py) is the reference board only. Its figures (trip at 60.3 V, motors up to about 145 µH) do not apply to this board.

---

# Lesson 14: closed loop (sim/14_closed_loop)

**The question.** Can the FPGA's real code, unchanged, take commands over CAN FD and control two motors through the board as drawn in `board/dual/circuit.py`: current, speed and position? And does the board stop itself safely when something goes wrong? This is a **co-simulation**: the Verilog (turned into C++ by Verilator), a circuit solver for the board, and two motor models run together, one 36 MHz clock tick at a time.

**The answer in numbers** (README table; hand figure in brackets)
- CAN FD: 297 frames, all acknowledged.
- Current step, rotor held: 30.00 A for 30 A asked; 63 % in 0.51 ms.
- Wire to battery negative: every gate off 2.08 us after 80 A, peak 130 A (2.20 us; under 156 A).
- 10 A of torque, free rotor: 56.8 rad/s after 19.5 ms (57.1).
- Speed 200 rad/s: 199.95 rad/s, no overshoot, 5.55 A (200.18, 5.48 A).
- Position hold under 0.15 N.m: pushed back 31.5 counts (31.0).
- FPGA clock stops, no voltage on motor: watchdog turns both bridges off in 0.94 ms (under 1.0 ms).
- FPGA clock stops, bus across motor: overcurrent trip in 35 us, peak 84 A (30.6 us; under 91 A).
- Both MOSFETs of a half-bridge on at once: never.
- Solver against ngspice on the board's own circuit: within 0.03 %.

**What it proves about this board.** The control code and the circuit work together in simulation. It found five real faults, all fixed: a filter change that tripped the bridge (fixed with twelve 100 kOhm resistors on the board), and four in the code (gate driver wake-up wait, phase C fault check, reading delay, speed-loop wind-up). The hardware overcurrent trip, not the watchdog, is what saves the bridge if the FPGA's clock stops. A short between two motor wires does not trip anything; the loop just holds the current. Whether that is wanted is the owner's decision.

**What it does not cover.** Anything a real board adds: noise, offsets, tolerances, heat, layout, real switching edges (switches are on/off resistances). Blocks not in its netlist: supplies (3.3 V is ideal), CAN transceiver and isolator (CAN is fed in at the FPGA pin), sensor port, module socket (lessons 17 to 20 simulate these separately). Finding the rotor at power-up. A short at the board's own pads (the fault includes 2 uH of cable). Over-voltage, temperature inputs and the second converter are modelled but not exercised. Rotor inertia and friction are assumed. Note: the README still says the FPGA design was not placed and routed; commit 396fdb4 says it now places, routes and meets 36 MHz, so that line is out of date.

**Known errors (hand-calcs review, 2026-12-10).** Neither changes a pass or fail.
1. Clock stop with the bus across the motor: the hand figure of 30.6 us is about 11 % low. The correct figure is about 34 us (33.8 to 34.2 us), against 35 us simulated. The hand calculation leaves out the resistance drop in the winding, MOSFET and shunt. It also starts from 20 A when the winding in series carries 17.3 A. The tolerance (plus or minus 14.3 us) is so loose that a much worse result would also pass. The README's "passes 80 A in 30 us" should be about 32 us.
2. Watchdog: the README's reason ("last kick up to one PWM period before") is wrong. The two channels run in lockstep, so the kick toggles once per period. That makes one rising edge every two periods (100 us), and the right window is 0.90 to 1.00 ms. The 0.94 ms result fits this. The check's lower bound (one PWM period) is not a hand bound.

**Status.** Passed when last run (its README results; saved outputs from 2026-12-09 and 2026-12-10, last 14:29). **Not re-run since the circuit audit of 2026-12-10** (`board/features.md`: "builds but was not re-run"). So its results describe the circuit as it was before the audit's 22 added parts and its rewiring.

---

# Lesson 15: how much the board can do (`sim/15_limits`)

**Question.** With the FPGA's own code driving the two-channel board and the lesson's motor (ODrive D5065 figures), how much current, torque, speed and power can one channel give? And what battery does that need?

**Answer in numbers** (from the README; full battery is 50.4 V with 0.05 ohm, low battery is 36 V with 0.10 ohm):
- Held with the rotor clamped: 76 A (2.33 N m). At 86 A the board's own trip (80 A) acts in 0.25 ms.
- 60 A held up to 11,080 rpm (full) or 6,600 rpm (low). Shaft power at that point ("corner"): 2,025 W or 1,208 W a channel.
- Top speed with almost no load: 12,900 rpm (full) or 9,250 rpm (low). Field weakening (current set against the magnets so the motor can turn faster) gives 15,600 rpm.
- Battery current: about 47 A a channel at the 60 A corner, so about 95 A for two (worked by hand, not simulated). A battery of 12 cells, able to give 100 A, with 0.05 ohm or less including the lead.
- The FPGA's reset limit on a winding's whole current (register 32) is 70 A. At that limit the worst peak in a winding was 76 A.

**What it proves about this board.** The circuit needed no change. The FPGA needed six fixes in the first run, three more after the evening review and one more on 2026-12-10, all in its code. Torque is set by the current trip and speed by the battery voltage. The battery current limits (registers 30 and 31) and field weakening work as set, within 0.5 % of the hand figures. A stop the FPGA can see coming (the host takes away 'run', or the heartbeat is lost) brakes from 15,300 rpm in 71 ms, then switches off with no current flowing. Each figure is checked against a hand figure in `run.py`.

**What it does not cover.**
- Heat. 76 A is a short-term figure (with typical parts and a cool motor). 70 A is the figure with part tolerances counted (`sim/05_motor_plant/DUAL.md`).
- Any other motor or battery: a battery that refuses charge, or whose voltage sags over time.
- Iron losses, saturation, cogging and converter noise.
- A hard stop (the trip, the stop line, a gate-driver fault) above base speed: 12.5 A flows through the MOSFETs' diodes, unasked.
- The 2 A the FPGA still misreads along the magnets at top speed. The cause is not found.
- Two channels at the corner together: lesson 15 ran 30 A + 60 A only.

**Known errors** (`board/reviews/hand-calcs-2026-12-10.md`: 16 figures re-derived, 11 agree, 3 wrong). None changes a PASS or FAIL.
1. **Braking current is understated.** The README's "returns up to 26 A" is a net figure: channel 1 was still drawing about 0.9 kW at the same moment. One channel braking at 60 A from top speed returns about 35 to 43 A. Two channels braking together return about 83 A. That puts the bus at about 54.5 V with 0.05 ohm and 58.2 V with 0.10 ohm, and it reaches the 60.3 V over-voltage trip at about 0.13 to 0.15 ohm. The battery advice needs a braking limit. The hand check is circular: it uses the simulated current.
2. **The diode-current threshold uses the wrong formula.** Current starts when the line-to-line peak passes bus + 2 x 0.7 V (about 14,000 rpm), not at 2/pi x bus (about 15,040 rpm). The lesson's 6.9 A hand figure is about half the simulated 12.5 A. A time-stepped bridge model gives 14.2 A. The check passes only because it is loose (3 times, or 10 A).
3. **The clamped-heat gap is explained wrongly.** The simulation is 2.6 % above the 731 W hand figure, and the README blames switching loss. The simulator has no switching loss. The gap is mostly bus-capacitor ESR (13.5 W), then body diodes during dead time (3.4 W) and current ripple (1.1 W).

Elsewhere, `board/HANDOVER.md` S4-01 lists weak checks for lessons 14 to 16: tolerances that hide errors, claims with no check, and hand figures that are not independent.

**Status.** The README reports every check passing. The last run's outputs (`sim/14_closed_loop/build/limits_*.summary`, `limits.png`) date from 13:42 to 13:45 on 2026-12-10. The handover counts 38 checks. Lesson 15 is not run by `make check`, and it was not rerun for this summary. Part 7, the stop fixes, exists only on the unmerged BR-PROT branch, and its README there still has the placeholders PART7A and PART7B. After the branches are merged, the lesson must be run again with today's FPGA code.

---

# Lesson 16: the board identifies a motor, then controls it

Source: `sim/16_identify/README.md` (no DUAL.md for this lesson), `board/reviews/hand-calcs-2026-12-10.md` (two entries), `board/reviews/claims-2026-12-10.md` items 23-25. Nothing was run for this summary.

## The question
Given only a safe test current (register 17), can the FPGA's own code (`fpga/dual/rtl/identify.v`) measure an unknown motor's resistance R, inductance L, pole pairs, sensor direction, sensor offset and back-EMF constant (volts per unit of speed), set its own current-loop gains (kp, ki) from them, and then deliver the torque asked for?

## The answer, in numbers
Yes, for five made-up motors (25 to 350 mOhm, 16 to 900 uH, 4 to 21 pole pairs, two with backwards sensors). It takes about 1.1 s per motor.
- R within 1 % (tolerance 5 %). Pole pairs and direction exact.
- L: +7 % on the quickest motor (17.1 of 16 uH), within 2 % on the other four (tolerance 10 %, widened from 8 %).
- Sensor angle within 3.1 electrical degrees (tolerance 8). Back-EMF constant within 3 % (tolerance 6 %).
- Current afterwards within 1 % of the asked figure (tolerance 5 %).
- Twelve faults were found, all in the FPGA's code, all fixed. Finding 12 (the converter's 80 mA steps skewed L by up to 13 %) is fixed by making the inductance step eight times with shifted currents.

## What it proves about THIS board
The identification logic, simulated on this board's circuit (its current-sense range of 165 A and 3.2 mOhm of board resistance), works for a range of motors, one motor per board. No circuit change was needed. One shared block serves both channels; a start on one channel while the other is measuring is refused with flag 4 (seen once in a scratch script).

## What it does not cover
- No converter noise; no inductance that falls with current (saturation); one L only (motors whose two axes differ are not covered).
- A rotor that cannot turn freely (geared or loaded); a sensor other than 8192 counts, or no sensor.
- Reading results over CAN; two starts at once is not in `run.py`.
- Each motor is run once, from one starting angle. The servo's awkward start (near a balance point) passed by luck.
- The current range is coarse for the two small motors (higher-gain option in `decisions.md` 37).

## Known errors (reviews of 2026-12-10)
1. **Gain check is not independent.** `run.py` lines 113-114 divide the hand gains by the halving count the FPGA reports. Applied to the model's 900 uH, the rule needs 3 halvings (kp about 16417, 125 Hz loop). The board measured 886 uH and used 2 (kp about 32324, 250 Hz). An independent check would FAIL. The servo sits on the edge: a measured L of 898.1 uH flips it. A check that halves too often cannot fail.
2. **Finding 1's step is wrong by 2x.** One PWM count is Vbus/900 = 56 mV of leg voltage (37 mV phase to neutral, about 1.3 A), not 28 mV. The conclusion stands. The same error is in the `foc_core2.v` header.
3. **Motor 1's +7 % L is unexplained.** `quantization.py` predicts at most about 1.3 % after the fix. About 6 % has no traced cause.
4. **`quantization.py` docstring:** the no-rounding error is -1/(24 tau^2), not -1/(24 tau), and its check allows 0.5 % where the README claims 0.1 %.

## Status
`run.py` passes (run of 2026-12-10, after finding 12). It had failed overnight on 2026-12-09. It is in `make check` through the `sim/*/run.py` loop, and `quantization.py` is listed on its own. The four errors above are open. None changes a printed PASS, but error 1 would if the check were made independent.

---

# Lesson 17: the 12 V, 5 V and 3.3 V supply rails

Source: `sim/17_supplies/README.md` (there is no DUAL.md for this lesson) and `board/reviews/hand-calcs-2026-12-10.md`. Nothing was re-run for this summary.

## The question
Do the board's three supply rails (battery bus to 12 V with the LM5164, to 5 V with the TPS62933, to 3.3 V with the TLV62569P), as drawn in `board/dual/circuit.py`, come up in the right order, hold their voltage at the worst load, and leave room for the FPGA module? A **buck regulator** steps a voltage down by switching a coil on and off. If the coil's current peak goes past what its core can carry, the coil **saturates** and the current runs away.

## The answer in numbers
- Voltages: 12.20 V, 5.004 V and 3.318 V from the feedback dividers. The simulation agrees within 1 %.
- Coil current at the worst load (both encoder cables shorted): 12 V coil about 0.67 A, peak 1.0 A, against the chip's lowest limit of 1.25 A. 5 V coil 1.55 A, peak 2.0 A, against 4.2 A.
- Start-up: 12 V is up in 2.9 ms. 5 V starts at 3.6 V on the 12 V rail and takes 4.8 ms. 3.3 V starts at 2.4 V on the 5 V rail. Nothing starts twice.
- Load step (both encoders shorted at once): the 5 V rail dips about 60 mV (1.2 %).
- Bus from 36 V to 63.9 V: the 12 V chip stays near 316 kHz. Its shortest on-time is 626 ns, 13 times the 50 ns minimum.
- Module headroom: circuit.py assumes 200 mA. The 12 V rail runs out first. The chip's current limit is first touched at about 0.7 A of module current with both encoders shorted, and at about 1.9 A with normal encoders.

## What it proves about this board
It found one real fault. The 12 V coil (SRN8040TA-680M, 1.75 A saturation) saturated at the same current the chip's limit can reach, where TI asks for a coil rated "well above" the limit. The coil was changed to an SRR1208-680YL (2.6 A typical). That costs about 97 mm² more board and makes it the tallest supply part, and it needs a footprint of the board's own. The script also puts the old coil through the check and passes only if the old coil is refused. The 3.3 V rail rises before the 5 V rail. The chip allows this.

## What it does not cover
- Switching losses: the model's switches are ideal, and heat comes from TI's efficiency curves read by eye.
- Ceramic capacitors losing capacitance under DC voltage.
- The TPS62933's hiccup (stop-and-retry) after an overload.
- A slow or bouncing battery bus, and the battery input itself.
- Tolerances beyond the named cases, temperature drift, noise and layout.
- Thermal resistances are for TI's test boards, not this board.
- Whether the FPGA module minds the order its rails rise in, or how much current it really draws.
- 36 V as "battery empty" is an assumption.
- The new coil's 2.6 A is a typical figure. The datasheet gives no minimum.

## Known errors (hand-calcs review, 2026-12-10: 22 figures re-derived, 17 agree, 2 judged wrong)
1. **3.3 V ripple is about 3 times too low.** The lesson and its model both assume one 0.6 A pulse per light-load event, giving 368 kHz and about 11 to 12 mV. TI's own curves show about 160 kHz (145 to 185 kHz), with about 0.8 uC per event. That gives about 30 mV (27 to 36 mV) on the printed 18.7 uF, and possibly about 50 mV once the ceramics lose capacitance. The check compares the model with a hand figure that shares the same assumption, so it cannot catch this. Use at least 30 mV in the current-reading error budget, because this rail is the converters' reference. No PASS/FAIL changes.
2. **12 V chip heat is labelled wrongly.** "About 32 °C above the board" is really 32 °C above the surrounding air (RθJA 43.4 °C/W, on TI's test board). Measured from the board it is about 12 °C. The junction is about 92 °C against the 125 °C budget, so it still passes. Only the wording needs fixing.

## Status
Passes: 32 PASS, 0 FAIL on 2026-12-10, after the 12 V coil change (it was 31 PASS, 1 FAIL before). Claims-audit fixes [29] and [34] were made the same day and it still passed 32. The two review errors above are not yet fixed in the README or in run.py.

---

# Lesson 18: the CAN bus and the stop line (sim/18_can)

**The question.** Does the board's CAN bus work at 1 Mbit/s, and at 2 Mbit/s
for the fast part of a CAN FD frame? Does the stop line always make the
board stop when the stop wire goes low, breaks, or the cable is pulled
out? CAN is a two-wire bus. The stop line is one extra wire: high means "run".

**The answer in numbers** (as the README prints them)
- Bus level between the wires: 1.68 V with both 120 ohm end resistors. A receiver needs 0.9 V.
- Letting go: the bus is recessive after 32 ns with both end resistors, 35 ns with one,
  and 12 us (12 bit times) with none. So the end-resistor jumper must be fitted on the last board.
- 1 Mbit/s: one board's loop is at most 314 ns. Two boards can share 15 m of cable at the worst, 35 m typically.
- 2 Mbit/s: 47 ns to spare when sending, 45 ns when receiving.
- Stop wire driven low: RUN is under 0.8 V after 0.24 us (0.23 us by hand). Cable pulled out: 0.32 us (0.31 us by hand).
- 5 V wire broken, stop wire still high: RUN goes low within 21 ms by hand (19 ms simulated), about 2 ms if the chips draw their typical current.
- 24 V on the stop wire by mistake: the board survives it but does not detect it.

**What it proves about this board.** The lesson found three faults in the stop
line as first drawn. These were changed in `board/dual/circuit.py` on 2026-12-10:
the stop signal now crosses the isolator upside down (a NOR gate instead of an AND gate),
and a BAS16L diode with a 2.7 kohm bleed resistor replaces the Zener diode.
The cost is one 0603 resistor and 1.9 mA from the cable's 5 V. The old circuit
stays in the script as a planted case that must still fail.

**What it does not cover.** Radio noise and ground shifts. More than two
boards, cable stubs, and cables other than 5 m. Oscillator tolerance. A
shorted bus wire. The FPGA's buffer and flip-flop delays. An isolator output
going low by itself in its undetermined band. A stop wire driven from 3.3 V logic.
More than 24 V on the stop wire. What happens at the other end of the cable.

**Known errors** (board/reviews/hand-calcs-2026-12-10.md: 24 figures re-derived, 16 agree, 7 wrong).
None of them changes a PASS or FAIL.
1. 2 Mbit/s sending margin: about **19 ns**, not 47 ns. The FPGA code sends the bit one clock later than the lesson assumes.
   This is the tight side if fast sending is ever switched on.
2. 2 Mbit/s receiving margin: **129 ns**, not 45 ns (and case a is 163 ns, not 218 ns).
   The lesson's model puts the sample point in the wrong place. Its planted failure
   (sample point 13 to 15 of 18 clocks, giving -10 ns) is not real: the FPGA code as written still passes with 73 ns.
3. Cable length: **17.8 m worst / 37.4 m typical**, not 15 / 35 m. The lesson's figures are on the safe side.
4. "Weakest driver" bus level: the datasheet only guarantees **1.50 V** at 60 ohm, not 1.68 V.
   With one end resistor or none, the floor is also about 1.5 V, not 2.39 / 4.18 V. This still passes against 0.9 V.
5. No end resistor: the let-go time is **10.8 to 24 us**, not 12 us. The model counts each chip's
   input resistance twice. The conclusion (fit the jumper) stands.
6. Both end resistors: the hand figure of 25 ns leaves out the stimulus ramp and two RC edges. A full sum gives about
   31.7 ns, which matches the 32 ns simulated. The 30 % tolerance hides this gap,
   and the line passes with under 1 ns to spare.
7. Broken 5 V wire with typical current: about **2.0 to 2.8 ms**, not 1.87 ms (a printed note, not a checked line).

**Status.** The README reports 21 PASS, 0 FAIL, exit code 0, from a run on
2026-12-10 after the fixes and after the second audit (findings 27, 28, 34).
It was not rerun for this summary. The fixes for the known errors above are not yet made.
DUAL.md does not exist for this lesson.

---

# Lesson 19: the encoder ports

Sources: `sim/19_encoder_ports/README.md` (there is no DUAL.md for this lesson), and `board/reviews/hand-calcs-2026-12-10.md` (six entries for lesson 19). Nothing was run for this summary.

## The question
Do the two encoder ports read every kind of encoder correctly, and fast enough for the five motors of lesson 16? There are two kinds of encoder. A **differential** encoder drives a pair of wires in opposite directions. A **single-ended** one drives one wire, either both ways (TTL) or only pulling down (**open-collector**, where a board resistor pulls it back up). The lesson also asks what happens with nothing plugged in, with a short, and when the encoder's ground is offset.

## The answer in numbers (board as drawn: + wire pull-up 2.2 kOhm, decision 42 q)
- **Speed.** Differential: about 6 MHz, set by the FPGA's 36 MHz clock and the receiver's skew. This is a hand figure only, printed as a note. Open-collector on 2 m of cable (200 pF allowance): 648 kHz with the receiver's inputs left out. In the worst allowed case (+ input at 4 kOhm, - input open) it is about 416 kHz. The 5065 motor (464 kHz with 2048 lines) is then too fast for open-collector, at 1834 lines at most. The other four motors fit. The README table still shows the old 4.7 kOhm figures (314 kHz).
- **Nothing plugged in.** The pair rests HIGH: +1.09 V with both inputs at 4 kOhm, +0.48 V in the worst case (+4k, - open). The receiver needs 0.2 V. A 4.7 nF capacitor in series with each 120 Ohm end resistor (**AC termination**: edges see the resistor, steady levels do not) makes this hold with the jumpers made.
- **Unplugged while low.** The pair reads HIGH about 19.7 us later, in one clean step.
- **Ground shift.** A differential encoder's ground can sit from -8.5 V to +3.5 V away from the board's. Single-ended TTL is only safe up to 0.44 V of shift.
- **Shorts.** A short 2 m away dips the 5 V rail by 0.11 V. A dead short at the connector dips it 0.33 V, to 4.67 V, against the module's 3.6 V minimum. A 0.27 Ohm series resistor per port makes this hold.

## What it proves about THIS board
The receiver, bias resistors, AC termination and the 0.27 Ohm resistors in `board/dual/circuit.py` are simulated as drawn. `run.py` reads the part values from `circuit.py`. Two faults in the first drawing were found and fixed: undefined inputs with nothing plugged in, and a rail dip under 3.6 V. The old circuit is kept as planted cases that must still fail. The jumpers must be open as the board is delivered, because a single-ended encoder on a made jumper reads 5 to 14 us late.

## What it does not cover
Static discharge. Whether the 0.27 Ohm resistor survives the short's first 2 us (no pulse curve exists). Two wires of a pair shorted together. Radio noise, cable ringing (the cable is modelled as a capacitor), and the encoder's own edges and Z pulse width. The receiver's internal bias network (no datasheet figures). The 5 V regulator's own tolerance. Heat in the supply switch. No encoder is chosen, so its levels and driver are allowances. The FPGA is not told about a port in current limit (FAULT pin open). The differential speed limit is by hand only, from a typical 32 MHz figure.

## Known errors (hand-calcs review 2026-12-10: 17 re-derived, 10 agree, 6 wrong)
1. **Stale headline and levels.** The README says 20 PASS, 2 FAIL, exit 1, with +68 mV and -133 mV UNDEFINED. Those are the old 4.7 kOhm figures. With 2.2 kOhm every case reads HIGH (+0.48 to +1.88 V), and the 4.75 V line prints OPEN and passes. The expected result is 22 PASS, 0 FAIL, exit 0.
2. **Open-collector speed.** 648 kHz leaves out the receiver's input resistance. The worst case is about 416 kHz, and the motor table is still at 4.7 kOhm. The `run.py` sentence "not, on the fast ones" contradicts the script's own 648 kHz.
3. **Unplug time.** The README says 31 us and the circuit.py comment says 33 us. With 2.2 kOhm it is 19.7 us (time constant 21.9 us).
4. **Planted "old pair".** It now mixes the new 2.2 kOhm with the old plain 120 Ohm, giving +42 mV, not the real old circuit's 28 mV. It still reads UNDEFINED, so the line still passes, but it is mislabelled.
5. **Dead-short pulse in the 0.27 Ohm.** The lesson says "14 A at most, 53 W". The port's 10 uF discharges straight through the resistor, so the peak is about 17.9 A and 86 W (16 to 17.7 A, 70 to 85 W with the short's inductance). Energy is about 0.12 mJ. With 0.22 Ohm the peak is 21.7 A and 104 W, not 16 A.
6. **Voltage just after an edge.** The lesson's 1.5 V holds only for the first edge after power-up. On later edges the capacitor is already charged, and about 1.0 V is left. Still far above 0.2 V, but the check tests start-up rather than a real data edge. The settled 1.96 V is the 4.7 kOhm figure; with 2.2 kOhm it is 1.99 V.

None of these changes a PASS or FAIL. They are narration and design-claim errors.

## Status
**Not re-run** (2026-12-10, read-only). As printed, the README claims 20 PASS, 2 FAIL (exit 1). From the code logic, the review expects 22 PASS, 0 FAIL against the board as drawn, but this is unconfirmed until `python3 run.py` is run. Open owner decision (42 s): the 0.27 Ohm stays, and the encoder gets 4.748 V over temperature at the 610 mA limit, against the 4.75 V asked.

---

# Lesson 20: the module socket (sim/20_module_socket)

## The question
The FPGA sits on a bought module (Sipeed Tang Primer 25K) plugged into two 60-pin sockets. Does every signal crossing those sockets work? Four parts:
1. **Levels:** is each sender's guaranteed "high" and "low" inside what the receiver needs?
2. **While the FPGA loads its design:** for a few hundred ms after power-on, its pins are not driven. Each one is pulled *up* by a weak current inside the FPGA (its "pull-up"). Do the board's pull-down resistors hold the bridge and enable lines low (under 0.8 V) so neither bridge switches?
3. **The converters' serial link (SPI):** is there time for every bit?
4. **The module's supply:** are there enough socket contacts for 5 V and 3.3 V?

## The answer in numbers
- Levels: all ten kinds of link pass. The least margin is 0.30 V (encoder receivers to FPGA), and that figure assumes a 5 mA load the FPGA does not draw.
- Loading: 1.5 kOhm pull-downs. At 150 uA (Gowin's "Medium", which UG987 3.3.1 says this FPGA uses) a line sits at 0.23 V, 0.57 V spare. At 400 uA ("Strong", the safe side the check uses) 0.61 V, 0.19 V spare. They would fail at 528 uA. Planted case: the old 4.7k / 10k values give 1.90 V and 3.27 V, and ENABLE goes high, so the check can fail.
- SPI: a bit is 4 FPGA clocks (9 MHz). After the converter's 16 ns delay and the wire's 11.9 ns edge, 27.7 ns are left for the FPGA's own pin delays. Thin spot: the converter needs up to 600 ns to convert and the FPGA waits 611 ns (11 ns spare). GAP = 23 in ads7038_link.v would give 39 ns.
- Supply: five contacts carry 5 V, good for 1.5 A against 200 mA assumed; two contacts per bank carry 3.3 V.

## What it proves about this board
With the drawn 1.5 kOhm pull-downs, neither bridge can be turned on by the FPGA while it loads, even at the worst-case pull-up. Every logic level between the module and the board's chips is compatible on paper, and the ADC link meets the ADS7038's timing limits as the FPGA code is written today.

## What it does not cover
- The FPGA's own pin timing (Gowin gives no figure; only the place-and-route report can).
- The gate driver's serial link (not yet used), the programming pins, READY and DONE.
- The instant the FPGA changes from pulled-up to driven.
- The three encoder inputs on bank 5, which run from the module's own 3.3 V.
- The module plugged in the wrong way round.
- The 150 / 400 uA are datasheet figures, not measured on this module.
- Parts 1 and 4 are hand sums from datasheets, with no simulation.

## Known errors (hand-calcs review, 2026-12-10)
13 figures re-derived, 12 agree, 1 wrong, in wording only:
- README part 3 says the SPI write and chip-select timings have "ten times what they need". Two of five do not: chip-select high is 611 ns against 200 ns (3.06x), and last clock edge to chip-select high is 27.8 ns against 6 ns (4.6x). The others are 16x to 37x. It should read "at least three times". No PASS/FAIL changes; still in the README.

Also from the claims audit (already fixed, findings 33 and 34): a stale printed note quoting lesson 17/19 figures, and three wrong page citations (figures were right).

## Status
18 PASS, 0 FAIL, on 2026-12-10 (as printed in the README; not re-run for this summary).

---

# Lesson 23: heat of the whole two-channel board (`sim/23_thermal_dual`)

**Question.** Lesson 06 followed one MOSFET onto a frame that was simply taken to be at 50 °C. This lesson asks a wider question. Add up all the heat the two-channel board makes, then let a heatsink, or the bare board, settle at its own temperature. How much current can both channels carry, all day and in short bursts, before a junction passes our 125 °C limit? (The junction is the working silicon inside a MOSFET. The datasheet allows 175 °C; 125 °C is our own limit.)

**Answer, in numbers** (air at 40 °C, gate driver at its reset setting of 1 A to switch on and 2 A to switch off):
- Total board heat with both channels at 30 / 60 / 70 A: 34 / 95 / 124 W. At a 0.3 A gate drive: 48 / 123 / 157 W.
- The two DRV8353 gate drivers make 3.8 W between them, whatever the current. They make this much because their VM pin is fed from the battery.
- Bare board (no heatsink): about 23 A on both channels all day (range 14 to 30 A, depending on the assumptions). That is below the board's 30 A target.
- Heatsink needed, from sink to air: 2.18 °C/W for 30 A, 0.68 for 60 A, 0.48 for 70 A. At a 0.3 A gate drive: 1.53, 0.46, 0.31. (°C/W is how many degrees the sink warms for each watt; smaller is better.)
- A 70 A burst starting from 60 °C lasts 5 to 7 s bare, 2 to 7 min on a 0.5 to 2 °C/W sink, and indefinitely on a 0.25 °C/W sink. With the rotor held still at 0.3 A gate drive it lasts only 3 to 4 s, on any sink.

**What it proves about this board.** The board's own figures are read from `board/dual/circuit.py`, `layout.py` and `dual_top.v`. On those figures, the board as designed cannot deliver its rated currents without a heatsink, and no heatsink, pad, fan or frame is specified anywhere. The lesson turns that gap into requirements a check can test (layout items a to g in the README): at least 90 plated holes under each tab, 162 mm² of flat island under each MOSFET, a pad limit, a sink figure for each current, and the board under each gate driver kept below 114 °C.

It records six OPEN items. Proposed, not made: feed each driver's VM pin from 12 V, which cuts each driver's heat from 1.92 W to 0.78 W.

**What it does not cover.** Nothing is measured: the hole plating, the pad, the air and every heat store are assumed. The sink is modelled as one piece of metal at a single temperature. A moving fan, short bursts under a few seconds, the held-still case on a bare board, and the motor's own heat are not covered. The copper resistance (from `LAYOUT.md`), the capacitor figures (lesson 09) and the regulator figures (lesson 17) are copied from elsewhere, not re-run. The checks test the sums, not the parts: a wrong figure copied from a datasheet passes on both sides of every check.

**Known errors** (`board/reviews/hand-calcs-2026-12-10.md`: 20 figures re-derived, 14 agree, 5 judged wrong):
1. **The 30 A sink figure is too optimistic** (medium confidence). The model treats the board under the driver as being at the sink's own temperature. The driver's own path to the sink (its centre pad, 12 vias of 0.2 mm, possibly no pad under it at all) is left out, and the "does not cover" list does not say so. The figure should be about 2.0 °C/W (range 1.75 to 2.1), not 2.18. In the 2.0 °C/W column, 32 A becomes about 28 to 31 A. No check catches this, because the network and the hand formula share the same assumption.
2. **OPEN 6 (shunt rating) is stale** (high confidence). The Bourns CSS2H derating curve on page 3 is readable: allowed power is 6 W × (170 − T)/100 above 70 °C. While turning, the shunts are inside that rating. Held still, the half-rating rule is still open.
3. **Capacitor ripple when held still is not zero** (high confidence). At 70 A held still the ripple is about 20 A RMS per channel, 3.36 A in each capacitor, over the 2.98 A all-day rating, and about 2 W in all. Burst times barely change, but OPEN 4 should say this.
4. **Heat with no current is about 8.6 W, not 9.4 W** (high confidence). With no current the body diodes never conduct, so their stored charge (Qrr) is zero. This error is on the safe side, and no check uses the figure.
5. **The extra 12 V load from the VM proposal is about 59 mA, not 76 mA** (medium confidence). The 76 mA counts the charge pump's draw twice. This matters a little, because lesson 17 found 12 V to be the rail with least to spare.

**Status.** According to its README: 32 lines PASS, none FAIL, 6 OPEN. It was last run on 2026-12-10 (the plot is timestamped 14:38) and has not been re-run for this summary. It is included in `make check` through the `sim/*/run.py` rule, but `HANDOVER.md` lists the folder as new and untracked as of 2026-12-10. None of the five errors above makes a line fail. Errors 1 to 3 change the README's text and the layout requirement e, not the PASS results.

---

