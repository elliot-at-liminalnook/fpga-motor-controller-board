# The first gate resistors let voltage rise too far

**Change all 12 phase gate networks.** The first routed design gave 243 V across a 200 V transistor in one stored-charge test. Another plausible version of the same event gave only 79 V. The uncertainty matters because an abrupt end to diode current can make the board's magnetic field drive voltage sharply higher. The model has no avalanche breakdown. Values above the [manufacturer's blocking limit](../datasheet-log.md#a-data-sheet-constrains-the-transistor-model) flag a possible failure, not the voltage a real switch will sustain.

## Slower turn-on helps, but the other switch also needs attention

The trial used the [filled copper](LOOPS.md) at Git revision `7dfe271`. The board file has SHA-256 `b85b2ac658eec771278500666536790e98eea450fa42649df61ae4aea01d24d3`. Each driver sources gate current through one resistor and removes it through another. A separate clamp pulls the gate low to prevent an unwanted turn-on. The first board used 15 Ω for both resistors.

The following test drives phase A-U at +60 A from a 60.3 V link. This is a high-voltage stress point. The earlier power study uses 50.4 V as the top of the provisional battery range. Each row assumes the sharper diode model and the larger stored charge unless otherwise stated.

| Turn-on resistor | Other change | Peak drain voltage |
|---:|---|---:|
| 15 Ω | Gradual recovery | 78.6 V |
| 15 Ω | Reference | 242.7 V |
| 22 Ω | Reference | 192.4 V |
| 33 Ω | Reference | 136.2 V |
| 33 Ω | Omit induced currents in other conductors | 201.6 V |
| 33 Ω | Combine unusually fast switching assumptions | 257.5 V |
| 47 Ω | Reference | 90.8 V |
| 68 Ω | Reference | 78.3 V |

Keep the 2 Ω resistor and 2.2 nF capacitor across each switch. The pair absorbs fast oscillations. With 56 Ω for turn-on, the fast case gave 166.6 V with that pair and 219.3 V with a simulated open resistor. Its pulse rating and temperature still need verification.

Even with 68 Ω for turn-on and 6.8 Ω for turn-off, the idle device briefly carried 8.1 A in the fast case with taller package current paths. The modeled clamp reached 4.33 A. TI lists 4 A at one test voltage. That number is not a guaranteed current limit.

## A local capacitor improves the trade

A capacitor between the gate and source absorbs charge near the transistor. A larger turn-on resistor alone slows the entire transition and increases heat. The table compares the two strategies using the same preliminary geometry at the 10 kΩ resistor pads. It assumes 3.3 Ω for turn-off. The loss column counts the extra energy in the channel of the commanded transistor during one pulse.

| Turn-on | Added capacitor | Fast peak | Unwanted current | Energy at 30 A | Slow turn-on |
|---:|---:|---:|---:|---:|---:|
| 91 Ω | None | 113.9 V | 0.63 A | 153.4 µJ | 1119 ns |
| 56 Ω | 2.2 nF | 124.0 V | 1.12 A | 127.1 µJ | 872 ns |
| 51 Ω | 3.3 nF | 111.9 V | 0.50 A | 128.9 µJ | 871 ns |
| 56 Ω | 3.3 nF | 99.9 V | 0.09 A | 136.3 µJ | 945 ns |
| 43 Ω | 4.7 nF | 109.5 V | 0.54 A | 127.1 µJ | 828 ns |

Start with 51 Ω and 3.3 nF. This saves about 16% of the active switching energy against the 91 Ω alternative at similar fast peak voltage. The 4.7 nF option draws another 21 nC from each driver at 15 V and saves less than 2 µJ here. The 56 Ω option gives more voltage margin if the final geometry requires it.

* Fast peaks include both current directions at 60 A and a hot rerun of the positive pulse. They combine the taller paths, low resistor and capacitor tolerances, 4% higher supply voltage, 40% less driver resistance, 20% less intrinsic capacitance, 15% higher channel gain, lower gate resistance and a 0.7 V threshold reduction. These are speculative sensitivities. They have no assigned probability.
* Energy uses +30 A at 50.4 V, gradual recovery and 100 °C. Subtract steady channel power times the command width. Add diode, resistance, idle device, gate and control losses separately for heat.
* Slow turn-on measures from the command at the modeled driver output to 10% of initial drain voltage. It assumes +60 A at 60.3 V, 125 °C, higher capacitances and threshold, 40% lower gain, higher resistance and 10% lower drive voltage. It informs the fault detector delay test. It does not specify the allowed pulse width.

## Stored charge is the biggest uncertainty

Infineon's [revision 2.1 data sheet](../datasheet-log.md#a-data-sheet-constrains-the-transistor-model) gives typical and upper charge values of 63 and 126 nC at 0.1 A/ns, then 339 and 678 nC at 1 A/ns. Both start from 50 A with 100 V reverse bias. The current can briefly reverse in a diode as that charge leaves.

[The device model](device.py) tests two ways that current can stop. For abrupt recovery with a ramp of slope `s`, a reverse triangle of length `x` carries charge `s x²/2`. At 339 nC and 1 A/ns the length is 26.04 ns. The gradual model fits a triangle and exponential tail to the same charge and a typical 36 ns duration. I tried 25% and 10% of peak reverse current as the endpoint. Only typical duration is available. I scaled duration with the square root of charge for the larger-charge test.

[The checks](device_checks.py) drive each diode from 50 A in ngspice. They require agreement within 1% of charge, 0.5 ns of the selected duration or 0.4 ns of the abrupt solution. The results at 0.25 and 0.10 ns maximum step must agree within 0.5% of charge. The model does not predict how the diode shape depends on current, temperature or voltage.

The same program compares three nonlinear capacitances with diagram 11. Maximum errors were 1.37%, 1.33% and 3.87% against limits of 3%, 3% and 5% for input, output and reverse transfer. The model stores 226.09 nC at 100 V against 226 nC in the table. The transfer curve check allows 2 A plus 4% for reading and fitting diagram 7. These checks constrain typical device behavior. They cannot qualify a production lot.

## All 880 preliminary cases completed

Run [the historical sequence](screen_sequence.sh) on this pre-change revision after the [loop sequence](loop_sequence.sh). It also needs the [local data sheet](../datasheet-log.md#a-data-sheet-constrains-the-transistor-model). Results go to `out/fields/edges/initial.csv`. The early studies did not include a gate capacitor.

For speed these comparisons use resistance and inductance at 10 MHz or a fixed current distribution without induced currents. They apply an ideal load current to a previously conducting diode. The external battery path uses 200 nH and 10 mΩ. The return path of the simulated switching current includes the capacitors, both transistors and the board. The driver model uses constant rails, source and sink resistances and an assumed 8 ns command transition. It omits internal limiting diodes and gate-driver propagation time.

The [balance checks](screen_results.py) found at most 0.348 mA current mismatch against 1 mA allowed. Over a pulse they found 0.313% energy mismatch for a transistor and 0.272% charge mismatch for a capacitor, each below 0.5%. Energy error uses absolute integrated terminal and device powers for scale. Charge error uses absolute integrated current. The initial solver stopped on a time-step error in 81 cases. Ngspice's KLU matrix solver finished all 81 with unchanged electrical parameters and tolerances. The comparison needs a final run with frequency-dependent losses and the revised pads.
