# Start of one joint, from battery on to following orders

**Proposal, not an owner decision.** 2026-12-23, corrected the same day after a [review](start-sequence-REVIEW.md). Reading and hand sums only. Nothing here has been run, built or measured. Joint figures are simulation inputs or estimates.

**The main change: put one new step between "drive wakes" and "drive may push".** In that step the drive is awake, but its stop wire stays open until settings and angle are proven. Today's board program closes that wire as it releases the reset.

**Not ready to code.** Two paths back to a start are still missing: bringing a raised arm down when a brake test is due (requirement 11), and a tested way for a person to accept the angle (requirement 21).

## Purpose

1. A joint opens its brake only after the supply, the drive's settings and the joint angle have been checked in this start, and the brake has passed a push test in the last 8 hours or so.
2. Any doubt ends in one state: brake closed, drive in reset, a sentence on the screen that says what failed.
3. Only a person can begin a start, and nothing retries by itself.
4. Every refusal has a described way back.

**It covers** one joint like the virtual one: moteus x1, 15:1 gear, brake on the motor shaft, 17.3 N·m load. **One joint per start.** The board is built for four, and its 10 s limit does not fit two brake pushes in turn (sum E). **It does not cover** a robot standing on its legs or 24 joints at once. It gives no permission to stand near the joint.

## Words

- **Board:** our stop board. **Computer:** the robot computer. **Drive:** the bought moteus with our patches.
- **Lock:** after a restart the drive refuses motion until it gets a stop order.
- **Stop wire:** the drive may push only while the board holds it low. **Health pulses:** a wire the drive toggles only while it is holding or moving. A stopped drive sends none.
- **Precharge:** filling the drive's capacitors slowly through a resistor. **Drain:** emptying them through the clamp.
- **Clamp:** a switch and a 1 Ω resistor that burn returned braking energy.
- **Fit check:** does the motor angle agree with the joint angle? **Memory check:** is the joint where it was at the last good stop?
- **Record:** that stored angle, with a "clean" mark and the time of the last passed brake push.
- **Net on the brake:** motor torque and the arm's weight added up at the brake.

## States and times

The names in capitals exist in [`decide.h`](../../../../independent/commercial/studies/boardfirmware/fw/decide.h), except **DRAIN** and **PROVE**, which are new. The times mostly do **not** exist there yet: today's program goes to RUN after about 20 ms of good pulses.

| # | State | Brake | Drive | Stop wire | What happens | Expected time | Gives up after |
|---:|---|---|---|---|---|---:|---:|
| 1 | OFF | closed | reset held | open | Cold checks. Wait for a person | person | never |
| 1b | **DRAIN** (new) | closed | reset held | open | Branch switch and precharge off, clamp on for 6 ms | 6 ms | 6 ms, then judged |
| 2 | CHARGE | closed | reset held | open | Precharge, then main switch | 53 ms (one drive), 106 ms (two) | 250 ms |
| 3 | **PROVE** (new) | closed | awake, locked | **open** | Stop, settings, position, fit, memory, stop-wire test | 0.2 to 2 s | 5 s (our choice) |
| 4 | READY | closed | holds its position | closed | Watcher warms up 150 ms. Coil check. Brake push **if due** | 0.3 s, or 4.8 s with the push | 10 s (exists) |
| 5 | OPENING | opens | holds | closed | 200 ms push at 24 V, then 8 V. No motion for 600 ms | 0.8 s | see 14 |
| 6 | RUN, first stroke | open | small slow stroke | closed | Both sensors must travel | 2 s | 4 s (our choice) |
| 7 | RUN | open | follows orders | closed | Program takes over | – | – |
| – | RESET | closed | reset held | open | Every refusal ends here or in OFF | – | until a person starts again |

**From button to orders: about 3.5 to 5 s, or 8 to 10 s when a brake push is due.** This is a hand sum of the rows, not a measurement.

**A drive reset at any time means a whole new start.** The drive has then forgotten its turns, so no earlier check still counts. A shared branch can restart only when all its joints are stopped (`idle` in `stopboard.c`), so the neighbour must be braked first.

## Requirements

"Votes" are the counts of three second reviewers. "Choice" means our design decision without an outside source. "Review" is the review of this page, one reader.

### Supply

