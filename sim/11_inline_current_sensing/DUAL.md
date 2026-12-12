# Lesson 11 on the two-channel board

## Rev A sampling trial · HOLD

At 785c771 the sample time is 126 clocks after the carrier midpoint.
Evaluate **all 253 integer offsets from 0 to 252 clocks** for each of
30 and 60 A. For each of 11 modulation depths, use four starting angles
(0, 0.3, 0.6 and 0.9 rad) and at least one electrical turn after settling.
Compare A and B at the same instant, derive C from their negative sum
and keep the reference sinusoid at the original power-stage midpoint.
Check the vectorized 126-clock result against the scalar simulator at
0.3 rad for every depth. Use the converter quantizer for both the clean
and disturbed traces.

| Request | Peak edge change at 126 | Total peak error at 126 | Lowest peak edge change | Lowest total peak error |
|---|---:|---:|---:|---:|
| 30 A | 8.782 A | 10.295 A | 4.834 A at 22 clocks | 6.799 A at 28 clocks |
| 60 A | 8.782 A | 10.358 A | 4.753 A at 28 clocks | 7.234 A at 31 clocks |

No common fixed offset tried gets within one converter count (0.08057 A)
of the clean readings. Without the edge disturbance the peak errors
at 126 clocks were 2.241 and 2.426 A. Neither requested amplitude
crossed the modeled comparator levels in this sweep or in the stationary
test in either direction. Keep the historical 70 and 76 A overload
failures visible separately. The assumed common-mode disturbance is
digitized from a typical plot. Its gain and edge speed are uncertain.
The ideal PWM waveforms omit admission, dynamic duty correction and
closed-loop response. A lower numerical error alone does not justify
moving the aperture. Measure the switching transient at the shunt
amplifier and converter, and verify phase selection, converter timing
and the independent fault path across the actual duty and speed range.

## Earlier 70 and 76 A characterization


**What to take away:** the circuit still does what lesson 11 promised.
The FPGA's code does not yet do the one thing lesson 11 asked of it,
and the hardware trip, which lesson 11 did not have, may be too close
to the working current.

- **The parts are fine.** Range −160 A to +145 A, one count 81 mA, trip
  at ±79.7 A, shunt at 2.9 W of its 6 W with 76 A held still. The
  amplifier's voltage margin, lesson 11's thinnest, has grown from 5 V
  to 14 V.
- **The FPGA reads phases A and B once per period, at a fixed moment.**
  Lesson 11's condition was to read each phase at whichever quiet moment
  is further from its own last switching edge. Above 79 % duty (about
  8 000 RPM on a full battery) the fixed moment is too close to an edge.
  With the datasheet's disturbance taken as drawn, a reading is then
  wrong by 1.4 A at 12 200 RPM and by up to 22 A at the very top.
- **The same disturbance reaches the trip comparators.** Taken as drawn
  it makes a current flowing into the bridge look up to 8.3 A larger for
  about 2 µs after an edge. 76 A held still, and 70 A turning, would
  then trip the board with no real overcurrent.
- **Both of those rest on one datasheet picture read by eye,** whose
  part and edge speed TI does not state. If the picture is of the
  gain-200 part, both are ten times smaller: the readings are fine up
  to about 12 000 RPM and nothing trips. **It has to be measured on the
  first board.** `dual.py` takes the cautious reading, as lesson 11
  did, so it **fails** three checks and exits 1.

Run it with `python3 dual.py`. It takes about four seconds. `make check`
runs it (every `sim/*/dual.py` since 2026-12-10).

## What is different from lesson 11

Lesson 11 was written for the single-channel board. `dual.py` reads the
two-channel board's own values when it runs:

| | Lesson 11 | Here | Read from |
|---|---|---|---|
| Phase current | 60 A | 76 A held still, 70 A turning, trip 79.7 A | lesson 15; trip divider in `board/dual/circuit.py` |
| Bus ceiling | 75 V | 60.3 V trip, 63.9 V at its latest, 65.8 V after it | `circuit.py`; lesson 13 |
| MOSFET | CSD19532Q5B | IPB027N10N5 | `circuit.py` |
| Switching edges | ideal | dead time 417 ns, gate driver 200 ns late | `fpga/dual/rtl/channel_core.v`; DRV8353 page 12 |
| When the converter reads | not decided | A and B together, 1.61 µs after the middle; C worked out | `channel_core.v` |
| Trip on the current signal | none | six comparators on the filtered signal | `circuit.py` |
| Slow filter capacitor | behind an open switch | kept charged through 100 kΩ | `circuit.py` |

