# A single inductor narrows the problem but leaves too little margin

**Never infer branch protection from normal motion alone.** With a 2.2 µH inductor and a 40 A branch alarm, the fresh short-circuit simulations reached 99.25 A before the assumed isolation at 2 µs after detection. One more microsecond raised that to 121.68 A. The 100 A comparison point is not a transistor rating for this event. Step refinement alone shifted a result by 0.90 A. Keep the hardware decision open.

[Earlier cable fault](BRANCH.md) · [parts](../../reve/reference/choke.tsv) · [inductor protocol](CHOKE-TEST.md) · [request protocol](RUSH-TEST.md) · [fresh challenge](INLET-TEST.md)

## Slow the current change in the wire before it reaches a failed source

An inductor resists a sudden change of current. It also stores energy and makes the voltage at the drive slower to recover. A cable can play the first role only if every possible short leaves that much cable in the path. A component inside the protected boundary is easier to specify. A short **between** that component and the drive defeats it.

[Coilcraft SER2915H-222KL](https://www.coilcraft.com/en-us/products/power/shielded-inductors/high-current-flat-wire/ser/ser29xx/ser2915h-222/) adds 29.7 g and listed $3.56 each or $3.26 at 250. Check stock separately. Its [data sheet](https://www.coilcraft.com/getmedia/a2805f49-c9b8-42c0-9939-b2d75eed7288/ser2900.pdf#page=1) lists 2.2 µH ±10%, 2.05 mΩ maximum DC resistance, 100 A for a 10% drop in inductance and 30 A for a 40 °C rise under specified conditions. Compare 1.782 µH at low tolerance and that bias, nominal, and 2.42 µH at 1.4 times resistance. These constant values bracket hypotheses. Neither frequency-dependent loss nor magnetic saturation is solved. The 30 A comparison is a sustained-current reference. Twenty milliseconds over it alone cannot determine temperature.

At 5 V [TI TMCS1133A1AQDVGR](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=9) senses both signs at 25 mV/A. It inserts about 0.7 mΩ at room temperature. The threshold input at 0.4 V requests 40 A. Maximum ±10% threshold error gives 36–44 A before external errors. The 250 ns maximum response applies to a **step** to 120% of threshold. For a late comparison, wait for 52.8 A, then allow 2 µs for detection, veto, gate discharge and isolation. A measured ramp response, stable 5 V, startup validity, a latched veto and independent supply supervision remain necessary. Saturating the analog output above its range cannot be counted as a precise current measurement. With this tolerance, an alarm set above 60/0.9 = 66.67 A to permit ordinary 60 A cannot guarantee even a static trip by 72 A. The **winding** and **branch** need different provisions.

The [TPS48111LQDGXRQ1](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf#page=10) lists an input-controlled off time up to 1 µs for a particular 47 nF test and a shunt threshold in one direction. Test the actual gate charge. A reverse-blocking ideal diode can also block intended braking. [LM74930-Q1 section 7.3.9](https://www.ti.com/lit/ds/symlink/lm74930-q1.pdf) describes disabling reverse current blocking. This would require a separate reverse fault response. The [candidate device records](../../reve/evidence/branch-sources.json) are comparison evidence only.

## The ordinary command changes which alarm is usable

None of [56 inductor and trip combinations](../../reve/evidence/choke-candidates.csv) covered original steps, ordinary voltage and all tested interruptions. At 40 A the 2.2 µH part covered 96/96 fault comparisons and 30/36 ordinary motions. At 42 A it covered 88/96 and 36/36. A larger 3.3 µH part at 40 A held the fault comparison to 86.1 A but reduced the minimum voltage to 39.80 V, below 40 V. The [pre-cut traces](../../reve/evidence/choke-grid.csv.gz) reuse history only until each would have opened.

The [C request limiter](../../reve/controller/transition.h) applies to ordinary changes every 50 µs while the old action, new request and full next interval remain permitted. A stop bypasses it. Any missing, expired, out-of-order or narrowed permission that excludes current action invalidates output immediately and latches the error. The caller must actually withdraw the gate. These rules are exercised independently of the simulated motion. They do not establish integration with a physical gate.

| Maximum change each tick | Largest ordinary line current | Minimum rail | Worst 90% reversal |
|---|---:|---:|---:|
| Immediate | 36.96 A | 40.009 V | 150 µs |
| 20 A | 36.58 A | 39.993 V | 300 µs |
| 12 A | 34.65 A | 40.056 V | 400 µs |
| 8 A | 32.12 A | 40.155 V | 550 µs |
| 4 A | 29.68 A | 40.422 V | 1,050 µs |

Across [900 powered histories](../../reve/evidence/rush-loads.csv.gz), the [selection](../../reve/evidence/rush-plans.csv) favored one 2.2 µH part at 8 A increments. The 40 V criterion has little room for component tolerances.

## Motor, gearing and harness belong in the power profile

[216 new normal runs](../../reve/evidence/inlet-motion.csv.gz) compare six assemblies each with three cables and three component values. Keep eligibility by the earlier independent speed calculation separate.

| Motor and ratio | Allowed by speed calculation | Electrical comparison | With 40.4 V early trip | Maximum line magnitude |
|---|---:|---:|---:|---:|
| H at 8 | 54 | 54 | 36 | 32.19 A |
| M83 at 12 | 18 | 54 | 41 | 33.55 A |
| H at 12 | 54 | 54 | 44 | 28.75 A |
| M83 at 8 | 54 | 43 | 28 | 45.62 A |

At 8 to 1 the controller sees a 50 mA step. At 12 to 1 the 33.333 mA request rounds to 33 mA. The largest absolute mean error in that small segment was 7.2 mA. See the [precision studies](INCREMENTS.md) for the stronger claims that this comparison cannot support. All eleven electrical misses were speed-admitted M83 cases at 8 to 1. On one, the worst line peak came 17.6 ms **after** the push began. [Test the interaction between magnetic distortion and the supply circuit](BEAT-TEST.md).

## Timing, saturation and redundancy can each defeat the benefit

Of [784 other jobs](../../reve/evidence/inlet-events.csv.gz), 144 at the lower inductor assumption across all three cables interrupted a 42 V to 0 V fault on a push or a return. Maximum line magnitude at opening was 99.25 A, phase current 63.34 A and local rail 42.83 V. Up to 10.4 mJ remained in the lead. A 4× refinement in 16 cases shifted phase peaks by up to 29 mA and elapsed time by up to 41 ns. For the closest 48 faults per variation:

| Intervention | Largest magnitude | At or below 100 A |
|---|---:|---:|
| 1.6 µs | 90.21 A | 48 |
| 2 µs | 99.25 A | 48 |
| 3 µs | 121.68 A | 0 |
| 2 µs, half nominal inductance | 126.77 A | 0 |
| Voltage only | 254.35 A | 0 |
| Missing detector or bypassed coil | Truncated in both groups | 0 |

One installation crossed 40 V before four requested open or lost-source tests. Preserve these premature stops. The remaining requested opens and local supply losses stayed inside the phase and voltage comparisons. A broken upstream conductor still has no established clamp. [Check the voltage at the actual switch](INTERRUPT-TEST.md), credible fault location, delay variation, protective bias, fusing and gate survival before selecting any inlet.
