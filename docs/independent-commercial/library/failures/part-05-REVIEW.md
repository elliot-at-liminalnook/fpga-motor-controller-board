# Review of part 5: the joint angle sensor and its mounting

*2026-12-23. Reviews [part-05](part-05.md). Code reading, stored simulation rows and hand sums. Nothing was run, built or measured. We did not reopen its outside sources (findings 2 to 7).*

## Verdict

1. **The fault count and the ranking of the worst harm hold.** 11 of the 97 cases touch this sensor: 6 alone, 5 in pairs. A slip by whole motor turns while off passes every board rule we have.
2. **"Who notices" is wrong for a slip and a freeze while running.** The speed rules act first, not the cross check. They react to a sudden shift of about **7.5 mrad (0.43°)**, not 65 mrad.
3. **So false stops are easier to cause than part 5 says.** A changing stray field of roughly 0.2 to 0.3 mT may be enough, not 1.0 to 2.9 mT.
4. **Part 5's second cure is already in our draft firmware.** The board waits 150 ms and compares both angles with the brake still closed. Only the older simulated board opens the brake first.
5. **Simulate four things, not seven.** See the last section.

## Words

- **Cross check:** motor angle / 15 against the joint angle. Limit 65 mrad, two answers in a row.
- **Speed rules:** the board works out joint speed from its last 5 ms of angles. "Faster than ordered" trips at 1.5 rad/s too much, and only if it leads away from the order. "Too fast" trips at 10 rad/s. Both need two looks, 1 ms apart.
- **Simulated board:** `joint/outside/boards.py`. **Draft firmware:** `studies/boardfirmware/fw/`. They differ at start.

Code paths start at `independent/commercial/`.

## Corrections

**1. Row 4, slip while running: "too fast" notices, never the cross check.**
- Value: the first message was "joint too fast" on 16 of 16 machines, after 3.0 to 3.9 ms. The planted slips were 56 to 381 mrad.
- By hand: over a 5 ms window, 10 rad/s is a jump of 50 mrad and 1.5 rad/s is 7.5 mrad.
- Source: `joint/cases/results/level1-confirmation.json`; `studies/watcher/watcher.c`, `wt_step`.
- Type: our simulation, code reading. Confidence: high.
- **What follows:** finding 5 says we would not see a shift of 1° (17 mrad). A sudden one while running gives 17 / 5 ms = 3.5 rad/s, so it should trip. We would miss it only while off, or if it creeps. No slip below 56 mrad was ever simulated.
- Affects: part 5 row 4 and finding 5.

**2. Row 6, freeze: also a speed rule, and sooner.**
- Value: all 6 noticed freezes say "joint moves faster than ordered", after 3.3 to 4.8 ms. Part 5 worked out 11 ms plus two answers for the cross check.
- Reason: the reading stops while the order moves on, so the speed is wrong at once. This works above 1.5 rad/s. Below that, the cross check waits for 65 mrad.
- **For the frozen variant of A:** in "lower" the order passes 1.5 rad/s after about 69 ms. That beats the 83 ms in part 5.
- Type: our simulation, hand sum. Confidence: high for the message, medium for 69 ms.

**3. Row 2, "brake already open": true for the simulated board only.**
- Value: the simulated host releases the brake at 30 ms and the watcher judges after 150 ms. The draft firmware opens the brake only when the watcher is warm and the angle is alive. A disagreement before that sends the joint to reset with the brake closed.
- Source: `joint/host.py` (`release`), `boards.py`; firmware `decide.h`, state `S_READY`; [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md), line 147.
- Type: code reading. Confidence: high for the order of events. We did not check that every drive answers during that wait.
- **What follows:** the 90 mm pull is a gap in the model. Correct the model before planting more start faults.

**4. Row 3 and "nobody ever notices" leave out the start test.**
- [STOPBOARD](../../topics/STOPBOARD.md) plans a small motion at every start that both angle sensors must see. It should catch a frozen sensor, a reversed one, and two swapped plugs if joints are tested one at a time. The simulated board has no start test.
- It does not catch a wrong but moving angle. That still needs the stored angle from [angle/REPORT](../angle/REPORT.md).
- Type: paper design. Confidence: medium, because the size of the motion is not fixed anywhere we looked.

**5. Finding 1, the branch cut: right result, incomplete reason.**
- Two paths lead to it. **Slip:** the board resets the drive at once, the loaded arm falls until the brake grips, and "still moving 9 ms after reset" cuts the branch. **Dead signal:** the board is blind 45 ms after closing the brake, and that cuts it.
- STOPBOARD says the first path happens at every fault stop of a loaded joint. So it is not special to this sensor.
- The frozen case supports this: 6 resets, 0 cuts, because a frozen reading shows no motion.
- **What follows:** the cure is to brake first and reset later. Only keeping the switch closed would leave the drop in place.
- Its correction of ROBOTSTOP line 142 stands. A false alarm from this sensor can cut a branch.
- Type: code reading, stored rows. Confidence: high.

**6. Lost pulses: the model decides "two in a row" by a tie.**
- The model rejects a reading 3.5 ms old and looks every 0.5 ms. After two lost pulses the age is exactly 3.5 ms at one look. Rounding then decides.
- Evidence: from the 16 "dead" rows we worked out the age at the alarm. It was 3.5 ms on 11 machines and 4.0 ms on 5.
- So two lost pulses would stop about 11 of 16, and three would stop all. Part 5's 4%, 66% and 98% are too high for this model. They fit the draft firmware, which counts 5 steps of 0.5 ms.
- **A missing step:** about 7 lost pulses in a row (5 bad looks) also order a **drive reset** 32 ms later, even if the signal has come back. The drive then forgets its turn count. Part 5 goes straight from "brake" to "cut after 48 ms".
- Type: stored rows, code reading. Confidence: high for the tie, medium for the 7.

