# Second check 2 of 3: the sums hold, four of six changes need a correction, and one new alarm could fell the robot

*2026-12-23. Lens: physics and engineering. Reading and hand sums only. Our own numbers are simulation or estimates. Nothing was built, run or measured. This is not a safety assessment.*

**The answer**

- **All six design changes survive.** Two stand as written. Four need a correction.
- **The weak-supply alarm must not close the brakes of a stepping robot.** That would cause the fall that finding 1 warns about.
- **The brake test needs a stated arm position.** The same 18 A loads the brake with 1.5 or 2.65 N·m.
- **The trapped hand has an upper bound after all:** about 230 N, by hand.

## Verdicts

| Finding | Change | Verdict | My own evidence |
|---|---|---|---|
| 1 | Step only under an overhead support | **Uphold with correction** | Locked on one foot, gravity beats the floor by 317 to 87 N·m/rad. The frozen joint is not the cause. Size the support for about 2.7 kN |
| 2 | Brake test at 1.3 times the load | **Uphold with correction** | 1.50 N·m is right. It must be the *net* torque on the brake, so gravity counts |
| 2 | Every 8 hours or shift | **Uphold, small** | A convention, not physics. The board already tests at every start |
| 3 | Look for a weak brake supply while running | **Uphold with correction** | Watch the rail voltage first. Warn, do not brake at once |
| 4 | A stand or pin carries the arm before service | **Uphold** | A level arm falls with 17 J and reaches about 5.5 m/s |
| 5 | Plan how to free a trapped person | **Uphold with correction** | Locked squeeze: up to about 230 N. Lifting against the brake: 148 to 306 N, not one value of 193 |
| 6 | Coated rotor screws, no liquid thread locker | **Uphold** | Read in the maker's 2023 issue, p. 23. It affects BENCHDAY, not FIRSTJOINT |
| Table | One ordinary brake is not enough over people | **Uphold with correction** | True in automatic running. In set-up mode the same table accepts one tested brake |
| 7 | Force table is not a pain limit | **Changes nothing we build.** Source not reopened | The two limits DISTURBANCE uses, hand and lower leg, are the two the report says roughly agree |
| 8 | No stop path saves a finger in a closing gap | **Uphold** as a warning | The finger is reached after 13 to 24 ms. Our brake grips after 32 to 44 ms |
| 9, 10 | Death statistics, ISO 13482 | **No design change to judge** | Sources not reopened |

## Details

### 1. The stop button on a stepping robot

**The physics says a healthy robot would fall about as often as the simulated ones.** So the report is too careful when it gives the button "low" confidence.

- Gravity's pull when tipped: 45.5 kg × 9.81 × 0.71 m = 317 N·m per radian.
- Push-back with all joints locked on one foot: 294 forward and 87 sideways ([ROBOTSTOP](../../topics/ROBOTSTOP.md), hand sums). Both are below 317, so the robot tips.
- On two feet it is 588 and 1,492, so a still robot stands.
- Speed of the fall, all mass at 0.71 m: 45.5 × 0.71² = 22.9 kg·m². √(22.9 / (317 − 87)) = 0.32 s. The page has 0.36 s.
- **The frozen joint hardly matters here.** "Everything brakes" felled 45 of 76 with the whole limb cut, and 45 of 76 with only the bad joint cut. With every brake closed, the bad joint is locked like the others.
- By phase it was 34 of 39 with a foot in the air, and 11 of 37 with both feet down.

*Limit:* this is still our simulated walk. Card A stays worth running, mostly to test the replacement rule.

**Correction: give the support a load.** "Can catch it" is not a number.

- Weight: 45.5 × 9.81 = 446 N.
- Assume 0.10 m of free fall and a strap that stretches 0.05 m like a spring.
- Peak force: 2 × 446 × (0.10 + 0.05) / 0.05 = **2,680 N**, six times the weight.
- Less slack helps most. With no slack the peak is twice the weight, 890 N.

*Type:* estimate. *Confidence:* high that braking on one foot fails, medium for the strap, whose slack and stretch are my assumptions.

### 2. The brake test

**The sum is right.** 1.3 × 17.28 = 22.5 N·m. Divided by 15 it is 1.50 N·m. Divided by 0.083 N·m/A it is 18 A.

