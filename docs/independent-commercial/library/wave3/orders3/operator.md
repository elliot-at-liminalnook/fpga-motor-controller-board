# Operator mistakes: ten rules for starting and stopping the robot

> **Corrected after the citation audit, 2026-12-23.** Where this page differs from [REPORT](REPORT.md) or [SECOND](SECOND.md), those count.

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Project numbers are our simulation or estimates. This is a proposal, not a safety assessment, and nobody has approved it as a procedure.*

† means read through a summarising page reader, not word by word.

## The answer

**Plan for the person to make mistakes. Let the robot refuse the wrong step, and keep the list for people short.**

- **Good operators fail under time pressure.** In the 2015 DARPA robot contest all six top teams had a major operator error. It cost a fall, a reset, a long delay or a task (finding 1).
- **Many recorded mistakes sit at the edges of a run:** starting, handing over, clearing a fault (findings 3, 4, 5). These are cases, not a measured share.
- **A list alone is weak.** One robot fell because a listed step was skipped (finding 1). In Ontario, making a checklist compulsory in 101 hospitals gave no clear gain (finding 7).
- **"It stands still" is the most dangerous reading of a robot** (findings 5, 6).
- **Practised people in a lab did much better.** In 33 timed runs of NASA's Valkyrie humanoid, 10 ended in a fall. The paper blames none on the operator (finding 11).
- **We found no published rate of operator mistakes for walking humanoids.** Our ten rules mostly carry over evidence from other machines.

## Ten rules for our start and stop

"Evidence" says how much is known. "Judgement" means we chose it.

| # | Rule | Why | Backing |
|---|---|---|---|
| 1 | **One red button, one meaning, one place.** It is a wired button. No key combination, no screen button, and it is never part of a start | One maker's stop keys changed between two software versions, and the same keys are also a normal start step (finding 8) | Makers' documents |
| 2 | **One person holds the stop and does nothing else.** The other gives orders | The person giving orders is busy when things go wrong (finding 1) | Common practice, no trial |
| 3 | **The robot tests itself. The person ticks at most seven things it cannot see.** The start stays refused until all are ticked | Tick marks are thought to help, but the old estimate is for lists of over ten items (finding 7) | Estimate, not for our short list |
| 4 | **Stop button first on the list. Say the value, not "checked".** After any interruption, start the list again from the top | Critical items first, before somebody interrupts (finding 7) | Field study, design advice |
| 5 | **A start needs three acts:** call "starting", press start, then the operator asks for motion. **A request made before the press never counts** | A waiting engine-kill order crashed a second, healthy aircraft (finding 3) | One accident |
| 6 | **The screen shows one large word for the state,** who is in control, and what the robot waits for. "Waiting, will move" must look different from "locked" | People misjudge whether a robot is live (findings 5, 6) | Accident reports, small experiment |
| 7 | **Offer only what is allowed now.** No lists of similar names. Show the chosen motion as a picture before it runs | Two wrong choices from menus at one contest team, and one "forward" pressed for "back" (finding 1) | Contest reports |
| 8 | **The robot stops its own plan first, then asks.** While stepping, "stop" means foot down and stand, never a halt in mid step | One team's detector saved several falls, because stopping gave the operator time (finding 1). But one Valkyrie fall came from breaking off a walk (finding 11) | Two teams' reports |
| 9 | **No clock and no new step in a live session.** Practise each stop on the simulated robot first. Stop for the day after two unexplained stops | Teams blamed rushing and little practice (finding 1) | Contest reports. "Two" is judgement |
| 10 | **After a stop: hands off, support, plug out, then look.** Write the cause before the next start. "Unknown" is an allowed answer and sends the robot back one stage | More than half of US robot deaths mention maintenance (finding 4) | Accident records |

**Two strong limits.** Rule 8 cannot replace rule 1. And no rule here permits a person in reach of a powered joint.

### The person's list before a start

