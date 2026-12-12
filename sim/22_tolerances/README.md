# Lesson 22: the same board with real parts

**Take away:** with real parts the board still finds its motor and holds its current, but two things
break. The hardware over-current trip can act below a current the FPGA is allowed to ask for (a board at the
limits tripped in a run that perfect parts pass). And the inductance of the fastest motor is measured through so
much noise that one board in twelve was outside lesson 16's 10 %. Behind most of the spread is one part: the
3.3 V rail, which may be 3.1 % low or 4.3 % high, and which every scale on the board assumes is exactly 3.3 V.

`python3 run.py` runs it and **fails on purpose** where a tolerance breaks something: each failure is a
finding, listed under "What fails, and what should change". Nothing was fixed here and no check was weakened.

## Words used

- **Tolerance**: how far a part may be from its printed value and still be within its datasheet.
- **Offset**: an error that is there even with nothing to measure (a zero that is not at zero).
- **Gain error**: an error that grows with what is measured (a scale that is a little wrong).
- **Noise**: an error that is different at every reading. "rms" is its usual size.
- **Converter step**: the smallest change the converter (ADS7038) can report: 1/4096 of its reference. For a
  current that is 0.08 A.
- **The rail**: the board's 3.3 V supply. It is also the converters' reference, the amplifiers' mid-point and the
  supply of the trip levels' dividers, so its error is in everything.
- **Common mode**: the voltage both inputs of an amplifier share. The current amplifiers sit on the motor wires,
  so theirs jumps between 0 V and the bus voltage 40,000 times a second.
- **Monte Carlo**: drawing many boards at random within the tolerances and running each.
- **Corner**: a board with every error at the limit that hurts one figure most.

## Why

Lessons 14, 15 and 16 ran with perfect parts: no noise, exact resistors, amplifiers with no offset, an ideal
position sensor. Lesson 16 said so ("Noise. The simulated converter has none"). This lesson puts the errors in.

## The error models

All are in `sim/14_closed_loop/sim.cpp`, off unless a scenario asks for them ("X" lines). A run with none is
bit for bit what it was: lessons 14 to 16 were re-run to show it (below). The figures are in `PARTS` at the top
of `run.py`. Pages are PDF pages of the files in `docs/datasheets`.

| Part | What is modelled | Figure used | Source |
|---|---|---|---|
| ADS7038 converter | offset, in steps | ±2 | SBAS979C p5. **Given "post offset calibration", which `ads7038_link.v` never asks for.** No figure is given without it |
| | gain error | ±0.075 % of full scale | p5 |
| | integral non-linearity: a bow and an S over the whole range, together at most | ±1.3 steps | p5 |
| | noise, a new value each reading | 0.32 step rms | p5: signal-to-noise 70.5 dB at the least at 3 V is 0.43 step in all; the rounding's 0.29 taken out |
| INA240A1 amplifier | offset at its inputs | ±57 µV: 25 µV + 17 µV + 15 µV | SBOS662C p5: offset 25 µV; supply rejection 10 µV/V x the 1.7 V between its 5 V test supply and 3.3 V; drift 250 nV/K over 60 K (the 60 K is assumed) |
| | gain error | ±0.215 % | p5: 0.20 %, and 2.5 ppm/K over the same 60 K |
| | its two reference resistors unequal: the mid-point is off | ±0.1 % of 1.65 V | p5, "reference divider accuracy" |
| | common mode, steady | ±1 µV per V away from 12 V | p5: 120 dB at the least; the sum on p16 |
| | common mode, at an edge: a pulse of fixed area | 22 µV per V at 50 kHz, falling with frequency | p5: 93 dB at 50 kHz, **typical; no maximum is given**. p9 figures 7-21 and 7-22 show the pulse |
| | noise, a new value every clock, through its own 400 kHz and the 1 kΩ / 1 nF filter as drawn | 40 nV/√Hz: 0.42 step rms at the converter | p5 (typical) |
| Shunt CSS2H-2512R-L500F | resistance | ±1 % | its value string in `board/dual/circuit.py`. Its drift (100 ppm/K, `board/bom.md`) is not modelled; **the maker's sheet is not in `docs/datasheets` and was not read here** |
| Divider resistors (bus voltage, the two trip levels, over-voltage level) | resistance, each | ±1 % | Vishay CRCW0603, doc 20035 p1; `board/bom.md`. `circuit.py`'s value strings give no tolerance |
| 3.3 V rail | its voltage | 3.199 to 3.440 V | TLV62569 feedback 0.588 to 0.612 V at 25 °C (SLVSDG1C p4) x (1 + 453 kΩ / 100 kΩ, each ±1 %) |
| LM339LV comparator | offset | ±3 mV | SNOSDA4D p12, table 5.11, over temperature |
| Position sensor | once-a-turn error (disc or magnet off centre) | ±0.2° of a turn = 4.6 counts | **ASSUMED**: no sensor is chosen |
| | each of the 8192 edges out of place, the same every turn | up to ±0.25 count | **ASSUMED** |

