# A good pressure trace can hide too much current

**Keep a fast, separate current limit and check actual output voltage.** In the simulated [moving tool](LISTEN.md), a drive error during a 1 gram-force (gf) press exceeded the 0.82 A comparison level without exceeding 1.12 gf. A simulated fast cutoff brought peak current below 0.80 A. Every threshold here is a test condition. No physical protection circuit was built or qualified.

## Test both wrong direction and excess energy

Reversing the position sign near zero previously led to a 4.41 gf strike. The [new check](../../../revc/force/wrist/approach_check.hpp) tracks the highest reported position during the search. A retreat greater than 30 µm denies power. It stops checking after twelve consecutive samples above 0.18 gf. This permits contact motion and deliberate withdrawal. The [31 trials](../../../revc/force/evidence/wrongway.csv) include the same failed approach with the new check disabled.

- The eight early reversals stopped before touching. Detection took up to 17.45 ms from injection. At the original failure instant it took 10.20 ms. The hold-stage variant had already touched the object and reached 0.319 gf. The approach detector shares the position sensor. A false low reading with the right direction can still fool it.
- The six unaltered trials matched the original motion and controller traces. They include a missed hold and the 5.14 gf impact.
- A separate way to disconnect a faulty source removed the 80 mV error after delays from 0 to 5 ms following the veto. We impose **zero terminal voltage** thereafter. That leaves a closed current path. The final current still reached about 4.6 mA in magnitude as the spring moved. An open coil, a freewheel path and a short do different things. A shorted switch downstream of the last independent disconnect remains outside this test.
- Injecting 15 mV escaped the observer. Injecting 40 mV waited until the changing command lowered the threshold at 130.2 ms. An observer that received a copy of the command missed an 80 mV error indefinitely within the trial.

## Separate the timing of detection from the timing of cutoff

We injected an extra ±5 V after the 5 V command limit. This is a severe disturbance with an independent source. The positive run started at 5.807 V on the winding. A switch stuck on a single 5 V rail would have a different waveform. The base checks examine samples every 50 µs. The ordinary disconnect removes the extra source 150 µs after a veto. There are two additional checks.

1. Every 50 µs, compare the sum of the last 32 measured voltage errors with 9 mV per reading plus 3.2% of the sum of expected magnitudes. This catches bias under steady conditions.
2. Compare winding current independently of the controller sample. At the specified threshold, latch a separate drive cutoff after the test delay. The model looks at every integration step. It inhibits the source directly and reports to the sampled controller on the next frame. The 0.74–0.78 A thresholds represent a tolerance exercise around 0.76 A. The proposed 4 µs delay covers the entire path following detection in the model.

| Measured peak coil current in simulation | Extra +5 V | Extra −5 V |
|---|---:|---:|
| Earlier sampled checks | 1.016 A | 0.934 A |
| Add averaged voltage error only | 0.955 A | 0.867 A |
| Add independent current limit only, 0.78 A, 4 µs | 0.797 A | 0.791 A |
| Both new checks, 0.78 A, 4 µs | 0.791 A | 0.791 A |
| Both, 20 µs | **0.831 A** | **0.831 A** |
| Both, 80 µs | 0.937 A | 0.867 A |

The [24 timing tests](../../../revc/force/evidence/current_stop.csv) include a second integration resolution. At the 0.78 A threshold and 4 µs delay the difference in peak current was less than 0.1 mA. The two emulated joint drives, local tip program and contact remain coupled. With finer steps, the approach itself changed. Do not transfer the current agreement to force or motion.

The [14 further tests](../../../revc/force/evidence/trip_separate.csv) remove one check at a time. Substituting the command for observed voltage still let the independent current path limit both peaks to 0.798 A or below. The pressure disagreement tripped first in the negative case. It removed the command counteracting the wrong voltage. **Current then increased** until the separate cutoff. A 6 Ω test added resistance at sampled denial, before simulated source removal. Its lower current depends on that switching sequence. Heat includes that resistance.

The averaging check reduced the nominal 40 mV detection time from 130.2 to 1.35 ms. At the two gain and offset corners the delay ranged from 0.15 to 130.2 ms. A copied command still hid 80 mV. Check terminal independence, nuisance trips under sustained noise, threshold drift, driver saturation, stored-energy absorption and common supply failures. A new winding requires its own current and delay check. No simulation here establishes safe contact or an independent hardware stop.
