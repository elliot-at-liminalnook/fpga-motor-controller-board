# Citation audit: support

**The numbers match their sources. The weak spot is finding 6: it cites the wrong page, and one of its two teams was standing, not stepping.**

| Checked | Right | Wrong in part | Could not open |
|---:|---:|---:|---:|
| 79 | 72 | 7 | 0 |

Two of the 72 are right but leave out a condition the reader needs (replacements 8 and 9). Row 39 was judged from its public record and our own use of it, not from its text.

Audited 2026-12-23: [REPORT](../support/REPORT.md) and [SOURCES](../support/SOURCES.md). For rows that SOURCES lists under the detailed pages, the claim was taken from [stand](../support/stand.md), [gantry](../support/gantry.md) or [sequence](../support/sequence.md). Not every sentence of those three pages was audited.

**How the sources were read.**
- PDFs: the text itself, searched for each claim. The Mewes tables and the ACE chart were read as page images.
- Web pages: through a page reader that answers questions. Its wording can be off.
- The withdrawn paper (row 39): only its public record. Its text was left closed on purpose.

**What this does not cover.** It checks that a source says what we claim. It does not check that the source is right. Our own sums were spot-checked, not all redone.

**Other checks.**
- No project private detail or home path was found in the support folder.
- No quote in REPORT or SOURCES is over 15 words.
- A word search found no confidentiality mark in the G1, H1, Spot, Walker S2, FallTech and CES files.
- Every outside link opened. The DMM link is a staging site and may vanish.

## Exact replacements

**1. REPORT finding 6: wrong page, and "step" is true of one team only.** ATRIAS PDF p. 9 names an overhead gantry but no slack. The slack cable is on pp. 18 and 19, where the robot steps in place. Digit was standing and being pushed with a pole. [SECOND](../support/SECOND.md) already found the ATRIAS half.
- Heading, now: "**6. Laboratories step on a slack line, not a tight one.**"
- Replace with: "**6. Two laboratories used a slack line, not a tight one. One of them was stepping.**"
- Value, now: "the ATRIAS and Digit teams used cables that go taut only in a fall. No slack length is given."
- Replace with: "ATRIAS stepped in place on a cable that goes taut only in a fall. Digit stood on a slack cable while it was pushed, and the gantry caught it. No slack length is given."
- Source, now: "PDF p. 9". Replace with: "PDF pp. 18–19"
- Confidence, now: "high". Replace with: "high that they did it, medium as a rule for stepping"

**2. SOURCES, Digit row.** Section, now: "p. 3". Replace with: "p. 3. Standing robot, not stepping"

**3. REPORT finding 7: the second pass was a subset of unknown size.** The paper says that no clip fell. It says "without gantry load" only of the 21 clips judged unstable.
- Now: "one team ran 177 motions under a gantry. None loaded it. The ones judged safe were repeated without it."
- Replace with: "one team ran 177 motions under a gantry, once each. None fell, and the 21 judged unstable recovered without loading it. A subset judged safe was repeated without it. Its size is not given."
- Also add after "[H1 manual] pp. 8–10": "(printed numbers, PDF pp. 10–12)". The other PDFs in the report are cited by PDF page.

**4. SOURCES, withdrawn ladder paper.** The row says "Method only, no rates". But [sequence](../support/sequence.md) finding 12 takes a 1.0 m lurch from it, and that is 1.0 of the 2.87 m behind our 3 m distance. The author withdrew the paper "pending an internal review of the manuscript for public disclosure".
- Supports, now: "Method only, no rates"
- Replace with: "Method, and the 1.0 m lurch inside our 3 m distance. To be removed: the author withdrew it pending a review for public disclosure"
- REPORT, "What remains unknown", now: "Whether our estimate of 3 m from the walking line is far enough for people."
- Replace with: "How far people must stay from the walking line. Our 3 m is a guess: 1 m of it came from a withdrawn paper."
- Advice to the coordinator: drop this paper from the library. The 1 m can stay as our own assumption, labelled as one.

