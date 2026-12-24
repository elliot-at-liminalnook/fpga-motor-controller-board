# Making open drive boards ourselves

*2026-12-23, corrected the same day. Reading and hand sums only. Nothing was built, ordered or measured. Details: [assembly](assembly.md), [testing](testing.md), [trigger](trigger.md), [review](REVIEW.md), [second look](SECOND.md), [sources](SOURCES.md).*

**Buy the first drives. Ordering our own is easy; knowing each one is good is the work.** In three reported bad batches, 20%, 42% and 94% of boards failed at first. Our stop boards carry the same risk, and only we would test them.

**No result today calls for our own drive.**

## What it changes in our design

These changes stood in the [second look](SECOND.md):

1. **Stop boards, parts:** keep ceramic capacitors off edges and break-off tabs, with flexible-ended types there. Name exact parts (findings 1, 2).
2. **Stop boards, before ordering:** check the solder mask (the coating between pads) around fine-pitch chips.
3. **Stop boards, X-ray:** look for shorts and open joints under chips. For high-power chips, allow at most 50% empty solder under the thermal pad ([TI](https://www.ti.com/lit/pdf/slua271), section 4.4, p. 11).
4. **Every drive:** record the sum of the three phase currents at set-up. No pass limit yet (3).
5. **n1 and x1:** look for the current step with a slow, small current through zero, motor connected (4).
6. **A copied moteus:** clear the boot bit and program an identity, one board at a time. **A bought one:** read the bit once (5).
7. **Reset test:** one rule on all pages, and vary the drive's state (6).

## Findings

**1. A good prototype does not prove a batch.**
- Value: failed first test: 8 of 40 (moteus maker, 2020), 25 of 60 (Cheap FOCer 2), 94 of 100 (an FPGA motor board).
- Causes given: cracked capacitors; bad driver chips; and, for the 94, a solder-mask error in the builder's own board files. He first blamed chips misplaced by the assembler.
- Source: [maker](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/), [post 800](https://forum.esk8.news/raw/13631/800), [builder's log](https://hackaday.io/project/167173-custom-bldc-motor-board-using-fpga/log/174196-the-bad-batch) with its June 2020 update.
- Type: user and maker reports, not normal rates. Confidence: high for counts, medium for causes.
- Affects: `topics/BUILDOPEN.md`, `topics/STOPBOARD.md`.

**2. A cracked capacitor can pass the electrical test.**
- Value: most cracked loose parts pass the usual over-voltage test. Some of the maker's boards failed only at 38 V.
- Source: [NASA paper](https://nepp.nasa.gov/files/24723/2013_n241_Teverovsky_IMAPS_Paper.pdf), abstract and section IV; maker's post above.
- Type: measured; maker's report. Confidence: high.
- Affects: `topics/STOPBOARD.md`.

**3. The current sum can expose one bad sensor. Normal calibration can hide it.**
- Value, by hand: a sensor 10% wrong on phase B changes measured resistance by 1.7%. The sum shows 5% of the current at angle zero, and 10% at the peak of a turn.
- Healthy drives swing too. The x1's driver chip allows ±3% amplifier gain, so the worst mix gives 6%.
- Noise: the maker measured about 0.62 A in the sum on x1, away from full duty. Averaging 100 readings leaves 0.06 A, if they are independent.
- Method: re-enable first, avoid full duty, use the swing over a full electrical turn.
- An error shared by all three stays hidden. Use an outside meter.
- Source: `fw/foc.h:104-111`, `fw/bldc_servo.cc:1019-1021`, `fw/board_debug.cc:362-368`, `fw/test/simulation_fixture.h:195-201`; `moteus_tool.py:2054`; TI DRV8353 sheet, current shunt amplifier table.
- Type: code reading, maker's specification, estimate. Confidence: high for the sum, medium on a real board.
- Affects: `topics/FIRSTJOINT.md`.

**4. A new n1 or x1 can have a known current fault, and the cure is not in a release.**
- Value: on some units the driver chip's self-calibration leaves a false step in one phase. The maker says it shows "most visibly on the moteus-n1", the drive of our first joint. The x1 is listed too, the c1 is not.
- **At rest a faulty drive can look healthy.** The step appears as current crosses zero, and the drive stores a new zero at each enable.
- The fix is "Unreleased", above version 1.2.1, the newest on 2026-12-23. Our pinned source has it.
- Source: [maker's change log](https://github.com/mjbots/moteus/blob/main/CHANGELOG.md); `fw/drv8323.cc`, comment above `reg7`; `fw/bldc_servo.cc:1087-1114`.
- Type: maker's statement, code reading. Confidence: high.
- Affects: `topics/FIRSTJOINT.md`, `EVIDENCE-DRIVES.md`.

**5. A copied moteus needs two steps that the maker's flash script leaves out.**
- Boot option: ST ships the chip with bit 26 set, so it obeys pin PB8 at reset. If PB8 is high, the factory loader starts instead.
- On the c1 layout, PB8 connects to nothing, so it floats. On x1 it meets only two diodes.
- Identity: a blank board starts as CAN number 1 with an all-zero identity.
- Source: ST RM0440 Rev 9, table 5 (p. 91) and p. 111; `fw/program_option_bytes.sh`; `fw/flash.py`; `moteus_c1.kicad_pcb`, net 59; `moteus_x1.kicad_pcb`, net 47; `fw/uuid.cc` and `fw/uuid.h` (identity); `mjlib/mjlib/multiplex/micro_server.h:83` and `:126` (CAN number).
- Type: maker's specification, code and layout reading. Confidence: high for the need, low for how often it matters.
- Affects: `topics/BUILDOPEN.md`, `topics/FORK.md`.

**6. The reset test needs one rule, and 1 ms is not harmless.**
- Rule: gates still on after 100 µs, find out why. Current still flowing at 1 ms, or a miss, fails.
- Value: 1 ms adds about 3.2 mm at the hand while waiting for the slowest brake (32 ms), on a heavy joint ([trigger](trigger.md), finding 1).
- If the drive pushes at 60 A, the total is about 9 mm at 2.7 rad/s and 21 mm at 12 rad/s, without friction ([second look](SECOND.md)). Our usual limit is 25 mm.
- Count: 0 misses in 100 allows 3%, and 0 in 3,000 allows 0.1%, at 95% confidence and if pulls are independent.
- Source: [RESETSTOP](../../topics/RESETSTOP.md); [3 ÷ n rule](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668), for n above 30.
- Type: our simulation, estimate. Confidence: medium.
- Affects: `MEASURE.md`, `topics/RESETSTOP.md`.

**7. Wrong current readings do not separate moteus from Revision E.**
- Value: 91 of 630 runs were bad on moteus, 82 on Revision E's best design, both at 0.04 A of noise. The maker gives 0.36 A for x1.
- Current sensors alone: 13 of 35 against 5.
- At 0.145 A, Revision E's monitor raised an alarm in 96 of 98 healthy runs.
- Source: [REVEINJOINT](../../topics/REVEINJOINT.md): opening, first table, "Bad runs by kind of fault".
- Type: our simulation. Confidence: medium for direction, low for size.
- Affects: drive verdicts.

**8. The finger copy depends on money as well as noise.** *As a change, this fell: our pages already have the limits.*
- Value: with fingertips worth $100,000, a revised c1 pays above 11.5 mA (mixed work) or 8 mA (one-gram steps). At $50,000: never.
- Our paper range for the c1 is 3.3 to 11.2 mA, with an extreme case of 13.9 mA ([trigger](trigger.md), finding 3).
- Source: [SHAKE](../../topics/SHAKE.md), step 1.
- Type: our estimate. Confidence: low.

**9. Price cannot justify a copy for one robot.** *Already our advice.*
- Value: at 500 boards, a copy breaks even at $124 unchanged, or about $95 with a stop input. At 24 boards the setup alone costs $646 each.
- Source: [BUILDOPEN](../../topics/BUILDOPEN.md); [trigger](trigger.md), finding 6.
- Type: estimate. Confidence: high for one robot.
- Affects: `topics/BUILDOPEN.md:158`.

## When to stop buying

After a failed reset test, stop using that drive. Try the small fix, then another bought drive. Design a board only if both fail.

## Contradictions with our pages

| File and line | Problem |
|---|---|
| `topics/BUILDOPEN.md:125` | Omits 25 of 60, 94 of 100 and cracked capacitors |
| `topics/BUILDOPEN.md:135` | Motor fixture confirmed only for the n1. Boot option and identity missing |
| `topics/BUILDOPEN.md:158` | $124 is for an unchanged copy only |
| `EVIDENCE-DRIVES.md:35` | Implies that firmware cured the 2% noise failures |
| `RECOMMENDATION.md:13` | Jumps from a failed reset to a new drive, past the small fix |
| `MEASURE.md:114`, `topics/RESETSTOP.md:166` | Two different quantities, no shared rule |
| `WHERE-CUSTOM.md:16` | Says firmware cannot see a dead current sensor. A sum check should, except at low load. Untested |
| `library/debates/drive-bought-or-reve-FINAL.md:21` | Uses the older 20 against 66 |

## What remains unknown

- Normal yield of home-ordered drives.
- How many bought drives have the current step or the boot option set.
- A pass limit for the current sum.
- Undecided: failing the reset at 0.3 ms, and demanding 3,000 pulls.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| | A. Current sum | B. Incoming check | C. Reset stop |
|---|---|---|---|
| Question | Can the sum tell a bad sensor from healthy spread? | Do bought drives have findings 4 or 5? | Does a frozen x1 always stop? |
| Method | Emulator: scale one phase by 1.10, add ±3% gain spread, add the currents | Small current turned slowly through zero, motor connected; plot the sum. Read the boot option | Bare board: 100 pulls on a scope; running, halted, several voltages |
| Expected | Bad: 10% swing. Healthy: up to 6% | No jump; bit 26 clear | Gates off in about 15 µs, no miss |
| Changes our minds | The two overlap | A repeatable jump, or bit 26 set | A miss, or over 100 µs unexplained |
| Load, priority | Light, high | Hardware, high | Hardware, high |

B and C need the owner's yes and a current-limited supply. C also needs a helper, and cannot show the 1 ms limit.

## Changes that fell

- Logging currents at rest to find the step (0 of 3 votes). A faulty drive can pass.
- The trigger of 25% against 12.5% bad runs with 0 false stops in 60 (0 votes). Sixty runs last about 66 s. Use false stops per hour.
- Finger-copy money limits as a new change (1 vote).
- A faster finger motor winding first (1 vote). No run supports it. Simulate before buying.
- Withdrawn earlier: Revision E's lead of 20 against 66; 20% and 42% as the worst batches; the three-angle current check.

The detail pages keep some older wording. This page and [SECOND](SECOND.md) replace it.

## Corrected after the citation audit

All six faults in the [audit](../audit/ownboards.md) were checked at the source. All six were right, so none was rejected.

- Finding 1: the 94-of-100 batch now names the builder's solder-mask error.
- Finding 5: identity and CAN number now cite the right files.
- Finding 8: the 3.3 to 11.2 mA range now cites our hand sum, with the 13.9 mA extreme. The audit's "faster winding first" was left out, because the second look rejected it.
- [SOURCES](SOURCES.md): NASA section, RM0440 page and function-test wording. "Paid" is also gone from [assembly](assembly.md) and [review](REVIEW.md).
- The audit's wording advice was applied: high-power chips, n1 most affected, 95% confidence, brake time and table names.
- Confidential sources: a word search of this folder and a check of its source list found none, so nothing was deleted.
