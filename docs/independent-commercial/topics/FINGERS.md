# A bought motor drive did as well as our custom one for fingers, if a small board runs the force loop and slow current noise is low

**In this simulation no custom finger drive was needed. That holds only while the c1's slow current noise stays below about 6 to 8 mA per phase, which nobody has measured.** That limit assumes a Revision E with 3 mA. A noisier one raises it. A small brushless motor on a bought moteus c1 passed 96% of our finger trials. The same motor on the project's custom drive also passed 96%. Both had a force sensor in the fingertip and a force loop answering in 0.25 ms. For the bought drive, that loop needs a helper board costing about $26.

**Without the helper, the bought drive drops to 90%** and leans on low current noise, which nobody has measured on a c1. In this study the fast loop mostly removes the worry about *fast* noise, which changes at every reading or every millisecond. It does not remove the worry about *slow* noise, which wanders over tenths of a second. There the limit of 6 to 8 mA above still applies.

**The disagreement.** Our [task study](../TASKS.md) ran moteus's own control code on a tendon finger with a force sensor. There Revision E passed 48 of 48 simulated units and moteus 35, or 41 with its finer current range. The two studies use different motors, noise and loop speeds. A later [run on identical fingers](SHOWDOWN.md) found that the drives tie, if the helper answers in 0.25 ms, its force loop is tuned with the drive's real command delays, and slow noise stays under the limit above. Above it, a quieter Revision E board would win. So **the drive choice stays open until someone measures a c1**. That run also scored a perfect current source at only 78% on harder fingers, so do not read our 96% as a success rate.

**A $27 servo is the cheap start, not an equal.** The Dynamixel XL330 passed 81%, or 77% if you leave its factory output limit alone. These are light-touch tasks. The XL330 is too weak for the project's 0.70 N·m peak finger job. For that the [servo study](MULTIAXIS.md) puts other servos first.

**These scores tune a separate controller for each task.** With one controller for all eight, the bought drive with helper scored 93% and the servo 62%.

Nothing here was measured on hardware. An independent review found errors in the first version, so every score was rerun. *Written 2026-12-22 02:10 UTC. Task limits and cable friction come from pin `b4a9646`.*

## Terms

- **gf**: the weight of one gram, 9.81 mN.
- **Dither**: a small, fast wiggle in motor effort that helps overcome sticking.
- **GL30**: a small gimbal motor, here with an 8:1 cable reduction.
- **Bought drive**: moteus c1 at its finest current setting. **Custom drive**: the project's earlier P design.
- **Helper**: a small processor board that reads the fingertip and commands the drive.
- **Loop time**: both the update period and the added delay, unless stated.

## Results

One joint presses with a 35 mm finger. Limits are the project's own. Figures are percent of 128 new simulated units.

| Option | Touch 1 gf | Fragile | One gram | Hold | Squeeze | Slip | Bump | Track 5 Hz | **Mean** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XL330, no fingertip sensor | 6 | 9 | 0 | 9 | 0 | 0 | 0 | 0 | **3** |
| XL330 + sensor | 70 | 93 | 30 | 100 | 63 | 95 | 77 | 84 | **76** |
| XL330 + sensor + dither | 60 | 96 | 84 | 100 | 44 | 96 | 79 | 86 | **81** |
| Feetech STS3215 + sensor + dither | 20 | 43 | 89 | 100 | 0 | 48 | 77 | 9 | **48** |
| XM430-W350 + sensor + dither | 9 | 8 | 96 | 98 | 0 | 52 | 73 | 2 | **42** |
| GL30, bought, no sensor | 4 | 12 | 0 | 19 | 0 | 0 | 3 | 3 | **5** |
| GL30, custom, no sensor | 4 | 33 | 0 | 30 | 0 | 0 | 43 | 20 | **16** |
| GL30, bought + sensor, 1 ms | 93 | 99 | 94 | 99 | 57 | 96 | 81 | 99 | **90** |
| GL30, custom + sensor, 1 ms | 93 | 100 | 99 | 100 | 57 | 97 | 77 | 100 | **90** |
| **GL30, bought + sensor + helper, 0.25 ms** | 98 | 100 | 100 | 100 | 96 | 97 | 75 | 100 | **96** |
| GL30, custom + sensor, 0.25 ms | 98 | 100 | 100 | 100 | 96 | 97 | 76 | 100 | **96** |

Servos run at 2 ms. The last four rows could use dither; it did not help them.

Differences in points. Intervals are 95% and include the luck of the settings search where we searched four times:

| Comparison | Gain | Interval |
|---|---:|---:|
| Custom over bought, both at 0.25 ms | +0.2 | −1.3 to +1.6 |
| Custom over bought, both at 1 ms | +0.6 | −2.2 to +3.4 |
| 0.25 ms over 1 ms, bought drive | +6.0 | +3.7 to +8.7 |
| Custom at 0.25 ms over bought at 1 ms | +6.2 | +4.0 to +8.8 |
| Bought at 1 ms over XL330 | +9.2 | +6.4 to +12.0 |
| Bought with helper over XL330 | +15.2 | +12.5 to +18.0 |

- **The fingertip sensor matters most.** Without it no option passed more than 16%. There the custom drive's lower assumed noise is worth 11 points, but it still fails most tasks.
- **A fast loop is what custom hardware could offer, and a bought drive can have it too.** Almost all the gain is in Squeeze, 57% to 96%. Running the custom loop at 0.1 ms gained nothing more.
- **Bump** fails mainly on the softest object, which pushes back too little in 15 ms.

## The bought drive's noise is the open question

These are errors in the real current, held for 1 ms. The c1 also rounds to 10 mA.

| Assumed current noise | Bought, 1 ms | Bought + helper, 0.25 ms |
|---:|---:|---:|
| 6 mA | 90% | 96% |
| 16.5 mA | 83% | 97% |
| 47 mA | 37% | 92% |

Noise that changes at every 30 kHz sample counts 5.5 times less. By that sum, 6 mA stands for about 3.3 converter codes. The maker's plot of one n1 shows 1.8 to 4.7 codes across its three channels. For the x1 the maker only states 0.36 A, about 4.5 codes, with no raw data. For the c1 there is no figure at all. Slow noise does not shrink this way, and **this table does not test it**. A row such as 16.5 mA does not mean that a c1 may have that much slow noise.

## The servo has an output limit we first missed

The XL330's **PWM Slope** setting limits how fast its output voltage may change. At the factory value of 140, going from 0 to 5 V takes 18 ms. At the highest value, 255, it takes 10 ms ([maker's page](https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/), section PWM Slope).

- **Raise register 62 to 255.** That gains 3.8 points (1.2 to 6.2).
- **Dither still helps, by 4 points** (1.7 to 6.6), after we let it run slower. One gram rises from 30% to 84%, not the 99% we first claimed.
- **Use PWM mode, not current mode**, for light touch. Current is measured at the power input. By our sum the first 1 mA step already makes about 0.44 N at the fingertip. One PWM step is about 0.02 N.

| XL330 timing | Mean |
|---|---:|
| 1 ms period and delay | 83% |
| 2 ms period and delay | 81% |
| 2 ms period, 10.2 ms delay | 59% |
| 10 ms period and delay | 37% |

The step from 2 to 1 ms is not resolved. The 10.2 ms row matters because BAM, a public servo-modelling project, fitted that delay to its own XL330 rig. It costs 21 points, mainly in Squeeze, Slip and Track. Their recorder never sets PWM Slope, and their model leaves it out. So some of that delay may be the slope, counted twice here.

The cable is fast enough. Reading and commanding 16 servos takes about 0.57 ms at 4 Mbps, before servo reply time, USB and software.

## Why stronger servos did worse

| Joint | Effort change hidden by friction, at 0.1 N | Moving mass felt at the tip |
|---|---:|---:|
| XL330 | ±0.49 N | 1.3 kg |
| STS3215, 12 V | ±5.0 N | 19 kg |
| XM430-W350 | ±3.4 N | 17 kg |
| GL30, 8:1 cable | ±0.08 N | 0.13 kg |

High gearing hides light forces and hits hard. We found no output limit in the Feetech or XM430 documents we read, so none was applied. That can only flatter them.

## Cost

Parts for one joint with its own two-direction fingertip sensor:

| Option | Likely | Range | Mean | Points per $100 |
|---|---:|---:|---:|---:|
| XL330 + helper | $255 | $117–409 | 81% | 32 |
| GL30 + bought drive, 1 ms | $356 | $197–521 | 90% | 25 |
| **GL30 + bought drive + helper** | $382 | $210–591 | 96% | 25 |
| STS3215 + helper | $248 | $107–416 | 48% | 19 |
| GL30 + custom drive, 0.25 ms | $517 | $318–784 | 96% | 19 |
| XM430 + helper | $538 | $320–692 | 42% | 8 |

The sensor is $194 of each: two $82–100 button sensors, a two-channel converter and wiring, from [prices.csv](../../../independent/commercial/studies/forcesensor/prices.csv). Mounting is extra. Nobody has shown that two buttons can sense sideways force in a fingertip. That is a design assumption.

For 16 joints with four sensed tips, parts total about **$1,450** with XL330s, **$3,480** with bought drives and **$5,940** with custom drives. Those hands have not been shown to reach the single-joint scores.

## What breaks it

Same settings, 48 further units, no retuning:

