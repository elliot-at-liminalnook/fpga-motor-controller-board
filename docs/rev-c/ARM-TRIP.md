# Reject a sudden change in motion before calculating the next pulse

**The executed angle check stopped 12 of 14 reversals in the same controller update.** Without it, the modeled current veto stopped nine later. Two reversals close to rest still escaped both checks. Keep independent direction verification at startup, an independent current limit and a separate means of supporting the load.

This is a test of the [two-joint arm](ARM-TRIAL.md). A fault changes the sign of the rotor angle reaching the shoulder processor. It leaves the other joint active. The 72 A ceiling is a comparison target for a specified winding fault. It has no hardware qualification.

## Starting shutdown at the intended ceiling is too late

At 48 ms, reverse the shoulder angle on a 97 ms lift. With a 26.1 V supply and 16 µH winding the old channel trips 121.56 µs after the start of the injected update. The peak reaches 72.28 A. Three integration steps reproduce the excess. Starting earlier with the fast proposal reduces the peak to 69.57 A. The software check rejects the affected update before issuing another sequence. Its entire run peaks at 36.31 A.

| Independent model without the extra angle check | Peak at 48 ms injection | Largest peak in ten reversals | Conditional upper calculation | Healthy 60 A moves stopped early |
|---|---:|---:|---:|---:|
| Original 72 A plus 333 ns | 72.28 A | 72.85 A | No earlier trigger | 0 of 2 |
| 11.5 and 2.37 kΩ, 440 ns | 69.57 A | 70.65 A | 71.97 A | 0 of 2 |
| Same pair, 790 ns | 69.88 A | 71.47 A | 73.97 A | Same early thresholds |
| 11.8 and 3.09 kΩ, 790 ns | 62.50 A | 64.17 A | 66.54 A | 2 of 2 |

The ten [reversal tests](../../revc/evidence/arm-trip.csv) include the original event plus three start times at each of three additional supply and inductance combinations. The combined range is 26.1 to 37.8 V and 8.8 to 16 µH. Seven tests reach a current veto in each group. The controller rejects three larger angle errors on its existing four-update check.

The earlier [divider calculation](TRIP-PAIR.md) bounds current growth at 5.70 A/µs under its assumptions. The largest observed slope here is only 3.70 A/µs rounded up. The 790 ns variant with the higher threshold therefore looks acceptable in these trajectories but loses the calculated margin. Even 440 ns leaves just 27 mA in that calculation. Real switching interference, detector delay and ground error could consume it. Neither result supports a hard limit in a physical device. A bridge short or broken sensor lies outside this comparison.

## A lower setting stopped both valid fast moves

The nuisance test uses the earliest threshold with zero extra delay. The high pair can start at 63.08 A. The lower pair can start at 55.85 A. Both 40 A movements continued under either setting. At 60 A the lower pair stopped the shoulder at 29.25 ms on both supplies. The hand then missed by more than 90 mm. Select the lower threshold only for a separately evaluated, lower-current design.

For the late test, remove the growth term from each [calculated limit](../../revc/trip_pair.py) before applying delay in the [switching model](../../revc/m4/phase_veto.hpp). The higher pair starts a timer at +69.47 or −69.20 A. Each phase and polarity must remain above its own threshold for the full delay. The timer starts at the first observed crossing and stops on the next integration endpoint after the specified duration. The original cutoff remains in parallel. This is a threshold and delay approximation. It assumes an independent measurement of true phase current. Sensor dynamics, interruptions shorter than a step, latching hardware and the full voltage response need separate tests.

## Checking change of speed catches smaller errors

The [processor patch](../../revc/m4/frame_jump.h) compares wrapped electrical angles in units of 1/65,536 turn. Rejecting jumps over 8,192 units in 50 µs alone caught six of 14 sign reversals. Three more reached the current veto. Adding a limit of 336 units on the change in successive increments caught 12 immediately. Each mechanical encoder count moves the electrical angle by 112 units. Three such counts allow two for rounding and one for additional change. Those limits are trial settings. Check acceleration, encoder distortion, vibration and sample timing across the full desired speed range. The existing four-update test remains active.

The two escapes begin at 20 and 24 ms. The first persists through an extended 80 ms observation and reaches a 5.79 mm hand error. Frozen angle, half gain on both current paths, corrupted final request and 100 µs old samples with fresh labels still escape their 25 ms tests. The [second rotor reference study](POSITION-GUARD.md) addresses a different fault set. Preserve independent polarity and mapping checks.

The 60 A fast arm still completes under the change check. Estimated spare clocks fall from 881 to 842 at the shoulder and 327 to 288 at the elbow before charging capture and transfer. The [new core](../../revc/arm_bench.py) is compiled separately and executed alongside a native arithmetic check.

## The numerical checks preserve the original failures

Run `python3 -B -m revc.arm_trip`. The [runner](../../revc/arm_trip.py) exercises 126 cases and [records](../../revc/evidence/arm-trip.json) 449,880 emulated current updates. It compares three unchanged runs against the previous results. Maximum integration steps of 27.78, 13.89 and 6.94 ns change the four original peak comparisons by less than 0.016 A within each set. Stop frames and channels agree. [Boundary tests](../../revc/test/phase_veto.cpp) exercise both signs on all three phases, interrupted dwell, the original veto, wraparound and first-sample behavior.
