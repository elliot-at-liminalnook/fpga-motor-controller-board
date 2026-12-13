# Where the gate driver senses zero volts

**Offline study on engineering hold.** A gate driver controls voltage relative to its own return terminal. The transistor responds to voltage between its internal gate and source. A fast change in current through their shared connection can make those two voltages differ. A Kelvin return takes a separate connection to the source. It can prevent unintended turn-on but also remove feedback that slows switching.

## What changed

Starting from d240be6, [the switching model](commutation.py) adds identical inductors between each internal source and its external power terminal. The shared variant references the driver, pull-down and clamp to the power terminal. The ideal Kelvin variant moves all three to the internal source, retaining both inductors in the power circuit. Channel, diode and nonlinear charge use intrinsic voltages in both cases. The load remains on the external phase node. Only the return connection changes within each pair.

The extra 0.5, 2 and 5 nH per device are exploratory. The original loop inductance is unchanged. They may double count package contributions if applied directly to a measured loop. No physical extraction, mutual coupling, residual Kelvin inductance, diode recovery, hot device model or actual clamp engagement delay is included. The idle current is modeled channel current. It excludes body diode and capacitor current. Heat integrates positive channel power in the driven device only.

## Numerical controls

- [Ordinary switching](source_study.py) uses 60.3 V, both signs of 60 A, the existing tight and mount layouts, 10 or 22 Ω, and the modeled 0.4 Ω clamp with 1 nH connection. Zero added inductance repeats the original commutation table. Intrinsic drain voltages plus both source drops must account for the bus path. Each source voltage integral must also agree with the change in its inductor current times inductance.
- The original initialization constrains the off gate in reverse. The second run suggests the same voltage to the DC solver. The third ramps current from zero over 500 ns and waits another 2.5 µs before recording the original 3.5 µs window. This keeps the load settled before turn-on. All runs require initial intrinsic gate voltages below 10 mV and initial loop current within 10 mA. Failed starts remain excluded and logged.
- [Fault switching](source_trip.py) uses the mount geometry and ramped initialization. A 0.5 µH, 10 mΩ branch closes 1.5 µs into the recording. Only active disable survives, with the late threshold and filter from [the tolerance study](sense_budget.py). The 10 Ω turn-on path stays fixed. Sink choices add 2.2, 4.7 or 10 Ω to the 0.55 Ω driver. Compare zero added inductance to the prior active-disable cases where available. The 2.2 Ω late-detector test is new.
- Each accepted group needs trapezoidal 0.2 and 0.1 ns plus Gear 0.1 ns. Include every successful attempt. Limits are 0.2 V voltage spread, 0.2 A current spread, 2 µJ energy spread, 1 ns fault timing spread, 0.5% flux and charge residuals and final driven gate magnitude below 0.5 V. Numerical agreement does not validate the physical model.

## First return comparison

The [initial comparison](evidence/source-all.csv) combines [constrained](evidence/source.csv), [suggested](evidence/source-dc.csv) and [ramped](evidence/source-ramp.csv) starts. Of 56 groups, 55 passed. The 5 nH tight reverse Kelvin case at 10 Ω lacks a complete set. At 5 nH shared, all eight groups showed unintended idle channel conduction despite the clamp, reaching 4.80 V and 23.41 A. The seven completed Kelvin groups at 5 nH eliminated that modeled conduction, but switch stress reached 124.13 V. At 2 nH the shared idle gate reached 3.35 V, close to the model's 3.5 V threshold. This is a reason to minimize shared inductance and recheck drain stress after changing the driver return. It is not a layout limit.

Rebuild serially in a separate scratch folder.

```sh
d=board/rev-b/out/source-paths
mkdir -p "$d"
python3 -B revb/source_study.py "$d/source.csv"
python3 -B revb/source_study.py "$d/source-dc.csv" 1 --nodeset
python3 -B revb/source_study.py "$d/source-ramp.csv" 1 --ramp
python3 -B revb/source_study.py --compare "$d/source.csv" "$d/source-dc.csv" "$d/source-ramp.csv"
python3 -B revb/source_trip.py "$d/source-trip.csv"
python3 -B revb/source_trip.py --compare "$d/source-trip.csv"
```
