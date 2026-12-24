# Citation audit: reality

**The numbers from outside sources are copied correctly. Fifteen of 54 citations still need new wording.** Seven of those only point at places in BENCHDAY that have moved. Eight are about content, and one of them mislabels a published result.

| Checked | Right | Wrong or incomplete | Could not open |
|---:|---:|---:|---:|
| 54 | 39 | 15 (7 moved, 8 content) | 0 |

Checked on 2026-12-23, for [REPORT.md](../reality/REPORT.md) and [SOURCES.md](../reality/SOURCES.md). Paper work only: nothing was run or measured. One row is one source used for one claim, so a source can appear more than once.

**The three that matter most**
1. **Finding 7 names the wrong step.** The 4.98 mm model already has friction that depends on direction. What brought it to 2.27 mm was a separate limit for sticking, inside a different solver.
2. **Finding 6 leaves out the third robot.** The same table gives it 0.0 ms of delay.
3. **Withdrawn claim 6 goes too far.** The paper does contain a fair pair on the same kind of network: 0.0 without randomisation, 0.67 with it.

**How it was read.** *Text*: the document's own words. *Reader*: a page tool that answers questions about the page, which is weaker. *Hand*: we redid the sum.

- **Confidential marks:** none found in the brake sheet or in the seven papers read as text. Pages seen only through the reader were not searched for marks.
- **Private details and home paths:** none in the two files.
- **Links:** every outside address opened, except that the PMC page showed a browser check. The same article opened through Europe PMC. The local pages we looked up exist.

## Every citation

Rows 1 to 38 are in REPORT, 39 to 54 only in SOURCES.