**5. SOURCES, Digit outdoors and Berkeley Humanoid row.** Berkeley Humanoid used a safety rope in its single-leg hopping tests (section 5.2).
- Now: "Robots without a line"
- Replace with: "Digit walked outdoors without a gantry. Berkeley Humanoid: 38 falls, two hardware failures; it used a safety rope for single-leg hopping"

**6. REPORT, contradictions table, `part-12.md`.** Line 181 is now another entry. Now: "`library/failures/part-12.md` 181". Replace with: "`library/failures/part-12.md` 183 (row S10)". The same old number is in `sequence.md` 206, `SECOND.md` 32 and `SECOND-3.md` 31.

**7. REPORT, contradictions table, FALSESTOP.** The arm stage is on line 186. Now: "`topics/FALSESTOP.md` 187–188". Replace with: "`topics/FALSESTOP.md` 186–188"

**8. REPORT finding 3: right, but two conditions are missing.** The sensor's maker gives 120 % as safe and 150 % as ultimate. The gear figure is for the 5:1 stage under a load that does not move, and its maker warns that shock can break it lower. A stop is a shock.
- Now: "The sensor's last limit is 150 N·m. The gear broke at 240."
- Replace with: "The sensor is safe to 120 N·m, and its last limit is 150. The gear's 5:1 stage failed at 240 N·m under a still load. Its [maker](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) warns that shocks can break it lower."

**9. REPORT finding 5: right, but the length and the mass are missing.** The stiffnesses hold for 0.6 m lines. The maker's page does not state the mass. The 80 kg comes from another writer.
- Now: "stiffness worked back from [DMM drop tests]" (keep the link)
- Replace with: "stiffness worked back from [DMM drop tests] on 0.6 m lines, with a mass of 80 kg that only [another writer](https://sierradescents.com/2010/07/slings-physics.html) states. A line twice as long is about half as stiff."

**10. SOURCES, OECD row (update, not counted as an error).** Now: "Reader, once. Did not load for others". Replace with: "Reader, again. Names a Unitree H1 and gives no root cause"

**Same wording in a detailed page.** `gantry.md` says that ATRIAS "walked" on a slack cable (finding 3) and that laboratories "walk" on one (line 173). The two passages it cites describe stepping in place and standing.

## Every citation: outside sources

