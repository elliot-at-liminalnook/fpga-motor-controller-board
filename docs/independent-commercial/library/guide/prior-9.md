# Prior art for queue experiment 9: when to cut the supply after a reset

**Answer: partly known. Shrink the experiment.** Stop the motor first, let the robot settle, cut the supply last. A legged robot on sale works in this order. A drive that still pushes after its reset is the exception: cut that one at once. No wait has been shown safe as a *blind* backup, not even 1 s. We found no published test of whether a late cut of half a leg topples a robot of our size.

*2026-12-23, corrected after challenge the same day. Reading and hand sums. Nothing was run, built or measured for this page. All project numbers are simulation or estimates.*

**Words.** *Reset*: a wire that holds the drive's processor off. *Branch*: the drives behind one supply switch. *Cut*: opening that switch. *STO* (safe torque off): a drive function that stops the transistors from switching, so the motor makes no controlled torque. *Silence*: a drive that no longer answers. *Lock*: every brake on the robot closes. *Blind backup*: a cut that follows every reset, because the board cannot be sure that the reset worked.

## The question, copied

From the [queue](../QUEUE.md), number 9 in rank order (heavy):

> **When may the supply be cut after a reset, and does silence lock the robot?**
> Decides: the supply rule, the branch layout and the robot's silence rule.
> Method: whole stepping robot, half a leg per branch. Cut never, after 9 ms, 1 s, 3 s, or only when the reset failed. Report the stop after 2, 20, 50 and 100 ms.
> By hand: a late cut or none fells fewer robots than 9 ms. The robot locks itself at 50 and 100 ms, not at 20.
> Changes our mind: a drive whose reset failed overheats its motor or moves the arm before a late cut.

## Verdict by part

| Part | Known? | Answer |
|---|---|---|
| Must a **good** reset be followed by a cut? | Makers disagree | Not for torque, if two tested ways stop the transistors. We have one way, so some backup is still needed |
| In which order, on a legged robot? | Yes, one product | Settle first, then cut. A timer cuts anyway if settling fails |
| When to cut after a **failed** reset? | By hand | At once when seen |
| How long may a blind backup wait? | **Not known** | 3 s is too long at 97 A and above. 1 s is not shown either |
| Does silence lock the robot? | Yes, by logic | Old rule: safe at 20 ms, undecided at 50, always locks at 100. Newer rule: never for one leg |
| Does a late *report* fell more robots? | Yes, our simulation | No difference between 2, 20 and 100 ms, if silence does not lock |
| Can a legged robot go on with one locked joint? | Partly | Yes in simulation elsewhere, if its program was trained for it |
| Does a late cut of half a leg topple the robot? | **Not known** | Only our own single-leg runs, too few to tell |

## Findings

### 1. STO leaves the supply on, but not every maker stops there

