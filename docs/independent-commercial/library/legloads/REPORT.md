# What the legs really need

**Torque is the problem, not speed.** Leg joints push hard while nearly still and turn fast while carrying little. On a bad day our 15:1 joint gives about 62 N·m for 3 s, or 48 at its 60 A setting. Stairs may ask 58 to 94.

**Eight cells stay the provisional choice, with a thin margin.** The knee has about -3 to +13% speed to spare on a bad day. The ankle is about level, not shown either way.

**Our own walk has never been logged with torque and speed together. That matters most.**

Written and corrected 2026-12-23. Hand sums only; nothing was built or measured. "By eye" means read from a graph, to 10 or 20%. Details: [votes](SECOND.md), [walking](walking.md), [recovery](recovery.md), [choice](choice.md), [review](REVIEW.md), [sources](SOURCES.md). This page overrides them.

**Terms.** *Bad day:* motor 10% weak, 30% more winding resistance, double gear friction, battery nearly empty. *Rotor:* the motor's spinning part. *RMS:* the average that sets motor heat.

## What it changes in our design

Estimates for 43.5 kg, not requirements. RMS is from our simulated 12:1 walk.

| Joint | Carrying weight | Foot in the air | From | RMS |
|---|---|---|---|---:|
| Knee | 58 to 94 N·m at 0 to 2.5 rad/s, for 0.5 to 10 s | up to 25 N·m at 9 to 11 rad/s | Findings 1, 2 | 29.9 |
| Hip pitch | 45 to 85 at 0 to 2.5 | about 20 at 3 to 5 | Adam Lite, people | 5.3 |
| Hip roll | 50 to 95 at 0 to 1 | small | Our walk, Adam Lite | 24.4 |
| Ankle pitch | 45 to 85 at 0 to 2.5 | under 10 at up to 13, probably braking | People, Adam Lite | 14.4 |

Other durations are unknown. Hip roll may be only 40 to 55 N·m on our narrow hips; that is undecided.

1. **Put this list beside "34.6 N·m at 12 rad/s", not in its place** (finding 1). That line holds the steady 17.3 N·m.
2. **Say: do not expect it to climb stairs or catch a hard stumble** (2, 4).
3. **Check the heat of all heavy joints, knee first,** within the existing heat check (5).
4. **Give each leg joint its own overspeed limit,** chosen with its path limit (6). No board change today.
5. **Slow the half-second crouch** (8).

Keep 15:1 and 60 A. Buy no pack.

## Findings

