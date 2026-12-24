# Second look 3: change the output shaft, but "steel" alone is not enough

Written 2026-12-23. Reading and hand arithmetic only. Nothing was measured or run.

**My question for each change:** if the finding is true, does the change fix it, does it break something else, and do we already have it?

## The answer

1. **Replace the kit's output shaft, and name the steel.** The hexagon steel bar that robot shops commonly sell is mild steel. By hand it yields earlier than the aluminium shaft it would replace.
2. **Do not put 640 to 760 N·m/rad in the model if you also change the shaft.** The report's changes 1 and 3 describe two different joints.
3. **The twist correction is already written.** It is in our guard code, not in the watcher program that the virtual joint uses. Copy it, with its torque limit.
4. **Run the no-motor gear test first.** It decides most of the rest.
5. **The four-way split of "gear slips" changes nothing a builder does.** A fully broken path is already its own test case.

**Words.** *Yield*: the stress at which metal stays bent or twisted. *Play*: free movement before the teeth touch. *Twist rule*: subtract the twist that the load should cause before comparing motor angle and joint angle.

## Verdicts

| Finding | Proposed change | Verdict | Short reason |
|---|---|---|---|
| 1, 2 | Steel output shaft, at most about 40 mm free, arm on its own bearings | **Uphold with correction** | Give a yield strength, not only "steel". 40 mm comes from a robot's crouch, not from the bench joint |
| 1 | Model stiffness 640 to 760 N·m/rad | **Uphold with correction** | Right for the shaft we would throw away. With steel: about 1,060 to 1,270 |
| 3 | Model play up to at least 35 mrad | **Uphold with correction** | Add it as a new, named set of machines. Editing in place breaks the locked prediction |
| 3, change 5 | Decide what a failed bench mark means | **Uphold with correction** | Do not widen the pass mark. Add a third answer: "prediction void, measure and predict again" |
| 4 | Subtract expected twist, match sensors at mid-play | **Uphold with correction** | Already advised on three pages and coded once. Still missing from the watcher. Needs a cap |
| 5 | A still-load figure is not a rating | **Not upheld** as a design change | The page already says so. Worth one wording fix |
| 6 | Write the order: motor, 5:1, 3:1, output | **Uphold** | Costs nothing. The reverse order puts the full joint torque on the 5:1 stage |
| 7 | None: friction law stays | **Not upheld**, nothing to do | I agree that nothing changes. One bench mark may still fail, see below |
| 8 | Test whether play grows (card D) | **Not upheld** as "first" | Useful later. Card A must come before it |
| 9 | Split "gear slips" into four faults | **Not upheld** | "Coupling broken" exists. The remedy is the same for all forms that drop the arm |
| Card A | Measure play, twist and friction without motor power | **Uphold, do it first** | Cheapest test, and it settles findings 1, 3, 4 and 7 |
| Card B | Rerun the joint with softer, looser gears | **Uphold with correction** | Run the values of the shaft you will fit |

## Details

### Findings 1 and 2: the shaft

**Mild steel does not fix it.** All sums use the report's own method: a 12.7 mm round bar, section 402 mm³, shear yield 0.577 times yield strength.

| Shaft | Yield strength | Permanent twist begins near |
|---|---:|---:|
| Kit's 7075 aluminium, if temper T6 | 430 to 480 MPa | 100 to 111 N·m |
| 1018 mild steel, cold drawn | 370 MPa | 0.577 × 370 × 0.402 = **86 N·m** |
| 4140 alloy steel, heat-treated | 665 MPa | 0.577 × 665 × 0.402 = **154 N·m** |