| # | Where | Source | Claim | Read | Result |
|---:|---|---|---|---|---|
| 1 | Finding 1 | `guesses/rank.md` | 98, 145 and 208 mm; shares 60, 38 and 27% | text, hand | Right. The 208 mm row is in REVIEW, not rank.md; the method is the same |
| 2 | Finding 1 | mayr B.8981.EN p. 15, note 2 | 30% less above 100 °C | text | Right. It covers 100 to 120 °C |
| 3 | Finding 1 | mayr p. 15, note 3 | 4 N·m likely, not guaranteed | text | Right: "very likely to be reached" |
| 4 | Finding 2 | *Vehicles* 7(3), 101, Table 14 | 91.0, 100.0, 103.3, 101.0 m; 6.7 to 9.6% short | reader, hand | Right. Starting speeds were 52.7, 53.5, 53.8 and 52.7 km/h, so part of the raw spread is speed. The model accounts for that |
| 5 | Finding 2 | same, section 4.7 | Warm brake shoes suspected | reader | Right. The authors call it likely, not shown |
| 6 | Finding 2 | Rainbow Robotics manual | Spread 6.4% middle, 31% worst | reader, hand | Right. 21 rows, largest minus smallest over average; category 1 stops |
| 7 | Finding 3 | `guesses/mechanics.md` 14 | 11.4 and 15.6 A | text, hand | Right |
| 8 | Finding 3 | locked prediction file | 10.8 to 12.9 A; one machine 14.7 A | text | Right. Machine 139: 14.716 A |
| 9 | Finding 3 | BENCHDAY line 172 | 5 of 30 fell outside | text | **Moved and changed**, see A |
| 10 | Finding 3 | `predict.py` 43, VIRTUALJOINT 268 | Rule on wrong readings; range | text | Right |
| 11 | Finding 4 | Lee and others, 2019, "System Identification" results | 0.141 and 0.137 on a U8 | text | Right. The paper calls its current conversion equivalent to RMS, so do not compare these values with moteus figures |
| 12 | Finding 4 | 2202.12395, section 4.1 | 0.105 and 0.094 on an RI50 | text | Right. Stall test against back-EMF, 11.7% apart; drive is a moteus r4.5 |
| 13 | Finding 4 | `data.py` 39 | 0.6% scatter only | text | Right |
| 14 | Finding 4 | BENCHDAY line 63 | Passes 0.0755 to 0.0865 | text | **Moved**, see A |
| 15 | Finding 5 | `mpat.html` 2814, 2815, 2870 | Three motors give 0.8 to 2.5 N·m | text, hand | **Incomplete**, see B |
| 16 | Finding 5 | `guesses/mechanics.md` 5, `data.py` 33 | Fixed friction 0.61; no motor drag | text | Right |
| 17 | Finding 5 | BENCHDAY line 67 | Passes at most 1 N·m | text | **Moved and changed**, see A |
| 18 | Finding 6 | 2509.06342, Table 5 | 7.5 ms on two robots | reader | **Incomplete**, see C |
| 19 | Finding 6 | `joint/host.py` 6 | 0.3 ms | text | Right |
| 20 | Finding 7 | 2606.15997, Table II | 1.54 to 0.36, 1.89 to 0.38 N·m | text | Right. Hip and knee, slow steady motion, against calculated weight |
| 21 | Finding 7 | 2612.10060, Table I | 14.29, 4.98, 2.27, 2.08 mm | text | Numbers right, **labels wrong**, see D |
| 22 | Finding 7 | CALIBRATION | No network first | text | Right: line 37 puts physics first |
| 23 | Finding 8 | `joint/SPEC.md` | 102.9 mm | text | Right, line 95 |
| 24 | Finding 8 | none given | Gap of about 15% in the middle | text | **No citation**, see E |
| 25 | Finding 9 | Elite EC66 manual, p. 63 | 0.60 rad, 500 ms; power cut, brakes only | reader | Numbers right, **page missing**, see F |
| 26 | Finding 9 | Dietz and Verl, 2011 | Model did not match well yet | reader | Right: "still not satisfying" |
| 27 | Contradictions | VIRTUALJOINT 264 | No repeat spread | text | Right |
| 28 | Contradictions | EVIDENCE-MECHANICS 34; 2110.01562, III-D | Separate test: 0.28, then 0.061 N·m | text | **Half right**, see G |
| 29 | Contradictions | REALITY 115; 2509.06342, Table 5 | 5.3 against a fitted 4.3 to 5.5 | text; reader | Right |
| 30 | Design 1 | BENCHDAY line 10 | Empty the whole reach | text | **Moved**, see A |
| 31 | Design 2 | BENCHDAY | Turning brake closed twice | text | Right: steps 5 and 8, twice each |
| 32 | Finding 2 | BENCHDAY step 6 | The brake test | text | **Moved**, see A |
| 33 | After review | BENCHDAY step 5 | Measures rotor inertia | text | **Moved**, see A |
| 34 | Withdrawn 6 | 1710.06537, Table II | Zero-success row used another network | reader | **Misleading**, see H |
| 35 | Withdrawn 4 | 2410.16591, Table III | 24 and 30 samples | text | Right |
| 36 | Withdrawn 3 | ODrive forum 12829 | 35% less torque | reader, hand | Right. 100 A × 0.13 = 13.0 N·m, 8.4 measured. The thread itself never says 35% |
| 37 | Withdrawn 5 | `data.py` 22 to 39 | 0.6% is the drive's own error | text | Right. It only changes what the drive believes |
| 38 | Withdrawn 1 | *Vehicles* 7(3), 101, section 4.7 | Retuned for emergency stops | reader | Right |
| 39 | SOURCES | 2110.01562, Eq. 3 | No speed term, 0 to 300 deg/s | text | Right |
| 40 | SOURCES | 2612.10060, Table II | Friction as its own step | text | Right: 10.8, 6.4, 0.86 mm |
| 41 | SOURCES | 2309.16219, Table II | 11 to 56% | text, hand | Right, for the RDL-MD row against the model-based row |
| 42 | SOURCES | 2509.06342 | Gains during the fit not stated | reader | **Wrong for one robot**, see C |
| 43 | SOURCES | ODrive forum 13717 | 8.27 ÷ KV; loss unexplained | reader | Right |
| 44 | SOURCES | `mpat.html` | 1.5 × current² | text | Right, line 1901 |
| 45 | SOURCES | 1710.06537, Tables II, III | Supports withdrawn claim 6 | reader | Right as a pointer; the wording is row 34 |
| 46 | SOURCES | 2505.14266, Table 2 | 0.55, 0.76; 0.74, 1.17 | reader | Right |
| 47 | SOURCES | PMC9101979, section 6.4 | Detects the fault, no distance | reader | Right in sections 5 to 7. The very end was not read |
| 48 | SOURCES | mayr p. 18 | Switching times | text | Right. Size 80: 15 and 20 ms, mean values on a cold brake |
| 49 | SOURCES | BENCHDAY 10, 33, 63, 67, 172, 181 | Line list | text | **Moved**, see A |
| 50 | SOURCES | `predict.py` 21 | How a machine is read | text | Right |
| 51 | SOURCES | VIRTUALJOINT 297 | Hot brake not covered | text | Right |
| 52 | SOURCES | 2306.06525 | Seven-joint arm, simulation | reader | Right. Only three joints move |
| 53 | SOURCES | ABB IRB 1090 manual, p. 48 | Varies with brake and friction, no spread | reader | Right |
| 54 | SOURCES | ODrive forum on the M8325s | No drag, inertia or torque curve | reader | Right |

## Replacement wording

**A. BENCHDAY has moved (rows 9, 14, 17, 30, 32, 33, 49).** BENCHDAY was saved at 17:13, after the report at 17:04. It is not in Git, so we could not see the old lines. The report may have been right when written. Name the section as well as the line, because the page is still changing.