- **For:** ABB's STO does not disconnect the drive's main circuit. ABB asks for isolation before electrical maintenance. [ABB ACS530-04 hardware manual, p. 149](https://www.manualslib.com/manual/3422407/Abb-Acs530-04.html?page=149). Maker's specification.
- **For:** TI's reference design has two ways to stop the transistors. One removes the gate drivers' input-side supply, the other their isolated supply. Software pulses both switches regularly to prove that they still work. [TI SFFS422](https://ti.com/document-viewer/lit/html/SFFS422/GUID-9183F342-DCCA-40B9-A00A-FA3B0B560E56). Maker's design guide.
- **Against:** KEB says STO alone is not enough for an *emergency stop*, and asks for a line contactor. Its reason is that mains voltage may remain. [KEB Combivert F5, p. 44](https://www.manualslib.de/manual/111661/Keb-Combivert-F5.html?page=44). Maker's specification.
- **Against, for robot arms:** Universal Robots describes stop categories 0 and 1 as removing drive power. Any fault found in a safety function gives category 0, which is immediate. [e-Series functional safety, p. 1](https://www.universal-robots.com/media/1804320/e-series-functional-safety.pdf). The sheet does not say whether the supply is opened or the transistors are stopped.
- **Why our case differs:** KEB's reason is mains voltage, and our battery gives 37.8 V. An arm bolted to a table cannot fall over, so an immediate stop costs it little.
- **Limit:** our reset wire is *one* channel, and nothing has tested it. It is not STO. These sources support "add and test a second path", not "a single reset is enough".
- **Confidence:** high for each document, low for any sentence that begins "industry does".
- **Affects:** [STOPBOARD](../../topics/STOPBOARD.md) rule 4.

### 2. A legged robot on sale settles first and cuts afterwards

- **Claim:** Boston Dynamics' Spot has two stop levels. One cuts motor power at once. The other prepares the robot, for example by sitting down, and then cuts.
- **When the stop controller goes silent,** Spot uses the gentle one. A second timer cuts regardless of the robot's state. If nobody sets it, it runs out "typically 3-4 seconds" after the first.
- **Source:** [Spot SDK, `estop.proto`](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto), comments on `EstopStopLevel`, `timeout` and `cut_power_timeout`. Maker's specification. Confidence: high.
- **Meaning:** "settle, then cut, with a timer behind it" is known practice. We need not discover it.
- **Limit:** those seconds are for a *healthy* robot with four legs that can sit. They say nothing about a drive that pushes on. They do not rescue our 3 s.

### 3. Two shorted transistors cause a small jump, not a runaway

- **Claim:** after several transistor failures, a permanent-magnet motor may turn by up to 180° ÷ pole pairs, although STO is active. Same ABB page. Maker's specification. Confidence: high.
- **For our joint:** 180 ÷ 20 = 9° at the motor. 9 ÷ 15 = 0.6° at the joint. 0.0105 rad × 400 mm = **4 mm at the hand**.
- **Limit:** this covers a fixed field only. A drive that is still switching can keep pushing. The short's current is a separate matter: the branch must open on it at once.

### 4. A drive that still pushes can beat the closed brake

Motor torque per ampere at the joint: 0.083 × 15 = 1.245 N·m/A. Gear losses and torque lost at high current are left out.

| Brake grip | At the joint | Joint slides if the motor pushes down | If it pushes up |
|---|---:|---:|---:|
| Full rating, 4 N·m | 60 N·m | (60 − 17.3) ÷ 1.245 = **34 A** | (60 + 17.3) ÷ 1.245 = 62 A |
| 0.7 of rating | 42 N·m | (42 − 17.3) ÷ 1.245 = **20 A** | (42 + 17.3) ÷ 1.245 = 48 A |

- The 0.7 is the hot brake in our [fall report](../fall/REPORT.md). The maker allows +75% as well, which helps here.
- At our 60 A setting, pushing down: 75 + 17.3 = 92 N·m against 60. The [stop specification](../specs/robot-stop-logic.md) reaches the same result.
- **So a late cut is wrong for a failed reset that is seen.** Every extra millisecond can move the arm.
- **This also helps.** A large *torque-making* current moves the joint, and movement can be seen. What stays hidden is mostly current that makes heat but no torque, such as a fixed field with the rotor lined up on it.
- **Type:** estimate. **Confidence:** medium.

### 5. Heat: 3 s is too long, and 1 s is not shown

ODrive allows this motor [80 A for 3 s](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), and 40 A continuously in still air. Both are phase amplitude (maker's specification). The page gives no starting temperature and does not say whether the motor turned.

**Simple sum.** If all heat stays in the copper, time scales with 1 ÷ current². Allowance: 80² × 3 = 19,200 A²s.

**Second sum.** One lump of heat that also cools, fitted to both ratings and starting cold: time constant 3 s ÷ ln(6,400 ÷ 4,800) = 10.4 s. "Warm" means the motor had been carrying 20 A for a long time. For 120 A warm: 10.4 × ln(14,000 ÷ 12,800) = 0.93 s.

| Lasting current | Simple sum | With cooling, cold start | With cooling, warm start | Simple sum, field standing still |
|---:|---:|---:|---:|---:|
| 97 A | 2.0 s | 1.9 s | 1.5 s | 1.0 s |
| 120 A | 1.3 s | 1.2 s | **0.9 s** | **0.7 s** |

- **Last column:** in a turning motor the three windings share the heat. With the field standing still, one winding can carry the full amplitude all the time. Its heat is I² × R instead of the average ½ × I² × R, so twice as much. This is the worst angle, and it applies only if ODrive's rating is for a turning motor.
- **3 s is ruled out at 97 A and above** in every column.
- **1 s fails in two of four columns at 120 A.** The first version of this page called 1 s acceptable on paper. That was too kind. The [switch verdict](../debates/switch-per-FINAL.md), "wait not set", stands.
- The 97 and 120 A are hand estimates of current that the board would not notice ([review](../code-studies/wholeleg-REVIEW.md)). They follow from its limit of 20 A unexplained current *in the whole branch*. A current reading for each drive would lower them.
- **Confidence:** medium that 3 s is too long, low for every single time. Heat in the drive's transistors is not covered.

### 6. Silence: compare two times

Sign of life: the robot program sends pulses. If they stop for 40 to 60 ms, hardware locks the robot. Under the **old** rule a silent joint that nobody had reported stopped the pulses. The program runs every 4 ms.

| Report arrives after | Pulses missing for about | Old rule | Newer rule |
|---:|---:|---|---|
| 2 ms | 0 to 4 ms | goes on | goes on |
| 20 ms | 16 to 20 ms | goes on | goes on |
| 50 ms | 46 to 50 ms | **depends on the timer's tolerance** | goes on |
| 100 ms | 96 to 100 ms | **locks** | goes on |

- The newer rule stands in the [stop specification](../specs/robot-stop-logic.md): known silent joints never stop the pulses, and four missed answers (16 ms) mark a joint as stopped. **The queue still describes the old rule.**
- The same rule covers a cut, when healthy neighbours fall silent as their capacitors empty.
- If no leg drive answers at all, the newer rule does lock. That is intended.
- **The effect of a late report has already been simulated.** In [ROBOTSTOP](../../topics/ROBOTSTOP.md), "How soon must the program know?", 3 of 35 robots fell after 2, 20 and 100 ms alike, with only the bad joint cut. With a whole limb cut it was 19 of 35 each time. That model had no silence rule, which is how the newer rule behaves for one joint.
- **Type:** reading of rules, hand sum and our simulation. **Confidence:** high for the old rule at 2, 20 and 100 ms. The robot's program does not exist yet, so the rule itself is untested.

### 7. Other drives time out alone, and slowly

| Project | Time without orders | What that drive does | Source |
|---|---|---|---|
| moteus | 100 ms default | Damps motion, waits for a stop order | `fw/bldc_servo_structs.h` 644 and 654; [manual page](https://mjbots.github.io/moteus/troubleshooting/timeout-mode-11) |
| MAB MD80 | 200 ms default, 1 to 2,000 possible, 0 switches it off | Switches its output stage off | [MAB safety page](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/MD/safety.html) |
| ODRI micro-driver | Off by default, set in ms | Reports an error and disables itself | [ODRI CAN page](https://open-dynamic-robot-initiative.github.io/udriver_firmware/can/can_interface.html) |

- **Takeaway:** each is a rule for one drive that hears nothing. None of the three pages describes a lock of the whole robot because one drive is silent.
- Our proposed 20 ms is 5 to 10 times shorter than the two defaults. False alarms are therefore the thing to test.
- Code reading and makers' documents. Confidence: high for the values. The 100 ms comes from the moteus code; its manual page gives no number.

### 8. A legged robot can go on with one locked joint

- **Claim:** a 100 kg humanoid lasted at least 20 s in 81.3% of simulated runs with one *locked* joint, and in 52.7% with one *powerless* joint. This is with a program trained for faults.
- **By joint:** locked knee 81%, locked ankle pitch 64%. Powerless knee or hip roll: 0%.
- **The opposite is true for some joints.** Powerless beat locked at the hip yaw, 98% against 92%.
- **It is also true for an ordinary walking program.** That one managed 8.3% locked and 22.3% powerless. So a brake alone does not save a walk. The program must change what it does.
- **Source:** [TOLEBI, arXiv 2602.05596, Table II](https://arxiv.org/html/2602.05596v1). Simulation, 4,096 parallel robots. Real walking and stairs are shown, but no success rate.
- **Second source, a four-legged robot with an arm:** 91.1% survival with a locked joint, against 56.2% for an older method, in simulation. On the real robot 19, 17 and 14 of 20 trials survived, at three target heights. [FT-WBC, arXiv 2606.24466, Tables 3 and 11](https://arxiv.org/pdf/2606.24466).
- **Meaning:** brake the bad joint, change the plan, keep the others powered. This agrees with our own simulation, where 2 of 76 fell with "foot down, then stand" and 24 of 76 when the robot carried on.
- **Limit:** those robots walk on, ours stops. Neither source locks several joints late, which is what our cut does.
- **Confidence:** medium.

### 9. Our own evidence on the late cut is thin

- In our [leg study](../../topics/WHOLELEG.md), a failed knee felled 2 of 12 legs with a cut after 10 ms, and 0 of 12 after 1 s. **That proves nothing:** chance alone gives a gap this large in about 48% of such tests (66 ÷ 276, doubled).
- The distance to the edge of the foot was better on 12 of 12 legs with the wait. Chance gives that in 2 × ½¹² = 0.05% of tests. This is the real sign.
- **It holds for the knee only.** For the ankle it was 8 of 12, for the hip 5 of 12, so no difference was seen.
- It was one leg with half a body, not a stepping robot.

## What was not found

The first author's nine searches covered STO against contactors, vertical axes, robots with a failed joint, drive time-outs and stop buttons. The challenge added six, on robot arms' stop categories, contactor against STO, falls after a joint failure, Spot's stop, and motor heating at standstill. **None gave a measured fall rate against the delay of a supply cut.** The German accident insurers' [sheet on vertical axes, FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), gave no cut-off delay in a word search. It does ask for a brake test at 1.3 times the load (table 2, item 2.3). A short search is not proof that nothing exists.

## Rule we can use now

**In one sentence: reset and brake the bad joint at once, let the robot settle, and cut its supply last, unless the reset is seen to fail.**

1. **Short circuit:** open the branch at once.
2. **Reset seen to fail:** open the branch at once. Signs: the reset wire is still high or the drive still pulses 4 ms after the reset, or the joint still travels 45 ms after the brake order. Judge travel over several angle counts, not one count of speed.
3. **Reset seen to work:** no routine cut while the robot steadies.
4. **Blind backup:** its time is **not set**. Never 3 s. 1 s only if card 9b finds less than about 98 A. Until then treat it as an open risk, not as a protection.
5. **Before every start:** prove that the reset wire really switches the drive off. This finds a wire that is already broken. It does not find one that breaks later.
6. **Silence:** a silent joint counts as stopped. It never locks the robot by itself.

- **Why it works:** a working reset already ends the torque. The cut then only takes away healthy joints.
- **When it fails:** a drive that pushes weakly, ignores "off", has a broken reset wire and does not move the joint. Rules 4 and 5 exist for it, and rule 4 is unfinished.
- **Strength:** medium. The order rests on one product's documents and our own simulation.
- **Check in under an hour:** on paper, list for each drive the two independent ways to stop its transistors and the test of each. Today the second column is empty.

## What an experiment would still add

**Drop:** the 9 ms and 3 s cases. Drop the four report times on the whole robot too, because 2, 20 and 100 ms are already simulated. Card G in the stop specification asks for the same runs again, as heavy work. Card 9a should replace it.

**Card 9a: does the silence rule do what we wrote?**
- **Question:** which times lock the robot under the old and the newer rule?
- **Why it matters:** a wrong rule closes every brake in mid step, which felled 45 of 76 in our simulation.
- **Method:** the rule alone, without a robot. Reports after 2, 20, 50 and 100 ms. Timer at 40, 50 and 60 ms. One silent joint, then three, then a whole leg.
- **By hand:** finding 6.
- **Changes our mind:** the newer rule locks in any case except "no leg drive answers".
- **Load:** light. **Priority:** 1.

**Card 9b: how large is the current that nobody notices?**
- **Question:** what lasting motor current flows after a failed reset?
- **Why it matters:** it sets the time of the blind backup.
- **Method:** one joint, brake closed, the known triple fault. Count the whole motor current, not only the torque-making part. Store each winding separately. Repeat with a current limit for each drive.
- **By hand:** 97 to 120 A at worst.
- **Changes our mind:** above 98 A, 1 s is too long for a winding under a standing field (√(19,200 ÷ 2) = 98). Above 139 A it is too long even by the simple sum (√19,200 = 139). Below 57 A, 3 s would fit after all (√(19,200 ÷ 2 ÷ 3) = 57).
- **Load:** light, if one joint is enough. **Priority:** 2.

**Card 9c: does the late cut itself topple the robot?**
- **Question:** no cut, or a cut of half a leg after 1 s?
- **Why it matters:** if they are equal, a blind backup costs nothing and can stay.
- **Method:** whole stepping robot, two cases only, the same robots in both, newer silence rule on. Run it after 9a and 9b, with the wait that 9b allows.
- **By hand:** nearly equal, since the foot is down and the robot is steady by then.
- **Changes our mind:** at least 6 robots fall only with the cut and none only without it (chance: 2 × ½⁶ = 3%). Then drop the blind cut and build a second way to switch the drive off.
- **What it cannot show:** with 39 robots, a small harm stays hidden. No extra fall in 39 still allows a true share of about 3 ÷ 39 = 8%.
- **Load:** heavy, but 2 cases instead of the queue's 5 cut rules and 4 report times. **Priority:** 3. Skip it if a second switch-off path is built anyway.

## Recommendation: shrink

- **Decision it can still change:** whether a blind cut follows every reset, or a second switch-off path replaces it.
- **Settled enough to write down now:** no cut at 9 ms, no wait of 3 s, an immediate cut for a reset seen to fail, and no lock for one silent joint.
- **Branch layout:** this experiment does not need to decide it. Two branches per leg already rest on current: four heavy joints × 41 A = 164 A, above the switch's lowest trip of 140 A.

## What this page does not show

- It does not show that our reset wire works. That is hardware test 12 in the queue.
- It does not cover two joints failing together.
- The standards themselves (IEC 61800-5-2, IEC 60204-1) were not opened. STO and stop categories are described here from makers' pages.
- Kollmorgen's page on emergency stops and maxon's on heating at standstill refused access. Nothing rests on them.

## Changed after challenge

1. **1 s is no longer called acceptable.** The old sum assumed a cool motor and evenly shared heat. A warm motor or a standing field gives 0.7 to 0.9 s at 120 A.
2. **"Industry does not rely on cutting the supply" was too broad.** KEB asks for a contactor for emergency stops. Universal Robots describes its stops as removing drive power.
3. **Added the closest precedent, Spot:** settle, then cut, with a timer behind it.
4. **The brake can slip at 20 A, not only at 34 A,** if it grips at 0.7 of its rating. The direction of the push is now shown.
5. **The report times were already simulated.** 2, 20 and 100 ms gave the same falls. The first version missed this.
6. **TOLEBI cuts both ways.** With an ordinary walking program, a locked joint was worse than a powerless one.
7. **The leg study's "2 against 0" now has its odds,** 48% by chance, and the knee-only limit is stated.
8. **Card 9b has a lower threshold,** 98 A instead of 139 A. Card 9c now says what 39 robots cannot show.
9. **Upheld:** the ABB, TI, MAB, ODRI and FT-WBC facts, 4 mm at the hand, the silence table, and the advice to shrink.