**What is missing is gravity.** The level arm already loads the brake with 17.28 / 15 = 1.15 N·m. Gear friction is left out.

| Arm | Push | Current | Torque on the brake |
|---|---|---:|---:|
| Hanging straight down | either way | 18 A | 1.50 N·m |
| Level | down, with gravity | **4.2 A** | 1.50 N·m |
| Level | down, with gravity | 18 A | **2.65 N·m** |
| Level | up, against gravity | 32 A | 1.50 N·m, other direction |

- The maker wants the brake's lowest torque to be at least 1.25 times the test torque ([static test sheet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), p. 1).
- At 60 to 80 °C the lowest torque is 4 × 0.9 = 3.6 N·m. That allows a test of 2.88 N·m.
- At 100 to 120 °C it is 2.8 N·m. That allows only 2.24 N·m, so an 18 A push on a level arm could fail a healthy hot brake.
- **A hanging arm is not safe by itself.** If the brake slips, 22.5 N·m beats gravity's largest 17.28 N·m. The arm could swing right over the top. Limit the travel and the time.

**The 1.3 has a real job here.** It covers our uncertain torque constant. At 0.0755 instead of 0.083 N·m/A the push is still 1.3 × 0.91 = 1.18 times the load.

**The 8 hours do not come from wear.** One hard stop uses about 27 J by the project's sum, and the maker allows 200 J. Oil or a loose part can come at any time. STOPBOARD line 255 already belongs to the test at *every start*, so this only matters for a robot left on longer than a shift.

*Source:* [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), Table 2, items 2.1 to 2.3. *Confidence:* high.

### 3. The weak brake supply

**The arithmetic holds.** 8 V / 9.55 Ω = 0.84 A. At 100 °C warmer the coil has 9.55 × 1.39 = 13.3 Ω and carries 0.60 A. With 10% less voltage it is 0.54 A.

**What it means for the 24 V rail,** because our 8 V is one third of it:

| Coil current | Rail, hot coil | Rail, cool coil |
|---:|---:|---:|
| 0.54 A | 21.5 V | 15.5 V |
| 0.40 A, today's alarm | 16.0 V | 11.5 V |

**Is it likely in our robot? Less than the lift suggests.**

- The rail is a converter fed from the battery. An ageing capacitor of the Kobe kind does not carry over directly.
- One brake opening draws 2.5 A. A second one holding takes about 0.84 / 3 = 0.28 A from the rail. Together 2.8 A, against 3 A that the converter gives for sure. The margin is thin.
- Two brakes opening at once would ask for 5 A. STOPBOARD forbids that by rule only.

**Would the brake drag, or just close?** Probably close.

- The magnet's pull drops quickly as its gap opens. Below the drop-out current the plate normally snaps shut. This is general magnet behaviour, not a statement by the maker.
- A closed brake puts at least 60 N·m on the joint. The existing 12 ms motion rule should then see a joint that does not obey.
- A lasting rub needs a tilted or half-open plate. If 10% of the torque rubs, that is 0.4 N·m, or 24 W at 60 rad/s of motor speed. The coil makes 6.7 W, so it would heat up.

**A basis for the limit exists.** The report says there is none. Our clamp study assumes drop-out at 0.3 to 0.7 of the holding current (`studies/stopspec/circuits.py` line 129). That is 0.25 to 0.59 A. It is a guess, but it lies on both sides of 0.40 A.

**Corrections:**

1. **Check the rail, for example below 21.6 V (24 V less 10%).** The board already reads it. If the rail dies, the current needs 19 ms (hot) to 48 ms (cool) to fall to 0.4 A, by hand from our estimated coil. A voltage check sees it at once.
2. **Do not raise the current alarm to 0.54 A yet.** A healthy hot coil carries 0.60 A. That leaves 10% for all sensor errors.
3. **Better: adjust the switching so the coil always gets 8 V.** At a 20 V rail that is 40% on-time instead of 33%. It is a program change, and it removes the gap instead of reporting it.
4. **Warn first.** Today every supply alarm closes the brake. One rail feeds a whole branch, so a sag would lock several joints of a stepping robot. Put the foot down, then brake.

*Type:* estimate, code reading (`walk.py` lines 104 to 110 and 299). *Confidence:* high for the missing check, low for how often it would matter.

### 4. Removing the motor

