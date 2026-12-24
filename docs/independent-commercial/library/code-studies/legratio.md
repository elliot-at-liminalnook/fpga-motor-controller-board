# Code review: the leg gear ratio study (legratio)

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

Reviewed 2026-12-23 by reading and hand arithmetic. Nothing was run. All study numbers are calculation or simulation, not measurement.

Files read in full: `independent/commercial/studies/legratio/*.py` and `ease.c`. Read in part: `studies/package/sweep.py`, `studies/gearing/`, `studies/faults/joints.py`, `studies/package/spec.py` and `runs.py`, and `bench/plant.hpp`. The page under test is `topics/LEGRATIO.md`.

## Verdict

**Do not rely on "15:1 passes our example leg without help" yet.** The standing check leaves out drag inside the motor, though the same study counts it elsewhere. With it, 15:1 misses the bad day by about 7% unless easing works. Then no ratio passes a bad day un-eased with this motor and 9 cells.

**The easing tests used far stickier joints than their labels say.** A label of 1.0 to 1.6 times running friction was really 2.0 to 2.6 times, or more at light loads. The stored results show it. Holding still after easing was therefore an easier test than claimed.

**The landing sums are right for the model, but the model has a rigid gear.** The easing runs on the same page use a springy one. With that spring, the hardest landing and the gear torque could fall by about a third.

The core formulas (current, winding heat, friction direction, reflected inertia, landing momentum) are correct where checked.

| # | Problem | Published result at risk | Confidence |
|---|---|---|---|
| 1 | Motor drag missing while standing | 15:1 un-eased, bad day: +1% becomes about -7% | High on the omission, medium on the size |
| 2 | Extra sticking added on top of friction | Easing robustness; "searching" at 0.71 of the load | High |
| 3 | Gear is rigid in landings | 746 N and 95 N·m at 12:1, too high | High on the omission, low on the size |
| 4 | Soft foot keeps the floor's full damping | 428 N at 60 kN/m, too low by about 7% | High on the fault, medium on the size |
| 5 | Only slow lifts test the heat limit | "0 of 240" is really 0 of 60 at risk | High |
| 6 | Upward movement and unsettled landings go unreported | "Worst sag 9.3 mrad"; U15II landing | High |
| 7 | Slow torque return at very light loads | None published | High on the code, small effect |
| 8 | Second gear stage loss counted at 2%, source supports 1% | Bad-day heat, slightly too harsh | Medium |

## Suspected bugs

### 1. The motor's own drag is missing while the joint stands

**Where:** `studies/package/sweep.py:73` and `:76`, used by `legratio/sweep.py:54` and `:70` and by `checks.py`.

**What it does.** `iron` is the drag inside the motor. It is added to the moving torque but not to `hold`. Yet `legratio/sweep.py:71` adds the same drag to the published back-drive torque. So the page says a hand must apply 3.1 N·m to turn the 15:1 joint, while the standing check allows only 0.61 N·m of fixed friction.

**What it should do.** With `rest = 1` the motor pays for all friction, so its own drag belongs in `hold`. The friction band should widen by the same amount.

**By hand, 15:1, bad day, un-eased:**

- Drag: 0.1272 × 0.840 ÷ 0.646 = 0.165 N·m at the motor, or 2.48 N·m at the joint (`catalog.py:21`).
- Motor torque now: (17.28 × 1.2377 + 1.217) ÷ 15 = 1.507 N·m. Current: 1.507 ÷ (0.083 × 0.9) = 20.2 A, or 20.3 A with saturation.
- Allowed: √(52.57 ÷ (1.5 × 0.024 × 1.3 × 2 × 1.273)) = 21.0 A. Heat margin +3.5%. The page shows 1% because battery voltage is tighter.
- With drag: 1.672 N·m, 22.6 A. Heat margin **-7%**.

| Case, motor pays all friction | Published | With drag, by hand |
|---|---:|---:|
| 11:1, example leg, expected | 9% | about 0% |
| 12:1, example leg, expected | 19% | 8% |
| 13:1, example leg, expected | 21% | 16% |
| 14:1, example leg, bad day | -3.5% | -13% |
| **15:1, example leg, bad day** | **1%** | **-7%** |
| 15:1, robot knee in a half crouch, expected | 3% | -5% |
| 16:1, robot knee in a half crouch, expected | 10% | about 1% |

The eased rows do not move, because easing removes the friction share. Easing becomes necessary at 15:1 too.

**Confidence.** High that the code disagrees with itself. Medium on size, for three reasons:

- The 0.1272 N·m is the drive maker's measurement on another motor (`vendor/moteus/docs/mpat.html:2813-2815`). It is scaled by weight here.
- It was fitted on a turning motor. Whether all of it acts at rest is unverified.
- The 0.37 N·m gear figure may already include some motor drag ([mechanics.md](../guesses/mechanics.md), items 5 and 6). Adding both could count part of it twice.

