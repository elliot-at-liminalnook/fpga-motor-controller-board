# Review of the three support pages: the sources hold up, but the stop pads are too small and the line rules disagree

*2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured. Not a safety assessment.*

## Verdict

**The citations are mostly accurate.** Every quoted number that I could open was on the page named. The trouble is in our own sums and in how the three pages fit together.

Fix these before anyone draws a part:

1. **The runaway pads in stand.md are undersized.** The table counts energy only up to first contact. The motor and gravity keep pushing while the pad squeezes. The TR76-46 then sees 46 to 47 J against an emergency rating of 43 J.
2. **The pad's peak force is about 3 times the average that stand.md uses, not "perhaps twice".** On the light arm, the gear can then see more than the 240 N·m that broke it. The page also never checks the torque flange, which is weaker than the gear.
3. **The strap in stand.md goes tight before the arm reaches the stop.** It has 10 mm of slack. The arm needs 30 mm there to travel 5 degrees.
4. **gantry.md and sequence.md give opposite rules for the line.** One wants measured slack while stepping, the other a "nearly tight" line that never carries load. With a fixed hook, the second cannot be met.
5. **"Our walker would almost surely fail this gate" is not shown.** It treats 14 falls among 224 robots as a chance per walk.
6. **The two press stories about a thrashing robot are two events.** One article appeared seven weeks before the other event.

The main advice survives: movable padded stops, a panel, feet loaded before balance starts, and a slack line of known stiffness.

## Claims checked

Finding numbers are those of each page. "Sum" means that I redid the arithmetic.

### stand.md

