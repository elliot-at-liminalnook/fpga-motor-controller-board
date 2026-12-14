# Historical gate and protection checkpoint at 75b745b

**For the retained detector see [the routed revision](DETECTOR.md).** It replaces the diode, moves both clamps and adds an output feed and larger filter. The earlier failure below remains a regression test.

**At this checkpoint the 51 Ω gate circuit had a fault-sensing pin voltage problem.** The owner redirected work to independent verification on December 13. The retained design at `75b745b` still has both clamp diodes on the driver side of the 1 kΩ resistor. The alternate diode connections and split capacitor have not been routed. Do not substitute them in assembly. This checkpoint preserves the completed results and outstanding checks.

[Xyce independently reproduced](../independent/XYCE.md) the voltage problem with the same circuit assumptions. Check both solver decks again after any change.

## Voltage at the switch improved

[The first screen](SWITCH-TRIAL.md) selected the new parts. This comparison uses the revised PCB, SHA-256 `35bb12746aac8374a7c92bdd2e32d601b769cddbd9ddfd4fb957500484b05e58`, 0.16 mm mesh and 0.25 mm field grid. The [phase and driver cases](drive_cases.py) include the local capacitor paths and 60 steps of the induced-current calculation. The full model lets impedance change with frequency. The old values use the same revised copper with open capacitor ports and two 15 Ω resistors.

| Full model, phase A-U | Worst drain voltage over both signs | Peak idle channel current | Time to 10% drain voltage |
|---|---:|---:|---:|
| Old values, abrupt recovery, 60.3 V and 60 A | 238.54 V | 0.0001 A | 114 ns |
| Revised, same case | 86.11 V | below 0.001 A | 380 ns |
| Revised, gradual recovery, 50.4 V and 60 A, 100 °C | 76.40 V | below 0.001 A | 394 ns |
| Revised, taller current paths and fast turn-on | 112.55 V | 0.55 A | 268 ns |
| Same with 72 A and stronger gate clamp | 126.86 V | 3.26 A | 279 ns |
| Slower drive and larger capacitances | 81.29 V | below 0.001 A | 868 ns |

The 72 A pulse exceeded 1 A in the idle channel for about 2.47 ns. The channel dissipated 0.46 µJ in the model. The largest revised peak in the +60 A abrupt reference case moved to the active switch at turn-off. In that test the idle switch saw 61.64 V and the active one 85.58 V. Keep the events separate when reviewing the [voltage plot](drive_plots.py).

The 28 paired and screening runs, 28 numerical cases, 112 driver cases and 48 assembly cases completed. In the 12 comparisons with the full model, the 10 MHz simplification changed peak voltage by at most 0.73%, extra active channel energy by 0.39%, and idle peak by 0.34 A. The [numerical checks](drive_checks.py) compare time steps, integration methods and equivalent charge scales. The largest numerical change in peak voltage was 0.085%. Neither comparison validates the physical model.

The driver sweep originally missed 11 cases. Ten stalled in ngspice. One had a 1.251 mA current imbalance. Finer steps, tighter tolerances and changing the auxiliary charge representation in six cases resolved those failures. The 1 mA balance limit remains. The revised 112 cases stayed below 0.045 mA. The largest modeled soft shutdown time from driver command to a 1 V gate was 636 ns. The sink current assumptions use [the driver's test point](../datasheet-log.md#slower-turn-on-and-a-local-gate-capacitor).

## Inspect the gate parts individually

A missing capacitor on the **commanded** switch gave 212.88 V in the combined fast +60 A case and 229.30 V in the +72 A sensitivity. Losing just the idle capacitor left the +72 A case at 126.19 V. An open turn-off resistor left the gate high in all eight omission tests. Shorting the resistor drew over 10 A in the combined case. These tests deliberately inject defects. Inspect the value, presence, connections and joints on every GX and OFF part. Evaluate two smaller parallel capacitors and separate parallel discharge resistors before choosing a production design. Check the consequences of an open driver pin independently.

## Protection is unresolved

The [external drain fault detector](desat.py) uses simulated switch voltage as its input. The detector sees the same local source as the transistor and does not load the bridge. The driver charges a capacitor while waiting for the drain voltage to fall. A high voltage that persists can indicate a short. Connecting just a 22 pF capacitor would miss the charge on both clamp diodes, the drain diode, the driver pin and the tracks.

The stationary drain study completed 53 cases. For a constant 0.5 mA charging 83 pF to 9.15 V, add 200 ns before charging to get 1718.9 ns. The simulated threshold was 1719.2 ns. [The two-node calculation](desat.py) accounts for the voltage difference across the resistor. All timing differences were below the larger of 0.5 ns or 0.1%. Across the 22 pF corners the threshold time ran from 0.512 µs without any other capacitance to 4.326 µs with high capacitance and 5.550 µs with assumed opposing leakage. This excludes time to begin and finish gate discharge. The driver's threshold-to-output delay already includes filtering.

The moving-drain comparison tested 160 combinations. The study case hit −0.357 V on the idle detector at +60 A and 50.4 V. In total, 82 combinations went below the [−0.30 V absolute limit](../datasheet-log.md#slower-turn-on-and-a-local-gate-capacitor). Two exceeded the positive threshold for at least 50 ns, both in the artificial no-adjunct-capacitance case. The assumed pin reset resistance, leakage, diode storage and low-current forward voltages matter. These are simulated warnings. Halving the step and changing integration method on two pulse types changed voltage extremes by less than 0.3 mV. Charge imbalance stayed below 0.003%.

[The diode location survey](pin_clamp.py) tested 108 cases. Moving the negative clamp alone exposed its diode to more than 60 V reverse. Moving both clamps to the diode side of 1 kΩ held the worst sampled pin minimum to −0.149 V and the longest threshold excursion to 33 ns. This is a candidate only. Check the full voltage range at both nodes, fault latency, startup, leakage, driver supply, stray inductance and short-circuit survival. Re-run both current directions on the refined geometry. Verify voltage at the actual driver pins before release.

## Restart the studies from the matching board

Use [the geometry environment](README.md#how-to-rebuild-and-check-the-field-calculation) and rebuild the metal cache. Run [the loop sequence](loop_sequence.sh) before the commands below. Keep heavy processes serial.

~~~sh
for batch in first accuracy driver assembly
do
  python3 -B fields/drive_cases.py "$batch" || exit 1
done
python3 -B fields/drive_checks.py first accuracy driver assembly
python3 -B fields/drive_plots.py
python3 -B fields/desat.py
python3 -B fields/tests_desat.py -v
python3 -B fields/desat.py --edges
python3 -B fields/pin_clamp.py
~~~

The four switching summaries and protection results are under `out/fields/edges` and `out/fields/desaturation`. More work remains on the refined board, including the complete loop sequence, rerunning `fields/tests_edge.py` after generating `eddy_fine`, the `brakes` batch, the two-channel thermal limits and the full regression. The first attempt to run the edge tests on this revision lacked the fine mesh files. Keep the earlier design's archive distinct.
