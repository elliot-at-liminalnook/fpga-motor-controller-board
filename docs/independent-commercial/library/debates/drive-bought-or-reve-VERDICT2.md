# Second verdict: buy moteus, and try a current check in firmware before second sensors

**Side A wins. Keep Revision E on paper.** Both sides overrate second sensors: nearly half of Revision E's wins came with a check of the drive's own current readings.

Judged 2026-12-23 from [B](drive-bought-or-reve-B.md), then [A](drive-bought-or-reve-A.md); first verdict unopened. Results are our simulation or estimates; no hardware was tested.

**Terms.** *Monitor:* Revision E's second chip, which checks the drive. *Sum check:* a healthy motor's three phase currents add up to zero. *Bad run:* not stopped, strayed unnoticed, or over 25 mm of extra hand travel.

## How sure (my judgement)

- Buy moteus for the first joint: 95%. Both sides agree.
- Build no Revision E power stage now: 90%.
- A bought drive can match Revision E's fault noticing: 60%. Never run.

## Deciding facts

**1. Much of Revision E's lead needs no extra sensor.**
- Of its 52 wins, 24 came where the sum check spoke, and 17 needed a second sensor ([test review](../tests/reveinjoint-REVIEW.md), hole 1). Not recounted by me.
- Code checked: the sum uses the drive's own readings (`inspect.h`, commit `00001f2e`). moteus reads three currents too (`fw/bldc_servo.cc:1019-1021`).
- A is wrong that firmware rules "cannot see a dead sensor".

**2. A coarse sum check may recover much of it on moteus.**
- By a hand formula, a 6 A limit finds a dead sensor in 8 of 8 runs, a drifting one in 8, a stuck one in 5, and "all read too little" in 0 ([WATCHMORE](../../topics/WATCHMORE.md)).
- My estimate: 26 bad current sensor runs of 40 fall to about 8 to 11.
- Confidence: low. Finding is not stopping, and our patch needs repair.

**3. Revision E's lead was scored at unusually quiet readings.**
- It used 0.04 A of noise per reading. In newer stored runs, the monitor stopped 96 of 98 healthy jobs at 0.145 A and 98 of 98 at 0.36 A. moteus stopped 2 of 98 at each (my text count).
- All those alarms were the sum check, at 0.293 A.
- Revision E's own stage is estimated at [0.104 A](../evboard/REPORT.md); not run.
- B's 3 A limit is untested.

**4. One result must be repeated.** "What the monitor adds", 60 better and 12 worse, was the only comparison clearer than luck. A modelling error affects about 86 of its 640 runs, in an unknown direction ([review](../code-studies/reveinjoint-REVIEW.md), bug 2). The 66 against 20 is not affected.

**5. Revision E costs far more work.** A tested arm is estimated at 4,400 hours against 1,900 ([schedule](../../topics/SCHEDULE.md)). [All ten hardware gates](../../../rev-e/VERIFICATION.md) are open.

## What B gets right

- A's companion board is also custom and unsimulated. A full one (estimated $231) removes the price advantage.
- Our firmware additions are [not cleared for a loaded joint](../../topics/PATCHREVIEW.md).

## What would reverse it

- **Towards Revision E:** on the bench, neither the reset pin nor the supply cut stops a moteus. Or, in the run below, moteus with second sensors stays above 10 bad runs of 40, while a repaired monitor stops at most 1 of 14 healthy machines.
- **Away from it for good:** moteus with the sum check comes within 5 bad runs of Revision E overall.

## Experiment card

- **Question:** what does each layer add?
- **Method:** same faults, fresh machines, each board's own noise. Compare moteus; with a 6 A sum check; with second sensors as well; and Revision E with a 3 A limit.
- **Expected by hand:** 26, about 8 to 11, then about 2 bad runs of 40. Revision E: unknown.
- **Would change our minds:** the limits above. **Load:** heavy. **Priority:** high.
