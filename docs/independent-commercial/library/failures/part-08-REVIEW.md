# Second look: how the watching board fails

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Project numbers are our simulation or estimates.*

This page attacks [part-08.md](part-08.md). Read for it: `boards.py`, `faults.py`, `play.py`, `walk.py` (rules), the firmware (`stopboard.c`, `decide.h`, `board_g474.c`), the stored result table, and the pages linked below.

## Verdict

- **The main finding stands.** The processor's own watchdog acts after about 5 ms and lets the drives go before the brakes grip. Neither board model contains it.
- **The worst board failure is missing from its ranking.** After a good supply cut, a small error in the current reading can drop the main contactor. That takes the battery from the whole robot, not from one board. Two other library pages had already found it.
- **The headline is too strong for legs.** A heavy branch has 2 joints in the design, 3 with the split that fell least. Four joints is the arm board.
- **Two of its cards cannot give a valid answer yet.** The short-gap card runs into a known model bug. The swapped-plug card asks about a start test that the model does not have.
- **Four cases are worth simulating, not eight.** See [the short list](#the-short-list).

Words: the *alive timer* is a chip that closes the brakes when the processor stops toggling it. The *main contactor* is the relay between the battery and every branch. A *branch* is one supply cable with its own switch. *Limp* means the drive has let go.

## The eight gaps, checked

| Gap | Verdict | Why |
|---|---|---|
| 1. One board drops all its joints | **Upheld, too large for legs** | 2 or 3 joints, not 4 to 6 |
| 2. Watchdog lets the joints go | **Upheld** | Code and sums agree. Its bite time was already emulated |
| 3. Swapped plugs | **Upheld as a hazard** | The proposed run cannot show whether the start test finds it |
| 4. Contact opens for a moment | **Upheld, card not valid yet** | Known bug in `boards.py`. Gaps from 1 ms were partly tried |
| 5. Too much voltage on the board | **Upheld, do not simulate** | Both endings are already in the 97. It is a circuit question |
| 6. The 45 ms delay is short | **Upheld, wrong trigger** | Today the watchdog hides it. The stop button shows it |
| 7. Board hears nothing | **Upheld** | Holds only if the board hears no orders on another bus |
| 8. Bus chip blocks the bus | **Upheld, do not simulate** | Same effect as "robot computer silent" on a limb |

## Corrections

### 1. How many joints one board drops

- **The design:** heavy branch 2 joints, arm 4, fingers 8 on two logic boards ([STOPBOARD](../../topics/STOPBOARD.md), terms).
- **The best shared wiring for a leg** puts the three hip joints on one branch, knee and ankle on the other ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).
- **So one leg board matches the row "9 of 39 fell", not "23 of 39".** The whole-leg row needs two boards to fail together, or a shared cause such as the bus.
- **It may still be worse than 9 of 39.** There the healthy drives held until their brakes gripped. Here they go limp at once.
- **Confidence:** high for the joint counts, low for the number of falls.

### 2. The watchdog

- **Sums redone.** 41 x 4 = 164 counts at 29.5 to 34 kHz give 4.8 to 5.6 ms. The brakes grip at 2.25 + 24.3 = 26.6 ms to 3.75 + 31.9 = 35.7 ms. The joint is free for 21 to 31 ms, so the hand drops 7 to 15 mm. All agree with part 8.
- **"It has not been tested" is only half right.** [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) lists 5.12 ms from the emulator. What the joint does afterwards was never simulated.
- **One effect was left out.** The branch order is a processor pin too. So the supply is cut at the same moment as the reset. [RESETSTOP](../../topics/RESETSTOP.md) rule 2 forbids that: bare heavy drive, 57.2 V against a 54 V limit.
- **By hand that is harmless here if the planned 1 mF is fitted at the drives.** Winding energy at 60 A: 1.5 x 0.5 x 9.9 µH x 60² = 0.027 J. Voltage: √(37.8² + 2 x 0.027 / 0.001) = 38.5 V. A drive stuck at full voltage carries more current, and we did not work that out.
- **The repair is sound.** 601 x 4 = 2,404 counts give 71 to 81 ms, later than the slowest chain of 65 ms. We found no failure that needs the 5 ms: the program feeds both timers in the same loop, and the alive timer is faster.

### 3. Swapped plugs

