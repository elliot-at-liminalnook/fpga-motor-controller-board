# Look for the largest voltage spike at low current too

**Compare 3.3 Ω and 4.7 Ω on the heavy joint. Keep 10 clocks between commands until timing is verified.** In the first [390 tests](../../revc/evidence/gate-review.csv) both options avoided all modeled gate, output pin, slope and drain voltage flags. At 1.5 Ω the most severe modeled transistor voltage reached 104.92 V during a 60 V supply disturbance with zero motor current. The [driver pin](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=4) reached −0.972 V against its −0.5 V absolute limit. The [measurement comparison](TRANSISTOR.md) shows that simulator agreement cannot establish physical margin.

## A lower voltage spike costs more energy

The [gate study](GATES.md) explains why a slow turn-off can also leave both switches on together. This follow-up evaluated a longer delay. Each row has 30 ordinary cases at 0 or ±30 A, 20 peak cases at ±60 A, and 15 cases during a 60 V disturbance. This is a partition for comparison. The 60 V value does not define a permitted supply. The [full comparison](../../revc/evidence/gate-decisions.csv) identifies the specific conditions producing each extreme.

| Resistance | Delay | Highest drain V in ordinary / peak / disturbance cases | Lowest driver output across all cases | Cases beyond driver output limit | Largest extra energy per edge pair at ±60 A in the peak group |
|---|---:|---:|---:|---:|---:|
| 1.5 Ω | 10 clocks | 94.0 / 78.2 / 104.9 | −0.972 V | 11 | 49.0 µJ |
| 2.2 Ω | 10 clocks | 86.8 / 74.9 / 96.2 | −0.556 V | 2 | 53.2 µJ |
| 3.3 Ω | 10 clocks | 77.9 / 70.2 / 86.5 | −0.331 V | 0 | 60.2 µJ |
| 4.7 Ω | 10 clocks | 70.0 / 67.3 / 78.7 | −0.237 V | 0 | 69.0 µJ |
| 2.2 Ω | 6 clocks | 86.8 / 74.6 / 96.2 | −0.491 V | 0 | 46.8 µJ |
| 3.3 Ω | 8 clocks | 77.9 / 70.1 / 86.5 | −0.331 V | 0 | 56.9 µJ |

The 6-clock option leaves only 9 mV against the pin limit. At 3.3 Ω, eight clocks save up to 3.24 µJ in the highest peak case versus ten. That amounts to about 0.19 W at 60 kHz in a phase carrying this current every cycle. A clock is 5.95 ns at 168 MHz. Keep the handoff adjustable for the [supply test](REFRESH.md) and low-current sweep. The largest simultaneous positive channel current across the six designs was 9.7 mA in this model. The separate 1 A screening threshold is a diagnostic choice. It is unrelated to a safe short-circuit current.

## The 60 V disturbance also threatens the charging diode

The modeled 104.92 V excursion spent 1.16 ns above 100 V per pair. [EPC specifies 100 V and separately allows brief excursions to 120 V at limited duty](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf#page=1). We report both levels. We have no release credit for repeated transients. The negative driver excursion lasted up to 5.18 ns across the two transitions. It has no such allowance in the cited table.

The same example puts the high-side supply terminal at 106.0 V relative to ground. The charging diode sees the **difference** between its terminals. With a 5.25 V anode that example implies 100.75 V, above the 100 V ratings of both [diode candidates](datasheet-log.md#the-upper-switch-needs-repeated-charging). The anode is switched and its voltage remains unknown. Including diode capacitance and the charging path could change both terminal voltages. Keep the diode stress and negative phase excursions open.

## Independent reruns settled 24 suspect results

The [condition definitions](../../revc/gate_choices.py) cover loaded and static driver curves, several drive strengths, 3.8–5.25 V upper supplies, 4.75–5.25 V lower supplies, resistance variation, delay mismatch, 25 and 125 °C and 33.6–60 V input. Loop inductance spans 0.4–1.6 nH, source coupling 0.02–0.15 nH per switch, gate inductance 0.5–2 nH, assumed damping 5–12 Ω and driver capacitance 10–80 pF. These selected combinations cannot bound a real layout.

The first [50 ps sweep](../../revc/evidence/gate-choices.csv) used 235 ns of settling. Review a solver warning, more than 0.15 A or V remaining change over 10 ns, more than 1 nJ stored endpoint difference or more than 5 nJ energy mismatch. These tolerances target small errors compared with the main pulses and microjoule losses. They flagged 24 cases. We added the extrema and a nominal control. Both ngspice and Xyce ran all [35 comparisons](../../revc/evidence/gate-recheck.csv) at 25 and 12.5 ps with 335 ns settling. The largest compared differences were 0.0144 V in drain voltage, 0.0004 V at the driver pin and 0.00073 µJ. No classification changed. The [reconciler](../../revc/gate_result.py) uses the 12.5 ps ngspice result where both agree. It exposes unresolved cases separately.

Run `python3 -B -m revc.gate_choices --local` then `python3 -B -m revc.gate_result`. The [manifest](../../revc/evidence/gate-choices.json) links the model, conditions, tolerances, solver versions, failures and [refined data](../../revc/evidence/gate-refined.csv).
