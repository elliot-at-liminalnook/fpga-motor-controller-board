# Record force over the whole millisecond to reconstruct a fall

**Add an optional impulse measurement to the fingertip interface.** In 39 ordinary airborne cases, integrating force over the full millisecond reduced the 95th-percentile early speed error from **2.20 to 0.28 mm/s**. Twelve other objects already touched the table. Both methods declared a fast fall in all twelve, even with an error allowance. A force-only observer cannot prove clearance. Keep its output in diagnostics.

[Test agreed before scoring](FALL-TEST.md) · [Embedded estimator](../../reve/controller/fall.h) · [Independent scorer](../../reve/lab/descent.py) · [Every alarm and non-event](../../reve/evidence/descent-roster.csv) · [All groups](../../reve/evidence/descent-groups.csv) · [Time history](../../reve/evidence/descent-trace.csv.gz)

## A falling weight tells the fingers how fast it accelerates

While a held object is still, its upward support balances its weight. If that force drops by a quarter, gravity accelerates the object downward at a quarter of 9.80665 m/s². Each millisecond adds about 2.45 mm/s of downward speed. The two fingers provide the total shear force, meaning the pull along their surfaces. The mean of 40 earlier packets provides a weight estimate. Eight more packets preserve what happened before the alarm. Integrate force over time to obtain impulse, the change in momentum. Divide by the estimated mass for a change of speed. Initial speed and any other external force are missing information.

A sensor that reports one point per millisecond can miss an abrupt change. A sensor that reports the integral can keep the area even if the curve inside that interval changes. The detector uses exactly the original samples. A second simulated channel averages 20 underlying force intervals and uses the same noise realization and pickup with 1 mN quantization. This is an acquisition target. A real filter can smear changes across intervals. Preserve the sensor clock, integration boundaries and delay, plus the instantaneous alarm sample where it matters.

## Look at the entire sample before excluding the table

Of 144 fresh ordinary attempts, one failed setup, 55 objects slid and 52 had timely alarms. One estimate refused an unsteady baseline. The other 51 include 12 with hidden floor support. At 8 ms after the alarm, the integrated estimate made 12 false fast warnings and missed one of 28 fast descents. The guarded rule still made 12 false warnings and missed four. Its worst absolute speed error grew to **99.93 mm/s** at the 22 ms check. Those failures count. Only the independent scorer can identify the airborne subset here.

| Time since alarm | Last-point speed error | Interval speed error | Interval displacement error | Forecast speed error |
|---|---:|---:|---:|---:|
| 8 ms | 2.204 mm/s | 0.280 mm/s | 2.82 µm | 0.420 mm/s |
| 14 ms | 2.164 mm/s | 0.402 mm/s | 4.77 µm | 0.444 mm/s |
| 22 ms | 2.154 mm/s | 0.414 mm/s | 8.49 µm | 0.462 mm/s |

All four columns give 95th percentiles of absolute error on the 39 airborne alarms. The first three correspond to the end of the observation interval, 1 ms old. The fourth repeats the latest acceleration for another millisecond. Simply using the past speed as current gave 4.02 mm/s error at the 8 ms check. An independent force balance using true mass and floor reaction agreed with motion to within 0.0000001 mm/s in the absence of other external loads. A consistency check on this solver cannot validate the contact law.

## A good velocity estimate can still be a poor recovery decision

All 30 extra difficult objects were falling faster than 15 mm/s at the 8 ms check. Both methods caught all 30. One recovered. Among 59 attempted historical reference successes, the guarded last-point estimate already identified 25 of 25 eventual losses, plus **23 of 34 objects that would recover**. Increasing pressure based on velocity alone would also affect those objects. The fast alarm is neither a prediction of failure nor proof of relative slip.

On four challenge objects a common 15% gain reduction largely cancelled in the force ratio. A 0.12 N offset raised the worst interval speed error at 22 ms to 2.62 mm/s. Drift of −65 mN/s broke the confidence allowance on all four. A 0.48 N additional upward force caused errors up to 44.19 mm/s and two false warnings. Cable pull and two arm jolts disturbed all four baselines in each group enough to cause refusals. The [regression](../../reve/tests/test_fall.py) also checks stale, missing and disallowed packets and an identical signal on a supported object.

For a future powered test require independent authorization. First compare a timed integrated force reading with external object motion during a stationary hold. Include partial support and lifting from the table. A second position measurement or a known load path is necessary before using this estimate for anything beyond explanation.
