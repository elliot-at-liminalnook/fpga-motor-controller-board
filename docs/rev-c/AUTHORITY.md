# A force sensor must have limited control over motor effort

**Cap the correction in the units actually sent to the drive. Check whether the sensed force can explain motion.** Reversing the torque reading of a simulated heavy joint let an unrestricted feedback loop climb to 60 A. A bounded correction and a separate motion check stopped the request 1.55 ms after this example fault. Both measures leave important gaps. The controller can send a permitted request while the robot feels the wrong force.

## Two layers answer different questions

1. **How much can a correction add?** The [model](../../revc/plant/torque_guard.hpp) starts with a signed joint target T. Assume an efficiency η of 0.70 for the light example, 0.80 for the arm and 0.90 for the heavy case. The force loop can request geared motor effort between ηT and T/η, ordered by value, within the peak current limit. At zero it gets no correction authority. This is a proposed allowance for transmission loss. The robot still needs a separate limit on the target itself. Actual friction, changing leverage, impacts and stored energy can invalidate any conversion to a force limit.
2. **Does the motion make sense?** A second calculation estimates rotor acceleration over a window from the measured angle. It checks the difference between motor torque inferred from current and torque measured across the shaft against that acceleration times rotor inertia. It also compares the rotor and output angles directly. Both need their own valid readings. A shared scale, clock or data source can fool both.

The [time-domain tests](EFFORT.md) apply failures at 150 ms. They evaluate a clamped joint with a half-load preload, 20% amplitude at 50 Hz, the assumed gear friction, a 4,096-count motor encoder and 0.37 µV of modeled sensor noise. The [72 core fault cases](../../revc/evidence/delivery-fault.csv) retain three variants. Code 0 keeps only basic freshness, overload and actuator limits. Code 1 adds the bounded correction. Code 7 adds the acceleration and angle comparisons. A stop here removes the request in the model. Mechanical support and current decay require separate evidence.

| Event | Light stop delay | Arm stop delay | Heavy stop delay |
|---|---:|---:|---:|
| No readings | 0.10 ms | 0.10 ms | 0.10 ms |
| Sign reversed | 1.30 ms | 1.55 ms | 1.55 ms |
| Shaft signal halved | 2.70 ms | 5.30 ms | 2.95 ms |
| Shaft signal frozen | 7.80 ms | 6.85 ms | 4.05 ms |
| Shaft and current estimate frozen | Miss | Miss | 6.15 ms |
| Both indications halved | 34.85 ms | Miss | Miss |
| Shaft breaks | 0.60 ms | 5.20 ms | 4.45 ms |

All entries use code 7. A miss means no stop through 400 ms. Sign reversal produced 36.23 N·m peak with code 0 on the heavy joint. With code 7 the peak over the entire run stayed at 12.68 N·m, including the earlier healthy motion. Scaling both readings down by half raised mean torque to 9.29 N·m for the 8.64 N·m target despite the checks. External support or a mechanically independent load measurement is essential where the consequence is a fall.

## The observer can trip a healthy joint

The observation uses three equally spaced rotor positions and the triangularly weighted difference in torque over the same interval. At 7,200 readings per second the middle sample is 2.5 ms from each end. Weights are proportional to distance from the nearer end. The model assumes synchronized, identically filtered positions and torque samples. Two consecutive excessive differences trigger a stop. The proposed bound covers the following uncertainties.

- Allow 2 Jᵣ Δθ / Δt² for the second difference, using the output-referred rotor inertia Jᵣ, encoder step Δθ and half-window Δt. Add 10% inertia uncertainty to the quantization allowance and the inferred acceleration term.
- Allow 1% relative error and the [gear loss estimate](EFFORT.md) on the weighted sum of absolute motor and shaft torques. Add six times the assumed 0.37 µV noise divided by sensitivity and a motor equivalent of 0.025% of the current span.
- Compare direct positions against 364 motor angle units out of 65,536 per revolution. Keep the 208.34 µs maximum gap since a delivered reading separate from the delay through the filter.

At half the window length the heavy test missed a double freeze. At twice the length it detected it after 8.5 ms. All three missed the shared gain error. The [stress rows](../../revc/evidence/delivery.csv) include stops with 50% extra light-joint rotor inertia and with a 10% motor estimate error plus slower current response in all three examples. Mechanical play alone exceeded the direct comparison on the light model. Qualify the actual inertia, compliance, angles, direction and calibration before granting any stop authority. An unnecessary stop can itself drop a load.

## Rounding must happen before the final check

**Independent rounding caused 60,208 false rejections in 139,267 boundary cases.** The bench takes every integer upper request within each current cap and rounds the corresponding base request to nearest, ties to even. The [issuer](../../revc/plant/trim.hpp) recomputes the cap from the encoded base word and reduces the magnitude by at most one count. The [retest](../../revc/evidence/trim.csv) had no boundary rejects. One count represents 0.244, 1.221 and 2.441 mA for the light, arm and heavy ranges.

The [standalone digital check](../../revc/rtl/effort_check.sv) permits zero or a command of the target's sign. It enforces both current limits and n × |command| ≤ 10 × |target|, where n is 7, 8 or 9. The products require 19 unsigned bits. It intentionally permits reducing a request to zero. Only the outer controller tries to maintain the lower edge of the correction interval during normal operation. Removing support requires a separate decision.

The [Verilator test](../../revc/test/effort_check.cpp) exercised 2,048,015 comparisons. The [formal reference](../../revc/formal/effort.sv) uses signed multiplication and a separate history variable. [SymbiYosys](../../revc/evidence/formal-effort.json) proved command legality and the fault latch under an initial reset, reached four cover conditions and found counterexamples for all six changes. These removed sign, sequence, freshness or cap checks, narrowed arithmetic or allowed a fresh record to clear the latch. The proof assumes trusted limits, profile, authorization, freshness and matching identifiers supplied by the caller. It cannot prove their origin or prevent a reset. Keep the independent restart and power permission requirements.

Run `python3 -B -m revc.delivery`, `python3 -B -m revc.trim` and `python3 -B -m revc.formal_run effort`. The formal block is a candidate veto. The closed-loop bench uses the bounded issuer. There is no physical wiring claim.
