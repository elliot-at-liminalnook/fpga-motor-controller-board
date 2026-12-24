# Desk review: the stop boards (`boards.py`) and the supply branch (`part.c`)

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

Read on 2026-12-23. Nothing was run. Every number below is worked by hand or copied from a stored result file. The project's own results are **simulation**.

## Verdict

**The supply solver is sound. The board model has faults that change published rows, and most of them concern who notices a fault, not how far the arm moves.**

- **Two rows of the fault table contradict the board's own design page.** "Reset lead broken, noticed 0 of 16" and "clamp stuck on, noticed in 0.3 ms" both come from readings that are wired wrongly in the model (bugs 1 and 2).
- **One designed safeguard is missing.** The watcher's order "cut the supply, current still flows" is computed and then thrown away. Slower rules cover for it (bug 3).
- **One finding matters for real hardware.** The rule that drops the main contactor needs a current reading better than the chosen chip promises (bug 5).
- **We found nothing that overturns the headline,** 771 of 992 runs stopped. The bugs change when a fault is noticed or cut. This is a judgement from reading, not a new run.

Words: the **board** is the small watching computer with its timer chips. The **watcher** is its motion program, `studies/watcher/watcher.c`. The **rules** are its wire and current program, `studies/stopspec/walk.py`. The **branch** is the cable that feeds a few drives. The **clamp** is a resistor switched across the branch when braking lifts its voltage.

File names without a folder are in `independent/commercial/joint/outside/`. Results are in `independent/commercial/joint/cases/results/level1-confirmation.md` and `.json`.

## Suspected bugs, worst first

### 1. A broken reset lead cannot be seen by the board

- **Where:** `boards.py:139` (`reset_V`), with `cases/play.py:50` and `cases/faults.py:90`.
- **What it does:** the published fault is `reset_broken` on the *drive* side. It only hides the reset order from the drive. The board's reading of that lead is made from the board's *own order*, so it stays healthy.
- **What it should do:** a lead open between drive and board loses the drive's pull-up. The board then reads 0 V.
- **By hand:** healthy, the board reads 3.3 x 0.89 = 2.94 V, ratio 0.89, inside its window of 0.83 to 0.955. Open, it reads 0 V, ratio 0. The rule "reset lead voltage wrong" acts at the next 0.5 ms tick.
- **Proof in the project:** the board's own fault `reset_open` does set 0 V, and `test_board_deaths` expects the notice. `topics/STOPBOARD.md`, "Each wire, broken four ways", says "weaker, at once".
- **Published result that moves:** `topics/VIRTUALJOINT.md`, "reset lead broken": noticed 0 of 16 should become about 16 of 16. The sentence that the reset lead stays silent until needed is then wrong for an open lead. "Noticed in only 285" of 464 would rise by up to 16. The price is a stop at the moment the lead breaks.
- **Confidence:** high.

### 2. A shorted clamp transistor is reported by a pin that would not show it

- **Where:** `supply.py:61` (`clamp_gate = duty > 0`), used at `boards.py:140`. In `part.c:21` state 2 forces conduction.
- **What it does:** "stuck on" makes the *gate* reading true, so the board sees it at once.
- **What it should do:** two different breaks exist. If the comparator sticks high, the gate is high and the model is right. If the transistor shorts, the gate stays low. Only the current rule is left: over 20 A more than the drives report, for 20 ms.
- **By hand:** 37.8 V / 1 ohm = 37.8 A, over the 20 A limit, so noticed after 20 ms, not 0.3 ms. The resistor takes 37.8 x 37.8 x 0.020 = 29 J first, against about 0.6 J in 0.4 ms.
- **Proof in the project:** `STOPBOARD.md` says a stuck clamp is seen after 20 ms. The stored row says 0.3 / 0.5 ms.
- **Published result that moves:** "clamp stuck on", noticed 0.3 / 0.5 ms becomes about 20 ms for the shorted transistor. The stop count should stay.
- **Confidence:** high that the case is missing.

### 3. The watcher's supply cut is thrown away

