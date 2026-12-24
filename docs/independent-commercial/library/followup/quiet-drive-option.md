# Before buying a finger motor, simulate a faster winding: it may cure c1 current noise, but no run of ours shows it

*Reading and hand sums only, 2026-12-23. Nothing was run or measured. Project numbers are simulation or estimates. Corrected after [review](quiet-drive-option-REVIEW.md); the changes are listed at the end.*

## Answer

**First measure the c1 at amplifier gain 40. If it is still too noisy and the finger motor is not bought, simulate a motor with 2 to 2.6 times less torque per ampere.** The same current error then makes that much less force error. **Do not order a motor for this reason yet.**

- **By hand** such a motor makes 10 mA of slow noise acceptable, unless fast noise is at our high estimate. At 13 mA the result is unclear.
- **No run of ours supports it.** Nobody has tried it with slow noise. In our closest run, with fast noise, a 4-times winding shook the finger less but passed no more trials (finding 1).
- **It has a price:** 2.6 times the current, and about 20% more motor heat for the example motor.

This assumes a fingertip force sensor and the 0.25 ms helper loop. Both are needed anyway, and the noise limits below already include them.

| Order | Cure | Extra cost per joint | Does it cure 8 to 13 mA? |
|---:|---|---:|---|
| 0 | Check what was measured: which gain, and noise on the torque axis | $0 | Sometimes. Going from gain 20 to 40 may halve it, which may still not be enough |
| 1 | Drop one-gram steps and fine staircases, keep grips | $0 | For holding only: fine below 8.9 mA, unclear to 12.5 |
| 2 | Motor with 2 to 2.6 times less torque per ampere | $0 in parts, about 4 h | **Untested.** By hand yes at 10 mA, unclear at 13 |
| 3 | Averaging 16 readings in firmware | $0, about 25 h | Perhaps just at 8 mA, no at 13 |
| 4 | ODrive Micro on finger joints only | about $20 more than a c1 | Probably, by the maker's word. **Its firmware is closed** |
| 5 | Small open drive with a quiet amplifier | parts are cheap, our work is about 300 h | Probably. No maker-ready stop or timeout found |
| 6 | Revised c1 board with 20 mΩ resistors | $64, plus $1,500 and 610 h once | Yes in simulation. The only one of rows 2, 4 and 6 we ran with slow noise |
| – | Fingertip force loop alone | already counted | No. The limits below include it |
| – | Brushed servo (XL330 class) | cheaper | No. It swaps current noise for friction |

**Best fallback if the motor is already bought:** try one ODrive Micro if closed firmware is acceptable on fingers. Otherwise accept grips only, or plan the revised c1 board.

*Slow noise* is all current error below 300 Hz, per phase. *Fast noise* lies above 300 Hz. *RMS* is its typical size. *Even noise* has equal strength at every frequency, so part of it is always slow. *Torque axis* is the part of the three phase currents that makes torque. *Winding* means turns of wire on the same motor: fewer turns give more speed per volt (KV) and less torque per ampere (Kt). *Cogging* is the motor's own magnetic lumpiness.

## Hand sums

**1. What the noise does at the fingertip, before any force loop.** Force per ampere = Kt × gear ÷ 0.035 m. The torque axis sees √(2/3) = 0.816 of independent phase noise.

**Kt must be counted the same way for every motor.** Here it is per ampere at the peak of a sine wave, as the GL30's 0.0329 is. For a motor known only by KV that is 8.27 ÷ KV. The figure is 1.5 ÷ √3 × 60 ÷ 2π, from `vendor/moteus/fw/bldc_servo.cc:317-324`. Check: the GL30's listed 255 rpm/V gives 0.0324, close to 0.0329.

| Finger | Force per mA | 8 mA | 10 mA | 13 mA |
|---|---:|---:|---:|---:|
| GL30, 0.0329 N·m/A, 8:1 | 7.52 mN | 49 mN | 61 mN | 80 mN |
| Cable or tendon, 0.02 N·m/A, 10:1 | 5.71 mN | 37 mN | 47 mN | 61 mN |
| MN2806 KV650, 0.0127 N·m/A, 8:1 | 2.91 mN | 19 mN | 24 mN | 31 mN |

Our finger jobs allow 5 to 20 mN, so the force loop must remove the rest.

