# Where the gate driver senses zero volts

**Offline study on engineering hold.** A gate driver controls voltage relative to its own return terminal. The transistor responds to voltage between its internal gate and source. A fast change in current through their shared connection can make those two voltages differ. A Kelvin return takes a separate connection to the source. It can prevent unintended turn-on but also remove feedback that slows switching.

**Later evidence.** [Diode storage](STORAGE.md) exposed additional voltage risk at ordinary current. These zero-storage results cannot qualify the bridge or bound losses.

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

## Fault shutdown exceeded the voltage rating

**Keep release blocked.** In the reverse 0.5 µH branch fault with 5 nH per source and an ideal Kelvin return, every tested sink choice exceeded the 150 V switch rating. The fastest option reduced peak branch current by about 6.5 A compared with the slowest but increased drain stress by about 87 V. The model omits avalanche breakdown. The numbers beyond 150 V express voltage demand without breakdown. They cannot predict actual terminal voltage, absorbed energy or survival.

| Added sink resistance | Peak drain demand | Peak sensed current | Time from fault until channel transfer |
|---|---|---|---|
| 2.2 Ω | 246.26 V | 88.39 A | 259 ns |
| 4.7 Ω | 209.73 V | 90.48 A | 286 ns |
| 10 Ω | 159.52 V | 94.90 A | 338 ns |

This is a fault case at 60.3 V, outside normal pack operation. It tests containment. It does not establish a lower normal operating limit. At 10 Ω with only 2 nH added per source the reverse Kelvin result fell to 125.59 V. That is a reason to control the entire power loop, along with the fraction shared by the driver. A three-terminal device cannot provide an ideal return from inside the package.

[First combined comparison](evidence/source-trip-paired.csv) uses [1 nF](evidence/source-trip.csv) and [2 nF](evidence/source-trip2.csv) charge units. Thirty of 42 groups agreed. Ten lacked coverage. Two 2.2 Ω shared, 5 nH groups failed the 0.2 V spread check by about 0.08 V. Those two remain rejected. Separately, ordinary reverse Kelvin trials at [2 nF](evidence/source-reverse2.csv) and [5 nF](evidence/source-reverse5.csv) left the [original missing group](evidence/source-checked.csv) unresolved.

```sh
for q in 2 5; do
  python3 -B revb/source_study.py "$d/source-reverse$q.csv" "$q" --ramp --reverse-kelvin
done
python3 -B revb/source_study.py --compare "$d/source.csv" "$d/source-dc.csv" "$d/source-ramp.csv" "$d/source-reverse2.csv" "$d/source-reverse5.csv"
python3 -B revb/source_trip.py "$d/source-trip2.csv" 2
python3 -B revb/source_trip.py --compare "$d/source-trip.csv" "$d/source-trip2.csv"
```

## A practical return tap

**Prioritize a short power loop and evaluate a 10 Ω sink first.** A gate return to the source pad still shares the path inside a three-terminal transistor. The [split model](commutation.py) represents two inductors in series per device. The driver, bleed and clamp return at the intermediate tap. The inner inductance shared with the driver is 0.25, 0.5, 1 or 1.5 nH. Total per source is 2 or 5 nH. Both sections have separate current and flux checks. These are sensitivity values, not extracted device parameters.

[144 waveforms](evidence/split.csv) yielded [48 consistent comparisons](evidence/split-summary.csv). Each row below lists separate maxima over four tap positions and both directions in the 60.3 V late active-disable fault. The gate resistance on turn-on was 10 Ω for the first two sink choices and 15 Ω for the 15 Ω sink. The last comparison changes both edges.

| Total per source | Sink Ω | Drain V | Sensed A | Idle gate V | Transfer ns | Driven channel µJ during fault |
|---|---|---|---|---|---|---|
| 2 nH | 4.7 | 140.50 | 90.58 | 3.06 | 304 | 151 |
| 2 nH | 10 | 114.65 | 95.01 | 2.85 | 357 | 223 |
| 2 nH | 15 | 102.24 | 99.11 | 2.64 | 408 | 296 |
| 5 nH | 4.7 | 185.68 | 90.46 | 3.01 | 305 | 172 |
| 5 nH | 10 | 145.55 | 94.86 | 2.81 | 358 | 247 |
| 5 nH | 15 | 126.52 | 98.93 | 2.55 | 409 | 323 |

The 4.7 Ω sink crossed 150 V in four groups. At 5 nH even 10 Ω leaves only 4.45 V to the nominal rating at the worst tap. The 15 Ω trial reduced voltage further but raised channel energy and peak current. All 48 groups exceeded the original ±80 A acquisition range. No idle channel turned on in this nominal threshold model. Do not add shared inductance deliberately. Verify package and layout paths, minimum threshold at temperature, clamp timing, reverse recovery, allowed pulse energy and actual independent measurement range before selecting a resistor. The results do not authorize short-circuit operation.

```sh
python3 -B revb/source_trip.py --split "$d/split.csv"
python3 -B revb/source_trip.py --split-compare "$d/split.csv"
```

