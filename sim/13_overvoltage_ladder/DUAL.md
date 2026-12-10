# Lesson 13 on the two-channel board: braking when the battery lets go

**What to take away:** this board has no brake resistor, so when a motor brakes and the battery stops taking
the current, the only thing that acts is the over-voltage trip. Until 2026-12-10 the trip saw the bus about
0.3 ms late, because it watched the converter's filtered reading, and in the worst case the bus reached
**81.1 V**, over the 80 V the gate drivers and bulk capacitors are rated for. The audit's fix (`board/decisions.md`
41 j) gave each comparator its own divider with 1 nF, and made the trip level's resistors 0.1 % parts. **With
the circuit as drawn now, the worst case reaches 68.0 V: 12.0 V under 80 V.** `dual.py` passes all 23 checks.

Run it with `python3 dual.py`. It takes about twelve seconds and needs ngspice.

![the bus in the four cases](dual_overvoltage.png)

## Words used

- **Bus:** the board's supply, the battery's voltage as it arrives on the board. Twelve bulk capacitors
  (1.2 mF) sit across it.
- **Braking:** a turning motor slowed by the board works as a generator. The power goes back into the bus.
  With a battery connected, it charges the battery.
- **The battery lets go:** the battery stops taking current. Its own protection circuit opens (many do when
  charged too hard), or the fuse opens, or someone opens the switch or the plug on the lead. The braking power
  then has only the capacitors to go to.
- **Over-voltage trip:** a comparator (a chip that says which of two voltages is higher) on each channel. When
  the bus reading passes a set level it switches that channel's six MOSFETs off and keeps them off.
- **Divider and filter:** two resistors scale the bus down to under 3.3 V so a chip can read it. A capacitor
  across the lower one smooths the reading, and also makes it late.
- **Tolerance:** how far a part's real value may be from its printed one. A "0.1 %" resistor of 10 kΩ is
  between 9.99 and 10.01 kΩ.
- **Surge diode (TVS):** conducts above a set voltage. Meant for short spikes.
- **Back-EMF:** the voltage a turning motor makes by itself.

## What changed from the old board, and in the audit

The old lesson's ladder had three rungs: brake resistor (57.4 V), trip (60.3 V), surge diode (from 64.4 V).

