# Second opinion 3 of 3: does each change help the builder?

*2026-12-23. Reading and hand sums. Nothing was run, built or measured. Project numbers are our simulation or estimates. The other second opinions were not read.*

**Upheld: do not build 24 switches, and stop cutting a whole leg because one joint still moves.** Three small changes follow: a new cut rule, precharge that ends by voltage, and a latch resistor. One stored limit must also rise.

**Not upheld: card A as the first job.** Our design has a fast branch switch. When a drive shorts, that switch opens and the neighbours lose power, whatever the shared voltage does.

**The report missed one thing.** After a good cut, our current reading can be wrong by more than the 0.5 A that tells our simulated board to drop the main contactor. That would switch off the whole robot.

## Terms

- **Branch:** one supply cable with one electronic switch, feeding a few drives.
- **Reset:** holding the drive's processor off, so its transistors let go.
- **Latch:** stay off after a trip until a person restarts.
- **Precharge:** filling the drives' capacitors slowly through a resistor.
- **Offset:** what a sensor reads when the true value is zero.

## Verdicts

| Finding | Change | Verdict | Main evidence |
|---|---|---|---|
| 1 | Normal joint stop: brake and reset, branch stays on. No 24 switches | **Uphold with correction** | `plant.cpp` lets the bad joint go before its cut. The cut must stay for later, not vanish |
| 2 | Rewrite stop rule 4, not on current alone | **Uphold with correction** | `walk.py` 125 already reads the reset lead and the pulses. Only the "still moves" part has to go |
| 2, added here | Do not drop the contactor on a 0.5 A reading | **New, needs checking** | Offset is up to ±0.8 A on the heavy branch |
| 3 | A joint switch must conduct backwards | **Not upheld as an action** | True, but STOPBOARD 232 says it for the switch we have, and no joint switch is planned |
| 4 | Run card A first, it decides whether joint switches pay | **Not upheld** | The branch switch opens in either case. See below |
| 5 | Specify the latch before the driver chip | **Uphold with correction** | One resistor on the present chip. ARCHITECTURE 140 already demands it, STOPBOARD's parts list does not |
| 6 | Peak 41 to 43 A a joint, 82 A a branch | **Uphold with correction** | Fuse and trip stay. The watcher's 85 A limit does not |
| 7 | End precharge by measured voltage | **Uphold with correction** | Needs a time limit and a stronger resistor too |
| 8 | Bench-compare two bought switches | **Not upheld for joints** | No joint switch is needed. As a *branch* board it is a separate question |
| 9, 10 | No relays. Nobody has shown a switch per joint | **Not upheld as a change** | Agrees with what we do. Nothing to alter |
| Table | 647 W becomes 704 W, 0.2 s becomes 0.08 s | **Text only** | Our 1.0 and 0.5 Ω still pass. 0.08 s is still longer than 45 ms |
| Table | A shorted transistor drags on after the cut | **Text only** | FAULTTREE 78. It also removes a reason for the instant cut |

## Details

### 1. Leave the branch on, but keep a later cut

- **The finding holds.** A frozen drive is let go at 3.5 ms and its cut comes at 13 ms. A limp one: 12 and 21 ms. In `cutbranch` the bad joint is skipped, and energy is counted only for drives that are still on. So card B needs no fresh runs.
- **It fixes a real fault.** RECOMMENDATION 72 credits the 2 falls in 76 to cutting one joint's supply, and says a switch per joint is still to be designed. A builder would design something that is not needed.
- **What it breaks if taken literally.** With a weak wrong voltage, an output stage that ignores "off" and a broken reset lead, the motor pushes against its closed brake until the supply goes. [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) 209 shows "never" without the cut.
- **That case can wait.** [WHOLELEG](../../topics/WHOLELEG.md) gives 33 A at worst on the knee, below the motor's 40 A. It also takes three broken parts.
- **How long to wait is open.** WHOLELEG proposes one second, from one leg in one plane. [ROBOTSTOP](../../topics/ROBOTSTOP.md) rule 6 says to close all brakes only after the robot has stopped *and* somebody holds it. A leg cut closes that leg's brakes. A fixed second could also end with the foot still in the air.
- **Correction:** cut at once only on positive evidence of a failed reset or a stuck clamp. Otherwise cut when the robot is still and held.
- **A single joint on its own branch may keep today's rule.** It has no neighbours to lose. The first bench joint does not change.
- **Limit:** if the board's processor freezes, the timer chips still reset every drive and cut the branch. This change does not touch that.

### 2. Rule 4: most of the better test already exists

- `studies/stopspec/walk.py` line 125 cuts for any of these: angle signal missing, clamp stuck, reset lead not low, pulses still arriving, or joint still moving.
- The report calls the reset readback and the pulses "better, untested". They are in the program. **The change is to delete one condition and add the late cut.** `studies/wholeleg/rig.py` line 88 already holds a delayed cut.
- **The readback has a blind spot.** A good reset pulls the lead low. An open lead also reads 0% (STOPBOARD, "Reset lead"). So a low reading after the order does not prove a reset. The board must remember that the lead read 86 to 93% just before.
- **Pulses have one too.** A frozen program has already stopped them, so their absence proves nothing about the reset.
- The late cut covers both. That is why it must stay.

### 2, added: the contactor test is finer than the sensor