**1. A real robot's joints are fast only when lightly loaded.**
- *Value:* Adam Lite, 60 kg, 15 cm steps. Knee -129.4 to 46.1 N·m, up to 11.2 rad/s; ankle up to 13.3 rad/s. By eye, the knee's peak torque comes near 0.5 rad/s, with about 15 N·m at top speed.
- *Source:* [arXiv 2509.12858](https://arxiv.org/pdf/2509.12858), Fig. 9, p. 6.
- *Type:* hardware log; torque method unstated.
- *Confidence:* high for ranges, medium for pairs, low for scaling.
- *Affects:* `NEEDS.md` 165.

**2. Stairs may need more torque than we have, in either style.**
- *Quick:* Adam Lite, 129 × 43.5 / 60 = 94 N·m, about half a second per step.
- *Slow:* TORO, 76.4 kg, 18 cm steps, with a toe push-off. Its knee reached 78% of 130 N·m, or 58 for us. The plot labels suggest 92%, or 68. Its front leg stayed near peak roughly 10 s per step, by eye. Without the push-off, the authors simulate 96%.
- *Ours:* the motor is rated 80 A for 3 s, or 60 A continuous with forced air. We estimate 60 N·m at 60 A on an expected day, 48 on a bad one.
- *Source:* [Henze 2019](https://elib.dlr.de/127671/1/icra_2019_henze.pdf), III-B, Fig. 8; [TORO](https://elib.dlr.de/94529/1/TORO_Humanoids2014_FinalSubmission_copyright.pdf), Table I; [ODrive](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html).
- *Type:* logged on hardware, scaled by mass only. *Confidence:* medium.
- *Affects:* `RECOMMENDATION.md` 30.

**3. Eight cells are narrowly enough at the knee, and not shown at the ankle.**

| Knee, bad day | Reach, rad/s | Need | Room |
|---|---:|---:|---:|
| 11 N·m | 12.7 | 11.2 | +13% |
| 25 N·m, shorter leg (guessed 9%) | 11.9 | 12.2 | -3% |
| Same, pack "empty" at 3.1 V a cell | 12.8 | 12.2 | +5% |

- *Ankle:* eight cells drive 7 N·m to about 12.9 rad/s, against 13.3. But the fastest points look like braking, which is easier. The 3.1 V rule gives about +4%.
- *Source:* [choice](choice.md), finding 1, [votes](SECOND.md).
- *Type:* estimate. *Confidence:* medium for the knee, low for the ankle: the paper states no sign rule.
- *Affects:* `battery-FINAL.md` 22, `CONFLICTS.md` 238.

**4. A hard catching step probably fails on torque first.**
- *Value:* a man's knee went from -12.6 to +13.8 rad/s in 140 ms, which we work out as a peak near 296 rad/s². Our rotor, 0.122 kg·m² at the joint, needs 36 N·m for that. The leg needs 46, using the group's mean mass.
- *Compared at the motor:* 16% short on a bad day at 80 A. With a lighter rotor, or on an expected day, it is a tie. At 60 A it falls short.
- At its top speed, 14 rad/s, eight cells miss by 5%; nine pass by 7%.
- *Source:* [Madigan 2006](https://stacks.cdc.gov/view/cdc/185808/cdc_185808_DS1.pdf), Fig. 3, p. 191; `studies/legratio/points.csv`; [review 2](SECOND-2.md).
- *Type:* one measured trial by eye, plus an estimated rotor. *Confidence:* medium.
- *Affects:* `RECOMMENDATION.md` 30.

**5. Heavy joints may run hot on a long walk, the knee first.**
- *Value:* our simulated walk gave 29.9 N·m RMS at the knee and 24.4 at hip roll, for the worst robot at 12:1. Adam Lite's hip roll scales to 33, on stairs.
- *Limit:* our joint holds 25 with 3% to spare on an expected day, standing still. Turning, one reviewer estimates 34, or 23.6 on a bad day.
- *Source:* finding 1; `STEPPING.md` 215 to 223; `LEGRATIO.md` 74; [review 2](SECOND-2.md).
- *Type:* hand sum and our simulation. *Confidence:* medium that it could, low that it will. *Affects:* `LEGRATIO.md`.

**6. A flat 10 rad/s trip does not suit legs.**
- *Value:* the board trips after two readings above 10. Real stairs reached 13.3. The catching step stays above 10 for about 60 ms, twice.
- *No new number has evidence.* Eight cells drive at most about 20 rad/s, so a flat 20 would miss a powered runaway. 15 is a trial value.
- *Cautions:* the 0.10 rad path limit may stop a walking leg first; nobody has run it. The 10 rad/s value also filters bad angle readings.
- *Source:* `joint/outside/boards.py` 26 (limit), `joint/outside/part.c` 7 (two readings in a row), `studies/watcher/watcher.c` 34; findings 1, 4.
- *Type:* code reading against published motion. *Confidence:* high that it would trip, low on a new limit.
- *Affects:* `boards.py`, `part.c`, `STOPBOARD.md`.

**7. The ankle can brake harder than the knee in a landing.**
- *Value:* a 0.21 m drop, landing on both feet, scales to 726 W at each ankle and 640 W at each knee. Our clamp assumes 647 W for each heavy joint. Losses help, so that bound is unproven, not broken. One leg alone should be harder; the study did not measure it.
- *Source:* [PMC2465350](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/), methods, Tables 2, 3.
- *Type:* measured motion of people, calculated power, scaled by us. Page-reading tool. *Confidence:* medium for power, low that our robot lands so.
- *Affects:* a note at `PACKAGE.md` 49; no clamp change.

**8. The 60 A setting is too low for our fast crouch on a bad day.**
- *Value:* the plan asks for 53.6 N·m, which needs about 67 A; 60 A gives about 48. A one-second crouch asks 38.9.
- *Source:* `studies/robotpack/results/gear.json`.
- *Type:* our simulation plus hand sum. *Confidence:* medium; torque lost at high current is unmeasured.
- *Affects:* `PACKAGE.md` 136: "just above the bad-day burst" is false here.

## Other contradictions with our pages

| File, line | It says | We found |
|---|---|---|
| `library/debates/battery-VERDICT2.md` 45 | One top speed, 10 rad/s | Limit loaded speed, not swing. The drive setting is undecided |
| `topics/LEGRATIO.md` 78 | Knee under 4 rad/s | True for crouches only |
| `topics/PACKAGE.md` 21 | Only 9 cells pass every bad day | True for the invented 12 rad/s job |

## What remains unknown

- Torque and speed together in our own runs, or in any real 35 to 55 kg robot (25 searches).
- M8325s torque at 60 to 80 A, and its rotor inertia.
- How large a shove the robot must survive.

## Experiment cards

**1. Log the pairs.** What do our joints really do? *Method:* rerun a walk, crouch and landing; save torque, speed and current every 1 ms. *By hand:* knee 60 to 75 N·m below 2 rad/s. *Changes our minds:* over 35 N·m above 10 rad/s. Heavy, high priority.

**2. One 15 cm step.** Can our knee afford any posture? *Method:* still-pose sum over knee angle, lean and holding time. *By hand:* under 60 N·m only with the knee within 14 cm of the load line. *Changes our minds:* no such pose. Light, high.

**3. Heat, knee first.** Do the heavy joints survive ten minutes of walking? *Method:* stored torque into the winding model, with drag and the motor turning. *By hand:* 24 to 33 N·m RMS against 34 expected, 23.6 bad day. *Changes our minds:* under 100 °C on a bad day. Light, high.

**4. Overspeed and path limits.** Which spare a good step and stop a runaway? *Method:* feed both to the board's program at 10 and 15 rad/s, and against the ordered speed, with the 0.10 rad path limit on. *By hand:* 10 trips. *Changes our minds:* a runaway caught only by the flat limit. Light, high.

## What changed after review

**Fallen**
- "At least 50% speed to spare", and later "4 to 13%". Now -3 to +13%.
- "The ankle misses its fastest swing by 3%." Now about level, not shown.
- "Use the joint list in place of 34.6 N·m at 12 rad/s." Now beside it.
- A heat gate for hip roll alone. The knee is hotter, and a gate exists.
- A flat limit of 20 rad/s for legs.
- Raising 60 A to about 70 A, from [choice](choice.md).
- Any clamp change from finding 7, and "640 W matches 647 W" as support.
- "Together 82 against 62" in finding 4. It mixed torque before and after the gear.
- "A catching step decides the cell count."
- "Full, nine is slower." Only if the pack hardly sags.
- "Published legs are built faster than ours." TORO's knee tops out at 3.1 rad/s.

**Fixed earlier**
- Stairs: 58 to 94 N·m, not "94".
- "Robots need twice a person's knee torque": only some.
- G1 knee: 111 N·m when pushing, not 139.
- Rotor torque added to the catching step.

**Objections rejected or limited**
- *"0.31 kg·m² has no source."* It has: `joint/outside/data.py` 21 gives 0.18 + 5.69e-4 × 15² = 0.31.
- *"TORO climbs with less torque."* True for the peak, but held far longer.
- *"HRP-4 is contrary evidence."* Limited: it prints no joint torque, and its supply first cut out in the hardest knee phase.

## Corrected after the citation audit

From the [audit](../audit/legloads.md). All four fixes were accepted, none rejected.

- **Finding 7:** people landed on both feet, with one foot measured. "On one leg" was wrong. Rechecked in the paper's methods through a page reader. Also fixed in [recovery](recovery.md), [REVIEW](REVIEW.md) and SOURCES.
- **Finding 6:** the two-reading count is now cited to `part.c` 7. Rechecked in the code.
- **SOURCES, `ROBOTPACK.md` 167:** a false quotation was replaced by what the page says. Rechecked.
- **SOURCES, `PACKAGE.md` 151:** the wrong label was removed. Rechecked.
- **Clearer wording, all five suggestions taken:** our own sum for 296 rad/s²; the group's mean mass (71.3 kg, rechecked); the worst robot at 12:1; "the plan asks for"; and TORO's toe push-off (rechecked).
- **Confidential sources:** a text search of this folder found none cited, so nothing was deleted. The nine-cell 135 mΩ in REVIEW comes from the cell maker's public product sheet.
- **Not rechecked:** points read by eye from graphs. They rest on the auditor and the reviewers.
