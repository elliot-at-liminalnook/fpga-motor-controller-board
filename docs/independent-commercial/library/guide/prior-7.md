# Prior art 7: relay, small guard, watching board, or both?

**Mostly known. Shrink the job from at least 1,232 runs to a logic check plus about 61 runs.** Wiring logic and hand sums put the small guard ahead of the bare relay. Safety drives already use its pattern.

**One cell must stay in the job.** With false pulses the guard is not simply "near 119 bad runs". If the robot computer orders the stop, our estimate is 32 to 52. The project's own limit for "watching board first" is 35. That cell can change the decision.

**Two smaller results.** A hung robot computer is already mostly covered, because its orders run out. And our distances from rest are about twice those of a real arm, because the modelled load is too compact.

*2026-12-23, corrected the same day by a challenger. Reading and hand sums only; nothing was run or measured. Project numbers are our simulation or estimates.*

## The question, copied from [the queue](../QUEUE.md), job 7

> **Relay, small guard, watching board, or both?**
> - **Decides:** which stop part gets drawn first. The largest single choice here.
> - **Method:** 154 fault runs for each of the four. The robot computer orders planned stops. Reset 0, 3 and 45 ms after the brake order. Relay delay 0, 5 and 10 ms. Honest and falsely pulsing health wire. Count "motor off" separately, and healthy machines stopped.
> - **By hand:** the relay leaves 8 to 29 runs not stopped, not 1. The small guard ends most of them. With false pulses it stays near 119 bad runs. No wait wins for a wild drive; waiting wins for a frozen one.
> - **Changes our mind:** back to the relay if the small guard ends fewer than 3 more runs. Watching board first if the guard has over 10 more bad runs and the repaired board stops no healthy machine in a set larger than 28.
> - **Load:** heavy.

## Words

- **Health wire:** the drive flips it at every healthy control step. Quiet means trouble.
- **Relay:** here, a timer that closes the brake when the health wire goes quiet. It does not switch the motor off.
- **Small guard:** the relay plus a stop memory, two timers and a wire that resets the drive. No processor.
- **Watching board:** has a processor and its own readings, and compares movement with the order.
- **PERMIT:** the robot computer's wire to the guard. Low means brake and reset at once.
- **STO, safe torque off:** the drive's transistors are blocked, so the motor cannot push.
- **SS1, safe stop 1:** the drive slows the motor first, then STO follows. **SS1-t** waits a fixed time. **SS1-r** also watches the slowing and cuts early if it goes wrong.
- **Diagnostic coverage:** the share of dangerous failures that a check finds.

## Answer, part by part

| Part of the question | Known? | Answer | Evidence |
|---|---|---|---|
| Must the motor be switched off as well as braked? | **Known** | Yes, when the drive has failed. In a planned stop the healthy drive holds until the brake grips | Findings 1, 2, 4 |
| Does the small guard beat the relay? | **Known by logic** | Yes: by up to 28 of 154 runs, if someone orders the planned stops | Sum A |
| Reset after 0, 3 or 45 ms? | **Known by hand** | At once, for a silent drive | Sum B |
| Relay delay of 0, 5 or 10 ms? | **Known by hand** | About 6 and 12 mm more drop from rest in our model. Far more if already moving | Sum C |
| What does a guard miss if the pulses lie? | **Known** | By itself, nearly everything | Finding 3 |
| Can the robot computer make up for that? | **Not known** | Perhaps for two thirds of it | Sum E |
| How often do the pulses lie? | **Not known** | No measured rate found. A standard gives plain watchdogs only its "low" grade | Finding 8 |
| Does the repaired watching board stop healthy joints? | **Not known** | Needs hours of work, not a count of machines | Sum D |

## What others already do