**1. Cold checks and drain come first, with the branch switch off.**
- Value: 24 V rail at least 22.6 V; the board answers the computer's question with the right checksum of its limits. Then the clamp is turned on for 6 ms, and the branch must end below 5 V.
- Reason: after a stop the capacitors stay near 37 V. Without a drain **every restart** would wait on "below 5 V" for an unknown time.
- By hand, two drives: 1.0 Ω × 2.4 mF = 2.4 ms. From 37.8 to 5 V takes 2.4 × ln(7.56) = 4.9 ms and burns 1.7 J.
- **The drain also tests the branch switch.** Still near 37 V with about 38 A flowing: the switch is stuck. That costs the clamp 1,429 W × 6 ms = 8.6 J, against a rating of 50 to 72 J.
- It replaces the separate 1 ms clamp test. A branch that stays full with **no** current means a dead clamp. A branch that was already empty shows that the switch is open, but does not test the clamp. So the first start of a day drains once more after precharge, then fills again.
- Drain only while every joint on the branch is in OFF or RESET. Elsewhere the program reads "clamp gate on below 39.3 V" as a stuck clamp and stops the joints.
- **Not in the program yet:** a clamp output. [`signals.csv`](../../../../independent/commercial/studies/stopspec/signals.csv) lists "clamp test out"; [`pins.csv`](../../../../independent/commercial/studies/boardfirmware/pins.csv) has only the readback.
- Source: [STOPBOARD](../../topics/STOPBOARD.md), "Do not judge the cut by the branch voltage" and open point 19; review 5 and 7; [brake-low-supply](../followup/brake-low-supply.md), sum 9 (one review). The 5 V and 6 ms are choices.
- Checked by: bench supply and bare capacitors, no drive, each fault planted.

**2. A person starts it.**
- Value: start button held 100 ms and let go, stop button released, and the computer asks within 10 s.
- Source: [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md), "Who may start the robot again". The times are choices already in the program.
- Checked by: the existing searches and proof, repeated after the new states are added.

**3. Precharge ends by voltage, not by time.**
- Value: main switch closes when at most 2 V is missing between battery side and branch side. Give up at 250 ms. Then switch precharge **off**.
- Tolerance: with 1 % error on each of two readings, up to 2.8 V may really be missing. That is about 65 A of surge, against the lowest switch trip of 117 A (sum A).
- Reason: today it is a fixed time, and the program leaves precharge on during work. A shorted branch would heat the 15 Ω resistor with 95 W.
- **It needs a second voltage reading.** `signals.csv` plans volts before *and* after the switch. The program reads only one (PB0). A fixed 37.8 V instead would refuse a half-empty battery.
- Source: 3 votes each, [switch](../switch/SECOND.md) 3 and [stopboards](../stopboards/SECOND.md) 6. The 2 V is a choice.
- Checked by: bare capacitors of 1.2 and 2.4 mF on a current-limited supply, then a planted short.

### Drive awake but not allowed to push

**4. The drive locks after every start, whatever caused it.**
- Value: all causes, no exception. Today only 2 of 7 reset flags close the lock.
- Reason: a reset by our own board leaves today's lock open.
- Source: 3 votes, [patches](../patches/SECOND.md) 1; [lock-after-reset](../followup/lock-after-reset.md).
- Checked by: emulator, one start per cause. **Repair the emulator's reset flag first**, or the test passes falsely.

**5. The stop wire stays open until settings and angle have passed.**
- Value: open through all of PROVE. It closes on the step into READY.
- Reason: any stop order opens the lock, even with the position unknown. The wire is the second barrier.
- The board must not treat a drive fault as a reason to reset while in PROVE, because requirement 10 causes one on purpose.
- Bonus: the board clears its watcher on entering READY, so it counts the drive's turns *after* the position is set. That removes a known trap, where the later setting looks like a mismatch. Code reading, confirmed by the review.
- Source: 2 votes, patches 2; `stopboard.c`, `sb_wires` and the line "a new start".
- Checked by: board program against a locked drive in the emulator.

**6. The computer sends in this order: stop, settings, position, one test order, stop. Nothing else.**
- Value: no stream of motion orders in PROVE. First question after 40 ms; no answer by 0.5 s is a refusal.
- Tolerance: by hand the pin needs 0.9 to 8 ms and the program 15 to 27 ms, so 35 ms at most.
- Reason: a motion order to a locked drive gives fault 63, and in READY the board answers a fault with another reset.
- Source: patches, "Two traps"; lock-after-reset, sums A and C. 0.5 s is the limit in `bot.py`.
- Checked by: message log of the emulator run.

**7. Read the settings and compare. Do not write them here.**
- Value: every named setting equal within 1 part in 500,000 plus 0.000001.
- **"Not a number" needs its own rule.** moteus uses that value for "switched off", in nine defaults of its motor section alone (`bldc_servo_structs.h`, 530 to 669). So: pass if drive and file are both "not a number", refuse if only one is. For a guard, the file itself may never hold it. Today `same` refuses it always.
- The list holds at least: every `ext_` guard, current, speed and voltage limits, position range, timeout and its mode, control gains.
- No joint has address 1, where a damaged drive falls back to.
- Reason: a save that was cut short can leave a working motor without guards. Writing at each start would hide that damage (our reasoning).
- Source: 3 votes, patches 3; tolerance from [`conf.py`](../../../../independent/commercial/openstack/path/conf.py), `same`; review 12.
- Checked by: change each listed value once; every change must refuse. A healthy drive with its defaults must pass.