**7. Random wrong angles: 31% is the most that can pass, not the expected share.**
- Healthy joints already use up to 42 mrad of the 65 (`joint/outside/PARTS.md`). To pass a whole job, a leftover may then be as small as 23 mrad.
- By hand: 2 × 23 / 419 = 11%, against 2 × 65 / 419 = 31%. Expect **2 to 5 of 16** to pass, not 5.
- Part 5's test "fewer than 2 of 16 changes our minds" is therefore too tight. Use 0 of 16, and repeat with more machines.
- Type: estimate. Confidence: medium.

**8. Swapped plugs mostly fail at start.**
- Each joint then sees the other's angle. Both pass only if the two angles differ by nearly a whole number of 24° steps, again 31% at most.
- Part 5's "if both joints make the same move, nobody notices" holds only after that. A test rig with equal start angles would hide this.

**9. Stray field: the limit depends on how fast it changes.**
- A steady field needs 65 mrad, as part 5 says. A changing one needs only 7.5 mrad in one step. On a 45 mT magnet that is 45 × 0.0075 = **0.34 mT**.
- Motor current swings both ways. Its apparent speed can reach 2A / 5 ms, so A = 3.75 mrad or **0.17 mT** may do. The worst case is near 100 Hz, about 2 rad/s at this joint (20 pole pairs, 15:1).
- One lead with 60 A at 10 mm gives 1.2 mT, or 27 mrad. With the 13.9 A holding current it is 0.28 mT, or 6 mrad.
- Three motor leads side by side cancel most of this. One lead running alone does not.
- **What follows:** part 5's "below 0.5 mT is unimportant" is not safe. Use 0.15 mT for changing fields.
- Type: estimate. Confidence: medium. The rule also needs the error to point away from the order, so not every swing counts.

**10. Hub slip beyond the sensor: "0 of 16 noticed" is probably wrong, but it changes nothing.**
- When the hub lets go, the gear unwinds. At 8 N·m the joint sensor jumps by (17.3 − 8) / 1614 N·m/rad = 5.8 mrad. Machines range from half to one and a half times that stiffness, so soft ones pass 7.5 mrad.
- By hand, about 3 to 5 of 16 level arms would trip the speed rule by accident.
- The brake sits on the motor side of the slip, so the arm falls anyway. Part 5's cure stands: a key, a flat or a pin.
- Type: estimate. Confidence: low for the count, high for the fall.

## Failures part 5 missed

| Failure | Who notices | Why it matters |
|---|---|---|
| **Restart after a slip while running** | Paper rule: nobody restarts by itself, but a person may. Then the turn is set from the slipped sensor, and up to 31% pass | A noticed fault becomes the silent one of row 1. The "clean" mark in [angle/REPORT](../angle/REPORT.md) would refuse it |
| **Sensor counts backwards** (wrong setting or magnet side) | At start only by luck: up to 31% of poses pass. In motion the speed rule, once the order passes 0.75 rad/s, or the cross check after about 32 mrad | The planned start motion should catch it, if it checks direction |
| **The chip's zero point lies inside the travel,** also after a slip | Not testable today: the simulated sensor never jumps from 360° to 0°. The cross check ignores whole joint turns | The robot program could order a full joint turn. The drive's own position-error limit may stop it. Not checked |
| **Gap of about 7 to 45 lost pulses** | Brake, then drive reset | See correction 6 |

## What is worth simulating

**First repair the model:** open the brake only after the angles were compared, as the draft firmware does. Move the 3.5 ms limit off the tie, for example to 3.3 ms. Let the angle jump at 360°.

| Order | Card | Method | Expected by hand | Would change our minds | Load |
|---|---|---|---|---|---|
| 1 | **Wrong angle at start.** Does anything stop a slip, and a restart after one? | Offsets of 0.3 to 3.14 rad before start. Same with a frozen and a backwards sensor. Then a slip in motion, stop and restart. Each with and without the stored angle | Without it 2 to 5 of 16 pass, 24° or more off. With it 0 pass | Any pass with the stored angle | Heavy |
| 2 | **Brake first for a sensor fault.** Can the branch stay on? | Slip, dead, noisy, and all motor sensor faults, under the old and a new rule: brake, reset only once it grips | No cut for joint sensor faults. Motor faults get worse, because a wrong drive pushes up to 32 ms longer | A motor fault that moves the hand over 25 mm further | Heavy |
| 3 | **Lost pulses.** How many may we allow? | Gaps of 1, 2, 3, 5, 7, 10 and 50 pulses, in the model and the draft firmware | 1: nothing. 2 or more: brake, in both once the model is repaired. 7: also drive reset. 50: also branch cut | Model and firmware disagree after the repair | Heavy, few runs |
| 4 | **Changing stray field.** | Error in step with one motor current, 2 to 30 mrad, joint moving at 0.5 to 5 rad/s | Stops begin near 4 to 10 mrad | No stop below 20 mrad | Heavy |

**Do not simulate now:**
- **Hub slip (B):** no board rule can hold the arm. Fix the hub.
- **Several sensors at once (E):** the same rule three times. Check instead that the drawing gives each sensor supply its own limiter. We found none in STOPBOARD either.
- **Error that changes with angle (F) and slow creep (G):** the hand sums are enough. Logging the leftover at each start covers both.

**On the bench, before card 4:** read the field at the chip with a changing motor current, not only with the brake coil on.

## What this review does not show

- No new run was made. Corrections 7 to 10 are hand sums on estimated play and stiffness.
- The draft firmware was read, not run.
- Nothing here says how often any of these failures happens.