- **The start test is not in the model** ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md), last section). A run shows the harm only. The hand sums already give that.
- **By reading, the paper test would find all three swaps, but only if each step is done one joint at a time.** STOPBOARD says so for opening the brakes. It does not say so for the reset and stop-wire checks. That sentence should be added.
- **Expected values that part 8 leaves out,** drive A frozen, its own watchdog working:

| Plugs swapped | What happens at A | By hand, hand of A | Joint B |
|---|---|---:|---|
| Brakes | Braked only by the supply cut | 22 to 32 mm (part 8) | Stops for nothing |
| Health wires | Noticed by silence on the bus after 9.5 to 11 ms, grips at 34 to 43 ms | 18 to 29 mm | Stops for nothing |
| Reset leads | Its brake closes normally | 9 to 16 mm | Is reset, falls 9 to 16 mm |

### 4. Short gaps

- **The model gives a wrong answer for gaps of about 0.2 to 0.7 ms.** `boards.py` marks the brake as closed but does not take the brake order back. If the pulses return before the next processor step, the coil is fed again. The board then ignores a planned stop. This is bug 11 in [boards.md](../code-joint/boards.md). Repair it first.
- **The firmware does not have that bug.** It looks every 0.5 ms and changes state only when it sees the gap itself.
- **The firmware can miss a gap that the timer chip acts on.** It is certain to see one only above 0.23 + 0.5 = 0.73 ms. With a 0.5 ms limit in both places that becomes 1.0 ms.
- **One such gap should not close the brake.** The coil loses about (68 + 8) V / 0.43 H x 0.5 ms = 0.09 A of its 0.84 A.
- **A chattering contact could.** After about three gaps in quick succession the current is near 0.59 A, the upper end of our guess for drop-out. The board calls it "no brake current" only under 0.4 A. The inductance and drop-out current are estimates from [part 4](part-04.md). Confidence: low.
- **Already tried:** a wire that fails for 1 ms to 2 s after a planned stop, 128 runs, woke no drive (BOARDFIRMWARE). A gap in a running joint was not tried there.

### 6. The delay

- **With today's 5 ms watchdog a short delay changes little after a hang,** because the watchdog lets go first.
- **The stop button is the everyday trigger.** It drops the run latch, and the same delay chip decides when the drives are reset. A short delay then drops every joint of the board.
- **The stop button is not among the 97.** `boards.py` can plant it. `faults.py` does not list it.

### 7. The deaf board

- **The code reading is right.** The firmware counts missing answers only while it hears orders. Silence is noticed after 100 ms.
- **Two additions.** Orders heard on another bus do count, for every joint of the board, so then it notices within about 5 to 10 ms. If bus 1 is the deaf one, the once-a-second question also stays unanswered. The robot computer can see that.

### Two rows of its main table

- **"Program runs, decides nothing: 3 of 16 not stopped"** means not within the 0.45 s that were watched. Those three needed 0.454, 0.463 and 0.852 s until the question ([boards review](../code-joint/boards-REVIEW.md), item 9). The harm is the longer travel.
- **"Crystal stops: unknown"** can be narrowed by code reading. The firmware accepts an angle pulse only if its period is 40,000 to 45,000 counts. A clock more than about 6% wrong makes the angle look dead, and the brakes close. A clock that stops altogether is caught by the alive timer. What the chip's clock really does without its crystal is unverified.

## What part 8 missed

### A. A good supply cut drops the main contactor

