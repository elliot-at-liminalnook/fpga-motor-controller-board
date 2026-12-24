# Joint angle sensor and its mounting: what breaks, who notices, what we never simulated

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

*2026-12-23. Reading and hand sums only. Joint and robot numbers are our simulation or estimates. Nothing was built or measured.*

## Verdict

1. **The worst harm comes at start.** The joint sensor tells the robot which motor turn it woke up in. If its magnet turned while the power was off, the arm can stand 24° or more from where everybody thinks it is, and both sensors then agree.
2. **While the joint runs, a bad joint sensor does not move the arm. It stops it.** The drive follows its own motor sensor. But our board then goes further than a brake: **it cuts the supply of the whole branch** (finding 1). On a walking robot that is the expensive part.
3. **A magnet that stays put does not prove the arm does.** If the arm's hub slips *beyond* the joint sensor, motor and sensor agree while the arm falls.
4. 11 of the 97 simulated faults involve this sensor. They cover a sudden slip, a freeze, a dead signal and noise. **Seven kinds of failure are missing**, listed below.

## Words

- **Slip:** the magnet or its holder turned on the shaft.
- **Cross check:** the stop board compares motor angle / 15 with the joint angle. Limit 65 mrad (3.7°), two answers in a row.
- **Wrong turn:** the start program picks the nearest motor turn. It errs when all errors add up to more than half a turn, 12° at the joint.
- **Branch:** the supply cable that feeds a few drives. **Cut:** its switch opens, and every drive on it goes dead.
- **mT:** millitesla, the strength of a magnetic field.

## How it fails

"Today" is the simulated board. Times are from the fault, from stored runs or by hand.

| # | Failure | How it starts | Who notices today, how fast | Then | In the 97? |
|---|---|---|---|---|---|
| 1 | Magnet slipped while off, by whole motor turns | Glue lets go, knock, repair | **Nobody**, 16 of 16 | Arm 173 mm off (middle), obeyed perfectly | Yes, ±1 turn only |
| 2 | Slipped while off, other sizes | Same | Cross check, but only 151 ms after power-up, with the brake already open | Drive pulls the arm by up to 12° first (90 mm worst), brake, branch cut | Partly: 0.1 to 0.3 rad |
| 3 | Any other wrong angle at start: magnet lost, two plugs swapped, zero not set again after a repair | Assembly | 31% of random angles pass (by hand) | As 1, up to half a turn of the joint | **No** |
| 4 | Slips while running | Loose holder | Cross check, 3.5 ms | Brake, reset, cut | Yes |
| 5 | Creeps slowly | Glue under heat, worn bearing | Cross check, when 65 mrad are used up | Brake and cut. The arm was right all along | **No** |
| 6 | Frozen reading | Chip or signal stuck | At 6 rad/s by hand 65 / 6 = 11 ms plus two answers. At rest never. Runs: 6 of 16 | Harmless alone. With a slipping gear only 1 of 16 stopped | Yes |
| 7 | Dead signal | Broken wire or supply | 3.1 ms | Brake, reset at about 39 ms, **branch cut at 48 ms** | Yes |
| 8 | Pulses drop out now and then | Worn plug, bent cable | Two lost pulses in a row are enough | False stop | **No** |
| 9 | Noise | Bad ground, motor leads | 7.3 ms, 15 of 16 | Brake, cut | Yes |
| 10 | Stray field turns the reading | Brake coil or motor lead near the chip | Cross check, if over 65 mrad | False stop, perhaps at every start | **No** |
| 11 | Error that changes with angle | Magnet off centre or tilted | Cross check, only at bad angles | Stop in mid-move | **No** |
| 12 | One shorted sensor supply takes several sensors | Pinched cable | 3 ms, all joints of the board | Several joints brake together, branch cut | **No** |
| 13 | Arm hub slips beyond the sensor | Clamp or screws | **Nobody** | Arm falls | **No** |

**Handled on paper already.** Our draft firmware divides pulse width by pulse period, so the MA600's ±2.5% clock error drops out. It also refuses pulses at the wrong rate, and the chip's own error frame (12 counts, below the limit of 15). Source: `studies/boardfirmware/fw/stopboard.c:185-186`; MA600 Rev. 1.0 p. 7 and 34. Code reading, not run by us.

## Findings

