# Holding the robot up during first steps: keep the slack short, and choose the line on purpose

*2026-12-23. Reading and hand sums only. Nothing was built or measured by us. Not a safety assessment.*

*Superseded in part.* [SECOND.md](SECOND.md) and [REPORT.md](REPORT.md) rule where they differ. Slack follows the motion (our crouch needs 120 mm, not 100). 3 kN is a working load. The July and June 2025 press stories in finding 6 are two events.

## The answer

1. **The usual way is simple: hang, power on, lower, then give slack.** Unitree and AgiBot both write it that way (findings 1, 2). Two research bipeds used a slack cable that goes tight only in a fall: one stepped in place, one stood (findings 3, 4).
2. **Slack and a stiff line make the load, not the robot's weight.** Our robot weighs 427 N. By hand, a 100 mm drop gives about 1.9 kN on 0.6 m of climbing rope and 3.7 kN on 0.6 m of nylon sling.
3. **A soft line is not free either.** It lets the robot sink further. Knees and hands must still clear the floor.
4. **Do not use a self-retracting safety line as the catcher.** The one manual we read is for users of 59 to 141 kg. Ours is 43.5 kg. It may also not lock in a slow collapse (finding 9).
5. **Never run the balance program with the feet off the floor, unless it was made for that.** A hung humanoid thrashed until its crane fell over (finding 6).
6. **A small frame can tip.** A line that pulls sideways is the danger, not the weight. Walking needs a support that moves with the robot.
7. **We found no measured catching force for any humanoid.** The best stand-in is people who slipped in a harness: mean 1.04, worst 3.8 times body weight (finding 7).

**The strongest evidence against our advice:** some teams in a large robot contest banned safety lines early. They said the lines slowed development and made operators too careful (finding 12).

## Terms

- **Slack:** how far the robot can drop before the line pulls.
- **Gantry:** a frame or ceiling rail above the robot that carries the line.
- **Self-retracting line:** a reel that keeps the line tight and locks when it is pulled out fast.
- **Stiffness:** force for each metre of stretch. Here in kN/m.
- **Load cell:** a sensor that measures force in the line.
- **Damping mode:** the motors only resist movement, so the robot sinks.

## Forces by hand

**The sum.** Weight W = 43.5 kg × 9.81 m/s² = 427 N. The robot falls freely through the slack h, then stretches the line by x. All the energy goes into the line: W(h + x) = ½kx². So the peak force is F = W + √(W² + 2kWh), and x = F / k.

**Example.** h = 0.05 m, k = 44,000 N/m. W² = 182,073 N². 2kWh = 2 × 44,000 × 426.7 × 0.05 = 1,877,500 N². √(2,059,573) = 1,435 N. F = 427 + 1,435 = 1,862 N. x = 1,862 / 44,000 = 42 mm.

**Where the stiffnesses come from.** We worked them backwards from a sling maker's drop tests (finding 8): 0.6 m lines, 0.6 m fall, 80 kg steel mass. For the 11.6 kN nylon sling, k = ((11,600 − 785)² − 785²) / (2 × 785 × 0.6) = 124,000 N/m.

Each cell: peak force, then total drop (slack plus stretch).

| Slack | Very soft, 5 kN/m | Dynamic climbing rope, 25 kN/m | Low-stretch rope, 44 kN/m | Nylon sling, 124 kN/m | Dyneema sling, 268 kN/m |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.85 kN, 171 mm | 0.85 kN, 34 mm | 0.85 kN, 19 mm | 0.85 kN, 7 mm | 0.85 kN, 3 mm |
| 10 mm | 0.90 kN, 190 mm | 1.06 kN, 52 mm | 1.17 kN, 37 mm | 1.54 kN, 22 mm | 2.00 kN, 17 mm |
| 50 mm | 1.06 kN, 261 mm | 1.54 kN, 112 mm | 1.86 kN, 92 mm | 2.77 kN, 72 mm | 3.84 kN, 64 mm |
| 100 mm | 1.21 kN, 341 mm | 1.95 kN, 178 mm | 2.41 kN, 155 mm | 3.71 kN, 130 mm | 5.23 kN, 120 mm |
| 200 mm | 1.44 kN, 489 mm | 2.54 kN, 301 mm | 3.20 kN, 273 mm | 5.05 kN, 241 mm | 7.20 kN, 227 mm |
| 300 mm | not worked | 2.99 kN, 420 mm | 3.81 kN, 387 mm | 6.08 kN, 349 mm | 8.72 kN, 333 mm |

