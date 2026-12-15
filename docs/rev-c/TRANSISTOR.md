# The EPC2361 model reproduces charge better than switching spikes

**Keep EPC2361 as a candidate for heavy joints. Its switching voltage remains unqualified.** Both circuit solvers agreed closely with an independent calculation of charge and conduction. When challenged with published waveforms from a real converter, the most detailed model met the comparison criteria on just one of six events. Use the simulations to compare changes and identify faults to test. They cannot establish how close a new design can run to a device limit.

## The transistor model changes the heat estimate

The [device calculation](../../revc/transistor.py) uses the manufacturer's local [EPC2361 TSPICE model](https://epc-co.com/epc/documents/spice-files/TSPICE/EPC2361_V0_TSPICE.sp) version 1.00. The [adapter](../../revc/device_model.py) checks two hashes, accepts a limited arithmetic grammar and translates charge expressions into each simulator. The [source record](datasheet-log.md#keep-the-epc2361-model-separate-from-its-published-typical-characteristics) documents provenance, the transcription and its limits. The manufacturer retains all rights. The repository contains the reader and results.

| Quantity | Model | [Data sheet, pp. 1–3](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf) |
|---|---:|---:|
| On resistance at 5 V, 50 A and 25 °C | 0.961 mΩ | 0.75 typical, 1.0 maximum |
| On resistance at 125 °C | 1.601 mΩ | About 1.23 mΩ from the typical curve and 25 °C value |
| Threshold at 18 mA, 25 °C | 1.257 V | 1.1 typical, 0.8–2.5 |
| Source-to-drain drop at 0.5 A, zero gate bias | 1.552 V | 1.6 typical |
| Gate resistance | 0.5 Ω | 0.4 typical |
| Input capacitance at 50 V | 3,742 pF | 3,599 typical, 4,373 maximum |
| Output capacitance at 50 V | 1,161 pF | 1,019 typical, 1,284 maximum |
| Reverse transfer capacitance at 50 V | 11.72 pF | 13 typical |
| Charge from 0 to 50 V | 87.41 nC | 90 typical, 112 maximum |
| Stored energy at 50 V | 1.765 µJ | 1.774 µJ from 1,419 pF energy-equivalent capacitance |

Using the model's 125 °C resistance for all three phases would add 0.50 W at 30 A sinusoidal peak and 2.01 W at 60 A relative to the [initial estimate](STAGES.md). That comparison fixes the gate bias and scales the 50 A resistance across the entire waveform. It isolates one assumption. Model temperature leaves the charge expression unchanged.

The [independent arithmetic](../../revc/evidence/transistor.json) solves current balance at the three internal nodes. It derives capacitance by finite differences and energy by integrating charge. ngspice 47 and Xyce 7.10 ran [12 ramp checks](../../revc/evidence/transistor.csv) at 25, 100 and 125 °C with 1 and 0.25 ns maximum steps. The largest difference from the arithmetic in resistance, charge or energy was 0.00614%. All use the same device equations. The excluded Xyce run reported derivative and singular-matrix warnings. Supplying the initial bias as a starting guess for the nonlinear solver removed the warnings. The final solution still has to satisfy the circuit.

## Published waveforms expose a larger error