Draws are seeded (`SEED` in `run.py`, and a seed for the noise in each scenario): the same sixty boards every run.

## What was run

- **Drawn boards.** Each drawn board has every part above somewhere between its limits (evenly spread), and
  noise on. It goes through lesson 16's whole test: find the motor out, then hold half the test current.
  **Twelve boards were asked for each of the five motors. Only 23 were run: 12, 2, 3, 3 and 3.** The machine
  was shared with other work on 2026-12-10 and a run took twenty minutes in place of five. `run.py` runs those
  23 by default so that it gives the figures below; `run.py 12` runs all sixty (about 25 minutes on 16 idle
  cores, which is over the quarter of an hour asked for). A spread is judged only where there are eight boards
  or more, which is the first motor alone.
- **Corners**, for the trip levels: every part at the limit that moves the level furthest, each way.
- **Short runs** for the noise, the edge pulse, the zero readings and the three-currents sum.

## What it shows

Hand figures are worked out in `run.py` beside each check. The full output is what `run.py` prints.

| Check | By hand | Simulated | Allowed | |
|---|---|---|---|---|
| Noise on one current reading | 0.60 step = 0.049 A rms | sum of three: 0.080 A against 0.084 | 20 % | PASS |
| Edge pulse at the converter's pin (50.4 V edge) | 39.1 mV | 38.6 mV | 10 % | PASS |
| 1. Runs that finish; pole pairs; direction | exact | right on all 23 boards | exact | PASS |
| 1. R, board by board against the gains | rail cancels; ±3.3 % at worst | within 0.66 % of the hand figure; boards -1.9 to +1.8 % | 1.2 % of hand; lesson 16's 5 % | PASS |
| 1. R spread (first motor, 12 boards) | 0.92 % rms | 0.86 % rms | factor of 2 | PASS |
| 1. L, the noise's part (first motor) | 5.9 % rms | 4.7 % rms | factor of 2 | PASS |
| 1. L against lesson 16's 10 % | | first motor -14.7 to +4.3 %; the others within 7.6 % | 10 % | **FAIL** (1 board of 12) |
| 1. Sensor offset, electrical degrees | pole pairs x (0.4° + a count), 1.8 to 9.3 | 7.9 at worst (21 pole pairs) | hand + 1.5; lesson 16's 8 | PASS, with 0.1 to spare |
| 1. Back-EMF constant, board by board | follows the bus reading's error | off the hand figure by 2.28 % (hub motor) and 3.12 % (servo) | 1.5 % | **FAIL**, not explained |
| 1. Back-EMF constant against lesson 16's 6 % | ±6.1 % at worst on top of the method's own | servo +0.5 to +6.1 % | 6 % | **FAIL** (1 board of 3) |
| 2. Current held afterwards | reading x rail / 3.3 over the gains: -4.4 to +5.7 % at worst | -2.9 to +3.2 % over the boards; within 0.9 % of the hand figure on four motors, 2.05 % on the servo | 1 % of hand; lesson 16's 5 % | **FAIL** on the servo, not explained |
| 2. Its ripple | perfect-parts ripple, noise and unequal gains added | within 30 % of it on every motor | factor of 2 | PASS |
| 3. Zero reading left over | 0.60 / √32 = 0.107 step | 0.117 step rms over 69 readings (9 mA); none over 0.33 | 50 % | PASS |
| 4. Trip level, perfect parts | 79.73 A | 79.74 and 79.71 A | -0.5 to +2.5 A | PASS |
| 4. Trip level, corners | 74.57 to 86.06 A | 74.4 to 86.1 A | 0.7 A | PASS |
| 4. Trip above the largest current the FPGA may ask for | lowest trip 77.6 A in the FPGA's own amperes | perfect parts reach 78.5 A; the corner board **tripped** at 89 ms | must not trip | **FAIL** (2 checks) |
| 4. Trip below what the parts stand | 86.2 A at most | | 127 A MOSFET, 110 A shunt | PASS |
| 5. Three-currents sum, widest mismatch, 76 A, clamped | -1.95 A | -2.14 A; 2.45 A at the most | 0.3 A of hand; 5 A limit | PASS, no false alarm |
| 5. The same at speed | | 8.0 A for single periods; never 16 periods in a row (5 at most) | 16 in a row is a fault | PASS |
| 6. Bus reading | -6.1 to +5.4 % at worst | boards -2.9 to +2.0 %; within 3.1 steps of hand | 4 steps | PASS |
| 6. Over-voltage trip | 60.27 V; corners 56.89 and 64.51 V | 60.35, 56.98, 64.59 V | 0.15 V | PASS |
| 6. Its margins | | 6.5 V over a full battery, 15.5 V under the 80 V parts | 2 V over the battery | PASS |

