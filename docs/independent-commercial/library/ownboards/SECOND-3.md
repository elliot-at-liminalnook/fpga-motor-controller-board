# Second look 3 of 3: would a builder act differently?

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. I did not read the other second looks.*

**One finding points to the wrong test, and three others survive in a smaller form.** The known current fault (finding 4) cannot be seen with the drive at rest, and the firmware we plan to load already has the cure. Adding up the three currents, one reading of the chip's option bits, and two limits for the reset test are worth keeping. Findings 7, 8 and 9 change no first step.

This lens assumes that each finding is true and asks what its change would do.

| # | Proposed change | Verdict | Deciding evidence |
|---|---|---|---|
| 1 | Expect bad boards. Name exact parts, forbid substitutes, ask for X-ray | **Uphold with correction** | Name the parts. The step that limits the damage is "make a few, test, then order the rest". It is missing from the report's list. X-ray is optional |
| 2 | On stop boards, keep ceramics off edges and tabs. Use flexible-ended types there | **Uphold with correction** | Costs almost nothing before layout. The ceramic at the supply switch must stay close to the switch |
| 3 | Add up the three phase currents on every drive | **Uphold with correction** | A new use of a known idea. Do it once at set-up. It does not replace the 6 A running limit |
| 4 | Log the three currents at rest to find a faulty x1 | **Not upheld as written** | The fault appears as current *crosses zero*. The n1, our first-joint drive, is affected too. Our pinned firmware has the cure |
| 5a | Set boot option and identity on a copied moteus | **Uphold**, for copies only | Our pages omit it. No copy is planned now |
| 5b | Read the boot option on bought drives | **Uphold with correction** | Read the reset-pin mode in the same word. That one can defeat our stop |
| 6 | Two limits for the reset test, varied states, 3,000 pulls | **Uphold with correction** | Two limits and varied states, yes. 3,000 pulls as a pass condition, no |
| 7 | Wrong readings no longer clearly favour Revision E. New trigger of 25% against 12.5% | **Text upheld, trigger not upheld** | 60 clean runs are about one minute of work |
| 8 | Finger copy depends on money. Try a faster winding first | **Not upheld** as a change | The money limit is already on our page. The winding has no supporting run |
| 9 | Price cannot justify a copy for one robot | **Not upheld** as a change | Already our advice. Correct the $124 line only |
| T | "When to stop buying", reset row | **Uphold with correction** | The small fix comes first. The table dropped "no drive on sale does it" |

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Details

### 1 and 2. Stop board parts and layout

- **Does it fix the problem?** Partly. Layout rules prevent cracks that a test can miss. They do nothing for a bad chip lot, the other main cause in finding 1.
- **What does:** order a few boards, test them at full voltage, then order the rest. [assembly.md](assembly.md) has this as change 7. The report's list leaves it out.
- **New problem from "keep away from edges":** the supply-cutting board needs a ceramic capacitor at its switch. Without it, the hand sum gives 104 V/µs against a limit of 60 ([cutting](../stopboards/cutting.md), finding 3). So electrical position comes first there. Use a flexible-ended part if that spot is near an edge or connector.
- **New problem from "forbid substitutes":** an order stops when a part is out of stock. Write "no substitute without our written approval" instead.
- **X-ray:** cheap, about $2 to $5 a board in assembly.md. But TI's 50% figure covers its own leadless packages, and that page found no matching figure for the x1's power transistors. Choosing leaded chips where possible (assembly.md, change 8) removes the question for those chips.
- **Already handled?** No. A search of STOPBOARD for ceramic, crack, X-ray and substitute found nothing.
- **When:** at layout, not now. `RECOMMENDATION.md:44` says not to start these boards yet.

### 3. Sum of the three currents

- **Does it fix the problem?** Yes, for one bad sensor. A 10% error on one phase gives a sum of up to 10% of the current.
- **Is it already handled?** Only as a running check. [FALSESTOP](../../topics/FALSESTOP.md) sets that limit at 6 A, because healthy errors can add up to 7.5 A. By hand, a 10% error reaches 6 A only at 6 ÷ 0.10 = 60 A. So the running check will not find it, and a set-up check adds something.
- **Cheapest form:** no new firmware. The drive's calibration stream already prints all three currents (`fw/board_debug.cc:362-368`). Use the bare-motor calibration, step 9 of [FIRSTJOINT](../../topics/FIRSTJOINT.md).
- **Partly covered later:** step 12 there compares torque with known weights. That shows something is wrong, not which sensor.
- **New failure:** rejecting a good drive. Nobody has measured the normal mismatch. Record the sum on the first drives, and set a limit afterwards.
- **Do not switch on our running check for this.** Its patch must be repaired first ([TELEMETRY](../../topics/TELEMETRY.md)).

### 4. The false current step

