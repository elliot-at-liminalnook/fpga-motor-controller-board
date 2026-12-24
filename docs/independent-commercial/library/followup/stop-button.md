# The two-step stop button for a stepping robot: a specification

*2026-12-23, corrected after review the same day. Reading and hand sums only. Nothing was simulated, built or measured for this page. Project numbers are our simulation or estimates. This is a proposal, not a safety assessment.*

## The answer

**One press does two things at the same moment.** It asks the balance program for "foot down, stand". It also starts a timer that no program can stop or lengthen.

1. **Step one, 0 to 3.2 s:** the arms stop. The lifted foot goes down the shortest way. The robot stands and balances.
2. **Step two, at 3.2 s, always:** all brakes close. After 45 ms every drive is reset. After 4 ms more the supply is cut.
3. **No sign of life from the balance program for 50 ms:** step two starts at once. The same happens if the program has not confirmed the request after 125 ms.
4. **On a stand or on the bench:** no step one. A key on the stand selects this before the start.
5. **Battery low:** the robot presses its own button while the battery can still carry the stop.
6. **Person trapped:** the button stops the push. It does not free anybody. That needs a support first, then a hand-held brake release box that works with the robot dead.

**The largest open point:** nobody has simulated this button on a healthy stepping robot, neither ours nor today's. Until card A is done, a robot steps only under an overhead support that can catch it.

**The price:** for up to 3.5 s the person must trust the program they wanted to stop. After that the robot is locked and can be tipped by a bump of about 10 N·s.

**The times rest on two guesses:** 0.3 s to turn a step round and 1.08 s to settle. Card B must replace them before anybody fixes the timer.

## Terms

- **Balance program:** the part of the robot computer that keeps the robot upright.
- **Sign of life:** a pulse the balance program sends only after a complete, healthy cycle.
- **Latch:** a small memory circuit. Once set, it stays set until a person resets it.
- **Lock:** all brakes closed, then drives reset, then supply cut.
- **Reset:** holding a drive's processor off, so its motor cannot push.
- **Backstop:** a second, later timer that locks if the main timer has failed.
- **Overexcitation:** the short, strong 24 V push that opens a brake. Afterwards 8 V holds it open.
- **Stop category 0:** power removed at once. **Category 1:** a controlled stop first, then power removed.
- **Stop board:** our planned board that closes a joint's brake and resets its drive. See [STOPBOARD](../../topics/STOPBOARD.md).

## States

| State | What the robot does | Enters when | Leaves when |
|---|---|---|---|
| OFF | Brakes closed, drives in reset, supply off | Power-up, or after LOCKED | Start test passed, stand key read: READY |
| READY | Brakes closed, drives awake | Start button held 100 ms and let go, and the computer asks | Brakes open one by one: RUN. After 10 s without an order: OFF |
| RUN | Works, steps | From READY | Any request: ASKED. Any lock cause: LOCKING |
| ASKED | Arms stop, foot down, stand. Timer runs | Button, lost button link, battery low, computer's own request | Program reports "standing": STANDING. Timer or lost sign of life: LOCKING |
| STANDING | Balances on two feet, still. Timer still runs | From ASKED | Timer or lost sign of life: LOCKING |
| LOCKING | Brakes close, 45 ms, reset, 4 ms, supply cut, contactor opens | Timer, no sign of life, no confirmation, direct stop | About 61 ms later: LOCKED |
| LOCKED | Rigid, no motor power. Alarm sounds | From LOCKING | A person supports the robot, then OFF |
| RELEASE | One brake opened by hand box. Drives stay dead | From LOCKED only, box plugged in | Box button let go: brake closes again |

**Rules**

1. Lock beats request. Request beats every motion order.
2. The button stays in until a person releases it on purpose (finding 6). Releasing it changes nothing. Only a new start through OFF ends a stop.
3. The program may lock earlier than the timer. It can never lock later.
4. In ASKED the program may not start a new step, crouch, sit, walk away or lower a load. Those are for a planned shutdown, not for the button.
5. If the robot is already falling, the timer keeps running. Whether to lock earlier in a fall is **undecided** (card D).
6. One stopped joint does not press this button. It follows the [ROBOTSTOP](../../topics/ROBOTSTOP.md) rule and may stay in balance.
7. In LOCKING the computer reads the LOCK wire and sends no new motion orders. The drives keep their last hold position until reset.

**The lock does not check the brakes. That is a known gap.**

- [STOPBOARD](../../topics/STOPBOARD.md), rule 3, says: at a planned stop, close the brake, lower the drive's torque slowly and watch the joint. That rule is not built yet, even in our simulation.
- *Proposed, undecided until card H:* do this check in STANDING, if time is left. A typical press leaves about 1.2 s (sum 1). The worst press leaves about 0.1 s in the shortest allowed timer.
- **It can only warn.** A bad brake must not delay the timer, or a program could lengthen the stop. So that joint still goes limp at reset.
- **It costs balance.** With the brakes closed the robot cannot catch a bump, so its weak time starts about a second earlier.

## Times

