# Simulation against reality: report

**No published test tells us how far our simulated stops are from real ones. Do not use any simulated stop distance as clear space.** The locked 81 to 114 mm is a spread between made-up machines. Load at the hand and a hot brake give 195 to 208 mm by hand. If the brake fails, the arm falls all the way.

- **The brake and the load decide the stop, not the drive.** Nothing here changes what to buy.
- **One line of our locked prediction can fail a healthy joint:** the holding current.

Corrected 2026-12-23. No code was run, nothing measured. "Ours" means simulation or hand sum. Votes are from [three second opinions](SECOND.md); a change needs two. [Sources](SOURCES.md).

## Changes that stand

| # | Change | Votes | Affects |
|---:|---|---:|---|
| 1 | **Read the holding current both ways.** Lift to 0.3 rad, read. Lift to 0.4, lower to 0.3, read. The average gives the load, half the difference the friction | 3 | BENCHDAY step 9 |
| 2 | **Spin the bare motor first** and subtract its drag. Do not just widen the friction mark | 3 | BENCHDAY |
| 3 | **Ten brake closings cool, ten warm, on the brake alone.** Warm it on purpose. Record temperature and slipping torque | 3 (place: 2) | Card A |
| 4 | **Second virtual joint: load at the hand first.** Then torque per ampere ±10%, added motor drag 0 to 2.5 N·m. Keep the locked file | Load 2, others 3 | `data.py`, card D |
| 5 | **Plan a gentler stop for it:** about 60 rad/s². By hand, 100 needs 73 A; the limit is 60 A | 2 | `host.py` line 6 |
| 6 | **Two readings outside do not prove the model wrong.** Ten independent 90% ranges accuse a right model 26% of the time | 2 | `judge.py`, `predict.py` |
| 7 | **Say under the prediction table that no simulated distance is clear space** | 2 | `VIRTUALJOINT.md` |

**Fallen:**
- Widening the torque-per-ampere mark: it hides weak magnets.
- Delay in every machine: one stress case is enough.
- "Expect 7 to 10% drift": a railcar does not predict our brake.
- A cobot stop as a yardstick: its figures do not fit together.
- "Empty the whole reach" as new. [BENCHDAY](../../topics/BENCHDAY.md) line 12 already demands it.

## Findings

**1. Our stop distance depends most on inputs nobody has measured.**
- Value, ours by hand, drive frozen at 4.7 rad/s, hand at 0.4 m:

| Load and brake | Friction grows with load (our model) | Friction fixed | Share before full grip |
|---|---:|---:|---:|
| Locked example (0.308 kg·m²), 4 N·m brake | 96 mm | 98 mm | about 60% |
| 4.4 kg at the hand (0.833 kg·m²), 4 N·m | 137 mm | 145 mm | about 40% |
| Same, brake above 100 °C (2.8 N·m), stress case | 195 mm | 208 mm | about 28% |

- Source: [SECOND-2](SECOND-2.md), [REVIEW](REVIEW.md); mayr B.8981.EN p. 15 for −30% and for 4 N·m being likely but not guaranteed.
- Type: estimate. Confidence: high for the sums, low for reality.
- Affects: VIRTUALJOINT, `data.py`.

