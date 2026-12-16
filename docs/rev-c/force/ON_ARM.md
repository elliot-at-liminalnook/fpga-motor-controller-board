# The optical sensor avoided premature touch on the moving arm

**Keep the independent strain measurement.** With a calibrated return spring, an optical sensor avoided two premature touch decisions in twelve simulated assemblies. It only completed eight of the twelve tasks. The strain gauge completed ten but falsely signalled touch twice. One of those mistakes led to a collision inside the tool when the power cut out.

## A clean signal can lead to an early step

The same [moving arm](FLIGHT.md) and [timing rule](WAIT.md) ran with a [strain gauge](../../../revc/force/evidence/shadow_bridge.csv) or the [two-channel optical sensor](../../../revc/force/evidence/shadow_arm.csv). Both used the same [guide calibration](GUIDE_FIT.md), 0.318 N nominal return, 3.5 N·s/m nominal damping, 200 ms reach and [independent optical cutoff](INTERRUPTER.md). The actual spring and housing parameters match by device. The coarse arm check always has access to a strain reading. The local pressure controller receives only the selected instrument.

The gauge declared touch 20.6 and 21.3 ms before real contact in devices 2 and 33. Both triggered protection. Device 33 compressed the carriage stop by 7.14 µm. With the optical sensor, device 33 completed the task. Device 2 failed to show stable contact before the deadline and the controller released it without trying the change.

Devices 37, 38 and 40 reported a stable optical hold about 49 ms after detecting contact. Their filtered pressure in the 18 ms before the change still averaged about 0.95 gram-force (gf). A command for 0.25 gf more produced increases of 0.321–0.323 gf. The allowed upper bound is 0.3125 gf. The gauge timed these changes later. Increasing the minimum wait while retaining the stability check is worth testing. Among the six earlier tools in this comparison, guide calibration lifted optical task completion from one to five.

## Damping and early cutoff work together

The [36 additional arm tests](../../../revc/force/evidence/shadow_fault.csv) use nominal hardware, with two detectors sharing one light source for pressure. A different optical slot can cut power when the spring compresses too far or too quickly. At 460 ms the arm is still and the tip holds 1 gf. Faults change readings in the pressure controller. The independent coarse path keeps its own reading.

| Fault | Both optical functions working, peak | Coil denied after | Separate limit stuck bright, peak |
|---|---:|---:|---:|
| Pressure stuck at zero | 1.28 gf | 3.65 ms | 47.62 gf |
| Pressure sign reversed | 1.29 gf | 2.50 ms | 110.50 gf |
| Position sign reversed | 1.46 gf | 0.90 ms | 63.99 gf |

The first seven injected faults all led to shutdown and none reached the backing or the carriage stop. Moving to a slower arm approach, a deeper park, stronger damping and optical pressure feedback changed several things together. This comparison alone cannot give all the credit to damping.

In the stuck-bright case with reversed pressure, the coarse arm controller requested a retreat after 8 ms. The local drive kept permission. The peak still exceeded 110 gf. Adding 80 mV downstream of the checked voltage command escaped all nominal checks and the tool still passed the pressure test. A simulated 0.5 to 1.5 times common brightness step on the pressure sensor passed. A factor of 0.25 or 2.0 caused shutdown. Different changes in the two channels and simultaneous loss of both flags can evade that check.

The nominal case with finer integration changed the overall peak from 1.295 to 1.283 gf and the worst step error from 0.041 to 0.058 gf. The pressure test still passed. Abrupt contact reached 5.136 gf with no shutdown. These cases leave physical protection, contact response and release on hold. [Rebuild](../../../revc/force/README.md#compare-readouts-on-the-moving-arm).
