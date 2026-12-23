# What other people measured on bought motor drives

**Finding.** Published readings from a real moteus n1 show 1.8 to 4.7 converter codes of current noise. Our simulation called 0.6 code "quiet". At the measured noise, the 5 mA step test on an n1 passes in only **1 of 24** simulated runs, not 6 of 6. Those are six simulated motors, each run at two noise levels and two base currents: 1 of 12 at the usual noise, 0 of 12 at the higher noise seen at zero current. (That is at the amplifier gain of 20 used in the maker's test. At gain 40 it passes 0 to 6 of 6, depending on the case: [Controllers](CONTROLLERS.md).) A 20 mA step still passes on 6 of 6 simulated motors with an n1 and 5 of 6 with an x1. So a stock n1 or x1 suits an arm joint, but not Revision E's finest current steps.

This is a mismatch between a coarse current sensor and a small motor. It does not by itself call for custom hardware, because bought drives with a finer sensor range exist. We found no published noise figure in a usable form for the moteus c1, the obvious candidate.

We found **no published test that matches Revision E's finger or arm tasks with a bought drive**. The two closest are listed below.

We measured nothing. Sources were read on 2026-12-21. A code like [n1-noise] points to the source table at the end.

## How far to trust each source

| Mark | Meaning | Count |
|---|---|---:|
| **MV** | Measured by the vendor, with the method described | 11 |
| **VS** | Vendor statement with no data shown | 3 |
| **MI** | Measured by an independent group | 14 |
| **AN** | Anecdote: a user's report that nobody checked | 14 |

Most rows cover one board or one motor. They show that something can happen, not how often.

## Current noise in moteus n1 and x1

A drive measures current as whole-number *codes*. On n1 and x1, one code is 80.6 mA. *RMS* is the typical size of the noise.

| Board | Noise per phase | Kind |
|---|---|---|
| n1, usual | 1.9 to 2.2 codes (0.15 to 0.17 A RMS) | MV, read by us from a plot [n1-noise] |
| n1, one channel at zero motor current | 4.2 to 4.7 codes (0.34 to 0.38 A RMS) | same |
| x1 | 0.36 A RMS, or 4.5 codes | MV, no raw data [x1-noise] |
| Our earlier "quiet" case | 0.6 code | our guess, now shown too low for n1 |

- Our earlier report said the 0.36 A remark named no board. Another vendor file does: `fw/test/simulation_test.cc:1312-1313` says the noise model came from an **x1** bench rig.
- We read the plot to about ±0.15 code. It shows one n1 with June 2023 firmware.
- About 2% of boards failed the vendor's noise test before that firmware [n1-yield].

### The 5 mA result, repeated with measured noise

The vendor's control code ran; the motor, bridge and noise are our simulation. A trial is 30 pairs of steps. It passes if the average change is within 20% and at least 29 of 30 go the right way.

| Board and noise | 5 mA | 10 mA | 20 mA |
|---|---|---|---|
| n1, 0.6 code (earlier guess) | 6 of 6 | not run | not run |
| n1, 2.06 codes (usual) | **1 of 12** | not run | not run |
| n1, 2.93 codes (at zero current) | **0 of 12** | 2 of 6 | 6 of 6 |
| x1, 4.5 codes | **0 of 6** | not run | 5 of 6 |

The 5 mA steps are present on average, but noise hides many single steps. Averaging each reading for longer would help, at the cost of speed. We did not test that.

**Slow wander.** For noise between 10 and 100 Hz, a hand estimate gives 13 to 18 mA RMS on n1. The heavy-joint limit is 10 mA and the small-motor limit is 1 mA.

**Main weakness.** These runs and the estimate assume equal noise at every frequency. The vendor's plot shows distinct tones instead, and cannot resolve 10 to 100 Hz. The true slow wander could be lower or higher. A few seconds of raw converter data at zero current would settle it.

### Two n1 problems missing from our simulation

- **Skipped readings near zero.** On some boards the current amplifier jumped over a region around zero. The vendor fixed this on 2026-11-19 [amp-skip]. Our pinned source has the fix, but boards with older firmware may not.
- **Gate-drive damage.** A wrong table made transistor damage more likely, mostly at 36 V and up. The vendor says it likely damaged many boards, largely where the motor wires were poorly soldered [gate]. **Before using an n1, update it with `moteus_tool` to firmware 1.1 or newer.** The tool also corrects the saved setting and sets the n1 to 20 kHz.

## Noise in other drives

| Drive | Reported noise | Kind |
|---|---|---|
| ODrive S1 | About 33 mA RMS (stated as 100 mA at three sigma) | VS [s1-noise] |
| ODrive Micro | 10 to 100 times less than S1 or Pro | VS [s1-noise] |
| ODrive v3 | 50 to 100 mA RMS | VS [v3-noise] |
| ODrive v3.6, one axis | 1.7 A peak-to-peak at zero command | AN, current probe [m0] |
| SimpleFOC on an ST board | "Very noisy", but right on average | AN [sf-noise] |

**ODrive S1 with the M8325s, Revision E's own motor.** An owner reported constant buzzing at zero torque. ODrive staff blamed current-sensor noise and promised a software update. A second owner called the noise a dealbreaker [m8325]. This pair should be tested before anyone assumes it is smooth.

One research team replaced the n1's current-sensing resistors with ones 20 times larger to sense small torques [shunt]. That is a modification, not a stock result.

## The closest finger and arm results

**Finger, SimpleFOC hand** [sf-hand]. The authors asked for a fingertip stiffness of 1.00 and measured 1.02 on a scale, up to 8.2 N, with no force sensor in the hand. They give no noise, drift or repeatability, so it does not show gram-level control.

**Arm, moteus n1 wrist** [wrist]. A 13:1 wrist held 3.75 N·m, with about 10 Hz torque bandwidth calculated from its rise time.
- One actuator's torque reading missed known loads by at most 0.044 N·m.
- Pushing the wrist by hand took 0.33 N·m, 7.5 times more. Friction was the larger limit, not the drive.

**Small arm, Dynamixel XL330** [xl330]. It needed 1.4 N to start moving. Average errors were 0.6 to 6.8% when pressing 100 to 200 g on a scale.

## Torque accuracy

Asking for the right current does not guarantee the right torque.

| Setup | Result | Kind |
|---|---|---|
| moteus automatic calibration | Motor constant wrong by 7% on average, 40% at worst | MV [cal] |
| CubeMars AK motors, MAB drives | Torque per amp below the maker's figures | MI [ak-md80] |
| AK80-9, Dephy drive | 95% of errors under 0.39 N·m | MI [ak-dephy] |
| Copley drive | 0.099 N·m/A against 0.115 stated, but very linear | MI [copley] |
| Low-cost ST board | Within 0.5 N·m over 20 N·m | MI [bhl] |
| DJI C610 | Within 1% turning, up to 28% wrong at standstill | MI [pupper] |
| mjbots qdd100 | Torque per amp falls at high current | MV [qdd] |
| ODrive S1, Hall sensors | 18.3 N·m where 29.7 was asked; fixed with a better angle sensor | AN [hall] |
| ODrive, cheap motor | Low torque because the seller's figure was wrong | AN [kv] |
| VESC boards | Reported current far from an ammeter | AN [vesc-iq] |

**Friction.** Damiao motors showed 0.07 to 0.40 N·m of dry friction on an independent test stand [damiao]. Its authors compared reported and measured torque too, but did not print the result.

**Ripple.** An early moteus varied by 0.035 N·m peak-to-peak, about the same with power off [ripple]. That points to the motor, not the drive.

**What this means.** Calibrate each joint against a load cell. A custom board would need the same step.

## Speed, dead time and heat

- **Current-loop speed.** The only independent moteus figure is 102 Hz, on an older r4.5 with settings chosen by its authors [open-actuator]. Our 1 to 2 kHz figures have no outside check.
- **Torque at the output.** A CubeMars drive reached 34 Hz through a gearbox [cqdd]. Gears and structure limit this too.
- **Command rate.** One moteus reached about 800 Hz by USB and 2,200 Hz by Raspberry Pi adapter [rate].
- **Dead time** is the short gap when both switches are off. A vendor plot shows almost no current below 2.2% duty [dead]. This supports the flat spot in our simulation.
- **Continuous current, bare board then best cooling:** c1 5 and 15 A, n1 9 and 26 A, x1 25 and 62 A, in peak-phase amps [ratings].
- **Hot actuator.** A qdd100 held 10 N·m for 30 s and 2.5 N·m without limit [qddheat]. A Stanford Doggo leg drive held 1.51 N·m of a 4.8 N·m peak [doggo].
- **Endurance.** Two 3D-printed moteus actuators ran 57 hours without failure [open-life].

## Failures in the field

These are reports, not failure rates. Except where noted, nobody independent confirmed the cause.

| What happened | Drive |
|---|---|
| **Runaway:** full speed after a restart | ODrive v3.2 [spin] |
| **Runaway:** stuck near 85% duty, ignoring commands | Flipsky VESC [vesc-stuck] |
| **Runaway risk:** last command stays on when the link dies; a second user confirms | Spintend Ubox, a VESC variant [vesc-timeout] |
| Board died while the motor was turned by hand | ODrive v3, modified firmware [regen] |
| Several gate drivers died; pushing the unpowered rover is suspected | ODrive v3.6 [hub] |
| Board burned while holding a load | Flipsky 75100 [vesc-burn] |
| False overvoltage trips | STR500, a VESC variant [vesc-ov] |
| Motor burned, cause unknown | Tinymovr R5.2 [tiny] |

These cases support an independent power cut-off and a link-loss test on every joint. Neither needs a custom motor controller.

We opened no first-hand report of a drive catching fire. Forum search results listed ODrive v3 smoke reports, but we read only their titles.

## Verdict on our simulated claims

**Now supported by measurement**

| Our claim | Support |
|---|---|
| x1 noise of 4.5 codes | The vendor's own bench figure, now tied to x1 |
| Flat spot near zero without dead-time correction | Vendor current plot |
| Torque per amp falls at high current | Vendor scale test |
| Friction, not the drive, limits arm feel | n1 wrist, one design |
| Runaway and link-loss faults are real on some VESC variants and old ODrives | User reports only, so weak support |

**Contradicted**

| Our claim | What the evidence says |
|---|---|
| n1 noise could be 0.6 code | One real n1 showed 1.8 to 4.7 |
| n1 resolves 5 mA steps, 6 of 6 | 1 of 24 runs on six simulated motors at measured noise |
| 4.5 codes applies equally to n1 | Too harsh for two of three channels, about right for the third |
| Motor-constant error is typically 1% (`bench/bm.py`, one standard deviation) | 7% average and 40% worst with moteus's automatic calibration |

**No outside measurement found**

- 1 to 2 kHz current loops on c1, n1, x1, VESC or ODrive, checked with a separate probe. The 102 Hz result does not test our figures, because board and settings differ.
- Any 5 or 50 mA step on a real drive. The 50 mA passes remain simulation only.
- Command-to-voltage delay of 153 to 632 µs.
- Behaviour with a frozen angle sensor, and the size of a bus-voltage spike, on moteus.
- c1 noise. Its good 5 mA result is still a guess.
- Our VESC and SimpleFOC noise, tuning and fault figures.

## What to do next

1. **Record raw current codes at zero current** on a c1 and an n1, if the owner chooses to test hardware. This is the most useful missing number.
2. **Do not count on 5 mA steps from n1 or x1.** Use about 20 mA as the simulated floor for n1, and somewhat more for x1, which passed on 5 of 6 motors at 20 mA.
3. **For fine finger work, look first at bought drives with finer current sensing,** such as moteus c1 (20 mA per code, against 80.6 on n1) or ODrive Micro. Both still need a noise measurement.

## What this study does not cover

- We found no independent torque or noise test for Robstride, Unitree motors, Novanta, Elmo or Tinymovr. Several papers use Elmo or Unitree hardware but do not test the drive itself.
- No stock CubeMars drive was tested for noise. Two of the three CubeMars studies replaced the original drive.
- One dynamometer thesis returned "403 Forbidden" and was not retried.
- Discord, videos and pages needing a login were not searched. A missing report does not mean a missing problem.
- The recordings in the vendor's repository hold angle-sensor data only, no current.
- Licences are listed as shown. "None stated" means we found none, so do not republish that material.

## Reproduce

Run from `independent/commercial`:

```
bin/light python3 -I external/drives/fetch.py --check    # check saved sources
bin/light python3 -I external/drives/digitize.py         # noise.json
bin/light python3 external/drives/replay.py n1 2.06 0 .005 6   # one row of replay.json
bin/light python3 -I external/drives/mklib.py            # library.json
bin/light python3 external/drives/test_drives.py
```

The 0.6-code n1 row comes from `adapters/moteus/README.md`. We repeated one of its six trials and got the same answer. Vendor code is moteus commit `dfd74db`. This study used no Revision E source file directly; its limits come from the study's own bench notes.

## Sources

| Code | Kind | Drive and conditions | Who, when | Licence |
|---|---|---|---|---|
| [n1-noise] | MV | moteus n1, r4.11: converter log at 30 kHz, one board each, firmware of June 2023 | [J. Pieper (mjbots), 2023-07-24](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/) | CC BY-NC-SA 1.0 (blog footer) |
| [n1-yield] | VS | moteus: production test, no data shown | [J. Pieper (mjbots), 2023-07-24](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/) | CC BY-NC-SA 1.0 (blog footer) |
| [x1-noise] | MV | moteus x1: bench rig named as x1, 18 V, mj5208, gain 20, sample time 1.5 us or more; raw data not published | [J. Pieper (mjbots), 2026-05-07](https://github.com/mjbots/moteus/commit/7174925) | Apache-2.0 (repository) |
| [amp-skip] | MV | moteus r4.8+, n1, x1, r5: fixed after release 1.2.0; amount not stated | [J. Pieper (mjbots), 2026-11-19](https://github.com/mjbots/moteus/commit/3881a71) | Apache-2.0 (repository) |
| [gate] | MV | moteus n1: mostly 36 V and up with poor solder on phase wires; found by audit and issue 114 | [J. Pieper (mjbots), 2026-08-20](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) | CC BY-NC-SA 1.0 (blog footer) |
| [dead] | MV | moteus prototype: mj5208, plotted raw data | [J. Pieper (mjbots), 2025-04-03](https://blog.mjbots.com/2025/04/03/rethinking-dead-time-compensation-in-moteus/) | CC BY-NC-SA 1.0 (blog footer) |
| [ripple] | MV | moteus r4 family: torque transducer, 0.01 Hz, 0 to 0.2 N m | [J. Pieper (mjbots), 2020-08-26](https://blog.mjbots.com/2020/08/26/measuring-torque-ripple/) | CC BY-NC-SA 1.0 (blog footer) |
| [cal] | MV | moteus r4.11, n1, c1: 5 motors, 4 repeats, lab supply, LCR meter and scope as truth | [J. Pieper (mjbots), 2025-04-24](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/) | CC BY-NC-SA 1.0 (blog footer) |
| [qdd] | MV | mjbots qdd100: 1 m arm and scale | [J. Pieper (mjbots), 2020-03-25](https://blog.mjbots.com/2020/03/25/ground-truth-torque-testing-for-qdd100/) | CC BY-NC-SA 1.0 (blog footer) |
| [qddheat] | MV | mjbots qdd100: bench | [J. Pieper (mjbots), 2020-08-07](https://blog.mjbots.com/2020/08/07/up-rating-the-qdd100-beta-thermal-bounds/) | CC BY-NC-SA 1.0 (blog footer) |
| [ratings] | MV | moteus c1, n1, x1: dynamometer | [J. Pieper (mjbots), 2025-09-11](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/) | CC BY-NC-SA 1.0 (blog footer) |
| [rate] | MV | moteus: timed round trips | [J. Pieper (mjbots), 2024-05-16](https://blog.mjbots.com/2024/05/16/optimizing-moteus-command-rate/) | CC BY-NC-SA 1.0 (blog footer) |
| [open-actuator] | MI | moteus r4.5: drive's own current reading at 2.7 kHz; 50 steps of 1 to 6 A; current loop hand-tuned by the authors | [Urs, Adu, Rouse, Moore, 2022-02-24](https://arxiv.org/pdf/2202.12395) | CC BY 4.0 |
| [open-life] | MI | moteus r4.5: 3D-printed gears | [Urs, Adu, Rouse, Moore, 2022-02-24](https://arxiv.org/pdf/2202.12395) | CC BY 4.0 |
| [wrist] | MI | moteus n1: 13:1 robot wrist, 16 V, force sensor at 70 mm, known masses | [Peticco, Ulloa and others, 2025-07-01](https://arxiv.org/pdf/2507.01008) | arXiv non-exclusive (no reuse right) |
| [shunt] | MI | moteus n1: tensegrity robot | [Mi, Tong, Ma, Huang, 2024](https://arxiv.org/pdf/2409.05751) | not checked |
| [s1-noise] | VS | ODrive S1: staff engineer on forum, no data | [solomondg (ODrive staff), 2025-08-27](https://discourse.odriverobotics.com/t/torque-control-performance-tuning/13354.json) | none stated |
| [v3-noise] | VS | ODrive v3: maker on forum, no data | [madcowswe (ODrive creator), 2018-10-05](https://discourse.odriverobotics.com/t/low-current-mode/1227.json) | none stated |
| [m8325] | AN | ODrive S1 + M8325s: Revision E's own motor | [two users and staff, 2026-02-03](https://discourse.odriverobotics.com/t/buzzing-whenever-motor-is-enabled-odrive-s1-m8325s-motor-kit/13934.json) | none stated |
| [hall] | AN | ODrive S1: 27:1, torque sensor at output, Hall sensors at first | [Ashiq112, 2025-10-02](https://discourse.odriverobotics.com/t/odrive-s1-torque-control-performace-shows-asymmetreic-behaviour-error-code-8-missing-encoder-estimate-error/13539.json) | none stated |
| [kv] | AN | ODrive: load cell and fish scale | [Cython, 2022-07-11](https://discourse.odriverobotics.com/t/low-torque-than-expected/9362.json) | none stated |
| [regen] | AN | ODrive v3: 48 V supply, 2 ohm brake resistor, modified firmware | [jbombastor, 2022-01-21](https://discourse.odriverobotics.com/t/diagnosis-puzzle-odrive-dead-due-to-regen-current/8564.json) | none stated |
| [hub] | AN | ODrive v3.6: rover pushed while unpowered is suspected | [vgeorgiev, 2025-06-06](https://discourse.odriverobotics.com/t/can-the-odrive-56v-burn-out-if-it-is-unpowered-but-the-motor-is-moved/13093.json) | none stated |
| [spin] | AN | ODrive v3.2: flywheel, 8192-count encoder | [Capo01, 2018-09-01](https://api.github.com/repos/odriverobotics/ODrive/issues/232/comments?per_page=100) | none stated |
| [m0] | AN | ODrive v3.6: isolated current probe; staff first suspects an over-tuned loop | [EMHacker-alt, 2020-08-03](https://api.github.com/repos/odriverobotics/ODrive/issues/444/comments?per_page=100) | none stated |
| [doggo] | MI | ODrive v3: Stanford Doggo leg drive, lever and scale, motor at 125 C | [arXiv 1905.04254 authors, 2019](https://arxiv.org/pdf/1905.04254) | not checked |
| [vesc-stuck] | AN | Flipsky VESC 6.6: firmware 5.2, MN5208 | [thomaseliot, 2021-10-23](https://api.github.com/repos/vedderb/bldc/issues/366/comments?per_page=100) | none stated |
| [vesc-timeout] | AN | Spintend Ubox: firmware 6.05 and 7.00, tested by the reporter | [Healthy-Systems, SmartMobilityConnected, 2026-11-02](https://api.github.com/repos/vedderb/bldc/issues/974/comments?per_page=100) | none stated |
| [vesc-iq] | AN | VESC 4.10 and 6 boards: no-load speed sweep, low-inductance motors | [flytrex-vadim, 2022-08-29](https://api.github.com/repos/vedderb/bldc/issues/519/comments?per_page=100) | none stated |
| [vesc-burn] | AN | Flipsky 75100: handbrake mode | [NikitaLipovich, 2025-06-08](https://api.github.com/repos/vedderb/bldc/issues/829/comments?per_page=100) | none stated |
| [vesc-ov] | AN | STR500: source analysis and own board | [ddosoff, 2026-11-04](https://api.github.com/repos/vedderb/bldc/issues/976/comments?per_page=100) | none stated |
| [sf-hand] | MI | SimpleFOC on ESP32 + DRV8302: two-finger hand on a digital scale; no noise or repeatability figure | [Best, Fakhari, 2023-08-21](https://arxiv.org/pdf/2308.10409) | arXiv non-exclusive (no reuse right) |
| [sf-noise] | AN | SimpleFOC on B-G431B-ESC1: multimeter only | [Larock1234, 2022-05-14](https://community.simplefoc.com/t/concerns-and-suggestions-regarding-current-sensing-control-especially-in-b-g431b-esc1/2044.json) | none stated |
| [ak-md80] | MI | CubeMars AK10-9, AK80-9, AK60-6 with MAB MD80: dynamometer; original boards had been replaced | [Perera, Yu and others, 2024-04-07](https://arxiv.org/pdf/2404.05039) | CC BY 4.0 |
| [cqdd] | MI | CubeMars Driver Board V2.1: external torque sensor, custom cycloidal gear | [Zhu, Tanaka and others, 2024-10-22](https://arxiv.org/pdf/2410.16591) | arXiv non-exclusive (no reuse right) |
| [ak-dephy] | MI | T-Motor AK80-9 with Dephy driver: dynamometer; not the stock driver | [Nesler, Gregg and others, 2022](https://arxiv.org/pdf/2110.01562) | not checked |
| [damiao] | MI | Damiao DM-8009P, 4340P, 6006, 4310: dynamometer with in-line torque sensor; torque-scale results not printed | [Shen, Salinas and others, 2026-11-23](https://arxiv.org/pdf/2611.29868) | arXiv non-exclusive (no reuse right) |
| [xl330] | MI | Dynamixel XL330: 7-joint small arm; reference is another robot and a scale | [Kosanovic, Vaz, 2026-11-18](https://arxiv.org/pdf/2611.24554) | CC BY 4.0 |
| [pupper] | MI | DJI C610: dynamometer, 36:1, friction model fitted | [N. Kau, 2021-10-02](https://arxiv.org/pdf/2110.00736) | CC BY-NC-SA 4.0 |
| [copley] | MI | Copley Nano NES: load cell, locked rotor, 2741 samples | [Morgan, Xie and others, 2026-09-15](https://arxiv.org/pdf/2609.19194) | CC BY 4.0 |
| [bhl] | MI | B-G431B-ESC1, own firmware: two load cells, printed cycloidal gear | [Chi, Liao and others, 2025-04-24](https://arxiv.org/pdf/2504.17249) | arXiv non-exclusive (no reuse right) |
| [tiny] | AN | Tinymovr R5.2: 24 V battery, Hall sensors, very high encoder bandwidth | [norsechurros, 2024-04-06](https://api.github.com/repos/tinymovr/Tinymovr/issues/334/comments?per_page=100) | none stated |
