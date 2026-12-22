# How early can a separate strip detect a leg that moves with frozen feedback?

**Try two interrupters reading a sliding mask independently of the driven shaft.** The primary control, independent integer comparison and previous aligned motion check can all agree when the two motion observations freeze together. A proposal to withdraw must work on real-time readings. Later damage does not become a successful stop just because an alarm preceded it.

## Keep overspeed separate from stroke

Use the [landing comparison](LAND-CHECK-TEST.md), including the 20 kHz winding controller, actual delayed magnetic words, application sensor protocol, current limiter and switched landing plant. Freeze the shaft word in the commutation path and the compression reading. Continue electrical operation without granting the optical alarm any physical effect. Compare a single 2 mm marker with a quadrature strip and no added sensor.

Require no optical alarm before the injection and no false alarms in the ordinary and fast controls. Report missed movement, the time to 65 mm travel, the time to a quarter electrical turn of hidden rotor motion, and excursions that happen before a nominal additional 50 µs withdrawal. The quarter-turn test uses actual shaft displacement since injection. It does not account for initial angle error or instantaneous torque. Later re-entry into the same angle must not erase a crossing.

## Select without using the final devices

1. Use 13400–13415 for selection. Compare 250, 350, 500 and 750 µm between adjacent optical transitions. Set both sides of the discrepancy budget between 120 and 500 µm beyond a count. Exclude any candidate which triggers early on an ordinary selection trajectory. Minimize missed optical warnings before a quarter electrical turn, then late travel warnings, then maximize the worst available time. Prefer a larger pattern and wider tolerance at equality.
2. Hold 13460–13491 for confirmation. Use 1.2 and 1.5 m/s controls and paired freezes from 15, 22, 32, 58 and 120 ms. Challenge installation, sensor latency and common loss separately. Keep unchanged primary thresholds and report what the new channel cannot observe.
3. Distinguish simulator truth from a proposed implementable check. Quantify the effect of target tolerances, latency, skipped states and absent power. Preserve the owner requirement for independent electrical protection, support and manual restart.