- **Where:** `part.c:13` returns it as `o[4]`. `boards.py:114-126` reads `wo[0]`, `wo[1]` and `wo[2]` only.
- **What it does:** `watcher.c:83` asks for a cut when, 4 ms after a reset, more than a quarter of the current limit still flows. Here that is 0.25 x 85 = 21 A. Nobody obeys. The branch is then cut only by the rules, for example when the joint still moves 9 ms after the reset.
- **Example from the stored rows:** "short circuit on the branch", machine 0: 0.2986 ohm, joint nearly still. Reset at 2.40 ms, cut at 13.40 ms. By hand the short takes 37.8 / (0.2986 + 0.020) = 119 A. The watcher would have cut at about 6.4 to 7.4 ms. The extra 6 to 7 ms cost about 119 A x 35.4 V x 0.006 to 0.007 s = 25 to 30 J.
- **If the joint stands truly still,** the "still moves" rule never acts. The rule for unexplained current then cuts after about 20 ms, so the cost is 13 to 14 ms, about 55 J, not a missing cut. Bug 4 hides this by cutting earlier by accident.
- **Published results that move:** cut time on the short-circuit row gets shorter. The layer test for the supply cut may change too: it tests a weaker supply cut than the design has.
- **Care when fixing:** the test looks at the whole branch. A working neighbour at 900 W draws 24 A, over the 21 A limit, and would cause a cut after any reset. The rule needs the neighbours' current taken off.
- **Confidence:** high that it is ignored. Whether on purpose is not written anywhere.

### 4. "The joint still moves" is true for a joint that stands still

- **Where:** `boards.py:111` and `:139`: `angle_moves = c.reset and abs(v) > .15`. The cut rule is in `walk.py`, last lines of `rules()`.
- **What it does:** speed is the difference of two angle readings 5 ms apart. The sensor has 12 bits, so one step is 6.2832 / 4096 = 1.534 mrad. **One step of flicker reads as 1.534 mrad / 5 ms = 0.31 rad/s, twice the limit of 0.15.** The rule needs only one such reading, any time later than 9 ms after a reset.
- **How often:** sensor noise is 0.015 degree = 0.262 mrad = 0.17 step. Take the best case, a joint resting exactly in the middle of a step. A reading crosses to a neighbour step at 0.5 / 0.171 = 2.9 standard deviations, about 0.35 % of readings. In 200 ms there are 200 readings, so about 0.7 crossings are expected, a chance near 50 %. Anywhere else in the step it is likelier.
- **What it should do:** ask for movement over a distance or time that beats the sensor step. Two steps in 20 ms is 0.15 rad/s, for instance.
- **Why the tests miss it:** `outside/contract.py` and `tests/test_joint_outside.py` feed the board a perfect angle.
- **Published result that moves:** "a loaded joint still gets its branch cut after nearly every reset, because the board cannot tell falling from pushing". Usually the arm really is falling then, since reset comes long before the brake grips. So the sentence stays mostly true. **But a cure that waits for the brake would still fail until this is fixed.** Cuts after late resets would become fewer.
- **Confidence:** high on the arithmetic, medium on how many stored runs it touched.

### 5. The main contactor rule trusts 0.5 A, and the chosen chip does not

