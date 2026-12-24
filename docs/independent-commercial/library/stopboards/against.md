# The plain relay closes the brake, but in 28 of its 154 runs the motor never let go, and our table counted those as good

**The strongest case against the relay is that it answers only half of a stop.** It grips the shaft. It never tells the drive to let go. Our score calls a joint "stopped" once the brake grips, even if the motor still pushes against it.

- **Counted our way:** the relay turned 1 of 154 runs bad.
- **Counted as "brake closed and motor off":** 29 of 154 turned bad, all of them fine with both boards. All are our simulation, on seven machines.
- **The "relay" we simulated was not a plain relay.** It had an electronic timer, the fast brake clamp, two brake switches, a planned stop input and a message to the robot computer.

**The smallest thing that closes these gaps has no processor.** It is the simulated relay plus four additions:

1. a memory that stays "stopped" until a person presses start,
2. a 45 ms delay that then opens the drive's stop wire,
3. a transistor on the drive's reset pin,
4. a second timer, so that each of the two brake switches has its own.

Wrong orders need a check in the drive's firmware, not a board.

**The case is not one-sided.** The relay had less wrong motion on average than our boards. It has no motion rules that can stop healthy work, and it never drops the neighbours. So this page argues for "relay plus a little", not for the two boards as drawn.

Written 2026-12-23, by reading only. Nothing was run, built or measured for this page.

## Words

- **Health wire:** the drive changes its level at every healthy control step. Quiet means trouble.
- **Stop wire:** the drive runs only while it is held low. **Reset lead:** pulls the drive's reset pin, which switches the motor off whatever the program does.
- **Latch:** a memory. Once stopped, it stays stopped.
- **Hidden break:** a broken part that nobody notices until it is needed.
- **Permission:** a time limit sent with each order. Our patched drive lets go about 20 ms after the last one.
- **Deaf output stage:** the transistors go on although the program says off.

## What this would change in our design

| Now | Proposed | Why |
|---|---|---|
| Score "stopped" if the brake grips | Also require that the motor is off | Finding 1 |
| Choice between a relay and two boards | A third choice: a small board without processor, below | Findings 1, 4, 5 |
| Wrong orders are the board's job | An order check in the drive: refuse a jump, and need a running number | Finding 3 |
| Health timer acts after 0.17 to 0.29 ms | Look at about 1 ms | Finding 7: costs roughly 2 mm, forgives a missed step |
| Supply switch in the first build | Later. Keep a fuse per branch and the main contactor | In the virtual joint it was needed only with three things broken. **The price:** in our paper walk, 12 single breaks lose the stop without it (`topics/STOPBOARD.md:347`) |
| Brake start test at 17.3 N·m | 22.5 N·m, which is 1.3 times the load | Finding 9 |

### The smallest board, as a proposal

| Part, per joint | Closes |
|---|---|
| Health filter and **two** timers, one for each brake switch | A stuck timer or a stuck switch |
| Two brake switches and the 58 V clamp, as in STOPBOARD | Slow brake, one shorted wire |
| Reset transistor. Acts about 3 ms after the pulses stop | Frozen drive whose own watchdog is dead |
| Stop wire transistor | Planned stop with a healthy drive |

| Part, shared | Closes |
|---|---|
| Latch with a start button of its own | Brake that opens again by itself |
| Stop button in the latch's supply | Stop without any program |
| One 45 ms delay, then all stop wires open. If the **button** was pressed, reset too | Drive that fights the brake |
| Start window: reset is released for a few seconds after "start" | Without it the drive never gets to send its first pulse |

**Not on this board:** processor, output angle chips, bus chips, supply switch, clamp for braking energy.

**Kept outside it:** the start test, run by the robot computer, which needs a few sense wires from the board. The order check, in the drive. A fuse per branch. The contactor.

**Hours, from our own list for four joints** ([`hours.csv`](../../../../independent/commercial/studies/stopspec/hours.csv), likely column, sum of design, first power-up and test):

- Logic board: 445. Take off processor and bus (29), angle inputs (20) and program (120): **276**.
- The same without latch and delay (32) and reset leads (24): **220**. That is the simulated "relay".
- So the step from "relay" to this board costs about **56 hours**. The step from here to both boards costs 607 − 276 = **331**.
- This is subtraction, not a new estimate. The start window, start button, firmware check and start test program are not in it.

