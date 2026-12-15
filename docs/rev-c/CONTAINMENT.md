# Keep cooperating supports on different feeds and gateways

**Assign the joints that must support each other before choosing their wiring.** A motor card per joint can still lose four motors together if the permission port fails. Assigning the partner to a different group removes that particular shared failure. Splitting the power and command systems helps with larger outages and can leave capacity unused. Keep a mechanical way to carry the load through all of these failures.

## A loss of new commands differs from immediate loss of torque

The [interruption model](../../revc/containment.py) enumerates open paths or failed services in the [12 candidate arrangements](../../revc/population.py). A command path failure prevents new coordinated commands. The local drive may still execute its bounded loss-of-link response. Loss of a power or permission path removes powered torque. Both make the joint unavailable for fresh coordinated motion. A sensor fault, short, bypassed cutoff or disturbance that propagates outside the assumed path can be worse.

| Single service lost | Directly affected in the 24-motor example | What must remain independent |
|---|---:|---|
| Individual drive or contained branch | 1 motor | Shared supply, sensing and stop wiring |
| Paired controller logic | 2 motors | Support for both |
| Gateway for four local controllers | 4 command paths | Local timeouts and load responses |
| Regional feed or permission port | 4 powered motors | Support and other regions' isolation |
| First connection of one EtherCAT line | Up to 24 command paths | Local behavior at every station |
| First connection of one of two lines | Up to 12 command paths | The other line and both local controllers |
| One supply path or its supervisor | 24 motors with one source, 12 with two | Mechanical support and the other supply |
| Common stop | 24 motors | Support without motor torque |
| Planner | 24 command paths | Local expiry, power limits and support |

The [network comparison](FLEET.md) credits no cable redundancy. A line break can interrupt each downstream station. The upstream stations may also lose coordinated service if the line controller rejects a partial exchange. The local serial case assumes loss of all four commands after a stuck shared wire. A short in a shared power stage must still prove that isolation and selective interruption work.

## The same components give different results when the assignment changes

The example gives eight arm and eight heavy joints one partner apiece, for eight pairs in total. Finger drives use no support pairs in this test. Each block of twelve motor slots has four arm, four heavy and four finger jobs. For each job size, the neighboring assignment pairs consecutive entries. The separated assignment pairs each slot with the corresponding job halfway around the list. These are synthetic arrangements. A real robot needs a posture-specific list of combinations it cannot afford to lose.

In the regional case, of six four-motor groups, two contain both members of a pair under the neighboring assignment. With the separated assignment **none** do. Giving every drive a separate power wire still leaves shared permission and data ports. Moving to paired programmable logic removes the four-way local serial link and introduces a shared controller for two motors.

The [192 comparisons](../../revc/evidence/containment-groups.csv) examine both power and coordinated service. The table counts distinct sets of joints affected, once each even if different parts can produce the same loss. It excludes the global stop and planner, which affect every arrangement.

| 24-motor regional system | Single losses removing both partners | Distinct two-loss combinations removing both |
|---|---:|---:|
| One supply, neighbors | 3 of 31 | 72 of 418 |
| One supply, separated | 1 of 31 | 28 of 418 |
| Two independent sections, neighbors | 4 of 32 | 104 of 450 |
| Two independent sections, separated | 0 of 32 | 50 of 450 |

These numbers are not probabilities. Two-loss entries are distinct unions of two different single loss sets, including outcomes reachable with just one failure. A zero in the first column depends on the assumed independence. A shared charger, rail, cable route, enclosure, cooling path, software defect or common sensor calibration could violate it. The [component breakdown](../../revc/evidence/containment-losses.csv) retains the global losses and shows how many motors and loaded joints share each service. Keeping one partner available does not prove that the robot can balance.

## Splitting a small power budget strands current

The [nine-cell comparison](RAIL-CHOICE.md) repeats with two independently protected 12-motor systems. Each reserves 5% of 75 A. The same motors do the same work with the same 12 to 1 heavy reduction. All joints start moving at their ordinary load. Two request an increase from 20 A to 40 A of phase current.

| Supply arrangement | Usable source current | Required per busiest section | Authorized phase current per urgent motor |
|---|---:|---:|---:|
| One pool | 142.5 A | 133.25 A | 40 A |
| Two sections, one urgent motor on each | 71.25 A each | 66.875 A | 40 A |
| Two sections, both urgent motors on one | 71.25 A each | 79.75 A | 33.33 A |

One section has 17.25 A unused when both boosts go to its neighbor. Preserving separation means that the supervisor cannot transfer that capacity by changing the numbers in a command. For the 8 to 1 version, the corresponding phase current limits are 52, 51 and 41 A. The [72 trials](../../revc/evidence/containment-power.csv) also cover 48 motors at 300 A and the purchased option. Branch measurements, response time and [atomic reservation changes](RESERVATIONS.md) remain required in every case.

Using the [installation budget](ECONOMICS.md), two independent 12-motor sections add $561 and 1.766 kg for another set of main terminations, supervision, main control, energy sink, switch and host port. Recomputing the copper saves $3.91 and 50 g. Net change is about **$557 and 1.72 kg** before the cost or mass of changing the energy source, host interfaces or structure. Ordinary input power increases by 10.35 W. The 48-motor base already pays for two main control and dissipation allowances. The corresponding increment is $199 and 0.49 kg before source changes. Neither arrangement proves battery independence, fuse selectivity, controller restart, thermal capacity or load support.

Reproduce with `python3 -B -m revc.containment`. [Independent set operations and current checks](../../revc/test/test_containment.py) check assignment, single and paired interruptions, link and drive distinctions and the extra load on each supply. [The manifest](../../revc/evidence/containment.json) identifies the trial inputs and tables.
