# A delayed load correction can make a suspended grip rock

**Let the carriage yield a little before trying to turn the object.** The first controller tried to cancel unequal vertical loads and correct the entire position error. On a 360 g block it produced growing oscillations even with a stationary target. A separate calculation predicted rocking at 12.85 cycles per second (Hz). The moving-grip simulation gave about 12.7 Hz. The load difference tripped the stop and the object slid about 309 micrometres.

These are model results. The [two-finger test](LEVEL.md) also includes the drive electronics, discrete observations, motion limits and a change in pressure. This smaller calculation selects candidate gains and explains what to check.

## Why the object can rock

One sliding carriage moves the fingers in opposite vertical directions. Raising the right side and lowering the left turns the object. Each pad stretches before it slides. When the drive tries to push back against a measured imbalance, time passes before the correction arrives. A force in the direction of motion adds energy. That can occur even when the requested position never changes.

Use x for the right finger's upward travel and u for the distance the right end of the block travels as it turns. The other end moves down. Both measurements are relative to the lift. The half-width r is 30 mm. The nominal grip F is 4.5 N per side. Each sticking contact has tangential stiffness k in newtons per metre and damping c in newton-seconds per metre. A prime denotes a time derivative. For small turns of a block with vertical parallel sides,

```text
right support minus left support = D = 2k(x − u) + 2c(x′ − u′) − 2F u/r
turning moment about the centre       = r D + 2F x
```

Inclining the contact normals changes the vertical force. Moving the opposing horizontal pushes to different heights changes their turning moment. Dropping either contribution changes the mechanics. Multiplying these forces by their corresponding velocities gives a separate [energy test](../../../revc/force/tests/test_grip_modes.py). The pad dampers remove 2c(x′ − u′)² watts.

The model connects these loads to a 60 g carriage, 300 N/m centring spring, 2.5 N s/m guide damping and a moving coil. We used 2.22 N/A for the motor constant, 4.6 Ω for resistance and 0.5 millihenry for inductance from the [Moticont comparison](SOURCES.md). The nominal block has rotational inertia 0.0003 kg m², with k = 1,354 N/m and c = 2.5 N s/m. A first-order lag represents the mean age of an optical angle reading. A 3 ms lag precedes the original load filter.

## Test the sign of the growth rate

A motion with growth rate +4 per second grows by a factor of about 2.7 every quarter-second while the small-motion model holds. A negative rate predicts decay. The [calculation](../../../revc/force/grip_modes.py) checks every mode of the linear system. The table shows the one with the largest growth rate. A weakly damped mode may never dominate a short, noisy lift.

| Controller | Nominal growth, 1/s | Frequency, Hz | Cases with a growing or neutral mode |
|---|---:|---:|---:|
| Original carriage, no request to turn | +3.87 | 12.85 | 38/48 |
| Original with angle control | +12.44 | 12.13 | 44/48 |
| Remove delayed load cancellation only | +7.09 | 11.06 | 31/48 |
| Remove accumulated position correction only | +9.06 | 11.97 | 39/48 |
| Remove both | +1.79 | 11.02 | 19/48 |
| Also increase damping and measure speed sooner | −0.67 | 10.82 | 15/48 |
| Slow and smooth the angle loop, first attempt | −17.76 | 4.22 | 0/48 |
| Choose gains for the weakest case | **−16.50** | 2.54 | **0/48** |

We combined four tangential stiffnesses from 900 to 5,400 N/m, two damping values, three rotational inertias and two optical delays. The resulting 48 cases are a sensitivity test. The search tried 625 sets of gains. Of these, 376 predicted decay throughout the grid. The chosen set had the fastest decay at its weakest point, 13.19 per second.

The new drive applies 2,200 N/m of position correction and 48 N s/m of damping. A 0.8 ms filter smooths the velocity estimate. Each radian of angle error calls for 0.30 metres per second of carriage motion before the speed limit. The simulation limits the request to 5.5 mm/s and filters it over 14 ms. Only the angle error keeps changing the travel request during a steady hold.

## Check the mechanism beyond small motions

A [second implementation](../../../revc/force/leveling.hpp) updates current and motion every 50 microseconds. It includes quantization, different gain errors, finite grip, sliding and a limit on travel. We remove the linear trend from the measured turn between unlock and veto, apply a Hann window and find the spectral peak from 7 to 32 Hz with at least three cycles. The frequency estimate on the original stationary target uses a short record. Zero padding helps read a peak between bins. It cannot create independent cycles or prove stability.

The full model can trip before an oscillation is clearly visible. An apparently quiet one-second lift can also hide slow growth. Require both the small-motion check and tests of the moves and faults of interest. Delays, backlash, dry friction and supply interruptions can all invalidate the linear prediction.

[Controller sweep](../../../revc/force/evidence/grip_modes.csv) · [Scenario definitions](../../../revc/force/evidence/grip_modes.json) · [Return to the owner report](FINDINGS.md)
