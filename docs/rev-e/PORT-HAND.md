# A finger can detect an obstacle and still fail in open air

**Keep the amplifier. Make zero checking a visible commissioning step.** The simulated finger with 4 kHz remote sensing completed 95 of 96 obstacle tasks. Adding a positive offset of just 0.39 gram-force reduced that to zero. The offset stole the speed needed to reach through empty space. Faster sensing alone cannot restore that motion.

## Seven tasks expose different costs

We replaced the operating sensor in a disposable copy of the calibrated Revision D mechanism. The original setup and motion laws remained in place. [Four new groups](PORT-HAND-TEST.md) of 24 fingers included one commissioning refusal in every column. The [6,720 observations of task outcomes](../../reve/evidence/port_hand-all.csv.gz) cover 45,998,392 actual C packet receptions. The 20 kHz plant retained contact, errors in assembly and the original motor model. The [electrical interrupt challenge](CHOP.md) is separate.

| Sensor version | One gf | Fragile | ±1 gf changes | Hold | Light to strong and back | Obstacle and open air | 5 Hz |
|---|---:|---:|---:|---:|---:|---:|---:|
| Historical | 95 | 92 | 64 | 94 | 79 | 95 | 93 |
| Amplified 4 kHz, local 25 µs | 95 | 92 | 63 | 94 | 79 | 95 | 94 |
| Amplified 4 kHz, remote 75 µs | 95 | 92 | 63 | 94 | 79 | 95 | 94 |
| Direct 4 kHz, remote | 95 | 94 | 65 | 93 | 64 | 88 | 94 |
| Amplified 8 kHz, remote | 95 | 93 | 64 | 94 | 79 | 95 | 93 |
| Direct 8 kHz, remote | 94 | 92 | 60 | 94 | 68 | 80 | 93 |
| Amplified 2 kHz, remote | 95 | 90 | 60 | 94 | 80 | 95 | 94 |
| Amplified 4 kHz, delayed 425 µs | 95 | 92 | 60 | 94 | 79 | 95 | 94 |
| Remote 4 kHz, +0.39 gf | 89 | 95 | 60 | 93 | 79 | 0 | 94 |
| Remote 4 kHz, −0.39 gf | 95 | 82 | 63 | 93 | 5 | 94 | 93 |

The direct 8 kHz path lost 3–5 obstacle completions in **each** 24-device group versus the original and raised seven false alarms. The amplified 8 kHz path gained one incremental success and lost one. With 4 kHz amplification, 95th-percentile absolute final bias on the one gf test was 0.082 gf. The paired change error was 1.084 gf. Holding a known force and making small steps are distinct capabilities. See [counts, tails, peak loads and group extremes](../../reve/evidence/port_hand-scores.csv). These four lots cannot establish population probabilities. Carry, slip and release need the separate [paired experiment](GRIP.md).

For the amplified 4 kHz remote case the oldest sample at processing was 479 µs. The 95th-percentile obstacle detection took 10.515 ms, including force buildup. Peak load was 0.051 N. The [electronic step timings](PORT.md) measure a different quantity. The zero-offset 2 kHz version also completed the obstacle task. Keep slower links as options for sufficiently compliant, slow approaches.

## A sign error of less than half a gram matters

The modeled +0.39 gf injection is equivalent to the [listed zero shift](https://www.phidgets.com/?prodid=223) over 10 °C. The search law asks for 20 mN. A 3.8 mN apparent load spends almost one fifth of that request before contact. We instrumented both halves of the task on a new population. The second half requires 4 mm in 250 ms through free space without an alarm. The first half must detect within 15 ms, stay below 1 N and clear after 150 ms. The controller suppresses its search alarm for the first 20 ms. That suppression is a risk.

| Positive shift, 96 fresh assemblies | Checked obstacle | Crossed free space | False alarms in air | Peak load | Median free travel |
|---|---:|---:|---:|---:|---:|
| Original response 60/s | 92 | 0 | 3 | 35.7 mN | 3.32 mm |
| Faster response 100/s | 86 | 86 | 9 | 60.8 mN | 4.33 mm |
| Original response plus a separately witnessed zero | 94 | 94 | 0 | 64.4 mN | 4.34 mm |

The last row includes two refusals and 94 complete passes. The median requested speed changed from 15.1 to 19.4 mm/s after correcting zero. More available travel also raised the peak contact load. The [procedure](SEARCH-TEST.md) fit no gain from contact. It observed a stationary finger for 150 ms and used only the last 400 measured values with the stored gain. The [draft update](../../reve/controller/zero_reference.py) requires a separate statement that the finger is still and unloaded. A real implementation must establish both conditions independently.

In [1,524 diagnostic cases](../../reve/evidence/search_contact-scores.csv), the larger ±0.78 gf errors caused all 48 zero proposals in that challenge to be refused. A +0.39 gf error **after** the check still broke 24/24 open reaches. An equivalent load present only during the zero check with a false witness fooled 24/24. They completed the task but the largest peak rose from 20.4 to 34.3 mN. A 0.05 mm gap gave 24/24 successes at the original response. Test closer initial contact and changing orientation before relying on a startup suppression window.

## Evidence and shortcuts

- The [adapter](../../reve/lab/port_hand.hpp) supplies only observed data, respects conversion delays, drops its first two outputs and times observations by the center of the filter. Precomputed weights reproduce linear interpolation of the prior 20 kHz samples. Deliveries wait until their scheduled time. Motion decisions use only information received then.
- The [regression](../../reve/tests/test_observation.py) checks the filter against direct interpolation and adjacent noise correlations to 0.000002. At 2 kHz the additional averaging changes correlation from approximately 0.394 to 0.152. Correcting this after the first run changed fragile successes from 92 to 90 and strength transitions from 77 to 80. The table uses the corrected data.
- Calibration assumed the existing fixture. Additional thermal offsets are static equivalents. No physical test verified drift, loading, voltage noise, travel or contact. A hand allowed to zero itself on an unknown object can erase the force it is supposed to notice. Preserve independent force, travel and current limits.