## Which faults the relay misses

### One thing broken

| Fault | Both boards | Relay | Closed by the small board? |
|---|---|---|---|
| Wrong orders, 0.08 to 0.21 rad off | stopped, 4 of 4 | **missed, 4 of 4** | No. Order check in the drive |
| Orders that drift away slowly | missed, 16 of 16 | not run; nothing in it could see this | No. Neither does the big board |
| One old order repeated | noticed on 5 of 10 machines where it mattered, always by the board | not run; nothing in it could see this | No. Running number in the drive |
| Drive answers nothing | stopped, 7 of 7 | goes on working, 7 of 7 | No. Robot computer must stop it |
| Joint angle sensor slips | stopped in 3 to 4 ms | not noticed, 7 of 7 | No. Robot computer can compare |
| Motor angle sensor freezes | board first in 7 of 14 | noticed on all 7, but at up to 42 mm on one | Partly, by the drive |
| Program believes a wrong voltage | board first in 10 of 16 | not run | **No. Real gap** |
| Clamp stuck on, battery lost or sagging | board first | not run | No. Fuse, contactor, robot computer |
| Its own timer or switch stuck at "run" | found while running or at start | **stop gone, and hidden** | Yes, by doubling and the start test |
| Planned stop | brake, then motor off at about 45 ms | **brake, motor keeps pushing** | Yes |

"Not run" means that no stored relay run has this fault. The board figures there are from the 16-machine table ([level1-confirmation](../../../../independent/commercial/joint/cases/results/level1-confirmation.md)). The others are from the seven moving machines of the layer comparison.

### Two things broken

| Pair | Both boards | Relay | Closed by the small board? |
|---|---|---|---|
| Program frozen, drive's own watchdog dead | motor off after 3.4 to 3.9 ms | **never off, 7 of 7** | Yes, reset |
| Health wire stuck at "healthy", planned stop | off 45 ms after the order | **never off, 7 of 7** | Yes, stop wire |
| Health wire stuck at "healthy", then the drive lets go | noticed over the bus, about 9 ms | not run. By logic **the brake never closes and the arm falls** | **No.** Start test, or the robot computer |
| Wrong voltage, stage deaf, reset lead broken | supply cut at 30 ms | not run. By logic never off | No. Three broken things |

## Findings

**1. In 28 of 154 relay runs the motor never let go, yet all 28 count as "stopped".**
- *Value:* four faults on each of seven machines have no motor-off time at all. They are "output stage ignores off", "health wire stuck healthy", "joint angle sensor slipped" and "frozen, own watchdog dead". With both boards the count is 0 of 154. The older set of three machines gives 12 of 66 against 0.
- *Check by hand:* the relay's 14 "bad" runs are other faults (six limit lost, four wrong orders, three supply wire, one frozen angle). So 14 + 28 = 42 of 154 are bad under the stricter count, against 13 with the boards.
- *Why three of the four are the same story:* the test orders a planned stop there, and nobody opens the stop wire. The healthy drive goes on holding against the closed brake.
- *Source:* rows with `"push_ended_ms": null` in [`layers-moving-selection.json`](../../../../independent/commercial/joint/cases/results/layers-moving-selection.json) and `layers-selection.json`. The rule is `held` in `joint/cases/scoring.py:35`: motor off **or** brake at 90%.
- *Evidence:* our simulation and code reading. *Confidence:* high that the rows say this. Medium that it matters on a robot, see findings 2 and 6.
- *Affects:* `topics/VIRTUALJOINT.md` lines 12, 194 and 200.

**2. The brake is not sure to win against the drive.**
- *Value:* the brake is sold with 4 N·m, 10% less above 60 °C. Our heavy joint allows 60 A. By hand, warm motor: 60 A × 0.082 N·m/A = **4.9 N·m**. Gravity adds up to 17.3 ÷ 15 = 1.15 N·m at the motor when it pulls the same way.
- *So:* a drive that pushes at its limit can drag a brake at the low end of its tolerance. A brake at the high end (+75%, 7 N·m) holds it. In our runs the brakes held.
- *Source:* mayr B.8981.EN p. 15, table and notes 1 to 3; motor constant 0.083 N·m/A in `joint/outside/PARTS.md`; `servo.max_current_A` 60 in `topics/PACKAGE.md:136`.
- *Evidence:* maker's specification plus our hand sum; gear friction left out. *Confidence:* medium. The maker also writes that the nominal torque is a very likely lower limit, not a guaranteed one.
- *Affects:* the advice that the relay is enough; `topics/HOLDARM.md`.