| Claim | Verdict | Evidence |
|---|---|---|
| Pad table: TR76-46 for a 20° runaway window or a stop at 30° | **Refuted** | Sum below. [ACE TR sheet](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), p. 101: 34.5 J continuous, 43 J emergency, 46 mm |
| Pad table: TR100-60 for full 24 V speed | Corrected | About 135 J with the push over the stroke. That is over the 115 J continuous rating and under the 146 J emergency one. "Emergency only" should be said |
| Pad table: TR67-40 for a fall from level to hanging | Upheld | 17.3 J against 23 J. Near hanging, gravity adds almost nothing |
| 3. Torque through the gear, 72 to 94 N·m with TR pads | **Corrected: averages, peaks about 3 times higher** | Sum below, from the same ACE sheet, pp. 100 and 101 |
| 3. Compared only with the gear's 240 N·m | **Corrected** | [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) line 14: the 100 N·m flange has a last limit of 150 %, so 150 N·m. Its safe limit is 120 ([SECOND](SECOND.md)) |
| 4. TR absorbs 25 to 45 %, 5 m/s, -40 to 90 °C | Upheld | ACE sheet p. 100 |
| 5. 6 mm polycarbonate passed 781 J and 1,562 J, failed 3,124 J | Upheld | [Mewes and Trapp](https://portal.ciop.pl/CIOPPortalWAR/file/72548/2013121202733&R2000-V6-N4-str507-520.pdf), Tables 1 and 2, pp. 510 and 513, read as images. It also failed the 0.625 kg class at 80 m/s, 2,000 J, which the page leaves out. That is far from our case |
| 6. Acrylic failed every class. 100 g limits of 1,500 and 5,100 m/min | Upheld | Same paper, Tables 2 and 3, pp. 513 and 515 |
| 6. Hold the edge 12.5 to 37.5 mm deep, "clamped or glued" | Upheld, one warning missing | [DGUV 6057](https://dguv.de/ifa/%3B/forschung/projektverzeichnis/bia_6057-2.jsp) also says that the clamping *profiles* on older machines were unsuitable for high energy |
| 7. Polyester 3 %, nylon 8 to 10 % | Upheld | [Mazzella](https://www.mazzellacompanies.com/learning-center/nylon-and-polyester-synthetic-slings-general-information/). Search extracts from two other sellers say 2 to 3 % for polyester |
| 7. Strap forces 4,760 N and 800 N | Upheld | Sum |
| Layout: strap with "about 10 mm of slack" | **Refuted as drawn** | Sum below |
| 1. DGUV asks for support or lowest end position, case W1 | Upheld | FBHM-005, Table 1 (project copy `brake_dguv_4334.pdf`) |
| 9. Counterweight: 9.4 kg, 0.21 kg·m², 30 J | Upheld | Sum |
| 10. Published pendulum stand asks for cage, distance, limits | Upheld | [Safety notes](https://dfki-ric-underactuated-lab.github.io/double_pendulum/hardware.experiments.html). They do not name mechanical stops |
| 13, 14. 1.7 J, 51 J, 3,700 N | Sums upheld | Inputs from the outside papers not reopened |
| BENCHDAY never mentions padded stops | Upheld | Word search. [MEASURE](../../MEASURE.md) does, at lines 5 and 168, so the gap is in BENCHDAY only |
| HOLDARM's MC600 would swing past ACE's 2° | Upheld | MC150 to MC600 sheet: 25.4 mm stroke, 2°. Stroke 0.25 rad is in `holdarm/parts.py` line 40 |

### gantry.md

| Claim | Verdict | Evidence |
|---|---|---|
| Force table and stiffnesses | Upheld as sums | Redone for a sample of cells. A check the page did not make: 124 kN/m predicts 16.1 kN for the 1.2 m fall on nylon. [The maker](https://dmmshop-staging.azurewebsites.net/Knowledge/June-2010/How-to-Break-Nylon-Dyneema®-Slings) lists 15.4 |
| Same stiffness holds at 1 to 4 kN | Could not check | One search found no curve for low loads. The page says so honestly |
| 80 kg steel mass | Upheld, second-hand | [Sierra Descents](https://sierradescents.com/2010/07/slings-physics.html) states it. The maker's page does not |
| 1, 2. Hang, lower, start, then slack | Upheld, but the order differs | See "Rules that disagree" |
| 3, 4. Slack cables on ATRIAS and Digit | Upheld | [ATRIAS](https://mime.engineering.oregonstate.edu/research/drl/_documents/hubicki_2016.pdf) and [arXiv 2309.14546](https://arxiv.org/pdf/2309.14546), text search. Digit's motor power was cut as it began to fall |
| 5. 125 kg robot, 500 kg hoist | Upheld | [Hoist Magazine](https://www.hoistmagazine.com/?p=1769) |
| 6. "These may even be two events" | **Corrected: they are two** | [Fox News](https://www.foxnews.com/tech/humanoid-robot-malfunctions-sparks-viral-panic.amp) is dated 2 June 2025 and describes a factory in China. The fighting-robot post is dated [19 July 2025](https://dynamicbusiness.com/topics/technology/how-a-humanoid-robot-had-a-meltdown-during-lab-testing-session.html) |
| 7. People in a harness: 1.04, worst 3.8 times weight, 8 Hz filter | Upheld | [Yang and Pai](https://pmc.ncbi.nlm.nih.gov/articles/PMC3390207) |
| 9. Self-retracting line: 59 to 141 kg, needs fast pull-out, 0.7 m | Upheld | [FallTech manual](https://cdn11.bigcommerce.com/s-1wxw1202sk/content/product_documents/instruction_manuals/MSRD15_Rev_F_061623_EN_BOOKLET.pdf), 4.1, 5.3.1, Table 1B |
| 10. No load rating on the shop page | Upheld | [RobotShop](https://www.robotshop.com/products/unitree-g1-gantry-support) |
| 11. Fixed arm 0.156 against 0.053 rad | Upheld | [Paper](https://arxiv.org/html/2508.12252), Table 1. The support was a robot arm, so it is only indirect evidence about a line from a hook |
| 12. Some teams banned safety lines early | Upheld | [DARPA contest paper](http://chenggang-liu.com/publications/jfr-what.pdf) |
| 13. Support that follows: 2 cm, under 3 %, 8 cm in 0.4 s | Upheld | [arXiv 2111.14972](https://arxiv.org/pdf/2111.14972), section V. One failure is shown |
| 15. Simulated rope at 5,000 N/m "shows 1.2 kN for 100 mm" | Corrected | The sum ignores the 800 N·s/m [damping](https://docs.isaacsim.omniverse.nvidia.com/latest/robot_simulation/ext_isaacsim_robot_setup_virtual_gantry.html). After 100 mm the speed is 1.4 m/s, so damping alone gives 1.1 kN at first touch. The size is similar by luck, the stretch is smaller |
| Proposal: slack at most 100 mm, load 3 kN | **Corrected** | The page's own crouch needs 120 mm. At 50 kN/m that gives 2.7 kN. This leaves 10 % for swing, which the page says its sum does not cover |
| SECOND.md's 1.8 to 2.7 kN means a line of 36 to 54 kN/m | Upheld, a real contradiction | Sum |

### sequence.md

| Claim | Verdict | Evidence |
|---|---|---|
| Why 59: 0.95^59 = 4.9 %, 0.9375^59 = 2.2 % | Sum upheld | |
| "Our present walking program would almost surely fail this gate" | **Refuted as stated** | See below |
| 4. Operator's account of the July event | Upheld | [VnExpress](https://e.vnexpress.net/news/tech/tech-news/fighter-humanoid-robot-thrashes-violently-sparking-safety-fears-4917778.html). It adds that the clip was not independently verified |
| 4. One maker's guide forbids leg control while hanging | Upheld | [NVIDIA guide](https://nvidia-isaac.github.io/GR00T-E2E-Reference-Workflow/real-robot-workflow/real-deployment.html) |
| 5. G1 and X2 rows of the table | Upheld | [G1 manual](https://www.docs.mybotshop.de/downloads/G1_User_Manual.pdf), pp. 14 to 16; [X2 guide](https://x2-aimdk.agibot.com/en/latest/operation_guide/start_up_guide.html) |
| 6. 177 of 177, 21 unstable, none loaded the gantry | Upheld, one nuance | [arXiv 2609.26420](https://arxiv.org/pdf/2609.26420). "Unstable" also covers motions not done as asked: 15 jumps never left the floor |
| 7. | Removed | Its one paper was withdrawn by its author pending a review for public disclosure. Content deleted here |
| 9. Digit: a week outdoors, no falls. Small robot: 38 falls, two failures | Upheld | [2303.03381](https://arxiv.org/html/2303.03381v2), [2407.21781](https://arxiv.org/html/2407.21781v1) |
| 10. "Hours or, at most, days" between failures, and the three chances | Upheld | DARPA contest paper; sum |
| 12. Spot 2 m, Walker S2 1.5 m and 1.76 m tall | Upheld | [Spot manual](https://d3cjkvgbik1jtv.cloudfront.net/Spot+IFU/Spot+IFU+v2.1.2.pdf), [Walker manual](https://a.storyblok.com/f/298593/x/3ca9617eee/walker-s2-product-manual1011.pdf) 2.1 |
| 12. Our 3 m | Sum upheld, low confidence is right | Its 1.0 m lurch is now our own assumption, with no source |
| 13. Walker's stop locks all joints and it can fall at a touch | Upheld | Walker manual 4.3.3 and 4.4 |
| Contradiction: the stand key lacks a third case | **Refuted** | [stop-button.md](../followup/stop-button.md) line 144 already covers it: under a slack line, use the two-step button. A third position would do the same as "free" |

## The three sums that change the stand

**Pad energy.** Work done during the squeeze is torque times the pad's angle. At 0.3 m radius, 46 mm is 0.153 rad.
- 20° window, downwards: 32 + (74.7 + 17.3) × 0.153 = 32 + 14 = **46 J**.
- Stop at 30° above hanging: 37 + (74.7 - 8.6) × 0.153 = 37 + 10 = **47 J**.
- Both exceed 43 J. The TR85-50 (68 J, 92 J emergency, 50 mm) would see about 47 to 48 J. ACE wants to approve the choice.
- A narrower window helps more than a bigger pad. A 10° window gives 92 × 0.175 = 16 J before the stroke. This assumes that the 60 A limit works.

**Pad peak force.**
- ACE's curve for the TR93-57 ends near 5,000 N, read from the chart. Its 92 J over 57 mm average 1,614 N. The ratio is 3.1.
- The sheet's largest force, 7,500 N, against 146 J over 60 mm (2,433 N) also gives 3.1.
- TR76-46 at full stroke: 750 N × 3.1 = 2,325 N. At 0.3 m that is 698 N·m.
- Share through the gear: 0.42 × 698 = **290 N·m** for the light arm, 0.154 × 698 = **107 N·m** with the weight at the hand.
- A motor that still pushes comes on top. The light arm then breaks both limits. The heavy arm comes close to the flange's 150 N·m.
- This is an estimate from another size of the same pad. Confidence: medium.
- The frame bolts see the peak as well, so the page's 560 N becomes about 1.7 kN.

**Strap.** Five degrees at 0.35 m is 0.35 × 0.087 = 30 mm. The pad's stroke comes after that. Slack must be measured with the arm on the fully squeezed pad, and set again each time the stop moves.

## Rules that disagree

| Question | gantry.md | sequence.md | Makers | Proposal |
|---|---|---|---|---|
| Line while stepping | Short, measured slack | "Nearly tight" (F, G) | Slack only once stable | Slack. A fixed hook needs about 60 mm for a 0.3 m side step (gantry's sum), so a nearly tight line would carry load |
| When balance may start | Line under 10 % of weight, both feet report load | Feet carry weight, line nearly tight | G1 and [Unitree's example](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/README.md): at touch-down, before slack. X2: after slack | Practice is split. Do not present 10 % as common practice. Let gantry's card E decide |
| Robot model in the July event | Unsure, G1 or H1 | H1 | [One article](https://futurism.com/video-experimental-fighting-robot-thrashing-uncontrollably) guesses G1, two say H1 | Say "H1 in most reports" |

## Why the 59-walk claim fails

- [ROBOTSTOP](../../topics/ROBOTSTOP.md) line 56 counts robots, once each, that fell *before* the stop was ordered. It is not a count of complete walks.
- The robots differ from each other. If the same 1 in 16 always falls, about 94 % of robots would pass 59 walks.
- If every robot falls at random, 2 % would pass. The data cannot tell these apart. The page's own card 4 says so, but its headline does not.
- The gate is also weaker than it sounds. Passing it only speaks against a fall in 5 % of walks. That still allows one fall in about 20 walks after the line is gone.

## Contrary evidence that was missed

- **Small following supports exist, but only for robots held in a plane.** I found no measured catching force for a free humanoid either (two searches). The claim "nobody has published this" stands so far.
- **No complete staged plan with pass marks turned up** in one more search. That claim stands too.
- **24 V only.** At 37.8 V the arm reaches the pad at 7.9 m/s, over its 5 m/s limit. stand.md says this but offers no answer, and the last bench step uses full voltage. A narrow window is the likely answer, and should be written down.

## What I did not check

- ABB pages, ODRI, Capler-Leg, SpaceHopper, HOPPY, BAM, Bologna and the Dante II paper.
- H1 manual, AGIBOT X1, LeRobot, the Figure interview, MARLO, the Virginia Tech thesis, Quad-SDK, Isaac Lab and the Valkyrie article.
- The OECD record did not load. For MABEL I saw the passages on holes and amplifiers, not every detail.
- HAFO, X2, NVIDIA, Yang and Pai and the press pages were read through a page reader, not word for word.
- The two sling leaflets, CeiliX, AGILOped and arXiv 2506.01141.
- Whether 6 mm polycarbonate survives a sharp corner or a larger sheet. No source found.
