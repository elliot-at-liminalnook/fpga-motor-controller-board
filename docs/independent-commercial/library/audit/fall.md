# Citation audit: fall

**The report's numbers hold. All of them match their sources. Three citations need small wording fixes, and none changes a conclusion.**

| Checked | Right | Wrong in part | Could not open |
|---:|---:|---:|---:|
| 32 | 29 | 3 | 0 |

Audited 2026-12-23: [REPORT](../fall/REPORT.md) and [SOURCES](../fall/SOURCES.md). The three detail files, the review and the three second looks were not audited, except where the report leans on them.

**How the sources were read.** Papers and theses: the PDF text itself, searched for each number. The number table in the Stephens thesis is a picture, so page 158 was read as an image. Web pages: through a page reader that answers questions, except the airbag article, whose two key paragraphs were read directly.

**What this does not cover.** It checks that a source says what we claim. It does not check that the source is right, or that our simulation is.

## Exact replacements

**1. REPORT finding 7, last part of the type line.** The article does name a floor, but only for its opening example, a face-first fall "onto a sport mat". It names none for the 82 to 113 g tests.
- Now: "medium: sensor place and floor not given."
- Replace with: "medium: the article does not say where the sensor sat. It names a sport mat for its opening example (well over 100 g), and no floor for the 82 to 113 g tests."

**2. REPORT "What remains unknown" and SOURCES, Morisawa row.** The abstract describes a stop from normal operation after an emergency signal. It never says the robot was healthy. That word is our inference.
- REPORT now: "A healthy HRP-2's emergency stop was published in 2008; we read only the abstract."
- Replace with (keep the link): "An emergency stop of HRP-2 with both feet down was published in 2008. We read only the abstract, which mentions no failed joint."
- SOURCES now: "Emergency stop of a healthy HRP-2 with both feet down"
- Replace with: "Emergency stop of HRP-2 with both feet down. No failed joint is mentioned"

**3. SOURCES, FT-WBC row.** The 0.05 s is in section 4.1, shown in Figure 3. Table 3 holds pick-and-place survival counts and no delay. The robot has four legs, which the row does not say.
- Part, now: "4.1, Table 3". Replace with: "4.1, Figure 3"
- Supports, now: "The 0.05 s estimator behind withdrawn claim 8". Replace with: "The 0.05 s estimator behind withdrawn claim 8. Four-legged robot with an arm"
- Evidence, now: "Simulation; measured". Replace with: "Reported by the authors. Section 4.1 does not say whether Figure 3 is simulation or the real robot"

## Every citation: outside sources