Terms, once each. The **switch node** is the point between a phase's
two MOSFETs; the shunt sits between it and the motor. **Duty** is the
share of a PWM period the high-side MOSFET is on. **Modulation depth**
is the share of the available voltage in use; 1.0 is top speed without
field weakening. **Dead time** is the short gap in which both MOSFETs
of a phase are off, so they are never on together. The **quiet
stretch** is the part of a period when all three phases are switched
the same way and the current is not being pushed. **Blanking** is the
time after an edge before a reading can be trusted. The **trip** is the
board's own overcurrent latch: comparators that switch the bridge off
without asking the FPGA.

## Results

Hand figure against simulation. The tolerance is on each line of the
script's output.

| Check | Hand | Simulated | Result |
|---|---|---|---|
| Largest current shown | +145 A, −160 A | +145.1 A, −160.0 A | pass |
| Trip levels, from the divider drawn (ngspice) | ±79.73 A | ±79.73 A | pass |
| One count | 80.57 mA | 80.58 mA | pass |
| Noise at the converter | 16.9 µV | 16.8 µV | pass |
| Signal lost to the kept-charged capacitor at 1 820 Hz (ngspice) | 0.994 % | 0.994 % | pass |
| Bus after both channels trip at 80 A from 63.9 V (ngspice) | 65.77 V | 65.77 V | pass |
| Phase lag of the chain at 15 600 RPM | 0.916° | 0.915° | pass |
| The same, read 1.61 µs after the middle | −0.140° | −0.141° | pass |
| Reading error at the middle, where the formula holds | 1.68 A | 1.62 A | pass |
| Reading error as the FPGA reads, where the formula holds | −0.07 A | −0.02 A | pass |
| 70 A turning, no disturbance: time past a trip level | under 0.6 µs | 0 | pass |
| As the FPGA reads, any depth, no disturbance: worst error | under 6.5 A | 0.45 A | pass |
| Blanking after a rising edge, a falling edge | 6.72 µs, 6.13 µs | 6.75 µs, 6.16 µs | pass |
| Highest duty the FPGA's reading tolerates (current in, out) | 79.5 %, 81.1 % | 79.3 %, 81.0 % | pass |
| Better centre, any depth: change the disturbance makes | 0.006 A | 0 | pass |
| **As the FPGA reads, any depth: change the disturbance makes** | under one count, 0.08 A | **22 A** | **FAIL** |
| Deepest dip one edge makes at the trip comparator | under 12.4 A | 7.2 A | pass |
| 76 A held still, flowing out, with the disturbance: time past the trip | under 0.6 µs | 0 | pass |
| **76 A held still, flowing in, with the disturbance: time past the trip** | under 0.6 µs | **1.75 µs** | **FAIL** |
| **70 A turning, with the disturbance: time past a trip level** | under 0.6 µs | **1.24 µs** | **FAIL** |
| Shunt watts, 70 A and 76 A turning | 1.23 W, 1.44 W | 1.23 W, 1.45 W | pass |

![Phase A at top speed, the worst error at each depth, and the disturbance at the trip](dual_inline_current_sensing.png)

## What it found

### 1. The FPGA does not meet lesson 11's condition

`channel_core.v` reads A and B together 1.61 µs after the middle of
every period and works C out as −(A + B). It never reads at the start
of the period.

Without any edge disturbance that works well. The 1.61 µs wait cancels
the lateness of the amplifier, the filter and the gate driver. The
worst reading in the sweep is 0.45 A off at 70 A. Read at the middle
with no wait it would be 3.3 A.

With the disturbance from the datasheet's picture it does not:

| Depth | Speed, full battery | Highest duty | A or B moved by | At the better centre, total error |
|---|---|---|---|---|
| up to 0.6 | 8 200 RPM | 80 % | one count or less | 0.39 A |
| 0.7 | 9 500 RPM | 85 % | 0.16 A | 0.46 A |
| 0.8 | 10 900 RPM | 90 % | 0.40 A | 0.51 A |
| 0.9 | 12 200 RPM | 95 % | 1.4 A | 0.52 A |
| 0.95 | 12 900 RPM | 97 % | 1.6 A | 0.69 A |
| 1.0 | 13 600 RPM | 100 % | 22 A | 0.80 A |

