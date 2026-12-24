# Review of the sensing pages: the main advice holds, but five claims need correcting before anyone builds on them

Written 2026-12-23 by a reviewer who did not write the three pages. Reading only. Nothing was run or measured. "Estimate" means hand arithmetic, shown here.

Pages reviewed: [noise](noise.md), [fingers](fingers.md), [tactile](tactile.md).

## Verdict

**Three conclusions survive every attack I tried:**

- Measure a real moteus c1 before drawing any finger board.
- Put a force sensor in the fingertip for light touch.
- Do not read a sensor's or drive's noise as its accuracy.

**Five claims do not survive as written:**

1. **"No finger paper shows 0.005 to 0.02 N, with or without a sensor" (fingers) is contradicted by the next page.** Tactile lists a camera fingertip, Digit 360, at 1.0 to 1.4 mN median error up to 200 mN. That was a bench press, not a finger holding an object. The claim must say "in a working grasp".
2. **"The best published current-only result is 0.10 N" (fingers) missed a paper.** A cable-driven surgical gripper reached 0.07 N mean error in 2017. By root-mean-square it is about 0.12 N, so the size of the conclusion stands. The word "best" does not.
3. **"Detected slip in 20 ms but took 185 ms more to stop it" (tactile) describes a scripted grip, not a reflex.** In those trials the extra force came after a preset 350 ms delay and rose over 150 ms. It says nothing about how fast a hand can react.
4. **Noise finding 9 is not a second opinion.** It repeats the estimate's own inputs. The whole estimate rests on borrowed numbers.
5. **"A firmer grip removes the slip" (tactile) is right, but it was already simulated, and it can leave the recommended sensor's range.** The needed grip reaches 7 to 9 N on the heaviest, most slippery simulated objects. The FSS005 measures to 5 N.

