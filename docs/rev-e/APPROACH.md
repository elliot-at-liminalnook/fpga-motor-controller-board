# Slow down before contact and reserve mechanical travel

**A soft tip bought about a twelvefold reduction in the worst peak on the slow scan. The same tip ran out of travel in half the fast collisions.** Keep approach speed, mechanical travel and authorized response together in the application profile. The drive should refuse a proposal outside that profile. Neither a sensor's reading nor a fast shutdown can remove energy the arm has already acquired.

## The approach matters before electronics can react

On the [two-axis test arm](REACTION.md), place an unexpected wall 12, 24 or 36 mm into the motion. Use both 25 and 100 N/mm walls. The table gives the highest simulated force in newtons over those six cases, followed by completed scans. A completion requires reported physical contact, no trip or bottoming out and at most 1 N throughout the final 5 ms. This screens first contact, not safety or sustained force regulation.

| Programmed traverse | Direct | 5 N/mm, 1 mm travel | 5 N/mm, 3 mm | 2 N/mm, 6 mm |
|---|---:|---:|---:|---:|
| 97 ms | 189.68 · 2/6 | 149.87 · 2/6 | 110.96 · 2/6 | 37.26 · 2/6 |
| 212 ms | 49.49 · 4/6 | 5.19 · 0/6 | 5.19 · 0/6 | 4.04 · 0/6 |
| 340 ms | 29.34 · 6/6 | 3.12 · 6/6 | 3.12 · 6/6 | 2.39 · 6/6 |

A lower-force motion can still be a worse choice. **All 18 intermediate approaches with a spring tripped.** [The motor and joint angles separated as the controller pulled back](RETREAT.md). This is exactly the kind of interaction a simulation with only a tip and a perfect torque source misses.

## A spring has a finite energy budget

The tip stores half the stiffness times the square of its deflection. A 2 N/mm spring at 6 mm can store 36 mJ and applies 12 N before the mechanical stop. At 24 mm the fast approach brings about 292 mJ. The intermediate motion brings 24 mJ and the slow one about 8.4 mJ. These scales use about 1.20 kg of effective normal mass. It is the inertia that a brief push at the end feels in that direction.

For a check independent of the contact integration, project the inverse two-joint inertia through the normal position derivative and invert the scalar. Multiply by half the approach speed squared. Share that energy between two massless series springs until travel runs out, then charge only the wall with additional energy. At 24 mm on the 100 N/mm wall this undamped, locked-transmission scale predicts about 226 N for the fast approach and 5.73 N for the slow approach. The actual flexible simulation gives 32.64 and 2.33 N. Shaft motion, dissipation, active torque and shutdown contribute. This scale cannot serve as a force bound.

The [simulation](../../reve/lab/compliance_job.py) adds one parallel dashpot acting on total closing speed during contact. Independently reconstruct each spring's stored energy from penetration and travel. Across 72 histories, the largest reported frame energy mismatch is 0.047 mJ or less. Doubling subdivisions changed 2.31743 to 2.31798 N in one slow example. Neither test validates the contact law.

## The assumed damping decided whether a real contact was believed

In the [challenge](PAD-TEST.md), the compliant tip at 24 mm and 0.12 m/s finished on both walls at 18 and 30 N·s/m. At 18, damping alone supplies about 2.16 N at first touch. At 0, 5 or 12, the elbow detected a load before the hand reached 2 N. All six failed. A real spring, wall and load cell can have their own masses, lags, creep and friction. Retain these failures until the physical stack is identified.

At 18 N·s/m on the softer wall the controller tolerated a **known** added 250 g. Delaying the hand by 1.5 ms and silencing it both triggered a stop. Extra shaft play and lower shaft stiffness also stopped the motion even with both indications. These are synthetic perturbations. [Separate the causes](RETREAT.md) before changing hardware.

[Plan](APPROACH-TEST.md) · [72 runs](../../reve/evidence/compliance-cases.csv) · [Results by speed](../../reve/evidence/compliance-groups.csv) · [48 challenges](../../reve/evidence/pad-cases.csv) · [Verification records](../../reve/evidence/compliance.json)
