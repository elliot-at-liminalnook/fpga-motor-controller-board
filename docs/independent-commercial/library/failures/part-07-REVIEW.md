# Review of part 7: drive processor, firmware and saved settings

**The main advice stands: compare every drive's settings with a stored file before a brake opens. But the top simulation card would mislead as written.** It names the wrong rule, assumes the drive lets go when it does not, and overlooks that our simulated board is blind for the first 0.15 s.

Desk review of [part 7](part-07.md), 2026-12-23. Nothing was run. Everything is code reading or a hand sum, unless it is marked as a stored result of our simulation. File names without a folder are in `independent/commercial/joint/`.

Words: the **board** is the stop board. The **watcher** is its motion program (`../studies/watcher/watcher.c`). The **speed rule** acts at 1.5 rad/s beyond the order. The **cross rule** acts when motor and joint angle differ by 0.065 rad in two answers running. **Armed** means the board has begun to obey its motion rules.

## Corrections

### 1. A reversed drive is caught by the cross rule, not the speed rule

- **The speed limit is hardly reached.** Part 7 leaves out the drive's own damping. With it (stiffness 400 N·m/rad, inertia 0.308 kg·m², damping ratio 0.7, sag 34.6 ÷ 400 = 0.086 rad) the speed peaks near **1.43 rad/s** after 31 ms. The limit is 1.5. Friction lowers it further. Other machines may pass it.
- **If the speed rule does act, it does not switch the drive off.** The drive reports its torque reversed too. The watcher then sees a drive that resists the motion, and chooses "hold": brake closed, drive left on (`watcher.c`, the `WT_FAST` line). Part 7 assumes the drive lets go.
- **The cross rule does the work.** Joint and motor angle part at twice the travel, so 0.065 rad is reached after 0.0325 rad, at about 32 ms. Two answers are needed: about 35 ms. This rule resets the drive at once.
- **New sum for a level arm with matching zeros:**
  - At 35 ms: 0.037 rad, 1.41 rad/s.
  - Until the brake grips, 28 ms: 1.41 × 0.028 + ½ × 56 × 0.028² = 0.061 rad. Speed 2.98 rad/s.
  - Stopping: 2.98² ÷ (2 × 139) = 0.032 rad.
  - Total 0.130 rad = **52 mm**. Part 7 has 49 mm. The size survives, the reason does not.
- **Confidence:** high on the code, medium on the sum. **Affects:** `cases/faults.py`, the future card.

### 2. Our simulated board is blind at the start

- **Two delays.** The watcher obeys nothing until 0.15 s after power-up (last lines of `wt_step`). The board also ignores it until 20 ms of good health pulses with the brake coil on (`outside/boards.py`, `ARM_S`). The simulated brake opens at 30 ms, and at once (`host.py`, `outside/brake.py`, `squeezed`).
- **A stored result shows it.** "Joint angle sensor slipped otherwise while off" was noticed after 151 ms on all 16 machines.
- **So any "at start" fault gets about 121 ms of free motion in today's model.** With matching zeros the reversed joint has settled near 0.086 rad by then. Add the fall and the stop: 0.12 rad = 47 mm. That is close to 49 mm by accident.
- **Real hardware may differ.** The maker gives 70 ms for this brake to open, longer than the 20 ms. Whether the 0.15 s has passed by then is not written in STOPBOARD. **It should be: no brake opens before the watcher is armed.**
- **Confidence:** high. **Affects:** `outside/boards.py`, topics/STOPBOARD.md.

### 3. The start angle decides the result

- The robot computer rounds to whole motor turns. A reversed drive therefore starts with a mismatch that depends on the angle, exactly like a swapped address.
- By hand, for the 14 jobs that faults are drawn from:

| Start angle, rad | Mismatch, rad | Cross rule sees it | Jobs |
|---:|---:|---|---:|
| ±0.5 | 0.162 | Yes | 5 |
| 0.3 | 0.181 | Yes | 3 |
| −1.4 | 0.132 | Yes | 1 |
| ±0.4 | 0.038 | No | 2 |
| 0.2 | 0.019 | No | 3 |

- **In today's model a "yes" is worse, because it comes too late.** From 0.3 rad the drive pulls the joint 0.18 rad the wrong way, plus 0.08 rad sag, before the board is armed. With fall and stop that is roughly 0.29 rad = **about 120 mm**. This passes part 7's own "over 100 mm" line.
- **On a board that is armed first, a "yes" costs 0 mm.**
- **One command can hide the mismatch.** moteus can set its position to the *nearest* matching turn or *exactly* (`fw/moteus_controller.cc:818-827`). "Exactly" wipes the evidence. STOPBOARD step 4 does not say which one to use. Use "nearest", and refuse to start if the rest is over 0.065 rad.
- **Confidence:** high on the table, medium on the 120 mm.

