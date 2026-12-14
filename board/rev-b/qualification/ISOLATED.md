# A short across a phase regulator can damage the current sensor

**Keep all six floating supplies on hold.** Each phase has a small local power supply that moves with the motor terminal voltage. Its regulator supplies both a current sensor and a separate overload detector. If the regulator shorts from input to output, its input capacitor alone stores enough charge to push the sensor above its 6.5 V absolute rating. A driver shutdown cannot interrupt this transfer.

These are calculations on PCB `741df113`. The affected circuits match PCB `bffa57f7`. No fault has been applied to hardware. All voltages here use the local return. The [logic supply fault](CUTOFF.md) has a different cause and timing.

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

## An extra 3.3 V stage gives time to contain a fault

**Retain the extra stage as a candidate only.** The idealized charge calculation increases the time available to protect U105. Startup current, regulator response to the actual pulse and protection during loss of its output still need evidence. It would add four components on each phase, 24 across the board. Only the regulator is a new ordering code.

For the A-U example leave U106 and C133 on U104's output. Feed a TPS70933DBVR through a 33 Ω RC0603FR-0733RL and a 1 µF CC0603KRX7R8BB105 at its input. Leave enable open as TI specifies. Supply only the floating side of U105 from that second output with C129 and a 4.7 µF CC0805KKX7R6BB475. All five other phases have the same supply connections. Keep the 18 MHz clock. TI gives modulator characteristics through 20 MHz at 3.0–3.6 V in [SBAS734D pp8–9](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf#page=8). Confirm performance at the lower supply.

| Calculated condition | Result | Limit of the comparison |
|---|---:|---|
| 8.5 mA sensor plus 0.35 mA regulator allowance at 4.75 V | 4.452 V at the second input | Above the 4.3 V line test minimum, below the 4.8 V load test point |
| Stacked accuracy, line and load allowances | 3.207–3.393 V output | Different test conditions. This is an estimate |
| Output capacitors with voltage dependence, 10% low initial value, 15% temperature and 10% aging allowances | 2.722 µF minimum in this scenario | Check the 1.5–47 µF stability range and 0–0.2 Ω series resistance over life |
| 5.25 V applied suddenly to a discharged input | 162.3 mA through the 33 Ω part | Above U104's 100 mA output rating. The high charge estimate needs at least 305 µs at the assumed current budget |
| U104 short with 15.64 V available | Second-stage loss rises from 19.2 to 111.2 mW | 108.6 °C estimated junction at 85 °C ambient using 212.1 °C/W. Check local heat and actual fault duration |
| Second-stage input-to-output short with U104 healthy | 4.42–5.25 V to the sensor at the stated loads | Check modulator precision and alarm behavior during transfer |

[TI TPS709, SBVS186H, pp3–5, 13–15 and Addendum p4](https://www.ti.com/lit/ds/symlink/tps709.pdf) gives the pin functions, operating conditions, stability guidance and ordering code. The copy used has SHA-256 `8ac3e060d3902febc8f87c9bdd4ce8948f3d18d9d0a9ef723b343802cce67163`. Electrical table limits use −40 to 85 °C ambient.

**The extra stage alone does not prove protection.** For an instantaneous rise to 15.64 V and a starting output of 3.393 V, a pessimistic direct transfer needs at least 7.15 µs to reach 5.5 V and 11.72 µs to reach 6.5 V in this model. A separate 25 V scenario reduces those times to 4.05 and 6.64 µs. The [charge calculation](sensor_filter.py) transfers all available input capacitor charge down to the starting output voltage immediately. It limits the remaining charge by the minimum series resistance and ignores the load. This assumes monotone charging without inductive boost or alternate current paths. Confirm the actual input step, parasitics, transient rejection, current limit, reference and shutdown. A dead second stage may leave U106 powered while U105 sends invalid data. The digital path must detect that loss independently.

## Reproduce the calculation

Run from `board/rev-b` after the [component checks](README.md) produce the current inventory, source hashes, TI checks and bias curves.

~~~sh
(
  set -e
  source geometry_env.sh
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B qualification/tests_isolated.py -v
  python3 -B qualification/isolated.py
  # For the unfitted option, put the hash-checked TI PDF in out/sheets/recheck/tps709.pdf.
  python3 -B qualification/tests_sensor_filter.py -v
  python3 -B qualification/sensor_filter.py
)
~~~

The separate `out/qualification/sensor-option` directory contains 9 part combinations, 54 charge cases and a source manifest. The files in `out/qualification/live` include `isolated.json` with source and result hashes, `isolated-supply.csv` for 216 voltage and heat comparisons, `sensor-charge.csv` and `sensor-short.csv`. The [TI source register](ti-sources.json) identifies the exact copies. Keep this result open until a protective circuit or supported fault response covers both the stored charge and the sustained path.
