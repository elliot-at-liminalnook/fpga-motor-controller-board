# Acting on a false alarm can demand six times the winding current

**Make the waiting behavior part of the authorized motion.** A false hand signal in free space asked the modeled arm to retreat hard. Waiting for a second physical observation while tapering the previous request reduced the peak shoulder phase current from 19.18 to 3.50 A. The same policy increased a real slow contact from 8.28 to 9.11 N. A fast strike still exceeded 69 N under all five policies. No single response deserves an unconditional default.

## Keep the local response inside a checked trajectory

The [blanket ramp](AUTHORITY.md) rejected legitimate moves. The [paired policy](../rev-c/force/PERMISSION.md) independently reconstructed both motor requests, but a false hand reading shared by both computations could fool them. The [cross-check using elbow torque and acceleration](../rev-c/force/EFFECT.md) let us reject a false claim within 500 µs, after it could already cause a strong retreat.

The [new experiment](REFLEX-TEST.md) calculates the second observation from the motion created by **each** response. On a 400 mm two-link arm, a 2 kHz hand reading crossing 2 N and an 8 kHz elbow estimate crossing 1 N are independent indications. When one arrives, the controller can issue a specified provisional request on each 50 µs update. Agreement releases the requested correction. Disagreement after ten updates latches a veto. A negative excursion beyond the observer's range of expected force, a bad measurement or invalid plan can stop the drive sooner. The model lets two more 50 µs frames including the detection frame elapse before the gate cut. It suppresses the new supervisory request on denial. It does not instantly cancel current.

- [Firmware candidate](../../reve/controller/reflex.h) consumes a tick, mode, two proposed currents, discrepancy, validity and explicit veto. It saves the previous authorized pair on entry. The taper takes 90%, then 80% through zero in ten frames, with symmetric truncation towards zero in microamps. An expired, invalid or out-of-order decision cannot restart itself.
- [Observer](../../reve/lab/reflex.hpp) checks the **unmodified** proposed pair against the separate trajectory calculation and checks what both motors actually used against an independently scaled expected command. It preserves the one-code limits. A wrong retreat, a fake individual reading and an individual blind reading each stopped at frame 2790. The common false report lasted until 2800.
- The second observation combines the two elbow shaft torque paths and acceleration at the nominal 154 mm point, near the wrist. It subtracts the estimated inertial and gravitational moment. The original filter uses six accelerometer samples and an empty-stroke fit. No future measurement, true wall location or actual wall force goes into the decision.
- [Instrumentation](../../reve/lab/arm_job.py) recomputes point acceleration from the velocity difference every frame. It emulates the torque bridge and accelerometer with separate bandwidth, delay, phase, gain, mounting, conversion and noise. A second calculation uses separate base and tip velocity differences, full-history convolution and quantization. **All 283,530 packets agreed** over 857,720 coupled updates. Both calculations inherit the same sensor transfer assumptions. Agreement checks implementation and timing, not the physical parts.

## Five ways of spending half a millisecond

All five cases keep the original veto deadline. Winding peak is the maximum over the three milliseconds from first evidence. Positive shaft work sums positive changes in the two motors' signed shaft work during the first 500 µs. It can increase even when peak current falls. The displacement column measures maximum vertical fall after the paired cut across 314.9 ms.

| Response while awaiting confirmation | False report, peak A | Largest shoulder request step A | Positive work mJ | Fall mm | Real slow reach N | Missing hand signal in sweep N |
|---|---:|---:|---:|---:|---:|---:|
| Immediate | 19.18 | 26.25 | 0.172 | 2.47 | 8.28 | 24.88 |
| Hold | 3.53 | 3.73 | 0.500 | 1.98 | 9.22 | 24.86 |
| Zero | 3.50 | 3.73 | 0.187 | 2.01 | 8.97 | 24.22 |
| Half | 3.50 | 1.86 | 0.335 | 1.99 | 9.10 | 24.52 |
| Taper | 3.50 | 0.37 | 0.363 | 1.99 | 9.11 | 24.52 |

[Original 51 cases](../../reve/evidence/reaction-cases.csv) · [traces](../../reve/evidence/reaction-signals.csv.gz) · [check and build receipt](../../reve/evidence/reaction.json)

Holding helped in free space but continued pushing into a real obstruction. Tapering improved the request step on the shared false report. A full retreat following a late confirmation can still make a large step. The immediate response in a sweep with the hand signal missing reached 8.30 N up to cutoff and 24.88 N afterward. The drive can no longer retract the arm once power is gone.

## Delays can resemble physical contact

The [additional 81 trials](../../reve/evidence/react_hold-cases.csv) used six new simulated instruments with matched noise for each comparison. No setting changed after [the challenge plan](REACTION-TEST.md).

- In three paired false reports, taper reduced peak shoulder current from 19.18 to 3.50 A. In the slow reach it raised the peak from 8.28 to 9.20 N. Zeroing the request gave 9.05 N. The hand reported before the elbow estimate. Earlier agreement after a short reach reduced the difference.
- All nine fast impacts tripped a motor check. Waiting could delay that **different** stop from frame 1541 to 1551. With 324 ms or more observed after cutoff, the maximum fall ranged from 9.48 to 10.18 mm. Reducing the request during the agreement period did not remove the fast strike.
- Omitting the 250 g payload correction caused all nine trials to stop before touching anything. Adding 25 µs to the acceleration channel or 0.15 g of local vibration also tripped all 18 empty fast motions. These are three independent instrument draws per change with three policies per instrument. The repeated policy trials are not independent devices.
- Sensing just one torque path happened to work on all nine short touches. [The earlier broader challenge](../rev-c/force/EFFECT.md) and the unobserved second load path still rule out treating that as equivalent sensing.

[Holdout traces](../../reve/evidence/react_hold-signals.csv.gz) · [receipt](../../reve/evidence/react_hold.json)

## Keep the scope narrow

This is a live **first-contact** test. The two original Cortex-M4 programs execute the current computations in emulation. The plant, supervisory controller, simultaneous sampling, source timings, delivery and permission logic are host models. The C observer runs with the controller in the same test process. This establishes neither processor timing nor independent physical isolation. It does not use the new E power stage. Time and motion refer to the model. A new sensor confirmation cannot grant permission to an unpowered or unqualified joint.

The observer latches the first event. It cannot detect a bad second contact or confirm a clean release. The brake, the assumed 100 µs denial delay, and the [independent load support](../rev-c/force/AFTER_TRIP.md) still need evidence. Even the end of a recording can have visible motion. Recheck load and sensor timing after installing accessories. Limit pre-contact speed and available mechanical energy first. [Compare finite tip travel](APPROACH-TEST.md) before choosing a policy.
