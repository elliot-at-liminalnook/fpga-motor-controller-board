# An independent elbow check caught the missing contact

**Two programs can agree on the wrong action.** Both programs believed a shared lie about the hand sensor in the [earlier experiment](PERMISSION.md). Adding a check on the arm itself caught all 40 missing contacts and all 40 false contacts in a fresh instrument set. On the fastest reach, the hand still hit with over 100 N. Reducing the collision energy matters more than tightening the deadline.

## A deadline for corroborating a contact report

The additional [monitor](../../../revc/force/watch/effect.h) never grants torque. It checks the first contact of a short approach. Keep all the earlier checks on current, position, authority, power, startup, the manual restart and support.

- Read the hand signal every 500 µs. The first reported force of 2 N or more is a claim of contact. The arm can also retreat for poor progress without making this claim.
- Read the [independent estimate](PERCUSSION.md) at 8 kHz. Check packet age, sequence, valid state, range and calibration bounds. Once the starting fixture has released and the filters have settled at 13.5 ms, treat two readings averaging over 1 N as evidence for contact. An unexpected reverse force below −1 N before confirmation withdraws permission.
- Compare the two events on the 50 µs motor clock. In one experiment require agreement on the same update. In the other allow up to ten updates for the second observation. If either event remains unmatched, latch the veto. The original paired check still rejects a corrupted command immediately. The extra monitor cannot validate an arbitrary correction during this interval.

This second trial is a **delayed veto**. The first request can already be acting before the independent observation arrives. No acceptable deadline has been established. This check cannot protect a second contact after both sources have already reported the first one. It also cannot prove that the action chosen for a confirmed contact is physically safe.

## Requiring both readings immediately can increase force

Across 20 nominal recordings and 40 additional simulated instrument sets, 480 trials contained a force claim and 320 did not. Requiring the reports on the same tick interrupted 429 of the 480 legitimate claims. Waiting ten ticks caused no additional veto in the 800 trials. The old electrical stops and failed motions still stand. The test supplies the known payload for the loaded cases. It never substitutes an estimate learned during contact.

Both policies rejected missing and fabricated signals. With the slower policy the deliberate extra 25 µs of sensor delay produced a false veto on the fast lift in all 40 trials. A 0.15 g vibration at 550 Hz or an added 0.16 Nm bias also caused false stops. The [full results](../../../revc/force/evidence/elbow_guard.csv) include damaged measurement cases. A fault that disrupts both instruments in a consistent way can evade this comparison.

| Motion with a bad contact signal | Peak without extra veto | Peak with 500 µs deadline |
|---|---:|---:|
| Short reach, both paths blind | 16.45 N | 12.85 N |
| Slow sweep, no retreat | 70.79 N | 13.46 N |
| Faster sweep, no retreat | 75.79 N | 25.05 N |
| Fast reach, late progress retreat | 116.26 N | 101.59 N |
| Slow reach near end of travel | 5.85 N | 5.99 N |

The table uses instrument 0 and the highest 50 µs mean force over the same interval in each pair. In three **correct** contacts, requiring the same tick increased 8.87 N to 12.51 N, 65.09 N to 101.46 N and 8.28 N to 12.40 N. The cut removes the commanded retreat. The moving arm continues forward.

In free space the wrong retreat took longer to stop under the 500 µs policy. Maximum drop after shutdown reached 2.50 mm instead of 1.85 mm. This comparison cannot establish that either policy provides sufficient protection. A faster direct second contact sensor or a mechanical limit on delivered energy deserves consideration.

## What actually ran

The [integer implementation](../../../revc/force/elbow_guard.py) takes signed torque and acceleration codes, applies six calibrated weights and retains fractional counts in a 64-bit accumulator. It ran on the host. Its decisions matched a separate floating-point calculation in 3,440 replays. After the six-sample history filled, the largest equivalent force difference was 0.000288 N.

In [23 full simulations](../../../revc/force/evidence/elbow_cut.csv), the instrumented arm receives only the packets available through the decision. Each replay checks every recorded physical and delivered signal up to the veto against the original run. The shared cutoff acts two motor updates later. The [same mechanical model](AFTER_TRIP.md) then runs for another 300 ms, with both drives off. Raw impulse peaks and residual motion are in the table. Motion persisted near the end of some recordings.

No additional processor, time margin, signal chain, clock, part, mounting or independent brake has been verified in hardware. Direction, moving mass, reaction time and collision geometry still need separate limits. Keep [all release holds](../../../VERIFICATION.md).
