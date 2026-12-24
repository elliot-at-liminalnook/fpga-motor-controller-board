# Vote 2 on [holding-stop.md](holding-stop.md)

2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured. The other review was not opened.

## Result

- **Upheld: plan room for a stronger knee brake than the 4 N·m Cobot 80.** The case is stronger than the page says. With the real knee geometry a warm Cobot travels about 170 mm, not 62.
- **Upheld: ask mayr first.** The Lean 80 uses the same coil voltage and power as the Cobot 80, so the stop board output stays the same.
- **Missing: a stronger brake needs a stronger force flange.** The 100 N·m flange is overloaded by a strong Lean.
- **Not upheld: "plan the breaking-in for any brake" as a rule from the makers.** Both mayr manuals give the rated torque for new linings.

**Dynamic torque:** what a brake gives while it slips. **Static torque:** what it holds before it slips.

## Votes

| Finding or change | What it would change | Verdict | My own evidence |
|---|---|---|---|
| **Change 1, sum 1:** Cobot 80 has no reliable margin in a deep crouch | Knee brake | **Uphold with correction** | Sum repeated: 35 × 1.3 × 1.25 / 15 = 3.79 N·m. mayr's brake test leaflet lets the first factor be 1 to 1.3. With 1.0 the need is 2.92 N·m, and the Cobot passes up to 100 °C (3.2). So "no margin" follows from choosing 1.3, which is a sensible choice, not a maker's rule |
| **Sum 4:** a warm 4 N·m brake travels about twice as far as a 5.5 N·m one | The main reason for the change | **Uphold with correction** | The 25 mm is for a cold Lean, the 62 mm for a warm Cobot. Both warm, fixed lever: 62 against 30 mm. The fixed lever is the larger error, see the sum below |
| **Finding 6:** Lean 80 values | Brake to ask for | **Uphold** | mayr P.898000.V06, pp. 6, 8, 10: 5.5 N·m, +75 %, 0.57 kg, 650 J, and 60.6 W / 6.7 W for both types |
| **Sum 3:** Lean at +75 % gives 144 N·m, "margin is thin" | Force flange | **Uphold with correction** | 5.5 × 1.75 × 15 = 144. The [flange page](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm) gives 120 % safe and 150 % final overload. So 144 is past the *safe* limit of the 100 N·m size (120). The 200 N·m size has 240 and 300, and the page shows no extra charge. Its error in N·m doubles |
| **Finding 15:** ask for KEB S1 size 05 | Second brake to ask for | **Uphold with correction** | Both tables confirmed. The size numbers do not match between them: 56 mm is size 04 in the catalogue and 05 on the product page. Ask by torque and diameter, not by size number. No upper torque is given: 7.5 × 15 = 112 N·m is already near the flange's 120 |
| **Finding 7:** Kendrion Slim PM third, two conditions | Order of asking, supply voltage | **Uphold with correction** | Brochure p. 12 and ±10 % in both sister manuals confirmed. The breaking-in may be far longer than 60 turns: the PM line manual, Table 38/2, asks size 06 for 250 rpm for about 5 min. That is 1,250 motor turns, or 83 knee turns |
| **Sum 4, KEB and Kendrion rows** | Ranking by travel | **Not upheld as a ranking** | Their figures are static. Kendrion's sister manual (p. 48) says the slipping torque depends on speed. Only mayr states a dynamic torque: the full rated value up to 2,500 rpm (p. 10). Our knee is far below that: 0.5 / 0.212 × 15 = 35 rad/s = 338 rpm |
| **Sum 2:** no deep crouch on one leg | Motion rule | **Uphold** | 40 × 9.81 × 0.212 = 83 N·m, against 82.5 for a cold Lean and 74 for a warm one |
| **Change 2:** a hand release or service battery lead on every brake | Brake type, wiring | **Uphold with correction** | [US 9,662,261](https://patents.google.com/patent/US9662261B2/en) and the Pepper key page confirm the idea. A text search of the mayr Cobot and Lean manuals finds no hand release. So for these it must be a lead, and it must give 24 V and 2.5 A to open. An opened knee drops its load: support the robot first |
| **Change 3:** lock knees, do not assume all joints | A question only | **Uphold** | [K200574](https://fda.innolitics.com/device/K200574) says it for Ekso, [K173530](https://fda.innolitics.com/device/K173530) for Indego. No build change follows |
| **Change 4:** open loaded brakes one at a time, motor first | Start sequence | **Uphold, partly in place** | [STOPBOARD](../../topics/STOPBOARD.md) already opens one at a time, because its converter gives 3 A and one coil takes 2.5 A. EP 3212107 supports staggered and gradual opening. "Motor first" is our own rule: I did not find it in the part I read (100,000 of 246,000 characters) |
| **Change 5:** break in before the gear is fitted, for any brake; "no maker's text promises full torque without it" | Assembly order | **Not upheld for mayr, upheld for KEB and Kendrion** | mayr B.8981.EN and B.8982.EN, both section 10.2: the rated torque is valid for linings "in new condition". Running in *may* be needed, for example after long storage. For mayr, check the torque before the gear goes on, and run in only if it is low |
| **Finding 13:** test the brake before relying on it | Start test | **Uphold** | BfArM letter read as text: a small share of arm brakes may not hold when power goes off for a restart. Found in the maker's own tests, no injuries known. Our drive reset is a similar moment |
| **Finding 12:** two brakes over people | Second holder on the heavy arm | **Uphold** | [Columbus McKinnon](https://cmco.com/en-us/resources/blog/breaking-down-sqp22018-requirements): double brakes for D8+ and C1. [HOLDARM](../../topics/HOLDARM.md) already has the second holder |
| **Finding 8:** ATO 6 N·m for a cheap bench test | A purchase of $132.87 | **Uphold with correction** | Price, mass and times confirmed. It tests the bench and the method only. It says nothing about the Lean or KEB, so it cannot replace card C |
| **Finding 9:** hydraulic lock is study only | Nothing now | **Uphold** | According to PubMed, [DOI 10.1682/JRRD.2010.07.0135](https://doi.org/10.1682/jrrd.2010.07.0135): 71 N·m applied, zero torque at 77°, at least 180 ms to unlock under load, 0.85 kg of hydraulics |

Findings 1 to 5, 10, 11 and 14 change nothing that is built, so they get no separate vote.

## The travel sum, done again

**The page keeps the lever at 0.212 m while the knee folds. The lever grows, so a weak brake loses its margin on the way down.**

- *Model:* thigh and shin 0.35 m each, 16.8 kg per leg at the hip, foot flat, hip above the ankle. Hip height = 0.7 m × cos(half the knee bend).
- *Start:* knee bent 80°, sinking at 0.5 m/s, 32 ms until the grip. The body is then 21 mm lower and moves at 0.81 m/s.
- *Energy:* ½ × 16.8 × 0.81² = 5.6 J, plus 165 N times the further drop. The brake must absorb it: torque × change of knee angle.

| Brake at the knee | Page, fixed lever | Mine, growing lever |
|---|---:|---:|
| Cobot 80 warm, 54 N·m | 62 mm | **about 170 mm** |
| Cobot 80 cold, 60 N·m | 47 mm | about 82 mm |
| Lean 80 warm, 74 N·m | not given | about 42 mm |
| Lean 80 cold, 82.5 N·m | 25 mm | about 33 mm |

Check for the warm Cobot: the half bend goes from 42.6° to 60.3°, so the knee turns 0.617 rad. 54 × 0.617 = 33.3 J. The drop is 168 mm: 5.6 + 165 × 0.168 = 33.3 J.

- **The warm Cobot barely stops.** At the end the load is about 50 N·m against 54.
- *Left out:* gear friction, which helps, rotor inertia, knee end stops, and any help from hip and ankle. This is an estimate.
- *Confidence:* medium for the order, low for the 170 mm, because so little torque is left over.

## What to change on the page

1. Add to change 1: with a Lean or KEB, use the 200 N·m flange, or show that the 100 N·m one survives.
2. Compare brakes at the same temperature, and let the lever grow in sum 4.
3. Limit change 5 to KEB and Kendrion. For mayr, write "check the torque first".
4. In card A, ask KEB for the maximum torque and the dynamic torque too, by diameter.
5. In card E, start from the 80° crouch and include the warm Cobot (3.6 N·m).

## Not checked

- The dynamic torque of KEB S1 and Kendrion Slim PM: not found in the documents opened.
- The maximum torque of KEB S1 05: not on either table.
- WHOLELEG's 0.212 m. My simple geometry gives 0.35 × sin 40° = 0.225 m at 80°, so my load starts 6 % higher.
- KEB's and ATO's web pages, the patents and the index pages were read through a summarising reader.