Three things worth knowing that are not failures:

- **The rail cancels in R, and nowhere else.** R is a voltage over a current, both read against the rail. The
  bus voltage, the back-EMF constant, the true current for a given request and the true trip current all move
  with the rail.
- **Between the trip and the FPGA's own limit the rail, the shunt and the amplifier's gain cancel.** Both see
  the same amplifier output. What is left is the trip level's three resistors, the comparator's offset and the
  amplifier's zero: 2.7 %.
- **The amplifier's edge pulse is gone by the time the current is read**, below 90 % duty: 0.02 A at 80 %,
  0.24 A at 90 %, 0.82 A at 95 %. The 93 dB behind it is a typical figure.

## What fails, and what should change

Nothing below was changed. `board/dual/circuit.py` and `fpga/dual/rtl` are as they were.

**1. The hardware trip can act below the FPGA's own limit.** With 70 A asked (register 32's default) and field
weakening, perfect parts reach 78.5 A in a winding for a moment. (Lesson 15 gives 76 A for its own run; this
run asks for 60 A of field weakening on top.) The trip is 79.73 A nominal and 77.6 A at the least as that board
reads it. The board with the trip at its lowest tripped at 89.2 ms.
- *Circuit:* raise the level. With the middle resistor of the trip divider (18.7 kΩ, between the two 10 kΩ:
  R42 to R44 and R91 to R93) at 20.5 kΩ the nominal level is 3.3 V x (30.5 / 40.5 - 0.5) / (0.5 mΩ x 20) =
  83.5 A. Scaled from the corners above that is about 77.9 to 90.3 A true and 81.3 A at the least in the FPGA's
  amperes: 2.8 A over the 78.5 A, and still under the shunt's 110 A. By hand only; not simulated.
- *Or FPGA:* lower register 32's default in `channel_core.v` to 66 A (70 x 77.6 / 78.5 is 69.2; 66 leaves 3 A).
- Resistors of 0.1 % in that divider are not enough alone: the comparator's 3 mV and the amplifier's zero
  leave about 1 %, a lowest trip of 78.9 A against 78.5 A.

**2. Inductance of the 16 µH motor: one board of twelve at -14.7 %.** The method's own error on this motor is
+7.1 % with perfect parts (lesson 16). The noise adds 4.7 % rms (5.9 % by hand): the final current, an average
of 32 readings, is taken from every one of the 384 readings of a step, so its noise is counted 384 times.
- *FPGA, `identify.v`:* either eight times as many steps (the noise falls with the square root: 4.7 to 1.7 %),
  or form the sum without the final current in it (second half of the step less the first half). Neither was
  tried here.

**3. Back-EMF constant of the servo motor: one board of three at +6.1 % against 6 %.** The method reads 3.0 %
high on this motor with perfect parts, and the bus reading it rests on may be 6.1 % low or 5.4 % high.
- *Circuit:* the rail. 0.1 % resistors in the TLV62569's feedback (453 kΩ, 100 kΩ) take the rail from
  -3.1 / +4.3 % to about ±2.2 % (the converter's own ±2 % stays). 0.1 % in the bus divider (R33 to R35, R82 to
  R84) takes ±1.9 % off the reading. A reference of its own for the ADS7038 would take out the rest; the
  amplifier's mid-point and the trip levels would still follow the rail.
- The 3.318 V the feedback resistors give at nominal is already 0.5 % off the 3.3 V the scales assume.

