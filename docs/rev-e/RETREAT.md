# A smaller retreat can keep the arm in control

**The intermediate sweep stretched the drive during its own retreat.** Withdrawing 2 mm instead of 3 mm removed seven shoulder stops in twelve matched motions. Two other protection stops remained. The distance matters even though both choices quickly relieve pressure when they work.

## The shoulder check worked as designed

In [12 matched replays](RETREAT-TEST.md), adding observation of both emulated motor programs left every original result hash unchanged. The outer denial numbered 128 means that one drive withdrew permission. In the 24 mm sweep into a 25 N/mm wall with the 2 N/mm tip, the [shoulder check](../../revc/m4/load_check.h) found disagreement 5.1 ms after first evidence. The drive compared its motor position with the output encoder multiplied by gearing and pole pairs. Its status included bit 512. The elbow did not issue this stop.

A 2,548-count difference at 65,536 counts per electrical turn, 7 pole pairs and 12 motor turns per joint turn means about **0.167° at the joint**. The compliant shaft actually twisted by about 0.174° near that event. The sensor comparison reached 2,744 counts. With 2 mm it reached 2,296 counts. Keep this constraint. A displaced encoder could also look like a bent shaft.

## Shortening the move reduces the reverse torque demand

Fix the unknown wall location at 24 mm. Sweep both walls with direct contact or a compliant tip over three damping choices. The final pressure screen remains 1 N. Each row uses identical approach and sensor draws. Shoulder peak is the maximum absolute winding current in the first three milliseconds from the first indication.

| Retreat | Completed | Shoulder stops | Other stops | Highest direct peak | Highest compliant peak | Shoulder peak |
|---|---:|---:|---:|---:|---:|---:|
| 0 mm | 10/12 | 0 | 2 | 55.67 N | 6.20 N | 14.75 A |
| 0.5 mm | 10/12 | 0 | 2 | 54.25 N | 6.19 N | 18.07 A |
| 1 mm | 10/12 | 0 | 2 | 53.00 N | 6.18 N | 19.95 A |
| **2 mm** | **10/12** | **0** | 2 | **51.46 N** | **6.18 N** | **25.15 A** |
| 3 mm | 3/12 | 7 | 2 | 50.36 N | 6.17 N | 29.90 A |

The [predefined preference](RETREAT-TEST.md) chooses 2 mm on worst force after completion count. For the compliant tip alone the difference between 0.5 and 2 mm is only 0.013 N at the peak, while shoulder current rises by 7.36 A. That force difference is too small to make a general rule. Zero retreat actively holds position and can leave pressure. At 25 N/mm and 18 N·s/m it left 0.143 N over the last 5 ms even without a stop.

## Agreement needs comparable times of arrival

In the separate [340 ms scans](THRESHOLDS-TEST.md), the original 2 N rule completed 3/12. At 1.00 N it finished 11/12. At **1.10 N** it finished all 12 on selection devices. The independent elbow threshold stayed at 1 N, the discrepancy timer stayed at 500 µs and the hand always reported at or above 2 N. Both command calculations used the chosen threshold. The new test changed the recognition of first contact. It did not authorize increasing contact pressure.

When the hand waited for 2 N the elbow could report too early. When the hand reacted at 1 N it outran the elbow once, at 24 mm and 5 N·s/m. At a rising 0.22 N/ms a tenth of a newton can shift the crossing by 450 µs, almost the whole allowance. The finite 2 kHz hand schedule also changes the apparent order. A constant threshold is a hypothesis to test against latency and drift.

One replay comparison originally chose a missing-sensor history with the same physical parameters. Restricting the lookup to unique baseline rows restored all four 2 N hash comparisons. No physical or acceptance criterion changed.

[Diagnostic runs](../../reve/evidence/retreat-cases.csv) · [Trigger runs](../../reve/evidence/thresholds-cases.csv) · [Controller changes in the isolated test](../../reve/lab/early_job.py) · [Joint challenge](APPROVAL-TEST.md)
