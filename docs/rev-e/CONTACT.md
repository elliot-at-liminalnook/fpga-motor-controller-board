# Require independent contact evidence before accepting a hard retreat

**The revised settings completed 16 of 16 matched contacts, up from 4. On 16 additional cases they missed two.** The move and the two sensors' thresholds have to work together. A false reading still caused a large command before the second check could intervene.

## Recheck both changes on fresh physical combinations

The [comparison](APPROVAL-TEST.md) keeps the 2 N/mm spring with 6 mm of available travel, 1 N independent estimate and 500 µs disagreement limit. First contact occurs at one of four unknown distances on walls of 8–100 N/mm. Both speeds use the same four new device draws and the same objects. The approach and the authorization arrive before the motor moves. Only the plant knows the obstacle.

| Hand trigger · retreat | Damping (N·s/m) | Number completed | Highest peak | Failure |
|---|---|---:|---:|---|
| 2 N · 3 mm | 0 and 20 | 4/16 | 4.52 N | Elbow alone 8, shoulder check 4 |
| 1.1 N · 2 mm | 0 and 20 | 16/16 | 4.37 N | None |
| 1.1 N · 2 mm | 5 and 12 | 14/16 | 3.00 N | Hand alone 2 |

In both missed cases, real contact happened at 11.7 mm. The hand responded before the elbow. During the slow approach at 12 N·s/m the hand reported in frame 2540, just 50 µs after touching. The elbow still had no positive indication by 2550. The simulated gate drive switched off at 2552. The maximum was only 1.75 N. In the faster sweep at 5 N·s/m, 0.89 N remained during the final 5 ms following the trip. A denial of power does not guarantee a release.

## The contact channel needs its own error budget

- At zero damping, adding independent normal errors of 0.035 N standard deviation passed 4/4. Adding a −0.12 N offset on top failed both slow scans. Both positive-offset cases at both speeds finished. A sinusoidal error of 0.10 N amplitude added to noise also finished all four.
- Changing gain to 89% or 111% caused one trip each in four. Neither error was necessarily large enough to raise a range alarm. An offset or gain error affected the two arithmetic paths together. The elbow signal remained independent.
- The 250 g known payload completed one slow scan. The sweep reached 2,632 counts at the shoulder, beyond 2,548 allowed. A slacker transmission and a weaker primary shaft each stopped both approaches. Missing hand data and 1.5 ms of additional delay each failed both. Doubling subdivisions moved one 2.55 N peak by 0.021 N.
- These are [specific manufactured scenarios](../../reve/evidence/approval-cases.csv), not probabilities. Four distinct instrument calibrations appear across 104 runs.

## A motionless-looking fault can still drive current

At 65 ms in free space we added 1.3 N for 9 ms on top of the same hand noise in both paths. All four revised runs called for a retreat, then issued a denial at 65.50 ms with power removed at 65.60 ms. None falsely confirmed an obstruction. All four original 2 N settings kept going. A 2.2 N persistent error stopped all four revised runs and a 0.86 N burst stopped none.

On the faster sweep, compare identical noise with and without that 1.3 N error. The absolute shoulder winding peak through the last powered frame rose **11.97 → 20.87 A**. The commanded difference reached 34.78 A. The paths differed by only 0.00013 mm immediately before cutoff and 0.139 mm five milliseconds after the bogus report. The arm was already moving, so counting its entire travel as the fault's displacement would mislead. The distance after cutoff also includes the action of the modeled brake.

[Test source](../../reve/tests/test_force_margin.py) · [Time histories](../../reve/evidence/approval-signals.csv.gz) · [Approval study receipt](../../reve/evidence/approval.json) · [Test a bounded response while waiting](PROVISIONAL-TEST.md). The study name refers to simulated permission. All release holds remain.
