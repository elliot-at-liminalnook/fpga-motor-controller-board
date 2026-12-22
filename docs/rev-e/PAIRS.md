# Start with short connections and review the whole source

**The same motor command worked in every nominal short installation, then missed in 15 of 16 with just 0.3 V less supply.** Splitting the motors across two independent sources recovered all 16 at the lower voltage. First try to shorten the connections and specify voltage *at the loaded drive*. Treat these as installation constraints on a difficult motion. A 42 V label is inadequate.

[Baseline assumptions](QUARTET.md) · [Substitution test](CATALOG-TEST.md) · [Confirmation test](PAIRS-TEST.md) · [Source model](HUB.md) · [Cost basis](PRICE.md)

## Adding the actual proposed feed changes the verdict

Each simulated M8325s turns ten times per joint turn. A dynamometer imposes the speed. The host asks each of four motors for 38.4 N·m before gearbox losses at 24 rad/s for 10 ms and −19.2 N·m for 30 ms. Use measured generator calibration, the [quarter correction](BEAT.md), at most 8 A change per 50 µs and the [common power model](HUB.md). The plant scores gear-scaled shaft torque starting 2 ms into each effort. No load sensor closes this test.

A 42 V source with 10 mΩ common resistance and a standard branch passed the original 40 V floor in four of four matched gallium nitride groups, minimum 40.056 V. Changing just the feed moved that to **zero of four** and 39.755 V. Compare the old four 220 µF parts against [four 150 µF parts](REPLACEMENT.md) at minimum capacitance, 480 µF, 3.5 mΩ effective series resistance and 8 mΩ extra in series ahead of the capacitors. The 2.2 µH choke contributes another 2.05 mΩ in both designs.

At 5 mΩ common, the three bridge models each cleared four of four at 40 V and **zero** at the proposed 40.4 V floor. Minimums were 40.200 V discrete gallium nitride, 40.174 V silicon and 40.176 V integrated gallium nitride. For a small set of comparative changes neither adding a capacitor, reducing effort at 10 mΩ to 31.5 N·m nor correcting half the torque error rescued the new floor. Hold the [integrated device](HOT.md) separately for duty and thermal evidence.

## Test the same 32 new motors on each route

**Short leads recovered more voltage than changing the switching technology.** Standard branches add 20 mΩ and 0.5 µH each. Short branches add 5 mΩ and 0.03 µH each. These are installed loop assumptions including return. The common source adds 5 mΩ unless stated. Each entry counts coordinated passes out of eight groups, all four motors required. G means discrete gallium nitride and S means silicon, both with the original assumed timings. Check the [revised timing](GATES.md) before choosing either.

| Supply and leads | G passes | S passes | Lowest G / S, V |
|---|---:|---:|---:|
| 42 V, standard | 0 | 0 | 40.080 / 40.049 |
| Two independent 42 V sources, standard | 7 | 7 | 40.309 / 40.281 |
| 42 V, short | 8 | 8 | 40.452 / 40.428 |
| Two independent 42 V sources, short | 8 | 8 | 40.767 / 40.740 |
| 41.7 V, short | 1 | 0 | 40.143 / 40.118 |
| Two independent 41.7 V sources, short | 8 | 8 | 40.460 / 40.433 |
| 42 V at 10 mΩ, short | 0 | 0 | 39.937 / 39.903 |
| Two independent 42 V sources at 10 mΩ each, short | 8 | 8 | 40.545 / 40.514 |
| 42 V, short, 70% capacitance and double capacitor resistance | 8 | 8 | 40.490 / 40.472 |

In the 42 V short common case source peaks reached 114.67 A and 116.56 A. A roughly 3.69 kW shaft demand leaves little extra at that source. Torque error stayed below 0.4% on the two nominal short routes, even though the feed margin on one fell to 28 mV. The aged capacitor result can reflect damping. Its temperature, pulse life and open-device behavior remain unknown.

Preserve the original torque, speed, current, 47 V upper, 120 A source, brake and repetition checks. Include the 40.4 V proposed floor, 35.48 A maximum branch magnitude, 30 A choke root mean square during settled push and [56.884 A earliest phase trip](FORCED.md). These are simultaneous feasibility checks. Trips did not stop the ordinary controller at the proposed levels. The 41.7 V challenge extended the source domain, local initial voltage and brake reference together. The shared simulation replaces the imposed rail with each computed terminal every switching cycle. Reducing the 0.5 µs common integration step to 0.125 µs changed no decision over ten repeats. Maximum differences were below 11 mV and 11 mA.

## Avoid charging every builder for another battery

Each pair gained its own full source, including another 800 µF and another front end. That adds **$725 and 4.76 kg per four drives** at the inherited battery, protection and terminal allowances. An additional cable from the same pack does not halve its internal resistance. Separate independent clamps across one supply may also fight or share poorly. One ideal switch across 1 Ω versus a switch across 2 Ω per independent pair keeps nominal dump conductance constant. It proves neither implementation. The model excludes the complete gate, converter, switching and auxiliary draw, real source dynamics and the shared energy after a failure. Tens of millivolts cannot absorb those uncertainties. Do not present the motion as supported.

[106 selection and refinement cases](../../reve/evidence/priced_motion-groups.csv) · [164 confirmations and refinements](../../reve/evidence/paired_feed-groups.csv) · [246 source records](../../reve/evidence/paired_feed-sources.csv.gz) · [656 motor records](../../reve/evidence/paired_feed-members.csv.gz) · [Tests](../../reve/tests/test_paired_feed.py)