The 15:1 pass disappears once drag at the motor exceeds about 0.05 N·m (3.5% of 1.507 N·m), a third of the estimate.

**Test.** Set gear friction to zero and drag to 0.165 N·m. With `rest = 1`, 15:1 and 17.28 N·m, the motor torque must be 1.317 N·m. Today it would be 1.152. Also require fixed standing friction to equal the published back-drive torque.

### 2. "Sticky" is added to running friction instead of multiplying it

**Where:** `ease.py:43`, with `bench/runner.cpp:97` and `bench/plant.hpp:46`.

**What it does.** Breakaway friction is the push needed to start a stuck joint. `ease.py` passes `sticky × F ÷ ratio` as `static_nm`. The bench then adds the gear's running friction F to that number. Breakaway becomes (1 + sticky) × F.

It also uses the standard 17.28 N·m load, not the case's own load. Light loads get still more sticking.

**What it should do.** Pass only the extra part, (sticky - 1) × F ÷ ratio, using the case's own load.

**By hand.** Load 17.28 N·m, normal friction: F = 0.6086 + 0.1189 × 17.28 = 2.66 N·m. With sticky 1.3, breakaway should be 3.46 N·m. The bench uses 2.3 × 2.66 = 6.13 N·m. With sticky exactly 1 the line is skipped, so 1.0 gives 1.0 but 1.001 gives 2.0.

**Stored proof.** In `ease.json`, `check`, "searching for the slip", the 14:1 joint labelled sticky 1.001 stands at s = -1.63. The value s is the position in the friction band, so about -1.0 should be the lowest place it can hold. Another labelled 1.044 stands at -2.53. The corrected reading of the code allows -2.18 and -2.74, and both results fit inside it.

**What would move:**

- "Searching" averages 0.71 of the load. At a typical 15 N·m load and F of 2.25 N·m, the published mix gives (15 - 2.3 × 2.25) × 1.08 ÷ 15 = 0.71. Correct sticking gives (15 - 1.3 × 2.25) × 1.08 ÷ 15 = 0.87. So its cooling is overstated.
- Many searching runs did not finish because they had about twice as far to go at 4 N·m per second.
- "Eased to the load" had an easier job of holding still. An 8% low estimate asks friction for 1.4 N·m, against a weakest breakaway of 2.7 N·m when fixed. So holding should survive, but it is untested.
- Arrival jerks may have been exaggerated. The 2 mrad and 150 ms settings were tuned on these joints and need a new run.

**Confidence:** high.

**Test.** Hold a joint still, lower the motor torque slowly, and record where it breaks away. For sticky 1.0, 1.001, 1.3 and 1.6 at loads of 6, 17.28 and 24 N·m, the answer must be sticky × F within 5%, with no jump between 1.0 and 1.001.

### 3. Landings use a rigid gear, easing uses a springy one

**Where:** `plant.py:26` and `:59-60`; compare `studies/faults/joints.py:20`, stiffness 1,614 N·m/rad.

**What it does.** The motor's spinning mass is tied rigidly to leg length. A real gear winds up, so the foot stops first and the rotor later.

**By hand, hardest drop, 12:1, our rotor.** The inputs are row 209 of the pinned landing table: 121,750 N/m floor, 0.287 kg foot, 1.238 m/s at contact.

- Rotor seen at the foot: 4.157 kg. Tied to an 8 kg body: 4.157 × 8 ÷ 12.157 = 2.735 kg. With the foot: 3.02 kg.
- Rigid peak: 1.238 × √(121,750 × 3.02) = 751 N. Published: 746 N, so the code does what it says.
- Rigid gear torque: 746 × 2.735 ÷ 3.02 × 0.14 = 94.6 N·m. Published: 94.6.
- Gear spring at the foot: 1,614 ÷ 0.14² = 82,300 N/m. In series with the floor: 49,100 N/m.
- Force through the gear: 1.238 × √(49,100 × 2.735) = 454 N, or **64 N·m instead of 95**.

The foot's own first hit, about 230 N, comes earlier and only partly overlaps. The floor peak would be roughly 450 to 600 N.

**What would move.** All landing forces and gear torques fall. The gap between 12:1 and 15:1 shrinks in newtons, but 12:1 still lands softer. "Too weak for our 8 kg landing" needs another look for two gears:

- TG90 at 10:1: about 56 N·m against 78 momentary.
- PLE060 at 12:1: about 64 N·m against 65 peak.

This does not clear either gear.

