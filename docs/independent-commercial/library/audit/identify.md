# Citation audit: identify

**The numbers are copied correctly. Six of 63 citations need new wording: four point at the wrong place, one leaves out a result, and one says more than its source.** None changes the advice.

| Checked | Right | Wrong or incomplete | Could not open |
|---:|---:|---:|---:|
| 63 | 57 | 6 | 0 |

Checked on 2026-12-23, for [REPORT.md](../identify/REPORT.md) and [SOURCES.md](../identify/SOURCES.md). Paper work only: nothing was run or measured. One row is one source used for one claim, so a source can appear more than once.

**The three that matter most**
1. **Finding 7 links the wrong page.** The word "provisional" is not in pull request 151. It is in the team's guide, which only SOURCES links.
2. **Finding 1 leaves out a robot.** PACE fitted 7.5 ms on two robots and 0.0 ms on the third. The number is in Table 5, not in Eq. 1.
3. **One SOURCES row says "one friction model" for two robots.** The passage says only that the method worked on both without retuning.

**How it was read.** *Text*: the document's own words. *Reader*: a page tool that answers questions about the page, which is weaker. *Hand*: we redid the sum.

- **Confidential marks:** none seen. We searched the text of the Panda supplement, 1802.06246, ActuatorTwin and both maxon documents. The other documents were not searched for marks. PACE prints "?" for motor data its authors may not disclose; our pages use none of those.
- **Private details and home paths:** none found in the two files.
- **Quotes:** no outside quote is over 15 words.
- **Links:** every outside source opened, some arXiv papers in their PDF or HTML version instead of the linked summary page. Every local link exists.

## Every citation

Paths start at `independent/commercial/` unless they name a page. Rows 1 to 37 are in REPORT, 38 to 63 only in SOURCES.