**4. Three figures the hand sums do not explain.** The back-EMF constant is 2.28 % (hub motor) and 3.12 %
(servo) from where the bus reading's error puts it, against 1.5 % allowed; the servo's held current is 2.05 %
from where its gains put it, against 1 %. All three are on the two slow motors, with three boards each. A
guess, not checked: the sensor's once-a-turn error, 9 counts end to end, is a larger share of the few counts
these motors move in the measuring time. These checks are left failing until the hand sum accounts for it.

**Not failures, but to settle:**
- **`SENSE_LIMIT`** (5 A, a placeholder in `channel_core.v`): no false alarm was seen, because 16 periods in a
  row are needed and 5 was the most. The sum itself goes over 5 A at speed with perfect parts (4.6 A for whole
  stretches, 8.0 A for single periods with mismatched parts). A figure with its sum: the parts' mismatch,
  2.59 % of 76 A = 1.97 A; what perfect parts leave at speed, because phase C is read 5.3 µs late, 4.05 A;
  four times the noise, 0.34 A: **6.4 A** (1271 in the FPGA's units, where 993 is 5 A). Keep the 16 periods.
- **The converter's offset calibration is never asked for** (`ads7038_link.v` does not set the CAL bit; SBAS979C
  section 7.3.4). The ±2 steps are only promised after it. For the currents the FPGA's own zero reading takes
  an offset out; for the bus voltage and the temperatures nothing does.
- **Lesson 16's sensor offset tolerance of 8 degrees** is met with 0.1 to spare at 21 pole pairs (7.9), with
  the assumed 0.2° sensor. A sensor twice as far off centre would fail it.
- **Lesson 16's 5 % on the held current** is met by every drawn board, but the worst case by hand is +5.7 %.

## Lessons 14, 15 and 16 on the changed simulator

Run one after another after the changes, with no "X" line in any of their scenarios:

- Lesson 14: 41 PASS. Printed output and all 12 result files the same, byte for byte, as before the changes.
- Lesson 15: 38 PASS. Printed output and all 27 result files the same, byte for byte.
- Lesson 16: 50 PASS, none failing, the same figures as its README. The run made before the changes for
  comparing byte for byte was cut short, so for this one there is no such comparison.

Three changes in `sim.cpp` are there for speed only and are in every run: the solver skips the zeros in its
factors, gates are looked up by number, and each lead's sign is worked out once.

## The plot

`tolerances.png`: R and L over the boards, the held current against its hand figure, the zero readings, the trip
levels at the corners, and the three-currents sum.

## What this does not cover

- **Temperature while running.** Offsets and gains are fixed for a run. The zero readings are taken at each
  start; what drifts after that (amplifier 250 nV/K, shunt 100 ppm/K, resistors 100 ppm/K) is not simulated.
  By hand: 40 K after a start is 10 µV, 0.02 A of zero, and 0.4 % of shunt.
- **The converter's offset without its calibration.** The ±2 steps are the datasheet's figure after it.
- **The converter's differential non-linearity** (±0.75 step, p5), its sampling capacitor and aperture.
- **A sensor that flickers between two counts at rest.** The edges here are out of place but steady.
  `identify.v`'s "still" test wants not one count of movement and its waits have no time limit, so a flickering
  sensor would hold it there for ever. Read from the code, not simulated.
- **A sensor with other than 8192 counts**, the index pulse, a sensor's own delay.
- **The undershoot after the amplifier's pulse** (p9 shows one): the model is a single pulse.
- **The phase-voltage dividers, the thermistors, the gate driver, the MOSFETs' spread**, and everything the
  rig stands in for (lesson 14's list).
- **The 2.2 Ω in the converters' supply**: 1.3 mV at their 0.6 mA, 0.04 %.
- **Real production spread.** Uniform draws put more boards near the limits than a real batch has; sixty boards
  say little about one in a thousand. The corners are the worst case, the draws are not.
- **The gains `identify.v` sets** (kp, ki) were not compared again: they follow R and L.
- The slow filter setting. Everything is at the fast one.

## Rev A comparison

The current default sweep uses 12, 2, 3, 3 and 3 draws respectively.
Use the same 545 counts/ms servo profile as the commissioned case in
[lesson 16](../16_identify/README.md#rev-a-speed-ceiling-regression).
The default ceiling cuts the torque reference during the measurement
window. Check explicitly that the reference stays positive and the
commissioned ceiling is never reached during that window. Keep the
separate default intervention test, original gain, current and motor
parameter tolerances. Record individual seeds and errors to distinguish
outlying draws from errors in the hand estimate.
