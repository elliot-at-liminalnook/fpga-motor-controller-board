# Page corrections: REVEINJOINT, WEAKOUT, CURRENTCHECK, REVENEW

**Proposal only: needs the owner's yes. Nothing applied.**

**29 edits remain. The first four matter most, because they say what must happen before a real motor carries a load.** The page REVEINJOINT was rewritten at 17:39 EST on 2026-12-23 with the second scoring in it. Most of the older proposals for it are therefore dropped, and only seven small ones are left. The other three pages still hold the old words.

Checked 2026-12-23 by reading, text search in stored results and hand sums. Nothing was run, built or measured. All project numbers are our simulation or estimates.

**How to apply**

- Each "Old" is an exact piece of the page and stands there once. Replace only that piece. Line numbers are from this date.
- "Add after" means: keep the old words and put the new ones directly behind them.
- Links in the new words are written for a page in `topics/`.
- No new text touches a table that a test compares. The tests were read, not run. Run them after applying.

**Words**

- **Sum check:** a healthy motor's three phase currents add up to zero, so a large sum means a bad sensor.
- **Voltage rule** and **"asked" rule:** our two added moteus checks. They report fault 75 and fault 74.
- **Yardstick:** the healthy planned stop that every faulty stop is compared with.
- **Not a number:** a special value that a computer stores when a sum has no valid answer. Every "greater than" test on it is false.

Source paths starting with `studies/`, `joint/` or `vendor/` are under `independent/commercial/`. Paths starting with `code-`, `patches/`, `debates/` or `blind/` are under `library/`.

## First: before a real motor

### 1. WEAKOUT, line 138

Old:

> **Next step:** run the patch in the emulator, then on one unloaded motor.

New:

> **Next step:** the patch has run in the emulator, as part of the joint image. Keep both rules off for the first unloaded motor test. Before a loaded joint, make the voltage rule stop on "not a number", and work both rules out after the new voltage is written. Running x1 at 15 kHz instead is undecided.

- **Reason:** the emulator step is done, and it showed that the rules probably make the new voltage late.
- **Source:** `joint/image/results/levels.json`; `patches/SECOND-2.md`, finding 4; `patches/SECOND.md` line 47 (15 kHz got one vote).
- **Confidence:** high that it ran, medium on the late voltage (never logged).

### 2. WEAKOUT, line 66

Add after:

> Limit on x1: 1.7 V plus 5% of the magnet's voltage, smoothed over 0.3 ms.

New:

> One torque order that is "not a number" silences this rule until the motor is stopped. The "asked" rule should still act. Neither rule runs in the mode that acts only at a position limit.

- **Reason:** the page names no gap in the rule.
- **Source:** `studies/weakout/patches/0006-asked-and-voltage.patch`. The test is `rd_ * rd_ + rq_ * rq_ > most * most`, and the list of modes lacks `kStayWithinBounds`. That the "asked" rule still acts is from `patches/current.md`, finding 2.
- **Confidence:** high on the code, medium on the "asked" rule (worked out, not run).

### 3. CURRENTCHECK, line 218

Old:

> Bench-test it together with this one.

New:

> It has now also run in the emulator. Test this current check first, with the voltage rule off. Add the voltage rule before a loaded joint, once it stops on "not a number" and no longer delays the voltage.

- **Reason:** same as edits 1 and 2. The old words send an unready rule to the first motor.
- **Source:** as edits 1 and 2.
- **Confidence:** high.

### 4. CURRENTCHECK, line 39

Old:

> The converter ends at 165 A and is accurate only to 140 A.

New:

> The converter ends at 165 A. At 140 A a drive with a large zero error may already read too low (hand estimate, amplifier not confirmed).

- **Reason:** the maker accepts a zero error of 200 converter steps. Then 140 A reads 2,048 + 200 + 1,737 = 3,985 steps. The amplifier's straight range ends near 3,785.
- **Source:** `patches/current.md`, "Zero points", which cites TI's DRV8353 sheet, p. 14. The exact amplifier on x1 is unverified.
- **Confidence:** medium.

## REVEINJOINT

