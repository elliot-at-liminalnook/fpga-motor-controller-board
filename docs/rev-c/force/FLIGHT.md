# The tip can strike before pressure control starts

**Keep the moving tip behind its starting position during the arm's approach.** At a nominal 0.20 mm gap, a nearly 38 mm arm movement produced an unplanned 17.15 gram-force (gf) strike. Parking the tip 0.75 mm back prevented that first strike. The highest force through the entire 1 → 1.25 → 1 gf task fell to 1.274 gf. When the arm lost authority during the approach, the same tactic still allowed a 250.5 gf strike.

## The moving tool reacts back on the arm

The [arm fixture](../../../revc/force/mounted.py) puts the [pressure tool](STYLUS.md) on the [two-joint model](FLOAT.md). Two emulated Cortex-M4 current programs drive the shoulder and elbow through flexible transmissions. Each joint also has a brake shaft. The links are 240 and 160 mm. The vertical load includes a 70 g tool. The 16 g carriage and 50 mg face can move independently along a vertical guide. In this first comparison constant balancing forces cancel their weight relative to the housing. Both still contribute to the arm's gravity load. The controller starts from rest.

The arm moves from 20 to 140 ms. Its nominal joint goals of 0.08 and 0.04 radians give 38.33 mm of vertical reach. Positive force presses upward. Both controllers see the delayed gauge signal. The coarse arm task rechecks at 2 kHz with 0.05 N resolution and a 0.5 N withdrawal threshold. The pressure controller works at 20 kHz and receives new force samples at 7.2 kHz. The pressure code and independent command observer run on the host. Only the two main joint current programs run on emulated processors here.

The model removes the moving tool's vertical contribution to rigid payload inertia. It applies equal and opposite reactions and integrates the winding, both suspended masses and arm together. Across [46 runs](../../../revc/force/evidence/mount_flight.csv), independent total stored energy reconstruction differed by under 0.004 nJ. The largest accumulated work discrepancy was 26.3 µJ for the whole system and 0.061 µJ for the tool alone. That arithmetic check says nothing about the accuracy of assumed friction, damping or braking.

## Adjust pressure only after a good landing

The extended comparison keeps the coil near mid-stroke. The parked comparison holds it back during the first 132 ms and then returns it toward centre. Both begin a 6 mm/s search at 173 ms. The pressure increases at 291 ms, decreases at 327 ms and opens at 363 ms. Scoring uses 18 ms at the end of each phase and the [same change and peak limits](STYLUS.md#measure-a-real-force-change-at-both-speeds). The trial must avoid early contact, withdrawal, denial, overload and false arrival.

| Nominal gap | Peak before search, extended | Closest approach before search, parked | Actual increase, parked | Actual decrease, parked | Passed when parked |
|---|---:|---:|---:|---:|---|
| 0.06 mm | 21.92 gf | 0.118 mm | 0.250 gf | 0.230 gf | Yes |
| 0.10 mm | 20.68 gf | 0.158 mm | 0.249 gf | 0.229 gf | Yes |
| 0.15 mm | 19.01 gf | 0.208 mm | 0.250 gf | 0.230 gf | Yes |
| 0.20 mm | 17.15 gf | 0.258 mm | 0.255 gf | 0.230 gf | Yes |
| 0.25 mm | 15.06 gf | 0.308 mm | 0.276 gf | 0.229 gf | Yes |
| 0.30 mm | 12.64 gf | 0.358 mm | 0.360 gf | 0.229 gf | No |
| 0.35 mm | 9.69 gf | 0.408 mm | 0.503 gf | 0.229 gf | No |

At the two longest gaps, touching late shortened the first hold. The increase includes the tool catching up. On four of six previously varied tools at the same nominal gap the opposite happened. The gauge registered acceleration as touch and pressure control started early. Timing the increase from the arm clock alone cannot address either failure. Doubling the resolution on the nominal arm trial changed the peak from 1.274 to 1.266 gf. Changing the near-surface damping at 100 N/mm changed 1.368 to 10.97 gf.

## Cutting power still leaves motion

The [clearance challenge](../../../revc/force/evidence/mount_flight.csv) increased main transmission play to 0.12°. The shoulder check crossed its angle threshold. Offsets below are distances from the simulated wall. The reference point on the tool housing can travel past the nominal contact plane while the tip retracts. The model cannot test collision of other structures.

| Time from start | Simulated event |
|---|---|
| 128.05 ms | Shoulder check vetoed motion. At frame end the housing was 0.839 mm short and moving at 227 mm/s. The face was still 1.390 mm short and moving at 341 mm/s. |
| 128.15 ms | Arm power removed and coil voltage set to zero. The winding remains a closed circuit. |
| 133.00 ms | First contact in this 50 µs frame. |
| 136.95 ms | Peak reached 250.5 gf. |
| 149.90 ms | Housing reached 1.467 mm past the nominal plane. |
| Last 18 ms | Force still reached 8.0 gf. |

## A good force trace can hide a fault

The [local authority check](../../../revc/force/wrist/direction.hpp) watches sample sequence, age, displacement, current, pressure, voltage and permission. It can deny power independently of normal control decisions. It shares sensors and does not model independent hardware. Injected faults begin at 285.5 ms on the 0.20 mm trial.

| Fault | Result |
|---|---|
| Stop updates | Denied after 0.55 ms. |
| Keep delivering zeros to pressure control | Peak 60.15 gf. The arm withdrew using its own copy of the gauge. The local check never denied power. |
| Reverse pressure | Peak 305.8 gf. The pressure limit tripped after 6.05 ms. |
| Reverse displacement | Peak 79.50 gf. The travel limit tripped after 18.25 ms. |
| Reverse current | Current check tripped after 3.60 ms. |
| Add 50 mV before voltage comparison, or remove local grant | Immediate local denial. |
| Add 80 mV after voltage comparison | All ordinary pressure tests passed. Both checks missed the disturbance. |
| Expire the plan or change a joint word by one count | Main monitor denied at injection. Tool lost permission 0.10 ms later. |

Treat these as open engineering failures. A believable pressure reading cannot replace a separate observation of the mechanism or a bound on post-stop travel. [Rebuild the experiments](../../../revc/force/README.md#replay-the-moving-coil-tool).
