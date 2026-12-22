# Reducing the current spike can increase work in the wrong direction

**Keep the second indication mandatory. Neither provisional action won the [predeclared test](PROVISIONAL-TEST.md).** The arm was already moving toward the wall. Reducing the forward command gradually suppressed an abrupt reversal. It let the motors keep driving toward the wall longer. This matters to an ordinary user who expects a lower current peak to imply a lighter touch.

## Observe the physical response during a disputed report

On a fast sweep in free air a shared hand error raised an alarm at 65 ms. The elbow did not confirm it. Both policies denied at 65.5 ms and switched off at 65.6 ms. The two 20 kHz applications ran in the same [compiled Arm experiment](REACTION.md). In each disputed 50 µs interval the taper issues the preceding accepted command times 90%, 80%, …, 0%. The immediate alternative follows the requested retreat.

| Measurement on simulated sweep 7840 | Immediate 2 mm | Taper then 2 mm |
|---|---:|---:|
| First shoulder command following +12.02 A | −23.12 A | +10.82 A |
| Shoulder winding peak within 3 ms | 20.87 A | 11.97 A |
| Elbow winding peak within 3 ms | 14.22 A | 5.65 A |
| Positive shaft work in first 500 µs | 0.539 mJ | 2.167 mJ |
| Positive shaft work within 3 ms | 0.667 mJ | 2.269 mJ |

Positive work sums increases in the two cumulative shaft-work channels. It excludes negative work and is neither external contact energy nor net battery consumption. At 70 ms the tapered fingertip had moved 0.066 mm further in the approach direction. The two paths differed by only 0.00012 mm at the last powered sample. The other three devices used the same noiseless physical arm for this free-air event. Do not count these as four different demonstrations of the mechanics.

## Reducing the final distance leaves residual pressure

All three choices completed 32/32 primary cases with four new combinations of walls and instruments and two speeds. The existing criterion accepts up to 1 N during the final 5 ms. The stricter release check matters.

| Action after first report | Highest force in 32 | Remaining force >0 | Highest shoulder current within 3 ms | 250 g load completed |
|---|---:|---:|---:|---:|
| Immediate 2 mm | 4.53 N | 0/32 | 28.92 A | 6/8 |
| Taper then 2 mm | 4.58 N | 0/32 | 28.80 A | 6/8 |
| Taper then 0.5 mm | 4.62 N | 8/32 | 19.49 A | 8/8 |

Every undamped short retreat retained contact. The eight additional noisy undamped cases reached 0.423 N residual. Both longer policies still lost two of the four earlier matched wall cases. In one the residual increased from 0.891 to 1.823 N. Both denied every late or missing signal and every common false request. Slack or weakened transmissions still tripped the shaft limit. Access to an independent brake remains a model assumption.

**Next test a bounded brake based on actual velocity and shaft work with a slower second release.** Keep the existing denial and force limits intact. A blind interpolation between the two commands cannot enforce a work budget.

[All 204 runs](../../reve/evidence/provisional-cases.csv) · [Traces](../../reve/evidence/provisional-signals.csv.gz) · [Tests](../../reve/tests/test_provisional.py). An early runner mislabeled the compared policy. We discarded those outputs, reran every case, checked 2,162,612 individual live commands and matched six earlier immediate-policy receipts before using these results.
