# Second verdict: supply switches per joint or per leg

*2026-12-23. Second judge. Reading and hand sums; nothing measured. Project numbers are simulation or estimates.*

**One fast switch per leg loses. Do not build twelve joint switches now either.** Brake and reset a bad joint. Plan two supply branches per leg. If drives prove to short the battery often, fit switches at the 12 leg joints.

**Words.** *Reset*: a wire that turns the drive's transistors off. *Trip*: a switch opening on overcurrent.

## How sure

- **No joint switches now:** high. Both sides and the [review](../switch/SECOND.md) agree.
- **One switch per leg is the worst of the three:** medium to high.
- **Joint switches beat two branches per leg:** low. 5 against 9 falls in 39 may be chance.

## Deciding facts

1. **The fall counts do not argue for joint switches.** In `plant.cpp` the bad joint is off at 3.5 or 12 ms, before its cut at 13 or 21 ms. Code reading, high.
2. **They do argue against cutting a whole leg.** With a foot in the air, 23 of 39 robots fell with one branch per limb, 9 with two per leg ([ROBOTSTOP](../../topics/ROBOTSTOP.md)). Other faults stood in for a short. Simulation, medium.
3. **"Open the leg late" is weaker than side B says.** Its 18 A, 34 A at worst, count only part of the motor current. The [leg-study review](../code-studies/wholeleg-REVIEW.md) estimates 97 A where the board's rule just trips, and up to about 120 A unseen. The motor's maker allows 80 A for 3 s. A one-second wait is not shown safe. Estimate, medium.
4. **A battery short cannot wait.** A leg switch must then drop six joints at once. Reasoning, high.
5. **The leg switch as drawn does not fit.** Four heavy joints could draw 4 × 41 = 164 A; it may trip from 140 A. Estimate, high.
6. **Neighbours feed a shorted drive behind a shared switch:** 212 A at 12 rad/s, 110 A at 6 ([LATEST](../../topics/LATEST.md)). Two branches only reduce this. Simulation, medium.

## Points that decide less than claimed

- **Cable shorts, side B's best point.** It holds if joints share a cable. With switches at the hip and a cable per joint, joint switches would cover them too. My reasoning, not priced.
- **26 ms of stored energy.** It matters when a healthy joint is cut by mistake. A shorted drive is lost in every layout.
- **False openings.** 0.33 against 0.89–1.0 rests on one fall in 36.
- **The driver chip.** TI allows 60 V/µs (SLUSEE5E p. 7, reopened); we simulate 196 or more. This blocks every layout.

## What to do

- Joint fault: brake, reset, keep the branch on.
- Split each leg: three hip joints; knee with ankle. Fuse each branch.
- Measure current per drive.
- Repeat the leg runs storing the whole motor current, then set the wait.

## What would reverse it

| Result | New decision |
|---|---|
| Drive shorts are common, and joint switches keep neighbours above moteus's 10 V minimum | Joint switches on the legs |
| Falsely cutting one healthy joint fells over 8% of robots | No joint switches |
| Late leg cuts fell no more robots, the motor stays under 80 A, and cable shorts far outnumber drive shorts | One larger switch per leg |

**Next step:** a circuit model of one shorted drive, then one shorted cable, in all three layouts (light load).

**Not checked:** side A's industry note. I found no rate for drive or cable shorts, and did no web search.
