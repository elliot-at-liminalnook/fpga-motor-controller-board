# Re-zeroing helps only when the pad is really free

**Keep an independent clear-gap check.** In 128 simulated axes on a clean fixture, updating the unloaded reading after every withdrawal reduced the 95th percentile of final absolute touch error from 0.383 to 0.040 gram-force (gf). A trapped obstruction [survived the same rule](../../revd/tests/test_zero.py). Neither cooling nor mathematical compensation can distinguish actual pad force from an equal offset using that reading alone.

[Stateful drive](../../revd/duty.cpp) · [Schedules](../../revd/duty.py) · [All 1,024 simulated histories](../../revd/evidence/duty.jsonl.gz) · [Independent numerical tests](../../revd/tests/test_duty.py)

## Repeat a light touch after each strong grip

The [default captured steel mechanism](BUILD.md) ran for 120 seconds without resetting the controller, warming model, friction or pad between grips. Use seed 692036971. This is a separate load study on the C idealized current path, before adding sampled acquisition. Each of 48 cycles starts at 1 gf for 440 ms, rises to 4.5 N in 220 ms and holds for one second. Withdrawal begins at 1.66 seconds. Leave 700 ms at zero command before the next touch. The initial gap is 1.2 mm against a 5,000 N/m linear target. All 128 stations passed. A full pass needs all 48 cycles.

Check the actual pad force over the last 45 ms of the small command. Every computed extreme must fall within ±0.5 gf, with at most 2 gf on approach. Require the 5 ms averages within 0.10 N for the last 200 ms of the large command, no peak greater than 0.75 N over target, zero contact in the last 50 ms after withdrawal, travel at most 8 mm and no trip or current flag. Report final mean error separately from within-window extremes.

| Trial | Passed all /128 | Failed cycles /6,144 | Final error p95, gf | Winding rise p95, °C | Median copper loss, W |
|---|---:|---:|---:|---:|---:|
| Fixed properties | 128 | 0 | 0.315 | 9.91 | 0.140 |
| Heating and slow change | 126 | 4 | 0.383 | 10.51 | 0.143 |
| Same with new zero | 128 | 0 | 0.040 | 10.51 | 0.143 |
| Poor heat rejection | 125 | 8 | 0.411 | 11.20 | 0.144 |
| Poor rejection and new zero | 128 | 0 | 0.040 | 11.19 | 0.143 |
| Motor and housing start 20 °C warmer | 111 | 233 | 0.491 | 24.94 | 0.151 |
| Grips at 6.4 N | 126 | 12 | 0.399 | 18.13 | 0.251 |

All cycle failures came from touch. None tripped or exceeded travel. The heating model still integrates losses in the fixed-property comparison, with temperature feedback disabled. In the warm-start example on serial 32, the actual final mean missed by 0.576 gf while the observed mean missed by just 0.013 gf. In a separate **single 4.5 N hold** for the remainder of 120 seconds after a gentle start, all 128 passed the hold criteria, median copper loss rose to 0.415 W and 95th-percentile winding rise reached 26.96 °C. No repeated touches occur in that last test. No result extrapolates to all-day holding or a hand full of neighboring hot motors.

## Count heat and charge independently

At every 50 µs step, conduct heat from winding to housing and housing to ambient. The rate equals temperature difference divided by thermal resistance. Store the remaining energy in each mass according to its heat capacity. Every millisecond update winding resistance and the contact backing model. The [maxon motor data explanation, pages 23–25](https://www.maxongroup.com/medias/sys_master/8798985748510.pdf#page=25) motivates the two thermal paths. No maxon temperature limits transfer to the proposed gearmotor.

Use assumed median thermal resistances of 24 and 56 °C/W with log standard deviations 0.18 and 0.32. Use 0.20 and 3 J/°C of thermal capacity. In the poor-cooling case multiply housing resistance by 2.2. Assume 0.393%/°C winding resistance increase. Sensor temperature follows 35% of housing rise (65% under poor cooling) with a 14-second time constant. The sensor starts at its original temperature even for a preheated motor. Zero and full-range span slopes each vary up to 0.039 gf/°C. Include a slow bias change and an extra 1.6% backing relaxation with 22 and 44 second loading and unloading constants. These are susceptibility tests. Cross-heating, airflow, temperature-dependent gear friction and real wear remain unknown.

The [Pololu guidance](https://www.pololu.com/product/3075/faqs) warns of rapid damage under stall and gives a general quarter-stall current guideline. Preserve the model's independent winding budget. Its 0.375 A reference comes from 1.5 A stall. Its 0.75 A commanded limit does not constrain every switching peak. The largest logged 6.4 N cycle reached 0.803 A. Maximum positive 50 µs input power was 2.820 W and minimum was −0.121 W. A supply still needs an energy destination during return. No electrical or thermal protection is qualified.

The code verifies the thermal energy balance to 1 µJ per run. Tests compare an unpowered step against a two-by-two matrix exponential within 0.0001 °C. With property changes off, nine channels agree exactly at all 50,000 control ticks with the existing contact simulator. This checks computation. Identifying the thermal paths will require temperature and winding resistance observations on actual assemblies.

## An opening command cannot establish zero

The simple rule averages 100 ms during withdrawal, requires mean reported speed below 1 mm/s, encoder travel under 0.2 mm and a reading within 12 mN of the old zero. A negative 0.20 N return bias toward contact and a surface 1 µm from nominal origin left 0.520 gf during release on default device 0. The next surface was 1.2 mm away. The next 1 gf touch delivered 1.480 gf while reporting 1.017 gf. Keeping the original zero delivered 1.308 gf. This constructed case tests observability. It is not a frequency estimate. A fixture must witness the entire contact path. A visible background can coexist with a trapped thread.

## A visible marker can give the same wrong answer as the encoder

**Only update zero in a state with independent evidence that the contact itself is unloaded.** A stationary motor or an adjacent clear mark is insufficient. [Paired challenges](../../revd/zero.py) used two cycles with 2.5 s each. The first opening had either a clear 1.2 mm space, 0.25 mm clearance or a residual gap drawn from 0.1 to 45 µm with a return bias. The second cycle used the clear condition. Both choices had exactly the same logged motion until the decision. Evaluate the average over the next nine 5 ms samples at the end of the 1 gram-force touch. These mean errors are a diagnostic subset of the complete task criteria.

In the [480 records](../../revd/evidence/zero.jsonl.gz), 76 of 120 residual-gap cases still had more than 0.001 N peak contact in the final opening window. The encoder and stability check allowed 119 updates, including 75 under load. On the following touch 39 had over 0.5 gram-force error and 38 looked correct to within 0.1 gram-force on the installed reading. Holding the old zero avoided those errors in this short experiment. The longer thermal test still exposes drift.

Requiring 180 µm of visible space blocked every loaded update in the ideal line-of-sight case. It allowed only 49 updates on the 120 unloaded near-clearance cases. A nearby mark displaced by 400 µm from the trapped material let **all 75** bad updates through again. Increasing the required apparent gap to 300 µm still allowed 61. An independently sighted contact window rejected all these cases by construction. A load outside its own line of sight remains untested. The model assumes 40 µm random and 50 µm common error on the mark. The [camera study](OPTICS.md) separately tests the feasibility of this scale. No physical free-space detector is qualified.