### 5. Line 321

Old:

> The voltage rule we added there cannot see this fault either (`[Weak voltage](WEAKOUT.md)`).

New:

> The voltage rule we added there sees this fault only sometimes (`[Weak voltage](WEAKOUT.md)`).

- **Reason:** the old words are wrong. The rule's own code stands in 6 of 240 such runs.
- **Source:** `studies/weakout/results/faults.json`, recounted. `code-studies/weakout-REVIEW.md` 3 thinks it acted in 57.
- **Confidence:** high for "sometimes".

### 6. Line 7

Old:

> It sees wrong current and angle readings, because it has **second sensors**. moteus has none.

New:

> It sees wrong current and angle readings. Part of that needs its **second sensors**, which moteus does not have. Part comes from adding up the drive's own three currents. moteus could check that sum too, with a coarser limit, but our check was left out of this test.

- **Reason:** the old words credit everything to extra hardware.
- **Source:** `vendor/moteus/fw/bldc_servo.cc:1019-1021` reads three currents; `joint/SPEC.md:108` leaves the patch out; `debates/drive-bought-or-reve-FINAL.md` line 22.
- **Keep** "35 better, 12 worse" in front of it. A test reads those words.
- **Confidence:** high.

### 7. Line 81

Add after:

> We look at four comparisons, so one value of 0.03 is weak evidence.

New:

> The third row has a flaw, here and in the next table: the monitor's alarm also reached the stop board over the bus, which we did not intend. The board then reset the drive sooner. We do not know which way this moves the row. It must be run again before anyone trusts it.

- **Reason:** the page rests "the monitor does add something" on this row and does not name the flaw.
- **Source:** `studies/reveinjoint/drive.py:38-47` puts code 400 into the bus report. `monitor.hpp:7` says that without a cutoff the alarm "only stops the health wire". `code-studies/reveinjoint-REVIEW.md` 2 shows one run with 25.8 ms instead of 46.3 ms.
- **Confidence:** high on the code, low on the direction.

### 8. Line 45

Add as a new paragraph after the one that ends:

> one fault that the repaired moteus library cannot take (see [below](#one-fault-on-its-own)).

New:

> **Distances are provisional.** The planned stop we compare with probably runs 8 to 23 mm too far (hand estimate). So wrong motion is probably too small for every drive that lets go, and more stops would pass 25 mm.

- **Reason:** the order for a planned stop never asks for the torque that slows the arm.
- **Source:** `joint/host.py:40` sends an acceleration of 0; `code-joint/FIXLIST.md`, F3; `CONFLICTS.md` 21.
- **Confidence:** high on the cause, medium on the size. Only a new run settles it.

### 9. Line 195

Old:

> a noisy angle sensor did moteus no harm. Revision E's monitor stopped the arm.

New:

> a noisy angle sensor did moteus no harm. It stopped Revision E's loop on 3 of 7 machines and its best design on 5 of 7.

- **Reason:** the loop also stopped without its monitor.
- **Source:** `studies/reveinjoint/results/faults-confirmation.json`, recounted for this file.
- **Confidence:** high.

### 10. Line 326

Add after:

> We have not simulated that.

New:

> Test it together with the sum check that moteus can do with its own three currents. That check misses all three sensors reading low together.

- **Reason:** the cheaper check belongs in the same test.
- **Source:** `debates/drive-bought-or-reve-FINAL.md` line 34; topics/WATCHMORE.md lines 167–170 (a hand formula: 0 of 8 for that fault).
- **Confidence:** medium. The sum check has not run in this joint.

### 11. Lines 116 and 355, two small ones

Line 116, add after:

> In more than half of the moteus runs the stop board acted before the drive.

New:

> In the third row some stops of the boards are booked to the drive.

Line 355, old:

> and the link had no delay.

New:

> and neither the link nor the second current sensors had a delay.

- **Reason:** both favour Revision E, and the page does not say so.
- **Source:** the labels, `code-studies/reveinjoint-REVIEW.md`; the sensors, `studies/reveinjoint/monitor.hpp:19-23`, where both sets read the same instant.
- **Confidence:** high on the sensors, medium on the labels (not recounted for the new list).

## WEAKOUT

### 12. Line 136

Add after:

> If only Revision E's fix works, it wins 53% (`[Shake](SHAKE.md)`).

New:

> Revision E's distance in these sums is its cold-motor result, while moteus got room for a hot motor. With a hot motor Revision E's hand ended up to 134 mm off, not 34. So both results that credit its fix must be worked out again.

- **Reason:** the comparison is uneven. It touches the 28% as well as the 53%.
- **Source:** `studies/weakout/credit.py:12` uses 34.2 mm in both cases; `leg_20ms.json:1158` holds 134.3 mm; `code-studies/weakout-REVIEW.md` 9. topics/SHAKE.md lines 205–208 show the same shares and need the same note.
- **Confidence:** high.

### 13. Lines 76, 77 and 81, the table of what each rule sees

Line 76, old:

> | Wrong voltage worked out and believed | **blind** | sees many, some late | **blind** |

New:

> | Wrong voltage worked out and believed | sees some, for a reason only partly explained | sees many, some late | sees few; the newest loop's own checks stop more |

Line 77, old:

> | Wrong current or angle reading | blind | blind | has second sensors for this; not tested here |

New:

> | Wrong current or angle reading | sees some, often late (later joint test) | never acted in that test | has second sensors for this; not tested here |

Line 81, old:

> The others follow from what each rule reads.

New:

> The others follow from what each rule reads, except where a later test is named.

Line 81, old:

> The rest are the drives' own current limits at work.

New:

> In the voltage rule's row, 6 of the 103 stops carry its own code and 2 the current check's. The other 95 have no stored reason. In 57 of the 103 the current was too low for the current check, so there it was probably the voltage rule. Of Revision E's 118, only 12 name a monitor rule.

- **Reason:** "blind" is wrong in three cells, and "current limits" does not explain the rest.
- **Source:** `studies/weakout/results/faults.json`, recounted: 95 + 6 + 2 = 103, and 12 named monitor rules. The 57 is from `code-studies/weakout-REVIEW.md` 3. The joint test is `studies/reveinjoint/results/`: fault 75 occurs in both scorings, fault 74 in neither.
- **Confidence:** high on the counts, medium on the 57.

### 14. Line 21

Old, the whole bullet:

> **Second sensors do something firmware cannot.** With one current sensor stuck, Revision E's monitor stopped 18 of 18 almost at once. The moteus rules never fired, and 7 of 18 runs were never stopped.

New:

> **In the reviewer's runs the moteus rules did not see a stuck current sensor.** Revision E's monitor stopped 18 of 18 almost at once. With moteus, 7 of 18 runs were never stopped. In a later joint test the voltage rule did notice it, on 5 of 8 and then 5 of 7 machines, after 2 ms to 0.4 s. Adding up the drive's three currents would by hand find about 5 of 8, with a limit of 6 to 8 A.

- **Reason:** "firmware cannot" is too strong.
- **Source:** both `faults-confirmation.json` files, recounted: 1.8 to 146 ms, and 35 to 375 ms. The sum is from topics/WATCHMORE.md lines 169–170.
- **Confidence:** high on the counts, medium on the hand sum.

### 15. Line 111

Old:

> It stopped 90 of 240 healthy machines there. The new rules added none.

New:

> It stopped 90 of the 160 healthy machines that really reached field weakening. The other 80 stand for the motor we chose, the M8325s. The bench held them at 72% of the speed where field weakening begins, so that motor is untested there. The new rules added none on this bench. In a later emulator run the voltage rule stopped the maker's small simulated motor once, and we do not know why.

- **Reason:** the share is 56%, not 38%, and our own motor was never tested.
- **Source:** `studies/weakout/stops.py:33` caps the speed; `code-studies/weakout-REVIEW.md` 2; `joint/image/results/timing.json` (x1, 15,000 a second, fault 75).
- **Confidence:** high.

### 16. Line 145

Old:

> We compiled it for the chip but did not run it, even in the emulator. Its time per control step is unknown.

New:

> It has run in the emulator, not on a chip. There both rules take about 5 µs of each step; the emulator's clock is no measurement. At 20 kHz the new voltage is then probably 25 µs late (estimate, never logged).

- **Reason:** both old statements are out of date.
- **Source:** `joint/image/results/levels.json`: 4,554 clock cycles with the rules, 3,686 without. (4,554 − 3,686) ÷ 170 MHz = 5.1 µs. `timing.json` says its clock counts are "not a measurement".
- **Confidence:** medium.

### 17. Line 23

Old:

> It is quiet enough below about 2 converter steps of noise, and not above.

New:

> By hand, at 2 converter steps of noise it would stop a healthy motor about once in 2 hours, and at 1.7 or less only rarely. The quietest channel in the maker's n1 plot, 0.145 A, is about 3 of Revision E's steps. There the monitor raised an alarm in 96 of 98 healthy runs ([joint test](REVEINJOINT.md)).

- **Reason:** 2 steps is the edge, not a safe level.
- **Source:** hand sum. The limit is 72 ÷ 12 = 6 steps. Noise of the sum: 2.0 × √3 ÷ √12 = 1.0 step, so 6 deviations. At 60,000 checks a second that is one in about 2.3 hours. 0.145 A ÷ 48.8 mA = 3.0 steps.
- **Confidence:** medium. It assumes that each reading's noise is independent.

### 18. Line 52, along the path

Add as a new paragraph before:

> A healthy stop alone ends up to 57 mm past the plan.

New:

> Extra counts distance off the path only. At 12 to 50%, moteus with the voltage rule went over 10 mm further **along** its path than a healthy stop on 3 of 60 machines, and on 7 of 60 with the 5% faults. Revision E's newest loop did so on none. Much of that distance is the ordered move going on.

- **Reason:** the table says "0 of 60". The correction list above it gives the distances but not the counts.
- **Source:** `code-studies/weakout.md` 1 and its REVIEW 1. Not recounted here.
- **Confidence:** high.

### 19. Line 52, the outside watcher

Add after:

> The outside supervisor ended most runs that the drive missed, but late.

New:

> Our outside watcher read the speed 6.7% too high, so its row in the table is probably unfair to it.

- **Reason:** it runs every 266.7 µs, but its filter divides by 250 µs. 266.7 ÷ 250 = 1.067.
- **Source:** `studies/weakout/monitor.hpp:42-43`; `code-studies/weakout-REVIEW.md` N1.
- **Confidence:** high on the error, low on its effect. That row needs a new run.

### 20. Line 109

Add after:

> 0 of 240 means below 1.2% with 95% confidence.

New:

> In the fast moves the 15:1 half worked at only about 47% of the current limit, against 79% at 8:1, so it tests the rules less (hand sum).

- **Source:** `code-studies/weakout.md`, hand example: 33.5 ÷ (15 × 0.08) = 28 A, and 28 ÷ 60 = 47%.
- **Confidence:** high.

### 21. Line 120

Add after:

> We ran only the first table's faults.

New:

> Our code cannot show the dead-program case, because the simulated watcher runs in step with the drive.

- **Source:** `studies/weakout/joint.py:20`.
- **Confidence:** high.

### 22. Line 142

Add after:

> Every number is simulated, with our motor and gear models.

New:

> The heavy joint's motor is not the M8325s. On that one the same 1.7 V limit would hide about 59 A at rest instead of 39 A (hand sum).

- **Source:** `studies/watcher/sim.py:14` (39 mΩ) and `bench/motors.json`, M83 (24 mΩ), each with 5 mΩ of path. 1.7 ÷ 0.044 = 39 A; 1.7 ÷ 0.029 = 59 A.
- **Confidence:** high as a sum.

## CURRENTCHECK, the rest

### 23. Line 217

Add after:

> Leave field weakening off.

New:

> With it the two current parts can add up to 1.41 times the limit, though our clamp should act before the supply is that high. On the bench the check stopped 90 of the 160 healthy machines that reached field weakening.

- **Source:** edits 15 and 24; `patches/SECOND-2.md`, finding 8.
- **Confidence:** high on the bench count, medium on the clamp.

### 24. Line 20

Old:

> `servo.max_current_A`, the most the drive should ask for.

New:

> `servo.max_current_A`. It limits the turning part and the field part of the current separately, so together they can reach 1.41 times this.

- **Source:** `vendor/moteus/fw/bldc_servo_control.h:1093-1099`. √(1² + 1²) = 1.41.
- **Confidence:** high.

### 25. Line 31

Add after:

> The drive stays off, reports fault 68 and ends its health pulse, until the computer sends a stop.

New:

> If a stop order was already waiting when the check acts, the drive still ends off, but the fault number is lost.

- **Source:** same file, lines 1776–1778 and 1814–1816: the mode changes first, then the fault is cleared.
- **Confidence:** medium. Read, not run.

## REVENEW

### 26. Line 3

Old:

> The 14:1 gears in our [package](PACKAGE.md) hit the ground

New:

> The 14:1 gears that our [package](PACKAGE.md) first chose hit the ground

And add after:

> Against 8:1, which does not pass, it is 50%.

New:

> The package now starts at 15:1, which this test did not cover.

- **Reason:** no 14:1 gear was found on sale.
- **Source:** topics/PACKAGE.md lines 3 and 12; topics/LEGRATIO.md line 3. 698 ÷ 627 = 1.11 and 698 ÷ 549 = 1.27.
- **Confidence:** high.

### 27. Line 124

Old:

> They scored it, and it counts against our 14:1

New:

> They scored it, and it counts against high ratios such as the 14:1 we first chose

- **Source:** as edit 26.
- **Confidence:** high.

### 28. Line 48

Add after:

> So a softer foot may help, and a better controller would not.

New:

> These forces are for 8 kg on one leg. They do not carry over to our 43.5 kg simulated robot.

- **Source:** `blind/leg-landing-COMPARE.md` lines 3–5; `CONFLICTS.md` 22.
- **Confidence:** high.

### 29. Line 133

Old:

> every row above except Status, which the coordinator holds.

New:

> every row above, Status included.

- **Source:** STATUS.md line 81 now credits the project with torque after the gears.
- **Confidence:** high.

## Dropped, one line each

All but the last are for REVEINJOINT. "Line" is the line of the old page.

- **1, 3, 5, 6 first row, 42:** the page now gives the second scoring in its title and first bullets.
- **7, both rows:** now "9 of 14 healthy machines", and a test reads that sentence.
- **8, both rows:** the old sentences are gone; the cutoff now stands at 11 better, 15 worse.
- **13:** the page names the joint `eac6b63c191c`.
- **44–160, 164–171, 177–186, 207–216:** all tables were refilled from the stored results.
- **53, 145 (13 mm at the hand):** left to [card 5](../guide/apply/win-05.md), which adds a "clear space" line; both can go in.
- **77, the figures 159 and 361:** they belong to the first scoring; only the sentence in edit 11 stays.
- **145 (wrong current readings):** the old sentence is gone; edit 6 covers the missing sum check.
- **153–162:** the page now says which stops were the stop board's.
- **173 ("not only temperature"):** the six alarms in healthy work were five hot windings and one cold one, so temperature fits.
- **188 (0.09 A):** gone; the page uses 0.145 and 0.36 A.
- **195–203 ("First scoring, older joint"):** would now be false, because that table was refilled at 17:38.
- **223 ("first the sum check, then second sensors"):** the final verdict sides with testing both together, see edit 10.
- **224, 232–237, 241, 246:** done or gone.
- **Two additions (planned stops, noise of 0.36 A):** both are on the page.
- **15 kHz as a settled way out (WEAKOUT 138, CURRENTCHECK 218):** one vote only, so it is named as undecided or left out.

## Not checked

- The third row of REVEINJOINT without the alarm on the bus, and every distance with a repaired yardstick. Both need new runs.
- How many board stops are booked to the drive in the new list. The old list had 48.
- The 57 stops by elimination, the 3 and 7 of 60 machines and the count by motor. They come from the two code reviews named above.
- Whether the tests pass today.