- 370 MPa: [AZoM, AISI 1018](https://www.azom.com/article.aspx?ArticleID=9138), cold-drawn table. Confidence: high.
- 665 MPa: a voestalpine data sheet for heat-treated 4140, seen only as a search extract. Confidence: medium. Use the certificate of the bar you buy.
- One robot shop lists its half-inch hexagon steel bar as 1018. I saw this only as a search extract, because the [shop page](https://andymark.com/products/1-2-in-steel-hex-shaft-stock) refused me. Confidence: medium.
- The report does state "more than 452 MPa". Its change list says only "steel". A builder shops from the list.

**The 105 N·m may be too low for the shaft.** It is 4 N·m × 1.75 × 15, the brake alone. When the arm drives the gear backwards, gear friction helps the brake, so the shaft carries more. With our friction law: 105 × 1.119 + 0.61 = 118 N·m. That needs 118 ÷ 0.402 ÷ 0.577 = 509 MPa. This is an estimate with an estimated friction. Our simulation gave 84 N·m.

**So ask for:** heat-treated alloy steel, at least 650 MPa yield. That leaves 650 × 0.577 × 0.402 = 151 N·m, or 1.28 times 118.

**The 40 mm is not a bench requirement.** It comes from 1,270 N·m/rad, which simulated robots needed in both knees for a deep crouch (`topics/ROBOTPACK.md`, "Knee stiffness decides the deep crouch"). The bench joint passes from 650 N·m/rad (`topics/BENCHDAY.md`, pass marks). Even 76 mm of steel gives about 1,060. Shorter is better, but do not reject a 50 mm shaft for the bench.

**A cheaper way to get more from the same machining job.** Our parts list names three things to make: motor shaft, brake hub, frame with bearings (`joint/outside/data.py`, `MUST_MAKE`). It forgets the part between the hexagon and the torque flange. Make that one piece: a hexagon stub for the socket, a round seat for the bearing, and the flange face. It removes the outer hexagon fit, which is a second place for play. The fit inside the gear's socket stays.

**What gets worse.** The weak point moves to the socket (250 N·m, still load) and to the housing's mounting. `kit.md` finding 10 has users who broke parts there. The bearing seat must therefore take sideways load off the housing.

**The same shaft may appear twice.** `topics/HOLDARM.md` advises a second gear on the arm's side with its own brake, and prices a second REV kit for it. That kit brings the same aluminium shaft. The report does not say this.

### Findings 1 and 3: the model

**Changes 1 and 3 contradict each other.** A row of springs with our 1,614 N·m/rad for the gear:

| Shaft fitted | Joint stiffness |
|---|---:|
| Kit's aluminium, 65 mm free | 640 to 760 |
| Steel, 76 mm free | 1 ÷ (1/3,100 + 1/1,614) = 1,060 |
| Steel, 40 mm free | 1 ÷ (1/5,890 + 1/1,614) = 1,270 |

- Our random machines already draw 807 to 2,421 (`data.py`: half to one and a half of 1,614). Steel stays inside that range. Aluminium does not.
- So the new middle value should be about 1,100 to 1,250, with a wide range, because nobody has measured the gear itself.

**Do not edit `data.py` in place.** The locked prediction was drawn from it. `PARTS.md` already kept the old machines once for this reason. `topics/VIRTUALJOINT.md` says to make a second prediction under a new name. The wider play and new stiffness belong there.

### Finding 3 and change 5: the bench mark

- **Confirmed:** play passes up to 0.032 rad, so a 35 mrad gear fails.
- **Today's instruction makes that a loop.** The page says to change a bad gear. If 35 mrad is normal for this kit, the next one fails too.
- **Widening the mark has a cost.** The rehearsal planted "wide play" at 45 to 120 mrad, and slight cases from 30 (`studies/benchday/hidden.py`). A mark of 40 or more would sit against real faults.
- **Better:** keep 32 as "matches the prediction". From 32 to 45, stop, enter the measured value, and predict again. Above 45, reject. The 45 is my proposal, taken from where the planted faults begin.
- **Same rule for friction.** The mark ends at 1 N·m. Two comparable gears break away at 1.1 and 1.8 N·m (finding 7).
- **Confidence in the 35 mrad stays low:** one person, "a couple" of units, other stages.

### Finding 4: false stops

**True for the code, and already known.** `topics/ROBOTPACK.md` ("The twist rule"), `topics/WATCHER.md` and `topics/WHOLELEG.md` all advise the subtraction. `studies/guard/guard.c` line 37 does it. `studies/watcher/watcher.c` line 47 does not, and the stop board in the virtual joint calls that one unchanged.

**The shaft removes most of the problem first.** At 34.56 N·m, limit 65 mrad:

| Joint | Twist | With half of 35 mrad | With all of it |
|---|---:|---:|---:|
| Aluminium, 65 mm | 45 to 54 | 63 to 72 | 80 to 89 |
| Steel, 76 mm | 33 | 50 | 68 |
| Steel, 40 mm | 27 | 45 | 62 |

A gear half as stiff as we assume would still reach the limit: 40 mm of steel with 807 gives 710 N·m/rad, so 49 + 17 = 66 mrad. So the twist rule is still worth having.

**The new risk.** The rule trusts the torque that the drive reports. A drive that reports too much torque excuses a real disagreement. At the drive's 75 N·m limit and 1,060 N·m/rad that is up to 71 mrad, more than the limit itself. The guard code caps the torque it accepts. Keep the cap, and set it near the job's peak: 35 N·m allows 33 mrad.

**Mid-play needs no new work.** The bench program's fit already solves for a zero with half the play on each side (`studies/benchday/fits.py` line 6). Store that zero at set-up. Do not take it again at each start.

**Do not raise the 65 mrad limit instead.** In `ROBOTPACK.md` a wide limit hid a wrong gear ratio.

### Finding 5: ratings

- `topics/LEGRATIO.md` already says above its table that "fails at" is not a rating. It already names the PLE080 if the kit wears.
- **One wording fix is fair:** "too weak" for the PLE060 compares a permitted load with a breaking load.
- **An option worth a price request, not a change.** For the bench only, the PLE060 at 15:1 states 35 N·m running, 70 maximum and 88 for 1,000 emergency stops, under 12 arcmin (3.5 mrad) of play, and 2.3 to 2.8 N·m per arcmin (about 7,900 to 9,600 N·m/rad). Source: PLE catalogue, pp. 20–23. It would remove findings 1 to 4 together.
- **Against it:** the strongest brake stop, 105 to 118 N·m, is above its 88. The 60 A limit, 75 N·m, is above its 70. We have no price.

### Finding 6: stage order

- With 3:1 at the motor and 5:1 at the output, the 5:1 stage carries all of the joint torque instead of a third.
- A builder who follows the maker's guide gets it right anyway. One line in `LEGRATIO.md` is enough.
- It does not change the choice of 15:1. It removes one argument against it.

### Findings 7 and 8: friction and wear

- Finding 7 asks for no change, and I found no reason for one.
- Finding 8 has no usable rate. `LEGRATIO.md` already tells the builder to measure play, load the joint and check again. Card D puts hours on that. Do it after card A, and before buying more than one kit.

### Finding 9: four gear faults

| Form | Do we have it? | Would a builder act differently? |
|---|---|---|
| Broken | Yes: "coupling broken", `joint/cases/faults.py` line 86 | No |
| Ratcheting | Partly: "gear slips" at 4 to 14 N·m | No. The arm drops, the motor-side brake cannot help |
| Slowly loosening | Partly: the bench program looks for creep between the two sides | No |
| Jammed | No | No. A jammed gear holds the arm |

- **The report is wrong to say that our slip is the only form we cover.** Line 86 is the next line.
- The remedies are already written: padded end stops, and a second gear with a brake (`topics/HOLDARM.md`).
- More test cases would be tidy. They would not change what is bought, wired or tested first.

## Order I would follow

**Hardware steps are proposals, not approved procedures** ([status](../procedures/README.md)).

1. Card A on one kit with its own shaft: no motor power, up to ±17 N·m. That is 43 MPa in the shaft, far below yield. Read the angle before and after the hexagon.
2. Make the one-piece steel output part. Repeat card A.
3. Enter both results as a new set of machines. Rerun card B and make a second prediction.
4. Copy the capped twist rule into the watcher.
5. Only then brake stops and hours under load.

## What I could not check

- The strength of a real hexagon with a hole through it. The round-bar sum is approximate for every shaft here.
- The grade of the steel shaft that REV's representative linked to in the launch thread.
- Whether the reported 2° applies to our stages, 5:1 then 3:1.
- Any price for the PLE060.