| Row | Replace | With |
|---:|---|---|
| 9 | "In rehearsal 5 of 30 healthy joints fell outside." and "BENCHDAY line 172" | "In rehearsal 4 of 29 healthy joints fell outside." and "BENCHDAY, *Against the locked prediction*, line 226" |
| 14 | "BENCHDAY line 63 passes 0.0755 to 0.0865" | "BENCHDAY line 79 passes 0.0755 to 0.0865" |
| 17 | "BENCHDAY line 67 passes at most 1 N·m" | "BENCHDAY line 83 passes 0.17 to 1.05 N·m" |
| 30 | "BENCHDAY line 10 already demands it" | "BENCHDAY line 12 already demands it" |
| 32 | "Affects: BENCHDAY step 6" | "Affects: BENCHDAY steps 5 and 8" |
| 33 | "BENCHDAY step 5 does" | "BENCHDAY step 7 does" |
| 49 | "10, 33, 63, 67, 172, 181" and "5 of 30 outside" | "12, 36, 39, 79, 83, 226" and "4 of 29 outside" |

In the contradictions table, "`topics/BENCHDAY.md` 63, 67" becomes "79, 83".

**B. Finding 5 (row 15).** The 0.8 N·m comes from a motor on line 2786, which is not cited. Two more motors in the same file scale lower, and the report does not say so.

> Value: three motors measured by the drive maker, scaled to ours by weight: 0.8 to 2.5 N·m at the joint. Two others in the same file, a gimbal motor and a hoverboard hub, give only 0.5 and 0.3. Our fixed gear friction is 0.61.
> Source: `vendor/moteus/docs/mpat.html` lines 2786, 2814, 2815, 2870; mechanics.md finding 5.

The title "it matters more than speed friction" can stay, but the size may also be below our gear friction.

**C. Finding 6 (rows 18, 42).** Table 5 lists a third robot with no delay.

> **6. Hidden delay was 7.5 ms on two real legged robots and zero on a third. Ours is 0.3 ms.**
> Value: 7.5 ms fitted on Tytan and ANYmal, 0.0 ms on Minimal. At our top speed 7.5 ms is 14 mm at the hand.

In SOURCES, replace "Its gains during the fit are not stated" with:

> Gains during the fit: 60 and 2 for Tytan; the maker's defaults, without numbers, for ANYmal; none found for Minimal (section 3.2.2)

**D. Finding 7 (row 21).** The table's caption says the 4.98 mm model fits "directional load friction". The text calls it a directional sliding law with a speed term. The 2.27 mm model adds sticking limits for each direction. The report's heading still holds: the first step, to 4.98, is the directional one.

> On a small arm, hand error was 14.29 mm without friction, 4.98 with sliding friction that depends on direction, load and speed, 2.27 after adding sticking limits and the authors' own solver, and 2.08 with a network ([2612.10060](https://arxiv.org/abs/2612.10060), Table I).

REVIEW lines 124 and 131 carry the same wrong label. **It also adds a point for our model:** the sticking limits and the solver together were worth another 2.7 mm there.

**E. Finding 8 (row 24).** Add the source:

> For the middle of the 40 machines the gap is about 15% and unexplained ([REVIEW](../reality/REVIEW.md), "Why the 5% agreement is weaker than it looks").

**F. Finding 9 (row 25).** Page 63 gives the numbers but does not define category 0. The glossary on page 59 does. The page tool lost the unit sign after 180, so "degrees" is our reading.

> Source: maker's manual, [p. 63](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=63) for the numbers and [p. 59](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=59) for the meaning of category 0.

**G. Contradictions, EVIDENCE-MECHANICS 34 (row 28).** The 0.28 comes from a separate test. The 0.061 does not: a second model was fitted to that same test.

> Says the AK80-9 authors name no separate test. They did: the first model missed a separate moving test by 0.28 N·m RMSE. Fitting inertia to that same test brought it to 0.061, so 0.061 is not a blind result ([2110.01562](https://arxiv.org/abs/2110.01562), section III-D)

**H. Withdrawn claim 6 (row 34).** The zero belongs to a network without memory. The paper trained the same network with randomisation too.

> 6. "0 successes without randomisation, against 0.89." The 0.89 used a network with memory. The fair pair, both without memory, is 0.0 in 10 real trials against 0.67 in 12.

## What this audit does not show

- **Reader rows could hide a detail.** A tool read those pages for us. The main ones are the railcar, the robot manuals, the 7.5 ms paper and the forum threads.
- **A right citation is not a right conclusion.** We checked what sources say, not whether they fit our joint.
- **The three detail files were not audited.** We opened actuators, robots and faults only to follow a claim.
