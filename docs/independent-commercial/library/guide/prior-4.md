# Prior art 4: which shoulder brake and torque sensor survive a real arm?

**The brake can be settled now: mayr size 80, 60 N·m at the joint.** 14 and 20 N·m fail the published rule. 40 N·m passes only while the brake stays cool.

**The 200 N·m sensor is the right size for the kit gear, but it costs precision.** By hand the worst planned stop reaches about 165 to 185 N·m. The 100 N·m version is safe to 120.

**The next weak part is the output shaft, not the sensor.** The steel we advised elsewhere (650 MPa) twists for good at about 151 N·m, below that peak.

**Replace most of the simulation with one bench measurement.** The open number is the gear's stiffness, and a simulation cannot supply it.

*2026-12-23, corrected the same day after a challenge. Reading and hand sums only. Nothing was built, run or measured. Our arm masses, friction, play and gear stiffness are estimates.*

## The question

Copied from [the queue](../QUEUE.md), computing job 4:

> **Which shoulder brake and torque sensor survive a real arm?**
> - Decides: two purchases, and the top speed on the bench.
> - Method: arm with 0.70 kg·m². Freeze the drive at rest and at 2, 3 and 4.7 rad/s, with brakes of 14, 20, 25, 60, 78 and 105 N·m. Log gear torque.
> - By hand: 14 N·m slips with 1 kg held straight out; 20 holds, but not when hot. Gear peak near 150 N·m at 4.7 rad/s with a 78 N·m brake. The sensor's safe limit is 120.
> - Changes our mind: 14 N·m holds, or the peak stays under 100 N·m.

**Two arms are mixed in that text.** The bench arm has 0.70 kg·m² and needs 17.3 N·m to hold. The shoulder with 1 kg straight out has 0.98 kg·m² and needs 19.8 N·m ([true arms](../followup/true-arm.md)). The brake question belongs to the second, the sensor question to the first.

## Already known?

| Part | Status | Why |
|---|---|---|
| Brake that holds the arm | **Known** | Insurers' guidance and the brake maker's sizing rule |
| How far the arm runs before it stops | **Known as a formula** | Constant braking torque. Our masses are the weak input |
| Peak torque in the gear | **Known as a formula** | A mass on a spring, limited by brake slip. Stiffness and play are the weak inputs |
| Measured peak when a friction brake closes on a geared robot joint | **Not found** | See "Searches" |

**Words.** *Safe overload:* the seller's limit for occasional overload. *Ultimate overload:* the seller's last limit. *Stiffness K:* torque per radian of twist. *Play:* free movement before the gear teeth touch. *Yield:* the stress from which metal stays bent. *Freeze speed:* joint speed when the drive hangs; the brake grips 28 ms later.

## 1. The brake: the rule already exists

**The rule: the brake's lowest torque, after heat loss, should be 1.25 to 1.63 times the load.**

- mayr wants the lowest torque above 1.25 times the test torque. The test torque is 1.0 to 1.3 times the load ([static brake test leaflet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), p. 1).
- The German accident insurers use the 1.3 ([DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), p. 9, item 2.3). mayr cites them, so the 1.3 is one source, not two.
- Miki Pulley lists empirical factors from 1.5 (light, rare use) to 4.5 (impact) (clutch and brake catalogue, PDF p. 36, in our datasheet library). They serve another method that includes acceleration, so they are not a second proof of 1.63.
- **It is guidance for machines with vertical axes, not a law for our robot.** We adopt it by choice.

**For our shoulder:** 19.8 × 1.3 × 1.25 = **32.2 N·m**. Another project page expects up to 21 N·m there ([FALSESTOP](../../topics/FALSESTOP.md) 42), which gives **34.1**. Friction is not counted as help.

