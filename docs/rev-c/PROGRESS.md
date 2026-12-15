# Watching joint motion can reduce a push when the force sensor fails

**Retain motion checking as a diagnostic. Keep separate force sensing.** At a barrier 24 mm above the hand, checking motion reduced the worst push from 70.79 N to 21.26 N during the slower search with no force signal. A working sensor kept it to 8.95 N. The more sensitive motion check also stopped two of nine unobstructed slow moves and missed a barrier near the end. These are deliberate challenges, so the counts do not predict field rates.

## The check uses only what the controller has received

The [host calculation](../../revc/plant/progress.hpp) asks how far the hand moved in the last 4 ms. Every 0.5 ms it reads the delivered 16-bit shoulder and elbow positions. They are 0.5 ms old. For small rotations from horizontal, the hand rises about 400 mm per radian at the shoulder and 160 mm per radian at the elbow. The check allows the unsigned angle readings to wrap past zero.

Once the commanded rise reaches 1 mm, the check compares actual and commanded movement over eight updates. It skips requests smaller than 0.30 mm per window. If progress falls to 25% or 70% of the request, the host asks for the same 3 mm withdrawal as the [force response](APPROACH.md). The higher fraction responds sooner. Neither setting uses barrier height, simulated load or a future sample.

## The faster alarm trades missed contacts for false stops

The same 0.12 m/s search, 25 N/mm barrier and 24 mm contact position gave these results. Time starts when the simulated hand first touches the barrier. The last column averages the final 5 ms of the run.

| Trigger | Response delay | Peak force | Final push |
|---|---:|---:|---:|
| Force reading stuck at zero, no motion check | No response | 70.79 N | 69.80 N |
| Joint motion at or below 25% | 21.90 ms | 34.03 N | 0 N |
| Joint motion at or below 70% | 7.90 ms | 21.26 N | 0 N |
| Working force sensor, either motion check | 0.40 ms | 8.95 N | 0 N |

Across barriers at 12, 18, 24, 30 and 36 mm the 70% setting limited the simulated peak to 19.91–21.31 N without a force reading. Adding an unknown 250 g at 24 mm raised that peak to 23.39 N. Halving the integration step on the original 24 mm case changed the peak by 0.08 N. These results cover one arm near horizontal.

- A barrier at 38 mm defeated both settings during the slow search. The hand reached 5.85 N. The request was already slowing down.
- With a 2.5 N/mm barrier at 24 mm the 25% setting missed the obstruction and left 27.45 N of push. At 70% the hand still pushed at 0.89 N at the end. At 0.20 m/s it retained 18.09 N. A commanded withdrawal does not guarantee separation.
- A 100 N/mm barrier produced 41.67 N even at the slower speed and 70% setting. Joint motion cannot prevent the first impact.
- With no obstacle the 70% setting withdrew for an unmodeled 1.5 kg and for a one-finger hand modeled as four. The 25% setting avoided both at 0.12 m/s but still withdrew for the finger mismatch at 0.20 m/s. On several faster searches a shoulder trip also changed the outcome.

## The regression checks what caused each withdrawal

Run `python3 -B -m revc.progress`. The [96 results](../../revc/evidence/progress-results.csv) cover 2,387,840 emulated capture and current-control calls. The host and [mechanism](FLEX-ARM.md) are models. The first recording attempt for the expanded set stopped early. It contributed no results. The complete replacement reproduced the earlier 52 cases after omitting the new threshold column.

The [independent calculation](../../revc/progress.py) reconstructs every decision from quantized position, the force signal, timing and requested motion. A separate [counter test](../../revc/test/progress.cpp) covers 2,150 histories plus holds. The [build record](../../revc/evidence/progress.json) and [16 traces](../../revc/evidence/progress-traces.csv) preserve the inputs and motion. See the [review](decision.html#impact/slow_blind_70) for selected examples.

The check shares the host and joint readings with motion control. It cannot guarantee protection when they fail together. A follow-up needs a separate way to detect sustained force at rest, a sensor fault indication and an explicit limit for the actual task. No simulation here sets a safe contact force.