**8. Set the position, then make the fit check.**
- Value: the drive picks the nearest whole motor turn. Then refuse if motor and joint differ by more than **65 mrad** (3.7°).
- Tolerance: a healthy joint reaches 42 mrad, if the zero was set midway between readings loaded both ways.
- Reason: the drive's "nearest" command accepts any remainder and reports nothing.
- Who: the computer in PROVE. The board repeats the sum in READY, after its watcher was cleared. They share one joint sensor, so they do not check that sensor.
- Source: 3 votes on the check, 2 on the limit, [angle](../angle/SECOND.md) 1 and 3; moteus `registers.md`, 0x130.
- Checked by: [start-angle](../procedures/start-angle.md), with no motor. That procedure is not yet approved for use.

**9. Then the memory check.**
- Value: refuse if the joint moved more than **100 mrad** (5.7°, 40 mm at the hand) since the record, or if the record is missing or not clean. First value. The way back is requirement 21.
- Tolerance: healthy worst case 84 mrad. The smallest slip of whole turns that passes the fit check reads 306 mrad.
- Reason: one motor turn is 24° at the joint, and the fit check cannot see it.
- The record may only refuse. It never sets the position.
- Source: 3 votes, angle 1, 2 and 4.
- Checked by: same procedure, with a slip of 24° and 48°.

**10. Prove the stop wire while it is open.**
- Value: one order "hold where you are" must give fault 66 and no health pulse. Then a stop clears it.
- Reason: a stop wire shorted to ground looks like "run". Nobody notices until it is needed. The same test finds a drive whose stop-pin setting is missing.
- If the wire has failed, the motor holds against a closed brake, and the board sees pulses it should not see. That is a refusal.
- The board keeps only "some fault" today. It must keep the number, to tell 66 from 63.
- Source: `joint.patch`, `ISR_ExtStop` and `kHealthy`; STOPBOARD start test. Doing it in this state is our idea; the review upheld it by reading.
- Checked by: ground the wire on purpose, drive without motor.

### Brake

**11. When a brake test is due, the drive pushes against the closed brake.**
- **Due** means: more than about 8 hours or a shift since the last passed push, no passed push in the record, a stop with a suspected brake slip, or work on the brake. The computer keeps the time in the record. Otherwise the step is skipped.
- Value: **1.5 N·m net on the brake**, which is 1.3 × 17.3 / 15. Rise 2 s, hold 2 s, fall 0.5 s, one direction.
- Current: 1.5 divided by *this motor's measured* torque per ampere. That is 18 A at 0.083 N·m/A and 20 A at 0.0755. Raise the push until the **measured** current is right, not the ordered one.
- Pose: arm hanging, within 5° (choice). At 5° its weight changes the push by 0.1 N·m, 7 %. With the arm level, pushing up leaves only 0.35 N·m on the brake, so a nearly dead brake would pass.
- **Hole: push due, arm raised.** The joint then cannot start: the closed brake keeps the arm where it is. It needs a named "bring the arm down" order with its own rules. **That order is not written.** Until then the computer must park the arm hanging before the 8 hours are up. A fault or power cut with the arm raised can still strand it.
- A hand release is no way out: none is described for this brake ([stop-button](../followup/stop-button.md), finding 10).
- This differs from the handover at a planned stop. There the arm's weight tests the brake, so a hanging arm tests nothing. Here the drive does the pushing.
- Order: a numeric position plus extra torque, with the 20 ms permission. Never current, voltage or zero-velocity mode.
- Limit: refuse if the motor turns more than 7° or still turns at the end of the hold. **7° is provisional**: mayr's 5° plus play and twist, from one reviewer.
- What a dead brake does: the drive passes 7° at about 0.2 N·m, and the hand moves about 3 mm (sum B).
- Source: 3 votes on the push and on the 8 hours, 2 on "net, hanging", [brakes](../brakes/SECOND.md) 1; patches 6. Its place after the drive wakes had one vote. It is also forced: a drive without power cannot push.
- Checked by: a brake on the bench with a known torque; then open question 4.

**12. Check the brake's two switches.**
- Value: 24 V for 10 ms. Each switch alone gives no current. Both together give about 0.2 to 0.5 A (sum C).
- Reason: one stuck switch hides behind the other. It is done here because the coil gets current only while health pulses arrive, and because the drive is holding.
- Source: STOPBOARD start test. Pulse length and current are our hand sum, not reviewed.
- Checked by: bench supply and coil. The plate must not move.