**The most useful thing all three pages missed:** someone put this very family of Honeywell button into a moving gripper. With nothing touched, its reading scattered by 50 mN and spiked to 0.5 N or more. See [missing evidence](#missing-contrary-evidence).

## Claims checked

*Upheld*: the source says it and the sum is right. *Corrected*: partly right. *Refuted*: wrong as written.

### noise.md

| Finding | Claim | Verdict | My evidence |
|---|---|---|---|
| Answer | 6 to 8 mA of slow noise is plausible for a c1 | **Upheld as plausible, weak as an estimate** | The sums are right: 3.3 ÷ 4096 ÷ 20 ÷ 0.002 = 20.1 mA per code. The 2 mΩ and the DRV8323S are in the vendor's files. But "middle" and "high" are an n1's noise carried over in codes ([QUIETFW](../../topics/QUIETFW.md), "How noisy is one reading?"). No input comes from a c1 |
| Arithmetic | At gain 40 with ordinary flicker, low and middle pass | **Corrected** | Middle passes the project's own rule by a hair. [First joint](../../topics/FIRSTJOINT.md) divides fast noise by 5: √(0.5² + (26 ÷ 5)²) = 5.2 mA against 5.4. At 27 mA of fast noise it never says "fine". And for one-gram steps the limit is 2.7 mA, so middle does not pass at all. The page never mentions that limit |
| Arithmetic | The 0.1 Hz lower edge | **Corrected, low side** | moteus sets its zero once per start (finding 6), so slower flicker is not removed. Over about 3 hours the lower edge is 0.0001 Hz: √ln(300 ÷ 0.0001) = 3.9, not 2.8. Heavy flicker becomes 12.5 mA, not 9.2. A fingertip force loop corrects this part. A finger without one does not |
| 1 | ODrive's creator gave 0.25 A at 8 kHz | **Upheld, incomplete** | The thread says so. It also holds a second figure, about 0.5 A, from another regular poster, which the page leaves out. The thread's opener was using a v3.6 board, so the 0.5 mΩ assumption is safer than the page says |
| 2 | ODrive figures agree only roughly | **Upheld** | Topic 1227 gives 50 to 100 mA with the stock 500 µΩ shunts. The S1 poster writes "we're working on a software update" in topic 13934, which supports "apparently staff" |
| 3 | The DRV8323 sheet gives no noise figure | **Upheld** | SLVSDJ3D, section 7.5, pages 16 and 17. The TI forum page also refused me. My search extract shows the user's 30 mV and **no TI answer**. Treat "TI does not measure it" as unverified |
| 4 | The x1's 0.36 A comes from a sum | **Upheld for the number, corrected for one phrase** | `simulation_fixture.h:195-201` gives 0.62 A for the sum and divides by √3. But it also says it was calibrated against **per-phase captures**. So "only the three-phase sum was measured" goes too far. Only the sum was *published* |
| 5 | The c1's zero drifts about 5 mA per °C | **Upheld** | Page 17: 10 µV/°C, typical only, no maximum. 10 ÷ 2 mΩ = 5 mA |
| 6 | The zero is set once, with the power stage off | **Upheld** | `bldc_servo.cc:1087-1115` and `1334-1344`. 256 readings, whole-code result |
| 7 | ODrive's open firmware tracks its zero, and a c1 might | **Upheld for ODrive, weak for a c1** | `motor.cpp:667-684` and `motor.hpp:50`. But in moteus the second sample was a side effect of a trigger choice, by the maker's own [account](https://blog.mjbots.com/2026/01/29/moteus-hardware-adc-triggering/). He suspects the sample time is too short. Nobody has shown the second sample to be a usable zero |
| 8 | The calibration tool prints a noise figure | **Upheld, with a trap** | `moteus_tool.py`, `find_current`. It takes the spread of √(d² + q²). Near zero current that spread is smaller than one axis: 0.655 of it at exactly zero. The tool starts at 0.01 V. **Use only the lines at the highest current**, or a noisy c1 will look quiet |
| 9 | "If a c1 is as noisy in codes as an n1, gain 20 gives 5 to 6 mA" | **Refuted as separate evidence** | 1.9 to 2.2 codes and 4.2 to 4.7 codes are the same readings from which QUIETFW made "middle" (2.06) and "high" (4.5). The agreement with the table is built in |
| 10 | The STM32G474 amplifier is far noisier at low frequency | **Upheld** | DS12288 Rev 6, table 80 and figure 34, which I looked at. Density × √frequency gives 6.3 µV at 40 Hz, 7.9 at 1 kHz and 9.0 at 10 kHz. So 6.5 µV is fair at the low end. It is a stand-in, **not an upper bound** |
| 11 | One group fitted 10 mΩ and reported no noise | **Upheld** | arXiv 2409.05751 gives the change and its purpose, and no before-and-after result |
| Last table row | Even noise counts 7.1 times less | **Upheld, and stronger than the page says** | See the next section |

**The 7.1 figure passes an independent test.** [Showdown](../../topics/SHOWDOWN.md) ran 95 mA of fast noise and 15 mA of slow noise separately.

- Fast, below 300 Hz: 95 × 0.141 = 13.4 mA.
- Slow, below 300 Hz: 15 × 0.89 = 13.4 mA.
- Points lost on five objects: 13.0 and 16.1. On the bare wall: 40.5 and 38.8.

Equal noise below 300 Hz cost nearly equal points. This is our simulation, with vendor code for moteus. It supports replacing "9.7 or 5, not settled" in First joint by one rule: count what lies below 300 Hz.

### fingers.md

| Finding | Claim | Verdict | My evidence |
|---|---|---|---|
| Headline | Current alone reached about 0.1 to 0.2 N | **Upheld in size** | Two more groups land there (missing evidence, below). "Current alone" should read "current and joint position", as the page's own first paragraph says |
| Answer | No opened paper shows 0.005 to 0.02 N, with or without a sensor | **Refuted as written** | [Tactile](tactile.md) lists Digit 360 at 1.0 to 1.4 mN. I confirmed it: 1.01 mN median, normal force to 200 mN, on a bench indenter ([paper](https://ar5iv.labs.arxiv.org/html/2411.02479), section 3). Also, "best closed-loop finger result is 0.06 N" ignores tactile's 0.046 N berry gripper (abstract only) |
| 1 | 0.10 N on Dex3, 0.17 N on LEAP | **Upheld** | arXiv 2607.03529, figure 3: 10.09 g and 17.75 g. No force range and no test split are given |
| 2 | Hand-copying control "crushed" 25 to 43% | **Corrected** | Table 1's column is "Deformed", not crushed. Numbers are right |
| 3 | An 8:1 finger hid light contact, about 1.2 N | **Upheld, confidence can rise** | ARISTO, section B.1: about 0.06 N·m at 0.05 rad/s. The unit doubt mostly goes away: figure 7 labels motor effort in N·m, and 1 ÷ 20.13 = 50 mm, a sensible finger lever |
| 4 | A straight finger fooled motor effort: 12.3 N for 3.1 N | **Upheld. The advice is too strong** | ARISTO, section B.2. Geometry is known from the angle sensor, so firmware can correct much of it. What remains is that friction error grows about 3.3 times at 15°. "Never compute" should be "correct for angle, and widen the error" |
| 5 | Touch feedback cut error 2 to 8 times | **Corrected to 4 to 8 times** | arXiv 2411.13335, Table III. The 0.46 N case ran only on the round tip. On that tip feedback gave 0.12 and 0.06 N: ratios 3.8 and 7.7. The factor of 2 compares a plate with a sponge |
| 6 | Ripple after correction: 0.07 to 0.60 mN·m | **Upheld** | Piccoli and Yim, Table 1, row "τRMS anti": 0.10, 0.13, 0.07, 0.60 |
| 7 | Motor constants off by up to 38% | **Corrected in wording** | arXiv 2609.29031, Table I: the sheet is 38% *above* the measured value. The authors also list current calibration and current *conventions* as causes. So part may be a definition mismatch, not a bad motor |
| 8 | Servo gripper: floor 0.45 N, 19% error on release | **Upheld** | arXiv 2602.10013: 0.45 to 45 N, 4.06 N at a 5 N command, 9% drift in 20 minutes |
| 10 | DexHand's two error figures cannot both be right | **Upheld** | A mean error of 0.192 cannot exceed the root of the mean square, √0.021 = 0.145. The paper gives no unit for the 0.021 |
| 11, 13, 17 | 0.69 N; 5.2 times; 4.20 N | **Upheld** | arXiv 2603.00913 figure 3; 2510.10843 section V-B; 2610.04741 figure 4 |
| 14 | Fingertip sensors are "not gram-accurate" | **Corrected** | The four rows are right where I checked (0.07 N, 0.19 N, 1.4 to 1.7 N, 0.87 then 0.39 N). They are a selection. The same library holds a gram-accurate one, Digit 360 |
| 15 | ± 5 grams of push-back, "measured" | **Corrected** | arXiv 2004.01269 gives it only when describing its video. No test method or plot goes with it. Low confidence |

**The row on `topics/QUIETHW.md` line 51 is a real contradiction.** `tasks.py:23` leaves 0.1 mN·m peak of ripple. Piccoli's best motor kept 0.07 RMS, and 0.07 × 1.41 = 0.10. So "22 of 24 without a sensor" is indeed a best case.

### tactile.md

| Finding | Claim | Verdict | My evidence |
|---|---|---|---|
| Answer 1 | A sensor test comes before any custom drive | **Upheld** | It is cheaper, and errors in the sensor are at least as large |
| 1 | FORTE: 91.9% of 310 grasps, 0.187 N | **Upheld for the results, corrected on two details** | arXiv 2506.18960v3. The 0.25 N is the starting grip after contact, not the contact threshold. The 20 Hz is the arm that lifts, not the gripper |
| 4 | A 20 N finger can exceed the FSS005's 15 N limit | **Upheld** | FSS sheet, Table 1 and note 10. 0.70 ÷ 0.035 = 20 N |
| 5 | The simulated sensor is better than the sheet | **Upheld, slightly mis-stated** | Repeatability ±0.2%, zero shift ±0.5 mV and gain shift ±5% are all **typical** values. None is a maximum, so "gain up to 5%" is wrong. A bad part may be worse. The errors were already listed in [Force sensor](../../topics/FORCESENSOR.md), "Slow errors". What is new is that the finger model leaves them out |
| 6 | Calibration error was 400 times the noise | **Corrected** | True for one calibration shared by all parts. The paper's Table 1 also gives a repeat scatter of 1% at 5 N, about 50 mN. That is 67 times the noise, and is the fairer figure for a part calibrated by itself. The page omits it |
| 7 | The simulated fingertip costs about $220, not $111 to $130 | **Upheld in substance** | One button cannot sense sideways force, and the slip reflex reads that channel (`finger.c:99`). The sum counts one $8 parts guess twice and compares a middle value with a range. From [prices.csv](../../../../independent/commercial/studies/forcesensor/prices.csv): 2 × 82.07 + 3.35 + 17.81 + 8 = **$193**, up to **$230** |
| 8 | Sensors drift as they warm or stay loaded | **Upheld** | Mitsumi sheet: 0.001 N theoretical, 0.02 to 0.03 N typical and **0.04 to 0.06 N maximum** (add that). SingleTact: 2% in 1 minute, 4% in 10. CoinFT: below 0.4 N left |
| 9 | Turning a magnetic skin over can fake 20 mN | **Upheld** | MagOne paper: an example with a 0.4 gauss field and an arm turned by 180° |
| 10 | Slip detected in 20 ms, 185 ms more to stop, data path blamed | **Refuted as a reaction time** | arXiv 2602.16127, controlled trials: grip was scripted from 8 to 16 N over 150 ms after 350 ms. The data path was blamed for the separate *online* trials, which slid about 3, 19 and 20 mm. [Robots](../../topics/ROBOTS.md) line 29 reports those correctly |
| 11 | A firmer grip stops the slide without a slip sensor | **Upheld, but not new, and with a limit** | See below |
| 12 | Without the one-gram and stair jobs, the first loss is near 11 mA | **Corrected** | The table is copied right. But "stair" is not exotic. It holds 0.05, 0.1, 0.3 and 1 N (`show.py:65`). Its 0.1 ± 0.01 N step is the "Fragile" tolerance. Dropping it drops ordinary light holding. On the bare wall it fails below 6 mA. Only the one-gram job is a fair candidate to drop |
| 13, 14, 15 | Geometry; feedback at 100 Hz; barometer fingertip | **Upheld** | ARISTO figure 7; 2411.13335 Table III; 2209.11368 Tables I and II |
| ReSkin row | 0.055 N on shuffled data | **Upheld, but flattering** | √0.003 = 0.055. On a harder test in the same paper the error is 0.268 N², or 0.52 N, and 0.192 N², or 0.44 N, after adapting |

**On the firmer grip (finding 11):**

- **The project already ran it.** A variant called `slip_firm` grips 1.4 times harder on top of a 1.3 margin: 1.4 × 1.3 = 1.82, the page's own number. The XL330 servo with **no fingertip sensor** passed 127 of 128 (`studies/fingers/results.json`). [Fingers](../../topics/FINGERS.md) never reports it. This is our simulation, and it skips the false-alarm check that the normal slip test has.
- **The starting margin in the TASKS test is 1.22, not 1.3.** The grip is 1.5 N, friction 0.6 and mass 150 g (`law.hpp:21`): 1.5 ÷ (1.47 ÷ 1.2) = 1.22. The 2 mm is then used up in √(0.004 ÷ 3.2) = 35 ms, not 38. The firm grip needed is 2.2 N, not 2.7.
- **TASKS does not test slip sensing at all.** Its new grip is commanded 2 ms after the friction drops.
- **The limit nobody states.** For 0.36 kg at friction 0.35, the grip needed is 3.53 ÷ 0.7 × 1.82 = 9.2 N. The model caps it at 7 N. Both are above the FSS005's 5 N range, though under its 15 N damage limit. Larger objects need the 10 N part, whose 0.2% is 20 mN.

## Where the three pages disagree

| Topic | One page | Another page | Which to use |
|---|---|---|---|
| Millinewton sensing | fingers: none found, with or without a sensor | tactile: Digit 360 at 1.0 to 1.4 mN | Tactile, marked "bench only" |
| Best force control | fingers: 0.06 N | tactile: 0.046 N at 0.5 N | Tactile, marked "abstract only" |
| Gain from touch feedback | fingers: 2 to 8 times | tactile: about 4 times | 3.8 and 7.7 on the same test tip |
| Quieter board | noise: a revised finger board may still be needed | fingers and tactile: friction, geometry and the sensor come first | No conflict. Sensor test first, c1 noise second, board last |

## Missing contrary evidence

**1. The FSS button in a moving gripper was noisy.** According to PubMed, a surgical-robot group fitted two Honeywell FSS015 buttons (the 15 N version) to a 10 mm gripper. The jaws opened and closed without touching anything.

- **Value:** the reading had a standard deviation of 0.050 N and 0.053 N, and maxima of 0.51 N and 0.60 N ([DOI](https://doi.org/10.1109/icra.2016.7487605), Table I).
- **Scaled to the 5 N part, if scatter follows the range:** 0.050 × 5 ÷ 15 = 17 mN. That is above our 5 to 10 mN tolerances, and eight times the 2 mN in our finger model. This scaling is my estimate.
- **Caution:** their electronics, their moving levers and spikes all count in it. The group says the spikes filter out easily.
- **Type:** measured. **Confidence:** high that they saw it, low that ours will match.
- **Affects:** tactile finding 5, Force sensor, Fingers. Card 1 of tactile should add a run with the finger moving in free air.

**2. Grip force from motor signals has been better than fingers.md says, on a cable gripper.**

- Li and Hannaford, 2017: 0.07 N mean error, spread 0.10 to 0.11 N, about 40,000 points after 50 s of training ([DOI](https://doi.org/10.1109/LRA.2017.2666420), Table II). Root-mean-square, by hand: √(0.07² + 0.10²) = 0.12 N. It used motor torque and encoder signals, and a learned map.
- The same gripper with a friction model alone gave 0.19 and 0.28 N.
- According to PubMed, a second group used motor current and neural networks on surgical forceps with 62:1 gears. Mean errors were 0.12 to 0.39 N ([DOI](https://doi.org/10.3389/frobt.2019.00056), section 4.1).
- **Take away:** surgical robotics is a field the search missed. It supports 0.1 to 0.2 N as the usual limit. It also shows that a learned map beats a friction formula by about three times on one device.

**3. Honeywell publishes a resolution for a sister part.** Its "Force Sensors Line Guide" lists 0.0098 N for the FSG series, and gives none for the FSS. That is one gram-force, twice our "Touch" tolerance. (Read from the copy in the local datasheet library, `honeywell_fss_line_guide.pdf`, page 1.)

## What should change

1. In fingers.md, limit the "no paper" claim to working grasps, change "2 to 8" to "4 to 8", and add the surgical papers.
2. In tactile.md, remove the 185 ms as a reaction time, and say "typical" beside every FSS figure.
3. In noise.md, mark finding 9 as the same data as the table, add the 2.7 mA one-gram limit, and warn that `noise=` reads low near zero current.
4. In the finger model, use a sensor scatter of 2, 10 and 17 mN, and stop the slip reflex at the sensor's 5 N range.
5. Report `slip_firm` in Fingers. It is the cheapest answer to slip that the project has.

## Experiment card

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Does the button stay quiet while the finger moves?**

- **Question:** how much does an FSS005 scatter in free air on a moving finger?
- **Why it matters:** the one published case is far worse than our model.
- **Method:** fit the padded button to a small finger, clamped and out of reach. Log it still, then during slow and fast motion with nothing touched. Repeat with the motor drive switched off and the finger moved by a string.
- **Expected by hand:** 2 mN still, from our model. Up to 17 mN moving, from the scaled paper.
- **Would change our minds:** above 10 mN after a 1 ms average. Then "Touch" and "Fragile" fail on any drive.
- **Load:** hardware. **Priority:** high, together with tactile card 1.

## What I did not check

- The TI forum reply (access refused), and the noise plots in the ODrive and moteus posts. The n1 values in codes are earlier readings that I did not repeat.
- Fingers findings 9, 12 and 16, and most of its "opened in passing" list. I also did not check the gear ratios in finding 1.
- Tactile's rows marked (s), the XELA and Interlink rows, and Melexis shop details.
- Most web papers were read through a tool that returns extracts. I read ARISTO, Piccoli, MagOne, ReSkin, Li and Hannaford and all data sheets as text, by search and not in full.
- Two more current-sensing papers on surgical graspers had no open full text: [DOI](https://doi.org/10.1115/1.4032591) and [DOI](https://doi.org/10.1115/1.4031282). The second search for closed-loop fingertip accuracy could not run, because the shared search allowance was used up. So "best published" stays a weak claim, in either direction.
