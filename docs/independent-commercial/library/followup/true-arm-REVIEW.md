# Review of "True arms"

**The main result stands: with a weight at the hand, a frozen stop at top speed is about 27 % longer. The best single estimate is about 125 mm instead of 98. The 133 mm at the top of the page's range does not belong to a middle machine.**

**Three things must change before the page is used:**

1. **The shoulder row uses a brake that our shoulder does not have.** The page brakes arm B with 60 to 78 N·m. Our parts list gives the shoulder about 14 N·m. By hand, that brake cannot hold this arm level, so the arm slips.
2. **Bench arm A may overload the 100 N·m force flange in a frozen stop.** By hand the gear peaks near 116 N·m with the weakest brake and near 150 with a middling one. The flange is safe to 120 and has its last limit at 150.
3. **The warning about the scoring rule (finding 8) is mostly wrong.** The code accepts a ringing arm before it reaches the 100 ms rule.

Written 2026-12-23. All sums are by hand, no program was run, nothing was built or measured. "The page" is [true-arm.md](true-arm.md).

## Verdicts

| Finding | Verdict | In one line |
|---|---|---|
| 1. Frozen stop 27 to 35 % longer | **Upheld, range too wide upward** | Middle about 125 mm; 35 % is for the weakest brake only |
| 2. Sign changes near 2 rad/s | **Upheld** | Sum repeated. The reason given for the extra 4 mm at rest is wrong |
| 3. Our shoulder is harder than the bench | **Upheld for the body, wrong for the brake** | 14 N·m, not 60 to 78 |
| 4. The load resembles a standing knee | **Upheld with corrections** | Knee bent 38°, not 34°; its distances are lower values, not upper |
| 5. "71 to 106 mm" mixes two errors | **Upheld** | Both sums repeated |
| 6. Planned stop asks for too much torque | **Conclusion upheld, mechanism wrong** | The robot computer never orders the 89 N·m |
| 7. Gear and flange loaded harder | **Upheld, and understated** | The frozen stop is the worse case |
| 8. Scoring rule too short | **Mostly refuted** | An earlier test in the same function answers first |
| 9. A published arm agrees | **Upheld, and strengthened** | A second robot agrees, and simple mechanics rules out 0.10 m |

## 1. Frozen stop at top speed

**The formula is right.** We derived it again from the two sides of the gear and got the same c, a and d for the model and arms A, B and C1.

| | Page, mm (middling / weakest brake) | Ours, mm |
|---|---:|---:|
| Model | 95 / 108 | 94.6 / 108 |
| A | 121 / 146 | 120.6 / 146 |
| B | 216 / 271 | 216 / 271 |
| C1 | 91 / 104 | 91 / not repeated |

**The scaling is the weak step.** The page multiplies the simulated middle, 98 mm, by 1.27 and by 1.35. The 1.35 comes from the 60 N·m brake. The simulated middle belongs to a brake near 78 N·m. So the matching result is 98 × 1.27 = **125 mm**.

**A second route agrees.** The stiff sum leaves out the twist of the gear. We estimated what the twist adds, by energy:

- Model: gear torque goes from 8.1 to 57 N·m. The hand gains about 6 mm.
- Arm A: gear torque goes from 3.5 to 77 N·m. The hand gains about 7 mm.

The two are nearly equal. So the gap to the simulation (98 − 95 = 3 mm) should be added, not multiplied. That gives 121 + 3 = 124, or 125 with the extra millimetre.

- Evidence type: estimate. Confidence: medium. Only one load was ever simulated.
- Still true: 125 mm lies outside the locked range of 81 to 114.
- For the silent computer the same reasoning gives about 157 to 160 mm, inside the page's 157 to 166.

## 2. Where the sign changes

**Upheld.** At 2.0 rad/s we get 41.0 mm for the model and 40.8 for A. The gear twist adds a similar amount to both, so the crossing should stay near 2.

**The reason given for the extra 4 mm at rest is wrong.** The page says the hand drops further because the gear's twist "unwinds". When the motor lets go, the rotor runs ahead and the twist falls. That does not lower the arm. Once the brake holds, the twist is back at 17.28 ÷ 1614 and adds nothing to the resting place. The extra is an **overshoot**: the arm swings through after the brake grips.