**13. Clear the clean mark before the brake opens.**
- Value: the mark is cleared, read back, and only then may the brake open. Save a new record after a stop, planned or not, only when the brake is closed and the arm is still.
- Until open question 2 is settled, a stop with an **angle fault** leaves no clean mark.
- Reason: a power cut then leaves no mark, so the next start refuses.
- Source: 3 votes ("still": 2), angle 2. The angle-fault rule had one vote; we take it for now because it can only refuse.
- Checked by: cut the power at 20 moments; no cut may leave an old clean mark.

**14. Open the brake with the drive already holding.**
- Value: hold orders every 2 ms for at least 20 ms before, health pulses present. Then 24 V for 200 ms, then 8 V. No motion for 600 ms.
- Refuse if, at the end of the push, the coil current is under 1.1 A or the rail under 22.6 V. This shows that the push arrived, **not** that the plate moved.
- **The board must enforce this, and today does not.** It pushes for 140 ms (`full`, 280 steps), enters RUN after about 20 ms of good pulses, first judges the coil after 600 ms, and nobody enforces the wait. OPENING must last the full 0.8 s, with `full` at 400 steps.
- Tolerance: mayr allows 140 to 210 ms. 140 leaves a worn brake no margin.
- One brake per board at a time: one coil takes 2.5 A of the converter's 3 A.
- Source: brake-low-supply, sum 9 (one review); STOPBOARD, "Brake drive"; `decide.h`, `S_OPENING`; `stopboard.c`, `sb_default`.
- Checked by: coil and supply on the bench, rail lowered in steps.

**15. A small stroke finds a dragging brake and a dead sensor. It is judged by travel first.**
- Value: **100 mrad** up and down (40 mm at the hand) at 0.1 rad/s. Refuse if any of these is true:

| Reading | Healthy, worst | Drag 1.8 N·m | Frozen joint sensor | Refuse |
|---|---:|---:|---:|---|
| Motor travel, as joint angle | 78 to 82 mrad | 33 to 37 mrad | 78 to 82 mrad | below 50 mrad |
| Joint sensor travel | 39 to 52 mrad | under 37 mrad | 0 | below 25 mrad |
| Half of (torque near the end up − torque near the end down) | 0.54 N·m | about 1.3 N·m | 0.54 N·m | above 0.7 N·m |

- **Why travel.** The drive pulls like a spring. A stuck brake just winds it up, and at the *same angle* up and down it shows only 0.10 N·m of difference: better than a healthy joint. Our first version, 50 mrad with a torque limit alone, would have passed a brake that never opened, and a frozen sensor (sum F).
- **Compare the torques near the two ends of the stroke**, not at the same angle. At mid-stroke no drag can show more than 0.67 N·m.
- Together the two limits leave no gap by hand: torque catches drags of 0.7 to 1.3 N·m, travel catches everything above.
- These limits are first values. Open question 2 must confirm them.
- The hand moves 40 mm, so nobody may be near.
- Source: brake-low-supply, sum 13 (one review); review 3; sum F. Stroke, speed and travel limits are choices.
- Checked by: virtual joint with a planted drag and a frozen sensor, then the bench.

### Handover to orders

**16. The first order is the measured position, as a number.**
- Value: target equals the last reported position. Afterwards each target may differ by no more than the speed limit allows in one cycle, and must lie in the working range.
- Reason: the maker's "stay here" uses an empty position. Our board must not count an order without a readable angle as healthy (3 votes, [orders](../orders/SECOND.md) 3).
- **The number itself is our choice.** The angle count lists the opposite, "first order is stay here", with one vote and undecided.
- Source: `bot.py`, `start` and `command`.
- Checked by: computer program with the simulated drive.

**17. The order number restarts with a stop.**
- Value: a stop clears the stored number, and the next order sets it. After that an order counts as new if its number is 1 to 10 ahead. The computer empties its send queue before the stop.
- Reason: without this rule a restarted joint can stay locked out.
- Source: 3 votes, orders 1 and 2.
- Checked by: four cases, wrap, restart, long stop and retreat.

### Proof and way back

**18. Every refusal says what, where and what next.**
- Value: joint name, the failed check, the reading and its limit, one instruction. The first cause stays on the screen; later ones go to the log.
- Source: choice. The board already keeps only the first reason (`SAY` in `decide.h`).
- Checked by: plant every row of the table below and read the sentence.

**19. The other tests of STOPBOARD keep a place, each where it can work.**