| # | Source | Place checked | What it says | Verdict |
|---:|---|---|---|---|
| 1 | ACE TR sheet, limits | pp. 100–101 | TR76-46: 34.5 J, 43 J emergency, 46 mm. TR67-40: 23 J, 33 J, 40 mm. TR100-60: 115 J, 146 J. Up to 5 m/s | Right |
| 2 | ACE TR sheet, chart | p. 101, image | TR93-57 ends near 5,000 N at about 42 of 57 mm. 92 J / 0.057 m = 1,614 N, so the ratio is 3.1. The odd axis labels are as SOURCES describes | Right |
| 3 | DGUV FBHM-005 | Table 1, W1 | Maintenance: support, or move to the lowest end position. For vertical machine axes | Right |
| 4 | VnExpress | Article | 23 July 2025. H1 hung from a crane, which fell. The operator blames a full-body program with the feet off the ground. Clip not verified | Right |
| 5 | Fox News | Article | 2 June 2025. H1 tied by the head; the program read the rope as falling. No expert is named | Right |
| 6 | DMM sling tests | Table | 0.6 m line, 0.6 m fall: Dyneema 11 mm 16.7, nylon 16 mm 11.6, semi-static 7.3, dynamic 5.7 kN. No mass given | Right, incomplete (9) |
| 7 | Sierra Descents | Article | Solid 80 kg mass | Right |
| 8 | ATRIAS | PDF pp. 9, 12, 18, 19 | p. 9: gantry, no slack. pp. 18–19: slack cable, taut only in a fall; stepping in place | **Wrong page** (1) |
| 9 | Digit, arXiv 2309.14546 | p. 3 | Slack cable, motor power cut, gantry catches. Standing robot | **Wrong in part** (1, 2) |
| 10 | arXiv 2609.26420 | pp. 3, 7 | 177 of 177 standing, one trial each. 21 unstable, none loading the gantry. A "subset" repeated without it | **Wrong in part** (3) |
| 11 | Unitree H1 manual | Printed pp. 8–11 | Hang, power on, lower to touch, start, stand, then lower the hook. L2+B: damping, sinks slowly | Right |
| 12 | AgiBot X2 guide | 2.1.1 | Rope slack "with extra margin" first, then balancing stand | Right |
| 13 | Unitree example program | 4.2–4.4 | Feet down, steps on the spot, then the rope is lowered | Right |
| 14 | Mewes and Trapp | Tables 1–3 | 6 mm polycarbonate passed 781 and 1,562 J, failed 2,000 J and 3,124 J. 12 mm acrylic failed all nine classes. 500 mm sheets, 25 mm overlap | Right |
| 15 | DARPA contest paper | PDF pp. 2–4, 10 | Some teams banned belays early; operators "too cautious". Battery, time between failures and bugs as cited | Right |
| 16 | Unitree G1 manual | PDF pp. 14–20 | Hang, lower to touch, start, release when stable. Hung shutdown with the rope tight | Right |
| 17 | NVIDIA, deployment | Page | No lower-body control while suspended. Legs first, then arms | Right |
| 18 | NVIDIA, safety | Page | At least two people. Do not restrain the robot by hand | Right |
| 19 | Isaac Lab, G1 guide | Page | Blend at most 0.3 per second | Right |
| 20 | Isaac Sim, virtual gantry | Defaults | 5,000 N/m; 800 N·s/m, only while the rope extends | Right |
| 21 | Quad-SDK, bring-up | Page | Harness or hoist, stop button within reach | Right |
| 22 | Yang and Pai, 2011 | Methods, Table 1 | 23 young adults: mean 1.04, SD 0.68, worst 3.80 times weight. 8 Hz filter | Right |
| 23 | Hoist Magazine | Page | 125 kg robot, 500 kg hoist, 6.5 m bridge, 13.5 m rails | Right |
| 24 | FallTech DuraTech, Rev F | 3.5, 4.1, 5.3.1, Table 1B | 59–141 kg; needs fast pull-out; not for suspension; 0.7 m, 5.9 or 7.8 kN | Right |
| 25 | Futurism | Article | 21 July 2025. "Appears to be" a G1. Same operator quote | Right |
| 26 | Dynamic Business | Article | Post of 19 July 2025. H1, crane collapsed | Right |
| 27 | OECD record | Record | H1, crane collapse, no root cause | Right (10) |
| 28 | RobotShop G1 frame | Page | $1,485. No load rating or size | Right |
| 29 | CeiliX | Page | 200 kg, 1.0 m/s, camera tracking | Right |
| 30 | Robot Trains Robot | Table 1 | Body pitch 0.156 fixed, 0.053 yielding. 3.4 kg robot | Right |
| 31 | HAFO | Hanging test | The ordinary program took rope swing for instability | Right |
| 32 | arXiv 2111.14972 | IV–VI | 11.07 kg planar robot, 2 cm offset, under 3 %, 8 cm in 0.4 s | Right |
| 33 | Second Digit paper, 2506.01141 | p. 4 | Slack cable to a gantry | Right |
| 34 | Dante II | pp. 1–2 | Fall partly from the tether angle. 13,600 N calculated, weight 7,700 N | Right |
| 35 | CES leaflet | PDF p. 2 | Avoid shock loading | Right |
| 36 | John F Hunt leaflet | p. 1 | Avoid shock loads | Right |
| 37 | Mazzella | Page | Nylon 8–10 %, polyester 3 % at rated load. No shock loading | Right |
| 38 | MABEL, 2010 | pp. 2–5 | Plated holes, amplifiers, earth, 7° cable stretch, 1 ms watchdog | Right |
| 39 | arXiv 2611.11127 | Record only | Withdrawn 13 Nov 2026 pending review for public disclosure | **Wrong in part** (4) |
| 40 | AGIBOT X1 guide | 4.1, 4.2, 4.5 | One actuator, then all joints on a desk; not on the whole machine | Right |
| 41 | LeRobot calibration | Whole | Read-only first, 1–3° moves, one person on the cut-off, repeat after a change | Right |
| 42 | Figure interview | Page | Pelvis on a fixture, spine, legs in the air, torso | Right |
| 43 | MARLO, Phys.org | Article | Gantry too wide for the sidewalk, 15 steps, knee broke after two hours | Right |
| 44 | MARLO, IROS 2014 | p. 2 | 55 kg, batteries off board | Right |
| 45 | Valkyrie, IEEE Spectrum | Page | An added network tool blocked operator data | Right |
| 46 | Finals rules, IEEE Spectrum | Page | "Belays will not be allowed." | Right |
| 47 | Digit outdoors, 2303.03381 | Page | 45 kg, one week, no falls, no gantry | Right |
| 48 | Berkeley Humanoid, 2407.21781 | 3.1, 5.2, 5.3 | 16 kg, 38 falls, two failures. Safety rope for hopping | **Wrong in part** (5) |
| 49 | AGILOped | Abstract | 14.5 kg, no gantry | Right |
| 50 | Spot manual 2.1.2 | p. 46, 5.14 | 2 m clear all round; 2 m away at all times | Right |
| 51 | Walker S2 manual | 2.1, 4.3.3, 4.4 | 1.5 m; the stop locks all motors; falls "with a touch" | Right |
| 52 | Virginia Tech thesis | pp. 45–46 | Same command, different motion. Four motors failed | Right |
| 53 | ACE TA sheet | pp. 96–97 | TA21-9: 10 J, 9 mm. Absorbs 58–73 % | Right |
| 54 | ACE MC150–MC600 sheet | p. 21 | MC600: 25.4 mm, 2° | Right |
| 55 | DGUV 6057 | Results | 12.5–37.5 mm edge, clamped or glued, bolts less suitable | Right |
| 56 | ABB IRB 6730 | p. 511 | Weight moves to the lock screw or lifting gear; slings tight first | Right |
| 57 | ABB IRB 6700 | p. 410 | The arm may fall; secure it first | Right |
| 58 | ABB IRB 6640 | p. 103 | Replace stops deformed by a hard collision | Right |
| 59 | ABB IRB 1200 | p. 128 | Hitting stops can shorten gearbox life | Right |
| 60 | DFKI safety notes | Page | Cage, stay out of the plane, stop button, limits | Right |
| 61 | BAM set-up | Page | ±90° swing, firm mount, several arms and weights | Right |
| 62 | Bologna rig | p. 3 | Horizontal and vertical rigs; vertical against misalignment | Right |
| 63 | ODRI stand | README | 14 mm rods, 85 cm, 713 g, optional pull-up motor | Right |
| 64 | ODRI paper | p. 4 | Drop from 0.24 m | Right |
| 65 | Capler-Leg | Page | Base often crashed onto the foot | Right |
| 66 | HOPPY | p. 2 | Too heavy a counterweight makes slipping more likely | Right |
| 67 | SpaceHopper | Page | 5.2 kg, 3.9 kg counterweight, rope swing and slack | Right |
| 68 | Hopping study, 2508.02873 | V-1 | Blames friction in the rail | Right |

## Every citation: project files

| # | File, line | Verdict |
|---:|---|---|
| 69 | `PARTS.md`, parts table: 150 %, gear at 240. The [sensor](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm) and [gear](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) makers' pages agree | Right, incomplete (8) |
| 70 | `steps.py` 94, 103 | Right |
| 71 | `bench/safety.md` 35–55, 189, 215 | Right |
| 72 | `ROBOTSTOP.md` 56, 226 | Right |
| 73 | `stop-button.md` 142–144 | Right |
| 74 | `standards/SECOND.md` 7–8 | Right |
| 75 | `FALSESTOP.md` 187–188 | **Wrong line** (7) |
| 76 | `BALANCE.md` 99 | Right |
| 77 | `BENCHDAY.md` 43 | Right |
| 78 | `FAULTTREE.md` 46 | Right |
| 79 | `failures/part-12.md` 181 | **Wrong line** (6) |