| # | Source | Place checked | What it says | Verdict |
|---:|---|---|---|---|
| 1 | Fail-passive gap, [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809) | VI-B, VII, VIII | Four ways of losing the link, three trials each; standstill "in 0.5–1.3 s in every trial". Stop-button scenarios S4 and S5 are planned, with no result given. VIII: mid-step, the foot must be placed first | Right |
| 2 | TOLEBI, [arXiv 2602.05596v2](https://arxiv.org/pdf/2602.05596v2) | Table II, IV-B, IV-C, Fig. 3 | Locked: knee 0.8130, hip roll 0.7974. Power loss: both 0.0000. Other four by hand: 3.2658 / 4 = 82%, 3.1599 / 4 = 79%. Success is 20 s. 100 kg robot. "Locked" is a software spring | Right |
| 3 | Safe Stop, [arXiv 2609.02358](https://arxiv.org/pdf/2609.02358) | 5.2, 5.3 | 173,259 of 179,650 = 96.4%, from random motion frames. Real G1: 3, 1, 1, 15, 28 of 30. Falls inferred from the predictor's trace | Right |
| 4 | Stephens thesis, [PDF](https://www.cs.cmu.edu/~bstephe1/papers/thesis.pdf) | pp. 157 to 159 | Ankle: model 0.31, robot 0.23 m/s, so 74%. Human 0.24, from a one-link model. Tests not designed to find the maximum | Right |
| 5 | McGreavy and others, [PDF](https://homepages.inf.ed.ac.uk/svijayak/publications/mcgreavy-ICRA2020.pdf) | II-A to II-C, Table II | 60 trials, 4 people; 52, 59, 72, 77 "ms". By hand 0.052 × 9.81 = 0.51 m/s | Right |
| 6 | Kiemel thesis, [PDF](https://repository.tudelft.nl/file/File_9753dd3d-005a-4d24-a04d-f3705fc22324) | Table 10-1, p. 84; 17.94 kg | Simple model 6.58 N·s, robot 3.9 N·s: 59% | Right |
| 7 | Walker3, [arXiv 2108.03826](https://arxiv.org/pdf/2108.03826) | Table II, VI-A | 43 kg. Pushes 4 to 8 were 12 N·s: five times. Size comes from the ball's momentum | Right |
| 8 | Agility, [page](https://agilityrobotics.com/content/built-for-the-real-world) | Safety part | Controlled stop also for lost communication. No show collapse mentioned | Right |
| 9 | IEEE Spectrum, [falling robots](https://spectrum.ieee.org/falling-robots) | Digit part | Agility: encoder fault in the arm; now "the robot's arm will freeze". No fall rate for any robot | Right |
| 10 | heise, [Digit](https://www.heise.de/en/news/Agility-Robotics-increases-the-safety-of-its-humanoid-robot-Digit-10337270.html) | Whole article | Actuator power stays on until the robot has stopped safely. Opened at the second try | Right |
| 11 | KEB, [brake article](https://www.kebamerica.com/blog/thin-is-the-new-strong-flat-profile-brakes-for-humanoid-collaborative-and-exoskeleton-robots/) | Hip module, watts | A hip module must fit a holding brake; 40 to 50 W for 12 joints as an example. No robot, no test | Right |
| 12 | IEEE Spectrum, [airbags](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls) | Two key paragraphs | 82 to 113 g, about 60 g with pads, 23 g with airbag: all right. "Floor not given" is not quite right | **Wrong in part**, fix 1 |
| 13 | Soft materials, [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857) | Whole-body part; robot platform | 42 kg, 1.38 m. "more than thirty consecutive falls" without visible damage. Bare: severe failures after one or two | Right |
| 14 | H1-2 stops, [arXiv 2611.15928](https://arxiv.org/abs/2611.15928) (v2) | III | Foot strikes push elbow torque past the authors' cap, which would trigger the stop. VI: they did not log how often | Right |
| 15 | Figure 03, [article](https://www.humanoidsdaily.com/news/vulcan-figure-unveils-ai-balance-policy-that-prevents-death-from-hardware-failure) | Whole article | One show of a "killed" right knee, then a limp. Limp or locked is not stated | Right |
| 16 | Morisawa and others 2008, [abstract](https://www.jstage.jst.go.jp/article/jrsj1983/26/4/26_4_341/_article/-char/en) | Title, abstract | HRP-2, both feet down, 2008: right. "Healthy" is not there | **Wrong in part**, fix 2 |
| 17 | FT-WBC, [arXiv 2606.24466v2](https://arxiv.org/abs/2606.24466) | 4.1, Figure 3, Table 3 | "approximately 0.05 s after injection": right. Table 3 is about something else | **Wrong in part**, fix 3 |

## Every citation: our own files and what stands behind them

| # | File | Lines checked | Result | Verdict |
|---:|---|---|---|---|
| 18 | `topics/ROBOTSTOP.md` | 7, 11, 32, 47, 49, 130, 180, 199 | 45 of 76, 2 of 76, 10.6 N·s and the rules are as quoted | Right |
| 19 | `topics/STOPBOARD.md` | 39 to 49, 74 | The button drops "run", which starts the brake chain | Right |
| 20 | `topics/STEPPING.md` | 220, 280, 285, 296 | 24.4 and 51.3 N·m; 229 and 139 of 288; 3 of 24; 1.87 s | Right |
| 21 | `topics/RECOVER.md` | 236 to 252 | 5 of 12 against 12 of 12, in a crouch on both feet, together with a slower stop | Right |
| 22 | `topics/ROBOTPACK.md` | 42, 105 | Shared wire only for a robot that does not step | Right |
| 23 | `topics/BALANCE.md` | 3, 5, 45 to 56 | 16 kg robot, standing | Right |
| 24 | `joint/outside/PARTS.md` line 22, and the mayr sheet behind it | B.8981.EN, 15/11/2022, p. 15 | Opened the sheet: size 80, 4 N·m; 10, 20, 30% less above 60, 80, 100 °C. The last step ends at 120 °C. Not marked confidential | Right |
| 25 | `vendor/moteus/fw/bldc_servo_control.h` | 1582 to 1604 | Mode 10 hands over feed-forward 0.0. The argument order was checked at line 1282 | Right |
| 26 | `vendor/moteus/fw/bldc_servo_structs.h` | 654 | `timeout_mode = 12` | Right |
| 27 | `openstack/twin/joint.hpp` | 79 | Our model passes 0 too | Right |
| 28 | `studies/robotstop/__init__.py` | 19, 55 | Brake drawn from 1 to 1.75 times the rating | Right |
| 29 | `studies/robotstop/results/` | Five stored files | Recounted with grep. Carrying hip roll: 3 + 3 + 3 + 1 + 4 = 14 runs, 1 fall. Ankle pitch: 36 runs, 5 falls | Right |
| 30 | [Gear page](../gears/kit.md), and the maker's page behind it | 32, 41, 62; [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) | "Fails at 250 N⋅m", static load, with a warning about shocks | Right |
| 31 | [falling](../fall/falling.md) | Finding 11 | 72 + 60 = 132 and 88 + 105 = 193 N·m | Right |
| 32 | [pushes](../fall/pushes.md) | Steps 1 to 4, findings 3 to 5 | 8.1, 11 to 14, 10.0 and 12.7 to 14.0 N·s are there | Right |

Sums in the report that were redone and agree: 34 and 42 N·m of hot brake grip; 3.5° of sag; 35 mm of squeeze (4² / (2 × 23 × 9.81) = 0.035 m); 0 of 12 allows 26% (1 − 0.025^(1/12)).

## Optional: true, but easy to misread

- **Finding 1, "still allows 26%":** add "(95% limits)".
- **Finding 4, the 3.5° sag:** add "at the walk's RMS load". The [second look](../fall/SECOND-2.md) expects about 40 N·m on one foot. That gives 40 / 400 = 0.10 rad = 5.7°.
- **SOURCES, "Used in the report":** heise and Figure 03 are listed there, but the report no longer names either. Move them to "Read for the detail files only".

## Other checks

- **Confidential sources:** none found. The papers, theses and brake sheet were searched for the word. The web pages are public.
- **Private details:** no home path or owner name in the fall folder.
- **Quotes:** the report quotes no outside passage of 15 words or more.
- **Links:** all outside links opened. The local files linked from the report exist.
- **Known only second hand, and said so in SOURCES:** the 1997 paper by Pai and Patton. The thesis lists it as reference 90.