| | Old board | Two-channel board before the audit | Two-channel board as drawn now |
|---|---|---|---|
| Brake resistor | switch on the board, on at 57.4 V | **none** (the owner's decision: `board/features.md`, row 5) | none |
| Bulk capacitors | 600 µF | 1,200 µF | 1,200 µF |
| Current the bus may be fed | 30 A in the lesson | up to 100 A (both motors braking at 76 A from top speed) | the same |
| What the trip comparator watches | its own divider, 1 nF: **10 µs** | the converter's reading `VBUS_SENSE`, 100 nF: **317 µs** | its own divider `M<n>_OV_SENSE`, 1 nF: **3.2 µs** |
| Trip level's resistors | | no tolerance stated (taken as 1 %) | 0.1 % (the five of the level); the 3.3 V rail's two are 1 % |
| Trip level | 60.3 V, 63.9 V at most | 60.6 V; **56.9 to 64.5 V** over the tolerances | 60.6 V; **58.2 to 63.1 V** |
| Surge diode | SMBJ58A | SMBJ58A (Vishay): starts 64.4 to 71.2 V, 93.6 V at 6.4 A | the same |

The script reads every value from `board/dual/circuit.py` by net name. It finds the comparator on
`M1_OV_TRIP_REF`, follows its other input to a divider from `VBUS`, and reads each resistor's tolerance from
its value ("41.2k 0.1%"). For "before the audit" it puts the comparator back on the converter's divider,
`M1_VBUS_SENSE`, whose values it also reads from `circuit.py`, and takes every resistor as 1 % as the old run did.

## Results

The motor is lesson 15's. "Gates off" is the bus voltage at the moment the MOSFETs actually stop.

| Case | Power into the bus | Trip level | Gates off, by hand / simulated | Peak, by hand / simulated | Under 80 V? |
|---|---|---|---|---|---|
| A: one channel braking at 60 A from 12,900 rpm | 2,255 W | 60.6 V | 60.7 / 60.7 V | 62.5 / 62.5 V | yes, 17.5 V of room |
| B: both channels at 60 A | 4,509 W | 60.6 V | 60.9 / 60.9 V | 64.3 / 64.3 V | yes, 15.7 V of room |
| C: both at 76 A, trip at its highest, surge diode at its latest | 5,558 W | 63.1 V | 63.4 / 63.4 V | 68.2 / 68.0 V | yes, 12.0 V of room |
| C with the surge diode at its earliest (64.4 V) | 5,558 W | 63.1 V | | 67.9 V; the diode takes 0.28 J (hand 0.28 J), 69 W at most | yes |
| Both at 80 A (the overcurrent trip), trip at its highest | 104 A returned | 63.1 V | | 68.7 / 68.4 V | yes, 11.6 V of room |
| E: bridges off at 15,600 rpm, no battery | none: the motor's own voltage | not reached | | 56.9 / 56.6 V | yes |

Before the audit, run by the same script on the old wiring (the comparator on the 100 nF):

| Case | Trip level then | Gates off, by hand / simulated | Peak, by hand / simulated | Now (simulated) |
|---|---|---|---|---|
| A | 60.6 V | 68.5 / 68.2 V | 69.5 / 69.6 V | 62.5 V |
| B | 60.6 V | 72.0 / 71.7 V | 74.0 / 73.9 V | 64.3 V |
| C | 64.5 V | 79.0 / 78.3 V | 81.3 / **81.1 V** | **68.0 V** |
| Both motors at 63 A each: where the bus just reached 80 V | 64.5 V | | 80 (by construction) / 79.3 V | not reached below 80 A |

Tolerances, unchanged: time of the trip within 5 %, gates-off voltage within 0.8 V, peak within 1.0 V, the
diode's energy within 15 %, case E within 1.5 V, the "just reaches 80 V" point within 1.5 V. As drawn there is no such point below the
80 A overcurrent trip, so for the drawn circuit that check became "the peak at 80 A, hand against simulation,
within 1.0 V" (the peak's own tolerance; the before-the-audit circuit keeps the 1.5 V check). A search above
80 A was tried and dropped: at 157 A the hand sum and the simulation differ by 2.6 V, and the board cannot
carry that current anyway. No tolerance was widened. The hand figure
for the trip time takes the bus as a straight ramp. In truth the ramp flattens as the voltage rises (the same
power is less current at a higher voltage), which is why the simulation is up to 3 % earlier.

**Checks, before and after.** On the circuit as committed before the audit the script failed 3 checks (case C
over 80 V; the rungs out of order at rest, 64.5 V against 64.4 V; and in motion, the gates off at 68.2 V in
case A). On today's circuit, before this update, it ran but failed 2: it still took the resistors as 1 %
(so the rungs were out of order at rest), and it searched for a braking limit that no longer exists below
76 A. Now: **23 PASS, 0 FAIL.**

## What it found

1. **The late trip is fixed.** 82.4 kΩ and 3.3 kΩ in parallel are 3,173 Ω; with 1 nF that is 3.2 µs. With
   no battery the bus rises at up to 0.084 V per microsecond, so the reading is at most 0.27 V behind. The
   gates now go off 0.1 to 0.3 V above the trip level, where before it was 8 to 14 V.
2. **The worst case is 68.0 V,** 12.0 V under the gate driver's 80 V absolute maximum (DRV8353 datasheet p10)
   and the bulk capacitors' 80 V rating (Panasonic ZSU sheet p2). Before: 81.1 V.
3. **The rungs are in order, at rest and in motion.** The trip's highest level, 63.1 V, is 1.3 V under the
   surge diode's earliest start (64.4 V; with 1 % parts it was 64.5 V, 0.1 V over). In case C the gates are off
   at 63.4 V, also under it.
4. **The room is still small on both sides.** The trip's band is 4.9 V wide (was 7.6 V) and must fit in the
   9.0 V between hard braking with a battery (55.4 V) and the diode. 2.8 V are left below it, 1.3 V above.
5. **After the trip the motor delivers more than its windings hold.** The old lesson counted 3/4 × L × I²,
   139 mJ here. A motor turning fast also pushes with its back-EMF while the current runs down, and 380 mJ
   arrives in case C: 2.7 times as much. Hand and simulation agree within 0.2 V on the result. A surge diode
   that starts at its earliest then takes 0.28 J, under half of its rated pulse.
6. **The braking-current limit the FPGA had to keep is gone, for this motor.** Before, by hand the bus
   reached 80 V at 63 A in each motor (79.3 V simulated), and only the FPGA's charging limit (register 31,
   0 = none after reset) could have held it. Now the bus stays under 80 V up to the 80 A where each channel's
   own overcurrent trip stops its bridge: 68.4 V there.
