# Making open drive boards ourselves

*2026-12-23. Reading and hand sums only. Nothing was built, ordered or measured. Details: [assembly](assembly.md), [testing](testing.md), [trigger](trigger.md), [review](REVIEW.md), [sources](SOURCES.md).*

**Buy the first drives. Ordering our own is easy; knowing each one is good is the work.** In three reported bad batches, 20%, 42% and 94% of boards failed at first. Our stop boards carry the same risk, and only we would test them.

**No result today calls for our own drive.** No test that could call for one has been run.

## What it changes in our design

1. **Stop boards:** keep ceramic capacitors away from edges and break-off tabs, and use flexible-ended types there. Name exact parts and forbid substitutes (findings 1, 2). Ask for X-ray, with at most 50% empty solder under chip pads ([TI](https://www.ti.com/lit/pdf/slua271), p. 11).
2. **Every drive, bought or ours:** add up the three phase currents. They should make zero (3, 4).
3. **A copied moteus:** set the boot option and an identity, one board at a time (5).
4. **Reset test:** use two limits and vary the drive's state, not only the count (6).

## Findings

**1. A good prototype does not prove a batch.**
- Value: failed first test: 8 of 40 (moteus maker, 2020), 25 of 60 (Cheap FOCer 2), 94 of 100 (an FPGA motor board).
- Causes given: cracked capacitors; bad driver chips; misplaced chips.
- Source: [maker](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/), [post 800](https://forum.esk8.news/raw/13631/800), [builder's log](https://hackaday.io/project/167173-custom-bldc-motor-board-using-fpga/log/174196-the-bad-batch).
- Type: user and maker reports. Confidence: high for counts, medium for causes. Not normal rates.
- Affects: `topics/BUILDOPEN.md`, `topics/STOPBOARD.md`.

**2. A cracked capacitor can pass the electrical test.**
- Value: most cracked loose parts pass the usual over-voltage test. Some of the maker's boards failed only at 38 V.
- Source: [NASA paper](https://nepp.nasa.gov/files/24723/2013_n241_Teverovsky_IMAPS_Paper.pdf), abstract and section IV; maker's post above.
- Type: measured; maker's report. Confidence: high.
- Affects: stop board layout.

**3. The current sum exposes one bad sensor. Normal calibration can hide it.**
- Value, by hand: a sensor 10% wrong on phase B changes measured resistance by 1.7%. The sum shows 5% of the current at angle zero, and 10% at the peak of a turn.
- Limit: x1 noise is 0.36 A a reading (`EVIDENCE-DRIVES.md`), so the sum has √3 × 0.36 = 0.62 A. Averaging 100 readings leaves 0.06 A. At 5 A the signal is 0.25 A, four times that.
- Hidden: an error shared by all three. Use an outside meter.
- Source: `fw/foc.h:104-111`, `fw/bldc_servo.cc:1019-1021`, `fw/board_debug.cc:362-368`; `moteus_tool.py:2054`.
- Type: code reading, estimate. Confidence: high for the sum, medium on a real board.
- Affects: `topics/FIRSTJOINT.md`, incoming checks.

**4. A new x1 can have a known current fault, and the cure is not in a release.**
- Value: on some units the driver chip's self-calibration leaves a false step in one phase at zero current. The x1 is listed, not the c1.
- Today the fix sits under "Unreleased", above version 1.2.1.
- Source: [maker's change log](https://github.com/mjbots/moteus/blob/main/CHANGELOG.md).
- Type: maker's statement. Confidence: high.
- Affects: x1 accuracy (`EVIDENCE-DRIVES.md`). The sum shows the step directly.

**5. A copied moteus needs two steps that the maker's flash script leaves out.**
- Boot option: ST ships the chip with bit 26 set, so it obeys pin PB8 at reset. If PB8 is high, the factory loader starts instead.
- On the c1 layout, PB8 connects to nothing, so it floats. On x1 it meets only two diodes.
- Identity: a blank board starts as CAN number 1 with an all-zero identity.
- Source: ST RM0440 Rev 9, table 5 (p. 91) and p. 111; `fw/program_option_bytes.sh`; `fw/flash.py`; `moteus_c1.kicad_pcb`, net 59; `moteus_x1.kicad_pcb`, net 47; `fw/uuid.cc`.
- Type: maker's specification, code and layout reading. Confidence: high for the need, low for how often it bites.
- Affects: BUILDOPEN, `topics/FORK.md`. Read the option on bought drives too, because our stop uses reset.

**6. The reset stop needs two limits.**
- Value: over 100 µs means "not as modelled". A miss, or over 1 ms, means "not good enough". By hand, 1 ms adds about 3.2 mm at the hand; our usual limit is 25 mm.
- 0 misses in 100 allows 3%; 0 in 3,000 allows 0.1%, if pulls are independent.
- Source: [RESETSTOP](../../topics/RESETSTOP.md); [3 ÷ n rule](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668).
- Type: our simulation, estimate. Confidence: medium.
- Affects: `MEASURE.md`, RESETSTOP.

**7. Wrong current readings no longer favour Revision E clearly.**
- Value: 91 of 630 new runs were bad on moteus, 82 on Revision E's best design. Current sensors alone: 13 of 35 against 5.
- Its monitor raised an alarm in 96 of 98 healthy runs at 0.145 A of noise.
- Source: [REVEINJOINT](../../topics/REVEINJOINT.md), "Bad runs by kind of fault".
- Type: our simulation. Confidence: medium for direction, low for size.
- Affects: drive verdicts.

**8. The finger copy depends on money as well as noise.**
- Value: with fingertips worth $100,000, a revised c1 pays above 11.5 mA (mixed work) or 8 mA (one-gram steps). At $200,000: 7 and 4.5 mA. At $50,000: never.
- Our paper range for the c1 is 3.3 to 11.2 mA. Try a faster motor winding first.
- Source: [SHAKE](../../topics/SHAKE.md), step 1.
- Type: our estimate. Confidence: low.
- Affects: `RECOMMENDATION.md`, FORK.

**9. Price cannot justify a copy for one robot.**
- Value: at 500 boards, a copy breaks even at $124 unchanged, or about $95 with a stop input. At 24 boards the setup alone costs $646 each.
- Source and page affected: [BUILDOPEN](../../topics/BUILDOPEN.md); [trigger](trigger.md), finding 6.
- Type: estimate. Confidence: high for one robot.

## When to stop buying, corrected

| Trigger | Design a board only if a small fix also fails, on two boards, and |
|---|---|
| Reset stop | a pull misses or takes over 1 ms |
| Finger noise | it passes SHAKE's limit for your fingertip value |
| Wrong readings | moteus with sum check and second sensors is bad in over 25% of runs, Revision E in under 12.5%, with 0 false stops in 60 at its own board's noise |

A failed safety test stops use of that drive at once. Other triggers: [trigger](trigger.md).

## Contradictions with our pages

| File and line | Problem |
|---|---|
| `topics/BUILDOPEN.md:125` | Omits 25 of 60, 94 of 100 and cracked capacitors |
| `topics/BUILDOPEN.md:135` | Motor fixture confirmed only for the n1. Boot option and identity missing |
| `topics/BUILDOPEN.md:158` | $124 is for an unchanged copy only |
| `EVIDENCE-DRIVES.md:35` | Implies that firmware cured the 2% noise failures |
| `RECOMMENDATION.md:13` | Jumps from a failed reset to a new drive, past the small fix |
| `MEASURE.md:114`, `topics/RESETSTOP.md:166` | 1 ms and 100 µs for one test |
| `WHERE-CUSTOM.md:16` | Says firmware cannot see a dead current sensor. A sum check should |
| `library/debates/drive-bought-or-reve-FINAL.md:21` | Uses the older 20 against 66 |

## What remains unknown

- Normal yield of home-ordered drives. Web searches found none.
- How many x1 have the current step.
- Whether bought drives have the boot option set.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| | A. Current sum | B. Incoming check | C. Reset stop |
|---|---|---|---|
| Question, why | Does the sum expose a bad sensor that calibration hides? | Do bought drives have findings 4 or 5? | Does a frozen x1 always stop? If not, a copy gains its main reason |
| Method | Emulator: scale one phase by 1.10, save the calibration sweep, add the currents | No motor: power-cycle and re-enable ten times, log the three currents at rest, read the boot option | Bare board: 100 pulls on a scope, then 3,000 by script; running, halted, several voltages |
| Expected | Swing of 10% of current | Steady near zero; bit 26 clear | About 15 µs, no miss |
| Changes our minds | Under 5% | A repeatable step, or bit 26 set | A miss or over 1 ms after the small fix |
| Load, priority | Light, high | Hardware, high | Hardware, high |

B and C need the owner's yes and a current-limited supply. C also needs a helper.

## What changed after review

The three detail pages keep their old wording. This page replaces it.

**Fixed**
- "Lost" boards are now "failed first test". Two batches were partly repairable.
- The boot option is a required step, checked in ST's manual and both layouts.
- The finger limit follows the SHAKE table.
- Chip shortages: one shop, one day.

**Withdrawn (4)**
- Revision E's lead of 20 against 66, and 0 against 26 on current sensors.
- 20% and 42% as the two worst documented batches.
- "A first batch like the maker's leaves almost nothing" on c1.
- The three-angle current check, replaced by the sum.

**Objections rejected or limited**
- *A forum reply doubts the boot bit.* Rejected: ST's manual settles it.
- *The capacitor cure is already in the x1 and c1 files.* Accepted for the part number only. We could not open Murata's sheet.
- *The sum replaces other checks.* Limited: it needs enough current and an outside meter.
