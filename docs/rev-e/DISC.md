# A faster update helped more than extra angle bits

**Start with a fast primary sensor. Keep a separately mounted motion check on axes where wrong torque is consequential.** In the last comparison a 12-bit primary and one corrected reflective reader caught 392 hazardous trajectories in time. The secondary reader costs about $10 before the disk and hardware. The [off-the-shelf capacitive option](https://www.sameskydevices.com/product/resource/amt10.pdf) achieved the same headline result. Prefer it for a first comparison where the shaft accepts it. Both have open physical tests.

The controller needs two things from the second sensor. It must tell whether the rotor actually moved when the primary reports no change. It must also detect when the primary reports movement in the wrong direction or at the wrong rate. Contact force remains a [separate measurement](FINE.md).

## Fewer bits bought a more recent view of the motor

The [AMT21 data sheet](https://www.sameskydevices.com/product/resource/amt21-v.pdf#page=1) gives the 12-bit reader a 25 µs update interval and 8,000 rpm ceiling. At 14 bits those change to 100 µs and 4,000 rpm. Both models use the same 19 µs transfer allowance. A finer stationary angle can arrive too late to describe fast motion.

We changed the primary in the running simulation and recalibrated. Current, torque and therefore the set of hazards could change. Each row ran 32 new motor assemblies through all 43 [drive histories](../../reve/lab/disagree.py) with a 60 kHz drive, 20 kHz controller, two current comparisons, one corrected reflective secondary and a two-edge travel check.

| Primary model | Hazard on uninterrupted drive | Excluded by speed | Alarm before injection on remaining hazards | Caught by first bad pulse | Shortest remaining lead |
|---|---:|---:|---:|---:|---:|
| AMT21 14 bits | 393 | 93 | 2 | 298/298 | 3 periods |
| AMT21 12 bits | 392 | 0 | 0 | 392/392 | 3 periods |
| Artificial 14 bits, 25 µs | 390 | 93 | 0 | 297/297 | 3 periods |

[Matched results](../../reve/evidence/disc_speed-options.csv) · [all cases](../../reve/evidence/disc_speed-trial.csv.gz) · [script](../../reve/lab/disc_speed.py)

A hazard here means reversed torque or excessive current following injection. We charged one extra period for the veto. Three more periods give 50 µs before the first bad pulse. This only tests withdrawal of permission. [Current decay](WITHDRAWAL.md), safe support and electrical interruption are separate requirements. The artificial reader keeps the original 14-bit speed ceiling, frame, comparison length and drive policy. Both faster profiles cleared all eight earlier premature hazard refusals on two older assemblies. The result implicates update timing. No physical update phase or averaging behavior was measured.

The 12-bit comparison had no early stops on 352 ordinary histories. It stopped on 12 displaced mounts and one aging case. It did not see 32 freezes at rest, 31 freezes at a crawl or 32 failures of the unused Hall signal. A rate comparison cannot establish a correct static angle.

## One disk can be measurably off-center and still useful

The [Broadcom AEDR-8300](https://docs.broadcom.com/doc/AV02-0088EN#page=4) counts alternating bright and dark stripes. Two outputs a quarter-cycle apart give four counted transitions per period. Model the manufacturer's recommended 11 mm radius with 204 or 408 periods around a circle. A 0.30 mm offset shifts one reader by up to 1.563° of shaft rotation. With 20 pole pairs that means **31.3 electrical degrees** of error in the rotating motor field. Two readers exactly opposite cancel the leading term. The [geometry check](../../reve/evidence/disc_stress-geometry.csv) finds 0.0213° shaft error from the offset alone. Two distinct ray calculations agree within 2 × 10⁻¹⁵ radians. Two edges arriving at nearly the same time still leave a large gap before the next edge.

[One marked turn](../../reve/controller/disc_zero.py) records the three voltages from the spinning motor and counts from the independent disk. A frequency analysis infers the order, phase sequence and average alignment. The [correction](../../reve/controller/disc_map.py) estimates one sine and one cosine term from the remaining angle discrepancy. It stores 816 unsigned 16-bit turn positions for the coarse disk, 1,632 bytes. The fixture uses the [open rotor model](../../reve/lab/openrotor.py), a 16-bit ±30 V pickup with 2 mV noise, 128 offset samples and 16,385 powered-off observations on one 5 rad/s average turn. The fit only sees measured voltages, counter values and the configured pole count. It assumes a signed datum and a counter tied to that same mark across sessions. An extra index pickup or repetition after each reset costs money and time.

| Backup in the first 2,064-history confirmation | Largest error, nominal or changed setup¹ | Eligible hazards / 591 | Premature actions on eligible-speed hazards | Late after exclusions | Shortest lead |
|---|---:|---:|---:|---:|---:|
| Indexed HEDS 500-cycle reference | 17.49° | 548 | 0 | 0 | 3 |
| Single 204, original thresholds | 37.05° | 403 | 154 | 0 | 5 |
| Paired 204, original thresholds | 5.81° | 463 | 94 | 0 | 3 |
| Single 204, corrected and 3-edge alarm | 6.24° | 556 | 1 | 0 | **0** |
| Single 408, corrected | 3.44° | 511 | 1 | 0 | 3 |
| Paired 408, original thresholds | 3.27° | 512 | 0 | 0 | 3 |
| Capacitive AMT102-V comparison | 5.99° | 557 | 0 | 0 | 3 |

¹ Electrical degrees, excluding the deliberate mount shift and all injected failures. The column called `ordinary` in the option files includes changed conditions other than the displaced mount. The group called `ordinary` in the individual traces uses only the original 11 ordinary tasks. Eligible hazards exclude the main speed limit, the independent limit and premature stops. The HEDS screen also excludes acceleration above 250,000 rad/s². We lack a corresponding acceleration bound on the alternative pickups.

[Selection protocol](DISC-TEST.md) · [selection](../../reve/evidence/disc-options.csv) · [confirmation protocol](DISC-HELD-TEST.md) · [results](../../reve/evidence/disc_held-options.csv) · [history](../../reve/evidence/disc_held-history.csv)

**The double-reader fit failed on every assembly.** It required two voltage samples in every counter bin. Near-simultaneous transitions left underpopulated bins. Keep the raw pair and the failure. The single-head variant also changes the travel threshold to the larger of 8.4375 electrical degrees or one physical counter step plus 4°. The correction alone earns no credit for the change in stop counts.

## Two edges recovered the last 50 microseconds

Two historical runs, 11113 M83 and 11114 MAD, went from zero spare periods to three when a frozen angle could be vetoed after **two** coarse transitions (about 0.88°) instead of three. The [new rule](EDGE-CHECK-TEST.md) also caught 7,036 of 8,448 moving freezes against 6,086 originally. Neither version vetoed any of the 8,960 healthy sensor histories. Cycling three legal values escaped every raw-only test. The [original FPGA logic](RAW.md) has a different counter scale. The new rule executed the existing C comparison in doubled counter units, checked against an independent observation-index calculation. No new hardware implementation is claimed.

Eight of 392 hazardous runs had already been refused on a slower primary. The remaining 361 within both speed limits had at least three periods spare. This exposed the timing question that led to the first table. It also shows why testing sensor traces alone cannot verify the way a running controller combines signals.

[Past failures](../../reve/evidence/edge_guard-earlier.csv) · [sensor cases](../../reve/evidence/edge_guard-noisy.csv.gz) · [full comparison](../../reve/evidence/edge_guard-options.csv)

## Calibrate repeatable errors and keep an independent reference

On [64 other coarse disks](../../reve/evidence/disc_stress-trials.csv.gz) with ideal primary stamps during a reverse sweep, median root mean square electrical error fell from 5.66° to 1.20°. The fit missed all 64 later 0.5° mounting shifts. Reversing the direction of the offset after setup raised maximum corrected error to 66.2°. A 0.12 rad once-per-revolution variation in magnetic phase drove seven refusals. The other 57 had a 5.07° median corrected error. A calibration can fit a field imperfection as a mounting error. Reassembly invalidates the record. Preserve [the ambiguity example](OPTICAL.md).

Swapping two voltage probes reversed the inferred order in every one of 64 coarse-disk tests while leaving the corrected angle plausible. [Comparing to a separate signed record](../../reve/controller/axis_proof.py) caught all 64 in [a fresh set](../../reve/evidence/edge_guard-direction.csv). That test assumes an independent witness of positive rotation. Copying the same wrong direction into both sources escaped all 64. A cyclic relabeling by 120° also preserves sign. The absolute comparison caught all 64 cyclic rotations on the separate sweep. A clear direction check alone grants nothing.

## The price of an encoder includes its mount

Indexed US prices checked December 22 were one to three months old. [Prices and provenance](../../reve/reference/dist.psv) reflect component prices in USD before shipping or taxes.

| Candidate | One | At 100 | Mechanical condition still required |
|---|---:|---:|---|
| [HEDS-5540 #A06](https://www.digikey.com/en/products/detail/broadcom-limited/HEDS-5540-A06/1990420) | $70.95 | $45.64 | ¼ inch shaft, alignment and independent index |
| [AMT102-V](https://www.digikey.com/en/products/detail/cui-devices/AMT102-V/102-1307-ND/827015) | $36.29 | $22.13 | At least 9 mm usable shaft, +0/−0.015 mm size tolerance for its bushing |
| [AEDR-8300-1K0](https://www.digikey.com/en/products/detail/broadcom-limited/AEDR-8300-1K0/2210564) | $9.93 | $7.66 | Disk, index, independent counter, 5 V, mount, cable, calibration |
| [AEDR-8300-1P1](https://www.digikey.com/en/products/detail/broadcom-limited/AEDR-8300-1P1/2210568) | $10.53 | $8.12 | Finer artwork, lower speed ceiling |

The single coarse pickup leaves **$26.36 at one or $14.47 at 100** for all extra items relative to the capacitive kit. Two coarse pickups leave $16.43 or $6.81. A [custom optical manufacturer](https://etching-meltec.com/encoder-discs-code-wheels/) lists 150 lines per inch and reflective film. No quote or stock 75-line wheel was established. At fixed pitch, the window-to-dark ratio permits only −8.92/+8.07 µm variation of the bright stripe in the coarse case. The 408-cycle version halves this allowance. Required mirror reflection is 60–85% against ≤10% for the dark area. A printed pattern alone cannot establish that contrast.

At 30 kHz, the centered coarse and fine limits are 8,824 and 4,412 rpm. We reduce those limits for eccentricity. We assume an acceptable gap, clock capture, tilt, edge spacing, marks and no contamination in ordinary service. The model uses uniform spreads within the typical error magnitudes, independent phase and 0.4–2 µs assumed pickup delay. Simultaneous extremes of published pulse width and phase errors [can violate the assumed edge order](../../reve/evidence/disc_stress-shapes.csv). The sheet does not establish their joint distribution. Verify actual patterns, direction and fault response.

The [capacitive device](https://www.sameskydevices.com/amt-faq) estimates rotation between updates. We modeled delayed position advanced by the last speed, 25–250 µs assumed age and 0.12–0.25° periodic mounting error. With a perfect primary during a sudden slowdown the [age sensitivity test](../../reve/evidence/disc_stress-lag.csv) had 0/96 unnecessary stops at 250 µs, 49/96 at 500 µs and 96/96 at 2 ms. These are artificial ages. Measure reversal and acceleration response, index behavior in stray fields, actual dual-shaft access and calibration reproducibility before choosing a part. Leave independent power loss and force limits intact.
