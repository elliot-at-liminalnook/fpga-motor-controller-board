# What the legs really need

**Torque is the problem, not speed.** Leg joints push hard while nearly still and turn fast while carrying little. On a bad day our 15:1 joint gives about 62 N·m, for 3 s at most. Stairs may ask 58 to 94.

**Eight cells stay the provisional choice, with a thin margin.** The knee has about 4 to 13% speed to spare on stairs, not "at least 50%". The ankle may miss its fastest swing by about 3%.

**Our own walk has never been logged with torque and speed together.** That matters most.

Written 2026-12-23. Hand sums from reading; nothing was built or measured. "By eye" means read from a graph, to 10 or 20%. Details: [walking](walking.md), [recovery](recovery.md), [choice](choice.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ, use this page.

**Terms.** *Bad day:* motor 10% weak, 30% more winding resistance, double gear friction, battery nearly empty. *Swing:* the foot is in the air. *Rotor:* the motor's spinning part. *RMS:* the average that sets motor heat.

## What it changes in our design

Estimates, not requirements, for 43.5 kg:

| Joint | Carrying weight | Swinging |
|---|---|---|
| Knee | 58 to 94 N·m at 0 to 2.5 rad/s | up to 25 N·m at 9 to 11 rad/s |
| Hip pitch | 45 to 85 at 0 to 2.5 | about 20 at 3 to 5 |
| Hip roll | 50 to 95 at 0 to 1 | small |
| Ankle pitch | 45 to 85 at 0 to 2.5 | under 10 at up to 13 |

1. **Use this list in place of "34.6 N·m at 12 rad/s"** (findings 1, 2).
2. **Do not promise stairs or a hard catching step** with this motor (2, 4).
3. **Check hip roll heat before buying leg motors** (5).
4. **Give legs their own overspeed rule on the stop board** (6).

Keep 15:1. Buy no pack.

## Findings

**1. A real robot's joints are fast only when lightly loaded.**
- *Value:* Adam Lite, 60 kg, 15 cm steps. Knee -129.4 to 46.1 N·m, up to 11.2 rad/s; ankle up to 13.3 rad/s. By eye, the knee's peak torque comes near 0.5 rad/s, with about 15 N·m at top speed.
- *Source:* [arXiv 2509.12858](https://arxiv.org/pdf/2509.12858), Fig. 9, p. 6.
- *Type:* hardware log; torque method unstated.
- *Confidence:* high for ranges, medium for pairs, low for scaling.
- *Affects:* `NEEDS.md`, `LEGRATIO.md`.

**2. Stairs may need more torque than we have, in either style.**
- *Quick:* Adam Lite, 129 × 43.5 / 60 = 94 N·m, about half a second per step.
- *Slow:* TORO, 76.4 kg, 18 cm steps. Its knee reached 78% of 130 N·m, or 58 for us. The plot labels suggest 92%, or 68. Its front leg stayed near peak roughly 10 s per step, by eye. Our motor's peak is rated for 3 s.
- *Source:* [Henze 2019](https://elib.dlr.de/127671/1/icra_2019_henze.pdf), III-B, Fig. 8; [TORO](https://elib.dlr.de/94529/1/TORO_Humanoids2014_FinalSubmission_copyright.pdf), Table I; [ODrive](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html).
- *Type:* logged on hardware, scaled by mass only. *Confidence:* medium; posture matters too.
- *Affects:* `NEEDS.md`, `LEGRATIO.md`.

**3. Eight cells are enough at the knee, narrowly, and not shown at the ankle.**
- *Knee:* at 11 N·m eight cells reach about 12.7 rad/s on a bad day: 13% above 11.2. A straight-line sum gives 5%; a guessed 9% for our shorter leg leaves 4%.
- *Ankle:* 10 N·m scales to 7. Eight cells reach about 12.9 rad/s against 13.3, **3% short**. Nine have 9% to spare.
- *Source:* curve in [choice](choice.md), points from finding 1.
- *Type:* estimate. *Confidence:* medium for the knee, low for the ankle.
- *Affects:* `battery-FINAL.md`, `PACKAGE.md`.

**4. A hard catching step fails on torque first.**
- *Value:* a man's knee went from -12.6 to +13.8 rad/s in 140 ms, peaking near 296 rad/s². Our rotor, 0.122 kg·m² at the joint, needs 36 N·m for that. The leg needs 46. **Together 82 against 62.** With a lighter rotor, 67.
- At its top speed, 14 rad/s, eight cells also miss by 5%; nine pass by 7%.
- *Source:* [Madigan 2006](https://stacks.cdc.gov/view/cdc/185808/cdc_185808_DS1.pdf), Fig. 3, p. 191; `studies/legratio/points.csv`.
- *Type:* one measured trial by eye, plus an estimated rotor. *Confidence:* medium. A robot could step differently.
- *Affects:* `battery-FINAL.md`.

**5. Hip roll may overheat on a long walk.**
- *Value:* Adam Lite's hip roll RMS is about 45 N·m, or 33 scaled. Our simulated walk gave 24.4. Our joint holds 25 with 3% to spare on an expected day, before the motor drag that study left out.
- *Source:* finding 1; `STEPPING.md` 220; `LEGRATIO.md` 74; [gear review](../code-studies/legratio-REVIEW.md).
- *Type:* hand sum and our simulation. *Confidence:* medium that it could, low that it will.
- *Affects:* `ROBOTPACK.md`, `LEGRATIO.md`.

**6. A flat 10 rad/s trip does not suit legs.**
- *Value:* the board trips after two readings above 10. Real stairs reached 11.2 and 13.3. The catching step stays above 10 for about 60 ms, twice.
- *Source:* `joint/outside/boards.py` 26; findings 1, 4.
- *Type:* code reading against published motion. *Confidence:* high that it would trip, low on a new limit.
- *Affects:* `boards.py`, `STOPBOARD.md`.

**7. The ankle can brake harder than the knee in a landing.**
- *Value:* a 0.21 m drop on one leg scales to 726 W at the ankle, 640 at the knee. Our clamp assumes 647. Losses help, so that bound is unproven, not broken.
- *Source:* [PMC2465350](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/), Tables 2, 3.
- *Type:* measured on people, scaled. *Confidence:* medium for power, low that our robot lands so.
- *Affects:* `PACKAGE.md` 49.

**8. The 60 A setting blocks our fast crouch on a bad day.**
- *Value:* 53.6 N·m needs about 67 A; 60 A gives about 48.
- *Source:* `studies/robotpack/results/gear.json`; `PACKAGE.md` 136.
- *Type:* our simulation plus hand sum. *Confidence:* medium; torque lost at high current is unmeasured.
- *Affects:* `PACKAGE.md`.

## Contradictions with our pages

| File, line | It says | We found |
|---|---|---|
| `library/debates/battery-FINAL.md` 22 | At least 53% spare speed | Built on human knees. Use 4 to 13%. The vote can stand without it |
| `library/debates/battery-VERDICT2.md` 45 | One top speed, 10 rad/s | Limit loaded speed, not swing |
| `library/debates/battery-VERDICT.md` 3 | Eight if legs stay below 9 rad/s | Torque must be part of the test |
| `topics/LEGRATIO.md` 78 | Knee under 4 rad/s | True for crouches only |
| `topics/PACKAGE.md` 21 | Only 9 cells pass every bad day | True for the invented 12 rad/s job |
| `topics/NEEDS.md` 165 | 34.6 N·m for 0.2 s, up to 12 rad/s | Wrong shape; a placeholder |

## What remains unknown

- Torque and speed together in our own runs, or in any real 35 to 55 kg robot (about 25 searches).
- M8325s torque at 60 to 80 A, and its rotor inertia.
- How large a shove the robot must survive. The owner decides.

## Experiment cards

**1. Log the pairs.** What do our joints really do, for cells and ratio? *Method:* rerun a walk, crouch and landing; save torque, speed and current every 1 ms. *By hand:* knee 60 to 75 N·m below 2 rad/s. *Changes our minds:* over 35 N·m above 10 rad/s. Heavy, high priority.

**2. One 15 cm step.** Can our knee afford any posture, so that stairs stay possible? *Method:* still-pose sum over knee angle, lean and holding time. *By hand:* under 60 N·m only with the knee within 14 cm of the load line. *Changes our minds:* no such pose. Light, high.

**3. Hip roll heat.** Does this motor survive ten minutes of walking? *Method:* stored torque into the winding model, with drag. *By hand:* 24 to 33 N·m RMS against 25. *Changes our minds:* under 100 °C on a bad day. Light, high.

**4. Overspeed rule.** Which limit spares a good step and stops a runaway? A false trip causes a fall. *Method:* feed both to the board's program at 10, 15 and 20 rad/s. *By hand:* 10 trips, 20 does not. *Changes our minds:* a runaway caught only by the flat limit. Light, high.

## What changed after review

**Withdrawn**
- "At least 50% speed to spare."
- "A catching step decides the cell count."
- "Full, nine is slower." Only if the pack hardly sags.
- "640 W matches 647 W" as support for the clamp.
- "Published legs are built faster than ours." TORO's knee tops out at 3.1 rad/s.

**Fixed**
- Stairs: 58 to 94 N·m, not "94".
- "Robots need twice a person's knee torque": only some.
- G1 knee: 111 N·m when pushing, not 139.
- Rotor torque added to the catching step.

**Objections rejected or limited**
- *"0.31 kg·m² has no source."* It has: `joint/outside/data.py` 21 gives 0.18 + 5.69e-4 × 15² = 0.31.
- *"TORO climbs with less torque."* True for the peak, but held far longer.
- *"HRP-4 is contrary evidence."* Limited: it prints no joint torque, and its supply first cut out in the hardest knee phase.