- By hand for the model: about 8 mm of rotor travel plus about 6.5 mm of swing, 14.5 in all. The simulation says 14.3.
- By hand for A: about 4 plus up to 6, so **about 9 to 10 mm**. The page says 8.
- Confidence: medium. The swing sum has no damping.

## 3. The shoulder

**The body is right.** We checked every row of the table against `studies/robotpack/pack.py` 51 to 56 and got the same 2.016 kg·m and 0.976 kg·m².

**The joint is wrong.** The stop distances assume the leg's brake, 4 N·m × 15.

- [PACKAGE](../../topics/PACKAGE.md) 28 gives the shoulder about **14 N·m**. [ROBOTPACK](../../topics/ROBOTPACK.md) 43 and 139 chose it for a load of 12.5 N·m.
- Arm B, straight and level with 1 kg, loads the joint with 19.8 N·m.
- Friction helps the brake. It can hold a load of (14 + 0.609) ÷ 0.881 = **16.6 N·m**.
- 19.8 is more than 16.6. A level arm would slide until about 33° below level, where cos = 16.6 ÷ 19.8 = 0.84. It would pass that point, because it is moving.

So the 216 to 271 mm is too kind for the brake we list. It is right only if the shoulder gets the leg's 60 N·m brake. **This is a gap in our parts list, not only on this page.** The 14 N·m was tested in one posture and not with the arm straight out.

- The motor choice is not at fault: PACKAGE 23 puts the M8325s and the x1 at a shoulder that holds 1 kg.
- `pack.py` itself still gives the shoulder the smaller motor by default (`HEAVY` lists only leg joints).
- Evidence type: code and page reading, then a sum. Confidence: high for the holding sum, given the drawn masses.
- Affects: PACKAGE 28, ROBOTPACK 43 and 139, finding 3 and its "2.6 rad/s" limit.

## 4. The standing knee

**The inertia is right.** We rebuilt 0.632 + 0.273 + 0.039 = 0.944, and 0.236 after dividing by 4.

**Two corrections:**

- **The 17.28 N·m is not all at the knee.** The page's sum gives the torque of the whole folding motion, ankle included. It says so itself: 32 + 3 = 35. For 17.28 N·m at the knee alone, the half angle needs sin = 17.28 ÷ 53.55 = 0.323. The knee is then bent about **38°**, not 34°.
- **C2's distances are not upper values.** The page says its largest distances are upper values, because an arm below level is pulled less. A folding knee does the opposite: its load grows with the sine of the half angle. Over the 14° of the stop it rises from sin 17.2° = 0.296 to sin 24.3° = 0.412, or 39 %. So the 14.2 / 16.5° are too low.

The headline "our load is close to a standing knee" is fair for torque and inertia at one instant. It is not a reason to keep the old tables for knees, and the page rightly says to use the whole-leg study.

## 5. The published 71 to 106 mm

**Upheld.** With 17.6 kg at 0.10 m, a 37.8 N·m brake, 32 ms and 6.2 rad/s we get 71 mm past the path (page: 69). For arm A we get 206 mm with a level load, and less when the falling angle is counted, which fits the page's 180 to 205. With 60 N·m we get 60 mm, the same.

One caution. The hand sum gives 69 to 71 where the worst simulated machine gave 106. The same gap could apply to the "about 60". So "about the same" is not shown.

## 6. The planned stop

**The torque sums are right.** We get 89.3 N·m for A at 100 rad/s², 69.7 N·m from the motor at 60 A and 50 °C, and 74 and 54 rad/s² for A and B.

**But nobody orders 89 N·m.** In `joint/host.py`, `orders()`, a halted plan sends the slowing path with an acceleration of **zero**. The torque sent ahead then covers only gravity. The braking comes from the position and speed errors that build up.

We followed that, with stiffness 400 N·m/rad and damping ratio 0.7. The brake grips 30 ms after the stop. The drive is reset at 45 ms (`limits.json`, `brake_to_reset_ms`).