**2. The same stop can differ between tries. No source gives the size for our brake.**
- Railcar, emergency stops from about 50 km/h: 91.0, 100.0, 103.3 and 101.0 m. The model matched the first and came out 6.7 to 9.6% short on the others. The authors suspect warm brake shoes but measured no temperature.
- Robot arms, motor-controlled stops, three tries each: spread 6.4% in the middle case, 31% at worst.
- Our ten stops add under 1 °C.
- Source: [*Vehicles* 7(3), 101](https://www.mdpi.com/2624-8921/7/3/101), Table 14, section 4.7; [Rainbow Robotics manual](https://rainbowrobotics.github.io/rb_cobot_docs/manual/appendix/stopping_time_distance).
- Type: measured; maker's specification. Confidence: medium there, low for us.
- Affects: BENCHDAY steps 5 and 8, card A.

**3. A healthy joint can hold the same load at 11.4 or 15.6 A.**
- Value, ours by hand, 0.3 rad above level: (16.51 ∓ 2.57) N·m ÷ 1.225 N·m/A. Lowered: 11.4 A. Lifted: 15.6 A. About 12 and 15 A are likelier.
- The locked range is 10.8 to 12.9 A. One of its own 40 machines read 14.7 A. In rehearsal 4 of 29 healthy joints fell outside.
- Source: [mechanics.md](../guesses/mechanics.md) finding 14; the locked file; BENCHDAY, *Against the locked prediction*, line 226.
- Type: estimate and our simulation. Confidence: high for the band.
- Affects: `predict.py` line 43, VIRTUALJOINT line 268.

**4. Two test methods for torque per ampere differ by 3 to 12%. Our bench uses neither.**
- Torque test against voltage test: 0.141 and 0.137 N·m/A on a U8; 0.105 and 0.094 on an RI50.
- The kit reads a power balance, so this gap does not prove a healthy motor would fail.
- The pass mark, 0.0755 to 0.0865 (BENCHDAY line 79), is lopsided: about 7% below the label passes, only 2% above.
- **Unit trap:** some listings appear to use RMS amperes. moteus and ODrive use peak amperes (1.41 times larger).
- Source: [Lee](https://par.nsf.gov/servlets/purl/10297861); [2202.12395](https://arxiv.org/abs/2202.12395), section 4.1.
- Type: measured. Confidence: medium, two motors.
- Affects: `data.py` line 39.

**5. The motor's own drag is missing. Its size is unknown.**
- Value: seven motors measured by the drive maker, scaled to ours by weight. Three give 0.8 to 2.5 N·m at the joint, four give 0.1 to 0.5. The closest in size gives 2.5. Our fixed gear friction is 0.61 and already contains some motor drag.
- Speed part, closest motor: 0.001829 × 15² ÷ 2π = 0.07 N·m·s/rad. **0 to 0.2** is a fair range.
- Source: `vendor/moteus/docs/mpat.html` lines 2786, 2814, 2815, 2842, 2870, 2896, 2925, 2952.
- Type: maker's measurement, our scaling. Confidence: medium that it exists, low on size.
- Affects: `data.py` line 33. BENCHDAY line 83 passes 0.17 to 1.05 N·m; with 0.8 added a healthy joint reads 1.4.

**6. Hidden delay was 7.5 ms on two real legged robots and zero on a third. Ours is 0.3 ms.**
- Value: 7.5 ms fitted on Tytan and ANYmal, 0.0 ms on Minimal. At our top speed 7.5 ms is 14 mm at the hand.
- A late order does not lengthen a frozen-drive stop.
- Source: [2509.06342](https://arxiv.org/html/2509.06342v1), Table 5.
- Type: fit to measurements. Confidence: high there, low for us.
- Affects: `host.py` line 6, as a stress case.

**7. Friction with direction removes most of the error on slow geared joints.**
- 1.54 to 0.36 N·m and 1.89 to 0.38 N·m ([2606.15997](https://arxiv.org/abs/2606.15997), Table II).
- On a small arm, hand error was 14.29 mm without friction, 4.98 with sliding friction that depends on direction, load and speed, 2.27 after adding sticking limits and the authors' own solver, and 2.08 with a network ([2612.10060](https://arxiv.org/abs/2612.10060), Table I).
- Type: measured. Confidence: high for those joints. None is a 15:1 planetary.
- Supports our friction law, and "no network first" in [CALIBRATION](../../CALIBRATION.md).

**8. Our hand sum and our simulator agree within 5 to 7% on the same nominal machine.**
- 98 or 96 mm by hand, 102.9 simulated (`joint/SPEC.md`). For the middle of the 40 machines the gap is about 15% and unexplained ([REVIEW](REVIEW.md), "Why the 5% agreement is weaker than it looks").
- Type: estimate against our simulation. Confidence: medium.
- Affects: card E.

**9. The nearest published robot study got the general behaviour right, but not yet a good match.**
- An industrial arm; the abstract gives no number.
- Source: [Dietz and Verl, 2011](https://search.isc.ac/inventory/49/3414969.htm).
- Type: authors' judgement, abstract only. Confidence: medium.
- Affects: VIRTUALJOINT.

## Contradictions with our pages

| Page and line | Problem |
|---|---|
| `VIRTUALJOINT.md` 264, 268 | No repeat spread in the ranges; holding current covers one way of arriving |
| `EVIDENCE-MECHANICS.md` 34 | Says the AK80-9 authors name no separate test. They did: the first model missed a separate moving test by 0.28 N·m RMSE. Fitting inertia to that same test brought it to 0.061, so 0.061 is not a blind result ([2110.01562](https://arxiv.org/abs/2110.01562), section III-D) |
| `REALITY.md` 115 | Damping of 5.3 on ANYmal "may" be units. Another team fitted 4.3 to 5.5 there. Undecided |

## What remains unknown

- Real delay, torque and spread of a small spring brake.
- Any blind test of a planetary joint on moteus or ODrive (none found, search cut short).
- Whether the 100 N·m flange survives a strong brake with the load at the hand (about 102 N·m by hand).

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

Nobody within reach, ever. Order: C, A, D; B comes last.

| Card | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A. Brake alone** | Motor, brake, guarded flywheel (8e-4 kg·m²), 70 rad/s; change 3 | 2.6 rad in all; 2.8 with 4 N·m | Delay over 32 ms, torque under 4 N·m, spread over 10% | Hardware, 1 |
| **B. Both ways** | Change 1, ten times each | 12 and 15 A | Gap under 1 or over 7 A | Hardware, 1 |
| **C. Bare motor** | Drag current; torque per ampere by listing, spinning and weighed lever | Up to 2.0 A of drag; 1.66 N·m at 20 A peak | Over 5% apart | Hardware, 1 |
| **D. Second prediction** | Changes 4 and 5, hot and slow brake, one delay case; new name | 137 mm at 4 N·m, 195 hot | Hot case under 150 mm | Heavy, 2 |
| **E. Sum or simulator** | Put the 40 stored machines into the hand sum | 5 to 15% short | Over 15% on several | Light, 2 |

## Corrected after the citation audit

Each correction in the [audit](../audit/reality.md) was checked at its source on 2026-12-23.

- **Applied:** BENCHDAY lines and steps (page saved 17:13); third robot in finding 6; labels in finding 7; source in finding 8; the AK80-9 row.
- **Changed, finding 5:** the audit named two weaker motors. The file holds four, down to 0.1 N·m.
- **Rejected in part, finding 9:** neither manual page says "brakes only". The cobot was removed, because the change resting on it fell.
- **Withdrawn since the first version:** a railcar model "failing" on brake stops (it was retuned for them); 145 mm as clear space; "35% less torque" as a motor fault (perhaps units); "memory" on the cycloidal gear (24 against 30 samples); 0.6% as a spread between motors; and "0 successes without randomisation, against 0.89". The 0.89 used a network with memory. The fair pair, both without memory, is 0.0 in 10 real trials against 0.67 in 12 ([1710.06537](https://ar5iv.labs.arxiv.org/html/1710.06537), Table II).
- **Confidential sources:** a word search of this folder found none.