| Name | Nominal | Allowed range | Why |
|---|---:|---:|---|
| Request seen and confirmed | 20 ms | up to 100 ms | News after 100 ms did as well as after 2 ms in ROBOTSTOP |
| Confirmation missing, so lock | 125 ms | 100 to 150 ms | Just past the line above |
| Sign of life, one pulse per control cycle | 4 ms | 2 to 20 ms | 250 orders a second in STEPPING |
| Sign of life missing, so lock | 50 ms | 40 to 60 ms | Sum 3 |
| Foot down and weight centred | up to 1.7 s | – | Sum 1 |
| Settled | up to 2.8 s | – | Sum 1 |
| **Main timer** | **3.2 s** | **2.9 to 3.5 s** | Must end after "settled" |
| Backstop timer on each stop board | 4.2 s | 3.8 to 4.6 s | Must end after the main timer |
| Brake order to reset | 45 ms | 34 to 56 ms | STOPBOARD, all limits |
| Reset to supply cut | 4 ms | 3.2 to 5.3 ms | same |
| Contactor opens | 12 ms | – | same |

**Longest time from press to no power:** 3.5 s + 56 + 5.3 + 12 ms = **3.6 s**. If the main timer has failed: 4.6 s + 73 ms = **4.7 s**.

**One central timer, not one per board.** With parts good to ±10% (our assumption), separate 3.2 s timers would lock the branches up to 0.64 s apart. Half the robot would then balance against the locked half. So one timer drives one lock wire to all boards.

**The backstops have the same weakness: up to 0.8 s apart.** So the first backstop that ends pulls the shared LOCK wire down for every board.
- *Cost:* one more output on each board, and a LOCK wire that any board can pull low.
- *Risk:* one bad board can then lock the whole robot in mid step. We accept that, because the alternative is a robot half locked and half balancing. How often either fells a robot is not simulated.

## Wires

"Safe level" is what a broken wire looks like. Every wire is built so that a break means "stop" or "do not start".

| Wire | From, to | Run level | Broken wire means | Remark |
|---|---|---|---|---|
| S1, S2 stop button | Two normally closed contacts, to the latch | 24 V returns | Pressed | Either one is enough. Disagreeing for over 0.5 s: no new start |
| REQ request | Latch, to robot computer and every stop board | High | Request, but only where the break is | Computer and boards only read it. On the boards it starts the backstop. **Each board reports on the bus that it sees a request** |
| ASK computer's request | Robot computer, to the latch | High | Request | Can set the latch, never clear it |
| ALIVE sign of life | Balance program, to the window timer | Pulses | Lock | Too fast is as bad as too slow |
| ACK confirm | Balance program, to the latch board | Low, goes high after a request | Not confirmed, so lock | High before any request: no start |
| **LOCK** | Latch board, to every stop board. Read by the computer | High, can be pulled low by the latch board or any backstop | That board locks its branch | The one wire that ends the run on all boards |
| K1, K2 stand key | Changeover contact on the stand's plug | One high, one low | Keeps the stored choice. No new start | Read only in OFF |
| B1, B2 start button | Changeover contact | One high, one low | No start | As in [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) |
| LOWBAT | Voltage watcher, to the latch | High | Request | Its own chip, not the balance program |
| Contactor coil | Latch board | Driven | Supply off | Drops last |

- **The program can start the timer through ASK. It has no wire that stops or lengthens it.**
- **The timer starts from the latch, not from the button.** A bouncing contact or a second press then cannot start the time again.
- **The button itself needs three features:** it stays in when pressed, its contacts are forced open directly, and its contact blocks open the circuit if they come off the button (finding 13).
- **The drives keep their own time-out:** 50 ms, then hold position (mode 10, [PACKAGE](../../topics/PACKAGE.md)). They then hold the joints while the brakes close.
- **A radio button** ends in a receiver on the robot that opens S1 and S2. A lost radio link is a press.
- **A broken REQ wire to one board would lock one branch alone after 3.8 to 4.6 s.** So the computer compares the boards' reports with the latch. If one board sees a request that the latch did not send, the computer pulls ASK. The whole robot then stops in order, at most 0.1 + 3.5 = 3.6 s later, before the backstop ends.
- **A broken LOCK wire to one board costs a leg at once.** In ROBOTSTOP a whole leg cut with a foot in the air felled 94 of 173. Route it with care and test it at every start.

## Sign-of-life rule

The balance program sends a pulse only if **all** of these are true in this cycle:

1. It finished the cycle in time.
2. The body sensor and every leg drive gave fresh answers. One silent joint that is already reported does not count.
3. Every number it is about to send is finite and inside its limit. Our own simulated program once sent "not a number" to every drive.
4. It answered the stop board's last question correctly. The question changes each time, so a stuck loop cannot answer it.
5. After a request: the plan really is on its way to standing.

A timer interrupt or a separate "I am alive" task must never make the pulse. It would go on after the balance program had died.

**What it cannot see:** a program that runs, answers and balances badly. Only the main timer ends that.

## Special cases

### A person is trapped

- **Press.** Arms stop at once. The legs may still move for up to about 1.7 s to put the foot down. This is a real conflict: a person between the legs can be pressed harder. The other choice drops 45.5 kg on them.
- **Before the lock, the arms go soft.** From STANDING on, the arm drives carry only the arm's own weight, with no pull towards a planned position. Then the closing brake locks in less squeeze. How much less is unknown (card E).
- **After the lock, do not press start.** No motion order may be used to free anybody.
- **Take the weight first, then open one brake.** Opening a brake can let the limb sink onto the person.
- **The release box** has its own battery and one hold-to-run button per joint. It plugs into the brake wires only. It works only when the supply is cut. Letting go closes the brake.
- **The box must give the opening push, not only the holding voltage:** 24 V at 2.5 A for 140 ms, then 8 V (finding 10, sum 8). It opens one brake at a time.
- **People and tools:** an arm needs one helper for the load and one at the box. The whole robot weighs 446 N, so plan a hoist or two strong people. Locked joints help here: the robot lifts as one piece.
- **Nobody powers the robot before this has been practised with the robot unpowered.**