**2. The limit in force.** The noise test calls a c1 fine below 5.4 mA and bad above 8.0 mA. Those come from three fingers together, 6.31 mN/mA on average. So the limits are 5.4 × 0.816 × 6.31 = **28 mN** and 8.0 × 0.816 × 6.31 = **41 mN**.

- For KV650 the same forces mean 5.4 × 6.31 ÷ 2.91 = **11.7 mA** (fine below) and 8.0 × 6.31 ÷ 2.91 = **17.4 mA** (bad above).
- To be fine at 13 mA, force per mA must be 5.4 × 6.31 ÷ 13 = 2.62 mN. At 8:1 that is 0.0115 N·m/A, or 8.27 ÷ 0.0115 = **720 rpm/V**.

**3. Adding fast noise.** The noise test's stricter rule counts fast noise at one fifth: √(slow² + (fast ÷ 5)²). In that rule "slow" leaves out the slow share of even noise, 0.141 of each reading. Otherwise the same noise counts twice (`studies/firstjoint/noise.py:146`; `topics/FIRSTJOINT.md:96`). Our slow figures include that share, so we subtract it first.

Example, 10 mA slow and 26 mA per reading: √(10² − 3.7² + 5.2²) = 10.7 mA.

| All slow noise | With 14 mA per reading | With 26 mA | With 48 mA |
|---:|---:|---:|---:|
| 8 mA | 8.2 | 8.8 | 10.5 |
| 10 mA | 10.2 | 10.7 | **12.1** |
| 13 mA | **13.1** | **13.5** | **14.7** |

- 14, 26 and 48 mA are our low, middle and high estimates at gain 40.
- **Bold cells are above 11.7 mA, so "unclear" for KV650.** None reaches 17.4 mA, "bad".
- `library/sensing/noise.md` argues that only noise below 300 Hz matters. Then the first column alone decides, and 10 mA is fine.
- These limits are simulated for other motors. The margin at 10 mA is only 9 to 15%, so treat it as a guess to test.

**4. What the faster winding costs in current.** The finger's peak is 0.70 N·m, or 0.0875 N·m at an 8:1 motor.

| Motor | Peak current | Heat measure, R ÷ Kt² (lead-to-lead R) |
|---|---:|---:|
| GL30 | 2.7 A | 1.53 ÷ 0.0329² = 1,410 |
| MN2806 KV400 | 4.2 A | 0.645 ÷ 0.0207² = 1,510 |
| MN2806 KV650 | 6.9 A | 0.275 ÷ 0.0127² = 1,700 |
| Needed for 13 mA, 720 rpm/V | 7.6 A | not known |

- The c1 allows 5 A uncooled, 14 A cooled and 20 A peak. At gain 40 it reads to 17.5 A. So the peak fits. A long hold above 5 A does not, without cooling.
- 5 A on KV650 is 0.0127 × 5 × 8 = 0.51 N·m, or 14.5 N at the fingertip.
- **KV650 makes about 20% more heat than GL30 for the same torque.** A pure rewind of one motor would make the same heat.
- Do not get the effect by using less gear. Halving the gear doubles the current in the same winding, which makes four times the heat.

**5. Why the force loop alone is not enough.** Assume noise spread evenly to 100 Hz, and a simple loop that corrects everything slower than its bandwidth *b*. The share left is √(1 − (b ÷ 100) × atan(100 ÷ b)).

| Loop | Bandwidth | Noise left |
|---|---:|---:|
| Helper, normal object | 66 Hz | 59% |
| Helper, softest object | 40 Hz | 72% |
| Main computer, one cycle late | 16 Hz | 88% |

At 10 mA on GL30, 61 × 0.59 = 36 mN is still left. The finger and object filter some more. The sum is kind, because it ignores delay: a real loop can enlarge noise near its bandwidth.

**6. What averaging can do.** Averaging helps only the even part of the noise. At gain 40 our highest estimate is 48 mA per reading, whose slow share is 6.8 mA. Averaging 16 readings turns 48 into 13 mA, so 6.8 becomes 1.8 mA.

- Measured 8 mA: the rest is √(8² − 6.8²) = 4.2 mA. With the fast noise left, √(4.2² + (13 ÷ 5)²) = **4.9 mA. Fine, but close to 5.4.**
- Measured 13 mA: the rest is √(13² − 6.8²) = 11.1 mA. **Not cured.**
- This is the best case. If the noise repeats within a cycle, 48 only falls to 44 mA and nothing is cured.