**1. A plain timer that ends in torque-off is normal practice.**
- *Value:* a safety relay orders the quick stop at once. Its delayed contact blocks the motor pulses later. The report calls this widely used and state of the art. It is rated PL d, the second-highest of five safety levels.
- *Source:* [IFA Report 4/2018, 3rd edition, in German](https://publikationen.dguv.de/widgets/pdf/download/article/3500), example 5, pp. 64–65.
- *Limit:* its trigger is a stop button, not a drive that falls silent. It shows no brake. The rating belongs to certified parts, **not** to our board.
- *Type:* safety institute's guide. *Confidence:* high for the pattern, medium for the transfer to us.
- *Affects:* `library/specs/small-stop-board.md`, `library/debates/relay-or-boards-FINAL.md`.

**2. Safety drives start brake and motor-off together, but only after the brake had time to close.**
- *Value, planned stop:* when the delay ends, STO and the safe brake output start together. The delay should be at least ramp time + pulse-off delay + brake closing time. So the drive still holds while the brake closes. The timer has two channels; the ramp has only one.
- *Value, internal safety fault:* the motor is blocked and the brake applied, by default without delay. The maker warns that a vertical axis can then move uncontrolled.
- *Source:* [Siemens S120 Safety Integrated manual, 06/2020](https://cache.industry.siemens.com/dl/files/722/109781722/att_1031219/v1/S120_safety_fct_man_0620_en-US.pdf), printed pp. 82 and 92 (PDF pp. 84 and 94).
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* the relay option. A part that closes the brake but leaves the motor on is not this pattern.

**3. The weakness of a plain timer is also known, and so is the cure.**
- *Value:* during the SS1-t delay nobody watches the drive. It may fail to slow down, or at worst speed up. If that is not acceptable, the report says SS1-t is unsuitable. SS1-r notices the fault quickly.
- *Its example:* a sugar centrifuge must use SS1-r, because a faulty drive could accelerate a drum weighing tonnes.
- *Source:* the same IFA report, p. 15; repeated on p. 65, which adds mechanical brakes as a further measure. [SEW](https://download.sew-eurodrive.com/download/html/31986773/en-EN/4305895412355852494475.html) says its SS1-t "does not monitor the stopping of the drive".
- *Type:* safety institute's guide and maker's specification. *Confidence:* high; two separate sources.
- *Meaning for us:* the comparison is loose. SS1-t is blind for a **known, short** time. A guard fed with lying pulses is blind **without limit**. The choice depends on the harm, not only on a count of bad runs.

**4. A drive that has failed often cannot brake.**
- *Value:* the cause is often unknown, so in most cases only STO is left. If a raised load could fall, a mechanical brake may be needed.
- *Value:* with an emergency stop the drive energy is always removed in the end. The report therefore calls mechanical brakes indispensable on vertical axes.
- *Source:* IFA report, pp. 39 and 36. *Confidence:* high.
- *Affects:* the "reset after 45 ms" rows. Counting on a faulty drive to hold is not normal practice.

**5. Two switches on a brake coil are a published pattern, but that design is too small for our brake.**
- *Value:* one switch on each side of the 24 V coil, driven separately, with fault reporting. Rated up to 2 A.
- *Ours:* the coil takes 2.5 A at 20 °C and up to 3.3 A cold ([small guard page](../specs/small-stop-board.md), R3).
- *Source:* [TI TIDA-01600](https://www.ti.com/lit/pdf/tidudr4), pp. 1–3 and 8. *Type:* maker's reference design. *Confidence:* high for the circuit.
- *Affects:* requirement R3. Copy the idea, not the parts.

**6. A brake test does not prove an emergency stop.**
- *Value:* a passed static test can still hide a slightly longer overrun. The insurers' sheet therefore prefers a guided stop to stopping on the brake.
- *Value:* the static test should load the brake with 1.3 times the greatest load. For us: 1.3 × 17.3 = **22.5 N·m**. Our self-test already uses that figure.
- *Source:* [DGUV FBHM-005, English](https://publikationen.dguv.de/widgets/pdf/download/article/4334), p. 3; IFA report, p. 36. *Confidence:* high.
- *Affects:* all four options equally. None of them cures a worn brake.

**7. Joint makers do add independent watching, but we found no useful comparison.**
- *Value:* one joint drive paper compares currents and angles, and switches off by two paths. In one planted fault the limit was crossed 38 ms later (our subtraction: 2.038 − 2.000 s). It mentions no brake. Its coverage figures (90, 99 and 85%) are estimates.
- *Source:* [Machines 2022, 10, 360](https://www.mdpi.com/2075-1702/10/5/360), read through an automatic summary, twice. A [2025 patent](https://patents.google.com/patent/US12318920B2/en) describes two processors in a joint, either of which can stop it; not reopened by the challenger.
- *Type:* one trial per fault; patent claim. *Confidence:* medium for the numbers, low for any transfer to our joint.

**8. A standard already grades a timer like ours: "low".**
- *Value:* IEC 61508-2, table A.10, gives a watchdog with its own clock but no time window at most "low" diagnostic coverage. "Low" means 60% to under 90%.
- *Why it fits:* a timer without a window finds pulses that come too late, not pulses that come too fast. Our timer (requirement R1) has only the late limit.
- *Source:* Analog Devices, [watchdog article](https://www.analog.com/en/resources/analog-dialogue/articles/improving-industrial-functional-safety-part-4.html) and [supervisor article](https://analog.com/en/resources/analog-dialogue/raqs/raq-issue-226.html), **seen only as search extracts**; the first page did not open. The standard itself was not read.
- *Type:* chip maker reporting a standard. *Confidence:* medium.
- *Limits:* this is the most a designer may **claim**, not a measured rate. It is about program flow, not about a wrong sensor. Our pulse also stops on a known drive fault, which a plain watchdog does not.
- *Affects:* any sentence that treats the health wire as proof of health.

## Hand sums for our joint

Inputs: load 17.3 N·m, hand 0.4 m out, inertia 0.308 kg·m², brake 60 N·m gripping at 32.4 ms, start from rest.
- Gravity alone: 17.3 / 0.308 = 56.2 rad/s².
- Brake against gravity: (60 − 17.3) / 0.308 = 139 rad/s².
- A drive pushing down at 60 A, plus gravity: 92 / 0.308 = 299 rad/s² ([small guard page](../specs/small-stop-board.md)).

### A. With honest pulses, the table can be filled in from the wiring

The stored relay row has 14 bad runs of 154. In 28 more, the motor was still on. Those are four faults on seven machines each ([scoring review](../code-joint/scoring.md), bug 2). The two groups do not overlap.

| Fault, 7 runs each | What the small guard does | Motor off? |
|---|---|---|
| Frozen, own watchdog dead | Pulses stop: brake and reset | Yes, by itself |
| Health wire stuck "healthy", stop ordered | Nothing by itself. The computer's PERMIT wire resets the drive | Only if ordered |
| Output stage ignores "off", stop ordered | Same. Reset still acts in this model | Only if ordered |
| Joint angle sensor slipped, stop ordered | Same | Only if ordered |

| Honest pulses, strict count | Bad of 154 |
|---|---:|
| Relay | 14 + 28 = **42** |
| Small guard, computer ends planned stops | **14** |
| Small guard, nobody orders the reset | 14 + 21 = **35** |
| Both boards | **13** |

- The gain is 28, or 7 without an order. Both are above the limit of 3. **The "back to the relay" test cannot fail unless the wiring or the model is wrong.**
- These faults act the same way on every machine. Expect steps of about 7 runs, so a limit of 3 has little meaning.
- "Ignores off" was stored with strength zero, so its seven runs never tested that fault.
- *Type:* our simulation plus logic. *Confidence:* high for the direction, medium for the counts. The guard has never been modelled.

### B. When to reset

| Drive, from rest | Reset at once | After 3 ms | After 45 ms |
|---|---:|---:|---:|
| Frozen but still holding | 17 mm | 14 mm | about 0 |
| Pushing down at 60 A | 17 mm | 30 mm | about 290 mm |

- *At once:* 56.2 × 0.0324 = 1.82 rad/s after 0.0295 rad. Stopping adds 1.82² / 277 = 0.0120 rad. Total 0.0415 × 0.4 m = **17 mm**.
- *Holding, 3 ms:* free for 29.4 ms: 1.65 rad/s, 0.0243 + 0.0099 = 0.0342 rad = **14 mm**.
- *Pushing, 3 ms:* 0.90 rad/s and 0.0013 rad at 3 ms. Then 29.4 ms of gravity: 2.55 rad/s and 0.0520 rad. Stopping adds 0.0235. Total 0.0755 rad = **30 mm**.
- *Pushing, 45 ms:* at 32.4 ms 9.7 rad/s and 0.157 rad. The push still beats the brake by 32 N·m. At 45 ms 11.0 rad/s and 0.288 rad. Stopping adds 0.437 rad. Total 0.725 rad = **290 mm**.
- **Waiting 3 ms saves 3 mm or costs 13 mm. Waiting 45 ms saves 17 mm or costs about 270 mm.** A guard that cannot tell the two apart should reset at once.
- This holds for a *silent* drive. In a planned stop with a healthy drive, keep the motor on until the brake grips.
- *Confidence:* high for the direction, low for the sizes (sum F). Friction, gear play, noticing time and starting speed are left out.

### C. Relay delay

- 5 ms more: free for 37.4 ms, 2.10 rad/s, 0.0393 + 0.0159 = 0.0552 rad = **22 mm**, so 6 mm more.
- 10 ms more: free for 42.4 ms, 2.38 rad/s, 0.0505 + 0.0205 = 0.0710 rad = **28 mm**, so 12 mm more.
- Already moving fast, our older runs give 4.6 mm for each millisecond: 23 and 46 mm ([relay page](../stopboards/relay.md)). **Design for this case, not for rest.** No new run is needed to choose an electronic switch.

### D. How much healthy work proves a low false-stop rate?

With no false stop in *n* machines, up to 1 − 0.05^(1/n) may still be bad (95% limit).

| Machines, no false stop | Share of bad machines still possible |
|---:|---:|
| 7 | 35% |
| 28 | 10% |
| 298 | 1% |

- **Even 300 clean machines answer only half the question.** They limit the share of badly fitting machines. They say little about stops per hour.
- The project's target is one false stop per robot in 500 h. With 24 joints that is one in 12,000 joint-hours.
- To show that with no false stop at 95%: 3 × 12,000 = **36,000 joint-hours**, or 1,500 h of the whole robot.
- 300 simulated runs of 1 s each give 300 s, or 0.08 h. That is about 430,000 times too little.
- *Meaning:* use simulation to find causes and margins, such as the longest healthy pulse gap against the timer limit. Get the rate from logged hours on real hardware.
- *Type:* arithmetic. *Confidence:* high, if false stops come at random. Repeating causes behave differently.

### E. False pulses: what the robot computer could save

The stored "both boards gone, no health wire" row has 119 bad runs: 13 that are bad anyway, and 106 more. In it the computer never asks for the brake. The job says that it should. The [second verdict](../debates/relay-or-boards-VERDICT2.md) already called 119 an upper figure.

| Who could notice, from its own messages | Faults | Runs of 106 |
|---|---|---:|
| Computer: the drive reports a fault or stops answering | Current sensor stuck 7; weak wrong voltage 7; strong wrong voltage, three kinds, 21; frozen, three kinds, 21; main loop stuck 7; supply wire cut 4 | **67** |
| Computer, only if it compares motor and joint angles | Motor angle sensor slipped 7, frozen 6; one motor turn off 7 | **20** |
| Not the computer | Computer silent 7; orders late 7; wrong orders 4; wild orders 1 | **19** |

- Computer listens to the drive: 119 − 67 = **52**. It also compares angles: 52 − 20 = **32**.
- The [small guard page](../specs/small-stop-board.md), question 1, says "watching board first" above 35. **Our two estimates lie on both sides of it.**
- These are best cases. They assume the computer acts before the hand is 25 mm off, and that a reset ends the push. In seven runs the reset lead is broken as well.
- Some of the 106 can hardly happen. A frozen program (21 runs) or a dead supply (4) cannot make our pulse itself. Those need noise or a stuck part as a second fault.
- *Type:* estimate from fault names and stored counts. *Confidence:* low for the numbers, high that 119 is not the answer when a computer is present.

### F. Our load is not a real arm

- 17.3 N·m with a link inertia of 0.18 kg·m² means about 17 kg within 0.10 m of the joint ([load review](../code-joint/load.md)). A uniform 0.4 m rod with the same torque has 0.47.
- The motor adds 5.69e-4 × 15² = 0.128. So a rod gives 0.598 kg·m² in place of 0.308.
- Drop from rest = ½ × load × t² / inertia × brake / (brake − load).

| From rest | Our model | Rod-like arm |
|---|---:|---:|
| Reset at once | 17 mm | **8.5 mm** |
| Holding, 3 ms | 14 mm | 7 mm |
| Pushing, 3 ms | 30 mm | 16 mm |
| Pushing, 45 ms | 290 mm | about 150 mm |
| Relay 5 / 10 ms later | +6 / +12 mm | +3 / +6 mm |

- *Rod, at once:* 28.9 rad/s² for 32.4 ms: 0.94 rad/s, 0.0152 + 0.0062 = 0.0214 rad.
- **No choice changes.** The sizes halve. A moving arm is different: more inertia then also means a longer stop.

## Does a hung computer leave the motor on? Mostly not

The first version of this page said so. That was too strong.

- **The pulse needs fresh orders.** Our patch flips the wire only while the drive makes ordered torque. A drive whose orders have run out is not on that list (`studies/patchreview/combined/first.patch`, class `ExtWire`).
- moteus lets orders run out after 0.1 s as delivered (`default_timeout_s`, `fw/bldc_servo_structs.h:644`). Our firmware's permission time is 20 ms, but it ends the pulses only with repair 0102 ([patch review](../../topics/PATCHREVIEW.md), hazard 2). Without that repair, rely on the 0.1 s only.
- So a **fully** hung computer ends the pulses, and the guard brakes and resets. *Type:* code reading. *Confidence:* high for the logic. The patch is not cleared for a loaded joint.
- **What remains:** a half-hung computer that keeps sending orders but never ends the planned stop. Also a health wire that lies at the same moment.
- Siemens and IFA use a timer outside the ramp control for such cases (findings 1, 2). Our robot-level design has one too, at 4.2 s, but only in its second stage ([robot stop logic](../specs/robot-stop-logic.md), no. 19).

**Proposal, not a decision:** keep a slow backstop as an option. It must be longer than our simulated handover of 293 ms.
- **The price:** with a dead brake the backstop drops the arm later instead of never. In our runs a blind 45 ms dropped it on 16 of 16 such machines. The careful handover still dropped 5 of 20.
- **How likely is a dead brake?** IFA (p. 36) says a sudden total failure of a spring brake is usually not assumed. The insurers' sheet (p. 1) names wear and oil as causes of a weak one. Daily brake tests lower this price.

## Recommendation: shrink, but keep one false-pulse row

**Card 1. Logic check of the guard**
- **Question:** does any single stuck part leave the brake open and the motor on after PERMIT falls or the pulses stop?
- **Why it matters:** the last check before drawing. It covers timing races that the joint model cannot show.
- **Method:** a small logic simulation of the guard's five states, as in question 3 of the [small guard page](../specs/small-stop-board.md). Hold each timer, latch and switch stuck in turn.
- **By hand:** one stuck timer or switch: still brake and reset. A latch stuck at "armed" with a silent drive: **brake, but no reset**. The specification already admits this.
- **Changes our mind:** any other case with the motor still on.
- **Load:** light. **Priority:** 1.

**Card 2. The guard in the joint model, honest pulses**
- **Question:** does the motor go off where the wiring says so?
- **Method:** four faults of sum A and one stuck timer, 2 machines each. A brake that does not grip, 7 machines. 5 × 2 + 7 = **17 runs**. Reset at once. The computer ends planned stops. Store "motor off" and "arm still" separately. Two machines are enough for a yes-or-no wiring question.
- **Repair first:** the repairs listed in job 7. The guard model does not exist yet.
- **By hand:** motor off in 10 of 10 with a working brake.
- **Changes our mind:** any one of the 10 with the motor still on.
- **Load:** light by run count, not timed. **Priority:** 1.

**Card 3. False pulses, with a computer that acts**
- **Question:** how much of the lying-pulse harm can the robot computer remove through PERMIT?
- **Why it matters:** it can move the watching board to first place.
- **Method:** pulses always healthy, 22 faults, 2 machines = **44 runs**. The computer drops PERMIT on a drive fault, silence or an angle mismatch. Record which of the three came first, and the hand's travel until then.
- **By hand:** about 52 of 154 bad with fault and silence only, about 32 with the angle check. Scaled to 44 runs: 15 and 9.
- **Changes our mind:** more than 10 bad of 44 **with** the angle check. That is the limit of 35 of 154, scaled. Then repeat on all 7 machines before deciding, because 44 runs are few.
- **Load:** light by run count, not timed. **Priority:** 1.

**Sum:** 17 + 44 = 61 joint runs, against 154 × 4 options × 2 kinds of pulse = 1,232. That is 5%.

**Drop:** the 3 and 45 ms resets, the relay delays, and false pulses without a computer.

**Move to a later, separate job:** the watching board's false stops. Use simulation for margins, and logged hours for the rate.

## The decision it can change

- **Which part is drawn first:** still the small guard, for a bench joint with nobody in reach. This agrees with the [third verdict](../debates/relay-or-boards-FINAL.md). Card 3 can still overturn it.
- **What the robot computer must do:** compare motor and joint angles, and drop PERMIT on a mismatch. By sum E this is worth up to 20 of 154 runs with lying pulses, and it needs no new board.
- **When the watching board becomes necessary:** when a joint works unwatched, or when a failed stop could do harm that is not acceptable. That is a risk decision, not a simulation result.
- **Simpler is not proven.** After its review the small guard has 32 to 36 parts and 11 wires per joint. Whether a small processor would be simpler is still open there (question 10).

## Rules worth keeping

| # | Rule | Why it works | When it fails | Strength | Source | Check in under an hour |
|---:|---|---|---|---|---|---|
| 1 | When a drive **fails**, close the brake and switch the motor off together. When it is **healthy**, let it hold until the brake has closed | A failed motor cannot fight the brake; a healthy one stops the load from sagging | Balancing robots. In a fault the load still drops until the brake grips | Strong | Siemens pp. 82, 92; IFA pp. 36, 39 | Trace both cases on paper |
| 2 | Give each planned stop a separate timer: at least ramp + switch-off delay + brake closing time | It still works when the program hangs | A brake that does not grip. Less needed if orders run out by themselves | Strong | Siemens p. 82; IFA pp. 64–65 | Add the three times |
| 3 | Use a plain timer only if you accept a drive that speeds up until the timer ends. Otherwise watch the movement | A timer sees no movement | The watcher uses the drive's own faulty sensor | Strong | IFA pp. 15, 65; SEW | Work out the travel at full push for the whole delay |
| 4 | Before a fault table, fill it in from the wiring. Simulate only the cells you cannot fill | Logic faults repeat on every machine | Timing races, analog effects, and any cell where a second watcher can act | Medium: our own case | Sums A, E | One page, one row per fault |
| 5 | To show fewer than one false stop in *H* hours, log 3 × *H* hours without one | Few hours allow a high hidden rate | Causes that repeat instead of striking at random | Strong: arithmetic | Sum D | 3 × your target hours |
| 6 | Treat a pulse timer as "low" coverage: 60 to 90% at the very best | It finds late pulses, not wrong work | Checks tied into the pulse can do better | Medium: extracts only | Finding 8 | List your faults; mark those that stop the pulse |
| 7 | Test a holding brake at 1.3 times the greatest load | Shows wear before the load slips | Says nothing about stopping time | Medium: one institute's advice | IFA p. 36 | 1.3 × load torque |

## How we searched, and what is missing

- About fifteen web searches in two rounds: SS1-t and brakes, vertical axes, watchdog coverage, fault injection in motor drives, independent joint monitors, open robots with brake boards.
- **Not found:** a published comparison of relay, guard and monitor on one joint; a measured rate of drives that fail while still sending healthy pulses; an open robot project's log on this choice. "Not found" is not "does not exist".
- **Could not open:** the Analog Devices watchdog article (timed out) and Kollmorgen's pages on vertical axes (refused). Search extracts of Kollmorgen say that STO cannot be delayed by its drive and that a vertical load may drop a little. We build no rule on that.
- **Not read:** the paid standards IEC 61800-5-2 and IEC 61508-2. Both are second hand here.

## Changed after challenge

| First version | Now | Why |
|---|---|---|
| Drop the whole false-pulse table; the guard stays near 119 | One row of 44 runs kept. Estimate 32 to 52 with an active computer | The 119 comes from runs in which the computer never asks for the brake. The limit of 35 lies inside our range |
| "A planned stop has no time limit in hardware", shown as a new gap | Mostly covered: orders run out, pulses stop, the guard acts | Read in our patch and in moteus. Only a half-hung computer remains |
| 42 runs, 7 machines for each fault | Logic check first, then 17 runs | The page's own argument: wiring faults repeat on every machine |
| About 300 clean machines prove a 1% false-stop rate | Hours count. The project's target needs 36,000 clean joint-hours | A share of machines is not a rate per hour |
| Drop from rest 17 mm, sizes "medium" | Sizes "low"; about 8.5 mm for a rod-like arm | The modelled load is too compact |
| Rule 1: brake and motor-off "as one action" | Split into failed and healthy drives | Siemens leaves time for the brake to close first, and warns about vertical axes |
| No watchdog coverage given | "Low", with its source and limits | Found in search extracts; confidence medium |
| TI brake circuit simply supports R3 | Pattern only: 2 A design, 2.5 to 3.3 A coil | Read on its page 3 |

**Checked and unchanged:** the IFA quotations on pp. 15, 39, 64 and 65, the Siemens and insurers' pages, sums A to C, and the order of the options with honest pulses.

**Not settled by this challenge:** the counts in sum E. They come from fault names, not from runs.
