# Verdict: buy moteus, and give it back the current check we left out

**Buy the open drive for the first joint. Keep Revision E as a written design and build none of it.**

- **First joint: high confidence.** Both sides agree.
- **All 24 joints: medium confidence.** One real gap, wrong current readings, is still open.

Judged 2026-12-23 from [side A](drive-bought-or-reve-A.md), [side B](drive-bought-or-reve-B.md) and their sources. Nothing was run. Project numbers are simulation or estimates.

**Terms.** *Monitor:* Revision E's second chip, which checks the drive against extra sensors. *Bad run:* not stopped, strayed unnoticed, or over 25 mm of extra hand travel. *Sum check:* three healthy motor currents add to zero, so a large sum means a bad sensor.

## What decided it

**1. Revision E's lead comes from a monitor that is not usable yet.**
- Value: 20 bad runs of 640, against 66 for moteus. Without the monitor, Revision E had 84.
- Those 20 assume 0.04 A of reading noise. Its own stage is estimated at 0.104 A. At 0.09 A the monitor stopped 5 of 7 healthy machines.
- Source: [same joint](../../topics/REVEINJOINT.md); [electronics](../evboard/REPORT.md), finding 5.
- Type: our simulation; estimate. Confidence: medium. This is a first scoring; I found no stored fault table from the repeat.
- Affects: `docs/rev-e/MONITOR.md`.

**2. The scored moteus lacked our own sum check. Neither side says so.**
- moteus measures all three motor currents (`bldc_servo.cc:1019-1021`). Our self-check patch adds them up (`ext_supervisor.patch:138`).
- The virtual joint [leaves that patch out](../../../../independent/commercial/joint/SPEC.md). [Review](../../topics/PATCHREVIEW.md) found a bug with angle sensors finer than 65,536 steps. This joint's has 16,384.
- Value: an earlier study included it, at a 6 A limit. A current reading zero was stopped in 19 of 20 runs on moteus and 20 of 20 on Revision E. For a stuck reading it was 18 and 17.
- Source: [stop checks](../../topics/GUARDPACK.md).
- Type: code reading; our simulation. Confidence: high that it was missing, medium that it closes the gap. It used fast moves and few machines.
- So side B's claim that moteus needs custom sensing hardware is unproven.
- Affects: REVEINJOINT.md, WHERE-CUSTOM.md.

**3. Buying takes far less work.**
- Value: 1,900 hours to a tested two-joint arm, against 4,400. Both include stop boards.
- Source: [schedule](../../topics/SCHEDULE.md).
- Type: estimate. Confidence: medium for the order, low for the hours.
- Affects: RECOMMENDATION.md.

## Where side B is right

- The bought route is unfinished too. Its stop uses an untested reset pin, and no firmware addition is cleared for a loaded joint.
- moteus needs a 6 A sum limit; Revision E passed at 3 A. The check misses small errors, and errors that all three sensors share.

## The cheapest evidence that would reverse this

**Experiment card**
- **Question:** with its sum check, does moteus come close to Revision E on wrong current readings?
- **Why:** this is the main argument left for a custom drive.
- **Method:** repair the self-check and add it to the virtual joint at 6 A. Repeat the five current sensor faults and healthy work on fresh machines, with the maker's 0.36 A noise. Give Revision E 0.104 A and a repaired monitor.
- **Expected by hand:** the 26 bad runs of 40 were 8 dead, 8 reading too little, 6 drifting and 4 stuck. If all three sensors read low by the same share, the sum stays zero. So those 8 remain, and I expect 8 to 12.
- **Would change our minds:** over 15 bad on moteus, with Revision E under 5 and stopping at most 1 of 14 healthy machines. Then try second sensors beside moteus before a custom drive.
- **Load, priority:** heavy; high.

**On hardware:** if the reset pin fails to turn off a bare moteus board, try the supply cut, then a changed copy of the open board, before Revision E.

## What to do now

1. Keep the main advice. Correct "a firmware rule cannot see it" in WHERE-CUSTOM.md.
2. Repair the self-check, confirm it fits the control step's time limit, then run the card.
3. Publish the repeated fault table before quoting 66 against 20 again.
4. On hardware, test the reset pin first, with no motor.
