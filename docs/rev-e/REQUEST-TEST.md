# What is the smallest useful reduction in peak current?

**Remove early-trip conflicts by reducing the command first.** Use the [new gate plant](SECONDS-TEST.md), M8325s, 8:1, 42 V, 24 rad/s both ways and the same short feeder, four local capacitors and detector. Keep 30 A holding and braking unchanged. Compare 49.9, 49, 48, 47, 46, 45, 44, 42, 40 and 36 A push requests. Do not raise the current trip.

Use the two previously observed lots, eight installations apiece, to select the largest request at which all phase peaks stay below 56.884 A and every source check still passes. Do this once across both winding cases and once per inductance. Treat a known loaded minimum as a separate requirement for a higher setting. Reject any point with a failure at a lower tested request. Keep the 196 ns post-comparison analysis separate.

Freeze the choices and evaluate both the original and selected requests on 12640–12655 from the confirmation lot. Compare impulse by the mean torque over the same central 15 ms, switching heat, normal availability and phase peaks. A new failure is a hold. Mismatched requests and simultaneous use across several drives remain separate challenges.
