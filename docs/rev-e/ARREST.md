# Check motion twice and budget for the stop

**The second observation caught every instrument freeze near impact. It missed all 280 cases where the two observations froze together.** Even with prompt detection, removing power alone let all 216 new landing challenges exhaust the available stroke. A separate mechanical support is a design input. Never authorize a loaded limb on the basis of the current loop or this comparison.

[Original failures](LAND.md) · [voter protocol](ARREST-TEST.md) · [transfer protocol](TRANSFER-TEST.md) · [signals and releases](../../reve/evidence/arrest.json) · [emergency brakes](HOLD-TEST.md)

## Align measurements to the same instant

The [voter](../../reve/controller/tandem.h) sees an absolute compression reading, an encoder word, age and sequence fields, configured shaft direction and nominal geometry. The [instrumentation](../../reve/lab/arrest.py) copies the same 14-bit shaft words the winding loop used. It replays 372 unmodified reference and challenge results exactly, down to the work terms. No future measurement or gear error reaches the voter. This is an executed software comparison. An independently powered receiver, raw input path, clock and physical veto are still needed.

The position comparison runs every 0.5 ms. It delays shaft observations eight 50 µs intervals, bringing nominal ages to 525 and 500 µs. It integrates signed movement across shaft wraps. Two consecutive disagreements with either the starting position or movement over the preceding 2 ms latch a fault. The [trip records](../../reve/evidence/arrest-votes.csv.gz) include 3,544 views of 924 physical runs. The same underlying machine can appear in multiple views.

| Condition | Result | Consequence for configuration |
|---|---:|---|
| Original synchronized rigid gear | 0 premature votes in 468 base cases | Test the timing again after changing sensors |
| Take the newest shaft word instead | 137 false votes in 468 | A newer reading may correspond to a different physical instant |
| Reverse the copied shaft direction | 468 of 468 disagreements | Without a third observation the voter cannot tell which end was wrong |
| Add 200 µm apparent deflection per 200 N of shaft load¹ | 53 false votes in 468 | The rigid calibration does not cover flexible structures |
| Increase deflection to 500 µm per 200 N | 386 false votes in 468 | Model load-dependent compliance before using this feature |
| Use a coarser 300 µm measuring step | 8 false votes in 12 | Refuse that resolution for this specific comparison |

¹ Disturbance on the comparison input proportional to the simulated motor effort. No compliance feeds back through the original plant in these stress views. A true elastic transmission changes the dynamics.

## A quiet joint can hide a dead instrument

Freezing compression at 15 ms produced 228 disagreements in 228 exposures. At entry speeds of 0.60, 1.20 and 1.68 m/s the worst delays were 4.5, 1.0 and 0.5 ms. These start at the scheduled missing update. The last good reading is already one 0.5 ms interval older.

At 70 ms all 20 mechanisms still available for injection eventually disagreed, taking up to 29 ms. At 250 ms the voter caught ten of sixteen exposed cases with no new load. With an additional 25 N push it caught fourteen of sixteen. The eight misses include six stationary examples. A mechanism that already hit a travel limit before the injection does not count as detected. All 280 shared freezes evaded the check. This last fault freezes the observed position words in the check and the compression packet for control. The underlying commutation channel still operates. Joint loss of commutation requires the [separate direction and staleness analysis](RAW.md).

## Carry load after the electrical stop

[The offline handoff](../../reve/lab/heave.hpp) continues from the last physical positions, velocities, two rotating winding currents and measured supply scenario. The motor receives one more 50 µs drive interval after the vote. The isolated 470 µF link and diode model remove electrical energy while the falling body still moves. Missing data and interruption at a known time can also start the passive simulation. Twelve intentionally delayed cuts came too late to model before the original travel boundary. [Keep them excluded](../../reve/evidence/arrest-excluded.csv).

On [two selection assemblies](../../reve/evidence/transfer-groups.csv), a 4 kN/m spring in parallel with 300 N·s/m of damping arrested all 48 challenges. It left only 0.244 mm of stroke in the worst case. Its moving anchor latches at the current position when support arrives, with zero initial spring energy. The spring acts only in compression. The damper resists motion in both directions from engagement. Gravity then needs 19.61 mm of additional compression for 8 kg. This ideal coupling would require a separately qualified physical device.

Across [216 new cases](../../reve/evidence/arrest-groups.csv) with a 15 ms freeze, the selected setting lost four at 1.68 m/s. The stronger development setting arrested every case but increased impact and support force. The table counts the impact concern **after** turnoff and keeps unsuccessful runs in each row. All are simulations. There is no preferred hardware yet.

| Support | Transfer after cut | Arrests | Ground peaks over 327.5 N | Peak support N | Most energy absorbed or stored, J |
|---|---:|---:|---:|---:|---:|
| None | — | 0 | 40 | 0 | 0 |
| Damper alone, 300 N·s/m | 2 ms | 0 | 96 | 771 | 15.40 |
| Spring alone, 4 kN/m | 2 ms | 0 | 79 | 248 | 7.67 |
| Selected | 2 ms | 212 | 103 | 772 | 15.03 |
| Selected | 10 ms | 147 | 117 | 904 | 15.52 |
| Selected | 30 ms | 71 | 78 | 657 | 6.97 |
| 12 kN/m and 440 N·s/m | 2 ms | 216 | 146 | 1,125 | 13.49 |

An earlier collapse truncates the trajectory. A low peak in a bottomed case omits the physical stop collision. Including the earlier powered portion, 111 selected and 70 stronger cases both arrested and stayed inside the impact comparison. The selected device would absorb peak power near 2 kW for an instant. At 250 ms a power interruption left enough travel for all 16 exposed mechanisms but none settled in the remaining 150 ms. The support comparison requires a quiet final 40 ms. It does not extrapolate a later recovery.

## Smaller local energy storage creates a separate problem

At 42 V with 470 µF the largest terminal estimate in the fresh frozen group was 45.69 V. With **47 µF**, 72 cases crossed 54 V, 30 crossed 60 V and nine crossed 65 V. The worst reached 69.62 V in D63 at sixteen to one, device 9632. The capacitor took 72.45 mJ, exceeding the initial 65.49 mJ of magnetic energy because the shaft continued driving it. A passive diode path, 10 mΩ capacitor resistance, 0.9 V per diode and 5 mΩ per leg were assumed. There is no clamp, cable, live battery, failure of an individual switch or switching transient here. See [the electrical handoff](WITHDRAWAL.md).

Across 3,716 continuations, the largest energy residuals were below 5 fJ electrically and 0.20 nJ mechanically. The shaft exchange approximation differed by up to 0.14 µJ. The integration dissipated up to 0.581 mJ numerically, tracked separately. On the twelve original freezes reducing the electrical step from 250 to 62.5 ns and mechanical step from 50 to 6.25 µs changed peak link voltage by at most 0.011 V and compression by under 0.1 µm. The faster sampling resolved up to 6.49 N more support force. Conservation tests check arithmetic. Actual compliance, friction, support latency and the independent common-cause paths dominate the uncertainty.