[EPC90156 Figures 12–14](https://epc-co.com/epc/Portals/0/epc/documents/guides/EPC90156_qsg.pdf#page=9) show a 48 to 12 V converter at 250 kHz using EPC2361 devices. The [earlier measurement reader](RINGING.md) extracts duration, peak above the final level, ringing period and rate of decay. The upward edge charges the switching node. The downward edge discharges it. Either can expose a different transistor to excessive voltage.

The [nonlinear half bridge](../../revc/commutate.py) includes both switches, their gate and shared source inductance, the feed with a series loss and a resistance across the feed inductance to model high-frequency loss. Each edge starts in steady conduction with a constant imposed phase current. The first driver represents its pull-up and pull-down paths as resistances. The [216-point fit](../../revc/evidence/fit-sweep.csv) uses only the upward transition at zero average load. It selects a 0.36 nH total loop with 0.0504 nH common to each gate return, 0.5 nH additional gate inductance, 5 Ω across the feed inductance, and 2.4 and 1.27 Ω effective gate paths. This fit cannot uniquely identify a layout.

The [comparison](../../revc/evidence/fit-comparison.csv) checks two solvers and two time steps, 40 and 20 picoseconds. Refinement moved the estimated peak by at most 0.014 V and the solver difference stayed below 0.001 V. Even the fastest of the 216 simulated upward transitions took 4.39 ns at zero average load. The chart shows 2.44 ns. None of the six refined predictions met every comparison criterion.

| Load and transition | Published width / excursion | First model | [Revised driver](../../revc/evidence/reference-driver.csv) |
|---|---:|---:|---:|
| 0 A up | 2.44 ns / 7.30 V | 4.59 ns / 8.96 V | 2.86 ns / 9.04 V |
| 0 A down | 8.28 ns / 3.98 V | 4.89 ns / 1.51 V | 8.71 ns / 1.21 V |
| 10 A up | 2.43 ns / 7.50 V | 1.77 ns / 11.30 V | 1.93 ns / 8.21 V |
| 10 A down | 7.99 ns / 2.39 V | 5.44 ns / 1.10 V | 7.46 ns / 0.68 V |
| 30 A up | 2.34 ns / 4.53 V | 1.83 ns / 10.13 V | 2.21 ns / 8.03 V |
| 30 A down | 4.66 ns / 4.61 V | 4.07 ns / 1.36 V | 3.86 ns / 2.88 V |

The screens are ±0.5 ns for the 10% to 90% duration and ±1 V for the first excursion. For rising events also require ±0.2 ns for the period and ±0.03 per ns for exponential decay. These allow for reading a plot and the residuals of the fit. They are engineering review criteria. Absolute voltages at the transistor, driver pins and switching node need separate checks.

## Three changes narrow the possible explanations

1. **Estimate current at the switching instant.** With a constant 2.2 µH inductor the expected ripple is 16.36 A peak to peak. The [overview reader](../../revc/ripple_plot.py) fits straight ramps to the plotted current. It gives [13.93, 14.41 and 14.62 A](../../revc/evidence/ripple-plot.csv). Changing the color threshold and excluding successive cycles moved the estimates by less than 0.02 A. That sensitivity excludes instrument error, probe delay, scale and labeling errors. Centering the ramps on the listed average loads changes the predicted 30 A rising excursion by just 0.017 V.
2. **Simulate the probe response.** EPC lists the [Tektronix TPP1000](https://download.tek.com/datasheet/TPP1000-500_Datasheet_51W2615110.pdf#page=2) as one option. Its listed bandwidth is 1 GHz with less than 4 pF loading. The [18 conditions](../../revc/evidence/probe-summary.csv) combine zero or 4 pF with ideal, single-pole or Gaussian response from 0.25 to 2 GHz. At 1 GHz and 4 pF the 30 A rising excursion remains 9.78–9.89 V. No combination matches more than one transition. The actual probe, return geometry and scope settings are unknown.
3. **Limit the gate current.** The [uP1966E driver model](../../revc/driver_curve.py) matches the [published 0.5 A resistance and 3 nF timing](https://www.upi-semi.com/wp-content/uploads/2022/01/uP1966E-DS-P0100.pdf#page=8) by construction. It adds the [board's 1 and 0.47 Ω resistors](https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC90156_Schematic.pdf#page=2). The [second comparison](../../revc/reference_driver.py) retains the first loop, uses the estimated currents and a 1 GHz Gaussian response. At zero average load, it tests 120 combinations of direction, temperature, supply, output capacitance and command timing. The lowest combined error uses 100 °C, 5 V, a hypothetical 10 pF driver output and 7 / 13 ns delays between opposite gate commands. Only the 10 A rising event met the full comparison screen in the two-solver replay. The fit does not establish actual test temperature or timing.

The published example cites 10 ns between gates. The driver manufacturer's [own guidance](https://www.upi-semi.com/wp-content/uploads/2022/01/uP1966E-DS-P0100.pdf#page=5) uses at least 30 ns. The modeled 4–16 ns range challenges that example with the 6 ns delay mismatch. It carries no approval for a motor bridge. Simultaneous current, gate waveforms, actual driver bias and the high-frequency return path remain essential missing measurements.

## Reproduce the comparisons

Run `python3 -B -m revc.transistor --local`, then run the same command with `edge_fit`, `ripple_plot`, `probe_response`, `driver_curve` and `reference_driver` in place of `transistor`. The [source log](datasheet-log.md) lists the required originals. The [initial fit](../../revc/evidence/fit.json), [probe study](../../revc/evidence/probe-response.json) and [revised fit](../../revc/evidence/reference-driver.json) retain tool versions, input and circuit hashes, conditions and evidence. No model source or original waveforms are distributed.