### On a stand or bench

- The stand carries a plug with the key contact. Plugged in means **direct**: every press goes straight to LOCKING.
- The choice is read in OFF and stored. It cannot change while running.
- **A loose safety line is not a stand.** A robot that steps under a slack line uses the two-step button.
- For a robot that somebody already holds, fit a second, covered control marked "only when held". It locks at once.

### Battery low

| Level | Sign | Action |
|---|---|---|
| 1. Go home | Charge estimate, chosen later | Finish the step plan, go to the stand, planned shutdown |
| 2. Self-press | Under 27.0 V for 0.5 s under load | Same as the button, timer included |
| 3. Pack switches off | 22.5 V, or the pack's own protection | All brakes close at once. A stepping robot probably falls |

- **Lock is the right end here.** A closed spring brake needs no power. A balancing robot falls when the pack switches off.
- A dead cell or a loose plug jumps straight to level 3. No button can help with that.
- **Level 3 is an open conflict with the law's text.** It asks that no moving part falls when power fails (finding 6). We have no answer for a stepping robot except the overhead support.
- 27.0 V is our choice (3.0 V a cell). It needs the real pack's numbers.

## Failure table

One thing breaks. Then the button is pressed.

| What broke | What happens at a press | Noticed | Left over |
|---|---|---|---|
| Balance program dead | Already locked within about 95 ms | At once | Stepping robot: 59% fell in our nearest simulation |
| Program alive, ignores the request | Locks after 125 ms | At the press | Same fall risk |
| Program confirms but walks on | Locks at 3.2 s | At the press | Up to 3.5 s of unwanted motion |
| Program sends pulses too fast | Locks | At once | – |
| One button contact welded | The other contact works | By disagreement | – |
| Contact block comes off the button | Plain block: **nothing**, both contacts stay closed. Self-monitoring block: looks like a press | Plain: daily press test only | Fit self-monitoring blocks |
| Both contacts welded | **Nothing** | Daily press test only | Contacts forced open by the button, contactor switch or a second button |
| Button wire broken | Looks like a press | At once | A needless stop |
| Request wire broken to one board | That board's backstop runs. The computer hears of it and stops the whole robot first | At once, on the bus | If the bus report fails too: one leg locks alone in mid walk |
| Request wire stuck high at the computer | No confirmation, locks after 125 ms | At the press | Daily test finds it |
| Request wire stuck high at one board | Main lock still works. Its backstop would not start | Start test | – |
| Main timer never ends | First backstop pulls the shared LOCK at 3.8 to 4.6 s | Start test | About 1 s more |
| Main timer too short | Locks in mid step | Start test measures the time | Falls |
| Latch stuck at "run" | **Nothing from the latch** | Start test | S2 also starts a slow timer of its own that pulls LOCK |
| Lock wire broken to one board | That branch had already locked | At once | One leg stiff |
| Lock wire stuck high | No central lock. Each board's own backstop still locks its branch | Start test | Branches lock up to 0.8 s apart |
| One stop board pulls LOCK low by mistake | Already locked | At once | Stepping robot may fall. The price of the shared wire |
| One brake does not grip | That joint goes limp at reset. The check in STANDING, if built, warns first | Next start test | Knee or hip roll: expect a fall |
| Supply switch stuck on | Reset still ends the push. Contactor opens | At the cut | – |
| Stand key wrong, "stand" on the floor | Locks at once | Person at start | Falls as today |
| Stand key wrong, "floor" on a stand | Legs move up to 3.5 s in the air | Person at start | Keep clear of the legs |
| Battery cut in mid step | Lock at once, no step one | At once | Probably falls |
| Bump of 10 N·s after the lock | Tips the robot | – | Stay a body height plus an arm away |

**Four rows drove a change:** the request wire goes to each stop board and starts the backstop. The second button contact starts a slow timer without the latch. Each board reports the request it sees. The backstops share the LOCK wire.

## Hand sums

**1. How long is step one?** The plan marks the moments with even weight on both feet (`independent/commercial/studies/stepping/__init__.py`, lines 116 to 126). The first and last weight shifts are longer than the others.

| Part of the walk | Time between two even moments | Longest way to the nearest one |
|---|---:|---:|
| Normal step | 0.911 + 0.959 = 1.870 s | 0.935 s |
| First step | 0.900 + 0.959 + 0.456 = 2.315 s | 1.157 s |
| Last step | 0.456 + 0.959 + 1.200 = 2.615 s | **1.307 s** |

- Leftover sway fades about as fast as a locked robot tips: a factor e in 0.36 s (ROBOTSTOP). To 5%: 3 × 0.36 = 1.08 s. *This is an assumption.*
- The simulated plan turns round at once. A real robot will not, hence an allowance of 0.3 s. *Also an assumption.*
- Weight centred at the latest: 0.1 (news) + 0.3 + 1.307 = **1.7 s**. Settled: + 1.08 = **2.79 s**.
- A normal step gives 2.4 s at the latest. An average press in a normal step gives 1.48 + 0.47 = 1.95 s.
- Margin: 3.2 − 2.79 = 0.41 s nominal, 2.9 − 2.79 = **0.11 s** for the shortest allowed timer.
- *Another way:* a plan with no step longer than 1.87 s would allow a 3.0 s timer again.

