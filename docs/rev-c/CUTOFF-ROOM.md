# Faster shutdown can save storage at ordinary joint speed

**Keep the independent voltage cutoff. Aim to establish 5 µs or less from the specified late voltage to the last switch off.** That trial value leaves the nine-cell heavy drive just 0.04 V inside the original 50 V screen at a 43.5 V trip. A refined bound gives 0.44 V. Ten microseconds misses both checks. Neither calculation covers all real disturbances.

## Joint speed changes what passive storage can do

The [sensitivity study](INFLUENCE.md) identified the late trip, remaining storage and externally forced speed as important. This comparison keeps the 12 to 1 heavy drive at the same 72 A fault bound even though it asks for 40 A during its intended peak motion. No extra current or charge enters after the switches turn off.

| Late threshold | Delay | Joint speed | Active capacitors | Original bound | Combined bound |
|---|---:|---:|---:|---:|---:|
| 42.5 V | 5 µs | 12 rad/s | 6 | 49.12 V | 48.72 V |
| 43.5 V | 5 µs | 12 rad/s | 6 | 49.96 V | 49.56 V |
| 43.5 V | 10 µs | 12 rad/s | 6 | 50.49 V | 50.09 V |
| 43.5 V | 10 µs | 12 rad/s | 7 | 49.57 V | 49.22 V |
| 43.5 V | 10 µs | 24 rad/s | 11 | 49.81 V | 49.59 V |

At the 43.5 V, 10 µs corner the refined speed ceilings are 11.53 rad/s with six, 16.14 with seven and 25.19 with eleven. At 12 rad/s the corresponding delay ceilings are 9.20, 18.40 and 54.13 µs. These are [model boundaries](../../revc/evidence/cutoff-margin.csv). They omit detection uncertainty before the stated trip, incoming cable energy, voltage across the capacitor bank's inductance, and the [individual transistor spikes](DAMPING.md).

At 48 rad/s the motor can generate about 58.5 V between two wires. This defeats the premise of the calculation. The [direct simulation](ISLAND.md) also found an overvoltage. Bound forced motion physically or provide and verify an energy path that works at the disconnected drive. A central resistor can be on the other side of the break.

## The 24-motor estimate changes by tens of dollars

The [inventory](../../revc/evidence/cutoff-inventory.csv) preserves the original method next to the refined estimate. Use the original counts until the extra assumptions are confirmed. Eight axes of each size use the same 150 µF ZS family here.

| Nine cells and 12 to 1 | Original per light / arm / heavy | Components | Indexed price | Refined count |
|---|---:|---:|---:|---:|
| Original 42.5 V and 5 µs | 2 / 6 / 6 | 112 | $222 | 104 |
| 43.5 V and 10 µs | 2 / 7 / 7 | 128 | $254 | 120 |
| 43.5 V and 1 µs | 2 / 6 / 6 | 112 | $222 | 112 |
| 43.5 V, 10 µs and twice the heavy joint speed | 2 / 7 / 11 | 160 | $317 | 152 |
| 43.5 V and 10 µs with a 46 V budget | 4 / 17 / 18 | 312 | $619 | 304 |

The extra 16 parts for the slower trip would weigh about 39 g before board area or assembly. One open capacitor per bank requires an additional 24 installed to preserve the same active count. The FS family has lower estimated cost but more volume and a much smaller peak allowance in some cases. ZL pricing remains missing. The [component assumptions](BUS-PULSES.md) include a 60 kHz adjustment, 25% extra current in the busiest of multiple parts and two separate 20% reductions in capacitance. The [unequal path test](SHARING.md) can exceed this assumption. No bank is qualified.

## Why the combined voltage estimate is lower

The [first bound](ISLAND.md) adds the largest voltage across the capacitor to the largest resistive drop. The two are related. Current flowing into the capacitor uses energy that would otherwise still be in the motor windings.

Let **U** be the upper capacitor voltage at switch-off including charge during delay. Let **E** be a bound on generated line voltage, **C** the capacitance, **R** the equivalent series resistance, **L** the constant per-phase inductance and **J** the upper initial winding energy. During passive rectification, let **v** be the instantaneous capacitor voltage, **H** the remaining winding energy and **i** the current entering the capacitor.

1. The motor supplies at most E times the charge transferred. As in the earlier calculation, this gives `(v − E)² + 2H/C ≤ (U − E)² + 2J/C`. The starting voltage must exceed E for the whole allowed interval.
2. With three wires and zero total phase current, the rectified current is the largest phase magnitude. For a given magnitude the least squared current in the other two phases occurs at equal division. This gives `i² ≤ 4H/(3L)`.
3. Maximize `v + Ri` under both inequalities. The Cauchy–Schwarz inequality bounds this by `E + sqrt(((U − E)² + 2J/C) × (1 + 2CR²/(3L)))`. Include the separate maximum during delay, `U + RI`, where **I** also bounds the active charging current. The smaller of the original and refined upper bounds remains an upper bound.
4. The squared expression under the root is convex in each of C and L with the other held fixed. Substituting `U = trip + I × delay/C` and `J = L × I²` leaves constant, linear and positive reciprocal terms. Check the four endpoints. Use 64–120% of nominal capacitance, twice the catalog resistance and 85–115% of the winding inductance plus 1 µH wiring. These are sensitivity ranges. The proof assumes each value stays constant during one event.

An actual terminal comparator can see a different voltage from the internal capacitor under load. The threshold here bounds the **capacitor** voltage when the delay starts. A circuit must account for that difference, filtering and reference errors before using this result. Other branches, a phase short, continuing powered rotation and a missing veto require different tests.

## The stored simulations support this refinement within their models

The [comparison](../../revc/evidence/cutoff-replay.csv) finds all 468 comparable passive simulations under the refined estimate within 1 µV of table rounding. The 29 comparable ngspice and Xyce pairs also stayed under it. The check allows 2 mV for numerical differences. Fifteen free-spinning starts including four solver pairs have a different initial condition and receive no comparison credit.

In 37 rows the original screen exceeded the budget while the revised one fit. Retain both outcomes. Reproduce with `python3 -B -m revc.cutoff_room`. The [regression tests](../../revc/test/test_cutoff_room.py) also maximize voltage over 100,001 charge states, test unequal phase currents, probe component intervals and exercise failed speed preconditions. [The manifest](../../revc/evidence/cutoff-room.json) identifies all input tables.
