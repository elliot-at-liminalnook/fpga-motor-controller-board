# Where traces change impedance or couple into a neighbor

**The Ethernet routes are close to target on average. The sensors need a separate interference check.** These are calculations on filled board `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`. They are not measurements, bit error rates or a supplier stack approval.

## Ethernet and clock

The primary [two-dimensional model](../microstrip.py) and the independent [kisi adapter](case_si.py) use 35 µm copper, 100 µm dielectric with relative permittivity 4.3 and 10 µm mask at 3.6. A straight 30 mm pair uses 150 µm traces with 450 µm edge clearance, and a single line uses 160 µm. Both have one solid adjacent plane. Primary and independent results are 99.97 / 99.66 Ω differential and 49.82 / 49.93 Ω single-ended. Allow 3% difference in the uniform test for field grid, boundary and mask model differences. Doubling the width gave 33.62 / 33.60 Ω. Removing the return plane made the field impedance unavailable as expected.

| Line | Length, mm | Mean, Ω | Local range, Ω | Within 5% of target | No reference, mm |
|---|---:|---:|---:|---:|---:|
| Transmit + | 27.916 | 99.65 | 80.72–109.54 | 89.3% | 1.010 |
| Transmit − | 27.916 | 99.40 | 80.38–103.03 | 91.1% | 0.956 |
| Receive + | 29.773 | 99.27 | 80.38–106.04 | 90.2% | 0.924 |
| Receive − | 29.773 | 99.37 | 80.72–106.04 | 90.1% | 0.942 |
| 50 MHz clock | 65.680 | 49.52 | 17.37–54.71 | 95.5% | 0 |

The [primary readback](../signal_audit.py) sampled the three lines across each routed strip every 50 µm. The earlier U2401 contact correction had left the transmit lines 62.8 µm apart in total length. The revised routing measures from the new pad centers. Moving J2401 for [panel clearance](CLEARANCE.md) added 4.000 mm to each pair member. All 42,705 sampled points had a return. The primary test excludes the 1.4 mm radius at each jack pin. The independent missing sections all start at those pins and lie within this transition. Treat their impedance as unknown. The 5% mean comparison is a sensitivity test against the uniform model. Independent lengths must agree within 5 µm, half the artwork skew limit.

The segments more than 10% from target account for 1.355 mm on each pair member and 1.525 mm on the clock. The two 0.565 mm pair sections pass through the protection contacts at U2402. The last 0.225 mm enters U2401. The low clock section runs about 0.95 mm through the R2408 strap pad, starting 52.67 mm from J2502.51. Clock strap parasitics are estimated. Keep the connector and shunt load in a future three-dimensional or measured check. Do not narrow the solder lands just to change the local result.

## A trace beside the temperature input may cause a false shutdown

**Check the motor A phase U temperature signal at U1401 pin 6.** The [routed pickup model](../fields/TEMP-NOISE.md) follows the largest analog flag from this scan. A four-bit trial leaves 0.032 mV in one cold case. A separate study with a finer line model and up to 64 prior bits crosses the threshold by 10.09 mV in its limiting case. That history spends 0.378 ns in total above the threshold. Check how the comparator responds and whether the modulator can produce the pattern. A real interruption remains unverified.

## Coupling screening

A 1 ns assumed edge gave six digital and five analog flags. The figures sum all same-layer neighbors in each direction, as a percentage of aggressor swing. The named neighbor contributes the largest amount. The 1% guide is for prioritizing investigation. A digital receiver's voltage and timing margins and an analog receiver's filtering determine the actual consequence.

| Observed signal | Largest neighbor | Near end | Far end |
|---|---|---:|---:|
| AU_SD | AV_SD | 2.38% | 1.75% |
| SCAN_CLK | SCAN_LOAD | 2.00% | 0.99% |
| AV_SD | AU_SD | 1.45% | 1.05% |
| B_SSI | A_SSI | 1.17% | 0.51% |
| AU_MCLK | AU_PWML | 1.13% | 0.85% |
| AV_MCLK | AV_PWML | 1.05% | 0.75% |
| AU_TEMP | AU_SD | 2.85% | 1.66% |
| AV_TEMP | AU_TEMP | 1.67% | 1.17% |
| BW_TEMP | D1_PRESENT | 1.58% | 1.33% |
| BV_TEMP | BW_BIAS_BAD | 1.57% | 0.86% |
| BU_TEMP | SCAN_Q4 | 1.26% | 1.13% |

The digital scan covered 20 victims including two differential pairs. The analog scan reported 31 victim rows. All 163 and 141 requested coupling sections were present or solved within the time budget. The upstream model uses formulas for some secondary contributions. A low score on this scan does not resolve capacitive pickup from power planes, common return noise, cable coupling or magnetic pickup from switching loops.

## Four other digital traces cross gaps in the ground plane

The [ground check](../clock_audit.py) sampled the trace center and both edges at intervals up to 0.05 mm. It excluded the region within 0.65 mm around each trace's own via. The twelve phase current clock and data lines and `SAMPLE_CLK` had ground under all three points at 40,824 stations. The check requires this coverage on those thirteen signals. Four other signals have local gaps.

| Signal | Total length with ground missing under center | Total length with ground missing at any of the three points |
|---|---:|---:|
| SCAN_CLK | 0.6670 mm | 4.7586 mm |
| MON_CLK | 0 | 0.4500 mm |
| A_SSI | 0 | 1.2886 mm |
| B_SSI | 0.7307 mm | 0.8283 mm |

The two length columns overlap. A missing reference can force return current to take a longer path. The scan clock and the encoder clock for motor B merit a return-path review. These lengths alone cannot predict timing or data errors. Keep the independent coupling disagreement open.

From `board/rev-b`, run `python3 -B clock_audit.py physical --step .05` in the [geometry environment](../geometry_env.sh). The December 14 run produced `out/physical/clock-inspection.csv` with SHA-256 `daf9b5823420502ceb6f355b9963e141c9d25c2487fcd980db84d6161ed34f93`. Coordinates are in `clock-gaps.csv` beside it.

## Reproduce

Run `board/rev-b/independent/run.sh si` and `python3 -B board/rev-b/independent/tests_si.py`. The report gives field coverage, omitted victims, direction, exceptions by distance, row method, broadside flags and input hashes. `disagreement` retains local and coupling findings even when the mean agrees. Unsupported sections stay out of a field pass. The [scripted controls](line_inputs.py) use the board's stack and a separate pinless test geometry.

The adapter invokes the unmodified [kisi 0.3.4 CLI](https://github.com/riehlies/kisi/tree/4984c3ea1a0e977fd771ae4f1fc799ff4a766421) by David Riehl and contributors, GPL-3.0-only, with [Henrik Forstén’s field solver](https://github.com/Ttl/js_2d_fields/tree/b5ea9eba00cfbb5435ff26242f271300f8f39601). See [upstream notices and dependency modifications](https://github.com/riehlies/kisi/blob/4984c3ea1a0e977fd771ae4f1fc799ff4a766421/UPSTREAM.md), the [source lock](sources.json) and [Node packages](node-packages.txt). Verify the GitHub asset SHA-256 before execution. No CLI bundle, Node runtime or upstream source is redistributed.