**3. The relay misses wrong orders below the drive's own error limit, exactly where a hand sum puts it.**
- *Value:* the drive caught jumps of 0.246, 0.279 and 0.292 rad. It missed 0.080, 0.145, 0.159, 0.173 and 0.207 rad. The last but one is on a machine that the comparison leaves out.
- *By hand:* the limit is 0.5 motor turn. π ÷ 15 = **0.209 rad** at the joint.
- *It gets worse for walking:* our own advice widens that limit to about 0.6 rad. All eight jumps would then pass.
- *A board is not needed for this.* An order comes every 2 ms and the fastest job here moves at 6.7 rad/s, so a healthy step is 6.7 × 0.002 = 0.013 rad. The smallest wrong jump is 0.080 rad, six times more. Our later rule "order jumps" (0.02 rad, timed by a running number) found 16 of 16.
- *What that check cannot do:* slow drift passes it, and a healthy arm was stopped by an early version that timed orders by arrival.
- *Source:* `values` in the same JSON; `topics/PACKAGE.md:150` and `:171`; [WATCHMORE](../../topics/WATCHMORE.md) score table.
- *Evidence:* our simulation, hand sum. *Confidence:* high for the threshold, medium for the cure. In WATCHMORE the rule sits in the board. Moving it into the drive is our proposal, and then it shares the drive's faults.
- *Affects:* `topics/STOPBOARD.md` block list, the firmware patch list.

**4. "Plain relay" is a generous name for what was simulated.**
- *Value:* the setting removes only the board's program and its alive timer. These stay: a 0.23 ms electronic timer, the filter, two brake switches with the fast clamp (24 to 32 ms grip), the rule that closes the brake on a planned stop, and the message that makes the robot computer slow down.
- *What a bare contact lacks:* it cannot follow a pulse train by itself, and it cannot tell the robot computer anything.
- *With only a diode on the coil* the brake needs 90 to 108 ms. In our table for the slow brake, a frozen drive at top speed then moved the hand 258 mm (middle) beyond a healthy stop, not 39.
- *Source:* `joint/cases/layers.py:22`; `joint/outside/boards.py:51`, `:87` and `:106`; `cases/results/fastest-confirmation.md`; `topics/STOPBOARD.md`, brake drive table.
- *Evidence:* code reading, our simulation. *Confidence:* high.
- *Affects:* `RECOMMENDATION.md:44`, `STATUS.md:142`, which say "a plain relay". The parts themselves are covered in [relay](relay.md).

**5. Nothing in the relay remembers a stop.**
- *Claim:* the brake coil follows the pulses directly. If pulses come back, the brake opens again. No person is asked.
- *How likely:* less than it sounds. Our patched drive stays off after a fault until the computer sends "stop" and then a new order. A robot computer that does this by itself, as a retry, would reopen the brake.
- *A loose health wire is the plainer case:* it opens and closes the brake as it wiggles. The drive holds meanwhile.
- *Source:* `joint/outside/boards.py:87`, and line 106, where the program returns before it could store anything; `topics/PATCHREVIEW.md:37`; [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) on the loose button wire that undid a stop.
- *Evidence:* code reading. No stored run shows it. *Confidence:* high for the logic, low for how often.
- *Affects:* the relay option; needs a latch.

**6. A frozen drive that nobody resets heats up instead of running away.**
- *Value, by hand:* a frozen program leaves a fixed voltage. At 6.5 rad/s the motor turns at 98 rad/s and its own voltage is 98 × 0.0553 = 5.4 V. Once the brake holds, 5.4 V ÷ 0.0295 Ω = **about 180 A**. Winding heat is 1.5 × 180² × 0.0264 = **about 1.3 kW**. Good for ever is 40 A, which is about 60 W.
- *The fuse does not end it.* Total 1.4 kW ÷ 37 V is about 39 A from the battery. The branch fuse is 60 A and the trip 140 A.
- *The honest other side:* the fixed current also holds the shaft. In all seven such runs the hand moved **less** without the reset: by 13.5 mm on average, 37 mm at most. Frozen while holding, the current is only about 14 A, which is harmless.
- *Source:* motor data in `joint/outside/data.py:21-27`; rows "frozen, own watchdog dead", `moved_mm`, in both halves of the JSON; fuse and trip in `topics/STOPBOARD.md`, supply branch table.
- *Evidence:* hand estimate plus our simulation. How long the winding lasts is unknown: we have no heat capacity for this motor. *Confidence:* medium.
- *Affects:* reset timing. A stock drive has no such watchdog ([WATCHDOG](../../topics/WATCHDOG.md)), but a stock drive has no health wire either.