For these tables the return column is the shared portion in nH. The nH column is the total per source.

## Longer initialization check

Allowing an additional microsecond before the capture window recovered three more branch groups. The [ordinary retry](evidence/source-long.csv) left [55 of 56 groups consistent](evidence/source-full.csv). The [branch retry](evidence/source-trip-long.csv) brought the [combined set](evidence/source-trip-full.csv) to 33 consistent, seven incomplete and two above the spread limit. All attempts remain recorded. The 246 V counterexample persists.

```sh
python3 -B revb/source_study.py "$d/source-long.csv" 1 --ramp --long --reverse-kelvin
python3 -B revb/source_study.py --compare "$d/source.csv" "$d/source-dc.csv" "$d/source-ramp.csv" "$d/source-reverse2.csv" "$d/source-reverse5.csv" "$d/source-long.csv"
python3 -B revb/source_trip.py --long "$d/source-trip-long.csv"
python3 -B revb/source_trip.py --compare "$d/source-trip.csv" "$d/source-trip2.csv" "$d/source-trip-long.csv"
```

## Ordinary operation at 50.4 V

The [normal-current runs](evidence/normal.csv) use the same mount geometry and eight source taps as the fault study. They switch both signs of 30 and 60 A with a 667 ns command, 12 V bias, 2 Ω driver sourcing and 0.55 Ω sinking, plus the selected resistor on both edges. There is no new branch fault. [All 64 groups](evidence/normal-summary.csv) met the numerical checks. All 32 matched changes from 10 to 15 Ω reduced peak drain voltage by 1.08–15.07 V but increased positive driven channel energy by 22.46–52.66 µJ. At 20,000 identical events per second that extra energy would be 0.45–1.05 W for the affected device. A real motor cycles through different currents and duty ratios.

| Gate Ω | Current magnitude | Highest drain V | Highest idle gate V | Largest channel µJ | Largest damping µJ |
|---|---|---|---|---|---|
| 10 | 30 A | 85.28 | 2.66 | 67.18 | 14.38 |
| 10 | 60 A | 113.63 | 2.55 | 171.82 | 45.08 |
| 15 | 30 A | 76.73 | 2.40 | 90.07 | 13.24 |
| 15 | 60 A | 98.56 | 2.27 | 223.87 | 42.16 |

Keep 10 Ω as the first low-inductance comparison. The 15 Ω option merits attention if the layout cannot limit drain stress, subject to loss and fault-current checks. Neither result addresses the driver's minimum command width, reverse recovery or actual temperature limits.

```sh
python3 -B revb/source_study.py --split "$d/normal.csv"
python3 -B revb/source_study.py --split-compare "$d/normal.csv"
```

## Cooling consequence of the switching waveforms

**The frame cooling decision is still open.** The original thermal study allowed 0.05 W of switching loss per ampere per motor. A sensitivity based on [the ordinary pulses](evidence/normal-summary.csv) gives 0.142 W/A for 10 Ω and 0.175 W/A for 15 Ω. With both motors at 30 A and transistor resistance at 1.4 times nominal, the resulting model no longer clears the 110 °C screen at 2 K/W.

| Assumption, 45 °C ambient | Steady hot spot at 2 K/W | Thermal resistance at 110 °C for both at 30 A | Current per axis at 110 °C and 2 K/W |
|---|---|---|---|
| Original | 103.06 °C | 2.32 K/W | 31.98 A |
| 10 Ω sensitivity | 114.05 °C | 1.85 K/W | 28.91 A |
| 15 Ω sensitivity | 118.05 °C | 1.72 K/W | 27.88 A |

The [calculation](thermal_loss.py) takes the largest ratio of channel plus damping energy to current across the 30 and 60 A trials for each resistor. It applies one event per phase at 20 kHz and uses twice phase amplitude for the maximum sum of absolute phase currents. It projects that ratio linearly, including below 30 A. It charges the common plate with all damping heat and counts the short conduction interval again alongside steady conduction. Those choices can overstate some losses. Missing diode recovery, real gate dynamics and hot switching could increase others. This is a sensitivity, not a measured coefficient or a bound.

The [18 cases](evidence/heat-loss.csv) also project a single burst starting at 45 °C followed by indefinite 9 N·m holding per axis. The plate and local time constants are 2 and 0.1 seconds. At 1 K/W and 1.4 times nominal resistance, a 240 ms burst reached a projected 109.59 °C for 10 Ω and 110.04 °C for 15 Ω. That difference is too small to use as a pass/fail decision about hardware. Require actual switching and thermal impedance evidence. The [earlier reserve results](RECOVERY.md#thermal-budgeting-with-two-loaded-axes) still describe the original loss model only.

The allocator previously accepted a Boolean as 1 A and raised an exception on missing temperature data. The [allocator](thermal_policy.py) now rejects malformed states, currents, time steps and policy flags. Loss of a trustworthy thermal estimate requires independent load support.
