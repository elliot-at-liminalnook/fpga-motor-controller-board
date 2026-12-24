# Machines rarely recognise a wrong order. They limit how far and how fast a wrong order can go, and they always keep room to stop

**Answer.** An order can be complete, on time and smooth, and still be wrong. Published work points three ways:

1. **Sudden errors are findable.** Checking each order against the last one catches jumps.
2. **Slow drift is mostly not findable from the orders alone.** On recorded data from a real surgical robot, a detector that read only the orders found a step of 0.29 mm at the tip. It found no slow ramp at any size tried ([finding 1](#findings)).
3. **So cars, robot arms and aircraft put a fence around the order.** The fence is a range, a speed, a rate of change, and the question "can I still stop from here?". Only a second source of truth finds more: another sensor, another computation, or a goal announced beforehand.

**For our joint:** build the fence, and do not call it a drift detector. The fence proposed in [ours.md](ours.md) keeps too little room for a falling arm. By hand it needs about 0.30 rad at 4.7 rad/s downwards, not 0.11 rad ([sum](#hand-sums)).

Nothing here was run, built or measured by us. Numbers for our joint are our simulation or hand sums. Written 2026-12-23. The sister page [ours.md](ours.md) lists the holes in our own design. This page is the outside evidence.

## Words

- **Drift:** each order is close to the one before, but the whole plan runs away.
- **Envelope, or fence:** fixed limits an order must stay inside, whatever the planner wants.
- **Residual:** the difference between what a model expects and what is seen. An alarm sounds when it passes a threshold.
- **Run-time assurance:** a small, simple checker watches a complex controller and takes over with a simple safe action.
- **Common failure:** two "independent" checks that are wrong at the same time for the same reason.
- **False stop:** the checker stops a healthy machine.

## What it would change in our design

| Change | Why | Evidence |
|---|---|---|
| **Let the fence look ahead with the real stopping distance,** different for up and down | v² / 200 forgets the 28 ms before the brake grips, and gravity | Our own prediction table; findings 5, 6 |
| **Say "limits a drift", never "finds a drift"** | A range and a speed limit only cap the damage | Findings 1, 2, 4 |
| **Choose the speed limit by what a person can survive or react to,** not only by what healthy work needs. Use a lower limit when a person is near | A drift inside the fence is obeyed. Its speed is then the only protection | Finding 4 |
| **Add a check on how fast the order's speed may change** | Cheap, used by a commercial arm. It catches a planner that restarts or switches plans | Finding 3 |
| **Announce the goal first,** where the robot makes planned moves | Only a second statement of intent can show that a smooth plan is wrong | Finding 8; idea already in ours.md |
| **Do not pay for a second full planner yet** | Useful, but copies share errors, mostly from the same written specification | Findings 7, 8 |
| **Change the simulated drift fault** so that it fades in | Ours starts with a speed step. A rate check would catch the step and look better than it is | [Hand sum 2](#hand-sums) |

## Findings

**1. A detector that reads only the orders sees steps, not drift.**
- **Value:** smallest detectable step in the order stream 0.0389° at the joint, 0.29 mm at the tip. Ramp and noise: not detected at any size tried. "Detectable" means a 90 % chance of ranking a bad window above a good one, in windows of 227 ms.
- **Value, with other signals:** following error finds a changed target from 2.85 mm and a changed motor torque from 0.53 mm.
- **The authors add:** a drive that follows better hides a wrong order better. The arm obeys, so no following error is left.
- **Limit:** with a fixed false-alarm budget none of their patterns on the reported-position stream kept a usable threshold. The order-side numbers use a fitted model of the drive, not a real attacked robot.
- **Source:** Zhang, Afroze, Fei Hu, Hei, "Integrity Detection and Characterization of Malicious Injections in RAVEN II", 2026, section III parts C and D, Tables I to III, [arXiv 2609.33951](https://arxiv.org/pdf/2609.33951).
- **Type:** measured recordings, injected errors added by computer. **Confidence:** medium. A preprint, one robot, but it is our exact question and its reasoning is physical.
- **Affects:** topics/VIRTUALJOINT.md ("orders drift away"), topics/WATCHMORE.md ("order jumps").

**2. Whoever stays just under the threshold can go far. A tighter threshold costs false alarms.**
- **Value, model-based monitors on small vehicles:** 8 to 11 m off course on a 36 to 50 m trip, unnoticed by two monitors together, with angle thresholds of 45 to 82° over 1.9 to 2.6 s. Up to 30 m on 100 m, and over 100 m on 5 km.
- **Value, a later comparison:** four monitors flew 30 healthy simulated missions of about 3 minutes each. They took over for nothing in 7, 4, 6 and 3 of the 30. Two monitors that look only at a short window let a stealthy drift grow past 140 and 160 m on 5 km. Two that add the error up over the whole mission stopped its growth, at 70 m with a threshold of 60° and at 10 m with 18°.
- **Careful:** that paper reports "0 % false positives" for its own method, because it counts a false takeover only if the mission then fails. For us, 3 of 30 is the number that matters.
- **Sources:** Dash, Karimibiuki, Pattabiraman, ACSAC 2019, section 6 and Table 2, [paper](https://blogs.ubc.ca/karthik/files/2019/09/acsac19.pdf). "PID-Piper", DSN 2021, section VI parts C and E, Tables II and IV, [paper](https://people.ece.ubc.ca/zitaoc/files/Pid-Piper-DSN21.pdf).
- **Type:** measured on real and simulated vehicles. **Confidence:** medium. Attackers corrupted *sensors*, not orders. The lesson about thresholds carries over, the metres do not.
- **Affects:** topics/WATCHMORE.md, all rules with a threshold.

**3. A commercial research arm refuses orders by how they change.**
- **Value:** Franka's open client library names separate errors for: target would pass a joint limit, target too fast, jump in ordered speed, jump in ordered acceleration, start too far from the present pose, and predicted self-collision.
- **Value, the matching rate limits for the FR3 arm:** 10 rad/s² ordered acceleration and 5,000 rad/s³ jerk per joint, 1,000 N·m/s for torque. The allowed joint *speed* shrinks near the end of the range.
- **Limit:** these are the limits the library offers to stay inside. The exact trip points in the arm's own controller are not in these files. Whether all of them stop the arm is unverified.
- **Source:** libfranka, [`errors.h`](https://raw.githubusercontent.com/frankarobotics/libfranka/main/include/franka/errors.h), [`rate_limiting.h`](https://raw.githubusercontent.com/frankarobotics/libfranka/main/include/franka/rate_limiting.h).
- **Type:** code reading, through a page converter. **Confidence:** high that the checks exist, medium for the numbers.
- **Affects:** topics/STOPBOARD.md, ours.md check D.

**4. An open car-steering guard does not judge whether an order is right. It limits what a wrong one can do in the time a driver needs.** This is the closest open relative of our stop board: a separate small processor between computer and actuators.
- **Value:** it checks a list of allowed messages, largest torque, step up and down per message, largest change in 250 ms, and the gap between ordered and measured torque. For one car family: 1,500 units at most, +15 / −25 a message, 450 in 250 ms, 350 from measured.
- **Value, for angle orders:** sideways acceleration about 3.6 m/s² and jerk about 3.6 m/s³. The first is an ISO figure as quoted in the code, plus a road-tilt allowance. The jerk limit is the project's own, below ISO's 5.0 m/s³ (corrected after REVIEW.md). The project's safety page gives the aim as at least 0.9 s to move 1 m sideways.
- **Why it works there:** a driver is always present and may brake. **Our robot has no driver.**
- **It checks itself:** the checks run in two copies and are compared, but a mismatch is only recorded, not blocked. The tests must reach 100 % of the lines.
- **Source:** opendbc, [`lateral.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/lateral.h), [`safety.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/safety.h), [`toyota.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/modes/toyota.h), [`declarations.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/declarations.h), [README](https://raw.githubusercontent.com/commaai/opendbc/master/README.md); openpilot [`SAFETY.md`](https://raw.githubusercontent.com/commaai/openpilot/master/docs/SAFETY.md).
- **Type:** code reading, through a page converter. **Confidence:** high for the structure, medium for single numbers. No detection rate is published there that we found.
- **Affects:** WHERE-CUSTOM.md, topics/STOPBOARD.md, topics/BOARDFIRMWARE.md.

**5. A cobot maker checks the limits *and* whether the arm can still stop.**
- **Value:** Universal Robots lists separate functions for joint position (tolerance 5°), joint speed (1.15°/s), tool speed (50 mm/s), momentum, power, **stopping time (50 ms)** and **stopping distance (40 mm)**. The arm slows down or stops *before* a limit is passed.
- **Value:** rated performance level d, category 3, which needs two channels. Under 1.8e-7 dangerous failures an hour for each function.
- **For scale:** a tolerance of 5° is 0.087 rad, or 35 mm at our 0.4 m hand.
- **Source:** [UR safety functions table, software 10.15](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-usr-man/complianceG5/safetyFunctionsAndinterfaces/safety_functions_table1.htm).
- **Type:** maker's specification. **Confidence:** high for the functions. It gives no rate of false stops, and none of these functions claims to find a wrong plan.
- **Affects:** topics/STOPBOARD.md, topics/ROBOTSTOP.md.

**6. Theory has the same rule: accept an order only if a safe stop is still possible after it.**
- **Claim:** in the "Black-Box Simplex" design each step brings one new order plus a complete way to safety after it. The checker simulates it and accepts it only if every step stays safe. Otherwise it plays the last accepted way to safety. The controller itself need not be trusted.
- **Limit:** the proof assumes the checker's model and its measured state are right. It is shown in simulation, on groups of vehicles and up to 15 aircraft. "Safe" means inside the fence, not "what the user meant".
- **Source:** Mehmood and others, 2021, section 2, Definitions 2 to 6, Theorem 1, [arXiv 2102.12981](https://arxiv.org/pdf/2102.12981).
- **Type:** proof and their simulation. **Confidence:** high for the principle.
- **Affects:** ours.md check E, topics/ROBOTSTOP.md.

**7. A second, separately written computation finds most errors but shares some.**
- **Value, 1986:** 27 programs from one specification, a million random tests each. Pairs detected errors with a probability of about 0.995. Groups of three failed about ten times less often. Yet many failures came together.
- **Value, 2026, programs written by AI agents:** 48 programs, the same million tests. Two or more failed together on 429 tests, where independence predicts 115 (3.7 times more). Voting by three cut the mean number of failures from 387 to 131 (3.0 times). The authors trace many shared failures to hard or unclear parts of the *specification*.
- **A trap for us:** two correct programs can disagree when they compare rounded numbers. So a comparison needs a tolerance, and the tolerance lets small drift through.
- **Sources:** Knight, "Detection of faults and software reliability analysis", progress report to NASA, August 1986, pages 1 to 5, [NTRS 19870002808](https://ntrs.nasa.gov/citations/19870002808). Ron, Baudry, Monperrus, 2026, abstract and results for question 2, [arXiv 2606.20158](https://arxiv.org/pdf/2606.20158).
- **Type:** measured. **Confidence:** high that independence fails, medium that the size carries over to a motion planner.
- **Affects:** WHERE-CUSTOM.md, topics/BOARDFIRMWARE.md. Our board and drive patches come from the same few pages of rules.

**8. Aircraft: wrong but valid data got through, and the repair was a second source plus a limit.**
- **737 MAX repair:** the computer now compares two angle sensors. If they differ by more than 5.5° for a set time, the function is off for the rest of the flight. It acts once per event, its size is limited so that the pilot can overcome it, and each of the two flight computers watches the trim orders of the other.
- **A330, 2008:** one unit sent false angles marked as valid. The filter against bad data worked in most cases, but not for spikes 1.2 s apart. A 10° nose-down elevator order followed. At least 119 people were injured.
- **Lesson:** "marked valid" says nothing about "true". A filter covers only the time patterns somebody thought of.
- **Sources:** US Federal Register, 20 November 2020, 2020-25844, [text](https://www.govinfo.gov/content/pkg/FR-2020-11-20/html/2020-25844.htm) (first half read). [Flight Safety Australia](https://www.flightsafetyaustralia.com/2025/12/beast-in-the-machine/) on the A330, a secondary source: the investigators' report could not be opened.
- **Type:** regulator's rule; article about an official report. **Confidence:** high for the 737, medium for the A330.
- **Affects:** topics/VIRTUALJOINT.md (slipped joint sensor), RECOMMENDATION.md.

**9. A fence can protect well and still be unusable.**
- **Value:** a ground-collision guard for a light aircraft protected in 98.5 % of over 60,000 simulated conditions. Replayed against more than 3,000 hours of recorded real flights, it would have acted without need in over 30 % of more than 8,000 flights, mostly near airports.
- **Lesson:** the good number came from the danger cases, the bad one from ordinary work. Both must be tested.
- **Source:** US report "Analysis of the Ground Collision Avoidance System Within NASA's Expandable Vehicle Autonomy Architecture", 2025, [summary page](https://rosap.ntl.bts.gov/view/dot/82861). The full report could not be opened.
- **Type:** their simulation, and replay of real recordings. **Confidence:** medium, only the summary was read.
- **Affects:** topics/FALSESTOP.md, topics/WATCHMORE.md. Our healthy work in the full joint is 0.12 hours.

**10. Where the check sits matters: errors after the last check go straight to the motor.**
- **Value:** 2,146 faults were injected into the same surgical robot's software. Of 23 scenarios with bad inputs or a bad control program, the robot's own limit check caught 9. Six still gave unintended movement, collision or damage. Three had no effect and four hung harmlessly (the paper's own groups add up to 22, not 23). A constant wrong motor order broke cables, and so did a wrong packet written *after* the check.
- **Source:** Alemzadeh and others, SAFECOMP 2015, sections 4.1 and 4.2, Table 3, [arXiv 1504.07135](https://arxiv.org/pdf/1504.07135).
- **Type:** measured on a real robot. **Confidence:** high for this robot. Scenarios are counted, not probabilities.
- **Affects:** topics/BOARDFIRMWARE.md. It supports our plan that the board listens on the wire, after the robot computer's own checks.

**11. Combustion cars allow about half a second. Drives need less.**
- **Value:** a patent gives 500 ms as the usual allowed reaction time when an engine makes more torque than permitted. It says wrong torque on single electrically driven wheels can cause a skid in under 100 ms.
- **Source:** [US 9,511,760 B2](https://patents.google.com/patent/US9511760B2/en), description.
- **Type:** vendor claim. **Confidence:** low. The industry document behind it (the "E-Gas" monitoring concept) was not found.
- **Affects:** nothing directly. In 500 ms our arm would swing its whole range.

## Hand sums

**1. Room to stop, arm moving down.** This assumes "drive off and brake", as ours.md proposes for a fence alarm. Friction is left out.

- Turning mass 0.308 kg·m², load 17.3 N·m, so the free arm speeds up by 17.3 / 0.308 = 56 rad/s².
- Weakest cold brake: 4 N·m × 15 = 60 N·m. After it grips: (60 − 17.3) / 0.308 = 139 rad/s² of braking.
- From 4.7 rad/s: before the grip 4.7 × 0.028 + 56 × 0.028² / 2 = 0.154 rad. The speed is then 4.7 + 56 × 0.028 = 6.3 rad/s.
- After the grip: 6.3² / (2 × 139) = 0.143 rad. **Together 0.30 rad, or 119 mm at the hand.**
- **Check:** our locked prediction for a frozen program, nearly the same event, says 81 / 98 / 114 mm ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md), line 270 and below). Friction and stronger brakes explain why it is lower.
- ours.md uses speed² / 200: 4.7² / 200 = 0.11 rad, or **44 mm**. Even a planned stop needs 58 to 71 mm.
- At 6.25 rad/s: 0.197 + 7.8² / 278 = 0.42 rad, against 0.20 rad.
- **Upwards** gravity helps. At 6.25 rad/s: 0.175 − 0.022 = 0.153 rad before the grip, then 4.7² / (2 × 251) = 0.044 rad. Together 0.20 rad, which matches ours.md.

**2. Our simulated drift begins with a jolt.** `play.py` adds the full drift speed, 0.2 to 1 rad/s, from one order to the next, 2 ms later.

- That is 0.2 / 0.002 = 100 rad/s² up to 500 rad/s². The fastest healthy move, 1 rad in 0.3 s, peaks at 5.77 × 1 / 0.3² = 64 rad/s².
- So a limit of 80 rad/s² on the *order* would catch most of these runs in one or two orders. It is sure to do so from (80 + 64) × 0.002 = 0.29 rad/s.
- **The same drift faded in over 0.1 s** adds at most 1 / 0.1 = 10 rad/s² and passes. The rule finds the jolt, not the drift.

**3. What a fence leaves over.** A drift of 1 rad/s moves the hand 0.4 m/s until the range ends. With 1 rad of range left that is 1 s and 400 mm. The fence worked, and the hand still moved 400 mm wrongly.

**4. What an announced goal gives.** With 0.02 rad of room, a drift of 0.2 / 0.5 / 1 rad/s shows after 100 / 40 / 20 ms, with the hand 8 mm off. With 28 ms for the brake add 2 / 6 / 11 mm. The arm's own fall comes on top if the drive lets go.

**5. How rare a false alarm must be.** 24 joints × 500 orders × 3,600 s = 43 million checks an hour. One false stop in 100 hours allows about 1 in 4.3 billion checks. Checks one after another are not independent, so this is only a scale. No short healthy recording can show it.

## Evidence against our current advice

- **"A plain relay did nearly as well as both boards"** (VIRTUALJOINT, line 8) holds for a fault list with few wrong orders. Commercial arms spend a large part of their safety functions on limits, which a relay cannot do. The table counts faults, not how often they happen, so neither view is proven.
- **The board has the arm's angle, but not the plan.** Cars and aircraft can hand over to a person. We cannot. For a wrong plan our only outside judge is a person with a stop button.
- **More rules are not free.** Finding 9 and the 7, 4, 6 and 3 false takeovers of 30 in finding 2 say so. Our own board stopped 4 of 28 healthy machines in WATCHMORE.

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| library/orders/ours.md, 87 | Room to stop is speed² / (2 × 100), 0.2 rad at 6.25 rad/s | Right upwards. Downwards with the drive off about 0.42 rad. Our own prediction table disagrees with it too (sum 1) |
| topics/VIRTUALJOINT.md, 117 | "limits for angle and speed stored in the board" could help against drifting orders | They cap the distance. They do not notice drift (findings 1, 4). ours.md says the same of the counter |
| topics/WATCHMORE.md, 30 | "Order jumps" is the rule for wrong orders | It finds steps only. A drift of 1 rad/s leaves 0.002 rad between two orders, a tenth of the limit |
| RECOMMENDATION.md, 115 | The arm needs "limits on what the robot computer may order" | Agreed, and every industry read here does it. It should add that a wrong order inside the limits is still obeyed |
| joint/cases/faults.py, 73 | Orders "run away smoothly" | Position is smooth, speed is not: it steps by 0.2 to 1 rad/s (sum 2) |

## What remains unknown

- **A detection rate for wrong orders on a robot joint at our size.** We found none. Searched: fault injection with speed and position limits, surgical-robot attacks, vehicle invariants, run-time assurance, engine torque monitoring. The shared search allowance ran out before aircraft command and monitor channels, and ISO steering limits, could be searched.
- **How often planners really drift.** Every source injects the error. None counts it in the field.
- **What a commercial arm's limits cost in false stops.** Not published in what we read.
- **Which hand speed is acceptable near a person.** That belongs to the standards pages of this library.
- **Whether 0.02 rad around an announced goal survives** a robot that corrects its plan while moving.

## Experiment cards

**A. Room to stop, up and down.**
- **Question:** how far does the arm go after a fence alarm at each speed and angle?
- **Why:** it sets the fence. The present formula is short by about a factor of 2 to 3 downwards.
- **Method:** existing joint, alarm at 1, 2, 3, 4.7 and 6.25 rad/s, up and down, planned stop against drive off, 16 machines.
- **By hand:** 0.30 rad down at 4.7 rad/s with the drive off, 0.15 to 0.18 rad with a planned stop.
- **Changes our minds:** drive off stays under 0.15 rad. Then ours.md is nearly right.
- **Load:** heavy. **Priority:** high.

**B. Drift that fades in.**
- **Question:** which rule sees a drift that starts gently?
- **Why:** today's drift fault would reward a rule that finds only the jolt.
- **Method:** fade the drift speed in over 0, 20, 100 and 500 ms. Play rate limit, fence and announced goal.
- **By hand:** the rate limit sees only 0 ms fully. The announced goal sees all, at 8 mm.
- **Changes our minds:** the rate limit also catches 100 ms.
- **Load:** light for the rules alone, heavy in the full joint. **Priority:** high.

**C. Does an order rate limit disturb healthy work?**
- **Question:** how close does healthy work come to 80 rad/s² of ordered acceleration?
- **Why:** a walking program that updates 50 times a second may step its targets.
- **Method:** replay the stored healthy orders, then a stepped and a smoothed walking plan.
- **By hand:** 64 / 80 = 80 % for our fastest job. Stepped targets fail at once.
- **Changes our minds:** any healthy job over 90 %.
- **Load:** light. **Priority:** medium.

**D. Two separately written checkers.**
- **Question:** do our board and a second copy, written from the same rules, fail together?
- **Why:** finding 7 says the shared text is the weak point.
- **Method:** a second author writes the order checks from the page only. Play the same million random orders through both, with planted errors.
- **By hand:** if finding 7 carries over, common failures about 4 times more than chance.
- **Changes our minds:** no common failure in a million orders. Then a second copy is worth more than expected.
- **Load:** light. **Priority:** low until the rules are final.

**E. Speed fence near a person.**
- **Question:** which order speed limit keeps a drift noticeable and avoidable for a person?
- **Why:** inside the fence, speed is the only protection.
- **Method:** desk study first: allowed hand speed from the standards pages, divided by 0.4 m. No trial with people near a powered joint.
- **By hand:** 0.25 m/s at the hand would mean 0.6 rad/s, a tenth of today's top speed. The 0.25 m/s is only an example here.
- **Changes our minds:** the robot's tasks cannot be done at that speed. Then a barrier is needed, not a better monitor.
- **Load:** light. **Priority:** high before any use beside people.

## Sources opened

| Source | What was read |
|---|---|
| RAVEN II injections, 2026 (arXiv 2609.33951) | Text: abstract, method, sections III and IV, tables |
| RAVEN II fault injection, 2015 (arXiv 1504.07135) | Sections 4.1, 4.2, Table 3 |
| Dash and others, ACSAC 2019 | Results, Table 2, limits of the study |
| PID-Piper, DSN 2021 | False positives, stealthy attacks, Tables I to IV |
| SAVIOR, USENIX Security 2020, [paper](https://zhiqlin.github.io/file/SEC20c.pdf) | Result curves in the text. Against a plain gyroscope error: near-certain detection with under 2 % false alarms, 40 % for the simpler model. Not used as a finding, because the errors are in sensors |
| Black-Box Simplex, 2021 | Section 2 with theorems, related work |
| NASA progress report 1986 | Pages 1 to 5 |
| N-version programs from AI agents, 2026 | Abstract, results for question 2 |
| libfranka, opendbc, openpilot | The files linked above, through a page converter that summarises |
| Universal Robots safety table | Whole page, the same way |
| Federal Register 2020-25844 | First half, the same way |
| US 9,511,760 B2 | Description, the same way |
| Flight Safety Australia, A330 | Article, the same way |
| Ground-collision report | Summary page only |
| Virtual prototype fault injection, [DVCon](https://dvcon-proceedings.org/wp-content/uploads/efficient-fault-injection-methods-for-safety-software-testing-based-on-virtual-prototypes-application-to-powertrain-ecu.pdf) | Results section. It gives no detection times |
| Our files | WATCHMORE, VIRTUALJOINT, RECOMMENDATION line 115, ours.md, `play.py`, `faults.py`, `work.py`, `predict.py`, `data.py`, moteus position code |

**Could not be opened:** the 2016 follow-up on the surgical robot (its search listing says about 90 % average detection accuracy; **unverified**), the A330 investigation report, the full ground-collision report, the ABB SafeMove manual, the "E-Gas" document, the 2016 paper on limiting stealthy attacks, NASA's fighter ground-collision slides (pictures only), and the large run-time assurance tutorial (arXiv 2110.03506, abstract only).
