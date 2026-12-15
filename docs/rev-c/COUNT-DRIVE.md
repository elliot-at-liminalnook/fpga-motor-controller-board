# Sample timing matters more than timer resolution for mean current

**Use the existing six-reading heavy schedule. Keep one saved remainder per phase as an option for smoother current.** The first closed-loop comparison inherited an unsuitable sample time. With ordinary rounding, changing to the intended timing and modeled sensor delay reduced the worst mean error in motion from 290.25 to 20.52 mA. The last three cases still miss the proposed target. Preserve both schedules. The effect is large enough to change the direction of a small command.

## A controller can report zero while the motor resists movement

At 12 rad/s, 8 to 1 gearing, 8.8 µH and a zero command, the [first fixture](../../revc/evidence/count-drive-grid.csv) reported approximately zero with **−289.64 mA** of torque-producing current in the simulated windings. Its last current reading came at clock 6,356 of 8,400. That puts readings far from the extrema of the switching timer. A recurring point on the ripple waveform can differ from its mean. Feedback then drives that point to zero.

The [corrected comparison](../../revc/evidence/count-drive-aligned.csv) uses clock 5,632 and a 144.69 ns first-order response, following the [earlier timing study](TRIGGER.md). On the same job, the winding current became **+4.28 mA**. Moving only the timing and retaining 150 ns for the response also removed all twelve misses for the zero command. Moving one converter clock earlier or later than the selected setting changes the error again.

| Zero request, ordinary rounding, 12 moving heavy cases | Worst mean error | Over 20 mA |
|---|---:|---:|
| Selected schedule, 144.69 ns | 20.46 mA | 1 |
| Same schedule, 150 ns | 11.67 mA | 0 |
| One converter clock early, 144.69 ns | 26.88 mA | 2 |
| One converter clock late, 144.69 ns | 62.37 mA | 4 |
| Selected schedule, half the numerical step | 20.56 mA | 1 |

One converter clock is 23.81 ns. The [48 sensitivity cases](../../revc/evidence/count-drive-sensitivity.csv) do not establish an acceptable hardware delay. The earlier [input hold tests](JOINED.md) and [shunt analysis](EXTREMA.md) include disturbances absent from this comparison.

## Keeping fractional timer counts improves short intervals

The new test executes the [integer pulse generator](../../revc/m4/fraction.c) inside the [processor current controller](PROCESSOR.md). The three modes independently round each 50 µs command, retain a fractional remainder for the next update, or also vary the middle of three pulses. A 60 kHz timer gives three switching intervals for each 20 kHz command. The [ideal voltage calculation](PULSE-CARRY.md) had 42 misses with ordinary rounding. It did not have a feedback loop to correct the mean.

| Selected schedule in motion | Cases over the mean target | Largest error in 50 ms | Any 1 ms average | Any 50 µs average |
|---|---:|---:|---:|---:|
| Finger, ordinary | 0 / 9 | 0.32 mA | 2.27 mA | 3.13 mA |
| Finger, remainder | 0 / 9 | 1.12 mA | 1.33 mA | 2.10 mA |
| Finger, varying middle | 0 / 9 | 1.53 mA | 1.65 mA | 1.80 mA |
| Heavy, ordinary | 3 / 36 | 20.52 mA | 49.01 mA | 145.55 mA |
| Heavy, remainder | 3 / 36 | 20.66 mA | 31.40 mA | 114.68 mA |
| Heavy, varying middle | 3 / 36 | 20.97 mA | 28.24 mA | 82.06 mA |

All three misses in each heavy row use 12 to 1 gearing, 8.8 µH and 24 rad/s, twice the reference speed. The controller stayed on. At ±12 rad/s the worst mean error remained below 12 mA in all three modes. All 45 stationary cases per mode met the mean criterion. Varying the middle pulse increased the worst heavy stationary mean error from 2.57 mA with a saved remainder to 11.82 mA. That extra transfer per cycle needs its own timing and pulse monitor justification.

Compare the [initial summary](../../revc/evidence/count-drive-summary.csv) with the [aligned summary](../../revc/evidence/count-drive-comparison.csv). Each mode uses 37.8 V, zero and ±5 mA finger or ±50 mA heavy, both movement directions, the higher speed and three stationary angles. The first 30 ms allow speed and current to settle. Score the final 50 ms. Apply the [mean targets](TRIALS.md) only to that interval. Sensor bias, short-window variation and the maximum inside a switching pulse are different quantities.

## Computation fits the nominal short schedule under assumptions

The [timing model](SERVICE.md) charges the executed instruction addresses for branches, memory and floating-point operations. Subtract 300 clocks and allow 13 converter clocks after the last reading. With estimated contention, the saved remainder leaves at least 819 of 8,400 clocks free on the aligned heavy trials and 265 on the finger trials. The old twelve-group maximum-current case misses by 545 clocks on H. These budgets omit actual input transfer, position capture, interrupts, simultaneous recording and the final timer write. The simulation applies every calculated command on time. It has no deadline enforcement here.

All 25 [original comparison cases](../../revc/evidence/count-drive-anchors.csv) reproduced the published mean, reported current, peak and stop frame with ordinary rounding. In all modes the core still detected single-path gain loss, inversion, missing samples, repeated frames, disabled operation and converter saturation. A common half-gain fault produced 30.06 A for a 15 A request and stayed active. An ideal 333 ns overcurrent veto at 90% of span cannot establish actual fault coverage.

Run `python3 -B -m revc.count_drive`. This replays 988,872 emulated current calls in 663 trials, including the baseline comparisons. Each call compares the complete native and Arm result and history. The [tests](../../revc/test/test_count_drive.py) check electrical alignment, pulse limits, stop persistence, rounding residue, sliding means and wrong schedules. The [record](../../revc/evidence/count-drive.json) pins the temporary source edits, inputs, tools, 3,572-byte calculation and trace hashes. Use the [tool attribution and setup](PROCESSOR.md#rebuild-the-calculation-without-a-board). No bootable image or board is involved.
