# A broken amplifier connection now requests a shutdown

**A shutdown request cannot isolate a regulator short.** Keep the [power fault hold](../qualification/CUTOFF.md). Allow for [wire delay and discharge](../qualification/PERMISSION.md#a-disconnected-input-takes-time-to-settle) when assessing loss of a command.

**Stopping the switches can remove holding torque.** The [permission wiring test](../qualification/PERMISSION.md) on `bffa57f7` found 694 ways a single break can interrupt a command downstream of the authorization signal. Require independent evidence of support before a load transfer.

**Keep the 51.1 kΩ pull-down and the six LM2901B comparators.** The earlier circuit could report a healthy branch after its current amplifier disconnected. A separate problem left little voltage margin for detecting a fault. Both affect the two motors together.

The tests use the [dual H board](../kicad/RevB-H.kicad_pcb) with SHA-256 prefix `576fcf2ebf49`. The [later temperature board](TEMPERATURE.md) at `b85b2ac658ee` also passed the same current and logic checks. The component limits and package checks are in the [source register](../datasheet-log.md#a-stronger-low-signal-gives-the-shutdown-logic-more-margin). The circuit monitors the current in this board's battery branch. The system still needs independent total pack supervision.

## A small resistor makes a lost signal decay to a fault

At zero current, the amplifier sends about 1.644 V. The hardware expects a signal between about 0.81 V and 2.46 V. Previously, losing the amplifier output or its 1 kΩ series resistor left the filter capacitor charged. With zero leakage it would never leave that window.

The [new path](../power_copper.py) runs through a 330 Ω resistor to a 330 pF capacitor, the upper-limit input on pin 6, the lower-limit input on pin 5 and a 51.1 kΩ resistor to ground. Losing the source leaves the last input tied to ground through that resistor. The 10.2 kΩ upper divider resistor compensates for the small drop across 330 Ω. Both values use existing part numbers.

| Study case | Time to cross the lower trip by 5 mV |
|---|---:|
| Series connection lost at zero current | 13.07 µs |
| Amplifier output lifted, 40 to 90 pF of line load | 14.53 to 16.36 µs |
| Same output fault with 10 µA charging leakage | 27.61 to 31.07 µs |
| Same output fault with 20 µA charging leakage | **Missed** |

These [ngspice cases](trip_spice.py) use 3.288 V, 30 pF at the detector and no supply gradient. The line has 204.1 mm of trace and three plated holes. The two line capacitances bracket a working estimate. They still need measurement. The model uses two separate capacitors when the amplifier pin lifts. It disconnects only the line capacitor when the series resistor opens.

The [hand check](tests_branch.py) discharges 330 pF from 1.6 V to 0.8 V through 100 kΩ. Half the starting voltage takes 33 × ln(2) = 22.87 µs. A 10 µA leak would hold that first candidate at 1 V forever. The fitted 51.1 kΩ part gives 0.511 V at the same leakage. With the actual divider and no extra load, the simple zero-current calculation gives 11.98 µs to the threshold. The revised filter time constant during normal operation is 108 ns, close to the original 100 ns.

The worst open case from the **positive rail** needs about 56.3 µs with 120 pF of additional capacitance and 10 µA injected. A 500 pF stress case raises it to about 102 µs. The [sweep](trip_study.py) includes component error and the different copper voltages at each terminal. These figures stop at the comparator inputs.

## Normal operation and overcurrent are separate questions

The nominal thresholds on a flat 3.288 V supply are −83.09 A and +83.59 A. A 60 A steady branch snapshot remains inside the window. A branch near 80 A can trip. The numbers below do not grant a continuous or burst rating.

| Static overcurrent calculation | Reverse | Forward |
|---|---:|---:|
| With supply and copper shifts | −85.46 to −80.55 A | +81.00 to +86.10 A |
| Including hot component tolerances | −88.91 to −77.38 A | +77.79 to +89.60 A |

The sweep uses 114 combinations of load, current path and supply per board option. It includes reverse power to a hypothetical accepting battery, separately from braking into the two local loads with the battery isolated. Each combination uses 4,096 component sign patterns. The [current amplifier and shunt errors](METER.md) apply before buffering. The hardware test also includes 5.5 mV comparator offset, 50 nA per input in either direction, 0.35% precision resistors and 2% general-purpose resistors in the 100 °C rise scenario. The two endpoints describe different combinations of errors.

For a step from 60 A to 100 A in either direction, the input crosses by 5 mV in about 1.74 to 1.79 µs. This uses a single pole fitted to 9.6 µs settling to 0.5%. The LM2901B's separate typical delay is 1 µs at 5 mV overdrive under its test conditions. Hardware propagation, overdrive, saturation, the latch and the gate driver still need characterization. This branch check cannot replace the local phase trips, gate-driver protection or branch fuse.

## Both logic paths must recognize the low output

The earlier 900 mV output screen can sit 10 mV above the interpolated falling threshold at 3.288 V. With the new 550 mV low-output screen the same estimate leaves 340 mV of margin. The [tests](tests_branch.py) reproduce the old failure. Published test points differ in supply, temperature and overdrive. This is a component selection check.

The [receiver calculation](trip_study.py) also uses the smallest ratio of falling threshold to supply and the largest ratio of rising threshold to supply from the three SN74HCS21 table points. It includes local ground differences, both logic chains, 2.2 kΩ pull-ups and an assumed 1 µA per collector and input for leakage. The largest required sink current is 1.57 mA. Across those cases the smallest calculated low margin improves from about −79 mV to +271 mV. The smallest high margin exceeds 0.96 V. Confirm actual levels at the receiving pins, especially for a slowly changing input. The datasheet gives no guaranteed interpolation here.

The [exported schematic test](../permission.py) exercises each of six shared fault signals with both permission paths working, then with one or the other final signal stuck permissive. All 18 cases remove drive from both axes. Restoring the signal and trying to restart without a fresh proof both leave the gates off.

## Coverage stops at specific failure modes

- An open amplifier **input**, a short to a plausible reading, a damaged comparator output, a broken downstream permission wire or common reference loss can behave differently. Test them separately. One healthy signal cannot certify that the detector is working.
- A 20 µA leak can hide a broken output. Confirm leakage, contamination, cable coupling and partial supply conditions. The comparator and filter monitoring here share components with other functions.
- The phase sensor, actuator and brake have independent limits. Stopping switching cannot hold a load through power loss. Keep the independent mechanical support requirement.

## Reproduce the results

Run the [rail solves](POWER.md#reproduce-the-checks-on-a-matching-board) on a matching board. Then run the following from `board/rev-b`.

~~~sh
(
  set -e
  source geometry_env.sh
  python3 -B fields/tests_branch.py -v
  python3 -B fields/branch.py
  python3 -B fields/trip_study.py
  python3 -B fields/trip_spice.py
)
~~~

Inspect `out/fields/dc/0.05/rails` for `branch-trip.csv`, `trip-levels.csv`, `wired-trip.csv` and `lost-signal.csv`. Changing from the 0.07 to 0.05 mm mesh moved the calculated branch limits by at most 0.001 A and logic levels by at most 0.065 mV. The tests allow 0.05 A, 0.5 mV and 0.001 mA for the sink current. The 28 simulation runs in `out/fields/lost-signal` use two time steps and integration methods. The largest difference from the independent equations was 0.000097 µs against a 0.005 µs limit.