| | Model | Arm A |
|---|---:|---:|
| Travel at 30 ms, rad | 0.122 | 0.129 |
| Speed at 30 ms, rad/s | 3.0 | 3.5 |
| Torque the drive then wants, N·m | 48 | 77, so it is at its limit |
| Stiff-gear total, mm | 54 | 68 |
| Scaled to the simulated 65 mm | 65 | **about 79 to 82** |

This lands inside the page's 76 to 87. **Two different routes agree, so the range is better supported than the page claims.**

- It holds only if the drive's damping is retuned for the new arm. `outside/data.py` computes it from the fixed `J_LINK`. Changing only the load would leave the damping ratio near 0.43, and the arm would swing more.
- **A cheaper cure appears:** send the deceleration torque ahead after a halt. No one has tried it. See card 2.

**One table entry is too low.** "Fast up" in 0.3 s is given as 63 A for A and 81 A for B. Those figures leave out the motor's loss of torque at high current, which the page includes elsewhere. With it we get about **67 and 91 A**. The conclusion, over 60 A, is unchanged.

## 7. Gear and flange

**Upheld, but the page looks at the milder case.** When the brake grips, the gear torque swings to about twice its steady change. A check on the one simulated case:

- Model, 60 N·m brake: from 8.1 to a steady 45.7, so the peak is 8.1 + 2 × 37.6 = **83 N·m**. `PARTS.md` 20 reports 84 from simulation.

The same sum for arm A, frozen at 4.7 rad/s:

| Brake at the joint | Steady, N·m | Peak, N·m | Flange: 100 rated, 120 safe, 150 last |
|---:|---:|---:|---|
| 60 | 60 | **about 116** | over its rating |
| 78 | 77 | **about 150** | at its last limit |
| 105 (strongest the maker allows) | 102 | over 150 | beyond it; the sum is not valid here, because the rotor stops early |

- The guess register reached the same warning by another way: 180 N·m with the strongest brake.
- The gear kit's 5:1 stage broke at 240 N·m in the maker's standing test (`PARTS.md` 11), so the flange is the weak part.
- **The page's advice to build bench arm A therefore needs a bigger flange, a lower test speed, or a stop on the bench.** The page does not say this.
- Evidence type: estimate; flange limits are a vendor's. Confidence: medium. It matches one simulated case.
- Affects: `PARTS.md` 13 and 20, [BENCHDAY](../../topics/BENCHDAY.md).

## 8. The scoring rule

**The sums are right, the consequence is not.** The arm does swing in 131 ms, longer than the 100 ms window. But `_still()` in `joint/cases/scoring.py` first asks another question: is the arm no further from the held motor shaft than play and gear twist allow? If yes, it returns "still" at once. The comment says the arm may still ring.

A swinging arm A on a held shaft passes that test. The twist is taken from the gear torque itself, so it cancels. The gear's damping leaves an error of about 0.95 × 2 ÷ 1614 = 0.001 rad, against 0.005 allowed.

- The 100 ms rule is reached only when the first test fails, for instance with a broken coupling. A falling arm should fail there anyway.
- Longer runs are still sensible, because the shaft itself must be quiet for 50 ms.
- Evidence type: code reading. Confidence: high.

## 9. Published arms

**The H1 numbers are right.** We read the same file and got 0.765 kg·m, 0.305 kg·m² and 0.40 m. The shin gave 7.1 N·m and 0.23 kg·m².

**A second robot agrees.** The page had looked at only one. From the maker's [G1 model file](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/g1_description/g1_29dof.urdf), for a straight, level arm with its rubber hand:

- 3.5 kg, 0.67 kg·m (6.6 N·m), 0.20 kg·m². The ratio is **0.30 m**.
- The sum is ours. The shoulder axis was taken as level, although the file tilts it by 16°. The file was read through a page summary.

**Mechanics makes the point stronger than examples do.** Inertia is never less than mass × (balance distance)². So inertia divided by weight moment is never less than the balance distance itself. Our model's 0.10 m therefore needs a balance point within 0.10 m of the joint. No arm with weight near a hand at 0.4 m has that. A counterweight does not help: it lowers the moment and raises the inertia.

