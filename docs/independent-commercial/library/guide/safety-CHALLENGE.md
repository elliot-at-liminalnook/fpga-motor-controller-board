# Safety rules, challenged: which of the 20 hold at our size?

**Keep 3 rules as written, keep 16 with a condition, and drop 1 as a separate rule.** Collectors [A](safety-A.md) and [B](safety-B.md) wrote 20 rules, but only 12 different ones. Seven topics appear in both lists, often from the same source.

**Four corrections matter most:**

1. **The 1.3 × load brake test proves holding, not stopping.** At our heavy joint, a brake that has lost 62% of its torque still passes. It then needs about 8 times the distance to stop.
2. **Push the brake the right way.** If the motor pushes *against* gravity with 1.3 times the load, the brake feels only 0.3 times the load. Neither list says this.
3. **A brake test never allows a person under the arm.** Rule B2 suggests it does. Its own source asks for a second, independent holder there.
4. **At 60 N·m, a gentle clamping force is out of reach.** The 60 N limit is broken anywhere within 1 m of the axis. Distance and closed gaps must do the work, not a torque setting.

*Written 2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured for this page. It is not a safety assessment.*

## Words and numbers used here

- **Holding brake:** springs close it, a coil opens it. Ours sits on the motor side of the gear.
- **Isolation:** the energy cannot arrive, because a plug is out or a switch is locked open.
- **Watchdog:** a timer that acts unless a program keeps proving that it is alive.
- **Effective mass:** how heavy the arm feels to whatever the hand hits.

Model inputs, from [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) and its `data.py`. Some are the maker's figures and some are our estimates:

| Quantity | Value |
|---|---|
| Load torque | 17.3 N·m, hand 0.4 m out |
| Brake | at least 4 N·m at the motor, so 4 × 15 = 60 N·m at the joint, without losses |
| Motor | 0.083 N·m/A, set to at most 60 A: 0.083 × 60 × 15 = 74.7 N·m at the joint, without losses |
| Inertia at the joint | arm 0.18 + motor and brake 5.69 × 10⁻⁴ × 15² = 0.128, together **0.308 kg·m²** |

## Verdicts at a glance

| Topic | Rules | Verdict | The condition or reason |
|---|---|---|---|
| Stay out of reach | A1 | Condition | The added 0.21 m is far too short for a scanner or floor sensor |
| Prop and isolate before touching | A3, B1 | **Keep** both | Strongest topic. Merge |
| Brake test | A2, B2 | Condition | Count gravity, test higher, and drop "before anyone goes under" |
| Clearing a fault never starts motion | A4 | **Keep** | |
| A person finds the cause | B4 | Condition | Our two drives differ: moteus latches a lost link, VESC clears faults by itself |
| One fault must not remove the stop | A5 | Condition | Use "fails visibly". The 100-to-1 ratio is for one kind of design |
| Motor slows, brake holds | A6, B8 | Condition | True, but wear is the wrong reason at our size |
| Force and pressure limits | A7 | Condition | Correct table. Not reachable by torque on large joints |
| No pinch gaps | A8 | Condition | Right numbers, from a replaced edition |
| Clamping is worse than a bump | B5 | Condition | The danger zone is 113 mm, not 26 mm |
| Watchdog outside the processor | A9, B3 | Condition | A reset alone drops the arm |
| Choose what happens when commands stop | B6 | Condition | Good rule, wrong fall distance |
| First runs at 250 mm/s | B7 | Condition | Limit the hand, not each joint |
| Lithium pack never charges alone | B9 | Condition | Right rule. One of its two accidents does not show it |
| Stop button is a backup | A10 | Condition | Keep "backup". The 25 mm size is weak |
| One large stop, few choices | B10 | **Reject** as its own rule | The advice is the authors' opinion. Merge the useful part into A10 |

## How independent are the sources?

