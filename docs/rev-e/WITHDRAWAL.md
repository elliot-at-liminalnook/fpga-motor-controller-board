# A digital veto starts a shutdown. Follow the current and the load.

**Keep a separate path to remove gate drive and a separate way to support the joint.** In the modeled wheel slowdown the controller delivered **38.99 mN·m·s** of turning impulse after the position signal froze and before turnoff. Another **0.32 mN·m·s** followed it. A faster response to stale observations matters more here than shaving a microsecond off the switch. Other faults have much less time available.

[Evaluation method](CUT-TEST.md) · [digital monitor](MONITOR.md) · [before the cut](../../reve/evidence/intervene-groups.csv) · [after it](../../reve/evidence/tail-summary.csv) · [circuit comparison](RINGING.md)

## The timing margin depends on which failure occurs

The [offline tap](../../reve/lab/latch.hpp) samples the original driven machine. It integrates a partial interval on a copy and checks the final state against the unchanged trajectory. It retains average pole voltage during an edge. All 344 histories reproduced their minimum pulse-average torque, maximum lead current, period count, first digital stop and cause. The hardware monitor runs in simulation. Its decision changes the modeled plant through this recorded-state handoff.

The 160 stops after startup span 20 disturbances per motor on lot 5510. Start at the end of monitor count 318. Charge each case a separate turnoff delay, during which it receives the original drive. A reversal counts a negative average in a completed pulse or the final partial pulse. The instantaneous column tests only the sampled cut point. A high peak compares a motor lead against the original [simulation threshold](../../reve/lab/couple.py). These are conditional counts and maxima across different motors.

| Extra delay | Reversals | Negative at cut | High peaks | Largest peak | Largest magnetic store |
|---:|---:|---:|---:|---:|---:|
| 0 µs | 0 | 0 | 0 | 21.28 A | 13.04 mJ |
| 0.5 µs | 0 | 0 | 0 | 22.11 A | 13.05 mJ |
| 3.375 µs | 0 | 0 | 0 | 24.12 A | 14.05 mJ |
| 5 µs | 0 | 1 | 0 | 24.12 A | 14.03 mJ |
| 50 µs | 1 | 1 | 0 | 42.88 A | 28.05 mJ |
| 100 µs | 5 | 5 | 2 | 69.90 A | 56.35 mJ |
| 500 µs | 27 | 27 | 23 | 235.29 A | 419.53 mJ |

The MAD 8318 low-effort stale-angle case reached −0.0149 N·m at the 5 µs point. A small instantaneous reversal may be normal switching ripple. The model cannot tell us what is safe. Retain the 3.375 µs remaining window for discussion with the gate path and check its full delay under load. The [independent voltage interrupt](../rev-c/CUTOFF-ROOM.md) has its own timing origin. Neither covers a shorted transistor.

## Separate new energy from energy already stored

With drive removed, winding current can still flow back through the switches' passive paths. A moving load can also turn the motor into a generator. The [solver](../../reve/lab/passive.cpp) follows each case for 2 ms with a local 470 µF link, 10 mΩ capacitor resistance and the machine's instantaneous speed held externally. Use 0.5 µs after the digital decision for this comparison. Each column shows a separate maximum across the 20 cases for that motor.

| Motor | Input | Bus rise | Last lead above 10 mA | Added to capacitor | Absolute torque integrated after cut |
|---|---:|---:|---:|---:|---:|
| BotWheel | 24 V | 1.186 V | 461.6 µs | 13.71 mJ | 657.6 µN·m·s |
| D5065 | 42 V | 0.229 V | 11.7 µs | 3.76 mJ | 2.8 µN·m·s |
| D6374 | 42 V | 0.335 V | 22.1 µs | 6.07 mJ | 8.7 µN·m·s |
| GBM5208 | 24 V | 0.030 V | 80.7 µs | 0.33 mJ | 4.5 µN·m·s |
| M8325s | 37.8 V | 0.230 V | 8.3 µs | 3.00 mJ | 7.5 µN·m·s |
| MAD 8318 | 42 V | 0.170 V | 10.9 µs | 2.61 mJ | 4.8 µN·m·s |
| mj5208 | 32 V | 0.226 V | 27.4 µs | 3.32 mJ | 2.9 µN·m·s |
| NEMA 34 | 48 V | 0.519 V | 65.0 µs | 11.65 mJ | 22.9 µN·m·s |