- STOPBOARD 177 drops the main contactor if current still flows out of the battery 1 ms after a cut. `joint/outside/boards.py` line 138 uses 0.5 A.
- The branch current comes from the switch chip's IMON pin (`signals.csv`). Its offset is up to ±200 µV (TI SLUSEE5E, table 6.5 and section 8.3.4).
- By hand: 0.2 mV / 0.25 mΩ = **0.8 A** on the heavy branch, 0.2 / 0.3 = 0.67 A on the others.
- **So a good cut could read as a stuck switch, and the whole robot would lose its supply.** The simulation gives the current a 1% gain error and no offset, so it cannot show this.
- **Cheap cure:** measure the zero at each start with the switch open, and set the limit above what is left. Or wait with the contactor until the robot is held.
- The maker states this offset for 6 to 30 mV across the resistor. Near zero, where this test works, no accuracy is printed.
- Confidence: high for the sum. Medium for the effect, because a typical chip is better than its limit.

### 3. Reverse conduction

- STOPBOARD 232 and 233 already put the clamp on the drive side and rely on the switch conducting backwards.
- Keep the finding as a condition for any later joint switch. It changes nothing now.

### 4. Card A answers a question our design does not ask

- The heavy branch switch trips at 140 to 180 A and opens within 1.6 µs. A battery short in one drive passes that at once.
- [SHORT](../../topics/SHORT.md) already says that one shorted motor lead can open the whole branch and that both joints lose power. WHOLELEG's first round saw it: 4 of 12 legs fell.
- So "whether that disturbs other joints is open" is wrong for joints on the same branch. They go down.
- For *other* branches, the fast switch ends the short before their capacitors empty.
- **Card A matters only if the branch switch is dropped and a fuse stands alone.** Then 15.6 V or 8 V decides something.
- **The better test** is the one in [silicon](silicon.md), card 4: the same 12 legs with a trip in each drive's lead. It is heavy, and it can wait, because nobody knows how often drives short.
- The sum itself is right: 37.8 × 14 / 34 = 15.6 V.

### 5. Latch

- The present chip retries unless about 100 kΩ sits across its timer capacitor (SLUSEE5E p. 24). The sheet says the short-circuit trip latches the same way.
- An automatic retry breaks our own rule in STOPBOARD: nothing restarts by itself.
- **Correction:** the text could read as "choose a new chip". It is one resistor in the parts list, plus one program rule: only a person's restart may toggle the chip's input, because toggling clears the latch.
- The chip's 60 V/µs problem stays open. SHORT and ARCHITECTURE already call the switch unproven.

### 6. Peak current

- By hand: two joints at 41 A make 82 A. Two at the 60 A motor limit make 86 A.
- Trip: 140 / 82 = 1.7 times the peak. Fuse: 250 A for 0.1 s / 82 = 3.0 times. Neither changes.
- **What does change:** `joint/outside/boards.py` line 26 sets the watcher's branch limit to 85 A, "1.1 x the 77 A peak". Against 86 A a healthy branch could be stopped. By the same rule it becomes about 95 A, still below the trip.
- It takes both joints at full torque and speed on an empty battery, so it is rare. The report does not list this file.

### 7. Precharge

- Repeated by hand: 15 Ω × 7.2 mF = 108 ms. After 110 ms, 36% or 13.7 V is missing.
- **The arm branch may be short too.** With 1 mF at each of four drives: 60 ms, 6.0 V missing, about 127 A at closing with the report's 30 mΩ and 2 µH. That switch trips at 117 to 150 A. STOPBOARD 233 does not say whether 1 mF is per drive or per branch.
- **No new part is needed for the reading.** The board already measures volts before and after the switch.
- **New failure 1: it never finishes.** On a shorted branch the resistor burns 37.8² / 15 = 95 W. `studies/mincustom/spice.py` allows 0.25 s, or 24 J. A six-drive leg needs 0.33 s, so both the time limit and the resistor must grow, to about 32 J.
- **New failure 2: the voltage stalls.** Each watt the waking drives draw costs about 0.4 V across 15 Ω. Ten watts leave 4 V missing for ever. We have no figure for the real draw in reset.
- **Correction:** close when the gap is small enough for the trip, give up at a time limit, and report it. For a two-joint branch today's 110 ms is right.

### 8. Bought switches

- For joints there is no job, so nothing to buy.
- mjpower-ss trips at 100 A and carries 45 A steadily. A heavy branch can peak at 82 to 86 A, so the room is 1.2 times. An arm branch at 23 A fits better, but four drives with 1 mF each reach its 4 mF limit.
- It could still save the 162 to 202 hours of our branch board. That belongs to the stop-board area, not to this one.

## What I would change first, in order

1. RECOMMENDATION 72 and ROBOTSTOP's title and lines 111 and 128: say "brake and reset only the bad joint, leave its branch on".
2. STOPBOARD rule 4: delete "still moving", add the late cut, fix the contactor limit.
3. STOPBOARD parts list: latch resistor. Limits: precharge by voltage with a time limit, watcher 95 A.

## What I could not check

- How often a drive shorts its supply, or a branch switch trips falsely.
- The drives' supply draw while held in reset.
- Whether a late leg cut is safe on a whole stepping robot. ROBOTSTOP tried late brakes only on standing robots.
- The two makers' pages for the bought switches. I used the report's values.
- No stored run was repeated.