### 4. Other rows of the table

| Row | Part 7 says | Correction |
|---:|---|---|
| 7 | A wrong setting is noticed "once the arm moves" | A ratio wrong by 5% is probably never noticed. It gives 0.05 × angle, and 0.065 rad needs 1.3 rad from zero. At 20% it takes 0.33 rad |
| 8 | Our lost wires are noticed in 20 ms | Right. The start test also opens the stop wire and looks for the pulses. The current check and the permission on the bus have no such test |
| 10 | Cross rule finds 69% of swaps | 69% is per joint. At least one of the two joints objects in 1 − 0.31² = **90%** of swaps, if the turn is set by "nearest" |
| 13 | Loop goes on, bus lost 6% to 20% of the time | **Not after a start.** Pulses gone and no answer for 3 ms: the board resets the drive and never lets it go by itself (`walk.py`, `rules`). Only a loop *before* the brake opens remains, and "each drive answers" tests that |
| 14 | Planted in motion, not at start | Two rows do plant a wrong stored zero at start, on the joint side. See below |

- **"Wrong voltage that the program believes" is listed as covered. It was not tested** at level 1 (stored result: 16 runs "not tested").
- **F3 cites line 596 for the reversal.** That line serves only the mode without an angle sensor. Lines 610 and 907 carry the claim.

## What part 7 missed

1. **The worst settings failure is already in our results.** A joint zero that is wrong by one motor turn at power-up was noticed on **0 of 16** machines, and the hand stood up to 187 mm off its path. A wrongly stored zero looks the same. Comparing settings finds it only if the zero is in the compared file.
2. **The stored file itself can be wrong.** If one file both writes and checks the drive, a file made for another joint passes every comparison. The small-motion test must be judged without it, for example by a person's mark on the joint or a stop.
3. **NaN never equals NaN.** Our set-up stores NaN on purpose for the position bounds (`image/chip.py:58`). A plain number comparison would fail every healthy drive, and somebody would then switch the check off. Compare the text, or treat NaN as a value.
4. **A second settings group can fall back to defaults: `servopos`.** Its default bounds are −0.01 and +0.01 turn (`fw/bldc_servo_structs.h:784`), against NaN in our set-up. Outside them a position order gives fault 39, which the board sees. This one is loud and safe. It is no reason for a simulation.
5. **The board has settings per joint too:** gear ratio, limits, which plug is which joint. The start test checks only a checksum of the limits. Add the joint's name and ratio to it. "Limits far too large" is in the list, "limits of another joint" is not.

## Where the comparison belongs

STOPBOARD's power-up order gives one good place: after step 4 (reset released, drive answers), before step 5 (brakes open). Earlier the drive is in reset and cannot answer.

## Final list worth simulating

Common to all: hold the brake closed until the watcher is armed, and use the brake model that needs 70 ms to open (`squeezed=False`). Then run once more as the model is today, to show the difference.

| Order | Fault | Question | Expected by hand | Would change our minds | Load |
|---:|---|---|---|---|---|
| 1 | **Direction reversed**, orders and answers, torque included | Which rule acts, and when is the drive off? | Start angles with mismatch: 0 mm. Without: cross rule at about 35 ms, 35 to 65 mm. As the model is today: 47 to 120 mm | Any unnoticed machine, or the speed rule acts first on most | Light |
| 2 | **Ratio wrong by 5% and 20%** | How small an error stays hidden? | 5%: nobody notices. 20%: cross rule after 0.33 rad from zero | 5% is noticed | Light |
| 3 | **Two addresses swapped**, three-joint model | Does a swap reach motion? | 90% found before motion. The rest about 57 mm (part 7's sum, not redone) | More than 1 in 10 reach motion | Light |
| 4 | **`servo` group at defaults** | Does quiet work hide it? | Nobody notices. About 7.5 mm error, swing at 3.4 Hz | The swing trips a rule on most machines | Light |

Parts [11](part-11.md) and [12](part-12.md) also ask for swapped joints, and part 12 for a mirrored joint. Run each once, for all parts.

**Take off the list:**
- **A protection silently off:** the [layer test](../../topics/VIRTUALJOINT.md#which-layers-earn-their-place) already answers it. Needed is a start test, not a run.
- **Restart loop:** the board ends it, see row 13.
- **Same crash in many drives:** the robot runs with every brake closing (45 of 76 stepping robots fell) come close. Three joints on one branch add little by hand.
- **Save cut short, in the joint model:** 0 mm by hand. The emulator card in the [service review](../patches/service.md) is the useful one. It is heavy, so it waits.

## What this does not show

- Whether a real moteus with a reversed setting behaves as read here.
- The other hand sums of part 7, its web sources and its saved ST documents. They were not opened again.
- How often any of this happens. The scores in part 7 remain judgement.
