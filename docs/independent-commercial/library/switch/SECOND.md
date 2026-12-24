# Switch area: the count after three second reviews

*2026-12-23. Reading and hand sums. Nothing built or measured. Project numbers are simulation or estimates. Overrides [REPORT](REPORT.md).*

**No switch per joint for now. Keep the supply cut, but make it late.** Two votes of three keep a change; "uphold with correction" counts. Reviews: [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md).

## Changes that stand

| Final wording | Votes | Evidence | File |
|---|---|---|---|
| **1.** Do not design joint switches because of our fall counts. Braking and resetting only the bad joint, branch left on, gives the same result | 3 | `robotstop/plant.cpp` 21–22: joint off at 3.5 or 12 ms, cut at 13 or 21 ms | RECOMMENDATION 72; ROBOTSTOP 111, 128 |
| **2.** Stop rule 4: brake, reset, keep the branch on while the robot steadies, **then cut after every reset**. Neither current alone nor motion at 9 ms may order the cut | 3; motion part 2 | WHOLELEG 71: one triple fault pushes until the cut, unrecognised. Sensor offset 200 µV / 0.25 mΩ = 0.8 A; holding draws 0.21 A | STOPBOARD 177 |
| **3.** End precharge when the measured gap is small enough. Add a time limit. Size the resistor for the number of drives. 110 ms suits two heavy drives | 3 | 15 Ω × 7.2 mF = 108 ms: 64% at 110 ms. A shorted branch heats the resistor with 95 W | STOPBOARD 302; RECOMMENDATION 73 |
| **4.** List the latch (stay off after a trip): about 100 kΩ across the present chip's timer capacitor | 3 | TI SLUSEE5E 8.3.3.2, reopened | STOPBOARD 322 |
| **5.** Peak: 41–43 A per heavy joint, 82 A per pair, not 77 A. Fuse and trip stay | 3 | 140 / 82 = 1.7 | SHORT 113; STOPBOARD 228 |
| **6.** Any *later* joint switch must conduct backwards, to reach the clamp | 2 | STOPBOARD 232 covers today's switch | none |
| **7.** No relay per joint | 2 | 24 weigh 3.4 kg, use 120 W | none |
| **8.** Text only: 704 W, 1.13 and 0.58 Ω; a cut leg lives 0.08 s; a cut does not end a shorted transistor's drag | 2 | Sums repeated; our resistors still pass | PACKAGE 48–49; ROBOTSTOP 201; STOPBOARD 169 |

**Limit of change 2:** the one-second wait was simulated for one leg with half the body. With a failed knee 0 of 12 fell, against 2 of 12 today. That can be chance.

## Changes that fell

- **"Run card A first" (1 vote).** Settled by hand: a shorted drive draws about 37.8 V / 34 mΩ = 1,100 A, and the planned branch switch trips at 140–180 A. Its neighbours lose power anyway. Card A matters only if a fuse stands alone.
- **"4 of 12 legs fell" as evidence for a shorted drive.** WHOLELEG 217 describes a frozen drive with two more faults, not a battery short.
- **Reset readback plus health pulses as the better cut rule.** `stopspec/walk.py` already uses both. Both have blind spots: a broken reset lead also reads low, and a frozen drive has already stopped pulsing.
- **Bought switches for joints (1 vote).** No job for them.
- **"No robot has one" (1 vote).** A search result, not a design change.

## Undecided

| Question | State | What settles it |
|---|---|---|
| Cut after 1 s, or once the robot is still and held? | Reviewers differ | Whole-robot run with a broken reset (heavy, 1) |
| Can a good cut drop the main contactor by mistake? | One vote. Facts confirmed: `boards.py` 138 acts above 0.5 A without modelling offset; offset may be 0.8 A | Add the offset (light, 1) |
| Raise the watcher's 85 A limit to 95 A? | One vote. `boards.py` 24 confirms it is 1.1 × 77 A | Recount false stops (light, 1) |
| Must the board switch off precharge after a trip? | One vote. TI 8.3.3 confirms the chip does not | Check the trip sequence (reading, 1) |
| Precharge resistor: 5 Ω or a stronger 15 Ω? | Reviewers differ | Measure a waking drive's draw (hardware, 2) |
| Do two-joint branches need joint switches? | No count with a late cut | Same whole-robot run (heavy, 2) |
| How often does a drive short the battery? | No figure found | Field data |
