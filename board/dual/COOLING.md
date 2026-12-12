# Rev A cooling and current limits

**Hold for physical qualification.** Keep assembly on the front. Provide a
removable, electrically insulated cooling interface under both bridges.
Use a chassis only if it passes the same temperature, contact and isolation
checks as a dedicated heatsink. Board area alone is insufficient.

## Proposed operating limits

Treat 30 A per motor as a continuous design target, 60 A as a two-second
boost, both expressed as peak winding current. Include field weakening and
holding current in that vector. Budget at least 58 seconds at or below
30 A between full boosts. Reduce sooner on high temperature. Require
measured recovery before restoring boost. Use the lower of these, motor,
pack, wiring and brake limits. A hot restart must not reset the thermal
budget. A joint must transfer load to independent support if the remaining
torque cannot hold it. Verify this before suspending any load.

The [switching model](../../sim/08_dead_time_and_overcurrent/dual.py)
checks the driver at 300 mA source and sink. Using faster reset settings
understates heat and is prohibited. The original indefinite 60 A claim
fails the one-device worst case at 147 °C on a 50 °C frame. Even the
reference motor stalled indefinitely gives 138 °C at 70 A and 150 °C at
76 A at fixed hot resistance. These failed continuous-duty conditions
remain OPEN in [the local model](../../sim/06_heat_path/dual.py). The
acceptance tests use the owner's burst and derating requirement.

## Simulated cooling comparison

[The complete thermal network](../../sim/23_thermal_dual/run.py) uses
40 °C ambient, 125 °C resistance, both reference motors stalled, initially
soaked at 30 A. Each of 200 cycles has 2 s at 60 A and 58 s at 30 A.
The table gives junction temperatures at cycle endpoints. It excludes
local brake heat, solar load, enclosure heating and loss of fan power.

| Sink to air, °C/W | Steady 30 A | First boost | Hottest endpoint | Final sink |
|---:|---:|---:|---:|---:|
| 0.10 | 72.2 | 96.4 | 96.5 | 44.9 |
| **0.25** | **79.2** | **103.4** | **103.9** | **52.3** |
| 0.50 | 90.9 | 115.2 | 116.2 | 64.6 |
| 1.00 | 114.4 | 138.6 | 140.8 | 89.1 |
| 2.00 | 161.3 | 185.6 | 189.9 | 138.3 |

Values beyond 125 °C indicate failure. The network assumes the heat capacity
of 300 × 146 × 5 mm of aluminium with uniform temperature. It uses a
37-node numerical solution and an independent solution separating average
temperature from differences among devices. For a simultaneous 70 A stall
from 60 °C, both predict crossing 125 °C in about 3.5 seconds. A bare
board in still air has an estimated 11–26 A continuous per motor turning,
19 A at the middle assumptions. This range cannot support the target.

## Mechanical and purchasing decision

| Option | What to price | Constraint |
|---|---|---|
| Existing chassis | Machined contact lands, insulation, clamp, inspection time and assembly | Lowest incremental material cost if the installed chassis dissipates the heat and remains cool under other robot loads |
| Dedicated assembly | Spreader, insulating interfaces, clamp, fin stack, guarded fan, wiring, monitoring and service access | Use as the design basis. Target **0.25 °C/W or lower** as installed at the worst ambient. Include the fan's load separately |
| Bare PCB | No added hardware | Reject for 30 A continuous on both channels |

Neither assembly has an approved price or part number. The PCB estimate
excludes both. Obtain installed costs including machining, fasteners,
inspection and replacements before choosing. A flat plate of the modeled
mass alone does not establish a sink-to-air resistance.

- Allow at least 162 mm² of usable back copper per MOSFET. The calculation
  assumes 90 filled 0.30 mm holes per tab and a 25 µm copper wall. Check
  actual finished copper, wetting, fill and solder voids on samples.
- The model uses 0.5 mm compressed insulating material at 3 W/(m·K),
  giving 1.03 °C/W per device in the material alone. Measure both contact
  resistances, thickness, compression, flatness and spreading. Prove
  isolation between live islands and chassis through heat cycles and
  vibration. Solder mask alone is inadequate.
- Use local lands on a relieved plate. Keep clear of terminal pins, leads,
  wire joints, back copper outside the thermal areas, fasteners, the module
  and isolated CAN region. Validate clamp load and board bending. The six
  board mounting holes alone do not establish uniform pressure.
- Characterize both motor sensors, tab-to-sensor delay and gradients,
  shunts, terminal joints, buck and driver temperatures. Repeat with a
  blocked rotor, uneven loading, repeated restarts, disconnected sensor,
  fan loss and degraded contact. Confirm the actual assembly stays within
  all component limits and fails safely. No cooling rating is released.