- **Brake rules A2, A6, B2 and B8 are one source, not four:** the German insurers' sheet [FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334). It is good, but it gives no accident counts.
- **Watchdog rules A9 and B3 share one article** by Ganssle, including the same spacecraft story. B3 adds a second source, [slides on the Toyota case](https://docenti.ing.unipi.it/~a008669/didattica/FMSS/koopman14_toyota_ua_slides.pdf), slides 44 and 45. That is expert testimony, and Toyota's side disputed it.
- **The trapped worker in A8 and in B5 is the same death.** Both describe a man pinned between a die-casting robot's back end and a steel safety pole in 1984.
- **Prop and isolate is truly independent.** US law, the UK regulator, the German insurers and combat-robot rules agree.

## Rule by rule

### A1. Stay out of reach: keep, with a longer distance

- **Source check:** the [NIOSH abstract](https://stacks.cdc.gov/view/cdc/230667) says 41 deaths, 78% and 83%. [US press law](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217) says 63 inches per second times the stopping time. Both are quoted correctly.
- **Problem 1, reach.** The press formula is for a hand at a press. For a scanner near the floor, a sensor maker adds 1200 mm − 0.4 × the beam height, and 100 mm more. Its example gives 2,124 mm ([Keyence](https://www.keyence.com/ss/products/safetyknowledge/caution/scanner/)). The German insurers add 850 mm for an outstretched arm when the sensor cannot see an arm reliably ([FBHM-072](https://publikationen.dguv.de/widgets/pdf/download/article/5235), section 2.3).
- **Problem 2, time.** A's 0.132 s ends when the brake grips. The arm is still moving then.
- **Our sum:** at 6 rad/s, braking takes 6 × 0.308 / (60 − 17.3) = 0.043 s. The total is 0.100 + 0.032 + 0.043 = 0.175 s. 1.6 m/s × 0.175 s = 0.28 m. Adding 0.85 m gives **about 1.1 m beyond the arm's reach**, not 0.21 m. A low scanner needs more.
- **Fails when:** the robot walks or falls. Neither formula covers that.
- **Strength:** strong for the rule. Medium for our distance, because the 100 ms sensing time is assumed.

### A2 and B2. Test the holding brake: keep, with three conditions

- **Source check:** the sheet does ask for 1.3 times the load torque, at the latest after 8 hours or a shift (page 9, items 2.2 and 2.3).
- **Condition 1, count gravity.** The brake must *feel* 1.3 × 17.3 = 22.5 N·m in total.

| Arm position and push | What the motor must add | What the brake feels |
|---|---:|---:|
| Horizontal, motor pushes down with gravity | 0.3 × 17.3 / 15 = 0.35 N·m, about 4 A | 1.3 × load |
| Arm hanging or fully supported | 1.50 N·m, about 18 A | 1.3 × load |
| Horizontal, motor pushes **up** with 1.50 N·m | | only 0.3 × load |

- B2's check, "confirm that the motor can make 1.50 N·m", covers only the second row. [STOPBOARD](../../topics/STOPBOARD.md) already says to count gravity in, but asks only for 1.0 times the load.
- **Condition 2, test higher if the brake must also stop a moving arm.** A brake that just passes has 22.5 of its 60 N·m left.

| Brake torque at the joint | Left for stopping | Hand travel to stop from 1 m/s |
|---:|---:|---:|
| 60 N·m, healthy | 42.7 N·m | 9 mm |
| 36 N·m | 18.7 N·m | 21 mm |
| 22.5 N·m, just passes | 5.2 N·m | **74 mm** |

- The sum: 1 m/s at 0.4 m is 2.5 rad/s. Travel = 2.5² × 0.308 / (2 × torque left) × 0.4 m. It starts when the brake grips.
- **Proposal:** test at 36 N·m, about 2 times the load. In the horizontal position the motor adds (36 − 17.3) / 15 = 1.25 N·m, about 15 A. The motor and brake share a shaft, so this extra torque does not pass through the gear. The hot brake should still hold 42 N·m.
- **Condition 3, no person underneath.** For a whole body under the axis, the sheet asks for redundant holding (page 6, row A3). The cyclic test is its answer for hands and arms, for a short time (row A2). **Drop "before anyone goes under the arm" from B2.**
- **Also fails when:** a gear or coupling breaks. The brake then holds nothing, however well it tested.
- **Strength:** strong for testing each shift. Medium for our 36 N·m, which is our own estimate.

### A3 and B1. Prop the arm, then isolate: keep

- **Source check:** [UK guidance L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraph 195, says that emergency stops and interlocked guards are not isolation. FBHM-005 and the [combat-robot rules](https://sparc.tools/SPARC_Robot_Construction_Specifications_v1.6.pdf), sections 3.4.3 to 3.4.6 and 8.3, agree.
- **Order matters.** L22 paragraph 198 warns that isolation can itself cause danger when power is holding something up. So prop first, then isolate.
- **Missing from B1:** in the [grease-robot case](https://www.osha.gov/etools/lockout-tagout/case-studies/automotive-lubrication-robotics), a court accepted the employer's other measures and held that the lockout law did not apply. The accident still supports the rule. The legal outcome does not.
- **Wrong detail in A3:** the "twice the weight" item is about power-transmission parts and safety devices, not about a maintenance stand (page 9, item 1.1). It is still a sensible size for a stand.
- **At our size:** it holds fully. It costs a pin or stand per limb.

### A4. Clearing a fault never starts motion: keep

- **Source check:** L22 paragraph 165 says resetting a protection device should not normally restart the machine. OSHA's fourth accident example fits ([manual](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4), section V.4).
- **At our size:** the rule costs nothing. With 24 drives, also check that *one* drive rebooting alone stays off.

### B4. A person must find the cause: keep, with a condition

- **Source check:** the [Universal Robots notice](https://universal-robots.com/articles/ur/safety/product-alert-safety-notice-for-cb3-ur10) says what B4 claims. It also names missing yearly inspection as a cause, which B4 leaves out.
- **Counter-example, by design:** VESC, another open drive, ignores commands for 500 ms after a fault and then clears it if it has gone (`mcconf_default.h` line 546 and `mc_interface.c` lines 2612 to 2618, code reading). A host that keeps sending commands could then move the motor again.
- **Moteus is stricter for a lost link.** It latches until it receives a stop command.
- **Condition:** a balancing robot may need automatic recovery. Then count every event and set a daily limit that forces an inspection.
- **Strength:** medium. One maker, which also had an interest in blaming use.

### A5. One fault must not remove the stop: keep, reworded

- **Source check:** correct. [Cookbook 4](https://dguv.de/medien/ifa/en/pra/softwa/sistema/kochbuch/sistema_cookbook4_v2_en.pdf), chapter 4, gives 100 to 1, or 25 to 1 with 10% added.
- **Too narrow:** that ratio belongs to "category 2", which means one channel plus a separate tester. It is not a general rule for two channels.
- **At our size it cannot be fully met with one motor-side brake.** One broken gear drops the arm. [HOLDARM](../../topics/HOLDARM.md) shows this in our simulation.
- **Better wording:** *List every single fault. Each must either still stop the joint or be found before the next start. Write down the ones that do neither, and keep people away from those.*
- **Strength:** strong for the principle, medium for any ratio.

### A6 and B8. Slow with the motor, hold with the brake: keep, change the reason

- **Source check:** correct (FBHM-005, page 3 and page 9, item 1.6). The sheet adds "if permitted by the risk assessment".
- **Wear is not our problem.** Our project notes put one stop at about 5 J, while the brake maker allows 200 J, 1,000 times (`brake.py`, citing page 16 of the brake catalogue). I did not reopen the catalogue.
- **Shock is our problem.** The brake can be 75% stronger than its minimum: 60 × 1.75 = 105 N·m at the gear. PARTS notes that the smaller 50 N·m flange is destroyed at 75 N·m.
- **Condition:** the drive must have somewhere to put the braking energy. See missed rule 1.
- **Fails when:** the drive is the fault. An independent timer must then close the brake.
- **Strength:** strong for the order of events. The shock figure is our estimate.

### A7. Limit force and pressure: keep, for small joints and for checking gaps

- **Source check:** all twelve force figures and six pressure figures match table 22 of the [volunteer study](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf), page 48. The limits are the third quartile of the pain thresholds (page 46). A's "about 75% already felt pain" follows from that.
- **At our size:** the distance from the axis inside which the joint can exceed 60 N is torque / 60 N.

| Spare joint torque | Exceeds 60 N within |
|---:|---:|
| 10 N·m | 0.17 m |
| 24 N·m | 0.40 m |
| 60 N·m | 1.0 m |

- **So a torque limit can protect at a wrist, but not at a hip or shoulder.**
- **A's impact sum uses the wrong mass.** It treats the load as 4.4 kg at the hand. Our model's inertia gives 0.308 / 0.4² = 1.9 kg. Then 0.25 m/s × √(75,000 N/m × 1.9 kg) = **about 95 N**, not 144 N. The conclusion stands: 95 N is above the 50 N clamping limit for a face.
- **An older limit is lower.** The 2009 insurers' guide gives 35 N at the front of the neck ([U 001/2009e](https://publikationen.dguv.de/widgets/pdf/download/article/4387), table 2, page 15). So 50 N is not the lowest value for the head and neck.
- **Strength:** medium. Pain in healthy volunteers, blunt contact only.

### A8. No pinch gaps: keep, with a condition

- **Source check:** the gaps match table 1 of the [ISO 13854:1996 sample](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf). I did not read the 2017 edition either.
- **The rescue story checks out:** freeing the man took about 30 minutes and a second hand control ([Etherton and Collins](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf)).
- **At our size:** 24 joints cannot all keep a 100 mm hand gap. Use covers and end stops for the rest, and list what remains.
- **Strength:** strong for the numbers, medium as a design target for a human-shaped robot.

### B5. Clamping is worse than a bump: keep, with a larger danger zone

- **Source check:** the 660 N limit and the 0.6 and 1.2 kN results are in the [DLR paper](https://elib.dlr.de/53004/1/HaddadinSafePhyscalHumanRobotbook_isrr2007.pdf), table 1 and section 4. They are simulations.
- **B5 uses the wrong torque.** A joint that has gone wrong does not stop at its load torque. At the 60 A setting: 74.7 / 660 = **0.113 m**, not 0.026 m. A strong closed brake can hold on with 105 N·m.
- **660 N is where a bone in the upper jaw breaks.** Pain starts at about a tenth of that. Do not use 660 N as a design limit.
- **B5 missed the paper's most useful result.** For a clamped jaw and a nearly straight arm, the danger started more than 27 cm before full stretch. Stopping at 5% of maximum torque cut that to about 2 cm.
- **Better wording:** *Stop joints before the limb is straight, and stop on unexpected torque.*

### A9 and B3. Watchdog outside the processor: keep, with a condition

- **Source check:** Ganssle asks for hardware that puts the system in a safe state. The Clementine account matches. The [firmware guide](https://interrupt.nordicsemi.com/blog/firmware-watchdog-best-practices) supports checking every task.
- **Danger at our size:** resetting a drive removes its torque at once. The brake needs 24 to 32 ms. The arm falls in between.
- **Condition:** the watchdog must order *brake first, then reset*. The delay must be longer than the slowest brake. STOPBOARD plans about 45 ms.
- **Not solved there:** if the stop board itself loses power, brake, reset and cut come together, and a loaded joint falls until the brake grips.
- **Strength:** strong for "check every task". Medium for "a separate chip": both authors argue from cases, not from failure counts.

### B6. Choose what happens when commands stop: keep, correct the number

- **Source check:** the [DARPA paper](http://chenggang-liu.com/publications/jfr-what.pdf), page 11, supports both stories. The authors call the CHIMP account their understanding.
- **The fall sum is not an upper estimate.** B6 lets the hand fall at 9.81 m/s². A hinged arm can drop its tip faster than that, because weight near the hinge pulls the light tip along.
- **Our sum:** (17.28 − 0.41 friction) / 0.308 = 55 rad/s². At 0.4 m that is 22 m/s². In 100 ms the hand falls 0.5 × 22 × 0.1² = **0.11 m**, not 0.049 m. In 32 ms it falls 11 mm, not 5 mm. [PROTECTION](../../PROTECTION.md) uses a slightly different joint and gets 76 rad/s², which gives 0.15 m.
- **It also answers another question.** During the 100 ms wait the drive is not limp. It follows its last command. At a hand speed of 1 m/s that is 0.10 m of unwanted travel.
- **Condition:** choose the time limit from the travel you can accept: time = travel / speed. For 20 mm at 1 m/s that is 20 ms.
- **Strength:** strong for the rule.

### B7. First runs at 250 mm/s: keep, for the hand

- **Source check:** the OSHA manual gives 250 mm/s for teaching (sections VI and VIII.1). It gives no reason for the number.
- **The per-joint number fails for a limb.** 0.625 rad/s suits one joint with a 0.4 m arm. With a reach of 0.8 m the hand already moves at 0.5 m/s. Several joints moving together add up.
- **Condition:** divide 0.25 m/s by the *sum* of the distances from each moving joint to the hand. Example: shoulder 0.8 m plus elbow 0.4 m gives 0.25 / 1.2 = 0.21 rad/s for each joint.
- **Missing:** limit torque as well. A slow joint can still press with everything it has.
- **The runaway-robot story is weak support.** [FIRST](https://www.firstinspires.org/community-blog/2016-rogue-robots) blames the weak field border and does not explain the software. It supports "a barrier must hold the robot", not "go slowly".

### B9. Never charge a lithium pack alone: keep, with better evidence

- **The [UCSB incident](https://www.ehs.ucsb.edu/sites/default/files/docs/ls/Lithium%20Battery%20Incident.pdf) does not show it.** People were sitting nearby when the battery exploded. The sheet does not say that the battery was charging.
- **The robot fire does show it.** The pack was charging while the team was at lunch ([SlashGear](https://www.slashgear.com/nasas-robosimian-robot-destroyed-during-battery-explosion-28461999)). One article that B9 cites, [Engadget](https://www.engadget.com/2016/10/28/lithium-battery-failure-wipes-out-darpa-robot-at-nasa/), does not mention charging.
- **Condition:** a watcher needs a plan. See missed rule 3.
- **Strength:** strong for the hazard, medium for how much a watcher helps.

### A10 and B10. The stop button is a backup: merge into one

- **Source check:** L22 paragraph 175 supports "backup". The [button study](https://stacks.cdc.gov/view/cdc/204720/cdc_204720_DS1.pdf) matches A's times.
- **Weak for size:** 12 young men, one hand-held control, two sizes. The study itself asks for more sizes to be tested. It recommends only "larger than one-half inch".
- **The clock started when the hand left its pad,** so noticing and deciding are left out. A10 says this correctly.
- **B10's remedy is opinion.** The DARPA authors write that the best interface is "perhaps" a green go button and a much larger red stop button. Their evidence is about operator errors, not about buttons.
- **Merged wording:** *A stop button is a backup. Put it on the front with the other controls, and test it with the main computer unplugged.*

## Strong rules both lists missed

### 1. Decide where the braking energy goes before you rely on a motor stop

- **Rule.** Before the first fast stop, name the part that takes the energy: battery, resistor or motor winding. Check it with a full battery and with the battery switched off.
- **Why it works:** a braking motor is a generator. If the energy has nowhere to go, the supply voltage climbs.
- **Source:** the drive maker says the voltage can damage every bus chip and even explode the main transistors. It also warns that a full battery may refuse the energy ([moteus electrical guide](https://mjbots.github.io/moteus/guides/electrical-setup/), "Regenerative braking safety"; read in our vendor copy).
- **B rejected this rule** because only patents and vendor articles turned up. The maker of our chosen drive says it plainly. It also advises at most 8 cells for sharp braking without a battery that can take charge. **We use 9.**
- **When it fails:** slow joints with much friction return almost nothing.
- **Strength:** strong for the mechanism, maker's guidance for the limits. [Robot rules A](robot-A.md), rule 4, has the same rule from another angle.
- **Check:** energy = ½ × 0.308 × 6² = 5.5 J for one joint at 6 rad/s. Compare it with what your capacitors can take. About 20 minutes.

### 2. "Torque off", "held" and "isolated" are three different states

- **Rule.** Write down which of the three each stop reaches. Torque off lets a loaded arm fall. A closed brake holds it, but the wires are live. Only isolation allows hands inside, and only with a prop.
- **Source:** a drive maker's manual says its torque-off function does not isolate the supply, and that hanging loads need extra measures such as a mechanical brake ([Danfoss, Safe Torque Off guide](https://assets.danfoss.com/documents/272630/AQ313340186453en-000901.pdf), section 2). L22 paragraphs 195 and 198 agree independently.
- **When it fails:** it is a way of naming states. It does not make any of them reliable.
- **Strength:** strong.
- **Check:** make a table with one row per stop and one column per state. About 20 minutes.

### 3. Plan to leave a battery fire, and expect it to restart

- **Rule.** Charge where the pack can burn without spreading. If it smokes, leave and call the fire service. Treat it as able to reignite for weeks.
- **Source 1:** New York State says to leave at once and not to fight it ([DHSES](https://www.dhses.ny.gov/what-do-if-lithium-ion-battery-catches-fire-0)).
- **Source 2:** the US responders' handbook warns of reignition up to weeks later. For small packs it names large amounts of water, and rules out dry chemical and CO₂ ([Guide 147](https://cameochemicals.noaa.gov/erg_guides/en/Guide_147.pdf)).
- **Sources disagree:** the UCSB sheet cited in B9 suggests ABC powder or class D extinguishers. We follow the responders' handbook and the advice to leave.
- **Strength:** strong for leaving and for reignition.
- **Check:** walk the route from the charging place to the door. What would burn next to the pack? About 10 minutes.

### 4. Plant a bad brake once, and see that the test catches it

- **Rule.** Before trusting the brake test, fake a weak brake and confirm that the robot refuses to start.
- **Why it works:** a test that always says "pass" looks the same as a healthy brake.
- **Source:** FBHM-005, page 10, item 2.6. It asks for a simulated brake fault when the machine is first put into service. Both collectors read this table and left the item out.
- **At our size:** STOPBOARD says its model brake grips fully or not at all, so a weak brake was never tried.
- **When it fails:** it proves the test on that day only.
- **Strength:** strong. One authoritative source, and ordinary test practice.
- **Check:** on paper, find the line of the start test that would fail at 50% brake torque. About 15 minutes.

## The 12 topics as I would print them

1. Nobody within reach of a powered joint. With a sensor, add about 1 m or more, not 0.2 m.
2. Prop the arm, then isolate the power, then touch.
3. Test each brake every shift, with gravity counted in. Use 1.3 times the load for holding and about 2 times if it must also stop a moving arm.
4. Clearing a fault never starts motion. Count the faults, and let a person find the cause.
5. List every single fault. Each must still stop the joint or be found before the next start.
6. The motor stops, the brake holds. Know where the braking energy goes.
7. Close the gaps: 25 mm finger, 100 mm hand, 300 mm head. Stop limbs before they are straight.
8. Check clamping force as spare torque / distance. Above about 24 N·m, rely on distance and covers.
9. A watchdog on another chip, fed only when every task reports. It closes the brake first and resets second.
10. Choose each joint's reaction to lost commands. Time limit = acceptable travel / speed.
11. First runs: hand speed at most 250 mm/s, low torque, one person at the stop. The button is a backup.
12. Never charge a lithium pack alone. If it smokes, leave.

## Findings that affect project pages

| Claim | Value | Evidence type | Confidence | Page |
|---|---|---|---|---|
| A brake that just passes 1.3 × load stops badly | 74 mm against 9 mm at the hand, from 1 m/s | our estimate | medium: inertia is partly estimated | STOPBOARD, VIRTUALJOINT |
| The start test asks for 1.0 × load, the insurers for 1.3 | 17.3 against 22.5 N·m | page reading and insurers' guidance | high | STOPBOARD |
| Hand drop in 100 ms without torque | 0.11 to 0.15 m | our estimate | medium | VIRTUALJOINT |
| Maker advises at most 8 cells for sharp braking without a battery that can take charge; we use 9 | 33.6 V against 37.8 V full | maker's guidance | high for the quote; the need depends on the clamp | RECOMMENDATION, STOPBOARD |

## Experiment card: does the start test find a half-dead brake?

- **Question:** at which brake torque does the start test refuse to start?
- **Why it matters:** a brake at 22.5 N·m passes the insurers' test but stops the arm 8 times later.
- **Method:** in the joint model, set the brake to 100, 60, 50, 37 and 30% of 60 N·m. Run the test at 1.0, 1.3 and 2.1 times the load, with the arm horizontal and hanging, pushing both ways.
- **Expected by hand:** ignoring friction, the 2.1 × test (36 N·m) rejects everything below 60%. The 1.3 × test rejects only below 37%. Pushing up while horizontal passes almost everything.
- **Would change our minds:** gear friction hides more than 5 N·m, or the motor cannot hold 15 A for the length of the test.
- **Load:** light. **Priority:** high.

## What I could not check

- **Schneider and Kollmorgen drive manuals** refused automated access. I used Danfoss instead.
- **The Register's report** on the robot fire redirected to a paywall service, so I left it out.
- **Group sizes** in the volunteer study (A says 10 to 40) were not checked.
- **Unitree H1 video, 2025:** I agree with B that it stays out. [New Atlas](https://newatlas.com/ai-humanoids/humanoid-robot-nearly-injures-handlers-unitree) lists several explanations and says none is confirmed.
- **Some web pages were read through a summary tool:** the OSHA pages, the Korean study, Universal Robots, FIRST, Keyence, SlashGear, Engadget and New York State. Check the wording before quoting them. The PDFs were read as text, in the parts cited.
- **Not used:** any document marked confidential.