| # | Where | Source | Claim | Read | Result |
|---:|---|---|---|---|---|
| 1 | Words | `joint/outside/data.py` 21 | Rotor 0.128 kg·m² after the gear | text, hand | Right. 5.688e-4 × 225 = 0.12798 |
| 2 | Finding 1 | Our sum, gains from `data.py` 21, 31 | 0.048 (38%), 1.2, 0.023 (18%); gains 400 and 15.5 | text, hand | Right. 1.4 × √(400 × 0.308) = 15.5; both signs hold for slow motion |
| 3 | Finding 1 | PACE, Eq. 1 | Its 7.5 ms sits on the order | reader | **Incomplete.** The place of the delay is right. The value is in Table 5, and the third robot has 0.0 ms |
| 4 | Finding 1 | ActuatorTwin, III-B | Measures delay first | text | Right. Delay comes from a resting joint's answer to a step |
| 5 | Finding 1 | `robots.md` card 1 | The card this affects | text | Right |
| 6 | Finding 1 | `studies/benchday/fits.py`, `mechanics` | The kit fits measured current | text | Right |
| 7 | Finding 2 | PACE, Table 5 | 76, 77, 51, 39 × 10⁻³ | reader | Right. They are ANYmal's four forward hips. Its sideways hips agree better, 74 to 89. The table prints the unit as kg m³, surely a misprint |
| 8 | Finding 2 | 2505.14266, "results" | 4.7 kg load, fitted mass +2.44 kg | reader | **Wrong place.** Appendix A.5 and Table 9. Only the base was fitted |
| 9 | Finding 3 | `studies/benchday/kit.py` 11 | 16 columns, no order | text | Right |
| 10 | Finding 3 | `studies/benchday/hardware.py`, `play` | Start time not kept | text | Right |
| 11 | Finding 3 | `studies/benchday/steps.py` | Both strokes can be rebuilt | text | Right |
| 12 | Finding 3 | `openstack/interface/live.py`, `Recorder.send` | Orders have no time of their own | text | Right. Clock readings are separate lines, written only when the program asks for the time |
| 13 | Finding 4 | `marks.json`, `kt` | 0.0755 to 0.0865; 3% allowed | text | Right |
| 14 | Finding 4 | `judge.py` 124 | No pass, no lift | text | Right |
| 15 | Finding 4 | BENCHDAY 198 | Typical range ±1.7% | text | Right |
| 16 | Finding 4 | Our sum | −7.5% to +2.5%; about half do not pass | hand | Right. 0.0755 ÷ 0.983 = 0.0768 and 0.0865 ÷ 1.017 = 0.0851, against 0.083. That is 10 of 20 points |
| 17 | Finding 4 | `reality/SECOND.md` change 4 | ±10% | text | Right |
| 18 | Finding 4 | maxon catalogue lines, line 2 | ±10% on no-load speed | text | Right |
| 19 | Finding 4 | `spread.md` finding 3 | Leg fits differ by 1 to 3% | text | Right. It is a standard deviation between legs of one published robot; the forward hips give 3.3% |
| 20 | Finding 5 | `steps.py`, `fast`; our sum | 67% of the acceleration, 9% of the energy, 1.9 rad/s | text, hand | Right. 35.5 ÷ 53.5 rad/s²; (1.885 ÷ 6.25)² |
| 21 | Finding 5 | `steps.py`, `slow` | Lift of 11 J | text, hand | Right. 17.28 × (1 − cos 1.2) = 11.0 J |
| 22 | Finding 5 | `joint/cases/work.py` 13; VIRTUALJOINT 75 | Stops start at 4.7 to 6 rad/s | text | Right. The report does not name these two places |
| 23 | Finding 6 | `studies/reality/frozen/own-*.json` | Knee legs 3.93, 3.90, 3.83, 3.87 | text, hand | Right. All 20 fits redone at 29 N·m |
| 24 | Finding 6 | Same files | Knees ×0.85 to 1.20 | hand | Right. 3.31 and 4.65 ÷ 3.88 |
| 25 | Finding 6 | Same files | Hips ×0.48 to 1.50 | hand | Right. 0.750 ÷ 1.564 at 8 N·m; 2.948 ÷ 1.968 at 12 N·m |
| 26 | Finding 6 | Robotics 2021, 10, 49 | Cold can add about 70% | reader | Right. Section 2.4: joint 3, at 60% of top speed, against its warm value |
| 27 | Finding 7 | humanoid-sim, pull request 151 | Limits called provisional | reader, twice | **Wrong page.** The word is in the guide only |
| 28 | Finding 7 | Same | Standing cases not scored | reader | Right. All three |
| 29 | Finding 7 | `studies/reality/report.txt` 23 to 25 | RMS 2.4 to 4.1 | text | Right. 2.388, 3.438 and 4.14 N·m |
| 30 | Finding 8 | 1802.06246, 4.4, 4.5, Table 2 | 19.05; 19.3, 23.6; 31.0, 42.6 mrad | text | Right. The rig is two coupled motors, not a gearbox |
| 31 | Contradictions | `EVIDENCE-MECHANICS.md` 126 | "Three MD-300 units" | text | Right |
| 32 | Contradictions | `vendor/bam/bam/mangdang/README.md` 3 to 8 | Three outputs of one module | text | Right |
| 33 | Contradictions | `studies/firstjoint/predict.py` 17 | Same 1.5 | text | Right |
| 34 | Contradictions | `openstack/SPEC.md` 340; `compare.py`, `predict` | Runs the scenario, not recorded orders | text | Right |
| 35 | Contradictions | `openstack/SPEC.md` 360; `judge.py` 36 to 41 | Kit fits both strokes together | text | Right |
| 36 | Cards B, E | `data.py` 21, 22, 39 | 1.3 N·m; 1.56 Hz; 5.3e-4; 4.4 to 7.6e-4 | text, hand | Right. 0.5 × (0.609 + 0.119 × 17.28) = 1.33 |
| 37 | Card E; Withdrawn | `clamp-and-supply.md` C6 and its status page; `CALIBRATION.md` 122; `openstack/SPEC.md` 354 | Step exists, not approved; servos; 2 mrad | text | Right |
| 38 | Sources | PACE, Eq. 7 | Gains and inertia scale together | reader | Right. Appendix C is about something else, a swing test of the leg |
| 39 | Sources | maxon catalogue lines, line 3 | ±50% no-load current | text | Right |
| 40 | Sources | maxon standard specification, 2.1 | ±10% speed; current only a maximum | text | Right, in both the DC and the EC column |
| 41 | Sources | humanoid-sim guide | Provisional limits; three cases | reader | Right |
| 42 | Sources | `judge.py` 158; `reality/model.py`, `forward` | Verdict line; needs current and angle | text | Right |
| 43 | Sources | `data.py`, `hot`, `heavy` | True Kt follows temperature only | text | Right |
| 44 | Sources | `moteus_tool.py`, `calibrate_kv_rating` | The tool measures speed per volt | text | Right |
| 45 | Sources | 2610.10905, Tables I, IV | Separating motions; small gain on hardware | text | Right. Cost 1.961 against 2.018 for ordinary motion |
| 46 | Sources | 2610.02728, appendix A | Stiffness and inertia mix | reader | Right, once the drive is at its limit |
| 47 | Sources | CDC 2011, 0663 | Drive gains need a known weight | text | Right. Only joints 1 to 4 could be done |
| 48 | Sources | Panda supplement, Table III | Two methods 30% apart | text | Right. 0.0292 and 0.0204 |
| 49 | Sources | 2410.08650 | Friction models, held-out logs | reader | Right. A quarter of the logs was held out |
| 50 | Sources | MABEL, Table IV | 0.74 to 0.93 of the sheet | text | Right. 0.741 to 0.934 |
| 51 | Sources | 2611.24142; 2510.07197 | Clamped-output test; play with both encoders | text | Right |
| 52 | Sources | DLR preprint, 5 to 8 | Friction spoils small sweeps | text, searched | Right |
| 53 | Sources | 1701.04395, VI | Leg fitted from 10 s | text, hand | Right. 10,000 samples at 1 kHz |
| 54 | Sources | 2409.09850, Table II | Spot joint errors | text | Right |
| 55 | Sources | 2502.11940; 2602.16358; 2605.15949; 2401.16566 | Payload step, linkage, travel caps | reader | Right. The ±45° cap is on the test motions |
| 56 | Sources | MuJoCo tools; Isaac Sim guide | Tools exist | reader | Right |
| 57 | Sources | 2612.03747 | Median lag 14.3 ms | reader | Right. It is the robot's lag beyond the simulator's, over 12 joints |
| 58 | Sources | Dorobantu 2013; Nadell 2022, p. 10 | Theil limits 0.25 and 0.3 | text | Right |
| 59 | Sources | 14 CFR Part 60, "Section 16" | No tolerance for repeat tests | reader | **Wrong place.** Attachment 2, paragraph 16.b |
| 60 | Sources | 2604.11090; the ArduPilot, openpilot, PX4, MCAP, SAGE and policydiff pages | Long runs drift apart; log replay exists | text; reader | Right |
| 61 | Sources | Taran 2019, Table III; Robotics 2021, 10, 83, Table 4; 2407.21781, Table 6 | 13 to 20%; warm-up; ±10% | text; reader | Right |
| 62 | Sources | 2504.17249, "IV-C, IV-D" | Play of printed gearboxes | reader, twice | **Wrong place.** Section IV-E. The meaning of the deviation is indeed unclear |
| 63 | Sources | 2507.10105, IV-C3 | Two robots, one friction model | reader, twice | **Says too much.** The section does not say whose data trained the model |