**7. How much is really lost.** Interpolated from our simulated scores against a quiet Revision E, 0.25 ms loop:

| Slow noise | Five objects | Bare hard wall |
|---|---:|---:|
| 8 mA | about −3 points | about −10 |
| 10 mA (simulated) | −4.9 | −18.0 |
| 13 mA | about −12 | about −31 |

At 10 mA, holding lost nothing and the fragile grip 1 point. One-gram steps lost 31.

## Findings

### 1. A faster winding helps on paper, and our closest run shows no gain in passes

- **Claim:** force error from current noise falls in step with torque per ampere.
- **Value:** 2.91 against 7.52 mN/mA, a factor of 2.6 (sum 1).
- **Closest run:** fast sensor and helper, fast noise of 2.1 codes, gain 20, 12 fingers per cell. *Wobble* is the median shake while holding.

| Setup | Cable passes | Cable wobble | Tendon passes | Tendon wobble |
|---|---:|---:|---:|---:|
| Normal winding | 11 | 3.45 mN | 6 | 6.21 mN |
| 4-times winding | **9** | 2.52 mN | **7** | 2.12 mN |
| 20 mΩ resistors, gain 40 | 11 | 1.04 mN | 12 | 0.66 mN |

- **Reading it:** wobble fell 1.4 and 2.9 times, not 4. Two passes of 12 can be luck. On the cable finger nothing could show a gain, since even 20 mΩ passed only 11. The tendon finger had room, and the winding did not use it.
- **What it does not show:** this was fast noise only. It neither proves nor refutes a cure for slow noise.
- **Without the helper it did help:** passes rose from 10 to 24 of 36 with a slow sensor (`topics/QUIETHW.md`, options table). A stronger force loop alone gave 20 there, and with gain 40 it gave 25.
- **In a ripple test** a 4-times winding at gain 20 gave 0.64, 0.98 and 1.56 gf. Gain 40 on the normal winding, a free setting, gave 0.77, 1.24 and 1.57 (`topics/SMOOTHFINGER.md`, drive table).
- **Not run:** gain 40 with a faster winding, or a faster winding with slow noise.
- **Source:** `studies/quiethw/options.json`, options `button`, `button wind4` and `button shunt20 gain40`; `options.py:16` sets no gain for the winding.
- **Type:** estimate, plus our simulation and code reading. **Confidence:** high for the scaling and the rows, low that it cures slow noise.
- **Affects:** `topics/QUIETHW.md`, `RECOMMENDATION.md`.

### 2. Such a motor exists in two windings at one price

