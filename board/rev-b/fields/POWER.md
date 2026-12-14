# The brake startup and logic supply changes remove two simulated faults

**PCB `bffa57f7` passes the [steady supply checks](../qualification/SUPPLIES.md) but leaves the FPGA exposed to [a failed regulator](../qualification/CUTOFF.md).** The 5 V calculation now includes the 150 nA feedback current limit at U901. Keep the normal, alarm and absolute voltage comparisons separate.

**Keep the brake driver and reference changes.** The [new regulator and start circuit](../qualification/LOGIC.md) supersede the 3.288 V setting used in this comparison. Read the voltage ranges below as results on the named earlier board. The original parts allowed a false brake command during a simulated 2 ms power-up. A separate tolerance calculation showed that a healthy logic supply could trip the shutdown circuit. The proposed correction fits the same pads and preserves automatic braking without the FPGA or its 3.3 V supply.

The comparison uses [the preceding design](../README.md#the-board-now-measures-its-own-branch-current-reference) at Git revision `2bc40a7` and revised PCB SHA-256 `a226ccad1ae0c361fdc0289e1aace5de5d41a6620c7ce8a4f3ce96b56903e42e`. Results are calculations at 100 °C copper temperature or circuit simulations. The [parts register](../datasheet-log.md#brake-startup-and-rail-thresholds) identifies the component data and their limits.

## The sequenced board keeps all five monitored voltages inside their windows

PCB `687ca4dd` passed the 0.07 to 0.05 mm refinement tests. The largest change in the extrema of loaded supply contacts was 0.263 mV against a 0.5 mV limit. For the primary 48 V load cases with nominal component values, the regulator-fed contacts span 3.228–3.295 V, 4.949–5.039 V, 15.286–15.427 V and 12.076–12.119 V. The [socket calculation with tolerances](../qualification/LOGIC.md) also includes regeneration. The smallest healthy margin to a 3.3 V alarm is 75.07 mV. The timing screen puts the earliest brake enable 13.73 µs after the reference settles enough to avoid a false request. Neither result bounds the response to a physical short circuit.

## Two independent brake switches can now wait for the reference

Both channels compare a fraction of the battery link voltage with a 2.5 V reference. A slow reference initially tells the comparator that a healthy link is too high. If the driver is awake, it can start heating the external resistor or load the battery precharge circuit.

| First circuit | Current circuit | Effect |
|---|---|---|
| UCC27524DR | 2EDN8534FXTMA1 | Raises the typical supply turn-on from 4.1 to 8 V. Both use the same pin order. |
| LM4040C25QDBZR | LM4050AEM3-2.5/NOPB | Tightens the temperature tolerance of each reference. The two brakes and supply monitor still use separate parts. |
| 6.8 kΩ and 100 nF | 15 kΩ and 1 nF | Cuts the resistor-capacitor time constant from 680 to 15 µs. Bias drops from about 1.41 to 0.64 mA per reference. |
| 453 kΩ feedback, 3.92 kΩ upper monitor | 448 kΩ feedback, 3.83 kΩ upper monitor | Sets the supply 30 mV lower. The upper trip also moves down by 22.5 mV. |

The [ramp calculation](guard_screen.py) solves a rising voltage across the bias resistor and filter, limited by a 2.5 V shunt. At 6 V/ms the old network reached only 4.08/e or 1.501 V after 680 µs. A second calculation checks the exponential tail once the supply reaches 12 V. The tests require agreement within 10⁻¹² V on the first example. The revised network uses an earliest driver turn-on of 7.3 V from the minimum falling threshold plus minimum hysteresis. Verify this inferred bound with the supplier.

[The independent circuit model](brake_spice.py) uses ngspice 47. It includes the physical divider, feedback, 100 pF filter, typical driver bias, a 44 Ω sink and an assumed comparator delay of about 1 µs. It uses a smooth switch, a 1 Ω shunt above regulation and a linear 8 nF gate load. These are behavioral approximations. The simulated source holds the link steady regardless of gate command. The gate voltage test detects unwanted drive and cannot establish current through a partially enhanced transistor.

| Fixed link | 12 V rise time | Channel 1 gate above 4.5 V, previous | Revised | Meaning |
|---|---:|---:|---:|---|
| 50.4 V | 2,000 µs | 138.5 µs | 0 | Normal supply rise with a precharged link |
| 50.4 V | 1,750 µs | 206.6 µs | 0 | Shortest specified supply ramp with the larger filter tolerance |
| 50.4 V | 68.57 µs | 182.6 µs | 0 | Fast recovery screen |
| 50.4 V | 12 µs | 175.3 µs | **3.52 µs** | Forced fault outside the onboard charge model |
| 60 V | 2,000 µs | 1,446.4 µs | 982.7 µs | Brake still requests energy removal after power returns |

Across 72 runs the pre-clamp ramp error stayed below 0.004 mV versus a 1 mV test limit. Changing from Gear integration to trapezoidal integration and halving the step changed the gate duration by at most 0.072 µs. The test limit is 0.65 µs. Both brake channels passed the normal ramp tests. The 60 V case ends 200 µs after full supply. Its shorter drive time shows the cost of waiting longer. **No autonomous braking is guaranteed while the brake supply is absent or starting.** The system must handle this interval with separate energy management.

## A forced 12 µs supply rise remains a fault

The [charge screen](inrush.py) counts 49.4 µF nominal directly across the brake rail. Raising it by 12 V in 12 µs would take an average of 49.4 A. Even at 10 µF effective the specified 1.75 A high end of the peak-current setting takes 68.57 µs. The revised 16.95 µs filter corner reaches 2.5 V about 13.73 µs before the earliest driver enable in that example. At 1.75 A, 8.42 µF would provide 10 µs of lead in the ideal ramp model. That lead is a sensitivity point, not a certified startup delay.

Keep the 1 nF capacitor until there is evidence on interference. Smaller capacitance trades filtering for speed. Confirm actual capacitance and power sequencing, especially after an interrupted start. The peak-current setting cannot limit external injection or prove an instantaneous current bound. Loss of the rail or either of the two brake cables, regulator failure, a shorted switch, isolation failure and back-driven motors on an unpowered board remain distinct system faults.

## The logic monitor now clears the expected regulation range

The [revised monitors](TRIPS.md) use the LM2901B. The [window calculation](guard_screen.py) applies opposite component errors to the supply and detector. It sweeps both auxiliary loads against idle and 11 motor current snapshots. At each location it uses the actual ground and supply voltages. A 0.1% resistor gets an additional 0.25% variation for 100 °C change. The standard 1% series gets 1% additional variation. The two reference error budgets are 47 and 16.2 mV including bias current variation. Comparator offsets and input bias come from the extended-temperature tables.

At zero plane gradient the old high limit could be 3.69 mV below the highest regulated output. The [tests](tests_guard.py) preserve that example and the false brake command. With the actual wiring, the smallest high margin changed from −2.4 mV to +48.9 mV. The smallest low margin is now +89.0 mV. The 5 V, 15 V and brake rails have static margins of at least 137, 577 and 1,258 mV respectively. These values exclude ripple, leakage at feedback nodes, transients and aging.

The regulator and its return connection matter together. With a 20 mV lift at the regulator and a 19 mV lift at the divider, a 448 kΩ to 100 kΩ feedback pair produces 3,288 + 20 + 4.48 = 3,312.48 mV at the pickup. The script checks this example within 10⁻¹⁰ mV. The complete bank supply estimate at the module sockets is 3.183–3.396 V. A fault can reach 3.521 V before the high detector changes state. This exceeds the [3.465 V recommended maximum for the bank](../datasheet-log.md#brake-startup-and-rail-thresholds). The monitor removes motor permission. It cannot disconnect the bank supply. Do not assume valid logic during a fault.

| Threshold referred to the branch shunt | Modeled range |
|---|---:|
| First brake rising | 53.22–55.06 V |
| First brake falling | 51.21–53.25 V |
| Second brake rising | 54.49–56.35 V |
| Second brake falling | 52.42–54.50 V |
| Bridge overvoltage trip | 58.05–59.99 V |

The two brakes can exchange turn-on order. They must operate independently. The first falling threshold stays above the 50.4 V full-pack study point. The largest brake rise threshold remains below the smallest bridge trip in this static calculation. Cable inductance, comparator delays, finite capacitance, brake pulse limits and motor energy determine the actual overshoot. The table sweeps the driver input from open to 50 kΩ pulldown because the datasheet gives a typical bias only. Ranges include different part samples and cannot establish hysteresis within one sample.

## Auxiliary power affects cooling and startup

Budget the **whole controller**, including the six floating supplies and the module. The [load table generator](rail_budget.py) uses two scenarios at 48 V. The first assumes 20 kHz switching, a 500 mA module feed and 150 mA sensor feed per axis. The higher case combines 40 kHz, 1 A and 400 mA per axis with larger converter losses. It is a sensitivity test. It does not describe the owner's duty cycle.

| Supply or loss | Study | Higher case |
|---|---:|---:|
| 3.288 V output | 0.403 A | 0.756 A |
| 5 V output including 3.288 V input | 1.094 A | 2.398 A |
| 15.39 V output including 5 V input | 0.912 A | 2.143 A |
| 12.09 V brake and monitor supply | 0.022 A | 0.042 A |
| Total auxiliary draw at 48 V | 16.89 W | 42.64 W |
| Loss in one floating converter | 0.823 W | 2.178 W |
| Loss in one local 5 V linear regulator | 0.127 W | 0.200 W |

The total includes the bleeder and estimated external sensor draw. It excludes traction and braking. Do not add the nested rows to it. The 15 V converter uses an assumed efficiency of 88% or 80%. The floating supplies use 30% or 22%. TI's efficiency graphs describe a different secondary voltage. Check input power, temperature and the safe operating area at each location. The high case puts enough heat into the converters to make it unsuitable as a continuous rating.

The [detector change](DETECTOR.md) on PCB `b87a0743` adds about 0.89 W in the study and 2.60 W in the high case. Each 3.9 kΩ feed draws 1.96 to 1.97 mA averaged at half duty with its diode anode taken as 0 V. The high case budgets a continuous −0.5 V anode and minimum resistance on each side to challenge each rail separately. Simultaneous full duty of both switches in one leg is forbidden. The table includes that deliberately excessive sum for a supply stress check. The spatial model assigns the resistor heat to its own pads.

The [new gate capacitors](SWITCH-TRIAL.md) add 0.457 W and 1.349 W to the two 48 V totals compared with `64414c7`. At 20 kHz the intrinsic 110 nC assumption draws 2.2 mA. The added 3.3 nF draws another 1.008 mA at 15.275 V. The higher case includes 5% more capacitance. Neither total includes driver current from unmodeled internal clamp activity.

The 68 Ω feed to each phase sensor drops 0.8432 V at 12.4 mA. That leaves 14.4318 V and 0.12695 W in its linear regulator with 10.4 mA delivered at 5 V. The higher case assumes 175 nC. The hand checks require agreement within 10⁻¹⁰ in the indicated units and balance all terminal loads and losses against the complete input.

The [supply calculation](rails.py) puts these currents at component pins. It includes the converter ground currents. It divides module demand among the connector contacts and assumes no short between distant returns inside the module. [Superposition](rail_result.py) applies both motor current and those auxiliary currents. In isolated braking it reduces current to the brake loads to supply the board, so battery current stays zero.

On the earlier board with two current samples, the first 60 A load scenario draws 60.322 A from the branch. With ideal devices the new reference reduces the error from −0.685 to −0.073 A. During the isolated two-motor 120 A stress snapshot the error changes from +1.806 to −0.0008 A. Both use the nominal 3.288 V scale. The [earlier ground-only comparison](README.md#a-spare-input-can-distinguish-braking-current-from-battery-current) used 3.3 V throughout. Require calibration of the actual amplifier gain, shunt, reference ratio, converter gain and timing before using the readings for power allocation.

### The startup ramp can slow down

The [nominal capacitors](inrush.py) on the 15.39 V output add up to 463.3 µF. A 3.5 ms ramp needs 2.04 A for charging alone. Combining 110% capacitance with the shortest 1.75 ms ramp would require 4.48 A. The LM5013 can limit current and extend the ramp. Its electrical table on page 7 specifies 3.7–5 A, while the prose on pages 13–14 uses 3.2 A. Retain both cases. Power-good sequencing holds off the downstream 5 V supply initially. Confirm the overlap with all six floating modules starting and with the actual effective capacitances. Check loop response on the distributed logic load. The [voltage standard](METER.md) raised the nominal capacitance from 66.91 to 67.91 µF. This exceeds the largest checked 44 µF combination for 2.2 µH in TLV62569 table 4.

Each floating rail has 44.2 µF nominal. At 110% capacitance the model needs up to 33.9 mA to reach the secondary undervoltage threshold in 28.4 ms with the assumed maximum sensor load already active. Reaching 15.275 V in 25 ms would require about 54.4 mA and 0.83 W at the end. The latter is a study target. The 28.4 ms timer refers to starting the feedback controller. It does not guarantee full regulation by then. TI advises keeping startup loads low. Test stalled startup, failed bias indications and brownouts before trusting an arm sequence.

## Reproduce the checks on a matching board

Run these in `board/rev-b` after [metal extraction](README.md#how-to-rebuild-and-check-the-field-calculation). The 0.05 mm return solve uses several gigabytes. Keep it separate from other large jobs. Inspect `out/fields` for the tables, including individual terminal loads, board hashes, supply voltages and the SPICE decks.

~~~sh
(
  set -e
  source geometry_env.sh
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B fields/tests_guard.py -v
  python3 -B fields/rail_budget.py
  python3 -B fields/rails.py --h .14 .07
  python3 -B fields/rails.py --h .05 --nets 3V3 5V DRV15 SAFE12 LINK
  python3 -B fields/rails.py --h .05 --nets GND
  python3 -B fields/rail_result.py
  python3 -B fields/guard_screen.py --strict
  python3 -B fields/inrush.py
  python3 -B fields/brake_spice.py
)
~~~

The original 0.14 to 0.07 mm comparison missed the 0.5 mV target by 0.276 mV at the module. The 0.07 to 0.05 mm comparison on board `576fcf2ebf49` changed rail extremes by at most 0.258 mV. The largest change in a brake threshold was 0.183 mV against a 5 mV limit. A code boundary in the 12-bit converter can move even when the analog change is small. The numerical check uses continuous estimates before quantization.
