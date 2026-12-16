# Wait for a credible hold before adding pressure

**Wait for a stable signal and give up if it arrives too late.** In ten simulated approaches, waiting for the first press to settle completed six full tests. A 196 ms timer also completed six, with smaller errors. The 118 ms timer completed two. A false touch signal and an abrupt surface can still defeat this rule.

## Timing can make a gentle command push much harder

The [two-joint arm](FLIGHT.md) carries a moving-coil pressure tool. The [spring return](RETRACTION.md) totals 0.318 N at centre, the damper gives 3.5 N·s/m and the carriage parks 2.40 mm back. The arm moves for 200 ms. The tool begins its 4 mm/s search 316 ms after the start.

In the [timing comparison](../../../revc/force/evidence/touch_trigger.csv), both programs request 1 gram-force (gf), add 0.25 gf for 64 ms, remove it for 64 ms and release. We compare the final 18 ms of each hold and require each change in actual mean force to be within 0.0625 gf of the request. The [peak and release tests](STYLUS.md) still apply. A short trial without a step fails the task even if it ends clear.

| Nominal gap | First contact | Actual rise with 118 ms wait | Time of sensor-triggered step | Actual rise with sensor |
|---:|---:|---:|---:|---:|
| 0.06 mm | 362.65 ms | 0.241 gf | 427.65 ms | 0.238 gf |
| 0.20 mm | 397.55 ms | 0.628 gf | 464.40 ms | 0.279 gf |
| 0.25 mm | 412.75 ms | 0.883 gf | 470.35 ms | 0.306 gf |
| 0.35 mm | 438.55 ms | 1.228 gf | 497.25 ms | 0.284 gf |
| 0.45 mm | 463.85 ms | 0.870 gf | Cancelled | — |

The sensor rule uses the preceding sample. Wait over 45 ms after the device reports touch. Require an uninterrupted 18 ms within 0.10 gf of 1 gf and relative speed at most 1.8 mm/s. Give up at 512 ms and retract. An independent sliding-window calculation checks every command against the past measurements. The rule cannot read true wall force.

## A longer timer can be more accurate

With the [full 196 ms search budget](../../../revc/force/evidence/touch_late.csv), a fixed 512 ms step completed the same six gaps. Its worst error on either change was 0.0133 gf after rounding up. The sensor rule's worst was 0.0563 gf. In those six cases the sensor initiated the change 14.75–84.35 ms sooner, a median saving of 44.6 ms.

At 0.65 mm the longer timer sent its increase before the tip had touched. Force rose by 1.226 gf between the scoring windows. The sensor rule cancelled at 512 ms and stayed clear. Both scored a failure. For a known stationary object, use the extra settling time if available and keep a contact requirement. With uncertain reach, skipping an unearned increase is itself useful.

## Extra time still needs authorization

The old arm test ends at 400 ms. I kept that boundary and added a distinct [permission to stay at the endpoint](../../../revc/force/wrist/continue.h) until 700 ms. It requires an already completed one-way trajectory in the schedule. It cannot authorize a fresh move. It preserves session and sample counters, policy state, expiry and the independent joint command comparison. The simulated second identifier is a test value. It provides no evidence of secure provisioning, an actual message link or a second working processor.

In [ten boundary challenges](../../../revc/force/evidence/touch_boundary.csv), the monitor denied the command at 400.00 ms. The tool lost permission 0.10 ms later. Peak pressure was 0.319 gf. Challenges include missing, repeated and wrong identifiers, expired and stale samples, missing authority and a one-code change. The reported reason for the changed motor code belongs to the command comparator. Expiring 1 ms earlier or 100 ms later still caused shutdown. This model has no automatic restart.

## Good timing cannot repair a bad estimate

Only one of [six changed tools](../../../revc/force/evidence/touch_spread.csv) passed. Two missed the wall, one barely contacted it, one peaked at 1.658 gf and one falsely entered contact mode 28.7 ms before touch. That last tool peaked at 3.390 gf. Abrupt onset of surface damping on the nominal device gave a 5.136 gf peak with an otherwise accurate change. At 0.10° and 0.12° transmission play, neither trial qualified before the deadline. The 22 V supply test passed. Doubling the integration resolution changed the nominal peak from 1.283 to 1.273 gf.

[Rebuild the experiment](../../../revc/force/README.md#time-the-step-and-challenge-its-permission). The two joint current programs execute on emulated Cortex-M4 cores. The pressure controller, scheduling and command checks execute in the host simulation.