- **Claim:** the T-Motor MN2806 comes in both windings, in one size.
- **Value:** KV400 has 645 mΩ and KV650 has 275 mΩ. Both weigh 46 g with cables, measure 35 × 26 mm and cost $46.90. Peak is 9.4 and 12.3 A for 180 s.
- **Supply:** the maker recommends 4 lithium cells for KV650, and 4 to 6 for KV400.
- **Compared with GL30:** 41 g, 34.5 × 15.7 mm, $50.99. The MN2806 is 5 g heavier and 10 mm taller, which matters in a hand.
- **Source:** [T-Motor store](https://store.tmotor.com/goods.php?id=1150), the same figures at [the maker's page](https://www.ligpower.com/product/ligpower-mn2806-motor-antigravity-type.html), and [CubeMars GL30](https://www.cubemars.com/product/gl30-kv290-gimbal-motor.html).
- **Type:** maker's specification. **Confidence:** medium. A page-reading tool read the tables. The MN2806 page does not say that its resistance is lead to lead; we assume so. Printed KV is nominal, so Kt = 8.27 ÷ KV is an estimate.
- **Not published there:** cogging, inductance and rotor inertia. A drone motor may be lumpier than a gimbal motor. That could undo the gain (finding 3).
- **Affects:** `topics/FINGERS.md`. This is an example, not a purchase recommendation.

### 3. Cogging left over after calibration can matter more than this noise

- **The GL30's page does not contradict our model.** We first said it did.
- **Its 8.98 mN·m is close to peak to peak.** Our reading of the maker's curve gives a swing of 9.22 mN·m (`docs/rev-c/force/DETENT.md`). At 8:1 that is about ±1.0 N at the fingertip for the raw motor.
- **Our 0.07 mN·m RMS is what remains after a cogging map is learned.** It is the best case of a published range of 0.07 to 0.60, measured on other motors (same page).
- **At the fingertip** 0.07 is 0.07 × 8 ÷ 35 mm = 16 mN, and 0.60 is **137 mN**, before the force loop. 13 mA of noise on GL30 is 80 mN.
- **In our simulation** passing holds fell from 24 to 19 of 24 as the remainder rose from 0.07 to 0.60 (`docs/rev-c/force/TOUCH.md`). That was another set-up, so do not carry the count over.
- **The page's 0.038 N·m/A is a different way of counting.** 0.038 × √3 ÷ 2 = 0.0329 (`docs/rev-c/force/SPIN.md`). It is the likeliest reading, not a maker's statement.
- **Type:** maker's curve, published measurement, our simulation. **Confidence:** high that the figures are reconciled, low for what a map leaves on an MN2806.
- **Affects:** `topics/FINGERS.md`.

### 4. Gain 40 comes first, if the 8 to 13 mA was seen at gain 20

- **Value:** if the noise enters after the amplifier, 8–13 mA becomes 4–6.5 mA. If it enters before, nothing changes.
- **It may still not reach "fine".** Purely even noise of 8–13 mA slow means 57–92 mA per reading at gain 20 (÷ 0.141), and 28–46 mA at gain 40. By the stricter rule that counts as 28.4 ÷ 5 = 5.7 to 46 ÷ 5 = 9.2 mA, against a limit of 5.4.
- **Consistency check:** 57–92 mA lies inside our 45–92 mA middle to high estimate for gain 20. At gain 40 the same slow noise would exceed our highest estimate of 48 mA. So 8–13 mA at gain 40 would point to flicker, drift or pickup, not even noise.
- **Source:** `library/sensing/noise.md`, Part 1; `topics/QUIETFW.md`, first table; sum 3.
- **Type:** estimate. **Confidence:** medium.
- **Affects:** `topics/FIRSTJOINT.md`.

### 5. Averaging and zero tracking are partial cures

- **Averaging:** sum 6. In our runs, with 10 mA of added slow wobble, averaging passed 7 of 16 on the cable finger and 2 of 16 on the tendon (`topics/QUIETFW.md`, slow noise table).
- **Zero tracking** means re-measuring the current zero while running. ODrive's open v3 firmware does it. By `library/sensing/noise.md` finding 7, a 5 ms average could cut 9.2 mA of flicker to about 5.1 mA. The same ratio, 0.55, turns 13 into 7.2 mA and 8 into 4.4 mA.
- **Limit:** nobody has written it for the c1. The maker saw slightly more noise when sampling twice per cycle.
- **Type:** our simulation, estimate. **Confidence:** medium for averaging, low for tracking.
- **Affects:** `topics/QUIETFW.md`.

### 6. ODrive Micro is the cheapest drive swap, but not open

- **Claim:** staff say it has one to two orders of magnitude less current noise than the S1 or Pro. For the S1 they mention about 100 mA at three sigma.
- **Value:** 100 ÷ 3 = 33 mA RMS, so 0.3 to 3.3 mA for the Micro. **This is our sum; staff gave no figure for the Micro itself.** Even if all of it were slow, it is under 5.4 mA.
- **Shape:** staff describe the noise of their boards as partly "pink", which means stronger at low frequency. That is the harmful kind for a finger.
- **User report:** in the same thread, a user with a motor limited to about 1.5 A found the S1 jittery and the Micro well suited.
- **Source:** [ODrive forum, topic 13354](https://discourse.odriverobotics.com/t/torque-control-performance-tuning/13354), August 2025.
- **Ratings:** 3.5 A continuous, 7 A peak, 10 to 31 V, 32 × 32 mm ([datasheet](https://docs.odriverobotics.com/v/latest/hardware/micro-datasheet.html)). **The datasheet gives no noise or sensing range.** GL30 needs 2.7 A at peak, so it fits. **Treat KV650 as not fitting:** it needs 6.9 A of the 7 A peak.
- **Supply:** 31 V maximum rules out a full 9-cell pack at 37.8 V. Fingers would need their own lower supply.
- **Price:** $89 for one, from a search extract of the [shop](https://shop.odriverobotics.com/products/odrive-micro), against $69 for a c1. For 16 joints that is about $320 more. The same extract said sold out. The shop refused our direct reading.
- **Type:** vendor claim, user report, maker's specification. **Confidence:** low for the noise, medium for the ratings.
- **Affects:** `EVIDENCE-DRIVES.md:64`, `topics/SMOOTHFINGER.md:105`.

### 7. A small open board can be quiet on paper, but it is not a finished drive

**With a separate INA240 amplifier.** SimpleFOC's shield v4 uses 5 mΩ and a gain of 50.

- One code: 3.3 V ÷ 4096 ÷ 0.25 V/A = 3.2 mA.
- Amplifier: 40 nV/√Hz over about 628 kHz is 32 µV, or 6.3 mA per reading. With one code of converter noise, √(6.3² + 3.2²) = 7.1 mA.
- Slow share at 10,000 readings a second: 7.1 × √(300 ÷ 5,000) = **1.7 mA**. This leaves out pickup from switching.
- Source: [SimpleFOC shield page](https://docs.simplefoc.com/arduino_simplefoc_shield_showcase), which gives 56 × 53 mm and €15–30 for the shield family, without the processor board; [INA240](https://www.ti.com/lit/ds/symlink/ina240.pdf), electrical characteristics.
- One developer found the INA240 hugely quieter than the older Hall-type sensor, with [plots but no numbers in the text](https://community.simplefoc.com/t/calibrating-inline-current-sense-for-the-esp32s3/6910).

**With an integrated DRV8316C chip.**

- At 0.6 V/A one code is 1.3 mA, but it reads only to (1.65 − 0.25) ÷ 0.6 = 2.3 A. The GL30 finger's 2.7 A peak needs 0.3 V/A, with 2.7 mA codes.
- Zero drift is at most 0.16 mA/°C, against about 5 mA/°C typical for the c1. That is 31 times better. Zero error is up to ±50 mA.
- **The datasheet gives no amplifier noise, so its noise is unverified.** Search extracts of a [TI forum thread](https://e2e.ti.com/support/motor-drivers-group/motor-drivers/f/motor-drivers-forum/1039525/drv8316-question-about-current-sensor) mentioned 4 to 5 mV, reportedly at higher currents. The page refused direct access and a new search did not show the figure. We no longer use it.
- Source: [DRV8316C, SLVSH07](https://www.ti.com/lit/ds/symlink/drv8316c.pdf), pages 12 and 13.

**What is missing on both:** a proven command timeout and bus safety. In our 21 fault trials SimpleFOC never shut off (`topics/QUIETHW.md:204`). Our own estimate is $30 of parts and 300 h.

- **Type:** maker's specification and estimate. **Confidence:** medium for the INA240 sum, low for DRV8316C noise.
- **Affects:** `topics/QUIETHW.md:204`, whose DRV8316 rows assume a noise figure that nobody publishes.

### 8. A brushed motor does not cure this

- **Value:** the XL330 servo, a brushed type, scored 81% where a c1 with GL30 and the helper scored 96% (`topics/FINGERS.md`). Taking about 12 points off for 13 mA leaves the c1 near 84%. So a noisy c1 is about level with the servo. **This mixes two studies with different jobs, so read it as a rough size only.**
- **Why:** gear friction hides ±0.49 N at the XL330's fingertip, against ±0.08 N for GL30. Current noise of 13 mA is 0.08 N.
- **It is also too weak** for the 0.70 N·m peak job. Our 20 mm brushed gearmotor estimate is $902 for 16 joints, with a borderline peak and no ready torque loop (`topics/MULTIAXIS.md:86`).
- **When it wins:** as a cheap first lesson, or if grips above about 0.5 N are all you need.
- **Type:** our simulation, estimate. **Confidence:** medium for the direction.
- **Affects:** `topics/FINGERS.md`.

### 9. A soft pad helps hard objects, not slow noise

- **Value:** at gain 40 the c1 passed 12 of 12 at 2.5 N/mm and 0 of 12 at 20 N/mm (`topics/QUIETHW.md`, deciding test). A 2.5 N/mm pad in series with a 20 N/mm object gives 1 ÷ (1/2.5 + 1/20) = 2.2 N/mm, which is in the range that passed.
- **But** 10 mA of slow wobble still failed 9 of 16 at 2.5 N/mm, even with averaging (finding 5).
- **Type:** our simulation, estimate. **Confidence:** low to medium. The model already has a thin soft skin.
- **Affects:** `topics/FINGERS.md`. A pad is worth having, but as an addition.

### 10. Nobody seems to have published this comparison, and one hand chose the opposite winding

- We found no paper or forum post that measures fingertip force noise against motor winding or drive current noise.
- **How we searched:** seven general web searches in two passes, on winding against current noise, low-geared fingers, DRV8316 boards and SimpleFOC noise. This is a weak "not found".
- **The Direct Drive Hand** (Carnegie Mellon) uses gimbal motors. One of three stated reasons is their high-voltage, low-current winding, which the authors say gives less heat and allows smaller transistors.
- **What it means:** low current is a normal reason to pick the slow winding. A faster one trades that away. The paper gives no force-noise figure that we found, so it does not test our idea.
- **Source:** [Bhatia and others, 2019](https://publications.ri.cmu.edu/resolve/2019/06/0166_FI.pdf), the paragraph on each finger module's motors.
- **Type:** published design. **Confidence:** high that it says so.
- **Affects:** `topics/FINGERS.md`.

## What would change our mind

- **Card 1 shows a gain in passes** with a faster winding under slow and fast noise. Then it becomes the first cure to buy. If it shows none, go to the drive swap.
- **The faster motor keeps strong cogging after calibration.** Then a quiet current is wasted on it.
- **The noise is shared by all three phases.** Then it makes no torque and no cure is needed.
- **Noise grows with motor current** or with the lower inductance of a faster winding. The scaling above would then be too kind.
- **One-gram steps are truly required.** Their limit is 2.7 mA. At 10 mA slow that needs 2.7 × 6.31 ÷ 10 = 1.7 mN/mA, near 1,110 rpm/V and 12 A. Then a quieter drive is the better route.
- **ODrive publishes a noise figure** or opens the Micro's firmware.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

### Card 1. Does a faster winding cure slow noise?

- **Question:** does a 2.2 or 2.6 times winding bring a c1 with 8, 10 and 13 mA of slow noise back to a tie?
- **Why it matters:** it decides the motor order, and our existing helper runs show no gain in passes.
- **Method:** in the showdown simulation, divide torque per ampere by *w*, resistance and inductance by *w*². Add fast noise of 14, 26 and 48 mA per reading, with its slow share counted once. Use gain 40, 0.25 ms loop, new settings search, fresh units. Score all three fingers together and the tendon alone. Run cogging left over of 0.07 and 0.60 mN·m RMS. Use Kt = 8.27 ÷ KV, and add a case with the KV650's own resistance.
- **Expected by hand:** divide the values in sum 3 by *w*. With *w* = 2.6 and 26 mA per reading, 10 mA slow scores like 10.7 ÷ 2.6 = 4.1 mA, a tie. 13 mA scores like 5.2 mA, near the 5.4 edge. A finger with 5.71 mN/mA gains less from the KV650 motor itself, 2.0 times.
- **Would change our minds:** a loss above 5 points at 10 mA slow and 26 mA per reading with *w* = 2.6.
- **Load:** heavy. **Priority:** high, but only before a finger motor is ordered.

### Card 2. Which part of the noise is it?

- **Question:** is the 8 to 13 mA even, flicker, drift or shared, and how much fast noise comes with it?
- **Why it matters:** it decides whether gain, averaging or zero tracking can work.
- **Method:** reuse the recordings from `topics/FIRSTJOINT.md`, part A, at both gains, no motor connected. Convert to the torque axis. Report slow and fast noise separately, and say whether "slow" includes the even share. Average 16 neighbouring readings offline and compare.
- **Expected by hand:** independent phases give 6.5 to 10.6 mA on the torque axis. Even noise at gain 20 needs 57 to 92 mA per reading.
- **Would change our minds:** combined torque-axis noise below 4.4 mA (5.4 × 0.816) means no cure is needed.
- **Load:** hardware for the recording, light for the sums. **Priority:** high.

### Card 3. How lumpy is the faster motor?

- **Question:** what is the raw cogging of a faster small motor, against the GL30's 9.22 mN·m swing?
- **Why it matters:** its maker publishes none. For the GL30 we already have the maker's curve.
- **Method:** unpowered. Turn the shaft slowly with a known small lever on a scale, at many angles. This measures the raw motor, not what remains after a map.
- **Expected by hand:** the GL30's push of about ±4.6 mN·m on a 50 mm lever is 0.09 N, or 9 g. The 0.07 mN·m left after a map is 0.14 g, too small for a kitchen scale.
- **Would change our minds:** a faster motor with more than twice the GL30's cogging.
- **Load:** hardware, unpowered. **Priority:** medium.

### Card 4. Is a quiet drive really quiet?

- **Question:** what slow noise do an ODrive Micro and an INA240 board show?
- **Why it matters:** both rest on a vendor's word or on our sum.
- **Method:** log phase currents with no motor connected, by the same method as the c1. Turn off any report filter first.
- **Expected by hand:** 0.3 to 3.3 mA in total for the Micro, about 1.7 mA slow for the INA240 board.
- **Would change our minds:** more than 5 mA slow on either.
- **Load:** hardware. **Priority:** low until the c1 has failed.

## Sources opened

| Source | Read | How |
|---|---|---|
| DRV8316C, SLVSH07, December 2022 | Pages 12, 13 | Direct |
| INA240, SBOS662 | Electrical characteristics: noise, bandwidth, drift | Direct |
| moteus `README.md`, `docs/reference/hardware.md`, `fw/bldc_servo.cc` | c1 current ratings, Kt from KV | Direct |
| MN2806 pages (two), CubeMars GL30 page | Specification tables | Page-reading tool; the store page twice |
| ODrive forum 13354, ODrive Micro datasheet | Noise statements, ratings | Page-reading tool; the forum twice |
| SimpleFOC shield page and forum topic 6910 | Versions, resistor, gain | Page-reading tool. Two readings of topic 6910 disagreed on numbers, so none is used |
| Bhatia and others, 2019 | Motor choice paragraph | Direct, from the PDF text |
| Project files | `library/sensing/` SECOND, noise, fingers; `library/blind/c1-noise-COMPARE.md`; topics FINGERS, QUIETHW, QUIETFW, SHOWDOWN, SMOOTHFINGER, FIRSTJOINT, FORCESENSOR, BRUSHED, MULTIAXIS; `docs/rev-c/force/` SPIN, DETENT, TOUCH; study code named above | Direct |

**Only seen as search extracts:** the TI forum thread on DRV8316 noise, and the ODrive Micro price and stock.

## Changed after review

**Accepted, and checked at the source:**

- **The headline.** "Change the winding first" became "simulate it before buying". It is untested, not a cure.
- **The missing run.** The helper rows from `options.json` are now in finding 1. We add that the cable finger had no room to improve.
- **Torque per ampere.** KV650 is 0.0127 N·m/A, not 0.0147. That changes force per mA (2.91 mN), peak current (6.9 A), the 5 A force (14.5 N), heat (20% above GL30, not equal) and the winding for 13 mA (720 rpm/V, not 830).
- **Cogging.** The GL30 page and our model do not conflict. Finding 3 is rewritten, and card 3 now covers the faster motor.
- **ODrive Micro with KV650** no longer counts as fitting. The "pink" remark is added.
- **The DRV8316 forum figure** is no longer used.
- **The opposite design choice** by the Direct Drive Hand is added, read from the paper.

**Accepted in part: fast noise.** The page did leave it out, and sum 3 now adds it. But the review's table counts even noise twice. It adds a fifth of the fast noise to a slow figure that already includes the even share. The noise program removes that share first.

| Case | Review | Corrected |
|---|---:|---:|
| 10 mA slow, 26 mA per reading | 11.3 | 10.7 |
| 10 mA slow, 48 mA | 13.9 | 12.1 |
| 8 mA slow, 48 mA | 12.5, unclear | 10.5, fine |
| Even noise after gain 40 | 7.0 to 11.3 | 5.7 to 9.2 |
| 8 mA after averaging | 5.3 | 4.9 |

The review's main verdicts stand: 10 mA is unclear at high fast noise, 13 mA is unclear throughout, and gain 40 alone may not be enough.

**Still open:** any run with slow noise and a faster winding, any measured c1 noise, and the MN2806's cogging and inductance.
