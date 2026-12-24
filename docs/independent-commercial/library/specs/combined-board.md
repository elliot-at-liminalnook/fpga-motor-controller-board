# One combined stop board: specification

**Proposal only. Never simulated or built. No board may be drawn yet.** 2026-12-23, version 2, corrected after [one review](combined-board-REVIEW.md). Reading and hand sums. Joint numbers are simulation or estimates.

**The logic core holds on paper. The board is not yet shown to be the best choice.** It needs 33 parts for one joint and 93 for four. It beats the watching board when a drive falls silent, and loses to it when a program dies, a health wire breaks or somebody presses the button.

## Where this stands

### Settled on paper

- **No single stuck chip leaves the motor on after a button press,** if the drive obeys its reset. Two readers walked it. One wiring rule is needed: 100 kΩ in every wire the processor only reads (C17).
- **Hardware closes the brake and resets the drive together** after silence, a press or a dead program.
- **Every output now has an equation,** also the stop wire and the supply order.
- **STOP1 alone is now remembered,** also while a drive wakes.
- **This page covers one board on one button.** More boards need the guard's [source circuit](small-stop-board.md#who-drives-a-and-b), 3 parts per board beside the computer.

### Open

1. **When has a reset failed?** No rule works yet ([below](#when-has-a-reset-failed)). Until then a drive that ignores its reset is cut only after 45 ms: about 320 to 480 mm.
2. **Is it worth its parts?** The [comparison](#what-the-comparison-must-include) as planned cannot say.
3. **Reset at once, or brake first?** The [robot logic](robot-stop-logic.md) wants the reset 45 ms after the brake. A middle way is proposed, not chosen.
4. **Slow brake and a brake that does not grip.** This board cures neither.
5. **24 V for four joints.** The chosen converter is too small in the cold (C19).
6. **No minus switch chosen, no start lock written,** health and stop wires not cleared for a loaded joint.

### How sure

| Statement | Sure | Why |
|---|---|---|
| Logic core | About 8 in 10 | Two readings, no simulation. Three versions of the guard also looked right to their author |
| Better than the watching board for a first loaded joint, nobody in reach | About 6 in 10 | It wins on rarer faults and loses on likelier ones. No rates exist |
| Right for the robot | Not shown | Every joint of a board drops when its program dies |
| Millimetres | Low | Compact model load, no gear friction |

### What the comparison must include

**The planned [61 runs](../QUEUE.md) play only the guard. They can say "the guard is good enough", but cannot choose between four designs.** Add 86 runs, 147 in all. By [repair 4](../repairs/04-relay-help.md)'s estimate of 23 minutes for 1,232 rows, that is about 3 minutes, plus writing the models.

| Group | Cases | Designs | Runs |
|---|---|---|---:|
| 1. Honest pulses (planned) | 5 wiring faults on 2 machines, no grip on 7 | Guard | 17 |
| 2. Lying pulses (planned) | 22 faults, 2 machines. Computer acts, with the angle check | Guard | 44 |
| **3. The same 44 rows** | Same machines, moments and signs | Board with program | 44 |
| **4. Silent drive** | Frozen while holding; pushing down at 60 A. 2 machines | All four | 16 |
| **5. Health wire breaks, drive healthy** | 2 machines | All four | 8 |
| **6. Button pressed while the arm sinks at 2 rad/s** | 2 machines | All four | 8 |
| **7. Program dies, drive healthy and holding** | 2 machines | All four, and the middle way | 10 |

- **Group 3 serves both boards with a program,** because lying pulses blind the hardware half. If a row ends in a pause, play it for both: they pause differently (C8).
- **In group 7** the relay and the guard have no program. There the robot computer dies.

**Expected by hand:**

| | Relay | Guard | Watching board | Combined |
|---|---|---|---|---|
| Lying pulses, bad of 44 | Not better than the guard | 9 | **7** | **7** |
| Silent, was holding | Falls slowly or holds: unknown | 16 mm | About 14 mm (3 ms) | 16 mm |
| Silent, pushes at 60 A | **Never held:** 92 against 60 N·m | 20 mm | 30 to 35 mm | 20 mm |
| Health wire breaks | Brake closes against a working drive | 16 mm, turn count lost | **About 0, a pause** | 16 mm, turn count lost |
| Press at 2 rad/s | Nothing, unless the button breaks the coil wire | 59 mm | **About 4 mm** | 59 mm |
| Program dies | Orders run out, brake closes | 16 mm | **About 0** | 16 mm on every joint. Middle way: about 0 |

- **The 7:** stored runs with both boards had 13 bad of 154, and 12 more without the health wire. 25 × 44 / 154 = 7. These rows predate the repairs. *Confidence:* low.
- **The 9** is a best case ([prior 7](../guide/prior-7.md), sum E).
- **So lying pulses may not separate guard and boards at all.** Our own hand sums already sit on the guard's side of both lines below.

**Choose by these rules, fixed before the run:**

| Result | Choice |
|---|---|
| Relay leaves the motor on in group 1 or 4 | No relay. It returns only if the guard ends fewer than 3 more bad runs |
| Guard has at most 10 bad of 44, **and** at most 3 more than group 3 | Guard for the first joint |
| Otherwise | A board with a program: next two rows |
| Combined stays within 25 mm in groups 4 to 7, **and** the watching board does not in group 4, or fails a stuck-chip press in Card 1 | Combined |
| Combined passes 25 mm in groups 5 to 7, and the watching board does not in 4 to 7 | Watching board, with the two reset paths as its next change |
| **Both pass 25 mm somewhere** | No winner by count. A person chooses which harm matters more: a pushing silent drive, or a pressed button |

- *The 3:* the older line is "over 10 more bad runs" of 154. 10 × 44 / 154 = 2.9.
- **By hand we expect that last row:** 59 mm for the combined board in group 6, 30 to 35 mm for the watching board in group 4. Say before the run whether group 6 counts, because a pressed button is not a fault.
- **A result within 3 runs of a line:** repeat groups 2 and 3 on all 7 machines.

**It must also:**

- Record apart: motor off, brake closed (fast or slow), stop remembered, hand travel, turn count lost, **neighbours cut**.
- Use one failed-reset rule for all designs, and never a cut after a good reset. With repair 5's rule each loaded reset would end in a cut.
- Run after the repairs named in the [queue](../QUEUE.md), job 3. Guard, button, dead program and middle way must still be modelled.
- **Not claim** false stops per hour, how often a program dies, or stuck chips. Those need logged hours and Card 1. **Card 1 must walk the watching board too,** or "one stuck chip" stays a one-sided argument.

## Words

- **Guard:** the small stop board without a processor. **Watching board:** the one with a processor and no such reset paths.
- **STOP1, STOP2:** wires from the button's two contacts. High means "run".
- **Latch:** a chip that remembers yes or no. "Armed" allows running.
- **Pulses:** the drive's sign that it is well. They do not show its torque.
- **Waking:** latch armed, no pulses yet.
- **RUN, ALL:** the processor's yes for one joint, and for the whole board.
- **ALIVE:** high only while the processor keeps toggling a pin.
- **Plus, minus switch:** one on each side of the brake coil. Opening both closes the brake fast.
- **Stop wire:** the drive pushes only while it is low.
- **Lead ground:** the ground wire in the reset cable.
- **Step:** one count of the joint angle chip, 0.00153 rad.

## Who does what, and who wins

- **Hardware** closes the brake, resets the drive and remembers it after silence, a press or a dead program. It cannot see a wrong push.
- **The program** watches motion, plans stops, runs tests and orders the supply cut. It cannot arm a latch or hold back a reset, **provided C17 is built.**

**"Stop" wins, whichever half says it. "Run" needs both.** Only the program decides a supply cut. A dead program also ends in one, after the reset.

| Disagreement | Result |
|---|---|
| Hardware stops, program says run | Stop, remembered |
| Program would first ask a silent drive for 3 ms | Reset at once |
| Start pressed, program does not agree | No start |

**What is really new** against the watching board: no *single chip* stands between button and reset, and there is no 45 ms wait. Its button already worked without a program.

**Price:** a broken health wire alone drops a resting arm 16 mm. So does a dead program, on every joint of the board. A press while the arm sinks at 2 rad/s costs 59 mm, not about 4 ([guard's sums](small-stop-board.md#why-reset-at-once)).

## The logic

```text
A     = STOP1 and ALL              one gate per board
B     = STOP2 and RUN and ALIVE    one gate per joint
W1    = pulses in the last 0.5 ms; cleared by A
latch : armed by the start pulse, only if B is high
        cleared at once when W1 or B falls WHILE PULSES RUN
        cleared slowly when STOP1 or STOP2 stays low (C5)
        cleared when the logic supply is low
plus switch  = W1 and latch and PLUS  (program, pulsed)
minus switch = B  and latch and MINUS (program)
stop wire low (run) = latch and GO    (program)
supply order = SUPPLY (program) and ALIVE, then the delay of C12
Q1 resets unless latch and A       gate fed by the DRIVE's 3.3 V
Q3 resets unless B                 gate fed by the BOARD's 3.3 V
```

- **Not remembered by hardware:** RUN or ALIVE falling while a drive wakes. W1 is low already, so no edge comes. The drive is off meanwhile, by Q3. C6 covers the rest.
- **Why ALIVE is in the supply order:** a processor frozen with its pins high could otherwise never cut. By then every joint of the board is already in reset, so nobody else loses anything.

## Requirements

R numbers are the guard's; its page has the sums.

| No. | Requirement | Reason |
|---|---|---|
| C1 | A and B each reset the drive without latch or program | Stuck latch; R7, R14 |
| C2 | 0.44 to 0.55 ms of silence trips brake, reset and latch | Healthy gaps reach 0.206 ms; R1 |
| C3 | The program times pulses too and drops RUN. It also checks their rate and the bus answers | Stuck W1. **Health wire and its chip are shared,** so noise can fool both halves |
| C4 | The 10 µs start pulse comes when the start button is let go. RUN rises only after both its contacts read right for 100 ms | Neither a loose wire nor a mad program starts anything alone |
| C5 | **STOP1 or STOP2** low for 18 to 170 ms, through one gate, pulls the supply watcher's test input. That clears all latches | A press, or the computer's switch, before the first pulses |
| C6 | After any stop, also after the processor restarts, RUN stays low until a proper press. No latch may arm before the button is let go | Stuck latch, stuck start timer, stop while waking |
| C7 | ALIVE falls 2.25 to 3.75 ms after the last toggle | [STOPBOARD](../../topics/STOPBOARD.md) limits |
| C8 | A pause closes the brake; the drive **keeps holding, with pulses**. Letting go means a stop | Else the latch trips |
| C9 | STOP1 also passes a switch of the robot computer | A mad board program ignores bus orders |
| C10 | STOP1, STOP2 and start get filter, Zener and Schmitt chip. STOP1 and STOP2 share no cable or source. **One board per button,** or the source circuit | Touching wires; R22 |
| C11 | **Separate 3.3 V regulators for processor and stop logic** | A failed one may pass 5 V. The logic works to 5.5 V, the processor's limit is 4.0 V (ST DS12288 p. 82) |
| C12 | The supply switch waits 3.2 to 22 ms on its own charge | A dead board must not reset and cut together; R25 |
| C13 | Cut the branch only for a short, a failed reset or a dead program | [Next section](#when-has-a-reset-failed) |
| C14 | Minus switch for at least 4 A. **None chosen** | R3. The old part gives 2.9 A at 70 °C (Diodes DMN10H120SE p. 2) |
| C15 | The drive starts locked after every reset. **Patch not written** | It forgot its turn; R30 |
| C16 | Report latch, reset pin, coil current, minus wire voltage, and 24, 12, 5 and both 3.3 V | Stuck minus switch; hidden converter failures; R21 |
| **C17** | **100 kΩ in every wire the processor only reads.** STOP1 and STOP2 are read *after* their Schmitt chips. Pull-downs on RUN, ALL, PLUS, MINUS, GO and SUPPLY, never on PA13, PA15 or PB4 | A wrong program can turn a read pin into an output. See below |
| **C18** | **Two power ground wires, each able to carry all coil current.** 10 Ω in each lead ground | One broken ground wire can blind both resets. See below |
| **C19** | Shift the brake pulses in time and correct them for the rail. **Larger 24 V converter for four joints** | See below |
| **C20** | The program drops MINUS as soon as 24 V falls | Otherwise a dropped contactor may close the brakes slowly, 90 to 108 ms |
| **C21** | Current limit resistor 548 Ω at the plus switch | Without it 7 to 13 A (SLVSCM2D p. 6); guard's sum |

**C17 by hand.** A processor pin still gives at least 3.3 − 1.3 = 2.0 V at 20 mA (DS12288 p. 130). Through 100 Ω that current also makes 2.0 V. The drive's reset needs less than 0.99 V. So Q1 and Q3 pull together and lose. With 100 kΩ: 3.3 V / 100 kΩ × about 106 Ω = 3.5 mV. Also, a powered drive must not feed an unpowered board: pins of type TT_a allow 0 mA of that (p. 127). *Confidence:* high.

**C18 by hand.** Four joints, power ground broken, one joint trips, three brakes stay open. 3 × 6.7 W / (37.8 V × 0.9) = 0.59 A returns through four times 10 Ω in parallel, 2.5 Ω: **1.5 V**. Above 0.98 V a reset is not sure (our simulation). One joint alone recovers, because its own coil current ends. A single broken wire of the pair stays hidden: check it at service. *Confidence:* medium, the 90 % is assumed.

**C19 by hand.** LM5013 gives **3.0 A nominal, 3.5 A maximum;** its peak limit may be 3.7 A (TI SNVSCB3 pp. 6, 7). Three held brakes pulsing together plus one opening: 3 × 0.84 + 2.51 = 5.0 A. Shifted: 0.84 + 2.51 = 3.35 A. Cold: 0.84 + 3.3 = 4.1 A, too much. One joint, cold: 3.3 A, inside the maximum only.

**Pins by hand:** 4 × 12 + 31 = 79, with GO added per joint, before the extra rail reports of C16. The 100-pin processor has 86 (DS12288 p. 16). Not assigned yet.

## When has a reset failed?

**Quick signs, safe to use:** pulses go on, or the reset lead is still high, 4 ms after the reset. Then cut. **A failed driver chip shows neither,** because the reset does silence the drive's processor.

| Rule by motion | Healthy reset, loaded joint | Drive ignores its reset, 60 A |
|---|---|---|
| [Repair 5](../repairs/05-board-false-resets.md): 4 steps within 15 ms | **Cuts wrongly after about 14 ms.** ½ × 56.2 × 0.014² = 3.6 steps, before any brake grips. That page says so itself | Cuts |
| [Robot logic](robot-stop-logic.md): still turning after 45 ms | No cut | About 320 to 480 mm |
| **Candidate:** distance in the first 10 ms, starting speed taken off | 1.8 steps | At least 6.4 steps, if the push beats the closed brake |

- **Until one is proven, use the quick signs and the 45 ms.**
- **The candidate has a trap the review missed: the limit depends on the arm.** Steps shrink with inertia. For a rod-like arm (0.598 kg·m²) the same two numbers are 0.9 and 3.3. The proposed limit of 4 or 5 would never fire there. The *ratio* stays 60 / 17.3 = 3.5, so the limit must be set for each joint.
- **Little room:** the angle is 1 ms old and jumps by whole steps. After 9 ms the model joint shows 1.5 against 5.1 steps, each up to 1 step wrong.
- **If it worked:** cut ordered at 10 ms, done 22 ms later, plus 4 ms from the drive's capacitors: about 226 mm.
- *By hand for 226 mm:* at grip, 32.9 ms: 9.84 rad/s, 0.162 rad. Then 104 rad/s² for 3.1 ms: 10.2 rad/s, 0.193 rad. Stopping 10.2² / 277 = 0.373. 0.566 × 0.4 m.
- *By hand for 320 mm:* cut at 48.2 ms: 11.4 rad/s, 0.325 rad, stopping 0.472. 0.80 × 0.4 m.
- *Confidence:* high that repair 5's rule does not fit this board, low for the millimetres.

## Blocks and parts

Chips, transistors and diodes that do a job. Converters, Zeners, angle chip and supply switch are left out, as before.

| Per joint | Count | Rating and page |
|---|---:|---|
| Health input SN74LVC1G17 | 1 | Falls at 0.89 V or more at 3 V (SCES351Y p. 6) |
| Timer W1, SN74LVC1G123 | 1 | Restarts on one edge direction (SCES586E p. 13) |
| "W1 or B fell" gate, start gate, SN74LVC1G00 | 2 | Inputs to 5.5 V (SCES212AC p. 5) |
| Latch SN74LVC1G74 | 1 | Remembers down to 1.5 V (SCES794G p. 6). A held start pulse holds it armed (p. 10) |
| Gates for B, plus, minus, SN74LVC1G11 | 3 | Inputs to 5.5 V (SCES487J p. 4) |
| Plus switch TPS1H100-Q1 | 1 | 5 to 40 V, 4 A. We pulse at 200 Hz; 2 kHz is its absolute maximum (SLVSCM2D p. 4) |
| Minus switch (C14), driver UCC27517 | 2 | Driver supply limit 20 V (SLUSAY4D p. 5) |
| Freewheel diode ES1D, clamp SMCJ58A | 2 | Clamp 64.4 to 71.2 V (Vishay p. 2) |
| Q1 with two release transistors, Q3 with one, stop wire **two in line** (latch, GO): BSS138 | 7 | 50 V (onsemi p. 2) |
| **Sum** | **20** | |

**Per board, 13:** processor STM32G474VE, three bus chips, ALIVE timer, start timer, three Schmitt inputs, gate for A, **gate for the slow clear,** supply watcher TPS3808G30 (trips at 2.79 V, TI SBVS050N p. 3), supply order, now a gate.

| | Watching board | Guard | **Combined** | With the middle way |
|---|---:|---:|---:|---:|
| One joint | 22 | 29 | 20 + 13 = **33** | up to 35 |
| Four joints | 61 | 110 | 80 + 13 = **93** | up to 98 |

*Confidence:* medium, perhaps 3 off. The [guard's page](small-stop-board.md) said more than 28 would change its mind. That needs a fresh decision.

**The middle way, proposed by the review:** a dead program closes the brakes at once but resets only 45 ms later, by a timer. Silence and the button still reset at once. It removes the 16 mm drop and part of the conflict with the robot logic. *Its price:* if the program dies while a drive pushes wrongly with healthy pulses, that push lasts 45 ms: about 290 mm by the guard's sum. That takes two failures.

## What can be left out

| Left out | Failure it covered | Covered now by |
|---|---|---|
| Guard's second timer | W1 stuck, drive freezes | Program, about 1 ms |
| Guard's push timer, 24 V switch, 8 V diode and converter | Coil overheats | Program pulses the plus switch, stops above 1.45 A |
| Watching board's run latch, permit gate | Stop forgotten, wrong program | Joint latches, gate B |
| Its second delay | Reset and cut together | C12 |
| Its first delay, 45 ms | Program dies while healthy drives hold | **Nobody:** every joint drops 16 mm from rest. Open, see the middle way |

**Keep** Q1 and Q3, both brake switches, and the stop wire for a broken reset lead.

## Supply that lets the board start

Today the logic that must close the main contactor is drawn behind it, so it cannot start.

```text
battery -+- small fuse - 12 V - 5 V -+- 3.3 V logic
         |                           +- 3.3 V processor
         +- contactor - fuse -+- 24 V - brakes
                              +- supply switch - drives
```

- A dropped contactor still closes the brakes, fast only with C20.
- **12 V and 5 V:** two LMR38020, made for 80 V (TI SNVSC40E p. 4). If one passes its input on, the TLV760 regulators take 30 V (TI SNVSAV1A p. 4). The bus chips may die at 12 V (limit 7 V, TCAN1042HGV p. 6). Silence means a stop.
- **Never 5 V straight from the battery:** one fault would put 37.8 V on a 35 V part.
- **If the logic rail rises to 5 V, the joint probably stops:** a gate then wants 0.7 × 5 = 3.5 V (SCES487J p. 4), and RUN gives 3.3 V. That is the safe direction.
- **Gate driver behind 4.7 kΩ and a 15 V Zener:** (42.3 − 15) / 4.7 kΩ = 5.8 mA.
- **24 V:** LM5013, 6 to 100 V, for one joint only (C19).
- **Open:** what feeds the contactor's coil, and whether 100 mA per TLV760 is enough.

## Start sequence

**A proposed order of steps, not approved for use.** Arm hanging or supported, nobody near. Two presses. No position orders before step 7.

| Step | Do | Pass |
|---:|---|---|
| 1 | Logic wakes | Latches clear, brakes closed, rails right |
| 2 | Contactor, precharge, supply on | Reset pins low |
| 3 | ALL low, RUN high. First press | Latches armed only when the button comes out. Reset pins still low: A, Q1 |
| 4 | RUN low, ALL high. Then RUN high with toggling paused, at most 4 ms | Reset pins low both times: B, ALIVE, Q3 |
| 5 | Release one drive | Reset pin at 83 to 95.5 % of its 3.3 V, answer within 100 ms |
| 6 | Stop wire open: check settings and angle | No pulses |
| 7 | Drive pushes against the closed brake | No slip at the [start page's](start-sequence.md) push |
| 8 | Open and close the brake | Minus wire jumps to about 65 V, then zero |
| 9 | Open the stop wire, **RUN held high** | Pulses end, latch clear, reset pin low: by hardware alone |
| 10 | Repeat 5 to 9 per joint. Second press **with ALL low.** Then RUN low on all, ALL high, RUN up one by one. Set positions, open brakes singly, wait 0.6 s | Ready |

- **Steps 3, 4 and 10 raise RUN outside C6.** That is allowed only here, with STOP1 or ALL proven low first, or after a press in this sequence.
- **Once a day, latches armed, no pulses:** press the real button; latches must clear. Then the computer opens STOP1 alone, RUN high. The reset pins must fall at once and the latches clear within 0.2 s. Without this a dead STOP1 stays hidden.
- **Unproven:** a stray edge while a drive wakes would cost another press.

## Single failures that still hurt

The [review](combined-board-REVIEW.md#failure-table) walks every part. These are the bad ones.

| Failure | Motor | Brake | What ends it |
|---|---|---|---|
| **Drive ignores reset** | **On** | Closed, overpowered: 92 against 60 N·m | Program cuts the branch after 45 ms: 320 to 480 mm. Neighbours lose supply |
| **Wrong push, healthy pulses** | **On,** 12 ms | **Open** | Program, about 108 mm |
| **Health wire open and noisy, drive freezes** | **On** | **Open** | Bus answers or angle. Two failures; the first is hidden |
| **Minus switch, its gate or clamp shorted** | Off | **Slow** | Nothing: 128 to 184 mm |
| **Brake does not grip** | Off | **As if open** | Nothing. Found in step 7 |
| **Both power grounds open, four joints** | **Reset not sure** | Closes | Button's third contact |
| Reset lead broken, drive frozen | **On** | Closed | Program cuts the branch: lead reads wrong |
| Latch stuck armed, drive silent | On about 1 ms | **Slow until RUN drops,** about 1 ms | Program drops RUN |
| Gate B stuck high, program wants a stop | On until ALL drops | Closes | Whole board stops |
| Program runs but decides nothing | On | Open | Button, or computer through STOP1 |

**While a drive wakes,** torque without pulses can overpower the brake until the program sees motion.

**Shared by both halves:** ground, health wire and its chip, reset lead, minus switch, clamp, logic supply. The button's third contact, about 0.31 s, is the last way out.

## Tests

**Card 1: does the logic hold?** Light, priority 1. The [guard's check](small-stop-board.md#first-does-the-logic-hold) with this logic: every signal and gate input stuck high, then low, in all four states. **Walk the watching board's logic the same way.**

| Planted | Expected |
|---|---|
| Nothing; press, RUN low, silence | Off, closed fast, remembered |
| A, B or W1 stuck high; press | Same |
| Latch stuck; press | Off, closed. Only the program remembers |
| Program says "run" to everything; press or silence | Off, closed, remembered, also before the first pulses |
| Program frozen | All joints off, brakes ordered closed within 3.75 ms, supply cut at least 3.2 ms later |
| **Every processor pin, read pins too, high, low, floating** | No change to any stop |
| **STOP1 alone opened 0.3 s and closed, while waking** | Stays off |
| **RUN held high through silence** | Hardware alone resets and remembers |
| **Board ground raised 1.5 V** | Reset not sure. One broken wire of two must not cause it |
| **Fall from rest after a good reset; then a 195 rad/s² push. Both inertias** | No cut; then a cut |
| Start wire loose, bouncing or held | No start |
| Pause for 10 s | Brake closed, drive holds, no reset or cut |
| Minus switch shorted | Off, **slow** |

**Would change our minds:** any other motor left on, or brake left open by a press.

**Card 2: which design?** The [comparison above](#what-the-comparison-must-include), 147 runs. Light by run count, not timed. Priority 2, after Card 1 and its repairs.

**Card 3: supply faults.** Hardware, own approval, no motor, priority 3. Bridge each converter. Expected: resets low, coil current gone. An output left at "run" would change our minds.

## Before anyone draws

1. Card 1 passes, for this board and the watching board.
2. The failed-reset rule is written and passes its row in Card 1.
3. Card 2 chooses this board, by rules fixed before the run.
4. Someone accepts 33 parts for one joint, and decides on the middle way together with the [robot logic](robot-stop-logic.md).
5. The program gets repairs [5](../repairs/05-board-false-resets.md), with another motion rule, and [3](../repairs/06-hidden-runaway.md).
6. The lock patch exists, and health and stop wires are cleared for a loaded joint.

## What this version checked

- **Opened again:** DS12288 pp. 127, 130 and the pin notes, LM5013 pp. 6 and 7, SN74LVC1G74 p. 10, SN74LVC1G11 p. 4, TPS1H100-Q1 pp. 4 and 6. The review was right each time.
- **Changed after the review:** all of M1 to M5 and S1 to S11 are written in. M3 stays open, and its proposed limit is corrected for other arms.
- **New here, read by nobody else:** ALIVE in the supply order, the slow-clear gate, the sequence in step 10, and the choice rules.
- *Not reopened:* brake times, joint sums, ES1D, the delay in C12.