**2. Which timers are too short?** The press comes at a random moment. Our simulation strikes in a stretch of 17.72 s: 7 normal steps, the first step, and the last step without its last 0.3 s.

- "Centred" means the way is at most the timer minus 0.4 s. "Settled" means at most the timer minus 1.48 s.
- Example, 2.0 s: way at most 0.52 s, so 1.04 s counts around each of the nine stretches, less 0.3 s: (9 × 1.04 − 0.3) / 17.72 = 51%.

| Timer | Weight centred by then | Settled by then |
|---:|---:|---:|
| 1.0 s | 59% | 0% |
| 1.5 s | 97% | 2% |
| 2.0 s | 100% | 51% |
| 2.5 s | 100% | 95% |
| 2.7 s | 100% | 99% |
| 2.9 s | 100% | 100% |

"Not settled" does not mean "falls". Our first range, from 2.7 s, missed about 1% of presses by its own rule.

**3. Why 50 ms for the sign of life?** An unhelped robot leans e^(0.050 / 0.36) = 1.15 times as far after 50 ms, and 1.06 times after 20 ms. A false alarm, on the other hand, fells about 59%. So a little patience is cheap. Dead program to brake grip: 60 + 32 = 92 ms at worst, say 95.

**4. Does a locked robot stand?** Tipping pulls with 317 N·m per radian. Floor and gears push back with 588 forward (ROBOTSTOP). That is 1.85 times enough on our assumed floor.
- With a floor four times softer it is 249, not enough.
- Split into floor and gears: 1/588 = a + b and 1/249 = 4a + b give a = 0.000772 and b = 0.000929.
- Break-even: (1/317 − b) / a = 2.9 times softer than our assumed floor.
- **Step one fails first.** On a floor 1.4 times softer (14 kN/m under each sole corner) only 16 of 24 robots finished their walk, and 2 of 24 at 10 kN/m ([STEPPING](../../topics/STEPPING.md), "The floor"). So the floor limit is **20 kN/m per corner, better 30**, not 2.9 times softer.