1. **Stop button:** pressed, the screen showed the press. Released, the robot stayed off.
2. **Area:** I see nobody inside the line, and I name the people present.
3. **Line above the robot:** attached, and "slack" or "carrying", as the stage asks.
4. **Key position:** read aloud, HANG, LINE or FREE ([modes](modes.md)).
5. **Program and motion:** name and number read from the screen, same as on paper.
6. **Stop person:** says "hand on stop".
7. **Operator:** says "starting". Waits for "clear".

Everything else in [STOPBOARD](../../../topics/STOPBOARD.md), "Test at every start", should be the machine's work. The screen shows one line per failed test.

### What to do at a stop

- **Unsure? Press.** Nobody has to justify a press.
- **Say "stop" aloud** while pressing.
- **Count about four seconds** before judging a walking robot. Our planned button lets it put its foot down first: up to 3.6 s from press to no power ([stop button](../../followup/stop-button.md)).
- **Do not press start to free a person.** That page has its own section.
- **Do not send it to a crouch from memory.** The screen decides (next table).

## What it would change in our design

| Change | Page | Cost |
|---|---|---|
| Lock out "crouch" when a knee or ankle pitch has stopped, or a whole leg was cut. The person sees "crouch: not allowed, left knee stopped" | `topics/ROBOTSTOP.md`, rule 4 | Code, and a joint name that can be wrong (never tried there) |
| Split "Test at every start" into machine tests and the seven human items. Put the stop button first | `topics/STOPBOARD.md:246` | A text change, later code |
| Tie the computer's start request to this press. The written board program already forgets a press after 10 s and wipes it at a stop (`fw/decide.h`, `sb_branch`). It keeps no old request either. But a computer that repeats an old request would still be obeyed after a new press | `library/followup/stop-button.md`, `topics/BOARDFIRMWARE.md` | One number shown by the board and repeated by the computer, new proofs |
| Sound a tone during ASKED and STANDING too. Today only LOCKED has an alarm | `library/followup/stop-button.md:44` | A buzzer output. Processor pins not checked |
| Stop button at least 25 mm across, on the front face of its box, no flap | same | None known. Risk: more accidental presses |
| Record each press, each refused start and the stated cause | `topics/TELEMETRY.md` | A few bytes per event |
| Add "operator drill passed" to the gates before stepping | `library/support/sequence.md`, stage G | Hours of practice, no parts |

The two-person rule, the lamp and the key are already proposed in [modes](modes.md). We only add evidence.

## Hand sums

**1. How much do tick marks help?** The rates are for lists of over ten items, so only the 12-item sum applies. If items are missed independently:
- 12 items, no marks: 1 − 0.99^12 = **11%** of lists miss something. With marks: 1 − 0.997^12 = 3.5%.
- 7 items: no rate was read for short lists, so no sum. *(An earlier sum here was withdrawn.)*
- Even with marks some lists miss an item. That is why the machine must refuse, not only remind.

**2. How far does our robot walk before a surprised person presses?**
- Slow estimate for a surprised hand: 1.42 s (finding 6). Our simulated walk advances about 0.1 m per 0.96 s step.
- 1.42 × 0.1 / 0.96 = **0.15 m**. Then up to 3.6 s until the power is off.
- The distance people must keep is therefore set by a **falling** robot, not by the reaction time.

**3. What do clean drills prove?** 30 drills without a mistake still allow 1 − 0.05^(1/30) = **9.5%** mistakes, at 95% confidence.

## Findings

**1. Operator error was the leading problem at the 2015 DARPA Robotics Challenge.**
- *Value:* the top six teams all had a major operator error. The authors call operator errors the robots' "biggest enemy". Several cases are named on the authors' event page†:
  - MIT: the step "driving controller off" was on the checklist and was skipped. The robot fell out of the car and broke an arm.
  - TRACLabs: similar footstep patterns in a menu, the wrong one chosen. Next day a wrong script.
  - KAIST: "forward" pressed instead of back, in a panic.
  - NimbRo: the stair motion was started instead of getting out of the car.
