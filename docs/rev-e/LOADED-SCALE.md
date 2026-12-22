# A better torque calibration recovered only four more tiny changes

**Use the two-ended calibration when a suitable reference is available. Spend the next engineering effort on friction, load dynamics and response qualification.** Even correcting the linear torque signal with the simulated true gain and zero left 69 of 140 attempted changes outside the grade. Correcting gain with just one nominal lever radius reduced passes from 67 to 19.

[Fixture assumptions](MOMENT.md) · [Dynamic criteria](FINE-TEST.md) · [All 156 installation results](../../reve/evidence/load_standard-station.csv.gz) · [1,260 tests](../../reve/evidence/load_standard-changes.csv.gz) · [Nine comparisons](../../reve/evidence/load_standard-results.csv)

## Match the joint, controller and requested signal

Use fresh confirmation devices 8750–8761 on 13 stands each. The [selection procedure](../../reve/lab/qualify_effort.py) compares candidate controllers at 37.5 Hz and screens at 62.5 Hz. Sixteen stations yielded no controller. **Only 17 of 156** met the small-change qualification margin. Run the selected controller on all 140 where one was available, even those denied a grade. The denied cases count only as research comparisons. Apply alternative torque corrections to the feedback alone. Keep original safety monitoring and the estimator selection. The controller never sees the true calibration except in the explicitly labeled mathematical comparison.

Use the [50 Hz output reaction](JOINT-TEST.md) with the small change for each fixture. Keep stops, overload, response over the final four cycles and the requested peak. A pass requires total root mean square error ≤50% of the requested change, with no stop and no peak above 120% of requested peak. The 50 Hz request in the longer tests is the same after an additional 200 ms at the standing effort. The original random stream therefore advances during the extra hold.

| Applied correction | Within all limits of 140 | Of the 17 previously qualified | Median total error | Median changing error |
|---|---:|---:|---:|---:|
| Original | 67 | 17 | 53.7% | 40.2% |
| Zero only | 66 | 17 | 51.2% | 40.0% |
| One nominal lever radius | 19 | 4 | 146.1% | 42.4% |
| Two ends, measured separation | 71 | 17 | 46.3% | 38.9% |
| Poorly specified two-ended fixture | 25 | 6 | 99.9% | 38.9% |
| Correct fixture, changed mounting zero | 54 | 13 | 57.8% | 40.3% |
| Original plus 200 ms | 54 | 13 | 60.9% | 54.9% |
| Two ends plus 200 ms | 64 | 16 | 56.5% | 54.9% |
| Simulated true linear correction | 71 | 17 | 48.7% | 38.8% |

The same 71 cases passed for the precise two-ended and true corrections. The measured result improved the error of 92 joints. It recovered six cases and lost two. No benefit is guaranteed for a single installation. The rough fixture and changed mount were intentionally unqualified. The one-radius result is a diagnostic from the same installation. Do not accept it based solely on the other fixture's qualification.

## A small alternating response can ride on the wrong standing load

The square of total error equals the squared changing error plus the squared mean offset in the same units. The [test](../../reve/tests/test_scale_work.py) recomputes this identity and every pass. With the two-ended measurement, 105 responses met the 50 Hz component limit in isolation. Only 84 still met the error limit when including other variation. Including the standing error left 71. An offset matters even if the variation is beautiful.

The extra 200 ms took median modeled winding energy from 0.446 to 1.108 J with the two-ended correction. It did not generally improve the response. The comparison changes both relaxation history and the later noise samples. Do not infer that all settling periods are harmful. Check the actual installation at its operating load and after maintenance. Reproduce with `python3 -Bm reve.lab.scale_work --workers 4` in the [heavy queue](../../reve/README.md).
