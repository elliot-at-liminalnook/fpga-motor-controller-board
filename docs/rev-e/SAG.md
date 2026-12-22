# Turning off the switches can leave a generator connected

**Keep an independent local rail monitor, a verified way to separate a failed branch, and an energy path on the motor side.** In 22 of 28 simulated motions a motor driven by an external load supplied more than 72 A through passive paths into a faulted 8 V supply, even with a modeled 2 µs response after crossing 40 V. Ideal isolation with a local 470 µF capacitor avoided those crossings. One abrupt case still reached 71.63 A. This is much too close to the comparison threshold for a protection claim. A real system also has to interrupt cable current without destroying the isolator or overcharging the local supply.

[Initial conditions](SAG-TEST.md) · [original faults](../../reve/evidence/envelope-stops.csv.gz) · [860 events](../../reve/evidence/sag-episodes.csv.gz) · [5,260 stop calculations](../../reve/evidence/sag-states.csv.gz) · [continuous test](SLEW-TEST.md) · [1,900 responses](../../reve/evidence/slew-responses.csv.gz)

## A voltage loss can be faster than the current feedback

The [motion study](OVERRUN.md) admitted 78 of 136 requests on a 42 V rail before a forced 25.2 V step at the start of the high effort. Without the added veto, 21 of those crossed 72 A. A speed-only veto left all 21. An ideal rail measurement arriving one tick late with another 50 µs before removal left 14. Waiting five additional ticks left 20. Use these counts to compare times. They do not predict fault incidence.

[Capturing the actual currents](../../reve/lab/sag.py) at different fractions of the carrier reproduced the 136 step results. A new panel used six other M83s, 18–32 rad/s at the joint, both reductions and onset up to 2 ms after the push began. It admitted 46 of 60 motions. A separate 2 ms passive solve continued the same speed.

| Total time to removal after an instantaneous 42 to 25.2 V step | Above 72 A of original 78 | Above 72 A of new 46 | Highest through removal, new |
|---|---:|---:|---:|
| 5 µs | 0 | 0 | 66.59 A |
| 10 µs | 0 | 0 | 70.94 A |
| 16.67 µs | 0 | 1 | 74.06 A |
| 33.33 µs | 2 | 6 | 81.11 A |
| 50 µs | 10 | 9 | 84.69 A |
| 100 µs | 14 | 10 | 86.22 A |

The first approximation changed the supply in 50 µs steps. It froze that value at cutoff to compare a weakly changing sink (10 F numerical source) with isolated local storage. Neither path added a crossing. Refining 108 continuations from 100 to 25 ns moved peak terminal voltage at most 4.31 mV. Those early calculations cover fixed latencies. In particular, 100 µs would be too soon to credit the sampled veto during the 5 ms fall.

## A 100 µs fall still produced one excess when the clocks moved

The [next solver](../../reve/lab/slew.py) varies the voltage inside the phase calculation. It chose six new M83 devices (9888–9893), each with six drive conditions, and varied the start within the switching cycle. The host admitted 28 of the 36 motions at 42 V. Each used ten fault histories and five stop strategies. Keep the other eight motions as excluded challenges. Only the sampled row receives the ordinary one-tick-old voltage, compared to 41.75 V. The faster rows assume asynchronous removal and optional simultaneous isolation after crossing 40 V. A second fast check at 41.75 V is in the data.

| Final supply | Fall duration | Sampled stop, isolated | 40 V + 2 µs, isolated | 40 V + 5 µs, isolated | 40 V + 10 µs, isolated | 40 V + 2 µs, connected |
|---|---:|---:|---:|---:|---:|---:|
| 25.2 V | instant | 10 | 0 | 0 | 0 | 0 |
| 25.2 V | 25 µs | 10 | 0 | 0 | 0 | 0 |
| 25.2 V | 50 µs | 9 | 0 | 0 | 0 | 0 |
| 25.2 V | 100 µs | 1 | 0 | 0 | 0 | 0 |
| 25.2 V | 250, 1,000 or 5,000 µs, each | 0 | 0 | 0 | 0 | 0 |
| 8 V | instant | 26 | 0 | 3 | 7 | 22 |
| 8 V | 250 or 1,000 µs, each | 0 | 0 | 0 | 0 | 22 |

Cells count phase current above 72 A, through drive and after removal, out of 28 per fall. For the instantaneous 8 V fault, 22 sampled drives stopped at a current-sample error before the planned response. Measured latency in this simulation ranges from 11.89 to 136.91 µs there. For the 5 ms fall to 25.2 V, the sampled action took 177–223 µs. The 40 V path has an assumed exact threshold, no chatter and a single total delay. The 41.75 V fast comparison reached the 40 V path's same crossing counts at 2 µs in this panel. Noise, ordinary ripple and tolerance could cause nuisance stops. A clockless path must remain independent of the normal sensing power and logic.

## External work keeps arriving after the decision

Device 9889 at 12 to 1 and 24 rad/s (case 109) reached the 40 V trigger during a 1 ms fall to 8 V. At release the winding held 6.67 mJ and the supply was 39.93 V. With the local capacitor alone, peak phase current **after** cutoff was 39.73 A. With a continuing 10 mΩ feed to the bad supply, the idealized calculation reached 173.49 A, still 168.40 A two milliseconds after the end of the fall. About 2.87 J went to the sink and 5.53 J into path losses. Those extrapolated currents warn of a failure. The constant-inductance, fixed-drop motor and rectifier models lack credible accuracy at that stress. Do not assign ratings from the peak.

Dropping 470 µF from 42 to 25.2 V removes 7.90 mC, about 79 A net discharge at a constant slope over 100 µs. The same duration to 8 V requires about 160 A. Actual source impedance, branch inductance, local storage, short-circuit path, loads and rotor deceleration determine which histories are credible. An instantaneous collapse is a stress case. It does not imply that a normal robot must sustain that fault or restrict ordinary torque to survive it under power.

## Numerical checks and remaining physical gaps

- Replayed 28 prior cuts with exactly matching driven peaks after fixing the recording length so the sensor clock phase stayed identical. The main comparison uses the ordinary powered integration and 200 ns passive steps. The 100 fourfold refinements changed the driven peak by up to 0.010 A, the combined phase peak by 0.055 A and isolated voltage by 0.017 V. No refinement changed the 72 A count. The discrete energy residual stayed below 0.000000000001 J, with numerical damping recorded separately.
- The connected calculation uses the continuously imposed source plus series resistance after release. The isolated solve uses 470 µF with 10 mΩ series resistance and no source after release. Both use the [existing passive bridge](WITHDRAWAL.md) and a fixed external speed. The former lasts until 2 ms after the later of removal and final voltage. The latter lasts 2 ms after removal. The driven calculation scales normalized switch voltage within each small interval. The transition does not include a physical disconnect circuit, cable energy, switch avalanche, parasitic ringing or detector dropout.
- Keep separate current, voltage, motion and motor-side energy constraints. Establish allowed movement with [support after interruption](AFTER.md). A credible branch design must resolve the opposing needs to block a failing supply and retain a place for generated energy. Independent interruption, startup inhibition, manual restart and all hardware release checks remain open.
