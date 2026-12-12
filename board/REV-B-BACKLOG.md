# Revision B decisions in priority order

The [owner priorities](features.md) apply to the installed robot. These
are proposed experiments and decisions. Rev A stays on hold. Resolve
any applicable release blocker before spending money on either revision.
See [status](STATUS.md) for tested versions.

## 1. Keep a normal command inside the switch and driver limits

- Measure the bridge loop including capacitor mounting, package leads and
  returns. Compare the fitted 100 V device, [150 V candidate](../sim/02_gate_drive/MITIGATION.md)
  and damping close to each half bridge. Require both VDS waveforms,
  VGS, VM and VDRAIN at the real pins, across current direction, temperature,
  voltage, command width and cable spread. Establish switching energy,
  safe operating area, dead time and shutdown response. A short must be
  interrupted without damage within the specified fault envelope. Continuing
  to drive a short is outside the requirement.
- The screened alternative saves about $5 on twelve devices using mixed
  price breaks. It adds up to 0.72 W per fully conducting device at 60 A
  using the two 25 °C maximum resistance figures. The actual thermal
  difference depends on duty and hot resistance. Verify tab, lead fit,
  availability and the driver before a substitution.
- Verify the current amplifier edge response. [Fixed sampling offsets](../sim/11_inline_current_sensing/DUAL.md)
  leave large errors in the disturbance model. Compare synchronized
  sampling of two quiet phases with a third simultaneous converter and
  fewer multiplexed channels. Recheck converter settling, latency,
  missing-phase coverage and false trips at modulation limits.
- Provide receiver diagnostics or independent motion feedback for lost
  feedback. Require mechanical load retention independent of the power
  electronics. Verify the stop path with the real suspended load.

## 2. Size the robot power system from a duty trace

Capture simultaneous shaft speeds, torque commands, DC current in both
directions, bus voltages, BMS permissions, temperatures and stop intervals.
Include maximum payload, downhill motion, an isolated branch, a locked
joint and a full pack. Record reflected inertia and external power.
The owner has supplied no numeric robot duty cycle. Keep assumed examples
separate from measured data.

- Compare a shared distribution unit with per-board protection using
  [installed costs](dual/EXTERNAL.md#robot-level-cost-screen). Validate
  current sharing, blown branch fuse, unplugged cable, communication
  loss, welded contactor and a brake stuck on. Each isolated drive still
  needs an available local energy path. Support a standalone harness.
- Compare one direct bidirectional pack sensor at distribution plus local
  DC-link monitoring against a sensor per board. A 100 µΩ shunt would
  give 7 mV and dissipate 0.49 W at 70 A by Ohm's law. At 359 A it
  sees about 36 mV. This is a sizing example. Check surge energy,
  bandwidth, offset at low current, common mode, Kelvin routing and
  isolation against a magnetic sensor. A pack sensor cannot see energy
  circulating between motors or through an isolated local dump.
- Allocate measured headroom by demand with a reserved local fallback.
  With two active axes and 30 A total, 5 A and 25 A demands leave 10 A
  stranded under the 15 A equal split before estimator reserves. A
  controller must never count another axis's predicted regeneration as
  guaranteed capacity. Bound message age, race conditions and step
  response. Maintain independent hardware protection.

## 3. Recover sustained torque without assuming a large cooler

The present [thermal trial](dual/COOLING.md) uses a 240 ms boost and
58 s recovery. A 60 A burst for 0.24 s rather than 30 A adds
(60² − 30²) × 0.24 = 648 A²s per winding request. That proxy ignores
rotor angle, switching energy and thermal coupling. Fit an observer to
measured junction, shunt, motor and plate temperatures with varying
airflow. Track separate fast and slow thermal states across both axes,
shutdown and reset. Validate hot restarts, stalled angle pairs, detached
sensors, missing fan, degraded interface and uncertainty bounds. Compare
a frame contact and a removable heatsink by sustained torque, mass,
installed cost and serviceability. Keep conservative fallback behavior
until validated. Do not recover thermal credit by cycling power.

## 4. Buy a repeatable process

- Obtain comparable quotes for the present four-layer board, selective
  via filling and a larger layout moving vias outside lands. The
  [stencil and hole study](dual/STENCIL.md) finds 1,582 paste overlaps.
  Never omit fill by editing the drill list. Recalculate loop area,
  plating current, temperature and assembly yield for any relocation.
- Price a front-only assembly with the present sockets and a less
  demanding module interface. Compare connector sourcing, signal timing,
  test coverage and total assembled yield. A larger FPGA is acceptable
  if timing or new diagnostics need it. Require a new pin and power review.
- Obtain a second source for [constrained parts](dual/AVAILABILITY.md),
  starting with bulk capacitors and the logic and sensor packages. Check
  voltage, bias, ESR, ripple lifetime, body, land, orientation, order
  quantity and lead time. Confirm cooling hardware, PCB copper, brakes,
  wiring, contactors and connectors on the installed mass and price sheet.