The BotWheel at −11 rad/s returned the most energy. At 47 µF and 40 mΩ, the same case took a 24 V supply to **33.59 V**. Review the whole branch for that voltage even if the battery never exceeds 24 V. The largest pre-cut impulse came from a separate wheel slowdown. The stale signal persisted through 13.764 ms with an effective 3 A request. The slower quarter-command case ran 18.180 ms. Impulse includes delivered effort the controller may still have wanted. It cannot establish excess contact force.

## Reject a universal short as the fallback

Connecting all three motor leads together diverts energy from the bus. With an assumed 5 mΩ return per lead, **102 of 160** fixed-speed replays crossed the current screen after that change. The highest peak was 218.55 A on the 35 A-screened MAD profile. In the same 2 ms, 158/160 still exceeded 10 mA at the end. This stress test assumes ongoing mechanical input. It also assumes the ability to control all three switches in a fault, contrary to a drive-off requirement.

Repeat with the three available rotor inertia models, no external torque and no extra load. A short still exceeded the screen in 33/60 and reached 195.92 A. At rest a short provides no static torque. Neither choice establishes holding. Keep the [power-loss catch and room](../rev-c/COAST-ROOM.md) outside active control.

## Check the electrical calculation

In stationary two-axis coordinates, each lead current is a projection of a vector. The three leads sum to zero. The charging current is the largest absolute projection. Solve the implicit winding step in magnetic flux. Six possible signed maximum leads give six quadratic interiors. When a lead reaches zero there are six boundary rays and a possible all-off point. Check the minimum across feasible states. A separate [phase test](../../reve/tests/test_passive.py) reconstructs a physically possible neutral voltage at 512 random steps. Track the direction-dependent inductance and torque, harmonics of the magnet voltage, shaft work, resistor loss, capacitor energy and numerical loss separately.

- [C comparison](../../reve/evidence/uncouple-comparison.csv) used the frozen three-lead model's 25 ns results and 25, 12.5 and 6.25 ns here. At the finest interval maximum differences were 1.76 mV on peak voltage, 1.77 mV on final voltage, 0.0325 A on peak charging current and 39.8 µJ on shaft work. Zero voltage classifications changed across 483 cases. The initial charging current here is instantaneous. C samples the first interval's average, which explains the persistent difference for high starting current.
- [E results](../../reve/evidence/tail-cases.csv.gz) include 1,440 nominal cuts, 160 smaller links, 160 shorts and 120 tests with finite inertia. Halving 12.5 ns for the passive paths and 100 ns for shorts changed peak voltage by at most 1.37 mV, peak current by 0.011 A, reverse impulse by 0.67 µN·m·s and winding path energy by 0.197 mJ. No current-screen result changed. The largest numerical loss in the 0.5 µs, 470 µF drive-off cases was 4.22 µJ.
- Two of 160 drives exceeded the separate optical pickup's acceleration screen. Sixty-eight of 1,440 [handoff points](../../reve/evidence/intervene-states.csv.gz) occur in a switching interval with a floating or slewing lead. The working pole voltages inside those intervals are averages. The [pole-capacitance experiment](RINGING.md) examines a supported subset with settled poles.

The model isolates the supply at turnoff and misses incoming cable energy, transistor spikes, actual drive delays, common failures, magnetic saturation and frequency-dependent loss. It treats the drive as present before the veto even when the shadow monitor is qualifying. The primary controller handled eight invalid inputs separately. Hidden stationary and creeping faults remain hidden. These tests give no safety or release credit for those gaps.