7. **The 1 nF has plenty of margin; the level's tolerance was the other half.** By hand, case C stays under
   80 V with any filter up to 99.9 nF on this divider, at today's 0.1 % level. So with 0.1 % parts alone,
   100 nF would have been right at the edge. The audit did both.
8. **With the battery connected nothing trips.** Both channels braking at 76 A lift the bus to 55.4 V
   (0.05 Ω battery); the trip's lowest level is 58.2 V. 2.8 V of room, and a battery with more resistance
   has less.
9. **A motor above the speed the bus can hold (case E) is safe with this motor.** With the bridges off the
   MOSFETs' diodes charge the bus up to the motor's own voltage: 56.6 V at 15,600 rpm. Nothing on the board
   limits this. It would reach 80 V at 21,600 rpm (`decisions.md` 41 d makes this a limit the FPGA must keep).
10. **Afterwards the bus stays charged**, at about 68 V in case C. Nothing discharges it quickly: the four
    dividers on the bus alone would take 26 s to bring it down by two thirds.

## What this does not cover

- **The FPGA's control loop.** The braking bridges are taken as a constant power into the bus. That is the
  worst they can do. In truth a rising bus makes the bridge apply more voltage than the FPGA intended, which
  works against the braking current until the loop corrects, so the real power is likely to fall during the
  rise. Lesson 14's simulation could show it; it was not run here. So 68.0 V is an upper bound, not a
  prediction.
- **Both channels are taken to trip at the same moment and the same level.** Each has its own comparator
  and its own tolerances; one tripping first halves the power and the other then trips later.
- **Motors other than this one.** A motor with more inductance, or one run faster, delivers more after the
  trip. For a standstill trip at 80 A the circuit as drawn holds up to 149 µH per phase on both motors.
- **Braking from above 12,900 rpm** (field weakening). More power and more back-EMF: worse than case C.
- **Braking currents above 80 A.** The overcurrent trip stops them; the hand sums were not checked there.
- **The bulk capacitors' short surge rating.** Panasonic allows 1.25 × rated (100 V), but only at 15 to
  35 °C (ZSU sheet p1). Nothing is given outside that range, so the limit here stays 80 V.
- **The surge diode's heat** beyond one rough comparison with its rated pulse, and its slow-pulse derating.
- **The ceramic capacitors on the bus** (55 µF nominal, less at this voltage) are left out. They help a little.
- **The supplies' own draw from the bus**, which discharges it slowly afterwards, and a way to discharge it
  on purpose.
- **Lesson 15's 25.8 A** for case A's braking is the battery's current averaged over some milliseconds with
  the other channel driving; this lesson's 43 A is one channel's at the first moment. The two were not
  reconciled by a run.
- **The 3.3 V rail's two feedback resistors are 1 %**, as their values state; the regulator's reference is
  0.588 to 0.612 V (TLV62569 p4). Both are in the level's band. Resistor drift with heat and age is not.
- Delays are typical figures (comparator 600 ns, gate driver 200 ns); the datasheets give no maximum.
