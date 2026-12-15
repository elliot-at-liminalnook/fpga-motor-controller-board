# Keep a separate voltage reference in the shutdown comparison

**Give each drive its own way to remove permission on a rising supply even if the controller stops.** A TLV3202 comparator and a REF3425 voltage reference leave about 0.44 V of room on each side of the nine-cell challenge. The integrated comparators need more storage under their published timing test conditions. The 0.44 V is conditional on disturbance, shutdown and component assumptions. No physical trip time has been established.

## A simpler detector can require a larger energy store

Compare 24 drives, with eight of each size and 12 to 1 on the heavy joints. Use the [original local energy bound](CUTOFF-ROOM.md) and the same resistor and filter choices for all three sizes within a trial. A positive early margin permits the assumed braking voltage. A positive late margin keeps the disconnected drive under 50 V. The challenge combines 100 ns of 8 V disturbance in each 16.67 µs switching period with 5 µs for the rest of the shutdown after the detector acts.

| Detector case | Best smaller margin with 112 capacitors | Smallest passing count in search | Capacitor cost | Additional cost per motor |
|---|---:|---:|---:|---:|
| Separate comparator and 2.5 V reference | +0.44 V | 112 | $222 | — |
| TLV4051R1 | −1.39 V | 176 | $349 | $5.29 |
| TPS3701 | −1.88 V | 144 | $286 | $2.65 |

The last column gives the premium the separate circuit could cost per motor before the estimated capacitor savings disappear. It excludes assembly differences, power supplies, board area and effects on service. The [price index](../../revc/reference/interface-prices.csv) lists the TLV3202 at $1.507 for 24, before the reference and other parts. Avoid double counting any existing [shutdown allowance](ECONOMICS.md). A shared reference could save cost but could also defeat several shutdown paths at once.

The [expanded search](../../revc/evidence/voltage-added.csv) only adds active capacitors to the original bank. It tries up to 24 per axis. An integrated part might act earlier at smaller overdrive. Its published typical time alone supplies no bound at that smaller signal. The [TI data](datasheet-log.md#voltage-cutoff-depends-on-the-input-direction-and-test-level) show why the fastest advertised time can mislead.

- A 20 mV comparator test level becomes 0.33 V on the selected 2.5 V divider. The integrated 1.2 V example needs about 3.4 V beyond threshold to reproduce its 100 mV test level.
- The TPS3701 timing footnote refers to the **input** direction. Use 28.1 µs typical for rising input. Even its specified supply and pull-up load differ from the low-voltage logic around a drive.
- All three need verification on slow ramps, small pulses and disturbed grounds over temperature. Test against loss of reference, pull-up, divider, power and the final switching permission. An alert that only reaches software cannot stop a stalled processor.

## The heavy joint limits both sides of the nine-cell window

The best challenge setting in the [nine-cell comparison](../../revc/evidence/voltage-search.csv) uses a 30.9 kΩ upper leg, a 2 kΩ lower leg and 1.5 nF of effective filter capacitance. These are provisional values for comparing designs. The nominal divider threshold is 41.125 V. All six heavy storage capacitors are active.

1. **Avoid a false trip.** The [returning robot](RAIL-CHOICE.md) gives an estimated maximum of 38.011 V. Allow 1 V more at the hub, 0.521 V of repeated capacitor ripple, a 0.360 V resistive step and 0.328 V of residual noise. This reaches 40.220 V against the earliest estimated threshold of 40.662 V.
2. **Detect a real rise.** The latest static threshold is 41.593 V. Add 0.331 V for comparator overdrive, 0.360 V for a possible hidden resistive step, 0.406 V of filter lag and 0.328 V of opposite disturbance. The internal capacitor can reach 43.018 V before the modeled timing interval begins.
3. **End the current.** Allow 55 ns propagation plus the assumed 5 µs to turn off the switches. The original voltage bound gives 49.56 V at 12 rad/s. The combined estimate gives 49.15 V. At 24 rad/s the original gives 53.26 V. At 48 rad/s the passive bound no longer applies.

Five of 50 common settings fit this challenge. Increasing the disturbance duration to 300 ns eliminates all 50. The best then misses by about 3 mV, much smaller than the unverified errors. Keep separate checks on the [voltage at each transistor](DAMPING.md), energy in disconnected leads, unequal capacitor currents and mechanical support. The 55 V budget in the ten-cell comparison is incompatible with some purchased drives.

## Reproduce what the filter budget assumes

The [script](../../revc/voltage_veto.py) enumerates [5,400 axis settings](../../revc/evidence/voltage-sweep.csv) and [240 fixed-design stresses](../../revc/evidence/voltage-fixed.csv). It retains the published overdrive test conditions. The added signal required to qualify the comparator is separate from its propagation time.

- At the 5 V comparator, budget 6 mV of offset, 2.4 mV of hysteresis and 0.8 mV for supply and common-mode error. The latter two are trial allowances. For the 2.5 V reference, initial error and full-span drift total 1.49 parts per thousand. Use a provisional 2 parts per thousand including line, light loading and other errors. Startup and long-term stability need verification. The input current allowances are 5, 5 and 25 nA in table order. The second and third extrapolate from published test points.
- Vary each divider leg independently by ±0.3% including drift. Vary mounted filter capacitance by ±15%. The divider's parallel resistance times capacitance sets the time constant. A capacitor voltage with slope bounded by S differs from its settled first-order filtered value by at most S times the longest time constant. This follows by averaging past differences over the exponential response. Require valid initial conditions.
- With a settled periodic waveform of period T, voltage can deviate above its mean by at most ST/4. Integrate the slope bound over the shorter distance around the period. Use the charge-current ceiling divided by effective capacitance for S. At 72 A and 576 µF it is 0.125 V/µs. The resistive term uses 5 mΩ for the heavy bank. The switching-period assumption needs a separate check during load changes.
- If total disturbance duration is at most w in **every sliding interval** T, the maximum excursion is bounded by `amplitude × (1 − exp(−w/τ)) / (1 − exp(−T/τ))` at the shortest time constant τ. Pack each interval's disturbance at its most recent end to maximize the weighted average. The disturbance is a voltage error at the sensing point. Real extra bus energy would also need to enter the energy balance.

Run `python3 -B -m revc.voltage_veto --local`. The [tests](../../revc/test/test_voltage_veto.py) cover independent divider corners, all 2,024 ways to distribute three disturbance slots over a 24-slot period, a rising ramp and deliberate misses. Threshold savings remain provisional until an independent measurement of the reference, noise, delay and cutoff path supports them.