**7. Nuisance stops: no rate exists for the relay, and its timer leaves one control step of room.**
- *Value:* the longest healthy quiet spell is 0.103 ms, measured in emulation on an x1 at its delivered 15 kHz. The timer may act from 0.17 ms. The room is 0.067 ms, and one control step at 15 kHz is 0.0667 ms. So **one skipped step at the wrong moment can trip a timer at its fast end.** At the 20 kHz that our package sets, a step is 0.05 ms and the room is a little larger.
- *Cheap cure:* wait about 1 ms. At 6.5 rad/s and 0.4 m the hand moves 6.5 × 0.4 × 0.77 ms = 2 mm more.
- *A second timer makes this worse,* because either one can stop the joint. That is the price of finding 8.
- *Healthy work with the relay was never run.* Both result tables say so.
- *Evidence for the relay:* our boards' motion rules stopped one of eight undisturbed machines in this very comparison, and 4 of 28 in a later one. The relay has no such rules. It ran the eighth machine through.
- *Source:* `limits.json` values `health_gap` and `health_lapse`; step times in [FAULTWIRE](../../topics/FAULTWIRE.md); `why` field of the spoiled rows; `topics/WATCHMORE.md:118`.
- *Evidence:* vendor code executed (gap), estimate (timer spread), hand sum. *Confidence:* medium.
- *Affects:* `limits.json` `health_lapse`; [FALSESTOP](../../topics/FALSESTOP.md) should count the relay path.

**8. One stuck part can remove the relay's only stop, and nobody would know.**
- *Value:* in our break-by-break walk of the big board, leaving out the second brake switch made 6 breaks lose the stop and 8 worse. Leaving out the start test made 30 worse. A relay has neither.
- *Source:* `topics/STOPBOARD.md`, table "What each safeguard is worth", lines 342 and 350.
- *Evidence:* our paper model of a different board, so the numbers do not carry over, only the direction. *Confidence:* medium.
- *Affects:* any relay build needs two switches in line and a start test.