The hand figure: the filter needs 6.1 µs after an edge. The reading is
1.61 µs after the middle. The edge before it is 0.2 µs late (driver)
and up to 0.42 µs later still (dead time). So the limit is

    duty = 1 − 2 × (6.1 + 0.2 + 0.42 − 1.61) µs / 50 µs = 79.5 %

Phases A and B both reach a duty of 0.5 + depth / 2, so that is depth
0.59. Field weakening runs at depth 1.0 all the time, so it is the
worst place.

Lessons 14 and 15 could not have seen this. Their amplifier is modelled
as a lag and a slew limit, with nothing at the edge.

**Proposed, in this order:**

1. Put the disturbance into lesson 14's amplifier model
   (`sim/14_closed_loop/sim.cpp`, the INA240 block), using the two
   tables in `dual.py` (`CM_RISE`, `CM_FALL`), so the failure exists as
   a closed-loop test before anything is changed.
2. Then change `channel_core.v` to read at both quiet moments. `pwm3`
   already gives a pulse at each (`sample` at the middle, `valley` at
   the start). Start the converter link 1.61 µs after either one, and
   for each phase keep the reading from the moment further from that
   phase's last edge: the middle if its compare value is under
   `HALF / 2`, the start if it is over. Two link runs fit in a period
   (each is two frames, about 11 µs).
3. That change is not a three-line edit. A reading taken at the start
   is 25 µs older than one taken at the middle. At 15 600 RPM the
   rotor turns 16° in 25 µs. The loop has to use each reading with the
   angle of its own moment. This is not designed here.

### 2. The trip may act on the disturbance

The comparators watch the same filtered signal. After each edge the
signal dips, and both kinds of edge push it the same way: down, towards
the lower trip level. A current flowing into the bridge is pushed
towards its trip.

- One edge: 7.2 A deep. Two edges of a short pulse together: 8.3 A.
- The dip stays past the trip level for 1.2 to 1.8 µs. The comparator
  answers in 0.6 µs (LM339LV page 13, typical).
- So any winding carrying more than about 71 A into the bridge could
  trip the board. 76 A held still is 3.7 A under the trip. 70 A turning
  has peaks of 76.5 A.

If the picture is of the gain-200 part the dip is 0.8 A and nothing
trips.

**Proposed:** measure first, with the trip line on a scope. If it is
confirmed there are two ways out, and the owner chooses:

- **Raise the trip.** In `board/dual/circuit.py`, the line
  `R(trip, "18.7k", m("OC_HI_REF"), m("OC_LO_REF"), note="trip thresholds, middle")`
  becomes `"24.3k"`. The levels move to 2.555 V and 0.745 V, which is
  ±90.5 A. That clears 76 + 8.3 + 0.3 = 84.6 A and is still 54 A inside
  the amplifier's range. Cost: a real overcurrent is stopped 11 A
  later. The bus after a trip of both channels would be 66.3 V, not
  65.8 V. What the MOSFETs and the fuse make of 91 A was not checked.
- **Lower the current.** About 65 A turning in the FPGA (register 32),
  instead of 70 A. Cost: 7 % of the torque.

### 3. The kept-charged capacitor costs 1 % of gain

The 100 kΩ that keeps the slow filter's 15 nF charged joins that
capacitor to the signal all the time. For anything that changes faster
than about 105 Hz (900 RPM with this motor) the 1 kΩ and the 100 kΩ act
as a divider. A turning motor's current reads 0.99 % small. A stalled
motor's reads exactly. At 76 A that is 0.76 A, as much as the shunt's
own 1 %. `circuit.py` already says "it changes the fast setting by
1 %"; this lesson adds that it depends on speed. The size is known, so
the FPGA or the host can correct it. No circuit change is proposed.

### 4. The voltage margin is wider than in lesson 11

| | Low end | High end |
|---|---|---|
| Switch node on this board | −1.2 V (IPB027N10N5 page 5, at most, 100 A) | 65.8 V after both channels trip at the latest trip level |
| INA240, recommended (page 4) | −4 V | 80 V |
| INA240, absolute maximum (page 4) | −6 V | 90 V |
| Margin to the recommended range | 2.8 V | 14 V |

Ringing is still not modelled. It has 14 V to use, not 5 V.

One thing to know: the bus surge diode (SMBJ58A) holds 93.6 V at 6.4 A.
That is above the amplifier's 90 V absolute limit. A surge that works
the diode that hard would also overstress the six amplifiers.

### 5. The shunt

76 A held still makes 2.89 W against 6 W. Lesson 11 could not read the
derating curve. It is read now (Bourns page 3, by eye): full power up
to a 70 °C terminal, then a straight line to zero at 170 °C. So 2.89 W
is allowed up to a 122 °C terminal.

