# A friction-free finger needs fine current sensing, not programmable logic

**Rounding in the Arm path's current sensor is needed to make its wobble, but it is not the whole cause.** Remove the rounding and the Arm path scores 0.27 gf instead of about 1. Put the same rounding on the FPGA path and that path barely suffers: 0.28–0.47 gf. So the FPGA path tolerates coarse steps that the Arm path does not. We could not find out why.

**The Arm path has cheap fixes that need no FPGA.** One extra bit, ordinary sensor noise, or one switching pulse per update instead of three each bring it to 0.29–0.43 gf in simulation.

**No unmodified bought drive we ran reached the FPGA's 0.31 gf on this very small motor.** The best, a moteus c1, gave 0.77–1.6 gf. That 0.31 is an ideal with no sensor noise. With noise added it is 0.33–0.36 gf at a level like its converter's data sheet, and 0.53 gf at three times that. Larger sense resistors bring the same c1 to 0.32–0.51 gf at low to medium noise, but need a [revised board](SHORT.md) to survive a short.

**Friction shrinks the difference.** At 1.6 gf of joint friction the FPGA path, the Arm path and a c1 at its finest amplifier setting all score 1.3–1.4 gf. A c1 at default settings is still worse, at 1.9 gf. We found no measured friction for a finger this small.

Everything here is simulation. Nobody has measured the noise of a c1, an ODrive Micro or the Revision C boards.

## Terms

- **gf**, gram-force: the weight of one gram. All values are at a fingertip 35 mm from the joint.
- **Code**: the smallest step a sensor reading can take.
- **Sense resistor**: the small resistor a drive uses to measure motor current. A larger one gives finer readings, a smaller range and more heat.
- **Rounding**: a reading between two codes is reported as one of them.
- **Ripple**: unwanted wobble left after removing the average and the requested 50 Hz wave.
- **Pin**: project commit `b4a9646`. All project inputs come from it.

## The task

The fingertip is clamped. It presses with 4 N, and the request adds a ±2.04 gf wave at 50 Hz. The score is RMS error. Gear friction is set to zero. The motor has 0.35 Ω, 0.02 N·m per peak phase ampere and 10:1 gearing.

By hand, 1 gf needs **1.716 mA** of torque-producing current. One code of the Arm path's sensor is **4.883 mA, or 2.85 gf**. The Arm path must therefore make changes smaller than one step of its own sensor. An output that never moves scores 1.44 gf.

## What we know about the gap

We rebuilt the Arm path to run directly on a PC. It reproduced the recorded 1.00315731 gf. The project's saved FPGA simulation reproduced its recorded trace byte for byte (0.312 gf). Then we changed one thing at a time. (Our simulation, running the project's own control code.)

**One average force is not representative.** Moving the 4 N by 0.7 to 2.1 gf moves the Arm score between 0.49 and 1.43 gf. So this table uses four average forces and two directions, eight runs per row.

| Arm path | Median, gf | Range, gf |
|---|---:|---:|
| As recorded | 0.99 | 0.49–1.43 |
| **Current reading not rounded** | **0.27** | 0.27–0.29 |
| One extra bit in the reading | 0.29 | 0.27–0.33 |
| Half the current range | 0.29 | 0.27–0.33 |
| 0.5 code of random noise on each reading | 0.36 | 0.33–0.39 |
| **One pulse per update (20 kHz), not three (60 kHz)** | **0.43** | 0.37–0.55 |
| Motor angle not rounded | 0.73 | 0.48–0.84 |

At the original force only, these left the score at 0.77–1.19 gf: sampling 0.5–2.3 µs earlier or later, 14 samples instead of 7, half or double loop gain, a quiet torque sensor, no force feedback, finer pulses, and a finer solver step.

**The reverse test.** We linked the project's saved FPGA logic to a test bench that rounds its sensor input. With rounding off, it repeats the saved trace exactly.

| FPGA path's sensor input | Error, gf (two directions) |
|---|---:|
| Not rounded | 0.298 / 0.313 |
| Arm-size steps, seven readings per update | 0.282 / 0.442 |
| Same, at three other average forces | 0.31–0.46 |
| Arm-size steps, one reading per update | 0.332 / 0.471 |
| Steps twice as large | 0.426 / 0.610 |

The first version of this report expected about 1 gf here and had not run the test. **The gap is therefore an interaction between rounding and something else in the Arm path.** We tried three candidates in the Arm path: the FPGA's pulse steps, one update more delay, and a little noise after rounding. None explained it (medians 0.88–0.95 gf).

**Why noise and slower pulses help.** The simulated Arm sensor has no noise, so all seven readings in an update tend to round the same way. A little noise makes them land on neighbouring codes in the right proportion, and their average carries the missing detail. Slower pulses do the same through ripple current. By hand it is about 7 mA at 20 kHz (more than one code) against 2.4 mA at 60 kHz. The FPGA path also makes three 60 kHz pulses, so this fixes the Arm path but does not explain the difference. The cost is three times the ripple, with more motor heating and noise that we did not price.