**1. A failed joint sensor costs the whole branch its supply, although the drive is healthy.**
- Value: supply cut in 16 of 16 "dead" runs (47.5 to 49.4 ms after the fault), 16 of 16 "slipped" (12.0 to 17.3 ms), 15 of 16 "noisy", 16 of 16 "slipped otherwise while off". "Frozen": 0 of 16.
- These runs also order a planned stop 50 ms after the fault. All cuts for "dead" and "slipped" came before that order. Some "noisy" ones came after it.
- Why: the board cannot tell which sensor lies, so it assumes the motor does. A blind board after a stop also cuts (`studies/stopspec/walk.py:120-125`).
- What it means: with a foot in the air, 16 of 36 simulated robots fell when a frozen program led to a whole-limb cut. After a false alarm without a cut it was 1 of 36 ([ROBOTSTOP](../../topics/ROBOTSTOP.md), "How the joint stopped"). No robot run used a sensor fault, so this is a comparison, not a result.
- Source: stored rows in `joint/cases/results/level1-confirmation.json`.
- Type: our simulation. Confidence: high for the cut, medium for the falls.
- Affects: STOPBOARD, ROBOTSTOP. ROBOTSTOP line 142 says a false alarm "cuts nothing". For a false alarm from this sensor that is wrong.