| When | Test | Passes at |
|---|---|---|
| Robot power-up, before any joint starts | Main contactor drops when asked | Current and voltage end. **Not in a joint's start:** it cuts the whole robot and the 24 V rail, and today's `B_DROP` has no way back except a power cycle |
| OFF, every start | 12 V rail in range | No low limit found in STOPBOARD: open. The program refuses only above 14 V |
| OFF, every start | Joint angle pulses arrive at the rate measured at set-up; the chip's output setting reads back as written | Expected rate. Otherwise no start (3 votes and 2 votes) |
| CHARGE, then PROVE, every start | Reset lead | Under 0.99 V while held, then 86 to 93 % of the drive's 3.3 V when released |
| First start of a day, at the beginning of PROVE | Each of the two ways to reset silences the drive alone | No answer on the bus. Requirement 6 runs **after** both, once |
| First start of a day, after precharge | Second drain, to test the clamp | Under 5 V after 6 ms |
| First start of a day | Power watcher's test input; delay chain. Both drop "run" | "Run" drops, reset comes, then the cut |
| READY, every start | Force sensor zero, if one is fitted, only after the angle is proven | Within about 1 N·m (WATCHMORE). The order had one vote |

- Reason: STOPBOARD runs its list before the branch is on. Several lines need a powered or awake drive.
- Tests that drop "run" need a person to press start again. So the first start of a day takes more than one press.
- STOPBOARD says to start and test the robot at least once per working day.
- Source: [STOPBOARD](../../topics/STOPBOARD.md), start test; `decide.h`, `sb_branch`; angle 6; stopboards 7 and 8; review 6, 9 and 13. The split is our proposal.
- Checked by: the break list of STOPBOARD, run again with this order.

**20. The board does not open a brake on the computer's word alone.**
- Reason: today READY asks for an "open" order, a warm watcher and a live angle. A program error that skips every other check would still open the brake.
- Two new steps need an order: PROVE to READY, and READY to OPENING. The board's message list has only start, open, stop and ask, so the first needs a new message.

| The board sees it itself | The computer must report it |
|---|---|
| Fault 66 and no pulse (10) | Settings compared (7) |
| Fit check, in READY (8) | Memory check, or a person's acceptance (9, 21) |
| Coil check (12) | Whether a push is due (11) |
| If a push is due: reported torque reached, joint still (11) | |

- Value: the board refuses each step unless its own column is complete **in this start**. The computer's report must carry a number that the board made up for this start, so an old report does not count.
- **Limit:** the right column is still a promise by one program. The number stops old messages, not a wrong program.
- Source: `decide.h`, `S_READY`; `stopboard.h`, `SB_START` to `SB_ASK`; review 4. Choice.
- Checked by: a computer that leaves out one step per run. Every omission must end with the brake closed.

**21. A person can accept the angle when there is no good record.**
- Needed at the **first start of a new joint**, after every power cut, after an angle fault, and when the memory check refuses. Without it none of these joints could ever start.
- Value, first version: the person reads the mark or scale on the arm and types the angle, before the screen shows the computer's. Refuse if the two differ by more than 100 mrad. The fit check must have passed.
- Tolerance: a slip of whole turns shows as about 306 mrad. So even a reading 200 mrad wrong does not hide it (306 − 100).
- The start button or a key press alone never counts. The reading, the time and the difference go to the log.
- It does not replace a brake push that is due.
- Source: "not a key press alone", 3 votes, angle 4. Typing the reading first had one vote. The rest is a choice.
- Checked by: open question 9, on an unpowered arm.

## What fails, who notices, what the person sees

In every row the brake is closed, or closes, and the drive goes to reset. **No row retries.**