## The table of other pages

We opened these lines and repeated the sum:

| Row | Verdict |
|---|---|
| NEEDS 55: 32 and 42 mm become 10 and 13 | Fits, as an estimate |
| **NEEDS 5 and 146: 9.8 ms becomes about 18** | **Wrong gear.** 9.8 ms is for 8:1. At the 15:1 we now suggest, the page's own source gives 8.7 ms. Scaled: 8.7 × √(0.83 ÷ 0.308) = **about 14 ms** |
| PROTECTION 65: 76 becomes 23 rad/s² | Fits at 8:1. At 15:1 our formula gives 20 |
| RESETSTOP 134: roughly double, about a third | Fits: we get 86° and 164° from 12 rad/s, and 1.8° and 0.7° from rest |
| REVEINJOINT 53: 13 mm becomes about 8 | About 9 to 10 by our sum |
| USEIT: 102 becomes about 138 | Fits for the weakest brake |

Not checked: WATCHER, FAULTWIRE, HOLDARM, CAPSTONE and STATUS rows.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | 1. Does the flange survive arm A? | 2. Send the slowing torque ahead | 3. Shoulder brake with the arm straight out |
|---|---|---|---|
| Question | What is the peak gear torque in a frozen stop with 0.70 kg·m²? | Does a halted plan stop shorter if it also sends its deceleration? | Does a 14 N·m brake hold 1 kg with the arm level and straight? |
| Why | The bench arm could break the sensor it is meant to use | It might win back part of the longer planned stop, in software only | The parts list may be too weak there |
| Method | Arm A, brakes of 60, 78 and 105 N·m, log `j0.gear` | Arm A and the model, `a` = −100 rad/s² or the arm's limit instead of 0 in `orders()` | Arm B, shoulder drive frozen while holding still and at 2 rad/s, brakes of 14, 20, 25 and 60 N·m |
| Expected by hand | 116, about 150, over 150 N·m | Model: a few mm shorter. A: little gain, because the motor is already at 60 A | 14 slips to at least 33° below level. The brake must give over 0.881 × 19.8 − 0.6 = 16.8 N·m to hold at all |
| Would change our minds | Under 100 N·m with the 78 N·m brake | A gets over 10 mm shorter | 14 holds |
| Load, priority | light, 1 | light, 2 | light, 1 |

## What this review does not cover

- No simulation was run, so the 125 mm and the flange peaks remain hand sums.
- The twist and swing sums leave out play and damping.
- We opened the cited lines of `spec.py`, `sim.py` and `data.py`, but none of the stored result files.
- The two robot files give the maker's masses. How the maker got them is unknown.

## Sources opened

| Source | Used for |
|---|---|
| `independent/commercial/joint/`: `outside/data.py`, `outside/brake.py`, `outside/sensors.py` (header), `outside/PARTS.md` (lines), `outside/boards.py` (lines), `host.py`, `load.py`, `core.py` (lines), `predict.py`, `cases/scoring.py`, `cases/work.py` | Inputs, control, scoring |
| `studies/robotpack/pack.py`, `studies/guardpack/sim.py` and `again.py`, `studies/package/spec.py`, `studies/stopspec/limits.json`, `openstack/twin/__init__.py` (parts of each) | Masses, brakes, delays, gear damping |
| [PACKAGE](../../topics/PACKAGE.md), [ROBOTPACK](../../topics/ROBOTPACK.md), [NEEDS](../../topics/NEEDS.md), [RESETSTOP](../../topics/RESETSTOP.md), [WHOLELEG](../../topics/WHOLELEG.md), [USEIT](../../topics/USEIT.md), [REVEINJOINT](../../topics/REVEINJOINT.md), [GUARDPACK](../../topics/GUARDPACK.md), [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), [PROTECTION](../../PROTECTION.md) (cited lines) | Published values |
| [Mechanics page of the guess register](../guesses/mechanics.md), findings 13 and 14 | Earlier flange estimate |
| [H1](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/h1_description/urdf/h1.urdf) and [G1](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/g1_description/g1_29dof.urdf) model files | Published arms |
