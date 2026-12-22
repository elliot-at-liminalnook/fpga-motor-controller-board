# Giving up braking can keep the supply voltage down and let the robot overshoot

**Keep this experiment out of prescribed stops, balancing, tensioning and load support.** The newest local algorithm kept 32 of 32 fresh simulations within the electrical comparisons. It failed the required braking test twice. One aged voltage reading or a single faulty drive defeated voltage control. Protect the supply independently and reserve power to absorb the entire return before granting motion.

## The cost shows up as motion

Each [four-motor group](QUARTET.md) drove at 24 rad/s through 10:1 gears. Each requested 19.2 N·m of opposing torque for 30 ms, or 0.576 N·m·s of impulse. Torque here means simulated electromagnetic torque times ratio, before transmission losses. The controller can reduce a permitted braking request. It cannot change direction, extend permission or ask for more. Any loss sets a sticky flag. Use only where **every intermediate effort down to zero** is allowed. Loss of drive cannot guarantee zero torque either. See [passive generation](SAG.md).

| Supply path | Worst local voltage | Smallest fraction delivered on any axis | Largest sum of successive current changes |
|---|---:|---:|---:|
| Two parallel 2 Ω elements | 44.76 V | 97.6% | 66.8 A |
| One remaining | 45.81 V | **48.1%** | 144.5 A |
| Both disabled after 6 ms | 46.76 V | 19.3% | 117.1 A |
| No sink from the start | 46.74 V | 1.1% | 125.8 A |

These are separate extrema over four unseen groups of four M83 motors, forward and reverse. No intervention occurred on the healthy path. To interpret the missing impulse, imagine a freely moving joint with inertia 0.1 kg·m². At full effort its speed falls 5.76 rad/s. At 48.1% it falls only 2.77 rad/s. A subsequent 100 ms of free motion adds **0.299 rad, about 17°**, relative to full braking, even ignoring the separation during the first 30 ms. With 1.1% left, that difference becomes 33°. This is an impulse illustration. The dynamometers impose speed, so slowing down, travel limits, friction and impact require a separate body simulation.

## Fast recovery made a violent feedback loop

The [first selection](SHED-TEST.md) compared 22 settings in 176 simulations. A straight ramp from 45.3 to 45.7 V retained at least 58.3% on one remaining resistor. As the voltage fell all four drives restored braking, sending the voltage back up. One command changed by a cumulative 3,047 A during that return. This sums absolute differences *within* the 30 ms window. It excludes the boundary step from the preceding sample. The [second selection](RETURN-TEST.md) compared 25 options in 200 simulations including the earlier rule. The choice starts reducing at 45.0 V, reaches zero at 45.8 V and restores at most 0.25% of permission every 50 µs. No trend prediction. The weakest result fell to 50.31% on that set.

- On the fresh groups above with one resistor, limiting recovery reduced the largest sum from 3,008 to 144.5 A. The first axis's largest high-frequency variation fell from 7.18 to 0.42 N·m. This diagnostic sums squared frequency amplitudes from 1 kHz over 3–30 ms, then takes the square root. It counts the single 10 kHz bin twice in power. A separate time-domain projection confirms the separation with that bin counted once in the stored example.
- **Two of eight missed 50%** with the new rule. The earlier rule held at least 58.1% but failed the 180 A variation screen. Neither qualifies. Repeating eight returns with supply integration at 125 ns instead of 500 ns moved the extreme voltages by ≤8.36 mV and retained fraction by ≤0.191 percentage points. All eight decisions agreed. This checks numerical sensitivity only.

## One stale sensor can endanger its neighbors

The [executable rule](../../reve/controller/recover.h) reads a local voltage in 20 mV steps, a previous speed estimate, a signed request, time and permission. Nominal voltage age is 50 µs. Injected errors here affect the added rule only. The current loop still receives its normal delayed bus value. All 264 challenge cases use separate groups from selection and confirmation.

- An extra **50 µs** hidden delay exceeded 47 V in all eight hot or absent sink trials. Peak voltage was 47.27 V. With 400 µs added, 12/16 exceeded, up to 50.70 V. Different delays on different axes failed 8/16. A common −250 mV error left only 44 mV under the threshold.
- A common reading stuck at 42 V reached the simulation cutoff at 58 V in 12/16. **Only one** sensor stuck there still reached cutoff in 8/16. Stuck at 48 V instead removed braking on a healthy path and left about 1% net impulse in the wrong direction during reversal.
- Halving shared storage to 400 µF kept all voltages inside but broke the switch frequency comparison in 8/16. A delayed switch and a 5% resistance rise left the electrical comparisons intact here. They changed braking. Do not infer resistor or switch survivability.
- Reversing reported speed, reporting an expired reading, withdrawing enable and revoking coasting permission each stopped the calculation in 16/16. Code 8100 requests external withdrawal. It does not model that action or prove a safe stop. Code 8058 means the supply reached the integration cutoff. No retention score for either.

Use the [raw comparisons](../../reve/evidence/brake_trials-cases.csv), [sampled traces](../../reve/evidence/brake_trials-traces.csv.gz), [refinement](../../reve/evidence/brake_trials-grid.csv) and [replay](../../reve/README.md). The shared switch, wire and gate assumptions in [the hub study](HUB.md) still apply. A credible next experiment needs a branch-independent voltage action, a sized energy sink, measured dead time and a joint with its own inertia and travel. The local command flag should tell the host when the predicted path no longer holds.
