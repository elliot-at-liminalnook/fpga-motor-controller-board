# Cutting 60 milliseconds cost fourteen of sixteen light touches

**Give the probe time to reach the surface.** A 0.025 gram-force (gf) request lasted 306 milliseconds (ms) in the [successful mounted test](GLIDE.md). On the first sixteen arms, shortening only this request to 246 ms changed the score from 16/16 to 2/16. Starting the probe while the arm was still settling produced no contact at all in 32 trials.

The hand starts over a dry, stationary, rounded object. The probe can see its own movement and the forces on its springs. It must find the surface without knowing its exact height. The acceptance test requires a peak at or below 0.0375 gf and contact within 0.01875–0.03125 gf throughout the final 80 ms. It also checks withdrawal, permits and faults.

## Time spent searching counts against the hold

The first 20 ms precede the reach. The two versions of the joint estimate use the same physical encoders. The first uses the centre of each count. The second retains the previous stationary estimate within half a count of each new reading. All paths here smooth the acceleration over 80 ms.

| Reach | Wait before probe | Probe request | First scored sample after request | Centre of count | Bounded estimate |
|---|---:|---:|---:|---:|---:|
| 290 ms | 94 ms | 306 ms | 226 ms | 15/16 | **16/16** |
| 290 ms | 94 ms | 246 ms | 166 ms | 1/16 | 2/16 |
| 350 ms | 94 ms | 246 ms | 166 ms | 11/16 | 6/16 |
| 350 ms | 34 ms | 306 ms | 226 ms | 0/16 | 0/16 |

The first two rows start the probe at 404 ms. The recorded motor commands, movements, observations, load and stop decisions must match until withdrawal starts at 650 ms on the shorter visit. Moving withdrawal also moves the test window. On the 290 ms reach with the bounded estimate, contact first happened 147.4–191.35 ms after the probe request. **Six arms had yet to touch at 166 ms.** Another eight touched but missed the full test. The largest peak across the sixteen stayed below 0.03234 gf in both rows.

The slower reach leaves a different gap. With the bounded estimate it decreased from a median 232 to 204 micrometres (µm) when the arm waited 94 ms. At equal request duration, the slower motion helped. Comparing a shorter reach with a longer time to touch against a slower reach with a shorter time to touch would attribute too much to the higher speed.

## Starting early creates another problem

The last row preserves a 790 ms total visit. The 34 ms wait left **676–771 µm** to close. No probe reached the surface. The protection logic stopped 24 of those 32 attempts. The long average of strain and optical pressure disagreed on 16. Their faster comparison stopped five. The travel reader detected excessive motion on three. The other eight finished without pressing. Overriding these stops would not resolve the poor starting position.

Preserve the 94 ms wait and 306 ms approach for this test. Neither interval is a universal requirement. A measurement of the remaining gap and movement could support a different decision about when to begin. Any such change needs testing against the same force and release limits.

## All six closer numerical checks kept the verdict

Doubling the arm's mechanical integration rate on arms 7, 8, 11, 14, 18 and 21 preserved all six passes with the 290 ms reach, 94 ms wait and 306 ms request. The largest peak change was 0.00131 gf. On arm 7, estimated time to settle moved earlier by 30.95 ms, including 4.55 ms less time before first contact. Count transitions can shift events by far more than a sample. These are numerical trials with the same contact law.

The [comparison program](../../../revc/force/timed_hold.py) matched all 93 signals through 13,000 frames before the early withdrawal and 8,080 before the early request. In all 15 accepted visits of the 86 new runs, reconstructing the contact reaction from the face dynamics agreed within 0.00000044 gf on the 50 µs averages during scoring.

[All visits](../../../revc/force/evidence/timed_hold.csv) · [Paired results](../../../revc/force/evidence/timed_comparison.csv) · [Signal identities](../../../revc/force/evidence/timed_hold.json)
