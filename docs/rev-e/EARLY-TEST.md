# Compare seven latencies with the same independent measurements

**The two-sample winner loses 53 of 2,048 extreme-duty points.** Its [predeclared timing win](WINDOW-TEST.md) justifies a challenge, not a recommendation. The fastest three solutions that pass every sampled stationary edge case in the stated parameter range use 12 samples at 3,820 Hz tuning, 12 at 3,150 Hz or eight at 2,350 Hz. Check both time and torque. Compare these to the formally selected two-sample option, the motion winner with 16, the full 25 and the previous delayed design. Retain the one-sample negative control on the same tasks. All controllers still read every analog channel at the same frequency. Cropping one observation cannot disable the trip path.

| Path | Last midpoint to reload | Reason |
|---|---:|---|
| Delayed, 25 samples | 17 µs | Allows one extra carrier before actuation |
| 25 samples, no wait | 0.33 µs | Starting point |
| 16 samples, no wait | 3.00 µs | Best selection score after ties |
| 12 samples, no wait | 4.33 µs | First fast-gain point with no extreme-duty misses |
| 8 samples, no wait | 5.67 µs | Least aggressive gain still clear at edge cases |
| 2 samples, no wait | 7.67 µs | Earliest eligible across the five normal bias duties |
| 1 sample, no wait | 8.33 µs | Cost of assuming that one center reading represents the average |

- Use six new device groups 3650–3655 with the [same three power stages, eight motors and seven motions](CARRIER.md). Cross one stage per stress trial including 105 through 1,660 Hz, saturation and lag challenges. Add deliberate shunt timing offsets and sensor faults. Include both signs and all trials. No selection using these scores.
- Step current on a separate stationary trial for each device. Disable torque shaping, preserve charge correction and use [the same magnitude and observation period](EXCITATION.md). Track the physical current at 50 µs and at every carrier. Apply the same ±2% settling and 15% overshoot criteria. Keep clipped steps and voltage-limited machines separate.
- Test how much torque, inertia and work the imposed profile requires. Report a conversion scale when no measured inertia is available. A simulated moving current advantage must earn its place in the less constrained mechanical test.