| Check | What failed | Who notices | The person sees |
|---:|---|---|---|
| 1 | Branch switch stuck | Board | "Branch still at … V with … A. Switch stuck. Service needed." |
| 1 | Clamp does not drain | Board | "Branch still at … V. Clamp does not work. Do not unplug." |
| 1 | 24 V rail low | Board | "Brake supply … V, needs 22.6. Charge or check the 24 V converter." |
| 1 | Wrong limits or checksum | Computer | "Stop board holds wrong limits. Do not use." |
| 2 | Button wire broken, or no press | Board | "Waiting for the start button." |
| 3 | Short, or a drive draws too much | Board | "Branch did not fill: … V missing after 0.25 s." |
| 6 | Drive silent, or lost its address | Computer | "Joint … does not answer." |
| 6 | Fault 63, orders sent too early | Computer | "Joint … got a motion order before its start. Program error." |
| 7 | Setting differs or is missing | Computer | "Setting … is …, file says …. Service needed." |
| 8 | Magnet slipped by part of a turn, or wrong zero | Computer and board | "Motor and joint angle differ by …°. Check the magnet." |
| 9 | Magnet slipped by whole turns, or arm moved | Computer | "Joint moved … while off. Read the arm's scale and type it." |
| 9 | No clean record: new joint, power cut, angle fault | Computer | "No good record of this joint. Read the arm's scale and type it." |
| 10 | Stop wire shorted to ground | Board | "Stop wire does not stop the drive." |
| 11 | Push due, arm not hanging | Computer | "Brake test is due and needs the arm hanging. It is at …°." **No way back is written yet** |
| 11 | Brake slips | Computer; board above 50 mrad | "Brake slipped at … N·m. Do not use." |
| 12 | A brake switch is stuck | Board | "Brake switch … stuck." |
| 14 | Opening push missing or weak | Board | "Brake did not get its opening push." |
| 14 | Drive lets go while the brake opens | Health timer, then board | "Drive stopped while the brake opened: fault …" |
| 15 | Motor barely moved, or gear stiff | Computer | "Joint moved only … of 100 mrad at … N·m. Brake may not be open." |
| 15 | Joint sensor frozen | Computer; often the board | "Joint sensor did not move with the motor." |
| 16 | Program's first target is far away | Computer | "First target is …° away. Refused." |
| 20 | A check was skipped | Board | "Check … was not done in this start. Program error." |
| 21 | Typed angle does not fit | Computer | "You read …°, the sensor says …°. Service needed." |
| – | Computer dies during the start | Drive after 20 ms, then board | Screen stops. The joint is braked |
| – | Board dies during the start | Timer chips | "Stop board silent." Brake and reset follow the hardware chain |

## Hand sums

**A. Precharge.** One drive: 15 Ω × 1.2 mF = 18 ms. Down to 2 V missing: 18 × ln(37.8 / 2) = 53 ms. Two drives: 106 ms.
- Surge: 23.6 A per missing volt ([switch, second review 2](../switch/SECOND-2.md), assumed 30 mΩ and 2 µH). 2.8 V × 23.6 = 66 A.
- The voltage can stall. 2 V across 15 Ω is 0.13 A, so a drive that draws over about 4.8 W in reset would stop the start. Its real draw is **unverified**.
- Resistor in a short: 95 W × 0.25 s = 24 J.

**B. A dead brake during the push.** The drive keeps its stiffness: 400 / 15² = 1.78 N·m per rad at the motor (model input).
- 7° is 0.122 rad, reached at 0.22 N·m. The push rises 0.75 N·m per second, so that is after 0.3 s.
- Hand: 0.122 / 15 × 0.4 m = 3.3 mm.
- With no limit at all it would settle at 1.5 / 1.78 = 0.84 rad, 22 mm at the hand. The board's own limit is 50 mrad, 20 mm.
- A healthy brake turning 5° takes 0.16 N·m off the ordered push. Hence "measured, not ordered".

**C. Coil pulse.** Final current 24 / 9.55 = 2.51 A. Time constant 45 to 115 ms (estimate). After 10 ms: 0.50 to 0.21 A. The magnet then has at most (0.50 / 1.62)² = 10 % of its opening pull.

**D. Settings.** One value needs a write and at least one read, 1 ms apart: about 2 to 4 ms. Forty values take about 0.1 to 0.2 s. The full 78 kB list in 48-byte pieces is 1,625 reads, so **at least 1.6 s**.
- If the two reset tests came after it, three wakes would cost 3 × (0.035 + 1.6) = 4.9 s of the 5 s limit. That is why they come first.

**E. READY.** Without a push: 0.02 s wake + 0.15 s warm-up + 0.1 s coil check = 0.3 s. With it: + 4.5 s = 4.8 s.
- A push in both directions would need about 9.3 s, too close to the 10 s limit.
- Two joints in one start: 0.17 + 2 × 4.6 = 9.4 s, and the first opening adds 0.8 s. The second joint runs out of its 10 s. For several joints, count the 10 s from each joint's own turn.

**F. The small stroke.** Seen from the joint, the drive's spring is 1.78 × 15 = 26.7 N·m of motor torque per rad. Integral part 0, damping 0.069 N·m·s/rad at the motor (`joint/outside/data.py`).
- **Stuck brake, 50 mrad:** the torque rises to 26.7 × 0.05 = 1.33 N·m, plus 0.069 × 1.5 rad/s = 0.10 from damping. That is under the smallest expected drag, 1.8 N·m, so the motor never moves. At the same angle, up and down differ only by the damping: half the difference is 0.10 N·m.
- **Frozen sensor, 50 mrad:** it can show at most 50 mrad of disagreement, under the 65 mrad limit.
- **Healthy, 100 mrad:** friction of 0.48 N·m holds the motor back by 0.48 / 26.7 = 18 mrad. If the arm's weight is not fed in advance, 1.7 N·m at the joint adds 4 mrad. Play (up to 30, a guess) and twist (7.2 N·m over half of 1,614 N·m/rad = 9 mrad) leave 39 mrad at the joint sensor.
- **Drag of 1.8 N·m, 100 mrad:** 1.8 / 26.7 = 67 mrad lost. 33 mrad left, or 37 with the damping. Travel falls below 50 mrad at a drag of about 1.34 N·m.
- **Torque at the ends:** +d going up, −d coming down, for a drag d up to 1.34 N·m. Healthy: 0.48 + 0.06 of weight = 0.54 N·m.
- **Fully stuck brake, 100 mrad:** 2.67 N·m, about 32 A. That is under mayr's lower limit of 4 N·m for a cold brake.