- **How it starts:** any fault stop of a loaded joint. The board nearly always cuts the branch then.
- **What goes wrong:** 1 ms after the cut, a single reading over 0.5 A means "the switch did not open". The board then drops the main contactor (`decide.h` line 179, `walk.py` rule for the contactor).
- **Why it can be false:** the chosen chip allows ±200 µV of offset (TI SLUSEE5E, TPS4811-Q1, V(OS_SET), maker's specification). At 0.25 mΩ that is 0.0002 / 0.00025 = **0.8 A**.
- **How often:** (0.8 − 0.5) / 1.6 = 19% of boards, if offsets are spread evenly. The even spread is an assumption.
- **What the robot does:** the contactor opens 12 ms later and every joint loses the battery. The nearest robot runs are "everything brakes": **45 of 76 fell** while stepping. One bad joint, cut alone, felled 2 of 76.
- **Why no simulation shows it:** the model gives the current reading a scale error only. At zero current that is zero.
- **Known before:** [boards.md](../code-joint/boards.md) bug 5 and [boardfirmware.md](../code-studies/boardfirmware.md) bug 5. Part 8 does not rank it.
- **Our score:** harm 5, likelihood 3, product 15, level with its rank 1.
- **Confidence:** high for the rule and the offset, medium for the effect.

### B. The 24 V brake rail sags

- **How it starts:** a weak battery or an overloaded converter. One opening and three held brakes already take about 3.3 A against 3.0 A nominal ([stop board report](../stopboards/REPORT.md), finding 10).
- **Who notices:** nobody directly. The firmware checks the rail only for "too high" (over 28 V). The model always reads 24.0 V, even in "battery sags".
- **What happens:** brakes of one board may close while their current still looks healthy. [Part 4](part-04.md) ranks this for one brake. On this board it is a shared cause.
- **Confidence:** high for the missing check, low for how likely it is.

### C. The program runs too slowly

- **What the code does:** it counts late steps (`sb_late`), but only a person with a debugger sees that number.
- **Effect:** most waiting times are counted in steps. Late steps stretch them, including the 45 ms hold. The alive timer acts only when a step takes over 2.25 ms.
- **Size today:** longest step found 0.323 ms of 0.5 ms, so there is room. Report the count to the robot computer.
- **Confidence:** high for the code, low for the likelihood.

## Change now, no simulation needed

1. **Contactor rule:** about 3 A instead of 0.5 A, lasting 1 ms, with the zero reading stored before each start.
2. **Processor watchdog:** 600 counts instead of 40 in the register.
3. **Start test:** add "one joint at a time, all others quiet" to the reset, stop-wire and brake checks. Add the measured delay, refused under 34 ms.
4. **24 V rail:** add a "too low" limit.
5. **Angle and signal wires:** a series resistor and clamp, drawn and checked as a circuit. This replaces the simulation of gap 5.

## The short list

None of these was run. The proposed order is ours.

| # | Case | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| 1 | **Program hang with the real watchdog** | `processor_frozen`, then all pins released after 4.8 to 5.6 ms. Again after 71 to 81 ms. Record the branch voltage | 7 to 15 mm from rest, then about 1 mm. Under 40 V | Under 3 mm with the short one, or over 54 V | light, 1 |
| 2 | **Stop button, with a healthy and a short delay** | Plant `button` on the three-joint branch. Delay 45, 30, 15, 0 ms | Brake grips at 28 ms: 0, 0, 3, 12 mm on every joint | Any drop at 45 ms, or none at 0 ms | light, 1 |
| 3 | **Several joints limp at once** | Stepping robot: 1, 2 and 3 joints of one leg go limp together, brakes grip after 24 to 32 ms | About 9 of 39 fall with three, foot in the air | No more falls with three than with one | heavy, 1 |
| 4 | **Short gaps in a running joint** | Repair bug 11 first. Gaps of 0.2, 0.3, 0.5, 0.7, 1 and 2 ms, then ten gaps of 0.7 ms, 5 ms apart. Timer at 0.23 and 0.5 ms. Use the firmware as the board | Single gaps under the timer limit pass. Those over 1 ms stop the joint | A joint that ignores a planned stop, or a brake that shuts unseen | light, 2 |

**Next, if time allows:** a really deaf board, with orders and answers both dropped. Expected stop at about 100 ms. The model must be changed first, because `bus_deaf` hides answers only.

**After the contactor rule is changed:** plant offsets of −0.8, 0 and +0.8 A in a cut. The old rule should drop the contactor at +0.8 A, the new one never. This is a test of the repair, not an open question.

**Not worth simulating:** gap 3 until the start test is modelled, gap 5 (a circuit question) and gap 8 (0.2 failures in 10⁹ hours by the maker's estimate, and its effect is already covered).

## What this does not show

- **No likelihood here is measured.** The scores are judgment, as in part 8.
- **The circuit is not drawn.** Pull-downs, the delay parts and the 1 mF are assumed from our pages.
- **Not checked again:** part 8's outside sources (FAA, TI SLLA502A, NASA, the connector study) and its page numbers for ST's manuals.
- **Hand sums ignore** gear friction, play and the brake's gradual grip.
