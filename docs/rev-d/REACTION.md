# A small arm movement can look like lost grip

**Keep the simple threshold out of a moving hand.** In the [sensor-location test](../../revd/reaction.py), a quarter-millimeter bump produced an alarm on the unchanged surface in all 128 trials with fast detection. A finger-mounted sensor also failed this test. Correcting for the mass of the wrist alone cannot subtract the genuine load change as the object bounces. An inaccurate response can squeeze a fragile object.

[Recorded results](../../revd/evidence/reaction.jsonl.gz) · [Motion and force tests](../../revd/tests/test_reaction.py) · [Original stress test](RECOVERY.md)

## Compare the same lift with and without a bump

Use seed 193000717 and 128 new pairs from the earlier C manufacturing distribution. Test both the old drive profile and the two-stage spring. Retain the diagnostic friction schedule from the earlier damping experiment, a 440 N/s post-alarm ramp and a nominal 6 N·s/m tangential damping term. The 4.5 N grip and motor control are independent of the friction change. A control lift shares the entire motion and measurement history up to the friction loss. The bump begins at 2.005–2.035 seconds, before the change at 2.2 seconds. It raises the arm by 0.25 mm times the fourth power of a half-sine over 105 ms. Peak downward acceleration is 0.895 m/s², about 9.1% of gravity. The item moves according to the contact dynamics. The sensor sees the support force on the object, the carried hardware's weight and inertia, bias, leakage, cable force, drift and noise. Digital tare removes nominal hardware weight. An accelerometer has noise, gain error and delay. The proposed algorithm never reads the true velocity, mass or event time.

| Two-stage spring | Quiet rescues | Bumped control alarms | Bumped rescues | Bumped lifts passing carry | Peak load over sensor range |
|---|---:|---:|---:|---:|---:|
| Local sum | 74 | 128 | 0 | 0 | 0 |
| Shared wrist | 74 | 128 | 0 | 0 | 0 |
| Subtract moving wrist | 74 | 128 | 0 | 0 | 0 |
| Also divide by estimated apparent gravity | 73 | 65 | 36 | 63 | 0 |
| Wait for two readings below 86% | 59 | 49 | 37 | 76 | 0 |
| Same, 6 ms acceleration delay | 59 | 81 | 17 | 44 | 0 |
| Same, 70 mN cable component | 67 | 77 | 25 | 49 | 0 |
| Same, 430 g carrier | 41 | 50 | 26 | 64 | 36 |

All counts are per 128 trials. Rescues require motion, a valid detection, a clean matched control, acceptable force, current, height, travel, sliding, settling and sensor range. Failing the carry score can mean excess squeeze after an alarm even while the object stays in the air. The vertical sensor screen uses the maximum simulated gross channel reading, including gravity, in the two trials. The local sum approximates two tip sensors with one channel and an 8 g carrier. The shared proposals start with 180 g and a nominal 780 g single-channel range. At 430 g plus a 360 g object the static total alone can exceed that range. A tare does nothing to increase capacity. The paired sensor test does not evaluate torque on an offset beam or independently rotating objects.

Case 0 shows a pre-event reading near 85% of the nominal steady load. With alarm action suppressed the sharpest 1 ms decrease during the bump is near 2.1%, compared with 18.2% during the subsequent friction change. A short difference test could separate them, but requires a gradual-loss challenge and a challenge where the arm acceleration overlaps the slip. The control object can also physically slip during an aggressive movement. Record this separately while keeping the paired rejection.