### 6. Small things

- The amplifier rests at half the 3.3 V rail. The converters' reference
  is that rail less 2.4 mV (the 2.2 Ω resistor). Zero current reads 1.5
  counts above mid-scale. The FPGA already measures its own zero each
  time a bridge starts.
- The FPGA's 1.61 µs wait leaves out half the dead time (0.21 µs). A
  wait of 65 clocks instead of 58 would cancel it by the formula. In
  the sweep it made no real difference (0.41 A against 0.45 A), so no
  change is proposed.

## Where the figures come from

| Figure | Source |
|---|---|
| Shunt, amplifier, filter, 100 kΩ, trip and over-voltage dividers, 2.2 Ω, bus capacitors | `board/dual/circuit.py`, read when the script runs |
| PWM period, dead time, reading moment, phase C worked out | `fpga/dual/rtl/channel_core.v`, read as text |
| INA240: gain, errors, noise, bandwidth, slew rate | TI SBOS662C page 5 |
| INA240: common-mode range | SBOS662C page 4 |
| INA240: edge disturbance | SBOS662C page 9, figures 7-21 and 7-22, **read by eye** (lesson 11's tables) |
| ADS7038: 12 bits, errors; supply current 550 µA at most | TI SBAS979C pages 5 and 6 |
| MOSFET diode 1.2 V at most at 100 A; 2.7 mΩ at most | Infineon IPB027N10N5 Rev. 2.4, pages 5 and 1 |
| Gate driver delay 200 ns | TI SLVSDY6A page 12 |
| Comparator offset 3 mV, delay 600 ns typical | TI SNOSDA4D pages 12 and 13 |
| Shunt 6 W at 70 °C terminal; derating | Bourns CSS2H-2512, REV. 01/26, pages 1 and 3 (curve **by eye**) |
| Surge diode 64.4 to 71.2 V, 93.6 V at 6.4 A | as `circuit.py` quotes Vishay 88392; not re-read |
| 76 A held, 70 A limit, 15 600 RPM | lesson 15's README |
| Over-voltage trip 63.9 V at its latest | lesson 13's README |
| Motor 16 µH, 0.039 Ω, 7 pole pairs, 270 RPM/V | lesson 05 |

The Bourns datasheet was not in `docs/datasheets`. It was fetched from
bourns.com on 2026-12-10 and saved as `bourns_css2h-2512.pdf`. It is
not yet in `board/datasheet-log.md`.

## What this does not cover

- **The disturbance on a real board.** Everything in findings 1 and 2
  comes from one picture, read by eye, of a part whose gain is not
  stated, with an 80 V edge of unstated speed. Ours is 50.4 V. No
  scaling is taken for either. Two edges close together are simply
  added. **Unverified. Measure it.**
- **The control loop.** This script reads currents; it does not close a
  loop. What a 1.4 A or 22 A reading error does to the motor is not
  shown.
- **Currents near zero.** The model lets the sine's sign decide what the
  node does in the dead time. Near a zero crossing the ripple changes
  the sign inside a period. Those periods are left out of the hand
  formula's comparison. As the FPGA reads, the formula is compared for
  448 of the 1 155 readings; the rest are these periods, quiet
  stretches too short for the formula, and phase C, which is worked
  out. The worst error among the rest is 0.45 A, and they are in every
  other check.
- **The other channel.** Two bridges share one bus and one ground.
  Disturbance from the other motor's edges, through ground or layout,
  is not modelled. Only each amplifier's own edge is.
- **Ringing of the switch node** above the bus or below ground.
- **Phase C's own reading,** taken 5.3 µs after A and B and used only
  for the sensor check. At high duty it falls after the next edge.
  `channel_core.v` already allows for that by waiting 16 periods.
- **A motor with more inductance, or one driven above the bus voltage.**
  Both raise the bus after a trip beyond the 65.8 V worked out here.
- **Part tolerances** of the trip divider (1 % resistors move the levels
  by about 1 A), and the bus capacitors' real capacitance (printed
  values are used).
- **The slow filter setting** (16 nF), the converter's sampling
  capacitor, and the amplifier's slow settling. As lesson 11.
- **Heat:** the shunt's terminal temperature, which depends on the
  copper and the MOSFETs beside it.
- **The comparator's delay** is a typical figure at 10 mV of overdrive.
  A dip shorter than that may or may not trip it.
