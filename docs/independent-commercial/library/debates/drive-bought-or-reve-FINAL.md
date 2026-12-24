# Final: buy moteus; keep Revision E on paper

**All three judges vote to buy moteus for the first joint and build no Revision E power stage now.** Still open: can moteus notice its own wrong current readings?

Written 2026-12-23. Numbers are our simulation or estimates; no hardware was tested.

**Terms.** *Monitor:* Revision E's second chip, which checks the drive. *Sum check:* a healthy motor's three phase currents add up to zero, so a large sum means a bad sensor. *Bad run:* not stopped, strayed unnoticed, or over 25 mm of extra hand travel.

## The vote

| Judge | First joint | Later joints |
|---|---|---|
| [First](drive-bought-or-reve-VERDICT.md) | moteus, high confidence | moteus, medium |
| [Second](drive-bought-or-reve-VERDICT2.md) | moteus, 95% | 60% that it can match Revision E |
| Third (this page) | moteus, high | moteus, medium |

I first credited Revision E's lead to second sensors, which was partly wrong. Of its 52 wins, 24 came with an alarm that needs no second sensor, and 17 needed one ([test review](../tests/reveinjoint-REVIEW.md)).

## Why

- **The lead is flattered.** Bad runs were 20 of 640 against 66, at 0.04 A of reading noise. At 0.09 A the monitor stopped 5 of 7 healthy machines ([same joint](../../topics/REVEINJOINT.md)). Revision E's own stage is estimated at 0.104 A ([electronics](../evboard/REPORT.md)).
- **The scored moteus lacked our sum check.** It reads all three currents (`bldc_servo.cc:1019-1021`), but the joint [left that patch out](../../../../independent/commercial/joint/SPEC.md).
- **Buying takes less work:** about 1,900 hours to a tested arm, against 4,400 ([schedule](../../topics/SCHEDULE.md)).

## Conditions

1. No loaded joint until our firmware is [cleared](../../topics/PATCHREVIEW.md). Today it is not.
2. Stop boards stay, with either drive.
3. The reset pin or supply cut must first stop a bare moteus.

## Where the judges differ

- **How far the sum check goes.** Bad current sensor runs should fall from 26 of 40 to 8–12 (first judge) or 8–11 (second). Both by hand.
- **What comes next.** The first tries second sensors only if the sum check fails; the second tests both together. I side with the second: the sum misses all three sensors reading low together, about 8 runs.
- **My addition: 6 A needs sensors zeroed again when warm.** Without it, 1 healthy arm in 313 could trip at 6 A, and 1 in 20,000 at 8 A ([false stops](../../topics/FALSESTOP.md)). By hand formula, 8 A finds the same faults slightly later ([more watching](../../topics/WATCHMORE.md)).

## What to do now

1. Correct WHERE-CUSTOM.md, which says a firmware rule "cannot see" a dead current sensor.
2. Repair the self-check patch; confirm it fits the control step. With other added rules a step takes 4,561 cycles against 4,250 at 20 kHz ([patches](../patches/SECOND.md)).
3. Run the card below, on the main case for custom.
4. On hardware, test the reset pin first, with no motor.

## Cheapest evidence that would reverse this

**On the bench:** neither the reset pin nor the supply cut stops a moteus. Even then, try a changed open board first.

**Experiment card**
- **Question:** what does each layer add on wrong current readings?
- **Method:** same faults, fresh machines, each board's own noise. Compare moteus; with the sum check at 6 and 8 A; with second sensors too; and Revision E with a repaired monitor at 3 A.
- **Expected by hand:** 26, then 8–12, then about 2 bad runs of 40. Revision E: unknown.
- **Would change our minds:** moteus with second sensors stays above 10, while Revision E stays under 5 and stops at most 1 of 14 healthy machines.
- **Load:** heavy. **Priority:** high.