- *Our tally from that page:* about 20 falls or tips, 5 with operator error named, at least 7 with no cause given. Treat it as rough.
- *Their cure:* few options, no typing, no check boxes, a green go button and a much larger red stop button. Stopping early gave the operator time to step in.
- *Conditions:* self-reports, remote control over a poor link, a one-hour clock.
- *Source:* [Atkeson and others, "What Happened at the DARPA Robotics Challenge, and Why?"](http://chenggang-liu.com/publications/jfr-what.pdf), PDF pages 2, 5 and 7; [event page](https://www.cs.cmu.edu/~cga/drc/events)†; [MIT team page](https://paladin.mit.edu/)†.
- *Type:* user reports. *Confidence:* high that the errors happened, medium for the shares. MIT's own page says "human programming error", not a skipped list item.
- *Affects:* `topics/ROBOTSTOP.md`, rules 2, 5, 7, 8, 9 here.

**2. Skilled drone crews made errors in 31 of 34 missions, but nearly all before or after the flight.**
- *Value:* 51 errors, of which about 37 are data files in the wrong format or missing. 35 were steps of the procedure, 16 were skill. Only 3 fell in the flight itself. Five errors ended four missions. None damaged an aircraft.
- *Also:* all crews were trained and had a written reminder slip. Procedure errors grew over the four days. The authors suspect tiredness, unproven.
- *Conditions:* small drones after Hurricane Ian, 2022. "Error" includes wrongly filed data.
- *Source:* [Murphy, Manzini and Peres, SSRR 2024](https://par.nsf.gov/servlets/purl/10566649), abstract, sections III.D, III.E and IV.A.
- *Type:* measured from logs. *Confidence:* high for the counts, medium for carrying them over.
- *Affects:* rules 3, 9, 10. **Also evidence against us:** error-filled missions rarely hurt the machine.

**3. Drone accidents show what bad stop orders and hand-overs do.**
- *Value, share of accidents with a human factor:* Hunter 15 of 32, Shadow 5 of 24, Pioneer 68 of 239, Predator 67%.
- *Shadow:* after a crash the crew sent an engine-kill order. The damaged aircraft never got it. The order waited, reached the next aircraft and crashed it. The screen did not show that it was waiting.
- *Predator:* in a hand-over the list was done in the wrong order. Engine and stabiliser went off. Separately, the keys for the lights were almost the same as those for engine cut-off. Leaving the autopilot took four menus and about 7 s.
- *Source:* [Williams, FAA report AM-04/24](https://rosap.ntl.bts.gov/view/dot/5920/dot_5920_DS1.pdf), pages 4 to 11.
- *Type:* accident records, sorted partly by the author's judgement. *Confidence:* high for the cases, medium for shares. Machine faults were as common or more so in most types.
- *Affects:* rules 1, 5, 7; `library/orders/SECOND.md` (old orders).

**4. People die around robots while fixing them, not only while running them.**
- *US deaths, 1992 to 2017:* 41. In 32 the robot moved under its own power. Maintenance is mentioned in 24, and 12 of those were unjamming, cleaning a sensor or fault finding.
- *Korea, 2009 to 2019†:* 369 injuries. 46% in operation, 43% in maintenance, 11% in set-up.
- *US severe injuries, 2015 to 2022:* 77 accidents, 54 of them with fixed robots. The abstract gives no split by cause.
- *Source:* [Layne 2023](https://stacks.cdc.gov/view/cdc/230667/cdc_230667_DS1.pdf), page 458, results; [Korean study 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8640605/)†, section 3.1; according to PubMed, Sanders and others 2024 ([DOI](https://doi.org/10.1016/j.apergo.2024.104324)), abstract only.
- *Type:* official records. *Confidence:* high for the US counts, medium for Korea. No count of robot hours, so none of these is a risk per hour.
- *Affects:* rule 10. These are factory arms, not humanoids.

**5. "I thought it was off" is a named accident pattern.**
- *Value:* in 262 accident reports, misjudging the robot's state was linked with nine kinds of robot fault. Starting it by accident and starting it without telling others are also listed.
- *Limit:* the paper prints no count per kind of mistake.
- *A death in 1984:* a trained man with 15 years at the work went in behind a running robot. It pinned him and kept pushing. He had been warned. In the five deaths compared there, all victims were experienced.
- *Source:* [Guo and others, ICCEPM 2024](https://koreascience.kr/article/CFKO202431947128280.pdf), pages 1090 to 1094; [Sanderson and others 1986](https://stacks.cdc.gov/view/cdc/185036/cdc_185036_DS1.pdf), pages 18 to 20.
- *Type:* accident reports, coded by the authors. *Confidence:* medium.
- *Affects:* rules 5, 6, 10. **Experience does not protect.**

**6. A pause looks safe, and a surprised hand is slow.**
- *Pause:* people judged a robot that paused 3 or 4 s as completely safe to reach under. The researcher disagreed.
- *Letting go of a button* when the robot moved the wrong way: 0.53 s on average, 1.42 s at two standard deviations. Eleven people.
- *Pressing a stop* when they knew something would come: 6 cm overrun at 15 cm/s, 10.9 cm at 45 cm/s. Nine men. By hand: 0.40 s and 0.24 s.
- *Source:* [Helander and Karwan 1987](https://stacks.cdc.gov/view/cdc/185217/cdc_185217_DS1.pdf), PDF pages 12 and 17, reporting Japanese studies we did not open; [1989 paper](https://stacks.cdc.gov/view/cdc/185415/cdc_185415_DS1.pdf), results.
- *Type:* measured, small groups. *Confidence:* medium.
- *Affects:* rule 6, and `topics/ROBOTSTOP.md:228`, which it supports.

**7. Checklists: large gain in one study, none in a larger one.**
- *Eight hospitals:* deaths fell from 1.5 to 0.8%. *All of Ontario, 101 hospitals:* 0.71 to 0.65% in hospital or within 30 days after surgery, adjusted, which may be chance (P = 0.13).
- *Cockpits:* a list of over ten items without tick marks was estimated to lose 1 item in 100, with marks 3 in 1,000. Advice: critical items first, short lists, state the wanted value, a closing call. Pilots rarely used the agreed "hold" call when interrupted. Time pressure is named as a cause of skipping.
- *Source:* according to PubMed, Haynes 2009 ([DOI](https://doi.org/10.1056/NEJMsa0810119)) and Urbach 2014 ([DOI](https://doi.org/10.1056/NEJMsa1308261)), abstracts; [Degani and Wiener, NASA CR-177549](https://ntrs.nasa.gov/citations/19910017830), pages 36, 66 and 67. The 1 in 100 comes from Swain and Guttman 1983, not opened.
- *Type:* measured (hospitals), estimate (tick marks), field study (cockpits). *Confidence:* high that results differ, low for the exact gain.
- *Affects:* rules 3, 4. No trial of a robot start list was found.

**8. Stop controls on today's walking robots are not alike.**
- *Unitree G1, reseller's manual:* version 1.0.4 stops with L2 + B, version 1.0.2 with L1 + A. The same keys are a normal step of every start. The robot then sinks to the floor.
- *Spot:* one level cuts power at once, the other sits first. The maker warns that an abrupt cut drops the robot, and prefers sitting first†.
- *NVIDIA's guide for the G1:* no built-in stop button. At least two people, one as safety monitor†.
- *Source:* [G1 manual](https://www.docs.mybotshop.de/downloads/G1_User_Manual.pdf), pages 12, 17 and 28; [Spot robot services](https://dev.bostondynamics.com/docs/concepts/robot_services)† and [stop service](https://dev.bostondynamics.com/docs/concepts/estop_service)†; [NVIDIA](https://nvidia-isaac.github.io/GR00T-E2E-Reference-Workflow/real-robot-workflow/g1-introduction-and-safety.html)†.
- *Type:* maker's and reseller's instructions. *Confidence:* high for the text. No accident from the changed keys was found.
- *Affects:* rules 1, 2; `library/followup/stop-button.md`.

**9. A bigger stop button on the front is reached faster, by very little.**
- *Value:* 25 mm on the front face 0.110 to 0.121 s, 13 mm on the top or side up to 0.169 s. This is hand travel only, without reaction.
- *Conditions:* 12 young men, mock hand control, 1989.
- *Source:* [Collins, NIOSH](https://stacks.cdc.gov/view/cdc/204720/cdc_204720_DS1.pdf), table 1 and conclusions.
- *Type:* measured. *Confidence:* high for the direction. The gain of 0.06 s is small beside 0.5 to 1.4 s of surprise.
- *Also:* a 1986 thesis found an open button faster than one behind a guard, with fewer misses. A 3-inch mushroom head beat a 7/8-inch button ([Guinter](https://digitalcommons.njit.edu/theses/1439)†, abstract only, no numbers).
- *Affects:* button choice. **Having a hand already there matters more than size.**

**10. Drones arm with a held gesture and disarm by themselves.**
- *Value:* PX4 asks for 1 s of holding. It disarms if no take-off follows within 10 s. In manual modes it can be switched off in flight.
- *Source:* [PX4 guide](https://docs.px4.io/main/en/advanced_config/prearm_arm_disarm)†.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* agrees with our READY state, which falls back to OFF after 10 s. Our start press is 0.1 s, ten times shorter.

**11. The one counted humanoid series blames the robot, not the person.**
- *Value:* 33 timed runs: 19 good, 10 falls, 4 stuck while walking. Causes given for the falls: toe stubs 4, position drift 2, balance program 2, step planner 1, **a walk broken off 1**.
- *The broken-off walk:* the robot paused after touching a vehicle. Stopping the plan exposed a fault in the program, and it fell.
- *Also:* the robot stood still for half of the best run while the operator prepared the next order.
- *By hand:* 0 operator falls in 10 still allows 1 − 0.05^(1/10) = 26%.
- *Conditions:* lab, the developers were the operators, no rival teams.
- *Source:* [NASA Valkyrie, arXiv 1910.00761](https://arxiv.org/pdf/1910.00761), section V and table II, PDF page 6.
- *Type:* measured. *Confidence:* high for the counts, medium for "no operator error": the paper sorts by robot cause and may not have looked for it.
- *Affects:* **evidence against putting the operator first.** For us, a stop in mid walk needs its own test, as `library/support/sequence.md` stage G asks.

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| `topics/STOPBOARD.md:244` | A person releases the stop button and asks again | Stop and start must be separate acts (rule 1). `topics/BOARDFIRMWARE.md:57` already corrects this; STOPBOARD was not updated |
| `topics/STOPBOARD.md:246-259` | Twelve tick boxes, the stop button last and only once a day. Not said who ticks | Critical items first, short lists (finding 7). [stop-button.md:364](../../followup/stop-button.md) already asks for a press before each session |
| `topics/ROBOTSTOP.md:30` | Whether a crouch is safe depends on the joint. A person is called | Nobody should have to recall that table under stress (finding 1). The machine must block it |
| `library/followup/stop-button.md:44` | An alarm in LOCKED only | A robot that stands still but can still move is the misread state (findings 5, 6) |

**Conflict between sources:** Atkeson wants no check boxes. Degani and Wiener favour a way of marking items. We read them as two moments: marks before the start, none during motion.

**Evidence against our own plan:** the two-step stop asks a frightened person to wait up to 3.6 s while the robot still moves. They may press again, pull the plug or run in. No source we opened tested that.

## What remains unknown

- **Mistakes per hour or per start** for humanoids. Searches on humanoid incidents, logged humanoid failures, robot contests, remote control and accident studies gave single cases and one counted lab series (finding 11).
- **Whether a second person really helps.** We found it as advice, not as a trial.
- **Touch screen against a real stop button.** One search found no direct test.
- **Which way a frightened person errs with a two-step stop.**
- **The task split in the US severe injury reports.** The full paper was not opened.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Hardware cards are proposals, not approved procedures.**

**A. Does a person press in time, and wait?** *Priority 1.*
- *Why:* our stop has a 3.6 s tail nobody has tried on people.
- *Method:* a screen shows recorded runs of the simulated robot. A real button on the table, no robot. 30 runs, 10 with a planted fault, order unknown to the person.
- *By hand:* press after 0.5 to 1.4 s. Second presses in some runs.
- *Changes our minds:* median over 2 s, or more than 1 in 10 people try to do something else before 3.6 s. Then the stop needs a countdown sound or a shorter timer.
- *Load:* light to replay stored runs. Needs a small program.

**B. Can old requests start the robot?** *Priority 1.*
- *Why:* finding 3, the waiting order. The board has no such memory, by reading. The robot computer and the bus queue might.
- *Method:* feed the stop board's program a start request that repeats without end. Then press stop, release it and press start.
- *By hand:* it starts about 20 ms after the button is let go (`T_LOOSE`), although no operator asked again.
- *Changes our minds:* no start. Then the extra number is not needed.
- *Load:* light.

**C. Which list loses fewer items?** *Priority 3.*
- *Method:* one person, 40 pretend starts on a dead table model, planted faults. Twenty with the 12-item list, twenty with 7 items plus a refusing screen.
- *By hand:* 11% of the 12-item lists with a miss (sum 1), so about 2 in 20. For 7 items no rate is known.
- *Changes our minds:* no difference. Twenty each can only show a large one.
- *Load:* light.

**D. Is the state word read right?** *Priority 2.*
- *Method:* show ten people each state screen for 2 s. Ask: "Can it move now?"
- *By hand:* no figure known.
- *Changes our minds:* one wrong "no" for a live robot. Redraw that screen.
- *Load:* light, no robot.

## Sources opened

**Read in the text itself, in the parts named**
- Atkeson and others, DARPA contest paper: sections 2.1, 2.6 and the discussion.
- Williams, FAA AM-04/24: results, all aircraft, conclusions.
- Murphy, Manzini and Peres 2024: abstract, error counts, discussion.
- Layne 2023: results and tables.
- Sanderson and others 1986: literature, findings, recommendations.
- Guo and others 2024: method, results, limits.
- Helander and Karwan 1987, and Etherton, Helander and Karwan 1989: speed, reaction and pause passages. Old scans, some characters misread.
- Collins 1989: table 1, conclusions.
- Degani and Wiener, NASA CR-177549: tick marks, holds, appendix A.
- Unitree G1 manual from a reseller: start, stop and mode pages.
- Valkyrie paper, arXiv 1910.00761: section V and table II.
- PubMed abstracts: Sanders 2024, Haynes 2009, Urbach 2014.

**Read through a page reader (†)**
- CMU event page, MIT team page, Korean study of 369 accidents, Spot developer pages, PX4 guide, NVIDIA guide for the G1, abstract of Guinter's thesis.
- A paper on one operator with several robots ([arXiv 2404.17759](https://arxiv.org/html/2404.17759v1)): no error counts, not used.

**Not opened, or not readable**
- Norton and others 2017, robot operators at the DARPA finals: the copy came back empty. It is the best missing source.
- Carlson's thesis on field robot failures: abstract page only. It says slips are more common than mistakes, without a share.
- Japanese study of older people's reactions (JNIOSH SRR-No13-5): scan opened, table not readable enough to use.
- A mirror of Unitree's developer pages: connection failed.
- Swain and Guttman 1983, Sugimoto 1984 and Nagamachi: known only through the papers above.