- **Read it as an estimate.** Real webbing is not a perfect spring. We assume the stiffness found at 6 to 17 kN also holds at 1 to 5 kN. That is not shown.
- **A longer line is softer.** Twice the length gives about half the stiffness.
- **It is high for a straight drop.** The frame and the robot bend, and folding legs carry some weight.
- **It is not an upper limit for a swinging or jumping robot.** Those bring extra speed.
- **Zero slack still gives twice the weight** if the legs let go suddenly.

**"Four times the weight" covers very little slack.** Edinburgh rated its hoist at four times its robot's weight (finding 5). For us that is 174 kg, or 1.71 kN. Turning the sum around: h = ((1,707 − 427)² − 427²) / (2kW). That is 68 mm on dynamic rope, 39 mm on low-stretch rope, 14 mm on a nylon sling and 6 mm on Dyneema.

**Walking away from a fixed hook uses up line.** With the hook 0.7 m above the shoulders, 0.3 m to the side needs √(0.7² + 0.3²) − 0.7 = 0.062 m more line. So a fixed hook forces about 60 mm of slack for one short step. At 0.5 m it is 160 mm.

**The sideways pull can tip a light frame.** The line then leans by atan(0.3 / 0.7) = 23°. A weightless frame 2.08 m high and 0.85 m wide tips when the line leans more than atan(0.425 / 2.08) = 11.5°. Those are the sizes a search extract gives for the G1 frame (finding 10). The frame's own weight helps a little. To hold 23° at that height a weightless frame must be 2 × 2.08 × 0.429 = 1.8 m wide.

**A crouch needs slack too.** Our simulated crouch sinks 0.12 m. A line that allows it lets the robot drop 0.12 m: about 2.1 kN on dynamic rope, 2.6 kN on low-stretch rope, 4.0 kN on a nylon sling.

## What it would change in our design

All of this is a proposal. Nothing is ordered or decided.

1. **Replace "size it for 1.8 to 2.7 kN" by a load, a line and a slack together.** Proposal: 3 kN on hook, frame and robot eyes, line no stiffer than 50 kN/m, slack at most 100 mm. Check: √(182,073 + 2 × 50,000 × 426.7 × 0.1) + 427 = 2.54 kN.
2. **Give the robot two lifting eyes on the torso, strong enough for the whole load on either one.** Unitree uses both shoulders and ATRIAS the top of the torso. A search of our pages for lifting eyes and points found none described.
3. **Put a load cell in the line and log it.** It tells whether the robot stands by itself. It also gives the number nobody has published.
4. **Use a support that follows the robot** before it walks more than about one step. A fixed frame is for hanging, standing and stepping in place.
5. **Block the balance program while the line carries weight.** Suggested rule: no balancing until the line reads under 10% of the weight (43 N) and both feet report load. The 10% is our guess.
6. **Set the slack from the lowest part, not from the feet.** After slack plus stretch, knees and hands must still be off the floor. The harness lab does exactly this (finding 7).
7. **Count false stops only in hours when the line was loose.** A pulling line changes what the balance program sees (finding 11).

## Findings