- **The proposed test can pass a faulty drive.** The maker's code comment says the step appears in phase 2 "as the current crosses zero" (`fw/drv8323.cc:416-421`). At each enable the drive also measures its resting level and subtracts it (`fw/bldc_servo.cc:1087-1113`). So a faulty drive can also read "steady near zero" at rest. Card B expects exactly that from a good one.
- **A test that can see it:** drive a small current slowly through zero in phase 2, with a motor connected, and watch the sum for a jump. This is the same recording as finding 3.
- **The report names the wrong board to worry about.** It says the x1 is listed and the c1 is not. The [change log](https://github.com/mjbots/moteus/blob/main/CHANGELOG.md) also lists the n1 and says the effect was most visible there. Our first joint uses an n1 (`topics/FIRSTJOINT.md:101`).
- **Already handled in part.** `EVIDENCE-DRIVES.md:56` describes the fault and says our pinned source has the cure. The local copy, `dfd74db`, sets that register to zero. Our own firmware is built on that version.
- **What a builder should do:** record the firmware version of each n1 and x1. Before the cure is released, treat small-current results from maker firmware as suspect. Then load a release that contains it.
- **Limit:** the cure is still under "Unreleased", above 1.2.1. I read the change log and the [commit](https://github.com/mjbots/moteus/commit/3881a71) through a page reader. The code comment I read directly.

### 5. Boot option and identity

- **For copies:** true and missing from BUILDOPEN and FORK. Add two lines there. It changes nothing before step 7 of the plan.
- **For our stop board:** already done. `studies/boardfirmware/option_bits.csv` clears the bit, and `pins.csv` puts a resistor to ground on PB8.
- **For bought drives, what happens if the bit is wrong?** The drive may start the factory loader after a reset and not answer. The start test "Each drive answers" ([STOPBOARD](../../topics/STOPBOARD.md)) would catch that. So this is mainly a drive that does not come back. I did not check what the loader does to the motor pins.
- **The more important bits sit beside it.** Bits 29:28 of the same word choose what the reset pin does. The value `10` makes it an ordinary pin (ST RM0440 Rev 9, p. 111). Then our reset lead would do nothing. [RESETSTOP](../../topics/RESETSTOP.md) lists this failure but no check for it.
- **By hand:** ST's factory value 0xFFEFF8AA has bits 29:28 = `11`, a normal reset pin, and bit 26 = 1.
- **Change:** in the freeze test, where a debug probe and helper are already present, read this word once. Expect bits 29:28 not `10`, and bit 26 = 0. **Read only.** A wrong write could remove the reset pin.

### 6. Reset test

- **Two limits help.** `MEASURE.md:114` says 1 ms and `topics/RESETSTOP.md:166` says 100 µs. A builder who sees 300 µs would get two answers. Use: over 100 µs, find out why. Over 1 ms or a miss, fail.
- **Check of the 3.2 mm:** 0.25 rad/s × 0.4 m = 0.10 m/s. Times 32 ms = 3.2 mm. It agrees. 1 ms is also under the 3 ms wait before the supply cut.
- **Varying the state helps more than counting.** A stop that fails only when halted, or at one voltage, will not show in 3,000 equal pulls.
- **Why not demand 3,000?** Nobody has derived a need for 0.1%. The number covers one board on one day, as [trigger.md](trigger.md) says itself. The stop board also tries a reset path of every drive at every start. If a joint still moves 9 ms after a reset, it cuts the branch.
- **That backup is weak** for a heavy joint lowering faster than about 4.9 rad/s. So a single miss must still fail the drive.
- **Change:** 100 pulls spread over running, halted and several voltages. Run the 3,000 only if the script already exists.

### 7. Wrong current readings

- **The text should change.** `WHERE-CUSTOM.md:16` and `RECOMMENDATION.md:89` say our firmware rule cannot see a dead current sensor. That is true of the weak-voltage rule. A sum check should see it: 8 of 8 by hand formula ([WATCHMORE](../../topics/WATCHMORE.md)). It found a *stuck* sensor in only 5 of 8.
- **What a builder does differently:** little. WATCHMORE already ranks the sum check third in its build list. Buy no second sensors for this before the sum check has been tried.
- **The trigger is not sound.**
  - Healthy work was 196 runs in 0.061 hours, so 0.061 × 3,600 ÷ 196 = 1.1 s a run. Sixty clean runs are about 67 s. They still allow 3 ÷ 67 s, about 160 false stops an hour.
  - The bad-run count depends on the chosen distance. At 25 mm it is 91 against 82. At 30 mm it is 66 against 45 ([REVEINJOINT](../../topics/REVEINJOINT.md)).
- **Better:** judge false stops per hour, as [GUARD](../../topics/GUARD.md) does. Set the allowed distance first.

### 8. Finger copy

- **Already handled:** `WHERE-CUSTOM.md:29` gives the $100,000 condition, and its first table gives 6 to 8 mA.
- **The first step stays the same:** measure one c1.
- **"Try a faster winding first" is too strong.** Our own page says no run supports it. In the closest run, passes went from 11 to 9 and from 6 to 7 of 12 ([quiet drive option](../followup/quiet-drive-option.md)). Simulate it before buying a motor.

### 9. Price of a copy

- **Already handled:** BUILDOPEN says to buy first, and to build only for a reason other than price.
- **Small text fix:** say at `topics/BUILDOPEN.md:158` that $124 is for an unchanged copy, and about $95 with a stop input.

### The "stop buying" table

- **`RECOMMENDATION.md:13` does jump too far.** After a failed reset, try the lower-resistance switch and the filtered transistor at the drive. Both are cheap.
- **The report's table then jumps too far as well.** [trigger.md](trigger.md) had a fourth condition: no drive on sale meets the need. The report lost it. [SCHEDULE](../../topics/SCHEDULE.md), gate 3, already names certified drives as the way out if the reset line fails.
- **Order:** small fix, then another bought drive, then a copy.

## What I would change, in order

1. Replace card B's resting log with a slow sweep through zero on n1 and x1, and note the firmware version.
2. Record the sum of the three currents at the first bare-motor calibration.
3. Read the option word once during the freeze test: reset-pin mode first, boot bit second.
4. Use one reset rule on all pages: 100 µs investigate, 1 ms or a miss fails.
5. Add "a few boards first, full-voltage test, then the rest" to the stop board plan.
6. Put "another bought drive" between the small fix and our own board.

## What I did not check

- The counts of 8 of 40, 25 of 60 and 94 of 100, and the NASA and TI documents. This lens takes them as true.
- The PB8 wiring on the c1 and x1 layouts.
- The size of the false step. The maker gives "multi-count" only.
- What the factory loader does to the motor pins.