**2. Picking the wrong turn at start is common on a real open robot.**
- Value: Solo12 has 12 joints at 9:1. A joint must start within about ±20°. The authors call it common for one or two to be outside, "which results in misaligned starting positions".
- Source: [arXiv 2309.09058](https://arxiv.org/pdf/2309.09058), Setup Component. The maker's guide gives the error as [exactly 40°, one ninth of a turn](https://open-dynamic-robot-initiative.github.io/robot_interfaces_solo/doc/homing.html).
- Type: user report, maker's guide. Confidence: high that it happens. Solo has no absolute joint sensor, so the cause is the start pose, not a slip.
- Our window is narrower: ±12°. Affects: VIRTUALJOINT, COMMISSIONING.

**3. A large arm maker has error codes for most of this table.**
- Value: Universal Robots lists ring damaged, reading head misaligned, too far, too close, stray field, metal particles, supply out of range, calibration data mismatch, and a position that stands still while the motor runs. It also has codes for a joint offset that changed and for a big movement while off.
- Source: [C75](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-err-codes/topics/CODE_75.html), [C265](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-err-codes/topics/CODE_265.html), [code list](https://www.universal-robots.com/manuals/EN/PDF/Shared/ErrorCodes/ErrorCodes.pdf) C77, C78, C161, C216.
- Type: maker's specification. Confidence: high that the maker expects them. It gives no rates.
- Affects: STOPBOARD start test. The offset and off-movement codes are the memory check proposed in [angle/REPORT](../angle/REPORT.md).

**4. Badly fixed sensor magnets have reached the road.**
- Value: 4,647 pickups in 2014, steering-motor position magnet wrongly installed, possible total loss of steering. 54 cars in 2018, torque-sensor magnet not secured, possible assist in the wrong direction. About 179,000 cars in 2014, intermittent contact in the steering gear, position signal lost.
- Source: recall summaries [14V316](http://auto-recalls.justia.com/ford/f-150/2014/14v316000/), [18V663](http://auto-recalls.justia.com/honda/civic/2017/18v663000/), [14V286](http://auto-recalls.justia.com/ford/explorer/2013/14v286000/).
- Type: maker's defect reports, read on a copy site. Confidence: high for the failure, none for our rate. In the first and third the sensor belongs to the motor, not the joint.

**5. An arm maker blames abnormal motion for a moved magnet ring.**
- Value: Realman names a change of more than 1° from earlier data, caused by stress on the encoder or a shifted ring.
- Source: [encoder error page](https://develop.realman-robotics.com/en/blog/arm/errorAnalysisandSolutionsforEncoders/). Type: vendor claim. Confidence: medium.
- 1° is 17 mrad. Our cross check allows 65 mrad, and healthy simulated joints already reached 42 (`joint/outside/PARTS.md`). So **we would not see such a shift**.

**6. A brake next to a magnetic sensor is a known problem, but nobody we found gives the field.**
- Value: the RLS ring sensor misbehaves above 20 mT and may be damaged above 50 mT. RLS names magnetic brakes. An encoder maker's patent says the disturbance comes when the brake coil has current.
- Source: AksIM-2 sheet MBD01 issue 10, "External magnetic field" (`docs/datasheets/library/angle_aksim2.pdf`). [US 11,333,527](https://patents.google.com/patent/US11333527).
- Type: maker's specification, vendor claim. Confidence: high for the effect, none for our brake.
- By hand for an MA600 on a 45 mT magnet: 65 mrad needs 45 × 0.065 = **2.9 mT**. With 42 mrad already used, 23 mrad need only **1.0 mT**. One lead with 60 A at 10 mm makes 2 × 10⁻⁷ × 60 / 0.010 = 1.2 mT.
- The coil is off when the turn is picked. So this gives false stops, not a wrong turn.

**7. Safety practice treats the encoder's mechanical fixing as a fault of its own.**
- Value: for hanging loads Siemens asks for two encoders on different shafts, a special encoder type, or an analysis of shaft break, coupling slip and loose housing.
- Source: [Sinamics S120 manual, p. 22](https://manualslib.com/manual/1376472/Siemens-Sinamics-S120.html?page=22), read through a page summary.
- Type: maker's specification. Confidence: high. Affects: WHERE-CUSTOM.

## What our list misses, ranked

Harm and likelihood from 1 to 3 are **our judgement**. No source we found gives a rate.

| Rank | Missing failure | Harm × likelihood |
|---|---|---|
| 1 | A. Any wrong angle at start | 3 × 2 = 6 |
| 2 | B. Arm hub slips beyond both sensors | 3 × 2 = 6 |
| 3 | C. Pulses drop out | 2 × 3 = 6 |
| 4 | D. Stray field while the brake coil is on | 2 × 2 = 4 |
| 5 | E. Several sensors lost at once | 3 × 1 = 3 |
| 6 | F. Error that changes with angle | 1 × 2 = 2 |
| 7 | G. Slow creep | 1 × 2 = 2 |

### A. Any wrong angle at start

- **Fault:** `angle offset`, ±0.3 to 3.14 rad, `at=0`, `before=True`. Second variant: the same, and frozen (magnet lost, chip reads some nearby field). Third, on the three-joint rig: two sensor plugs swapped.
- **By hand:** a slip passes when it lies within 65 mrad of a whole motor turn (419 mrad). Share: 130 / 419 = **31%, so about 5 of 16 pass**, 2 to 9 by chance. A passing arm is off by k × 24°, with k from 1 to 7. The middle is about 96°.
- The other 11 stop 151 ms after power-up, as today. Until then the drive pulls the arm by up to 12°, or 84 mm.
- **Frozen variant:** the same 31% pass at rest. In the "lower" job (1 rad in 0.4 s) the order has moved 65 mrad after about 83 ms, so all stop. In "hold" nobody ever notices.
- **Swapped plugs:** if both joints make the same move, nobody notices. If one moves, both stop at 65 mrad.
- **Changes our minds:** fewer than 2 of 16 pass.
- **Cure to test:** check fit and stored angle *before* the brake opens ([angle/REPORT](../angle/REPORT.md)).

### B. Arm hub slips beyond both sensors

- **Fault:** today's `gear_slip` at 4 to 14 N·m, but the joint sensor reads the gear side, not the arm.
- **By hand at 8 N·m, arm level:** (17.3 − 8) / 0.18 kg·m² = 52 rad/s². In 0.1 s that is 0.26 rad, **103 mm at the hand**. At 4 N·m 148 mm, at 14 N·m 37 mm. A real 4.4 kg weight at the hand (0.70 kg·m²) gives 27 mm for 8 N·m.
- **Noticed: 0 of 16.** Motor and joint agree and the drive is on its order.
- One trace remains. Holding current falls from 17.3 / 15 / 0.083 = 13.9 A to 6.4 A, friction left out. The robot computer could compare that with gravity. Not tried.
- **Changes our minds:** any rule of today's board notices it.
- **Honest limit:** a sensor on the arm itself gives notice, not rescue. In "gear slips" the board noticed 16 of 16 and 15 still fell. A keyed hub or a second brake on the arm holds it. See also [part 03](part-03.md).

### C. Pulses drop out

- **Fault, new kind `gaps`:** each pulse is lost with a chance of 1 to 10%. Second variant: one gap of 1 to 100 ms.
- **By hand:** the board accepts a reading up to 3.5 ms old. One lost pulse makes it 3 ms old, two make it 4 ms. So **two in a row stop the joint**. The draft firmware has the same limit (under 5 steps of 0.5 ms).
- Expected pairs in 450 ms: 450 × p² × (1 − p). At 1% that is 0.045, so 4% of runs stop. At 5% it is 1.07, so 66%. At 10% it is 4.1, so 98%.
- A gap of 1 pulse: nothing. From 2 pulses: brake. One that outlasts 48 ms: branch cut.
- **For 24 joints:** 24 × 3.6 million pulses an hour. Under one false stop in 100 h needs p² < 1 / 8.64 × 10⁹, so **fewer than 1 pulse in 93,000 lost**, if losses are independent. Bad contacts lose them in bursts, which is worse.
- **Changes our minds:** a stop after one lost pulse, or none after three.

### D. Stray field while the brake coil is on

- **Fault, new kind `warp`:** error = A × sin(joint angle − φ), only while the coil has current. A from 10 to 200 mrad (0.45 to 9 mT on a 45 mT magnet), φ random.
- **By hand:** with about 20 mrad used by twist and play, 45 mrad are left. Averaged over A and φ, **about 9 of 16 stop**, most at 151 ms when the board starts to judge. The arm moves little. The branch is cut.
- **Changes our minds:** a bench reading below 0.5 mT at the chip makes this fault unimportant.

### E. Several sensors lost at once

- **Fault:** `angle dead` on all joints of the three-joint rig at one moment.
- **By hand:** as one dead sensor, three times: brakes at 3 ms, resets near 39 ms, cut at 48 ms. The hands of a leg are its foot, so repeat it in the stepping robot with a whole-limb cut. Expect falls near the 16 of 36 above.
- **Changes our minds:** the drawing shows a separate limiter for each sensor supply. We found no such statement in STOPBOARD.

### F. Error that changes with angle

- **Fault:** `warp` without the coil condition, A from 20 to 204 mrad.
- The top value is 11.7°, which one builder measured on a badly glued *motor* magnet ([field reports](../field/reports.md), finding 3).
- **By hand:** at A = 100 mrad and 45 mrad left, the joint is out of limits over 1 − (2/π) × asin(0.45) = **70% of all angles**. It starts if it wakes in a good spot and stops in mid-move.

### G. Slow creep

- **Fault:** offset grows by 0.005 to 0.1 rad/s.
- **By hand:** 45 mrad are used up after 9 s down to 0.45 s. The arm does not move wrongly, because the drive never reads this sensor.
- **Trap:** our runs watch only 0.45 s after a fault. They would report "unnoticed" for nearly all of these. Watch for 10 s.

## What we would change

1. **Do not cut the branch for a joint sensor fault alone.** If the drive answers, follows its order and shows normal current, brake first, let go once the brake holds, and leave the branch on. **Evidence against:** a motor sensor that slipped can look similar for a moment. Test both before deciding.
2. **Judge before the brake opens,** not 151 ms after power-up.
3. **Report the leftover** between both sensors at every start. A slow change shows creep and shifted rings long before 65 mrad.
4. **Fix magnet and arm hub with a pin, flat or key.** Put the sensor on the arm, past the last clamp.
5. **Allow a few lost pulses.** At 6 rad/s a blind 5 ms is 30 mrad, or 12 mm.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | 1. Seven faults above | 2. No cut for a sensor fault | 3. Field at the chip | 4. Wiggle the plug |
|---|---|---|---|---|
| Question | Do they behave as summed by hand? | Does a softer stop stay safe? | How many mT from brake and leads? | How do real contacts lose pulses? |
| Why it matters | None is covered today | 63 of 64 such runs cut a branch | 1 to 3 mT is enough for a false stop | Sets the pulse limit |
| Method | Add `gaps` and `warp`, 16 machines each | Same faults plus the motor sensor faults, old and new rule | Brake alone, field meter at 10, 20, 30, 50 mm | Chip and cable alone, no motor, log pulse ages |
| By hand | See A to G | 0 cuts for sensor faults, motor faults as before | 60 A at 10 mm: 1.2 mT. Brake: unknown | None |
| Changes our minds | A result outside the ranges | Any motor fault that moves over 25 mm further | Under 0.5 mT everywhere | Gaps never exceed one pulse |
| Load, priority | Heavy, 1 | Heavy, 1 | Hardware, 2 | Hardware, 3 |

## What this does not show

- **How often anything here happens.** General searches for slipped joint magnets, brake fields in mT and encoder offsets on legged robots found cases, not rates.
- **Robonaut 2.** A paper's abstract, seen only as a search excerpt, says its knee could not tell sensor drift from other causes and froze in place. We could not open the paper, so it carries no weight here.
- **The MA600A.** Its sheet is marked preliminary, so nothing here rests on it.
- **Heat, oil, water and ageing of the chip.** Not studied.

Code paths start at `independent/commercial/`. Fault list: `joint/cases/faults.py`. Results: `joint/cases/results/level1-confirmation.md`.