**Confidence.** High on the omission. Low on size: 1,614 is borrowed from a cable stage, and `bench/joints.json` lists 243 to 21,762. At 21,762 the peak falls only about 5%. The page says landings have no play, but not that they have no gear spring.

**Test.** Add a gear spring between rotor and leg. A very stiff spring must return 746 N within 1%. At 1,614 N·m/rad, zero damping and no motor current, compare gear torque with the hand value above within 15%.

### 4. A soft foot keeps the bare floor's full damping

**Where:** `plant.py:24` and `:57`.

**What it does.** The floor and foot springs are combined in series, correctly. The floor's damper still acts on the full foot speed. In a series stack it should see only the floor's share of that speed.

**By hand, 12:1, 60 kN/m foot, same drop.** Combined spring: 40,190 N/m.

- The floor moves 60 ÷ (60 + 121.75) = 0.33 of the total. Its effective damping should be 38.1 × 0.33² = 4.2 N·s/m, not 38.1.
- Damping ratio: 0.055 in the code, about 0.006 when fixed.
- First-peak reduction: about 8% in the code, about 1% when fixed.

**What would move.** 428 N rises to about 460 N. At 30 kN/m, 332 N rises to roughly 370 N. Fewer soft landings would settle, so "all 20 landings still settle" is at risk. The conclusion that a soft foot helps more than a ratio change should survive. A real sole has damping of its own, which would pull the other way.

**Confidence:** high on the fault, medium on the size.

**Test.** Drop with a very hard floor, a 60 kN/m foot and a large floor damper. The peak must not depend on the damper. Today it would.

### 5. "0 of 240" counts joints that were never at risk

**Where:** `ease.py:72`, `:121` and `:129`; the page's easing table.

**What it does.** Each fleet is a quarter fast lifts, a quarter slow lifts, a quarter fast lowerings and a quarter slow lowerings. The score counts motors above 1.083 times the load.

**From the stored rows.** Without easing, 12 of 48 joints were over (seed 7101). Those are all 12 slow lifts. No other arrival exceeded the limit. So the 12:1 test has 60 joints at risk, not 240.

**By hand.** For zero failures in n trials, the 95% limit is about 3 ÷ n. That is 1.25% for 240 and **5% for 60**. The 15:1 test has only 12 slow lifts, so its limit is about 22%, using 1 - 0.05^(1/12).

**The limit is also partly built in.** The load estimate is drawn within 8%, and easing aims at that estimate. A joint that reaches its target ends at 1.08 at most, just inside 1.083. The test checks for early stops, not for estimate quality.

**A related sentence is too broad.** The page says a joint that stops after lifting rests near the top of its band. In the wider mix without easing, all 12 fast lifts ended at s = 0.09 or lower. All 12 slow lifts ended between 1.06 and 1.34. The rule fits slow lifts only.

**Confidence:** high.

**Test.** Report each arrival separately, with its own count and limit. Run at least 300 slow lifts to support a 1% claim.

### 6. Two scores hide movement and unsettled landings

**Where:** `ease.py:58-60`, `:78` and `:113`; `land.py:24`.

**Upward movement.** `sag_mrad` is positive downward and only its largest value is reported. `good` has no limit on a rise. In the wider mix, joint 5 (10:1, 244 N·m/rad, fast lift) reads **-35.3 mrad** with and without easing. The page's worst sag is 9.3 mrad.

The baseline is also taken 0.10 to 0.15 s after the command stops. That joint was still swinging then, at s = 2.49. So the figure mixes swing with settling. Easing did not cause it, but "good" still accepted it.

**Landings.** `land` returns whether the leg ran out of travel (`survived`), but `landing` drops that field. Forces are also frozen once travel runs out. No published row is affected: the longest stroke is 56 mm against 65 allowed. It matters for heavier bodies, which the page says did run out.

**The U15II.** The page gives its landing as 1,036 N. The stored row says only 12 of 20 settled, and the page does not.

**Confidence:** high.

**Test.** Feed the scorer a trace that rises 20 mrad: `good` must be false. Feed `landing` a 60 kg body: the result must report the drops that ran out of travel.

### 7. Torque can return slowly at very light loads

**Where:** `ease.c:37` and `:48`.

**What it does.** After a push, the removed torque returns at a rate set by the total torque before easing (`u_top`). If that total was near zero, the return is slow.

**By hand.** Load 0.5 N·m, stopped after lowering, friction 0.67 N·m. The motor starts at 0.5 - 0.67 = -0.17 N·m and easing adds 0.67. Return time: 5 ms × 0.67 ÷ 0.17 = 20 ms. At a start of 0.01 N·m it is about 0.3 s. At exactly zero it never finishes.

At the published 17.28 N·m the return takes about 1 ms, faster than the 5 ms stated. No published result moves. A swinging leg with little load could meet this.

