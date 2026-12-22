# The driver can cross its pin limit even at 42 V

**Withhold approval of the lower-cost LMG1205.** A few tenths of a nanohenry in a common connection can use up the driver's margin. A resistor and capacitor helped in one model. The commercial candidate failed in 28 of 180 distinct combinations. See [giving the switches more time](PAUSE.md) for a way to test the same problem without adding parts.

[Driver study](GATES.md) · [Resistance test](DAMP-TEST.md) · [Return test](RETURN-PATH-TEST.md) · [Physical branch test](NETWORK-TEST.md)

## Check the voltage from the driver's point of view

The [TI LMG1205 limits on p. 4](https://www.ti.com/lit/ds/symlink/lmg1205.pdf#page=4) reference each output to its own return. A changing current in even a short shared connection can move the transistor source relative to that return. For instance 0.1 nH times 10 A/ns is 1 V. A transistor gate inside its limits can coexist with a damaged driver. [EPC2361 p. 6, Figure 15](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf#page=6) recommends a separate sensing path to the source pad nearest the gate. Its example uses a different driver.

[Eight resistors](../../reve/evidence/damp-choice.csv) missed at least one of twelve events each. At 55 V, 5.6 Ω limited the simultaneous channel current to 0.364 A but the output dipped to −0.328 V against −0.3 V absolute. With 6.8 Ω that current rose to 3.40 A against the experimental 1 A screen. [Stress cases](../../reve/evidence/damp-fresh.csv.gz) also exceeded the 90 V limit on the moving reference itself at 0 °C.

Changing only the shared path in a modeled 0.8 nH loop with 5.6 Ω at −72 A and 55 V produced the following [edge results](../../reve/evidence/shared_gate-edges.csv.gz).

| Shared path | Shift of source at output minimum | Driver minimum | Time under −0.3 V |
|---:|---:|---:|---:|
| 0.10 nH | −0.976 V | −0.331 V | 1.34 ns |
| 0.15 nH | −1.321 V | −0.388 V | 1.45 ns |
| 0.23 nH | −1.789 V | −0.463 V | 1.27 ns |

The driver pin, gate and current waveforms reconstruct the resistive and inductive drops within 2.39 mV at the minimum. This checks the voltage reference in the [model](../../reve/lab/shared_gate.py). It cannot establish the parasitics of a future assembly. With 0.23 nH shared, increasing the rest of the loop to the 3 nH case actually reduced this dip to −0.372 V. Test both quantities. Treating them as a single total hides the effect.

## The ideal damping branch gave a false sense of margin

At 55 V the plain 5.6 Ω case missed 5/30 trials. An extra 150 pF at the driver missed the same count. A separate 1 nF and 1.5 Ω series path across each switch kept all 30 inside with a minimum of −0.233 V. Adding the extra driver load too raised the minimum to −0.207 V. The 20 [solver and step comparisons](../../reve/evidence/shared_gate-compared.csv) agreed within 0.123 mV on the pin. Inspect the [traces](../../reve/evidence/shared_gate-traces.csv.gz).

We reproduced those 30 ideal branch trials exactly and then changed the resistor to 2 Ω to reuse the inlet part. We varied the new path by 0–5 nH and challenged tolerances. These are [sample counts](../../reve/evidence/package_damping-results.csv.gz) from deliberately different operating points. Voltage alone does not explain the difference.

| Assumptions | Passed / 36 | Minimum output | Highest capacitor voltage |
|---|---:|---:|---:|
| 42 V, 0.8 nH, shared 0.10 nH | 17 | −0.317 V | 55.4 V |
| 47 V, 2 nH, shared 0.23 nH | 27 | −0.349 V | 65.5 V |
| 55 V, 3 nH, shared 0.17 nH, cold | 36 | −0.174 V | 87.0 V |
| 55 V, 3 nH, shared 0.23 nH | 36 | −0.216 V | 79.2 V |
| 55 V, 0.8 nH, shared 0.05 nH | 36 | −0.246 V | 70.5 V |

Each failure hit the output limit. Four occurred with zero added inductance. [Thirty numerical comparisons](../../reve/evidence/package_damping-pairs.csv) kept the same classifications. The largest independent branch discrepancies were 0.052 nJ for energy and 0.0023 nC for charge.

## A $2.84 addition brings a new pulse requirement

A single resistor saw up to 16.76 A and 522 W instantaneous in this model. Across all edges the largest energy was 2.285 µJ and the largest energy divided by peak power was 10.11 ns or less. The maximum average assuming the same pair at 60 kHz was only 0.181 W. [Vishay 20043, p. 5](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=5) starts the single pulse comparison at 1 µs. Repetitive nanosecond capability needs other evidence.

The [100 V KEMET](https://search.kemet.com/component-documentation/download/specsheet/C0805C102J1GAC7800) has a [JLCPCB listing](https://jlcpcb.com/partdetail/C2167273) for C0805C102J1GACTU. Six capacitors and six more CRCW25122R00JNEGHP per drive raise the [24-drive estimate](../../reve/evidence/damped_cost-costs.csv) to $271.46 per assembled drive. Keep this configuration on hold. There is insufficient pulse evidence and there are unresolved driver violations even before imposing package fit.

[Source observations](../../reve/reference/returns.tsv) · [Supply alternatives](SOURCING.md) · [Pulse test](../../reve/lab/package_damping.py) · [Regression](../../reve/tests/test_return.py)