Too much noise hurts: 1.65 codes gave 0.52–0.70 gf and 4.7 codes gave 1.3–1.6 gf. The maker's typical signal-to-noise figure for this processor's converter, 66.9 dB, works out to 0.65 code (STM32G474, DS12288 Rev 6, Table 68, p. 143; arithmetic in `studies/forcesensor/model.py`). A real board might therefore never show 1 gf. Measure before adding anything.

**The project had already found part of this.** `docs/rev-c/force/CURRENT.md` at the pin reports that half a code of variation cut the error from 0.87 to 0.36 gf. Our first round missed that note.

The last 0.27–0.31 gf is mostly the shared control law, which overshoots by about 13% and lags about 9°. It is not electronics.

### The FPGA's 0.31 gf has no sensor noise in it

The recorded FPGA run uses a perfect sensor. We added random noise at its input:

| Noise in the FPGA's measured current, RMS | FPGA path, gf | Arm path at similar noise, gf |
|---:|---:|---:|
| 0.1 mA (as recorded) | 0.30 / 0.31 | |
| 0.8 mA | 0.33 / 0.36 | |
| 2.3 mA | 0.53 / 0.54 | 0.56 (1.65 codes, 2.5 mA) |
| 6.2 mA | 1.17 / 1.14 | 1.3–1.6 (4.7 codes, 7.1 mA) |

At similar noise the two paths are close. The converter's data sheet gives 82.5 dB typical and 78 dB minimum (AMC1306M05, SBAS734D, p. 8). Across 5 mΩ that is about 0.5 to 0.9 mA (our estimate). Noise from the rest of the board is unknown.

## Can a bought drive do it?

We put real vendor control code in the same motor, clamp, force sensor and force loop. Settings were tuned on one set of simulated units, chosen on a second and scored once on 12 fresh ones. Units vary by ±10% in resistance and inductance (our estimate). A first pass used too narrow a bandwidth sweep, so we widened it and scored on new units.

Median error in gf, at three assumed noise levels:

| Drive | 0.6 code | 1.65 codes | 4.7 codes | Calibrated, 0.6 / 1.65 / 4.7 |
|---|---:|---:|---:|---:|
| moteus c1, stock parts, finest amplifier setting (10 mA/code) | 0.77 | 1.24 | 1.57 | 0.70 / 1.04 / 1.23 |
| moteus c1, stock settings (20 mA/code) | 1.15 | 1.46 | 2.20 | 1.02 / 0.95 / 2.23 |
| moteus c1, voltage mode | 3.19 | 3.19 | 3.19 | 3.01 / 3.01 / 3.01 |
| **c1 with 10 mΩ resistors (4 mA/code)** | 0.43 | 0.78 | 1.24 | 0.35 / 0.71 / 1.09 |
| **c1 with 20 mΩ resistors (2 mA/code)** | 0.35 | 0.51 | 0.90 | 0.20 / 0.42 / 0.75 |
| c1, stock, motor rewound to use 4 times the current | 0.64 | 0.98 | 1.56 | 0.71 / 0.98 / 1.59 |
| moteus n1, stock (81 mA/code) | 2.16 | 4.04 | 9.98 | 2.08 / 4.01 / 10.36 |
| moteus x1, stock (81 mA/code) | 2.04 | 4.73 | 12.83 | 1.95 / 4.87 / 13.51 |
| ODrive 0.5.6, finest range (20 mA/code) | 1.85 | 2.77 | 6.58 | 1.35 / 2.70 / 6.93 |

- **Compare with 0.33–0.36 gf, not 0.31**, unless the FPGA board turns out to be noise-free.
- The **0.6–4.7 code** range is the task's assumption. **c1 noise is unmeasured**, and 0.6 code is the kind case: the maker's plots of its larger n1 show 1.8 to 4.7. We also assumed it stays the same in codes after a resistor change.
- "Calibrated" means measuring each unit's 50 Hz size and delay once, then adjusting the request. It suits repeated motions only.
- **Several coarse rows chose 25 Hz bandwidth**, the lowest we tried. That wins by barely following the wave.
- **The maker's set-up tool stops at 1,000 Hz on a c1**, so the table does too. Writing `servo.pid_dq_hz` directly to 2,000 Hz gave 0.32 gf for the 20 mΩ row at 0.6 code (24 fresh units). It did not help at 1.65 codes or with 10 mΩ.
- **Voltage mode** (no current feedback) avoids sensor noise but suffers from pulse steps and resistance error.
- **ODrive 0.5.6** is old open firmware for a discontinued board. It says nothing about current ODrive products.