## What it costs

| | |
|---|---|
| Electronic parts | None beyond the signal list of the stop board. But three of its signals are missing in the program and have no pin yet: battery-side voltage, clamp output, power watcher test |
| Mechanical | A visible scale or mark between housing and arm. Locked magnet, holder and sensor board (angle 5) |
| Board program | Two new states, precharge by voltage, drain, coil check, longer opening push and its check at the end, 0.8 s of OPENING, fault numbers, the messages and the table of requirement 20. The existing proof and searches must run again |
| Drive program | The lock line in `Boot()`. Useful extra: a readable "locked" bit |
| Computer program | Settings, position, both checks, the push and its clock, the stroke, the acceptance screen. Later the "bring the arm down" order. Today no start program calls the compare step |
| Hours | The plan holds 120 likely (60 to 280) for the board's *whole* program, start test included ([`hours.csv`](../../../../independent/commercial/studies/stopspec/hours.csv)). Nobody has estimated the additions |
| Each start | About 3.5 to 5 s from the button; 8 to 10 s with a push |

**Failure modes it adds**

- **False refusals.** Limits rest on guessed play and stiffness. A start that often refuses gets bypassed.
- **The push itself.** 18 to 20 A against a closed brake is a strong action, and it happens while the brake is unproven.
- **A stranded arm.** Push due and arm raised: no way back until the lowering order exists.
- **A lost record after every power cut.** That is intended, but it costs a walk to the arm.
- **Two more states.** In PROVE the drive is awake. Without its own time limit it would be a new hole.
- **False comfort from the push.** It does not prove a short stopping distance or a sound gear. The gear hangs on the same shaft and may carry up to 0.48 N·m of the push. The brake then sees only 1.02 N·m, less than the 1.15 it must hold. Low confidence: a good brake may turn less than the gear's play, and then the gear carries little. Unmeasured.

## Deliberately left out

- **Automatic retry.** It would hide a fault that comes and goes.
- **Touching a stop to find the angle.** It is a fallback only, and there is no tested contact limit (angle 7).
- **Subtracting the expected twist** from the fit check. It fell in review; the midway zero is simpler.
- **A second sensor or turn counter.** Fell in review.
- **Rules 74 and 75** (current and voltage plausibility). Off for first motor tests. They need a repair before a loaded joint.
- **The brake push on a standing robot.** It needs a supported pose, which this page does not define.
- **Restarting with the branch still on.** Today's program allows it (`keep`). A drain costs 6 ms and tests the switch, so we drop it.

## Two holes that remain in the angle checks

1. **A cancelling pair passes.** The magnet slips +24° and the arm moves −24°. Only the scale on the arm shows it.
2. **A small slip passes**, up to 107 mrad or 43 mm at the hand.

## Open questions, each with its cheapest test