## Exact replacement wording

**Row 3.** REPORT, finding 1, Source. Replace "Eq. 1, puts its 7.5 ms on the order" with:
> Eq. 1, puts the delay on the order. Its Table 5 gives 7.5 ms for two robots and 0.0 ms for the third

**Row 8.** REPORT, finding 2, Source. Replace "results" after the 2505.14266 link with:
> appendix A.5 and Table 9, base of a Unitree Go2

SOURCES, same paper. Replace "Results, appendix" with:
> Appendix A.5, Table 9

**Row 27.** REPORT, finding 7, Value. Replace the first sentence with:
> one humanoid team calls its limits provisional ([guide](https://raw.githubusercontent.com/ETHRoboticsClub/humanoid-sim/master/docs/replay-and-sysid.md)) and could not score its three standing cases ([pull request 151](https://github.com/ETHRoboticsClub/humanoid-sim/pull/151)).

**Row 59.** SOURCES, 14 CFR Part 60. Replace "Section 16" with:
> Attachment 2, paragraph 16.b

**Row 62.** SOURCES, 2504.17249. Replace "IV-C, IV-D" with:
> IV-E

The same section numbers stand in `spread.md` line 123.

**Row 63.** SOURCES, 2507.10105. Replace "Two robots, one friction model" with:
> One balancing method on two robots, one more worn, without retuning. Whose data trained its friction model is not stated

`spread.md` line 162 has the same wording.

## Optional, not counted as wrong

- **Row 7:** say "ANYmal's four forward hips". A reader cannot tell which robot is meant.
- **Row 19:** say "Our fits of one published robot differ by 1 to 3% (standard deviation) between legs". "Our leg fits" sounds like our own hardware.
- **A contradiction the report missed.** `EVIDENCE-MECHANICS.md` 126 also says the raw logs are not published. The MD-300 README links them at line 97. We did not open that archive.

## What this audit does not cover

- The detailed files (`excite.md`, `replay.md`, `spread.md`) were read only where SOURCES leans on them.
- Rows marked *reader* rest on a tool's answer, not on our own reading of the page.
- The card results for simulated machines are predictions and have no source to check.
- "Nobody we found" and "over 20 searches" were not repeated.