| Change | XL330 at 2 ms | GL30, bought + helper |
|---|---|---|
| Friction up by half | Track 90% to 6%, One gram 85% to 0% | Track 100% to 90%, One gram 100% to 94% |
| Sensor zero wrong by up to 10 mN | Fragile 85% to 77% | Fragile 100% to 79% |
| Sensor noise 10 mN | One gram 85% to 21% | One gram 100% to 92% |
| Loop later than tuned | 2 ms later: mean 81% to 72% | 0.25 ms later: 96% to 93%. 0.5 ms later: 86% |
| Fingertip softness off by up to half | mean unchanged | mean 96% to 94% |

The helper's timing matters. In the [force sensor study](FORCESENSOR.md), a typical command took 142 µs to act, but one in ten took 185 to 539 µs. We modelled a steady 250 µs.

## What real hands show

Published by others. An Allegro hand cut force error from 0.46 N to 0.06–0.25 N with fingertip feedback at 100 updates a second ([paper](https://arxiv.org/abs/2411.13335)). A two-servo gripper could not go below 0.45 N, and its authors blamed friction ([paper](https://arxiv.org/abs/2602.10013)). Our Fragile task allows 0.01 N, so expect real scores to be lower.

Life evidence is thin. Feetech states over 100,000 cycles at one fifth of stall load. We found no figure for the XL330, which has plastic gears.

## Recommendation

**Before the first force loop, add a lost-contact check and take part of the damping from motor speed.** With damping from force alone, an emulated motor reached 56 turns per second within 50 ms of losing its object ([force sensor study](FORCESENSOR.md#losing-contact)). Set a low speed limit and a low torque limit, and keep hands out of reach. *Added on 2026-12-23.*

1. **For the finger we would keep, plan on a bought brushless drive with a helper board.** Measure c1 current noise first.
2. **For a cheap first lesson, buy one XL330, one fingertip sensor and one helper.** Before scoring any task, set PWM Slope to 255 and command a square wave at the dither rate. Record Present PWM and fingertip force, then measure loop delay and how much it varies.
3. **Do not build a custom finger drive for force quality yet.** First measure c1 noise and settle the disagreement above. Size and wiring might also justify one. We did not study them.

## What the review changed

| Objection | Our check |
|---|---|
| Servo output limit missing | **Right.** Added, tested against the maker's 18 ms example, retuned. 85% became 81% |
| Brushless gap understated, no dither search | **Right.** 3.3 points became 9.2. With equal search, dither did not help the GL30 |
| Comparison could not show a gain from loop speed | **Right.** Now tested. We found 6 points, not 8, partly because we charge faster sampling with more sensor noise |
| Interval ignored search luck, c1 noise and rounding | **Right.** Four searches, 10 mA rounding and a noise sweep added |
| 85% averages eight controllers, and the spring changed between tasks | **Right.** One spring per option now, and single-controller scores given |
| Drive quality matters without a sensor | **Right.** Stated above |
| 10 ms result misapplied to BAM's delay | **Right.** Period and delay are now separate |
| Helper unpriced, sensor too cheap | **Right on both, but $220–260 is too high.** Doubling the $111–130 fingertip price counts its processor and converter twice |
| First test missed the likeliest failure | **Right.** Added to the recommendation |

We also found that the controller knew each fingertip's true softness. It now gets only the design value.

## Files and commands

Run from `independent/commercial/`:

- `bin/heavy python3 -B studies/fingers/tune.py work 3000 4` searches settings. It can be stopped and resumed.
- `bin/light python3 -B studies/fingers/tune.py collect` scores the new units into [results.json](../../../independent/commercial/studies/fingers/results.json). Repeat it if the time limit stops it.
- `bin/light python3 -B studies/fingers/static.py` writes friction, timing and prices to [static.json](../../../independent/commercial/studies/fingers/static.json).
- `bin/light python3 -B studies/fingers/sweep.py` writes comparisons and stress tests to [sweep.json](../../../independent/commercial/studies/fingers/sweep.json).
- `bin/light python3 -B -m unittest tests.test_fingers` runs 24 checks.

Datasheets, papers and hashes are in [sources.json](../../../independent/commercial/studies/fingers/sources.json).

## What this does not show

- Any real finger, sensor, servo or drive. Friction comes from one fitted model per servo type, spread by about 20%.
- That one untested helper program works. The single-controller scores come from a small search and are probably low.
- Real c1 or custom-drive noise and offset. Both are assumed.
- Uneven loop timing, gravity, several joints together, cable rubbing between joints, warming, wear, or the tiny elastic movement before friction lets go. That last one can make dither look better than it is.
- Lifting and setting down, two of the project's ten jobs.
- Whether 16 GL30 motors, or this fingertip sensor, fit in a hand.
- That PWM Slope acts on a real XL330 exactly as the manual says.
- XC330 and Feetech HL-3915, for which we found no friction data.
- Search luck for options searched only once: every row except XL330 with dither and the four GL30 rows with a sensor.