**1. Unitree G1: hang first, start, lower, release when stable. Shut down hanging.**
- *Value:* rope through buckles on both shoulders, tied with a fixed knot. Feet clear of the floor at power-on. For shutdown the robot is hung again with the rope tight, then goes to damping mode. Shutdown while standing is marked "Not Recommended". No load rating and no slack are given.
- *Source:* [G1 user manual, reseller edition](https://www.docs.mybotshop.de/downloads/G1_User_Manual.pdf), "Hang & Power On" to "Hanging Shutdown", PDF pp. 16 to 20.
- *Evidence:* maker's procedure in a reseller's edition. *Confidence:* high on the steps.
- *Affects:* ROBOTSTOP line 228, which already says to hold the robot from above before switching off.

**2. Two more start-up guides agree, and they give slack only after the feet are down.**
- *Value:* AgiBot X2 lowers until both feet touch and the rope is slack "with extra margin", and only then turns on force-controlled standing. Unitree's example program checks free joints while hoisted, lowers to touch, steps in place, then lowers the rope little by little. Its stop command lets the robot fall.
- *Sources:* [X2 start-up guide](https://x2-aimdk.agibot.com/en/latest/operation_guide/start_up_guide.html), 2.1.1; [Unitree deployment readme](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/README.md).
- *Evidence:* makers' procedures. *Confidence:* high. *Affects:* FALSESTOP stage 4.

**3. ATRIAS stepped in place on a slack cable, not a tight one.**
- *Value:* the cable goes taut only if the robot falls. A lifting eye sits on top of the body. On the boom, a separate slack line catches the torso.
- *Source:* [ATRIAS paper, 2016](https://mime.engineering.oregonstate.edu/research/drl/_documents/hubicki_2016.pdf), PDF pp. 18 and 19 for the cable, p. 9 for the lifting eye, p. 12 for the boom. No slack length or force found by word search.
- *Evidence:* published method. *Confidence:* high that they did it, medium as a rule for stepping. *Affects:* our "nearly tight" rule, see contradictions.

**4. A Digit team cut motor power and let the gantry catch the robot.**
- *Value:* Digit stood on a slack cable while being pushed with a pole. Power was cut when it began to fall. A second paper from the same group also used a slack cable. Neither passage gives a force or a slack.
- *Sources:* [arXiv 2309.14546](https://arxiv.org/pdf/2309.14546), section on hardware data, p. 3; [arXiv 2506.01141](https://arxiv.org/pdf/2506.01141v3), p. 4. One group, so count it once.
- *Evidence:* published method. *Confidence:* high. *Affects:* stop-button.md line 144.

**5. Edinburgh put a crane over Valkyrie, rated at four times its weight.**
- *Value:* 125 kg robot, 500 kg safe working load, 6.5 m bridge on 13.5 m rails, moved by radio from a distance.
- *Source:* [Hoist Magazine](https://www.hoistmagazine.com/?p=1769). Several trade pages repeat one supplier's story.
- *Evidence:* vendor claim. *Confidence:* medium. No reason for the factor of four is given.
- *Affects:* the load figure in SECOND.md line 8.

**6. A hung Unitree robot thrashed and brought its crane down.**
- *Value:* no injuries reported. The handler said the team ran a whole-body program with the feet off the ground.
- *Conflicts between reports:* [Futurism](https://futurism.com/video-experimental-fighting-robot-thrashing-uncontrollably) thinks it was a G1 and reports the crane falling. [Fox News](https://www.foxnews.com/tech/humanoid-robot-malfunctions-sparks-viral-panic.amp) says H1, hung by the head, and blames a program that read the rope's pull as a fall. It names no expert. These may even be two events.
- *Evidence:* user report through the press. *Confidence:* high that it thrashed, medium on the cause.
- *Affects:* BALANCE line 99, which says "hang" but not "do not balance while hanging".

**7. People in a harness: mean 1.04 times body weight, worst 3.8.**
- *Value:* 23 falls of young adults who slipped while walking. Standard deviation 0.68. A peak above 0.30 times body weight marked a fall. Force was filtered at 8 Hz, so true peaks may be higher. The ropes were shock-absorbing. They were set so that knees and hands could not reach the floor.
- *For our weight:* 3.8 × 427 = 1.62 kN. The table gives that for about 60 mm of slack on dynamic rope.
- *Source:* [Yang and Pai, 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3390207), methods and Table 1.
- *Evidence:* measured, on people. *Confidence:* high for them, low when carried over to a robot. *Affects:* the load figure.

**8. Drop tests show how hard a sling is.**
- *Value:* 0.6 m line, 0.6 m fall: Dyneema 11 mm 16.7 kN, nylon 16 mm 11.6 kN, low-stretch rope 7.3 kN, dynamic rope 5.7 kN. A knotted 1.2 m Dyneema sling broke in a 1.2 m fall.
- *Source:* [DMM, 2010](https://dmmshop-staging.azurewebsites.net/Knowledge/June-2010/How-to-Break-Nylon-Dyneema®-Slings), read on the maker's staging site. The page does not state the mass. [Another writer](https://sierradescents.com/2010/07/slings-physics.html) gives it as 80 kg.
- *Evidence:* measured by a maker. *Confidence:* high on the order, medium on our stiffnesses, because the mass is second-hand.
- *Also:* two lifting-sling leaflets forbid shock loads: [CES](https://documents.kramp.com/Rondstroppen_hijsband_CES.pdf) and [John F Hunt](https://www.johnfhunt.co.uk/wp-content/uploads/2017/07/Roundslings.pdf). A lifting sling is for hanging, not for catching.

**9. A self-retracting line for people does not fit our robot.**
- *Value:* rated for 59 to 141 kg. Locks only when pulled out fast enough. The manual warns that sand or grain may give way too slowly. Not for suspension. Typical figures for the models listed: 0.7 m to stop, up to 5.9 or 7.8 kN peak.
- *Source:* [FallTech DuraTech manual, Rev F](https://cdn11.bigcommerce.com/s-1wxw1202sk/content/product_documents/instruction_manuals/MSRD15_Rev_F_061623_EN_BOOKLET.pdf), 3.5, 4.1, 5.3.1 and Table 1B.
- *Our step:* damping mode, or legs that fold slowly, look like the sand case. And 0.7 m is more than a robot can sink before its knees land. The 0.7 m was not measured with 43.5 kg.
- *Evidence:* maker's specification, one maker. *Confidence:* high on weight range, medium on the slow collapse. *Affects:* any later parts list.

**10. Robot frames are sold without a load rating that we could find.**
- *Value:* the G1 frame costs $1,485 at [RobotShop](https://www.robotshop.com/products/unitree-g1-gantry-support), with no load, weight or warning on the page we got. A search extract of that shop lists a 38¾ × 33½ inch base and 82 inch height. We did not see that on the page itself.
- *Also:* [CeiliX](https://www.roboticstomorrow.com/content.php?post=27437) announced a ceiling rail that follows a robot by camera: 200 kg hoist, up to 1.0 m/s. It does not say how a fall is stopped.
- *Evidence:* vendor claims. *Confidence:* medium. *Affects:* our tipping sum.

**11. A line that pulls spoils the test.**
- *Value:* on a 3.4 kg robot, a fixed support arm dragged the robot and gave a body pitch figure of 0.156 against 0.053 rad with a yielding arm. The authors used elastic ropes, a force sensor, and lowered the support as learning went on.
- *Source:* [Robot Trains Robot](https://arxiv.org/html/2508.12252), introduction and Table 1.
- *Second source:* [HAFO](https://arxiv.org/html/2511.20275v4) reports that ordinary G1 programs took rope swing for a fall and oscillated. Only a program trained with a rope model could start while hanging.
- *Evidence:* measured in one laboratory each. *Confidence:* medium, small robot in the first. *Affects:* FALSESTOP stage 4.

**12. Against us: safety lines can slow a team down.**
- *Value:* some bipedal teams banned them early in development for this reason. The authors' own team, and another, skipped most tasks at a rehearsal without lines because they feared a fatal fall.
- *Source:* [What happened at the DARPA Robotics Challenge, and why?](http://chenggang-liu.com/publications/jfr-what.pdf), PDF p. 10. The finals banned safety lines: [IEEE Spectrum](https://spectrum.ieee.org/darpa-announces-tasks-for-drc-finals).
- *Also:* a 45 kg Digit walked outdoors for a week without a gantry and without a fall, after long simulation: [arXiv 2303.03381](https://arxiv.org/html/2303.03381v2). A 14.5 kg open robot is advertised as needing none: [AGILOped](https://arxiv.org/html/2509.09364v1).
- *Evidence:* teams' opinion, and one group's field report. *Confidence:* medium. *Affects:* how long to stay in stage 4. It does not argue for skipping it.

**13. A winch that follows the robot can catch with almost no slack.**
- *Value:* an 11 kg planar biped. The support stayed 2 cm away, pushed with under 3% of the robot's weight, then lifted it 8 cm within 0.4 s. Motors were stopped first. Triggers: a body point too low, or a joint out of range.
- *Source:* [arXiv 2111.14972](https://arxiv.org/pdf/2111.14972), sections IV and VI.
- *Evidence:* measured, one failure shown. *Confidence:* medium; the robot moved only in a plane. *Affects:* a later, better support.

**14. A line can also pull a robot over.**
- *Value:* the 7,700 N crawler Dante II fell partly because of a bad line angle. Its designers calculated, not measured, 13,600 N for a short free fall: 1.8 times its weight.
- *Source:* [Carnegie Mellon, 1997](https://publications.ri.cmu.edu/storage/publications/pub_files/pub1/krishna_murali_1997_1/krishna_murali_1997_1.pdf), pp. 1 and 2.
- *Evidence:* field report and estimate. *Confidence:* high. *Affects:* keep the hook above the robot.

**15. Simulators use a much softer rope than a sling.**
- *Value:* 5,000 N/m and 800 N·s/m by default.
- *Source:* [Isaac Sim virtual gantry](https://docs.isaacsim.omniverse.nvidia.com/latest/robot_simulation/ext_isaacsim_robot_setup_virtual_gantry.html).
- *Our step:* a simulated catch at that value shows 1.2 kN for 100 mm, a third of the nylon sling's. *Evidence:* maker's documentation. *Confidence:* high. *Affects:* any simulation of ours with a line.

## Mistakes others made, in one list

| Mistake | Source |
|---|---|
| Balance program running with the feet in the air | 6, 11 |
| Hung where a pull looks like a fall | 6 (cause disputed), 11 |
| Frame too light for a thrashing robot | 6 |
| Hook not above the robot | 14 |
| Fixed support drags a walking robot | 11 |
| Shock load on a lifting sling, or a knot in Dyneema | 8 |
| Staying on the line so long that nobody trusts the robot | 12 |

## Contradictions with our pages

| File, line | It says | What we found |
|---|---|---|
| `library/standards/SECOND.md` 8 | 1.8 to 2.7 kN for 50 or 100 mm | True only for a line of 36 to 54 kN/m, because it assumes 50 mm of stretch. A 0.6 m nylon sling gives about 2.8 to 3.7 kN, Dyneema 3.8 to 5.2 kN. **Name the line** |
| `library/standards/SECOND.md` 7 | "nearly tight" support while stepping | One laboratory stepped in place, and one stood, on a *slack* cable (3, 4). A side step needs about 60 mm, and a pulling line spoils the test (11). Better: short, measured slack that carries no load |
| `library/followup/stop-button.md` 144 | A loose line is not a stand, so use the two-step button | The Digit team cut power on a slack cable on purpose (4). Both can be right: a direct cut needs a line that is rated, short and overhead. Ours is not yet any of these. **Keep the rule until card B is done** |
| `topics/BALANCE.md` 99 | The robot should hang from a stand in early tests | Right, but add: no balancing while the feet are in the air (6) |
| `topics/FALSESTOP.md` 187 | 100 hours on a tether, count unexplained stops | A pulling line can cause or hide a stop. Log the line force and count only slack hours |
| `library/standards/accidents.md` 193 | A tether for every early walking test | Supported by practice (1 to 5). Finding 12 is the other side: set an exit rule |

**No conflict:** SECOND-2 line 48 has twice the weight at zero slack. Our sum agrees.

## What remains unknown

- **The real catching force of a humanoid.** Seven searches for tether force, load cell and gantry found none. Only a few papers were read closely, so one may exist.
- **How stiff a real line is at 1 to 4 kN.** We scaled it from harder drops.
- **How much slack laboratories use.** Nobody we read gives a length.
- **Whether our torso can take 3 kN through one eye.** No structure has been designed for it.
- **What closed brakes change.** A locked robot topples like a post and may swing. Our sum is for a straight drop.
- **What a frame for robots is rated for.** Unverified for every product we saw.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**Card A. How hard does our chosen line catch?**
- *Why:* it sets the load for hook, frame and robot.
- *Method:* a 43.5 kg dead weight, no robot, no power. Load cell in the line, sampled at 1 kHz or more. Release by a remote pin at 0, 25, 50 and 100 mm. Nobody within the fall and swing area.
- *By hand:* 0.85, 1.5, 1.9 and 2.4 kN at 44 kN/m.
- *Would change our minds:* more than 3 kN at 100 mm, or more than 60 mm of stretch.
- *Load:* hardware. *Priority:* high, before any hung robot.

**Card B. Does a direct cut on a short slack line keep knees and hands off the floor?**
- *Why:* it decides whether stop-button.md line 144 can be relaxed.
- *Method:* add a one-way spring line to our simulated robot. Use 25, 44 and 124 kN/m and 25, 50 and 100 mm. Stop it at random moments while stepping, once limp and once with all brakes closed. Record line force, lowest point and line angle.
- *By hand:* a straight drop at 44 kN/m and 50 mm gives 1.9 kN and 92 mm. Swinging adds to it.
- *Would change our minds:* floor contact of knee or hand in more than 5% of runs, or more than 3 kN.
- *Load:* heavy. *Priority:* high.

**Card C. Does the frame tip?**
- *Why:* finding 6.
- *Method:* on paper first: line angle and force from card B against the frame's base, height and weight. Then a slow sideways pull on the real frame, measured, without the robot.
- *By hand:* a weightless 0.85 m wide, 2.08 m high frame tips at 11.5°. A robot 0.3 m off centre makes 23°.
- *Would change our minds:* a frame that holds 3 kN at 25° without lifting a foot.
- *Load:* light, then hardware. *Priority:* high.

**Card D. What does our balance program do while hanging?**
- *Why:* findings 6 and 11.
- *Method:* simulation only. Hang the robot with its feet 50 mm up, start the program, record joint speeds and line force. Repeat with the "line carries weight" block.
- *By hand:* no sum possible. With no floor to push on, the program's corrections cannot work, so we expect joints at their limits.
- *Would change our minds:* calm joints without the block.
- *Load:* light. *Priority:* medium.

**Card E. How much line force upsets a standing robot?**
- *Why:* it replaces our guessed 10% limit.
- *Method:* simulate a steady upward and a sideways pull of 0 to 100 N at the shoulders. Count false stops.
- *By hand:* a sideways force P at 1.1 m tips a stiff robot when P × 1.1 m > 427 N × 0.09 m. That is 35 N. The 1.1 m is a guess; 0.09 m is the sole edge used in `library/fall/pushes.md`.
- *Would change our minds:* false stops below 20 N.
- *Load:* light. *Priority:* medium.

## Sources

**Opened.** "Text" means we read passages found by word search in the file itself. "Tool" means a page-reading tool gave us its contents.

| Source | What we read | How |
|---|---|---|
| G1 user manual, reseller edition | Hanging, lowering, shutdown, emergency stop | Text |
| AgiBot X2 start-up guide | 2.1.1 and shutdown | Tool |
| Unitree deployment readme | All | Tool |
| ATRIAS 2016 | Passages on cable, gantry, boom | Text |
| arXiv 2309.14546, 2506.01141 | Passages on the gantry | Text |
| Hoist Magazine; Cleanroom Technology | Whole articles. The second adds no figures | Tool |
| Futurism; Fox News | Whole articles | Tool |
| Yang and Pai 2011 | Methods, Table 1, twice | Tool |
| DMM sling tests; Sierra Descents | Table twice; article | Tool |
| CES and John F Hunt sling leaflets | Shock-load lines only | Text |
| FallTech manual | Limits, capacity, locking, Table 1B | Text |
| RobotShop, US and Canada; CeiliX article | Whole pages | Tool |
| Robot Trains Robot; HAFO; AGILOped; arXiv 2303.03381 | Support, force and falls | Tool |
| DARPA contest paper | Every passage with "belay" | Text |
| IEEE Spectrum on the finals | Rules on lines | Tool |
| arXiv 2111.14972 | Controllers, results | Text |
| Dante II tether paper | Load passages | Text |
| Isaac Sim virtual gantry | Defaults | Tool |
| Black Diamond anchor tests | Set-up. Its forces are only in a picture, so not used | Tool |

**Opened but not used.** A dummy test of a self-locking device, [PMC9566115](https://pmc.ncbi.nlm.nih.gov/articles/PMC9566115/). Its accelerations, about 0.18 g, do not look like a stopped fall.

**Could not open.** 3M Nano-Lok manual (403). Maverick and RoboStore frame pages (429). OECD incident page, heise and Weston Robot's safety page (no connection). Two trade pages on the Edinburgh hoist (403). A Michigan thesis on falling bipeds (too large). DARPA's own rules were not found.

**Not read.** The fall-protection standards ANSI Z359.14 and EN 360, and the sling standard EN 1492, are sold.
