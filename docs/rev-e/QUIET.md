# Reject movement before the first diagnostic

**In the simulated moving-shaft cases, 42 of 96 had already exceeded the travel allowance by the time the [review](INTAKE.md) refused them.** The worst reached 0.04965 rad (2.84°) against 0.00035 rad (0.020°). That includes all twelve instances of ODrive's NEMA 34 three-phase motor. A controller that eventually identifies the mistake can still harm a mechanism before it stops.

[Protocol](QUIET-TEST.md) · [Passive check](../../reve/controller/quiet.py) · [Instrument test](../../reve/lab/quiet.py)

## Listening first buys time

The proposed host check requires a separate restraint indication, a standstill signal and isolation. It reads 101 raw encoder words and three open-circuit voltages at 4 kHz over 25 ms. Reject an estimated speed over 0.10 rad/s, span over 0.012 rad, end movement over 0.004 rad, root mean square voltage over 6 mV, peak over 15 mV or a reported delay above 0.5 ms. These are experimental thresholds for this sensor model. A positive result merely permits further review.

On [128 new examples per condition](../../reve/evidence/quiet-preceding.csv.gz), all 128 resting machines stayed eligible. All 128 moving at 12 rad/s were blocked. Reversing, freezing only the encoder, losing the voltage channel alone, or starting 180 µs before the last reading also produced 128 refusals each. The 0.20 rad/s cases all stopped in review, although the travel projection exceeded budget in only 32. At 0.05 rad/s none exceeded the projected allowance, yet 32 were refused. An 8 mV offset or 24 mV pickup also rejected every trial. The test cannot tell a faulty reading from all real motion.

**Zero protection against two shared scenarios.** All 128 examples starting 30 µs after the final reading and all 128 with both signals lost looked quiet. The travel projection uses constant speed to the end of a full diagnostic window. It estimates exposure if testing continues. The [earlier moving-shaft trial](../../reve/evidence/intake-trials.csv.gz) instead calculates actual travel during the simulated pulse sequence, including interruptions.

## Increase sensitivity before increasing excitation

At the existing 0.30 A limit, a fourfold change to conversion gain rescued all 16 new GBM5208 gimbal models, with combined worst resistance or inductance error of **0.851%**. [The original range](../../reve/evidence/quiet-gimbal.csv.gz) recovered none. All 16 at sixteenfold gain passed with up to 0.8 mA added noise ahead of amplification, dropping to 9 of 16 at 3 mA. All five ranges and noise combinations rejected an imposed 9% scale error. The original test reproduced all 24 ordinary and gain-fault records on the earlier confirmation set.

This scales the converter model. A real gain path must still meet settling, saturation recovery, offset and noise limits and preserve an independent wide-range detector. No analog design, operating authority or measured accuracy follows from this test.