**The mayr sizes** (type 8981, instructions B.8981.EN p. 15, maker's specification), through 15:1. The maker's heat loss is 10 % above 60 °C, 20 % above 80 °C and 30 % above 100 °C.

| Size | At motor, N·m | At joint, cool | 80 to 100 °C | 100 to 120 °C | Mass, kg | Verdict |
|---:|---:|---:|---:|---:|---:|---|
| 50 | 0.5 | 7.5 | 6.0 | 5.3 | 0.17 | Falls |
| 60 | 1.4 | 21 | 16.8 | 14.7 | 0.26 | Fails even the mildest rule, 1.25 × 19.8 = 24.8 |
| 70 | 2.7 | 40.5 | 32.4 | 28.4 | 0.43 | Passes cool. Fails 34.1 above 80 °C |
| **80** | 4.0 | **60** | 48 | 42 | 0.52 | **Passes at every listed temperature** |

- **At 14:1 the choice is the same.** Size 60 gives 19.6 N·m and falls short of the load. Size 80 gives 39.2 at its hottest.
- **Size 80 costs 90 g more than size 70** and is the leg's brake too.
- **Motor speed takes nothing off here.** The maker subtracts 15 % above 2,500 rpm for size 80 (p. 16). Our joint at 5.25 rad/s turns the motor at 5.25 × 15 = 79 rad/s = 750 rpm.
- **Heat of one stop is small.** Moving energy is 0.5 × 0.83 × 5.25² = 11 J on the bench arm. Size 80 allows 200 J per stop (p. 16).
- Its lowest torque is "very likely", not guaranteed (p. 15). So test each brake.

**The argument against a bigger brake is real.** The tolerance is +75 %, so a size 80 may give 105 N·m at the joint and a size 70 may give 71. By hand, the shoulder frozen at 2 rad/s then loads its gear to about 120 or 103 N·m (K = 1,614, no play). We still choose size 80: a falling arm is worse than 17 N·m more in the gear.

## 2. Holding is not stopping

**A brake that only just holds hardly stops anything.** Only the torque left over after gravity slows the arm. mayr says the same (B.8981.EN p. 19). The insurers add that a passed static test does not prove the stopping distance (FBHM-005 pp. 2 to 3).

Hand sum for the shoulder, with the formula of [true arms](../followup/true-arm.md):

- Slowing = (brake + 0.61 − 0.881 × 19.8) ÷ 0.989 = (brake − 16.8) ÷ 0.989.
- The arm falls for 28 ms first and gains 17.0 × 0.028 = 0.48 rad/s. The hand is 0.61 m out.

| Brake at joint, N·m | Slowing, rad/s² | Hand travel, frozen at rest | Frozen at 2 rad/s |
|---:|---:|---:|---:|
| 14 | −2.8, speeds up | does not stop while level | does not stop while level |
| 21 (size 60) | 4.2 | 20 mm | about 0.5 m; the level-arm sum no longer holds |
| 28.4 (size 70, hottest) | 11.7 | 10 mm | 200 mm |
| 40.5 (size 70) | 24 | 7 mm | 116 mm |
| 42 (size 80, hottest) | 25.5 | 7 mm | 112 mm |
| 60 (size 80) | 44 | 6 mm | 81 mm |

Worked row, 60 N·m at 2 rad/s: 0.063 rad while falling, then 2.48² ÷ (2 × 43.7) = 0.070 rad. Together 0.133 × 610 = 81 mm. Gear twist and play are left out, so real travel is larger.

## 3. The peak: two hand formulas, and the lower one counts

**The textbook part.** A load that arrives suddenly on a spring gives twice the slow-load value, and damping lowers it ([MIT 16.20 notes, unit 20](https://ocw.mit.edu/courses/16-20-structural-mechanics-fall-2002/609687cf29516e13e864ff310af328a7_unit20.pdf), pp. 7 to 9). An arm that is already moving adds its motion energy.

**Formula 1, the motor locks at once.** All motion energy goes into the gear's twist:

peak = G + √((G − T₀)² + J × K × v²)

G is 17.3 N·m. T₀ is the gear torque during the fall, 3.5 N·m. J is 0.702 kg·m². v is the speed at the grip, 0.55 rad/s above the freeze speed. Worked: K = 1,614 at 4.7 rad/s gives 17.3 + √(13.8² + 0.702 × 1614 × 5.25²) = **194 N·m**.

**Formula 2, the brake slips all the time.** Then the brake is a sudden constant load, and speed and stiffness drop out:

peak = T₀ + 2 × (T_slow − T₀)

T_slow is the steady gear torque while the brake slips: 60 N·m for the weakest size 80, 102 for the strongest. That gives **116 and 201 N·m**.

**In between, the motor locks and then slips again.** The sum is in [true arms](../followup/true-arm.md) finding 7. We repeated it for the strongest brake at 4.7 rad/s:

| Gear stiffness K, N·m/rad | Peak, no play | Peak with 35 mrad of play |
|---:|---:|---:|
| 1,460 (steel shaft, model's upper end) | 160 N·m | 163 N·m |
| 1,614 (our model) | 165 | 167 |
| 2,421 (model's upper end, stiff shaft) | 183 | 187 |

Worked, K = 1,614 without play: J × K × v² + 13.8² = 31,400. The brake starts to slip at (105 + 0.6) ÷ 0.881 = 120 N·m, which has used (120 − 17.3)² = 10,500. Of the rest, 17 % is felt by the gear (motor inertia against arm inertia): 3,580. Peak = 102 + √(17.6² + 3,580) = 165.

**What this means**

- **For the kit gear, about 190 N·m is a fair worst case at 4.7 rad/s.** Damping is left out and would lower it.
- **Large play removes the ceiling of formula 2.** The arm can then hit a motor that has already stopped.
- **A runaway is worse than a freeze.** Our guard allows up to 10 rad/s. With 35 mrad of play and K = 2,421 that gives about 270 N·m by hand: above a 200 N·m sensor's safe 240, below its last limit of 300.
- **A bought industrial gear is far stiffer than our model.** Neugart's two-stage PLE060 lists 2.3 to 2.8 N·m per arcminute, which is 7,900 to 9,600 N·m/rad. The PLE080 lists 7.9 to 10.4, or 27,000 to 36,000 (PLE catalogue, May 2026 edition, technical data; stored in our datasheet library as `neugart_PLE_2026_05_EN.pdf`). With the PLE060's stiffness and 3.5 mrad of play we get about 230 N·m. So recheck the sensor if the gear changes.

### The sensor

**The seller's data** ([ATO flange page](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm), vendor claim):

| | 100 N·m | 200 N·m |
|---|---:|---:|
| Listed price | $134.92 base, no surcharge shown | same |
| Outer size and 12.5 mm square | one drawing for 2 to 200 N·m | same |
| Safe overload, 120 % | 120 N·m | **240 N·m** |
| Ultimate overload, 150 % | 150 N·m | 300 N·m |
| Bend of the line 0.3 % + hysteresis 0.1 % + repeatability 0.1 %, simply added | 0.5 N·m | 1.0 N·m |
| The same as a share of our 17.3 N·m load | 2.9 % | **5.8 %** |

- **The 200 N·m version covers a frozen stop of the kit gear,** 187 against 240 N·m.
- **Its error could fill our own test band.** The bench plan accepts 0.94 to 1.06 between flange and weighed arm ([BENCHDAY](../../topics/BENCHDAY.md) 88). Calibrate the flange with known weights at 5 to 35 N·m, or the test proves little.
- **Ask the seller before buying.** The page does not say which size the base price belongs to. It names no steel grade. A 12.5 mm round bar at 240 N·m sees 240 ÷ 383 mm³ = 626 MPa of shear, which needs steel of about 1,090 MPa yield. The square is somewhat stronger than that bar, but the claim deserves a question.
- **No bending limit is given.** The arm needs its own bearings.
- **A shop rule gives too little here.** Interface multiplies average running torque by a load factor plus a drive factor ([Torque Primer 2024](https://www.interfaceforce.com/wp-content/uploads/Torque-Measurement-Primer-2024-Edition.pdf), PDF pp. 7 and 8). With its worst load factor (4) and a drive factor of 1 that is 5 × 17.3 = 86 N·m. The same page warns that starting a high inertia gives very high peaks. A sudden stop is the same physics.

### The shaft

**The kit's shaft and our high stiffness cannot both be true.** The [gears page](../gears/REPORT.md) (findings 1 and 2) reports aluminium: soft, and twisted for good from about 100 N·m. `data.py` line 14 calls it steel. An aluminium shaft holds the whole joint to about 820 N·m/rad at most: 1,243 in a row with 2,421.

**"At least 650 MPa" steel is not enough for the 0.70 kg·m² arm.** That advice (gears page, change 1) was sized for 120 N·m. A 12.7 mm round bar of it yields at 0.577 × 650 × 402 mm³ = **151 N·m**. A peak of 163 N·m needs 163 ÷ 402 ÷ 0.577 = 703 MPa, or about **880 MPa with a factor of 1.25**.

**Bench speed by hand,** with the strongest brake and 35 mrad of play:

| Parts fitted | What gives first | Freeze speed that stays below it |
|---|---|---:|
| Aluminium kit shaft, any sensor | shaft, 100 N·m | about 2.5 rad/s |
| Steel shaft, 100 N·m sensor | sensor, 120 N·m | about 2.3 rad/s |
| 650 MPa steel, 200 N·m sensor | shaft, 151 N·m | about 3.9 rad/s |
| 880 MPa steel or better, 200 N·m sensor | sensor, 240 N·m | 4.7 rad/s fits, about 163 N·m |

These have no margin. K, play and the gear's own strength in a shock are not known. For comparison, a Neugart PLE060 at 15:1 allows 88 N·m in an emergency stop and a PLE080 220, each at most 1,000 times (catalogue p. 23). REV publishes no such number, so the gear itself may be the real limit.

## 4. What others do

- **Gear makers list a separate emergency-stop torque,** and count the stops. Neugart allows 1,000 (above). SEW also allows at most 1,000 in the gear's life ([definitions, DRN gearmotors](https://download.sew-eurodrive.com/download/html/33346739/en-EN/3842564993160152968075.html)). Choosing a gear by this line is the common practice we have missed.
- **KUKA describes this exact problem in a patent.** When the brake closes, the output shaft briefly carries the axis's full inertia. Its cure: measure the torque behind the gear and let the motor push against the brake above a limit ([US 9,956,693](https://patents.google.com/patent/US9956693B2/en), steps S10 and S20). It gives no measured peak for its example. It needs a live motor, so it cannot help when our drive is frozen.
- **DLR compared ways to stop springy joints,** but by control of the motor, not with a friction brake ([2015 paper](https://elib.dlr.de/96707/), abstract only).

## Findings

| # | Claim and value | Type | Confidence | Affects |
|---:|---|---|---|---|
| 1 | Shoulder brake: at least 32 to 34 N·m at the joint when hot, so size 80 | Published rule, our load estimate | High for the rule, medium for the load: masses are drawn, not weighed | PACKAGE.md 28, ROBOTPACK.md 43 and 139 |
| 2 | 14 N·m does not hold; 21 N·m holds cool but stops badly | Estimate | High for 14, medium for distances | same |
| 3 | Frozen at 4.7 rad/s, the kit gear sees up to about 165 to 187 N·m | Estimate, textbook formula with slip | Medium for the method, low for K and play | PARTS.md 13 and 20 |
| 4 | The 200 N·m flange survives that; its simple error sum is 5.8 % of our load | Vendor claim, our sum | Medium: one shop page; ask before buying | PARTS.md 13, BENCHDAY.md 88 |
| 5 | A 650 MPa shaft of 12.7 mm yields at about 151 N·m, too little for the real arm | Estimate | Medium: round-bar sum, peak from finding 3 | gears/REPORT.md change 1 |
| 6 | Catalogue gears of this size are 5 to 20 times stiffer than our 1,614 N·m/rad | Maker's specification | High for the gears, unknown for the REV kit | data.py 14 and 22 |

## Recommendation: replace most of it

**Drop** the runs with 14, 20 and 25 N·m, and the choice of brake and sensor size. The sums above settle them.

**First, a measurement (hardware, high priority, when parts exist).**

- *Question:* what are K and play of the fitted gear and shaft?
- *Why:* they set the peak, the shaft and the bench speed. No simulation can supply them.
- *Method:* brake closed, motor off, no motion. Load the output in steps in both directions, up to about 35 N·m, with the arm supported against a fall. Read both angle sensors. The slope is K, the jump at zero is play.
- *By hand:* 35 N·m twists 22 mrad at K = 1,614, 43 mrad at 820 and 4 mrad at 8,000.
- *Changes our mind:* K above about 2,400, or play above 35 mrad. Then redo section 3 before any freeze test.

**Then, a small check of the model (light, low priority).**

- *Question:* does our joint model agree with the two formulas?
- *Method:* bench arm, 0.70 kg·m², no play, frozen at 4.7 rad/s. Brakes of 60 and 105 N·m, K of 1,614 and 8,000. Four short runs. Log peak gear torque.
- *By hand, without damping:* 116 and 165 N·m at K = 1,614; 116 and 201 at K = 8,000.
- *Changes our mind:* any peak above these numbers. Then either the model or the sum is wrong.

**On the bench, climb in steps.** Start freeze tests at 1 rad/s or less and log the flange. By hand that stays near 85 N·m with a steel shaft, and near 103 in the stiffest case. The square of (peak − G) grows in a straight line with the square of v until the brake slips, so two slow stops predict the next one.

## Rules worth keeping for the guide

1. **Size a holding brake at 1.6 times the worst load, at its hottest.** Why: it covers the test torque and the brake's spread. Fails when stopping distance matters: then use the slowing sum of section 2. Strength: medium; one maker and one insurer, linked by citation. Check: one multiplication.
2. **Size the sensor, shaft and gear by the stop, not by the load.** Take the lower of G + v × √(J × K) and twice the strongest brake's torque at the joint. Fails with large play, when only the first form is safe, and with a runaway. Strength: strong as physics, untested on our joint. Check: ten minutes with a calculator.
3. **Compare the brake's strongest torque with the gear's emergency-stop rating, and count the stops.** Two gear makers allow 1,000. Fails when the maker lists no such rating. Strength: medium to strong. Check: one line in the catalogue.

## Searches

Web searches on 2026-12-23 for: brake sizing with hanging loads; brake tests at 1.3 times the load; peak joint torque when a robot's brake closes; measured torque overshoot in power-off braking of cobots; braking of elastic joints; torque sensor selection and overload; emergency-stop torque of gear units. Mostly patents and catalogues came back. **We found no published measurement of the torque peak when a friction brake closes on a geared robot joint.** This was a short search, not proof that none exists.

**Read directly:** the mayr, DGUV, Miki Pulley, Neugart, MIT and Interface documents. **Read only through an automatic page summary:** ATO, KUKA, SEW and DLR.

## Changed after challenge

- **The recommended brake is now size 80 alone, not "40 to 60".** Size 70 fails above 80 °C if the load is 21 N·m, a figure another project page uses.
- **"The peak cannot pass 194 N·m" is withdrawn.** It held for one stiffness and no play. Brake slip gives a second formula with a ceiling of about 201 N·m without play. Large play or a runaway can pass it.
- **The advice "1.9 rad/s or less" is withdrawn.** It took the stiffest case but no play. With 35 mrad of play that same case gives about 133 N·m, above the 120 it was meant to protect. The new table goes by the parts fitted.
- **New: the shaft advice of 650 MPa is too weak** for the 0.70 kg·m² arm.
- **New: catalogue gears are much stiffer than our model,** so the sensor choice holds only for the kit gear.
- **Sensor error corrected from 0.6 to 1.0 N·m.** The first version counted only one of three listed errors.
- **Interface's rule treated more fairly.** It does warn about high inertia.
- **Miki Pulley no longer counts as support for the 1.6.** Its factors belong to another method.
- **The experiment is replaced** by a stiffness measurement and four check runs, instead of eight runs on guessed stiffness.
- **Checked and unchanged:** the 1.25 and 1.3 factors, the brake table, the stopping distances, the 194 N·m sum itself, and the seller's overload limits.
