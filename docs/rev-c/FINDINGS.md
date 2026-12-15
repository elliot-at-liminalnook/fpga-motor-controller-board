# Independent calculations support the placement choice and preserve the failures

**The energy, current and price rankings survived readback. The readback also exposed two timing labels that needed correction.** The [audit](../../revc/reconcile.py) reads 66,598 rows from 18 stored tables without running the original scoring or display code. It checks the interpretation of the simulation. It shares the simulated inputs, so agreement cannot validate the physical assumptions.

[Decision](DECISION.md) · [Input hashes and outcomes](../../revc/evidence/reconcile.json) · [Recalculated energy](../../revc/evidence/reconcile-motion.csv) · [Deliberately broken inputs](../../revc/test/test_reconcile.py)

**A separate audit found incompatible command formats.** The [timed queue](REACTION.md) takes too long to explain some recorded reactions. The [torque check](COMMAND-FIT.md) would reject even ordinary arm requests. Preserve both results when comparing architectures.

## Independent energy integration keeps the same winner

The 97 ms lift and return had the same ordering after integrating recorded input current at 26.1 V. The largest relative difference over all 12 movements was 0.482% after rounding upward. The difference between the two closest ordinary lifts exceeded 13% of the lower value.

| Drive location | Full calculation | Saved samples | Difference |
|---|---:|---:|---:|
| At the stationary shoulder | 7.9039 J | 7.9064 J | +0.032% |
| In the cabinet | 8.9460 J | 8.9507 J | +0.052% |
| At each motor | 14.3783 J | 14.3860 J | +0.053% |

Add the signed supply currents of the two controllers. Multiply by the supply voltage and integrate between consecutive frame midpoints using straight lines. Include half a frame at each end. For example, 3 A for 0.30 ms gives 0.02349 J. The check allows 1% for missing intermediate samples. It preserves a 45.03% saving against the motor-mounted arm. The [mechanical inventory](ROUTED-ARM.md) accounts for the 761 g moving mass difference.

The [fast lift](decision.html#motion/local_fast) issues a stop in the update ending at 26.60 ms. It still shows a driven shoulder because enable was sampled at the start of that update. The stop applies to the next pulse group. The first saved disabled frame ends at 26.80 ms. The viewer now identifies these events separately and checks that the drive stays off. The 0.20 ms gap in the saved points cannot measure stop latency.

## Force and position have different time labels

The [fast contact](PROGRESS.md) has a frame peak of 73.028 N at 92.30 ms. With 2.890904 mm of compression and a 25 N/mm wall, the retreating hand ends that frame at 72.273 N. Using only the end position understated the peak by 0.756 N. One [stiffer encounter](APPROACH.md) differed by 1.225 N. The viewer now labels the peak window.

The audit fits a cubic curve between two available hand positions using both vertical speeds. It evaluates 13 evenly spaced instants in the final 50 µs, adds spring force and damping during approach, then takes the maximum. This checks 36,129 intervals in 29 traces. The largest remaining difference was 0.00170 N rounded upward. The 0.005 N tolerance is one tenth of a sensor step. The check does not bound true contact stiffness or identify an object.

## A lower simulated peak can still lose the fault margin

Recomputing the delay allowance from the [trip data](ARM-TRIP.md) preserves a crucial distinction. At 440 ns, a latest modeled threshold of 69.4657 A plus 5.6994 A per microsecond for 0.440 µs gives 71.9734 A. At 790 ns the same calculation gives 73.9682 A. The worst trajectory reached only 71.4671 A at that longer delay. Do not rely on the smaller observed peak. The upper calculation itself depends on winding inductance, supply and failure assumptions.

- [Precision](HOT-PATH.md) uses winding current independently of the controller reading. Under the hot switching model, only 21 of 48 small requests met the proposed limit and two reversed sign. Retiming brought the 48 back inside the limit with at most 7.582 mA mean error. This covers a particular set of delays.
- [Power interruption](CUT-SCAN.md) preserves the maximum and time of each of 14 metrics across 14 groups. Every group has 1,068 cuts over the stroke. For 58 exact starting states, replay changed hand travel by at most 0.074 mm. Changing the integration step before the cut moved one [broken-shaft case](ARM-LOSS.md) by 1.826 mm. That separate 1 mm check remains unresolved.
- [Supply allocation](FULL-OUTPUT.md) allows one 60 A demand with seven other heavy drives moving at 20 A in this example. Two need 168.5 A against the 142.5 A budget. Even without a burst, moving all eight heavy joints at 30 A needs a reservation of 161.5 A. The separate electrical solution estimates 154.27 A. A drive rating cannot determine the available simultaneous output.
- [Installed cost](INSTALLED-CHOICE.md) recovers the hypothetical $100,000 at 57 robots. The audit checks all 1,800 price comparisons, counts each adapter once and recomputes the price at which buying ties. With separate 24-axis supplies, two of nine demands fit the combined budget but overload one side.

## Reproduce the readback

Run `python3 -B -m revc.reconcile` and `python3 -B -m unittest revc.test.test_reconcile`. Run the [full suite](../../revc/README.md) separately for the original controller, circuit and motor calculations.

The checks use the 0.001 mm displacement and 0.00005 mm height tolerances of the [interactive review](REVIEW.md). Rounded current calculations allow 0.000003 A for the threshold and 0.00001 mA for precision errors. Rounded installation totals allow $0.002 per unit and $0.11 per order when adding displayed prices for up to 100 robots. These are arithmetic checks. Quoted parts, manufacturing variation, measurement error and task uncertainty are much larger open questions.