| # | Question | Why it matters | Cheapest test | Expected by hand | Would change our minds | Load, priority |
|---:|---|---|---|---|---|---|
| 0 | Does every stop have a way back to a start? | The first version had four dead ends | On paper: each kind of stop, arm hanging or not, record clean or not, branch full or empty | Only "push due, arm raised" is stuck | Any other dead end | light, 1. **Before coding** |
| 1 | Does the order of this page work with the real programs? | Both known traps sit here | Board program and patched drive in the emulator, reset flag repaired first. Then leave out one check per run | Healthy start reaches RUN; streamed orders give fault 63; every omission stays braked | A healthy start that ends in RESET, or an omission that opens | light to medium, 1 |
| 2 | Does the 100 mrad stroke find a stuck brake and a frozen sensor? | Last check before real orders | Virtual joint, drag of 0, 1.0, 1.8, 2.7 and 7 N·m, frozen sensor, strokes of 50 and 100 mrad | 50 mrad judged at the same angle passes 1.8 N·m; 100 mrad refuses 1.0 and more, and the sensor | It refuses healthy machines, or passes a drag | light, 1 |
| 3 | When may a record be saved after a *fault* stop? | A slip caught while running could be stored as truth | Virtual joint: slip one turn while running, stop, restart | Passes wrongly unless saving needs a stop without angle fault | It is refused anyway | light, 1. **Settle before coding** |
| 4 | How far does a good brake turn at 1.5 N·m, and how much of the push does the gear carry? | Sets the 7° limit; decides whether 1.5 is enough | [Brake torque procedure](../procedures/brake-torque.md) (not yet approved for use), hand screw, no power. Later with and without the gear | 1.9° if it grows evenly to 5° at 4 N·m; gear share 0 to 0.48 N·m | Over 5°, or a gear share over 0.35 N·m | hardware, 1 |
| 5 | How does a raised arm come down when a push is due? | The remaining dead end | Desk study first. One candidate: push *with* the weight, so level needs only 0.35 N·m from the motor | A dead brake would move the hand up to 22 mm (sum B), but letting go of the drive then drops the arm | A safe order that needs no push | light, 1 |
| 6 | 18 or 20 A? | 18 A may be only 1.36 N·m | Measure torque per ampere of this motor | 0.0755 to 0.0865 N·m/A | Outside that range | hardware, 1 |
| 7 | What does a drive draw while held in reset? | Precharge may never finish | Bench supply, bare drive, reset pin low | No figure found | Over 4.8 W: smaller resistor | hardware, 2 |
| 8 | Compare all settings or a short list? | A short list can miss one | Time the full read on a bare drive | At least 1.6 s | Under 3 s: compare all, PROVE limit stays 5 s | hardware, 2 |
| 9 | Can a person read the scale well enough? | Requirement 21 rests on it | Reading trial on an unpowered arm | Under 100 mrad error with 5° lines | Errors over 200 mrad | hardware, 2 |
| 10 | Where does the record live? | It must survive a power cut and not stall the board | Reading: board flash against computer disk | A board flash erase takes up to 24 ms, longer than its alive timer allows, so the computer or a second flash bank | A record that arrives late or half written | light, 2 |
| 11 | Does the 10 ms coil pulse leave the plate still? | Otherwise the check opens the brake | Coil on the bench, listen and measure | No movement, 0.2 to 0.5 A | Any click: shorter pulse | hardware, 2 |
| 12 | How often does a healthy start refuse? | Decides whether people keep using it | Virtual joint with the start added, 100 healthy machines | None at the angle checks | More than 1 in 100 | heavy, 2 |

**No lower battery limit is given here.** I found no reviewed figure for the voltage at which a start should be refused.

## Pages this would change

[STOPBOARD](../../topics/STOPBOARD.md): "Power-up and restart", "Test at every start", limits. [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md): states, pins and proof. [WATCHDOG](../../topics/WATCHDOG.md): the lock. [VIRTUALJOINT](../../topics/VIRTUALJOINT.md): the start is not simulated there today. [COMMISSIONING](../../COMMISSIONING.md): zero set midway, first acceptance of the angle.

## Changed after review

I reopened the board program, its pin list, the drive's settings file and the count pages. All 13 points of the [review](start-sequence-REVIEW.md) hold in substance.

| Review | Settled at | What changed here |
|---:|---|---|
| 1 | brakes 1, stop-button 10 | Brake push only when due, not at every start. The raised arm stays an open hole and is now named (11, question 5) |
| 2 | angle 4 | New requirement 21: a person accepts the angle. Used at the first start too |
| 3 | `data.py`, sums redone | Stroke 100 instead of 50 mrad, judged by travel (15, sum F). **Added beyond the review:** compare torques at the ends of the stroke, or its 0.7 N·m limit can never be reached |
| 4 | `decide.h`, `stopboard.h` | New requirement 20: what the board must see itself |
| 5, 7 | `stopboard.c`, STOPBOARD | New DRAIN step; it is also the test of the branch switch and the clamp |
| 6 | `decide.h`, `B_DROP` | Contactor test moved to robot power-up |
| 8 | `pins.csv`, `signals.csv` | **Partly corrected:** the second voltage is already in the signal list, so it is no new part. The program and its pins lack it. The same is true of the clamp output, which the review did not mention |
| 9 | sum D | Reset tests once a day, before the settings |
| 10 | `stopboard.c`, `b.go` | One joint per start, stated as a limit |
| 11 | hand sum | Listed under false comfort, with low confidence; bench question 4 |
| 12 | `bldc_servo_structs.h`, `conf.py` | Own rule for "not a number" |
| 13 | orders 3, angle, STOPBOARD | 12 V rail and power watcher placed; vote label of 16 corrected; "times exist" corrected; costs completed |

Not reopened: the DGUV and mayr leaflets behind the factor 1.3 and the 8 hours. Those rest on the brake count.
