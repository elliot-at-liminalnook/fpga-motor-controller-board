# The case for Revision E, against stopping at bought moteus drives

**Keep Revision E as the target for joints that must notice their own false readings.** With stop boards on both, it had 20 bad runs of 640, against 66 for moteus. The rival plan needs custom sensing hardware too, and nobody has simulated it.

This page argues one side on purpose, against [side A](drive-bought-or-reve-A.md). Written 2026-12-23. Project numbers are simulation or estimates; no hardware was tested.

**Terms.** *Monitor:* Revision E's second chip, which checks the drive against extra sensors. *Bad run:* not stopped, strayed unnoticed, or over 25 mm of extra hand travel.

## Side A, point by point

**1. "The drive does not decide whether the arm falls."** True only without stop boards, which nobody proposes.
- Value: with them, current sensor faults gave 26 bad runs of 40 on moteus and 0 of 40 on Revision E.
- Source: [same joint](../../topics/REVEINJOINT.md).
- Type: our simulation. Confidence: medium. With 8 machines the total could be luck.
- Affects: RECOMMENDATION.md.

**2. "With equal help, no gain."** That test removes Revision E's monitor but keeps our added voltage rule in moteus.
- Value: three weak-voltage rows give 16 of moteus's 34 wins and 1 of its 16 losses. Without them: 18 against 15.
- That rule stays off for first motor tests. With our added rules, a control step takes about 4,561 processor cycles; the deadline at 20 kHz is 4,250. Running at 15 kHz should cure that.
- Source: same page; [patch count](../patches/SECOND.md), change 8.
- Type: our simulation, hand sum. Confidence: medium.
- Affects: WHERE-CUSTOM.md.

**3. "The monitor is not usable."** Correct today. One cause looks repairable.
- Value: its current-sum rule trips at 0.293 A. At 3 A, Revision E's sensors gave no false trip in 400,000 draws. moteus needs 6 A.
- By hand: holding 17.3 N·m takes 17.3 ÷ (15 × 0.083) = 13.9 A. At standstill, a dead sensor hides from this rule at about 14% of motor angles with 3 A, and 28% with 6 A.
- Source: [false stops](../../topics/FALSESTOP.md); [logic](../evlogic/REPORT.md), finding 4.
- Type: our simulation, estimate. Confidence: medium. Not tested at 60 A.
- Affects: `docs/rev-e/MONITOR.md`.

**4. "Buying is ten times quicker to a first result."** Conceded. But that shows a turning motor, not a proven stop. Our stop boards take about 20 of the 33 months to a tested arm ([schedule](../../topics/SCHEDULE.md)).

**5. "Revision E is far from hardware."** Conceded. The stopped-clock gap has a proposed fix: a permission signal that must keep toggling, watched by an outside timer ([logic](../evlogic/REPORT.md)). Untested.

**6. "Other users find its faults."** Conceded. But they test the maker's program, not our additions.

**7. "Being wrong costs little."** Accepted for the first joint, not for dropping Revision E.
- Value: with free hours, if only Revision E's fix for weak wrong voltages works, it wins 53% of draws against 34%. If both fixes work, it loses, 28% to 53%.
- Source: [what-if study](../../topics/SHAKE.md).
- Type: shares of our guesses. Confidence: low.
- Affects: RECOMMENDATION.md.

## The alternative is custom hardware too

**Side A's second sensors and checking chip are another board to design.**
- Value: matching a $269 Revision E drive leaves $72 beside an x1. A full companion was put at $231, making the joint $1,365 against $1,204.
- Source: [price](../../../rev-e/PRICE.md).
- Type: estimate by Revision E's team. Confidence: low. A smaller companion could win.
- Affects: WHERE-CUSTOM.md.

**It cannot copy the monitor unchanged.** The maker's test file puts moteus's three-phase sum at about 0.62 A of noise, twice the 0.293 A limit.
- Source: `vendor/moteus/fw/test/simulation_fixture.h`, lines 192–201.
- Type: maker's code comment. Confidence: medium; it names no board.
- Affects: side A's experiment card.

## The two worst facts for my side

**1. The monitor stops healthy machines, and quieter boards may not save it.**
- The page says 7 of 14. Newer stored runs say 5 of 14. At 0.36 A of noise per reading, from that file, it stopped 98 of 98 healthy jobs ([code review](../code-studies/reveinjoint.md)).
- At 0.09 A it stopped 5 of 7 machines. Revision E's own stage is estimated at **0.104 A** ([electronics](../evboard/REPORT.md), finding 5).
- My 20 bad runs were scored at a flattering 0.04 A.

**2. It does not exist, and it costs far more work.**
- It has no schematic, and [all ten hardware gates](../../../rev-e/VERIFICATION.md) are open.
- A tested arm is estimated at 4,400 hours and 70 months, against 1,900 and 33 ([schedule](../../topics/SCHEDULE.md)).

## What I would do

**Buy one moteus for the first joint, and build no Revision E power stage yet.** Repair the monitor in simulation; let this card decide.

## Experiment card

- **Question:** does Revision E keep its lead with a usable monitor?
- **Why:** its lead assumed very quiet readings.
- **Method:** set the current-sum limit to 3 A plus a share of current, and correct winding resistance for temperature. Use 0.104 A noise, 0.6% sensor error and sensor delays. Add a moteus with the same second sensors.
- **Expected by hand:** noise in the averaged sum is 0.104 × √3 ÷ √12 = 0.05 A, far below 3 A.
- **Would change our minds:** over 1 of 14 healthy machines stopped, over 10 of 40 current sensor runs bad, or the moteus version within 5 bad runs. Then I would drop Revision E.
- **Load, priority:** heavy; high.
