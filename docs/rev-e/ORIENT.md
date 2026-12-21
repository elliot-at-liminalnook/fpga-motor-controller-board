# Listen to a moving motor before applying torque

**Keep a passive voltage check as an option for motion-sensitive starts.** On 88 matched starts at one tenth current it removed all 14 first-motion reversals seen with encoder initialization and our new phase correction. It declined eight other starts and allowed a peak of 162% of the requested torque. A common voltage scale error and reversed channels could still fool it. Keep moving starts blocked without independent verification.

## A fixed current test has very different consequences

A motor turning with open terminals generates voltage. With no conductive path a current sensor sees zero at every speed. [Texas Instruments' SDK guide](https://software-dl.ti.com/mcu-sdk/esd/AM13E2X-SDK/26_01_00_03/exports/docs/docs/am13e230x/user_guide/chapters/solutions/am13e230x/motor_control/control_start_sequence.html) describes initial speed detection using the current observer. The description alone does not establish the conduction path or exposure. [Renesas R01AN8230EJ0110 Rev. 1.10 §7.10](https://www.renesas.com/en/document/apn/sensorless-vector-control-pm-motor-equipped-flying-start-mckmcb-ra-familyrx-family#page=58) explicitly samples winding current when the motor terminals are connected together for two short intervals.

The [exposure calculation](../../reve/evidence/pickup_fit-short.csv) solves the rotating two-axis circuit with an exact matrix exponential. Assume zero initial current, steady prescribed speed, a sinusoidal field, the catalog resistance plus 5 mΩ and nominal inductance. Values are the magnitude of the current vector at the end of a single interval, an envelope over rotor angle. They exclude rebound, pulse release, harmonics and magnetic saturation. These durations illustrate sensitivity. They do not reproduce a vendor's pulse program.

| Machine | Speed rad/s | 1 µs | 10 µs | 100 µs | Exercise ceiling |
|---|---:|---:|---:|---:|---:|
| M83 | 144 | 0.804 A | 7.93 A | 69.53 A | 60 A |
| D50 | 475 | 0.613 A | 6.05 A | 53.40 A | 60 A |
| MAD | 135 | 0.323 A | 3.21 A | 32.18 A | 35 A |
| BW | 11 | 0.004 A | 0.041 A | 0.401 A | 10 A |

## Use three terminal differences independently of current

The [setup model](../../reve/controller/handoff.py) takes six simultaneous voltage triplets at 20 kHz, closed by the previous observation epoch. Fit position, speed and constant acceleration through the [calibrated field](COAST.md). Compare against the encoder. Reject inadequate signal, clipping, poor agreement and uncertain motion. The [C path](../../reve/controller/orient.h) checks alignment time, angle and rate and uses the estimate for the first three pulses of the 20 kHz control loop. It still requires the external permit and every normal encoder frame. The host fit has no demonstrated real-time execution budget. Real use would need a continuously updated alignment result with the last sample and decision available within 50 µs. A stale decision fails the epoch check.

Assume actual absence of winding current, external support, a benign floating common voltage, separate direction checks and no diode conduction. We have not established these conditions on a drive. A floating terminal network needs protection from the powered state. The 16-bit model has a ±30 V line range, 2 mV noise, 5 mV residual offset bound, 0.2% gain and 2 µs timing uncertainty. The 12-bit case has ±60 V, 18 mV noise, 40 mV offset, 0.3% gain and 4 µs uncertainty. These are design hypotheses. Even the 12-bit study assumes three simultaneous differential inputs.

[Rules](ORIENT-TEST.md) · [Selection](../../reve/evidence/pickup_fit-options.csv). Six samples and an acceleration estimate gave both channels the most correct proposals without an incorrect admission in selection. None of the 24-sample methods handled every changing speed. In 480 fresh nominal moving trials with randomized initial angle and motion phase, 444 of 444 admitted 16-bit fits were within 3° electrical and 80 mV speed-equivalent error. It refused 27 other accurate fits and nine without enough evidence. With 12 bits it passed 397 correct and two incorrect, refused four correct and left 77 without a fit. These are first-epoch accuracy tests. Neither predicts peak torque.

## Correct angle as well as speed

With the drive active, generated voltage should point along the estimated magnetic pattern. A voltage perpendicular to it supplies a second angle clue. Update the [16-tap predictor](FORECAST.md) with a phase correction proportional to the product of parallel and perpendicular voltage, divided by squared parallel voltage plus 2.5² V². The added term limits sensitivity near zero speed. Bound the correction to 0.025 radians per tick and total departure from the encoder to 0.20 electrical radians. Its high gain on moving motors can mistake wrong inductance for position.

[8,448 selection trials](../../reve/evidence/direction-modes.csv) · [New comparisons](../../reve/evidence/direction_check-comparisons.csv). Keep ordinary encoder initialization in both columns here to isolate the ongoing correction. Errors use 50 µs interval mean electromagnetic torque. The [same thresholds](FIELD-TEST.md) apply after 20 ms. No challenge method exceeded the exercise current ceiling.

| New condition | Earlier predictor | Also correct angle | Median error before → after |
|---|---:|---:|---:|
| Nominal | 409/576 | 465/576 | 0.58% → 0.39% |
| One tenth current while moving | 23/96 | 33/96 | 6.17% → 3.04% |
| 52% inductance | 42/96 | 26/96 | 2.03% → 4.39% |
| 60 ns switching gap, immediate clamp assumption | 34/96 | 49/96 | 2.86% → 1.50% |
| Winding resistance +32% | 33/96 | 49/96 | 2.53% → 1.39% |
| Light, hot, −18% inductance, gap, skew and gain errors | 21/96 | 18/96 | 13.83% → 6.36% |

The last row has 12 versus zero reversals after settling. Fewer reversals still leave 78 misses. Test the actual terminal area, parameter change and nonlinear switching.

## Keep rejected cases and the common failures

For [matched startup tests](../../reve/evidence/direction_check-starter.csv), count only the same initial positions in each comparison and report withheld starts separately. The 12-bit test accepted 82/96 light-load starts and cut reversals from 12 to one. The 16-bit path cut them from 14 to zero in the admitted 88, but only 30/96 both met the torque test and avoided any reversal or peak above 115% in the first 2 ms. The mixed-disturbance result with 16 bits was 17/96 on this stricter combined screen.

The [injected errors](../../reve/evidence/direction_check-issues.csv) use 96 records per case. A frozen encoder was refused throughout. Reversing all line voltages let three 16-bit records through with wrong direction. Reducing all three gains by 8% produced 63 inaccurate admissions. Reversing every voltage together with a half electrical turn change to the reported encoder axis gave 88 inaccurate admissions, exactly as many as the intact comparison accepted. Their agreement has no physical meaning without a separately established polarity. These injection counts assess alignment, with no pulses issued from the deliberately corrupted records.

[All pulse comparisons](../../reve/evidence/direction_check-trials.csv.gz) · [Setup records](../../reve/evidence/direction_check-starts.csv.gz) · [Fault records](../../reve/evidence/direction_check-faults.csv.gz) · [Sources](../../reve/reference/capture.tsv) · [Reproduction](../../reve/README.md)