**The effect is certain in our joint.** The brake holds the motor shaft. Without motor, brake or gear nothing holds the arm.

- Energy from level to hanging: 17.28 J.
- Speed: √(2 × 17.28 / 0.18 kg·m²) = 13.9 rad/s, or 5.5 m/s at the hand. Friction is left out.
- A pin 50 mm from the axis must carry 17.28 / 0.05 = 346 N at rest.
- DGUV FBHM-005, Table 3, agrees. For repair work it marks a plain brake as unsuitable, even a tested one, and a prop or mechanical bolt as suitable.

**File correction:** FIRSTJOINT never mentions a brake, and it already warns that a raised arm falls without power. BENCHDAY is the page for the braked joint.

### 5. The trapped person

*Proposal only, not approved for use. Any hardware step needs the owner's written yes first.*

**Brake open, motor off: 17.28 / 0.4 = 43 N.** Correct.

**Brake gripping: the squeeze is not known, but it is bounded.**

- Before the stop the drive can press with 60 A × 0.083 × 15 = 74.7 N·m, plus 17.28 from the load. At 0.4 m that is **230 N**. The hand limit in the public table is 140 N.
- The brake can hold all of it: 4 to 7 N·m at the motor is 60 to 105 N·m at the joint.
- The gear stores the squeeze like a spring: 74.7 / 1,614 = 0.046 rad, or 18 mm at the hand.
- **In a planned stop our order locks it in.** The brake grips first and the drive lets go later. This order is right against a falling arm, so I would not change it.

**Lifting the arm against the brake** depends on the brake:

| Brake | Joint torque | Force at 0.4 m |
|---|---:|---:|
| Hot, 30% weaker | 42 + 17.3 N·m | 148 N |
| Nominal, 4 N·m | 60 + 17.3 | 193 N |
| Strongest, +75% | 105 + 17.3 | 306 N |

- 4 N·m is the maker's *lower* figure, so 193 N is nearer the easy end. A helper may manage it. The trapped person should not be expected to.
- **What the plan needs:** drive off, somebody holds the arm, then the brake is opened with its own 24 V. That cuts the squeeze to about 43 N, or less with the arm held.
- This needs a supply that works after a stop. One coil takes 2.5 A for 0.14 s, then 0.84 A.
- Neither issue of the brake's manual in the project mentions a hand release. Ask the maker.

*Type:* estimate. *Confidence:* medium. Gear friction and the arm's own bending are left out.

### 6. Thread locker

**Read directly.** B.8981.EN, 23/11/2023, section 9.1, p. 23, rules out products such as Loctite on the rotor disk. The reason is that they can reach the friction linings. It recommends coated screws. A word search of the 2022 issue found no such note.

**It matters for us.** The arm slips once the brake falls below 1.15 / 4 = 29% of its torque. Dirt on the lining is one of few things that could do that. The cost is a few screws.

### 8. The finger

**The sum is right, and arm motion makes the conclusion stronger.**

- Moving parts at the joint: 0.18 + 15² × 5.69 × 10⁻⁴ = 0.308 kg·m².
- Drive at 60 A: 92 / 0.308 = 299 rad/s². 1.5° is reached after 13 ms.
- Full wrong torque of the fault tree: 51.9 / 0.308 = 169 rad/s². 2.6° is reached after 23 to 24 ms.
- Our brake grips 32.5 to 44 ms after the drive fails (STOPBOARD).
- A frozen program stops pushing after 4 ms, but the arm coasts and falls. By 32.5 ms it has moved about 3.4°, or 24 mm at the hand.

So gap design and distance protect fingers. A faster stop board does not.

### The contradiction table: one brake over people

**DGUV FBHM-005, Table 3, read as an image.** Where staying below cannot be prevented, automatic running (A3) rules out a plain brake and a tested brake. It accepts a second brake. It also accepts one brake with safety-rated drive control, if a power failure is covered too.

**In set-up mode (E3) it accepts one tested brake.** The report's sentence leaves that out. ARCHITECTURE line 215 should say "two independent ways to hold", not only "a certified drive and a brake".

## What I did not check

- The accident reports, death statistics, pain measurements and EU text. I judged only what they would change here.
- The size and number of the rotor screws, and any hand release.
- The converter's behaviour above 3 A.
- Nothing was run. The "everything brakes" counts are the project's own simulation.
