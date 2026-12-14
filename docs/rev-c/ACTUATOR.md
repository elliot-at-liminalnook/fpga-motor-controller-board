# Gearing can save more heat than a new power stage

**Carry the 8 to 1 reference through the controller tests. Compare a 12 to 1 reduction on the heavy joint if the mechanism can tolerate it.** The second case cuts peak motor winding heat from 211 W to 94 W and conduction heat in the modeled drive path from 39 W to 17 W. The motor spins 50% faster and the drive must make smaller current changes. Extra friction, inertia, backlash or a slow motor can erase the benefit.

These are trade studies. The [original three jobs](../../revb/profiles.json) are synthetic. The [owner's heavy-drive objective](../../REQUIREMENTS.md) remains 30 A continuous and 60 A peak. Reducing the current a robot needs does not qualify a lower-current controller for that objective.

## The heavy joint needs peak current to accelerate

The trial's output torque equals motor torque times reduction times the assumed forward efficiency. Acceleration alone takes inertia times angular acceleration. The [same-job calculation](../../revc/evidence/joint.csv) excludes friction, gravity and contact loads here.

| Example | Continuous / peak torque | Torque for proposed acceleration | Current for acceleration | Joint speed |
|---|---:|---:|---:|---:|
| Finger | 0.28 / 0.70 N·m | 0.01 N·m | 0.071 A | 2 rad/s |
| Arm | 3.2 / 9.6 N·m | 2.5 N·m | 7.81 A | 5 rad/s |
| Heavy | 17.28 / 34.56 N·m | 20 N·m | 34.72 A | 12 rad/s |

For the heavy joint, 60 A leaves **14.56 N·m** for all opposing loads during that acceleration. If the motor produces 10% less torque per ampere, the same current leaves only 11.1 N·m. An assumed 17.28 N·m gravity load and a 100 rad/s² acceleration would require 64.7 A even at nominal torque constant. Reduce the acceleration for that case. Never use this estimate to raise the trip threshold.

## Compare winding and gearbox changes on the same output

Every row delivers 34.56 N·m at 12 rad/s with 90% gear efficiency in the nominal example. The table uses peak sinusoidal phase amplitude. Conduction heat includes a common 7.2 mΩ per phase outside the motor. That corresponds to one example switch path and current sensor. Cabling, switching, core losses and auxiliary power are separate. The [full table](../../revc/evidence/drivetrain.csv) includes 1,440 combinations of job, winding, ratio, inertia and supply.

| Turns | Reduction | Nominal A | Phase step for 0.0288 N·m | Motor copper | Drive conduction | Minimum supply nominal / worst trial |
|---|---:|---:|---:|---:|---:|---:|
| Original | 8 to 1 | 60 | 50 mA | 210.6 W | 38.9 W | 15.24 / 16.97 V |
| 1.25 times | 8 to 1 | 48 | 40 mA | 210.6 W | 24.9 W | 18.68 / 20.87 V |
| 1.5 times | 8 to 1 | 40 | 33 mA | 210.6 W | 17.3 W | 22.17 / 24.82 V |
| Twice | 8 to 1 | 30 | 25 mA | 210.6 W | 9.7 W | 29.23 / 32.80 V |
| Original | 10 to 1 | 48 | 40 mA | 134.8 W | 24.9 W | 16.63 / 18.46 V |
| Original | 12 to 1 | 40 | 33 mA | 93.6 W | 17.3 W | 18.38 / 20.35 V |
| Original | 16 to 1 | 30 | 25 mA | 52.7 W | 9.7 W | 22.41 / 24.75 V |

An example eight-cell supply at 23.2 V under load clears the 12 to 1 case by 2.85 V at the drive terminals. The ideal rise from zero to the torque target at the most demanding steady voltage takes at least 280 µs there. The 1.5 times winding fails that voltage check. Test each combination at actual loaded voltage and with cable losses.

The reference current equals the nominal target. If magnet flux falls by 10%, 60 A gives only 90% of the original torque. That distinguishes a controller delivering its requested current from a machine delivering its requested force. The latter fails at that corner. The [calculator](../../revc/actuator.py) records the extra current that would be required. It grants no extra authority.

## The mechanical costs can reverse the result

A motor rotor resists changes in speed. The inertia felt through the gear increases with the square of the reduction. If the rotor supplies 10% of the starting inertia, going from 8 to 12 raises total inertia by 12.5%. If it supplies 35%, the increase is 43.75%. At the latter setting, the weaker-magnet trial takes 34.95 A to accelerate at 12 to 1 versus 37.23 A at 8 to 1. This is a much smaller saving than steady torque suggests.

At 12 to 1 an efficiency of 60% would require 60 A again. In contact, friction and compliance also determine what another object feels. Measure reversal torque, free motion, spring contact and output motion directly. A finer encoder cannot remove mechanical play.

## Real motor listings rule out some combinations

The [manufacturer data log](datasheet-log.md) and [338 mechanical screens](../../revc/evidence/motors.csv) keep catalog torque and rated speed separate. For a 12 to 1 gear at 90%, the example needs 1.60 N·m continuous, 3.20 N·m peak and 1,375 rpm. The manufacturer's current units are ambiguous. These comparisons never turn a listed direct current into a phase-current rating.

| CubeMars model | Result against those three separate demands | What matters next |
|---|---|---|
| RI80 KV75 | 1.45 N·m falls short | Needs at least 13.25 to 1 at the assumed efficiency. At 24 V the rated speed cannot cover that ratio. |
| RI100 KV105 | 1.76 / 4.95 N·m. Rated 1,370 rpm at 24 V, 2,825 rpm at 48 V | At 24 V it misses the speed screen by 5 rpm. The calculated ratio interval is 10.91 to 11.96. At 80% efficiency the 12 to 1 choice misses torque. |
| RI85-PH KV85 | 2 / 5 N·m at a listed 48 V. 3,042 rpm at continuous torque | Worth comparing from 10 to 1. A lower voltage needs a new torque-speed curve. Confirm the electrical time units. |
| RI115-PH KV40 | 5.5 / 16 N·m. 1,430 rpm at continuous torque, 48 V | Its 1,108 g mass and rotor inertia warrant trying a much smaller reduction. |

A [complete AK10-9 V3.0](https://store.cubemars.com/products/ak10-9-v3-0-kv60) lists for $798.90. Its published 18 / 53 N·m and 235 rpm clear the separate output demands. Its 0.8 N·m backdrive number equals about 28 of the fine torque steps. That comparison shows why powered force response needs measurement. Backdrive torque alone cannot predict active resolution. The integrated unit also needs review of shutdown, support, network and recording access.

## How to reproduce and falsify the estimates

The [winding comparison](https://www.mdpi.com/2075-1702/7/4/75) assumes constant slot fill and geometry. Increasing turns by a factor of t lengthens the wire by t and reduces its area by t. Resistance then scales as t². Assume the same magnetic path, so inductance scales as t² and torque per ampere scales as t. For unchanged torque the current falls by t. Motor copper heat stays constant. Insulation, available wire sizes, end turns, saturation and cooling can break this approximation.

The [synchronous motor voltage equations](https://www.microchip.com/content/dam/mchp/documents/OTH/ApplicationNotes/ApplicationNotes/Sensorless-FOC-For-PMSM-using-PLL-Estimator-FW-AN-DS00002520C.pdf#page=8) give the two perpendicular voltage components. With no field weakening the winding needs a rotating voltage of length `hypot(R I + 2 Kt ω / 3, p ω L I)`. Here ω is mechanical motor speed, p is the number of pole pairs and Kt uses peak current. This convention makes electrical power equal to 1.5 times the in-phase voltage times current. The model uses seven pole pairs for the synthetic fixtures and allows 90% of the ideal linear voltage. A change in current also needs `L dI/dt`.

The [input record](../../revc/evidence/joint.json) lists discrete resistance, torque constant and inductance multipliers. They test sensitivity to changes as large as +30%, ±10% and −45% to +15%, respectively. They are neither simultaneous measured conditions nor a guarantee between points. The example pack spans 2.9, 3.7 and 4.2 V per cell at the drive. These are trial voltages only. The analytical checks cover power balance, steady speed, limiting voltage, winding scaling and a stationary current step. Thermal equilibrium, gearbox loads, magnetic saturation curves, braking and peak duration remain open.