**ODrive Micro might close the gap unmodified.** Staff said its noise is 10 to 100 times below the S1's, with no data. That works out to about 0.3–3.3 mA, or 0.07–0.7 of an Arm code. Its firmware is closed and its code size unknown, so we could not run it.

**A force sensor removes the steady offset but not the wobble.** Every bought-drive result above already includes one, feeding a 2 kHz force loop with no bus delay. The model senses torque at the joint, which stands in for a pad sensor while nothing moves. On two development units it cut a stock c1's steady offset from 1.3 and 7.5 gf to under 0.1 gf. Raising its gain four or eight times made the total error worse. So the force sensor is needed, and finer current sensing is needed as well.

## Friction narrows the gap, but not for a c1 at default settings

Median error in gf with friction added at the joint. Bandwidth was chosen at each friction level on 8 units and scored on 24 fresh ones. Drives use 1.65 codes of noise.

| Added friction | FPGA, no noise | Arm, 0.5 code | Arm, 1.65 codes | c1, default | c1, finest amplifier setting | c1, 10 mΩ | c1, 20 mΩ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.0 gf | 0.31 | 0.35 | 0.56 | 1.61 | 1.27 | 0.77 | 0.50 |
| 0.3 gf | 0.56 | 0.55 | 0.60 | 1.69 | 1.35 | 0.72 | 0.58 |
| 1.6 gf | 1.40 | 1.38 | 1.37 | 1.87 | 1.31 | 1.31 | 1.34 |
| 3.0 gf | 1.44 | 1.45 | 1.45 | 1.57 | 1.53 | 1.45 | 1.45 |
| 20.9 gf | not run | stopped | stopped | 1.62 | 1.50 | 1.45 | 1.45 |

- **FPGA and Arm are equal** from 0.3 gf upward once the Arm has a little noise. FPGA noise of 0.8 mA at 1.6 gf changed nothing (1.38 / 1.42).
- **A c1 at default settings stays worse than the FPGA path**, by about 0.5 gf at 1.6 gf and 0.1 gf at 3 gf.
- **A c1 at its finest amplifier setting catches up at 1.6 gf.** That is a software setting, `csa_gain` 40. We assumed its noise in codes does not rise.
- **At 3 gf and above, scores near 1.44 mean the load hardly moves.** Nothing does the job there. Lower friction is the only useful step.
- The Arm path stops at 21 gf through its torque-balance check, which the bought-drive bench leaves out.

**Where a real finger falls is unknown.** We found no published friction for a joint this small. The nearest figures:

| Mechanism | What was measured | At this fingertip |
|---|---|---|
| Single-stage cable drive on a robot leg | Average steady torque error below 0.4%, tested at up to about 12.5 N·m. The same paper lists 0.1 N·m static torque error ([published](https://arxiv.org/abs/1806.10632)) | **Not transferable.** Scaling the percentage gives 1.6 gf. The 0.1 N·m gives 291 gf |
| Rope capstan, 6:1 | 95–96% efficient at 16–32 N·m ([published](https://www.osti.gov/biblio/1340266)) | About 21 gf if the percentage held. The machine is far larger than a finger |
| Servos driving joints through rigid links, MIDAS hand | About 0.02 N·m to start a joint moving, unpowered ([published](https://arxiv.org/abs/2607.14487)) | About 58 gf. Packaged servos, not a bare motor |

A direct drive with no transmission could have much less friction, but it still has bearing and magnetic drag. The [direct-drive hand paper](https://publications.ri.cmu.edu/resolve/2019/06/0166_FI.pdf) we read gives no figure.

## Two sensors that must agree on time

A second Revision C case subtracts the arm's own acceleration from a torque reading to find contact. A 25 µs timing change made all 64 simulated instruments report false contact above 1 N.

**The timing must stay constant. It need not be simultaneous.** The project's model already contains fixed offsets of up to 50 µs, and calibration removes them. We reran it:

| Timing | False contacts | Worst false force |
|---|---:|---:|
| As calibrated | 0 of 64 | 0.57 N |
| Changed by 10 µs | 0 of 64 | 0.94 N |
| Changed by 12.5 µs | 5 of 64 | 1.08 N |
| Changed by 25 µs | 64 of 64 | 1.72 N |
| Random jitter of ±10 µs | 0 of 64 | 0.73 N |
| Two free-running chips, newest reading used | 64 of 64 | 4.11 N |
| **Two free-running chips, each reading time-stamped to 1 µs** | **0 of 64** | **0.70 N** |

By hand, the steepest acceleration change gives 0.053 N per microsecond, so 25 µs adds at most about 1.3 N. The model added 1.15 N.

**A small processor can do this.** Three routes, all from maker documents or source code:

1. **Time-stamp both.** Record each chip's "data ready" signal with a hardware timer, then interpolate. This is the last row above. It adds one 125 µs reading of delay.
2. **Share a clock.** The ICM-42688-P accelerometer accepts an external clock, which its datasheet recommends for this purpose (Rev 1.2, p. 23). The ADS131M06 converter has a synchronisation pin (SBAS949A, pp. 19 and 46).
3. **Use a stock moteus with two analog sensors.** Its firmware starts the spare analog inputs one after another inside the same interrupt, once per control cycle (`fw/aux_adc.h:53-64`). The offset should be constant, but the maker's own comment says these readings "don't require synchronized timing", so it is not promised. We did not run this. Readings are 12-bit, and the subtraction must run on another computer or in changed firmware.

A stock moteus has no support for these two digital chips. We did not check ODrive or VESC.

## The smallest fix

| If you have | Do this | Cost |
|---|---|---|
| An Arm board like Revision C | Measure sensor noise first. If it is under about 0.3 code, try one pulse per update, or add a bit of resolution | Software or a converter change. More ripple with slower pulses |
| A bought c1 and this tiny motor | Set `csa_gain` to 40. If that is not enough, use 10 mΩ sense resistors in place of 2 mΩ, on a revised board with short-circuit protection, and set `servo.current_sense_ohm` | A setting, then a revised c1 board. 10 mΩ halves the error at medium noise but does not reach 0.31 gf |
| No parts yet | Choose a motor whose normal current fills more of the drive's range, or ask ODrive for Micro noise data | A noise measurement |
| Any finger with cable or gears | Measure friction, and reduce it before touching electronics | Mechanical work |

**Range is the catch.** Halving the Arm board's range puts its limit at exactly 5 A, this motor's limit, with no margin. The 20 mΩ c1 reads to ±3.5 A at the amplifier setting used here (20), and its firmware then limits current to about 3.3 A, below the motor's 5 A. Our runs draw about 0.7 A, so they cannot show that problem. At 10 mΩ it reads to ±7 A, with a limit of about 6.6 A. At `csa_gain` 40 all four figures halve. *Corrected on 2026-12-23:* we had given the converter's full scale, ±4.1 and ±8 A, which the drive cannot use. *Corrected on 2026-12-22:* a later study checked faults. With larger resistors and nothing else, a shorted motor lead overstresses the driver chip. Even 10 mΩ needs small protective parts and a power diode at each motor terminal ([short circuits](SHORT.md)). One research team made a similar change to a moteus n1 ([EVIDENCE-DRIVES](../EVIDENCE-DRIVES.md)).

**For Revision E:** this result supports a current range matched to the motor. It does not show that an FPGA is needed, because simple changes to the Arm path reach nearly the same score. In custom hardware's favour, its path tolerated coarse steps better, and no unmodified bought drive we ran matched it without friction.

## Rerun it

From `independent/commercial`:

```
bin/light python3 -B -m studies.smoothfinger.study isolate_a       # also isolate_b, noise, steps, drives:c1 ...
bin/light python3 -B -m studies.smoothfinger.study "partner:one pulse per update"
bin/light python3 -B -m studies.smoothfinger.study friction:c1:1.6 # also hand:c1_20mohm:0.6
bin/light python3 -B -m studies.smoothfinger.logic rerun           # needs the project's saved simulator build
bin/light python3 -B -m studies.smoothfinger.logic reverse 1 257   # also noise .05, drag 0.0010297, preload 1.4 1
bin/light python3 -B -m studies.smoothfinger.skew                  # needs the project's saved arm traces
bin/light python3 -B -m unittest tests.test_smoothfinger           # about 30 s
```

Numbers are in [results.json](../../../independent/commercial/studies/smoothfinger/results.json), [logic.json](../../../independent/commercial/studies/smoothfinger/logic.json) and [skew.json](../../../independent/commercial/studies/smoothfinger/skew.json). Some longer parts need `RTIMEOUT=300`. The FPGA rerun and the timing study use saved, git-ignored project files. We checked these against hashes held at the pin.

## What this does not show

- **Why the FPGA path tolerates rounding.** We ruled out some candidates, not all.
- No hardware. Noise is modelled as independent and random, without switching interference, amplifier delay or drift.
- One motor, one load, one frequency, and a clamped fingertip. Nothing slides, hits or lets go.
- The bought-drive rows run the makers' control code but not their processor timing or communication link. The force loop ran beside the drive with no bus delay.
- Bandwidth was tuned for each row. The Arm and FPGA paths kept their project settings. Amplifier gain and resistor appear as separate rows. Force-loop gain was explored only for the stock c1. Pulse rate and other vendor settings stayed at their defaults.
- The simulated units share one model. They are not real drives.
- The FPGA path was not run above 3 gf of friction. Its logic is the project's saved build. We checked it through its identical output trace, not file by file.