- **Where:** `boards.py:138`, `amps > .5`. The reading is `core.py:69`, exact, with only a 1 % gain error (`amps_err`).
- **What it does:** after a cut, over 0.5 A out of the battery means "the switch did not open". The main contactor then drops, and the whole robot loses power.
- **What is missing:** an offset, an error that is there even at zero current. The board reads the IMON pin of the TPS48111-Q1. Its input offset is **-200 to +200 uV** ([TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), p. 9, table, and Equation 12, p. 26; maker's specification).
- **By hand:** at the design's 0.25 mohm, 0.5 A is 125 uV. The offset is 200 uV / 0.25 mohm = **0.8 A**. If offsets were spread evenly, (0.8 - 0.5) / 1.6 = 19 % of boards would drop the contactor after every good cut. The even spread is our assumption. The sheet gives only the ends.
- **Published result that moves:** "Contactor stays" in the table of clashes, and the three-joint runs of `leg.py`. The cure is a limit above the offset, about 2 to 3 A, or a zero reading stored before each start.
- **Not known:** what IMON shows while the switch is off. The sheet lines read here do not say.
- **Confidence:** high on the numbers, medium on the effect.

### 6. The board reads braking current with its sign. The real pin probably cannot

- **Where:** `boards.py:134-136` (`extra`) uses negative `branch_a`.
- **What the source says:** IMON is a current source "proportional to" the load current through the resistor (SLUSEE5E, section 8.3.4, p. 25). No value for reverse current is given. We infer that it reads about zero then.
- **By hand:** the neighbour returns 500 W at 37.8 V = 13.2 A. Our joint returns 650 W = 17.2 A, its estimated peak. True branch current is -30.4 A and the drives report -30.4 A, so the unexplained part is 0. With a pin that reads 0 it is +30.4 A. That is over the 20 A limit. If it lasts 20 ms, the board resets a healthy drive for "clamp on without cause".
- **Published result that moves:** healthy work in the state "neighbours brake", towards more false stops.
- **Confidence:** medium. The reverse behaviour is inferred, not specified.

### 7. A dead or frozen processor still sends a message to the robot computer

- **Where:** `boards.py:51`. Only `power_lost` keeps `message()` quiet.
- **What it does:** when the processor freezes, the alive timer chip acts after 3 ms and the model writes a log line. That line sets `first`. The robot computer hears of it 2 ms later (`core.py:63`) and slows the arm.
- **What it should do:** a processor that is frozen or dead sends nothing. The robot computer must notice missing messages, or hear the drive report its stop.
- **By hand,** at 6 rad/s with the reset 48 ms after the freeze. With the message the plan runs 5 ms on, then slows at 100 rad/s2: 0.030 + 6 x 0.043 - 50 x 0.043 x 0.043 = 0.196 rad. Without it: 6 x 0.048 = 0.288 rad. The drive is asked to go 0.092 rad further, 37 mm at the hand, against a closing brake.
- **Published result that moves:** "watcher program frozen". The table may hide it, see the scoring note below. A processor with its pins let go resets the drive at once, so that row should hardly move.
- **Confidence:** high on the code, medium on the size.

### 8. After a planned stop the watcher can go deaf to new evidence

- **Where:** `boards.py:120`, with `part.c:13` and `watcher.c:20-21`.
- **What it does:** the watcher keeps the *first* reason for ever. A later, stronger reason goes into `later`, which `part.c` does not export. When the brake closes and the arm rings, the first reason is often "off its path" (1) or "too fast" (2). The board calls these its own doing and ignores them. It then also ignores everything that comes after, because the reason still reads 1 or 2.
- **Example:** planned stop at 0 ms, "too fast" at 25 ms, ignored. At 30 ms the branch draws 100 A, over the 85 A limit for three ticks. The watcher raises its order to "reset now", but the reason still says 2. No reset comes from it. The stop wire opens only at 45 ms.
- **What it should do:** export `later`, and ignore only when *both* reasons are 1 or 2.
- **Published results that move:** the seven faults "during a planned stop" (112 runs). Some would be noticed earlier. Those runs all stopped, so the count stays.
- **Confidence:** high on the code, low on how often it happened.

### 9. The question once a second always comes at the same moment of the job

- **Where:** `boards.py:76`: `floor(t) > floor(fault time)`.
- **What it does:** the robot computer asks at t = 1.000 s after power-up in every run. Moves start near 0.55 s, so the wait is linked to the job.
- **What it should do:** use a random start for the question, one for each machine. The wait should be spread evenly from 0 to 1 s.
- **Proof in the stored rows:** in all 13 noticed runs, fault time plus notice time is 1.000 s. Example: 0.6206 + 0.3794. The three missed faults struck at 0.537, 0.546 and 1.148 s, over 450 ms before the next question.
- **By hand:** a run is watched for at least 450 ms after its fault. With an even spread the question falls inside that window in 45 % of runs, about 7 of 16. The table has 13 of 16.
- **Published result that moves:** "watcher decides nothing", 13 of 16 stopped, **is too good**. About half would still be unstopped when the run ends.
- **Confidence:** high on the code, medium on the new count.

### 10. "Limits far too large" is only partly planted, and its designed check is left out

- **Where:** `boards.py:163-165` and `:129`.
- **What it does:** the "still moves after the stop" test reads `self.lim['track']`, which stays 0.10 rad. So one motion limit survives. The planted `notice_wrong_ms` belongs to a rule that can never act here (see hidden assumptions). The restart of the watcher also blinds it for 0.15 s.
- **Left out:** the design answers the robot computer's question with a checksum over its limits (`walk.py`, `host_answer`). `boards.py` plays the question only for the confused processor.
- **Published result that moves:** "watcher limits far too large", noticed 0 of 16. With the checksum it is found within one second.
- **Confidence:** high.

### 11. A short pulse gap can make the board believe the brake is closed

- **Where:** `boards.py:86`. It sets `s.closed` but does not take the brake order back.
- **What it does:** say the timer chip lapses at 0.20 ms and the pulse returns at 0.40 ms, between two processor ticks. The coil is fed again. But `s.closed` stays set, so a planned stop is **ignored** (`:130`), and so are "off its path" and "too fast" (`:120`). From 60 ms on, any move past 0.05 rad resets the drive.
- **Published result that moves:** probably none. The longest healthy gap is 0.103 ms (`limits.json`).
- **Confidence:** high on the code. Low effect today, but a trap for a fault such as a short stall.

### 12. Two small ones

- **Motor and joint angle are compared 1 ms apart** (`boards.py:114`, `watcher.c:46-47`). The board knows its angle is 1 ms old (`a[0]`) but does not tell the watcher. At 5.2 rad/s that adds 5.2 mrad, 8 % of the 65 mrad limit. The largest healthy reading of 42 mrad would shrink by up to that much. It causes false alarms, not missed ones.
- **A step under 5 nanoseconds gives zero volts** (`part.c:19`). `(int)(h / 5e-6 + .999)` becomes 0, the loop does not run and the branch reads 0 V. A drive at 37.8 V behind 10 mohm then appears to give 3,780 A, and `settle()` owes that to the next 50 us: 3,780 x 50e-6 / 2.4e-3 = 79 V. Published moments are rounded to 100 ns, so no stored result should be hit.

## Scoring that flatters these rows

This is in `cases/play.py`, not in the two files, but it decides how the board rows look.

**Rows with an ordered stop are compared with a healthy stop that begins 50 ms later.** Some broken parts stop the joint at once: watcher dead or frozen, no power, health wire or stop wire broken. The healthy run travels on for 50 ms. At 6 rad/s that is 0.3 rad, or 120 mm at the hand, of free credit. So "beyond a healthy stop, 0.0 / 1.2 mm" says little for them. Compare these with a stop at the moment the part broke.

## Hidden assumptions

- **Readings are perfect.** Branch volts and amps are exact means of the last 50 us, without noise, offset or filter. Only a gain error is drawn.
- **The neighbour's current is exact and at once.** The file says so itself.
- **The rule "joint does not do as ordered" can never act.** `angle_moves` needs a reset order, and the rule needs that there was none. The watcher does this job instead. Without the motion rules, nothing does.
- **The board does not read the switch chip's fault pin,** although `signals.csv` lists "FLT of U9". After a short-circuit trip it waits until the branch is under 20 V.
- **The watcher is blind until 0.15 s,** while the brake opens at 0.03 s. Published faults come later.
- **The supply's energy check is weak.** The loss is booked as (E - v) x current, so the account closes whatever the resistance is. It proves that currents add up. It does not prove that losses are right.
- **The clamp may look guilty when it is not.** The rule wants the branch over 39.3 V while the clamp conducts. The lowest drawn clamp turns off at 39.4 V. A volt reading 0.3 % low gives 39.28 V. That can reset a healthy joint.

## What is right, checked by hand

- **Drive and neighbour capacitors** (`part.c:22-23, 30-31`). Solving i = (v - x') / r with x' = x + (d/C)(i - inner) gives exactly the coded conductance 1 / (r + d/C) and source.
- **Battery and cable** (`part.c:27`). The coded step is the implicit form of L di/dt = E - rb i - v. Current can flow back only through the switch or its body diode, 0.8 V higher.
- **Clamp, diodes and trip.** The clamp obeys the voltage of the step before, with separate on and off levels. The diodes only take current. A trip stays tripped.
- **`owed` does not pile up.** Each new value is only the last step's error. If the next step is shorter, a little charge is lost: 5 A x 50 us / 2.4 mF = 0.1 V at worst, at a fault or release only.
- **Power the drives report** (`boards.py:135`). Torque x speed on the motor side plus 1.5 R i2 is right for this current convention, and the signs agree.
- **Gear side.** Angle is divided by the ratio and torque multiplied by it (`boards.py:114`). Both are right.
- **Time units.** The rules get milliseconds and the watcher seconds. All conversions checked are right.
- **Order against plan.** The order is sent 1 ms before the tick and the angle is 1 ms old, so the two delays cancel.
- **Random draws.** Board values are drawn separately. Each sensor has its own stream.

## Proposed tests

All are light unless marked. None was run.

| Bug | Test | Expected by hand | Would change our minds |
|---|---|---|---|
| 1 | Break the reset lead on the drive side of a resting joint | "Reset lead voltage wrong" within 0.55 ms | Silence, although the board reads 0 V |
| 2 | New fault: clamp conducts, gate reads low | Noticed after 20 to 21 ms, about 29 J in the resistor | Notice under 1 ms |
| 3 | 0.3 ohm short, joint perfectly still, exact angle | Today: cut about 20 ms after the short, by the unexplained-current rule. Repaired: 4 to 5 ms after the reset | A cut within 8 ms today |
| 4 | Still joint, real sensor model, reset once, 200 ms, 100 seeds | Today: cut in over half. Repaired: none | Under 10 % today |
| 5 | Add an offset of 0.8 A, cut a healthy branch | Contactor drops today, stays with a 3 A limit | It stays today |
| 6 | Cut negative current readings to 0, repeat healthy work in "neighbours brake" (heavy) | More "clamp on without cause" | No new stops on 28 machines |
| 7 | Freeze the processor at top speed, with and without the message | Plan 37 mm further without it | Under 5 mm difference |
| 8 | Planned stop, then "too fast", then 100 A | Reset within 4 ms of the 100 A once repaired | Reset comes today |
| 9 | Draw the question's start for each machine (heavy) | About 7 of 16 stopped in the window | Still 12 or more |
| 10 | Very large limits, then a joint creeping after a stop. Separately, ask for the checksum | Today the 0.05 rad test still acts. Checksum found within 1 s | The test stays silent |
| 11 | One pulse gap of 0.4 ms between ticks, then a planned stop | Today: brake stays open | Brake closes |
| 12 | Call the solver with a 1 ns step | Today: 0 V. Repaired: about 37.8 V | 37.8 V today |

One hardware check: measure IMON at 0 A, with the switch on and off, and with 10 A flowing backwards. It settles bugs 5 and 6. Load: hardware, on a current-limited supply with no joint attached.

## Order of repair

1. Bugs 1, 2, 3, 4 and 9. They change published rows or remove a safeguard, and each is a small change.
2. Bugs 5 and 6 belong in the board design as well as in the model.
3. The rest can wait for the next full run.

Affected pages: `topics/VIRTUALJOINT.md` (tables "Stops with a broken part" and "Every fault"), `topics/ROBOTSTOP.md` if it quotes them, `topics/STOPBOARD.md` (rule 4), `joint/outside/PARTS.md`.