**9. Industry pairs the brake with torque off, and tests the brake above the load.**
- *Value:* ABB describes "safe brake control" as a function that must always be tied to the drive's safe torque off. The German accident insurers ask for a brake test with **1.3 times** the load torque, at the latest after 8 hours or a shift. They prefer a guided stop over braking with the holding brake.
- *By hand for our joint:* 1.3 × 17.3 = 22.5 N·m.
- *Source:* [ABB product note, safety functions, 2013](https://library.e.abb.com/public/51332e9839a7ac00c1257c5f0048ff1a/16867FactFilePD24_Functional_safety_EN_RevB_lowres.pdf), section "Safe brake control"; [DGUV sheet FBHM-005, gravity-loaded axes](https://publikationen.dguv.de/widgets/pdf/download/article/4334), PDF p. 3, and table 2 items 2.2 and 2.3 on PDF p. 9.
- *Evidence:* maker's description, and guidance for industrial machines, which our robot is not. *Confidence:* high for the text.
- *Affects:* `topics/STOPBOARD.md:255`.

**10. A blind 45 ms delay repeats a mistake we already found.**
- *Claim:* if the brake does not grip, opening the stop wire drops the arm. Our simulated board did that on 16 of 16 machines. The relay would not: it never tells the drive to let go. **Here the relay is safer.**
- *So:* let the robot computer do the careful handover for ordinary stops, and keep the blind delay for the button and for a silent computer.
- *Source:* `topics/STOPBOARD.md:176`; [HOLDARM](../../topics/HOLDARM.md), handover steps.
- *Evidence:* our simulation for the board, reasoning for the relay. *Confidence:* medium.
- *Affects:* the proposed board; it needs two kinds of stop input, or it inherits the fault.

**11. Waiting for the brake before the reset is right for a frozen drive and wrong for a wild one.**
- *Value, by hand:* full wrong voltage drives the motor to at most 20.7 V ÷ 0.0553 = 375 rad/s, or 25 rad/s at the joint. In 45 ms that is up to 25 × 0.045 × 0.4 = **0.45 m** at the hand. In 3 ms it is up to 30 mm. Both are upper bounds: the brake and the inertia are left out.
- *Against that:* resetting early cost 37 mm at worst in finding 6.
- *So the small board resets early* when pulses stop, and late only in an ordered stop.
- *Evidence:* hand estimate. *Confidence:* medium. *Affects:* `limits.json` `ask_drive` and `brake_to_reset`; `topics/RESETSTOP.md`, which advises waiting when a drive has only gone silent.

**12. People switch off safeguards that get in the way.**
- *Value:* a German study asked about 1,000 safety experts and looked at about 200 machines. The experts put the share of bypassed protective devices at about a third, for a time or for good. Slower work is one of the reasons given.
- *Source:* [report summary, HVBG 2006](https://www.dguv.de/medien/ifa/en/pra/manipulation/report_summary.pdf) and the [project page](https://www.dguv.de/ifa/forschung/projektverzeichnis/bgia_5089-2.jsp).
- *Evidence:* expert opinion about factory machines, not a count of nuisance stops. *Confidence:* low for our case.
- *Affects:* a reason to prefer few rules with few false stops, which speaks **for** the relay.

## The best evidence for the relay

- **Less wrong motion.** Averaged over the same runs, the relay had 8.7 mm less than both boards.
- **It never cuts a branch.** On the stepping robot a frozen joint with a whole-limb cut felled 16 of 36. With only the bad joint cut it was 0 of 36 ([ROBOTSTOP](../../topics/ROBOTSTOP.md), line 138). Our boards cut the branch in nearly every loaded fault stop.
- **It has no program to get wrong.** A board that runs but decides nothing kept 3 of 16 ordered stops from working.
- **It shares the biggest misses with the boards:** drifting orders, and a joint sensor that slipped by a motor turn while off.

These points also hold for the small board.

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| `topics/VIRTUALJOINT.md:12` and `:194` | With a relay 1 of 154 turned bad | True by the rule used. In 28 more the motor never let go |
| `topics/VIRTUALJOINT.md:200` | The relay "cannot do a planned stop" | In the simulation it does close the brake on an ordered stop. What it lacks is the letting go |
| `topics/VIRTUALJOINT.md:200` | Those cases need two broken parts "or are hardly in this list" | Three of the 22 faults end in an ordered stop with a pushing motor: 21 of 154 runs. A planned stop needs nothing broken |
| `topics/VIRTUALJOINT.md:194`, `RECOMMENDATION.md:44`, `STATUS.md:142` | "a plain relay" | An electronic timer with our full brake drive |
| `topics/STOPBOARD.md:255` | Test the brake at 17.3 N·m or more | Guidance for vertical machine axes: 1.3 times the load, 22.5 N·m |

**One fault name promises more than it tests.** In the rows "output stage ignores off" the motor goes off 95.4 ms after the fault with the boards. That is 50 ms until the stop order plus the 45 ms delay, so the stop wire ended it. A stage that ignored everything would not have obeyed. In "strong wrong voltage, output stage ignores off" it goes off within 0.4 ms, with and without boards. So a really deaf stage is hardly in the list of 22. I did not trace why.

## Still unknown

- How often the relay path stops healthy work. Nobody has run it.
- How long the M8325s survives 180 A with a locked shaft. We found no published heat capacity in our files.
- Whether the brake holds against a healthy drive at 60 A. It depends on one brake's spread.
- What a relay build does when the health wire is stuck at "healthy" and the drive then lets go. By logic the arm falls.
- Whether an order check inside the drive is independent enough. It fails together with the drive's program.
- The start sequence of a board that resets a silent drive. Only sketched here.
- Any published test of a robot joint with "relay only" against "relay plus torque off". A few general searches found descriptions and warnings, no numbers. That is not proof that none exist.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**Card 1. Score the stored runs again with "motor off" as a condition.**
- *Why:* our advice "do not start on the boards yet" rests on this table.
- *Method:* add a second column, "brake at 90% **and** motor off at the end". Use the stored rows. No new simulation.
- *Expected by hand:* relay 42 bad of 154, boards 13.
- *Would change our minds:* fewer than 20 for the relay.
- *Load:* light. *Priority:* 1.

**Card 2. Add the small board as a layer.**
- *Why:* it is the option that nobody has compared.
- *Method:* the relay setting plus latch, stop wire at 45 ms, and reset 3 ms after the pulses end. Same 22 faults and seven machines. Add "health wire stuck healthy, then frozen", "brake does not grip, planned stop", and a wild voltage with a dead watchdog.
- *Expected by hand:* 28 runs of finding 1 gain a motor-off time. The four wrong orders stay missed. The dead brake drops the arm after 45 ms, but not with the relay.
- *Would change our minds:* more than 3 newly bad runs against both boards, wrong orders aside.
- *Load:* heavy. *Priority:* 1.

**Card 3. Healthy work with the relay and with the small board.**
- *Why:* false stops decide whether any stop board helps.
- *Method:* the 28 machines and 14 jobs of VIRTUALJOINT, with the timer at 0.17, 0.23 and 1 ms, and with one or two skipped pulses planted.
- *Expected by hand:* no stop without planted skips. One skip trips at 0.17 ms only in the worst phase, two skips more often, neither at 1 ms.
- *Would change our minds:* any stop of healthy work at 1 ms.
- *Load:* heavy. *Priority:* 2.

**Card 4. Order check in the drive.**
- *Method:* refuse an order more than 0.02 rad from where the last one was heading, with a running number as clock. Play wrong, repeated, late and drifting orders with the relay only.
- *Expected by hand:* all jumps from 0.080 rad caught, drift at 0.2 to 1 rad/s missed.
- *Would change our minds:* a stop of healthy work with late messages.
- *Load:* heavy. *Priority:* 2.

**Card 5. Can the drive drag the brake?**
- *Method:* motor and brake on a bench, no arm, no load that can fall, behind a guard. Close the brake, raise the current slowly from 0 to 60 A, stop at the first slip.
- *Expected by hand:* slip at 4 ÷ 0.083 = 48 A for the weakest brake, none up to 60 A for one above 5 N·m.
- *Would change our minds:* no slip at 60 A on several brakes, also warm.
- *Load:* hardware. *Priority:* 2, when a brake exists.

## Sources opened

| Source | What I read |
|---|---|
| `joint/cases/results/layers-moving-selection.json`, `.md` | Every relay row, the matching board rows of the cases above, the totals |
| `joint/cases/results/layers-selection.json`, `.md` | Runs without a motor-off time, totals |
| `joint/cases/results/level1-confirmation.md`, `fastest-confirmation.md`, `believed-confirmation.md`, `backups.md` | Who acted first, distances |
| `joint/cases/layers.py`, `faults.py`, `scoring.py`, `play.py`, `level1.py`, `backups.py`, `more.cpp` | What each fault, layer and score means |
| `joint/outside/boards.py`, `brake.py`, `PARTS.md`; parts of `data.py` | The board, the relay setting, brake and motor numbers |
| `studies/stopspec/walk.py` (rules), `hours.csv` | The board's rules, hours |
| Our topic pages STOPBOARD, VIRTUALJOINT, and parts of BOARDFIRMWARE, WATCHER, ROBOTSTOP, WATCHMORE, HOLDARM, FAULTWIRE, WATCHDOG, FAULTTREE, FALSESTOP, PACKAGE, RESETSTOP, WEAKOUT, PATCHREVIEW | Claims compared above |
| moteus source, `fw/bldc_servo.cc`, `fw/bldc_servo_control.h` (commit `dfd74db`) | In which states the motor is on; which orders are refused |
| mayr B.8981.EN, text copy | p. 15 torque table and notes; part of the DC switching section |
| ABB product note (PDF text) | Sections on safe brake control and stop categories |
| DGUV FBHM-005 (PDF text) | Brake test, interval, test torque, guided stop |
| HVBG 2006 report summary (PDF text) and project page (read through a fetch tool that summarises) | Method, sample, share, reasons |

**Could not open:** SEW page on "safe stop 1" (timed out), Kollmorgen paper on vertical axes (403), Schneider page on safe torque off (403), NTNU chapter on spurious trips (timed out), ODrive guide on brakes (fetch refused). Nothing here rests on them.