**What it should do.** Set the rate from the torque removed, with a small floor.

**Confidence:** high on the code, low on importance.

**Test.** Call the law directly with a start torque of zero, then push. All torque must be back within the set time.

### 8. The second gear stage is charged about twice its source

**Where:** `parts.py:9`.

**What it does.** The note cites 98% for one stage and 97% for two. That supports 0.98 ÷ 0.97 = 1.0% more torque. The code adds 2.04%.

**By hand, 15:1, bad day, un-eased.** Friction share falls from 0.1189 to 0.1078. Motor torque falls from 1.507 to 1.481 N·m, or 1.7%. That is too small to cancel bug 1.

**Confidence:** medium. We used the code's own note and did not reopen the catalogue. Choosing 2% on purpose is defensible, but the note should say so.

**Test.** Derive the share from the two cited efficiencies and compare it with the stored value.

## Smaller points

- **"Winding heat" includes the drive.** `ease.py:59` uses 0.0271 Ω, of which the winding is 0.024. The page's 15.8 and 12.3 W are about 14.0 and 10.9 W in the winding.
- **Break loads are used as strength.** `sweep.py:72` lists a gear as buyable from its breaking load first, then its stop load. PLE060 passes the 70 N·m screen on its 88 N·m emergency figure, though its peak rating is 65.
- **Two sets of landings are stored.** `sweep.json` uses the project's lighter rotor (627 N at 12:1). The page's table uses the heavier one from `land.json` (746 N).
- **Servo evidence is wider than its table.** For XH540 after lowering, the middle 80% of s runs from -2.27 to -0.26. Values beyond -1 mean the fitted band is too narrow there. XM540 after lowering has two pauses only.

## Hidden assumptions

- **The command stands perfectly still.** Easing starts only if the command changes by less than one millionth of a radian for 150 ms (`ease.c:32`). A balancing robot changes its commands all the time, so easing might never start.
- **The load is constant.** It does not change with joint angle or time. A real leg's load does both.
- **The load is light to swing.** The bench uses 0.18 kg·m². A 17.28 N·m weight at 0.4 m is 4.4 kg, or 0.70 kg·m². Arrival swings would be slower and longer.
- **Gear friction is missing from landings.** By hand, the 11.9% load share adds about 3% to the 12:1 peak.
- **The leg's lever stays at about 0.14 m** through the whole stroke.
- **Landing control is tuned for 8 kg** and assumes that mass in its force (`plant.py:47`).
- **Cycloidal friction does not change with ratio**, though it was measured at 10:1.
- **The bad-day fleet was tried at 12:1 only.** The recommended 15:1 was never eased with the weak motor.

## Right, and checked by hand

- **Standing current and heat.** 12:1 expected gives 20.1 A against 23.95 A allowed, or 18.9%. Stored: 18.9%.
- **The heat limit formula** correctly includes resistance rising with temperature up to 110 °C.
- **Friction direction.** The bench's motor-side friction, seen at the joint, equals the study's band formula.
- **Reflected inertia.** 0.3 × 0.84 × 0.046² = 5.33e-4 kg·m², times 144 = 0.077.
- **Landing momentum.** The two-mass equations conserve it, and the peak matches by hand within 1% for our rotor and 2% for the project's.
- **Same results as the project.** The copied model gives 466, 627 and 762 N at 8, 12 and 16:1. The pinned project records give 465.9, 627.3 and 762.0.
- **Swaying heat.** √(L² + F²) is right if friction helps exactly half the time.
- **Planet count.** Three fit at 12:1 and two at 14:1 with a 12-tooth centre wheel.
- **Easing uses only signals a limb computer has:** its own command and two angle words. Its signs are right for loads in either direction, provided motor torque and load point the same way.
- **Motor settings match.** The bench uses the M8325s rotor, resistance and torque constant, not the default motor's.
- **Fresh random seeds** were kept apart from the tuning seeds.

## What to do next

1. Correct bugs 1 and 2 first. They touch the page's headline and its easing evidence.
2. Until then, read the 15:1 row as "needs easing or a cooler motor on a bad day".
3. Measure the torque to turn one unpowered M8325s, slowly and from rest. This decides bug 1.

**Experiment card**

- **Question:** does 15:1 stand for ever on a bad day without easing?
- **Why it matters:** it is the reason 15:1 is recommended first.
- **Method:** add motor drag to the standing check. Sweep it from 0 to 0.20 N·m at the motor.
- **Expected by hand:** the pass ends near 0.05 N·m, and the margin is -7% at 0.165.
- **Would change our minds:** measured drag at rest below 0.05 N·m, or proof that the gear figure already contains it.
- **Load:** light for the sweep, hardware for the drag. **Priority:** high.
