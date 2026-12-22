# The gearbox helps the drive and loads the foot

**Keep the 12:1 electrical candidate, but require a contact model when choosing the gear.** At the faster landing speed, 28 of 32 runs settled. Only two also avoided the force warning. The [foot investigation](TOUCHDOWN.md) asks how to recover the lost performance.

## A current limit cannot promise a gentle impact

At 1.2 m/s the 12:1 model crossed the 327.54 N warning **before** any positive request on 28/32 runs. In 19/32 the absolute peak also came that early. At 0.6 m/s only 2/32 crossed the warning. This explains why a stronger or faster controller alone can disappoint.

| Ratio and current cap | Worst ground force at 1.2 m/s | Settled out of 32 | Possible early electrical trip | Settled, no warning or electrical conflict |
|---|---:|---:|---:|---:|
| 8 · 47.25 A | 469 N | 28 | 32 | 0 |
| 8 · 31.50 A | 469 N | 0 | 0 | 0 |
| 12 · 31.50 A | 629 N | 28 | 0 | 2 |
| 14 · 27.00 A | 699 N | 28 | 0 | 2 |

The first, third and fourth rows have the same nominal geared torque. The second asks what happens if software simply reduces current. Thirty of those 32 crossed the mechanism travel stop. The other two lost valid feedback. Across all 64 trials including the slower speed, none of the 8:1 high-current trajectories avoided the proposed 42.074 A early threshold. We count possible trips and replay the underlying motion to measure consequences. A live veto would interrupt that motion.

The [256 cases](../../reve/evidence/flight-cases.csv.gz) pair 16 unseen assemblies at two speeds with ordinary winding variation and the same mechanisms at 55% inductance. The [prior study](LAND.md) used silicon and a fixed supply. This [test](FLIGHT-TEST.md) connects the [candidate drive](LEVER.md) to a live 42 V source branch capable of receiving energy. At each 50 µs decision the motor follows the two-body model. The controller sees past encoder samples and delayed compression. It keeps the 8 A command increment and runs three pulse periods per decision.

## A pencil calculation explains the first peak

Let the body mass be M, foot mass f and the rotor's inertia referred to the foot j = J × (ratio / lever)². If the leg does no work, the foot initially behaves like a mass

**m = f + Mj / (M + j)**.

That is the inverse of the acceleration produced at the foot by one newton. Energy balance at compression on an undamped floor of stiffness k gives a peak force of mg + √((mg)² + mkv²), with v the speed at first contact. For the fast 12:1 trials, median absolute relative error was about 10% for either inductance population. Use this for screening. Rebound, damping, later motor effort and energy absorption decide success.

In [the paired summary](../../reve/evidence/flight-summary.csv), the fast 12:1 ordinary trials averaged 5.11 J of copper heating over 400 ms. The bridge area model records switching heat without loading the supply with it. The rigid rack has viscous losses and no free play. The energy discrepancy from coupling at 50 µs summed in absolute value to under 0.92 mJ per run. Ground friction, lateral stability, joint limits beyond this stroke, passive support and a real gearbox remain open.

[Selected traces](../../reve/evidence/flight-signals.csv.gz) · [Source and result hashes](../../reve/evidence/flight.json)
