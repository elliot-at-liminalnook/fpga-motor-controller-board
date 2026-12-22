# A quieter output takes longer to switch off

**Carry the 11 Ω, 46-clock LMG1205 into the moving test. Withdraw the earlier 120 ns stopping allowance.** An 11 Ω resistor slows charging and discharging of each EPC2361 gate. It gives the first acceptable voltage reserve in the expanded normal screen. It still leaves as little as 3.56 mV in a deliberately weakened driver. This design remains on hold.

## The quickest candidate lost its spare voltage

The [first 792 circuit events](RESISTOR-TEST.md) qualified eight of twelve combinations against the model. At 9.1 Ω and a gap of 40 clocks (83.33 ns) the least margin to a driver output limit was 56.20 mV. Estimated heat from the transitions was 4.85 W per leg at 56 A and 60 kHz, with 28.36 mV average output error in the small-current comparison at 0.75 A. All 326 additional events remained inside the limits. The 48 new temperature and wiring challenges reduced the margin to 26.1 mV.

[Expanding to 390 cases per choice](DISCHARGE-TEST.md) cut that margin again. The 50 mV target is a way to rank candidates under model uncertainty. It has no special regulatory meaning.

| Resistance | Gap at 480 MHz | Least output margin | Below 50 mV out of 390 | Shared conduction peak in first screen | Heat per leg at 56 A |
|---|---:|---:|---:|---:|---:|
| 9.1 Ω | 83.33 ns | 10.94 mV | 40 | 0.51 A | 4.85 W |
| 10 Ω | 95.83 ns | 36.68 mV | 10 | 0.22 A | 5.26 W |
| 11 Ω | 95.83 ns | 60.97 mV | 0 | 0.71 A | 5.50 W |
| 12 Ω | 112.50 ns | 81.63 mV | 0 | 0.21 A | 5.99 W |

At 11 Ω the outgoing forward current still exceeded 1 A near the next command in 218 of 332 applicable observations. The incoming channel also takes time to conduct. Counting the digital gap as the actual turn-off time would miss this distinction. See the [original loss comparison](../../reve/evidence/resistor-costs.csv) and [expanded results](../../reve/evidence/discharge-summary.csv). All 200 selected numerical comparisons in the latter met their tolerances.

## Shutdown needs its own experiment

A fault has no reason to turn the other transistor on. The [separate stop experiment](BOTH-OFF-TEST.md) held that input low. It counted forward rebound through 300 ns, added a sample interval, 50 ns for the [TI propagation case](https://www.ti.com/lit/ds/symlink/lmg1205.pdf#page=7) and a provisional 20 ns for logic and wiring. This deliberately charges the whole modeled fall after propagation. Actual load, temperature and simultaneous supply disturbances require independent checks.

| Gate | Longest total in four ordinary scenes | Including a fifth with 60% sink strength | Output voltage margin including fifth | Pin failures of 120 |
|---|---:|---:|---:|---:|
| 9.1 Ω | 165.84 ns | 172.29 ns | −58.21 mV | 8 |
| 10 Ω | 172.79 ns | 179.49 ns | −26.38 mV | 8 |
| 11 Ω | 180.53 ns | 187.51 ns | 3.56 mV | 0 |
| 12 Ω | 188.22 ns | 195.62 ns | 28.99 mV | 0 |

**Every one of 240 forward-current stops exceeded 120 ns.** The 240 reverse cases already had no appreciable forward current. They still pass energy through the passive path. No case exceeded 249 ns. The [96 refinement and cross-solver comparisons](../../reve/evidence/both_off-compare.csv) agreed within 0.047 ns on the last forward crossing and 0.025 mV on margin. Both solvers share the assumed transistor and driver behavior.

Use **196 ns** for the next [motion and fault screen](SECONDS.md) to cover the slowest of these computed events. No result establishes actual interference immunity, handling of a failed-on transistor, response of an unpowered gate driver or safe disposal of energy. Those need independent isolation, [rail protection](SHOCK.md) and [load support](AFTER.md).
