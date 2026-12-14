# A short across a phase regulator can damage the current sensor

**Keep all six floating supplies on hold.** Each phase has a small local power supply that moves with the motor terminal voltage. Its regulator supplies both a current sensor and a separate overload detector. If the regulator shorts from input to output, its input capacitor alone stores enough charge to push the sensor above its 6.5 V absolute rating. A driver shutdown cannot interrupt this transfer.

These are calculations on PCB `bffa57f7`. No fault has been applied to hardware. All voltages here use the local return. The [logic supply fault](CUTOFF.md) has a different cause and timing.

## Trace one phase from the drawing to the fault

Take motor A, phase U. The [test](isolated.py) checks part numbers, fitted state and pin connections for all six copies. Read `isolated-map.csv` for the other five.

1. U103 isolates the supply. R116 and R117 set 15.275 V nominal. Pin 32 can remain open in this single-output configuration. See TI [UCC14141-Q1, SLUSF10B, pp. 6, 10 and 30, Figure 9-2](https://www.ti.com/lit/ds/symlink/ucc14141-q1.pdf#page=30).
2. R118, 68 Ω, feeds C126 and input pin 2 of U104. The [TLV76050, SNVSAV1A, pp. 3–5](https://www.ti.com/lit/ds/symlink/tlv760.pdf#page=3) normally supplies 5 V at pin 1. C127, C129 and C133 sit across that output.
3. U105 converts the shunt voltage to digital samples. Its analog supply permits 3–5.5 V in operation and 6.5 V absolute. See [AMC1306M05, SBAS734D, pp. 4 and 8–9](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf#page=4).
4. U106 checks for excessive current independently. Its high side permits 3–27 V in operation and 30 V absolute. See [AMC23C12, SBASAB2B, pp. 4–5 and 9](https://www.ti.com/lit/ds/symlink/amc23c12.pdf#page=5). A rise from 5 V to 6.5 V need not trigger its low-voltage alarm. Its response to the transient and any sensor failure remains unverified.

## The local capacitors bypass the 68 Ω feed resistor during the first surge

The first calculation disconnects the upstream source and ignores load. Integrate the [maker capacitance curves](BIAS.md) over voltage for each installed capacitor. In the base case C126 starts at 14.4318 V. It can deliver **3.904 µC** before it falls to 6.5 V. The output capacitors need just **1.489 µC** to rise from 5 V to 6.5 V. Even the least severe of four initial conditions leaves **1.358 µC** to spare. Each of the six phases gives the same result. The 24 rows represent four distinct capacitor cases.

Then restore the feed, retain the initial load and include 0.05, 0.25 or 1 Ω and 2, 10 or 50 nH in the short path. These impedances are assumptions. The 36 combinations on the representative phase cross 5.5 V in 10.36–156.95 ns and 6.5 V in **25.04–407.13 ns**. Halving the maximum solver step from 2 to 1 ns moves the latter crossing by less than 0.00004 ns. A separate constant-capacitance test checks the damped response against an analytic solution.

Stop interpreting the circuit at the first absolute-limit crossing. The passive equalization column estimates a hypothetical final voltage with no semiconductor connected. It cannot predict damage time, current through internal clamps or the voltage on a failed sensor.

**Shrinking C126 alone leaves a sustained fault.** With a stiff bias supply and an ideal clamp at 6.5 V, R118 would have to pass 122–136 mA and dissipate 1.04–1.23 W. The actual isolated supply may limit or collapse. Confirm its energy, shutdown and restart behavior before relying on that possibility.

## The converter needs a separate heat and set-point check

The divider calculation combines ±0.1% resistors, opposing 25 ppm/K drift and the converter reference limits once. It gives 15.004 V at the low 100 °C corner and 14.988 V at the low 125 °C corner. The latter falls 12 mV below the converter's 15 V recommended range. The gate driver permits 13 V according to [UCC21750, SLUSD78C, p. 4](https://www.ti.com/lit/ds/symlink/ucc21750.pdf#page=4). That leaves driver headroom in this static calculation. Confirm the hot divider and converter regulation before changing the set point. Increasing gate voltage also affects switching stress.

| Assumed supply duty at 45 °C | Local load | Isolated output | U103 loss | U104 loss at 4.75 V | Estimated U103 junction |
|---|---:|---:|---:|---:|---:|
| 20 kHz, 30% conversion efficiency | 23.08 mA | 0.353 W | 0.823 W | 0.130 W | 88.0 °C |
| 40 kHz, 22% conversion efficiency | 40.22 mA | 0.614 W | 2.178 W | 0.200 W | 158.9 °C |

The [load model](../fields/rail_budget.py) also changes gate charge and sensing demand between rows. The second row exceeds 150 °C using 52.3 °C/W from the reference board. The achieved efficiency, local temperature and board heat path need evidence. Neither duty is a product limit. See [both motor stages and cooling](../fields/COOLING.md).

## Reproduce the calculation

Run from `board/rev-b` after the [component checks](README.md) produce the current inventory, source hashes, TI checks and bias curves.

~~~sh
python3 -B qualification/tests_isolated.py -v
python3 -B qualification/isolated.py
~~~

The files in `out/qualification/live` include `isolated.json` with source and result hashes, `isolated-supply.csv` for 216 voltage and heat comparisons, `sensor-charge.csv` and `sensor-short.csv`. The [TI source register](ti-sources.json) identifies the exact copies. Keep this result open until a protective circuit or supported fault response covers both the stored charge and the sustained path.