**5. How far can a person walk meanwhile?** 1.6 m/s × 3.6 s = **5.7 m**. ISO 13855 uses 1,600 mm/s for a walking body, as [Pilz](https://www.pilz.com/en-INT/support/law-standards-norms/iso-standards/efficiency-guards/safety-distance) reports; we did not read the standard. The button is no substitute for distance.

**6. Energy for the stop.** The motors take 118 W on average, 290 W at peaks at 12:1. That leaves out electronics, brakes and fans. Open brakes add at most 24 × 6.7 = 161 W, if every brake were size 80.
- Energy: (118 + 161) × 3.2 = 893 J = 0.25 Wh. That is no problem.
- Voltage is. One string of nine P42A cells has 0.144 Ω. Resting at 26.1 V with 290 + 161 = 451 W drawn: V = (26.1 + √(26.1² − 4 × 0.144 × 451)) / 2 = **23.3 V**. That is under the 24.8 V our joints need.
- Eight strings (0.018 Ω) give 25.8 V. Electronics and fans are still missing from this sum.

**7. The timer chip.** CD4541B type, 13-stage setting, single mode. It changes its output after 2^12 = 4,096 counts (finding 8).
- Wanted: 4,096 / 3.2 s = 1,280 Hz. The formula f = 1 / (2.3 R C) gives R C = 0.000340 s.
- 10 nF and 34.0 kΩ: f = 1,279 Hz, T = **3.20 s**. The second resistor is about 2 R = 68 kΩ.
- Spread with onsemi's part: 2% (temperature) + 3% (between parts) + 1% (resistor) + 1% (capacitor) = 7%, so **2.98 to 3.43 s**. That fits 2.9 to 3.5 s.
- With a 5% capacitor it is 11%: 2.85 to 3.56 s. That does not fit. **Specify a 1% capacitor.** As we read the sheet, the 2% also covers a supply that moves by ±20%.

**8. Freeing.** One brake of size 80: opening takes 60.6 W / 24 V = 2.5 A for 140 ms, or 60.6 × 0.14 = 8.5 J. Holding it open takes 6.7 W at 8 V. Ten minutes: 4 kJ, or 1.1 Wh. The limb then presses with 17.3 / 0.4 = 43 N at the hand. Whole robot: 45.5 × 9.81 = 446 N.

**9. How many trials prove anything?** With no fall in n trials, the true share is under p with 95% confidence if (1 − p)^n = 0.05. For 10%: 29 trials. For 5%: 59. For 1%: 299. We use this one-sided rule everywhere on this page.

**10. What do 10 quiet hours prove?** No false alarm in 10 h still allows −ln(0.05) / 10 = 0.3 an hour, or one in about 3 h. To show under one in 100 h takes 300 h.

## Findings

**1. Spot already has this design: a soft stop first, a later hard cut.**
- *Value:* a missed check-in after `timeout` makes the robot settle, sit and cut. After `cut_power_timeout` power goes whatever the robot is doing. If not set, that is `timeout` plus a settling time, "typically 3-4 seconds".
- *Conditions:* four legs. A legged robot that sits, not a biped that stands.
- *Source:* the maker's own [estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto), message EstopEndpoint. Levels also in the maker's [E-Stop page](https://dev.bostondynamics.com/docs/concepts/estop_service).
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* `topics/STOPBOARD.md`, `topics/ROBOTSTOP.md`. It shows the pattern is in use. It does not prove 3.2 s for a biped.

**2. Spot's sign of life is a question and an answer.**
- *Value:* each check-in must return the last question with every bit turned over. A wrong pair does not restart the time.
- *Source:* the maker's E-Stop page, check-in section.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* `topics/BOARDFIRMWARE.md`, which already has a "trick question". Tie it to the balance cycle.

**3. One team could not certify the balancing step of its robot. The power cut they could.**
- *Value:* a robot reached a balanced stand 0.5 to 1.3 s after a lost link, 12 of 12. Its mechanical stop took 0.3 to 1.0 s. Results for real button presses are left to later work.
- *Conditions:* Unitree G1, cell of 3 × 1.5 m, its own ordinary computer alive. The results section does not say whether a foot was in the air, so the 12 trials do not show that a robot in mid step stands.
- *Source:* [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), table III, VI-B, VII, VIII-A, IX.
- *Type:* measured. *Confidence:* medium: one robot, and 0 of 12 still allows 1 − 0.05^(1/12) = 22%.
- *Limits:* this is not proof that no balancing robot can be certified. Agility says its Digit has a [category 1 stop and an onboard safety controller](https://agilityrobotics.com/content/built-for-the-real-world) (vendor claim). Press reports add performance level d, a grade for how rarely a safety function fails (read through a search extract). That page does not claim a certificate, and we found none for the balancing itself.
- *Affects:* `topics/ROBOTSTOP.md`. So the timer, brakes and cut must work without the program.

**4. In mid step the robot must place the foot first.**
- *Value:* the paper calls instant freezing with one foot down "generally infeasible". Our simulation agrees: braking everything felled 34 of 39 with a foot in the air and 11 of 37 with both down.
- *Conditions:* ours also had one frozen joint.
- *Source:* same paper, VIII-A; [ROBOTSTOP](../../topics/ROBOTSTOP.md), table "At the moment of the stop".
- *Type:* published reasoning; our simulation. *Confidence:* medium.
- *Affects:* `topics/STOPBOARD.md`, whose button locks at once.

**5. A timed stop does not check that the stop worked.**
- *Value:* drive makers call this SS1-t: slow down, then torque off after a fixed time. SEW says the function "does not monitor the stopping of the drive".
- *Source:* [SEW manual page](https://download.sew-eurodrive.com/download/html/31986773/en-EN/4305895412355852494475.html), opened.
- *Type:* maker's specification. *Confidence:* high for the text.
- *Affects:* this page. Our sign of life adds part of that missing check.

**6. The law asks for a fast stop, no new danger, a button that stays in, and a stop that survives a power failure.**
- *Value:* an emergency stop acts as quickly as possible "without creating additional risks". It backs up other protection and does not replace it. The button stays engaged until somebody releases it on purpose, and that release must not restart anything (1.2.4.3).
- *When power or network fails (1.2.6):* a stop already ordered must still happen (c), and no moving part or held piece may fall (d).
- *Source:* [EU 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230), Annex III, 1.2.4.3 and 1.2.6.
- *Type:* legal text. *Confidence:* high for the text. Whether it covers a hobby robot is open.
- *Affects:* `ARCHITECTURE.md`. Every wire here therefore stops when broken. Battery level 3 does not meet point (d) for a stepping robot.

**7. A finished relay can do request and delay for a first build. It promises a latest time, not an earliest one.**
- *Value:* Pilz PNOZ s5, 24 V: two contacts open at once, two open late. Delay from 0.04 to 300 s. 3 s is a listed step, 3.2 s is not. Accuracy ±1% ±20 ms: 2.95 to 3.05 s, inside our range.
- *With a broken part:* at most the set time + 15% + 20 ms: 3 × 1.15 + 0.02 = **3.47 s**. But the late contacts may then open early, and the maker gives **no lower limit** (p. 25). The ±15% on p. 30 is a repetition accuracy, so do not subtract it to get a shortest time.
- *Lost supply:* p. 29 lists 75 ms typical and 110 ms at most for a power failure. So a lost supply seems to end the delay. The line does not name the late contacts, so test it. A supply dip of 20 ms lets the relay go.
- *Not found:* whether a second press restarts the time (card F).
- *Source:* [Operating manual 21397-EN-16](https://cdn.logic-control.com/docs/pilz-safety/Manuals/PNOZ_s5_Operat_Man_21397-EN-16.pdf), pp. 11, 16, 25, 29, 30.
- *Type:* maker's specification. *Confidence:* high for the ratings.
- *Affects:* `topics/STOPBOARD.md`. It has no input for a sign of life.

**8. A counter chip suits this long time better. The latch, not the chip, stops a restart.**
- *Value:* the SN74LVC1G123 in our stop board starts its time again at each new edge. TI calls its CD4541B timer circuit "retriggerable" too: a new reset pulse starts it again. So both need the latch in front.
- *Why change then:* seconds from a counter need only a small, accurate capacitor.
- *The count is settled:* onsemi's sheet for the same type prints 2^(n−1) counts clearly. TI's lost its superscripts. With n = 13 that is 4,096. Measure it all the same.
- *Accuracy:* onsemi gives ±2% over temperature and ±3% between parts, below 10 kHz (p. 1). TI gives no such number on the pages we read. So choose onsemi's part.
- *Start-up reset:* onsemi asks for 8.5 to 18 V, TI for over 5 V. Run it from 12 V.
- *Source:* TI SCES586E, p. 1; [TI SCHS085E](https://www.ti.com/lit/ds/symlink/cd4541b.pdf), pp. 1, 2, 5; [onsemi MC14541B](https://www.onsemi.com/download/data-sheet/pdf/mc14541b-d.pdf), p. 1 and the operating text.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* `topics/STOPBOARD.md`, parts U1 to U5: keep them for the short times.

**9. Robot makers free people by opening one brake by hand, after supporting the load.**
- *Value:* ABB: press the stop, hold a button per axis, the brake closes again when let go. It warns to check first that the arm's weight will not press harder. Large robots may need a crane. Yamaha: put a stand under a vertical axis first.
- *Source:* [ABB IRB 460 manual](https://www.manualslib.com/manual/2414367/Abb-Irb-460.html?page=10), 1.2, p. 10; [Yamaha RCX240 manual](https://www.manualslib.com/manual/806383/Yamaha-Rcx240.html?page=28), p. 1-10. OSHA's archived [directive](https://www.osha.gov/enforcement/directives/std-01-12-002), p. A-7, asks that each axis can be moved by hand without drive power.
- *Type:* makers' instructions, old guidance. *Confidence:* high.
- *Affects:* `topics/STOPBOARD.md`, `topics/FAULTTREE.md`. Neither has a release.

**10. Our chosen brake has no described hand release, and opening it by current needs a strong push.**
- *Value:* mayr's sheet describes only release by current. A word search for hand or manual release found nothing. mayr's other brake series, ROBA-stop-M, lists one as an option.
- *The push, size 80:* 24 V, 60.6 W, 140 ms as a guide. Then 8 V, 6.7 W to hold.
- *The maker lists "No overexcitation" and a wrong push time as prohibited uses* (p. 19). Without the push the brake may drag or stay shut ([brake-low-supply](brake-low-supply.md)).
- *Source:* mayr B.8981.EN, searched whole, pp. 15, 18, 19; mayr K.891 catalogue, type key and "Hand Release Installation".
- *Type:* maker's specification. *Confidence:* high for the push, medium for "no hand release": a special version may exist. Ask the maker.
- *Affects:* `topics/PACKAGE.md`. The release box needs a 24 V, 2.5 A source and a timed step down to 8 V.

**11. A maker warns that a low battery can make its humanoid fall.**
- *Value:* UBTech warns that an automatic shutdown at low battery can make the robot fall. It tells users to fix it in a frame before long standby. It reports no actual fall.
- *Source:* [Walker Tienkung user guide](https://docs.ubtrobot.com/walker-tienkung/en/docs/V2.0.4.x/user-guide/3), 2.3.
- *Type:* maker's instructions. *Confidence:* high for the text. One maker, no numbers.
- *Affects:* `topics/PACKAGE.md`, battery section. Two web searches, one for this page and one for its review, gave no humanoid maker who describes an automatic safe stop at low battery. That is weak evidence.

**12. After the lock the robot is easy to tip.**
- *Value:* 10 N·s from at least one side felled 24 of 24 braked robots, but 2 of 24 balancing ones with one bad joint. Counted by single bumps it was 50 of 96 against 2 of 96. 5 N·s felled none.
- *Source:* ROBOTSTOP, table "Harder bumps".
- *Type:* our simulation. *Confidence:* medium.
- *Affects:* the choice of a fixed timer. We still choose it, because the person pressed for a reason and a fault in the program must end. People stay away until a support is attached.

**13. Two closed contacts can fail together: when the contact block comes off the button.**
- *Value:* the block then no longer feels the press, and both contacts stay closed. Causes listed: stripped screws, a block not snapped on, damage in maintenance. A self-monitoring block has an extra contact in series that opens if the block comes off.
- *Source:* [Rockwell 800E self-monitoring contact block sheet](https://docs.rs-online.com/7a41/0900766b8010fdd8.pdf), p. 1 and "Product Operation".
- *Type:* maker's specification. *Confidence:* high for the principle. That it is more likely than two welded contacts is the reviewer's judgment, not a number. Contacts forced open by the button (direct opening) are not described on the part of this sheet we read: **unverified** here.
- *Affects:* this page and the button in `topics/STOPBOARD.md`.

## Acceptance tests

**None of these tests is approved for use yet.** They are a proposal. The planned order is as listed, and a failed test stops the series. **Nobody is within reach in tests 7 to 10. The owner reviews each hardware test first.**

| # | Test | Pass |
|---|---|---|
| 1 | Paper: break every wire four ways (open, ground, supply, neighbour), REQ and LOCK also at each single board | No single break removes both the lock and the backstop. No single break locks one branch alone without the computer hearing of it first. **Exception: LOCK itself** |
| 2 | Bench, no motors: press 100 times, also with bounce and double presses | Lock at 2.9 to 3.5 s after the **first** press, every time |
| 3 | Same, program told to do all it can to delay the lock | No change in the time |
| 4 | Stop the balance program, freeze it, let it loop, let it send "not a number" | Lock within 60 ms |
| 5 | Same computer under heavy load, robot hung from its stand | No false loss of life in 300 h. Ten hours prove little (sum 10) |
| 6 | Lower the supply slowly and suddenly | Request at 27.0 V. No restart when it returns |
| 7 | One joint with a weight, guarded | Brake first, reset 34 to 56 ms later, cut 3.2 to 5.3 ms after that |
| 8 | Robot hung from its stand, key plugged in | Lock at once, no leg motion |
| 9 | Robot on its real floor, held loosely, locked, then loaded sideways through a force gauge | Stands. Sole and floor give at least 20 kN/m at each corner |
| 10 | Stepping under a support that can catch it: 59 presses at random moments, plus 20 in the first and last step | No fall. The 59 show under 5% only |
| 11 | Release drill, robot unpowered, with a dummy arm | Freed without restart. Limb never drops |

**Before each session (proposal, not yet approved):** press the button once and time the lock. Pull the sign of life once. Check that the start is refused with the stand key half in. Release each backstop once and see that it pulls LOCK.

## Contradictions with our pages

| File | It says | This page |
|---|---|---|
| `topics/STOPBOARD.md`, "The two boards" | Button closes brakes and starts the chain at once | Only on a stand |
| `topics/STOPBOARD.md`, "How a stop runs", rule 3 | At a planned stop, look whether the brake holds before letting go | The timer resets after 45 ms without looking. A check before it can only warn |
| `topics/ROBOTSTOP.md`, rule 6 | Close all brakes only once somebody holds the robot | The button locks after 3.2 s in any case. The rule stays for one stopped joint |
| `topics/BOARDFIRMWARE.md` | The question goes to the robot computer | It must be answered by the balance cycle itself |
| `topics/STOPBOARD.md`, limits: `host_quiet` 100 ms, pause | Slow reaction to a silent computer | 50 ms and lock, for a stepping robot |

## What would change our mind

- **Card A shows over 10% falls** for 3.2 s. Then the fault lies in the "stand" program, not in the timer.
- **Card A shows that today's direct lock fells under 10% of healthy robots.** Then the simple button wins.
- **Card B shows every press settled in under 2.5 s.** Then 3.0 s is enough.
- **A real pack drops below 24.8 V during a stop.** Then level 2 must be higher.
- **Sole and real floor give under 20 kN/m per corner.** Then step one already fails, and the robot must not step there.
- **Lost signs of life happen in healthy running** more than once in 100 hours. Then 50 ms is too short, or the computer is unsuitable.

## What remains unknown

- Falls of a healthy stepping robot after any kind of button.
- Falls when branches lock up to 0.8 s apart.
- The squeeze left on a trapped person when the brake closes.
- What the draft ISO 25785-1 asks of a stop button. We could not read it.
- Standing time of a HRP-2 after its published emergency stop. We could read only the [abstract](https://www.jstage.jst.go.jp/article/jrsj1983/26/4/26_4_341/_article/-char/en).

## Experiment cards

**A. Which button fells fewer healthy robots?**
- *Why:* it decides the wiring.
- *Method:* ROBOTSTOP simulation, 80 healthy stepping robots, random moment, a third of the presses placed in the first and last step. Compare lock at once with timers of 1.5, 2, 2.5, 3.2 and 4 s. Then the same with a dead program. Watch 5 s after the lock.
- *By hand:* at once about 45 of 76 (59%), perhaps fewer without a frozen joint. 3.2 s: 1 to 5% (a guess).
- *Changes our minds:* over 10% at 3.2 s, or under 10% at once.
- *Load:* heavy. *Priority:* 1.

**B. How fast does the stand settle?**
- *Why:* 0.3 s and 1.08 s in sum 1 are assumptions.
- *Method:* from the runs of card A, note when the weight centre stays within 10 mm for 0.3 s. List the first and last step apart.
- *By hand:* 1.5 to 2.8 s after the press.
- *Changes our minds:* any robot over 2.9 s, or all under 2.5 s.
- *Load:* light if stored, else heavy. *Priority:* 1.

**C. Is 50 ms right for the sign of life?**
- *Why:* too short fells healthy robots, too long wastes the brakes.
- *Method:* card A's robots with a dead program, lock after 20, 50, 100 and 200 ms.
- *By hand:* lean grows by 1.06, 1.15, 1.32 and 1.74 times, so 20 and 50 ms look alike.
- *Changes our minds:* clearly more falls at 50 than at 20 ms.
- *Load:* heavy. *Priority:* 2.

**D. Lock, or stay powered, once a fall is certain?**
- *Why:* rule 5 is undecided. A closed brake may overload the gear, about 130 N·m by an earlier estimate.
- *Method:* simulated falls; lock at 10° lean against lock at the timer. Compare gear torque and speed at the floor.
- *By hand:* no basis for a number.
- *Changes our minds:* gear torque differs by over 30%.
- *Load:* heavy. *Priority:* 3.

**E. How much squeeze does a closing brake lock in?**
- *Why:* it decides whether "arms go soft" is worth its code.
- *Method:* one joint pressing on a force gauge, no person. Close the brake with the drive stiff, then with the drive soft.
- *By hand:* soft: near the friction of the gear. Stiff: up to the drive's set limit.
- *Changes our minds:* no difference between the two.
- *Load:* hardware. *Priority:* 2.

**F. Does the relay's delay restart, or end early?**
- *Why:* the gaps in finding 7.
- *Method:* PNOZ s5 on a 24 V supply with lamps, nothing else. Press twice within 3 s. Break the supply for 10, 30, 100 and 200 ms.
- *By hand:* restart unknown. A lost supply probably opens the late contacts within 110 ms.
- *Changes our minds:* the time restarts. Then it needs a latch in front.
- *Load:* hardware, no motor. *Priority:* 2.

**G. One leg locks alone, with and without a warning. Branches lock apart.**
- *Why:* it decides whether the bus report and the shared LOCK output are worth their parts.
- *Method:* stepping simulation. One leg locks 4.2 s after its board saw a request. Compare a computer that hears of it with one that does not. Then lock the branches of a standing robot 0, 0.4 and 0.8 s apart.
- *By hand:* unheard about 94 of 173 (54%) if a foot is in the air. Heard: near the 0 of 80 for a robot that is not stepping.
- *Changes our minds:* no difference.
- *Load:* heavy. *Priority:* 2.

**H. Close the brakes early and look.**
- *Why:* the lock does not check the brakes.
- *Method:* standing robot, one brake that does not grip. Compare reset after 45 ms with a slow release that watches the joint. Add a bump during the check.
- *By hand:* the slow release finds the bad brake before the reset.
- *Changes our minds:* the check needs longer than about 1.2 s, or the earlier loss of balance fells more robots than the warning helps.
- *Load:* heavy. *Priority:* 2.

## Sources opened

**Read for this page:** Spot E-Stop page and the maker's estop.proto; arXiv 2608.02809 (text of sections III to IX); EU 2023/1230, Annex III, parts of 1.2 and 1.5; Pilz PNOZ s5 manual EN-16; TI CD4541B sheet; onsemi MC14541B sheet; TI SN74LVC1G123 sheet; mayr B.8981.EN and K.891 (word search); Rockwell 800E contact block sheet; SEW page on SS1-t; ABB IRB 460 p. 10; Yamaha RCX240 p. 1-10; OSHA STD 01-12-002; UBTech Walker guide 2.2 and 2.3; AgiBot X2 shutdown guide; Agility "Built for the real world"; IEEE Spectrum on Digit 5; moteus `configuration.md`, time-out part; J-STAGE abstract on HRP-2.

**Read through a search extract only:** Pilz on ISO 13855; press reports on Digit's performance level.

**Project pages:** [review of this page](stop-button-REVIEW.md), [brake at low supply](brake-low-supply.md), [fall report](../fall/REPORT.md), [falling](../fall/falling.md), [fall review](../fall/REVIEW.md), [standards report](../standards/REPORT.md), [numbers](../standards/numbers.md), [battery](../battery/REPORT.md), [brakes](../brakes/REPORT.md), [stop boards](../stopboards/REPORT.md), ROBOTSTOP, STEPPING, STOPBOARD, BOARDFIRMWARE, PACKAGE; in `independent/commercial/studies/`: `stepping/__init__.py`, `stepping/walk.hpp`, `robotstop/__init__.py`, `robotstop/plant.cpp`.

**Could not read:** Pilz's own download (sent a web page, so we used a distributor's copy); the 2005 HRP-2 paper (empty); ISO 13850, ISO 13855, IEC 60204-1, ISO 25785-1 (paid or closed).

## Changed after review

The [review](stop-button-REVIEW.md) was checked against the code, our pages and the makers' sheets. The two-step idea stays.

| Point | Before | Now | Settled by |
|---|---|---|---|
| Settling time | 2.4 s at most | 2.79 s: first and last step are longer | Step plan code |
| Main timer | 3.0 s (2.7 to 3.3) | 3.2 s (2.9 to 3.5) | Sum 1 |
| Backstop | 4.0 s (3.6 to 4.4), each board alone | 4.2 s (3.8 to 4.6), first one locks all | 0.8 s spread, hand sum |
| Longest time to no power | 3.4 s, 4.5 s with a dead main timer | 3.6 s, 4.7 s | Hand sum |
| Request wire broken to one board | Not listed | Bus report and a new ASK wire stop the whole robot first | Reading of our own design |
| Brakes not checked before reset | Not mentioned | Listed as a contradiction. An early check is proposed, undecided | STOPBOARD rule 3 |
| Floor limit | 2.9 times softer | 20 kN/m per sole corner | STEPPING floor table |
| Release box | 8 V holding only | 24 V, 2.5 A for 140 ms first | mayr pp. 15, 18, 19 |
| Confirmation | "100 ms" in the summary, 125 ms in the table | 125 ms in both | – |
| Button | Two contacts | Also stays in, forced open, self-monitoring blocks | EU 1.2.4.3; Rockwell sheet |
| Finding 1 | Third-party copy, medium | Maker's own file, high | File opened |
| Finding 3 | "Cannot be certified today", 26% | One team's robot, 22%, Digit added | Paper; one-sided rule |
| Finding 5 | Dead link | Working link | Page opened |
| Finding 7 | Shortest time 2.53 s with a fault | No lower limit given | Pilz p. 25 |
| Finding 8 | Old chip is the wrong kind | Both chips can restart. The latch prevents it. Accuracy added | TI p. 5; onsemi p. 1 |
| Finding 11 | "Fells real humanoids" | A maker's warning, no reported fall | UBTech text, as the review reread it |
| Energy | 24.4 V on one string | 23.3 V with the brakes counted | STEPPING "Energy" |
| False alarms | 10 h test | 300 h, hanging | Sum 10 |

**Where we differ from the review**

- **An early brake check cannot save the robot, only warn.** The timer must win, so a joint with a bad brake still goes limp. The check also ends balancing sooner. The review calls it a repair. We keep it as a question (card H).
- **A broken request wire should trigger the normal two-step stop,** not only "foot down". The computer sets the latch itself, and the main timer then ends before the lone backstop.
- **Cards:** the review's card G became part of card A. Its cards H and I are G and H here.
- **Not checked again:** ABB, Yamaha, OSHA and UBTech, which the review had reopened, and the AgiBot, IEEE Spectrum and HRP-2 sources. Heise's page on Digit did not open for us.
