# Measuring each switching pulse mainly helped at rest

**Keep terminal timing as an option. Try trusting the encoder more at rest first.** In 1,344 new simulated comparisons a software model met the [torque screen](FIELD-TEST.md) 974 times. Measuring voltage transitions and correcting at 20 kHz raised that to 1,021. Of the 47 net gains, **42 came from a stationary motor**. Correcting at 60 kHz reached 1,033. Neither measured option solved very low torque or the hot motor.

These are results for the [original speed and orientation estimate](ORIENT.md). Its [stability problem](GAIN-TEST.md) remains a separate veto. The [next comparison](MOVING-GAIN-TEST.md) tests whether we can recover the holding benefit with existing inputs.

## A small voltage error can look like motion

The two transistors in a phase leg must never turn on together. Between them the driver inserts an interval with both off. Winding current still flows. It moves charge between the transistor capacitances. A small current might move the voltage partway across the supply and a large current might push it past a rail. Predicting the sign of current alone misses both effects.

The [software correction](../../reve/controller/commutation.h) predicts each phase current at the pulse midpoint. It estimates how much charge can move during the gap, integrates the voltage ramp and limits it at the nominal reverse conduction level. The [other methods](../../reve/controller/edge.h) estimate pulse length from crossings of half the bus voltage. Each algorithm changes the commanded pulse width within the same guard. The gap is never shortened.

When the shaft was actually stationary, the 95th percentile root mean square error of the raw tracked angle was **0.83° electrical**. With charge prediction the electrical motion estimate moved it to **9.28°**. With measured pulse history it became **2.66°**. The controller was trying to fix a position error it had largely introduced itself. A correct converter reading can still drive a poor estimate.

## Compare the same 120 ms task on the same device

[Selection](../../reve/evidence/edge-methods.csv) used six windings, three switching profiles, four devices and seven motions per method. All 14 methods completed 504 runs each. No compensation passed 259, applying the last current sign passed 294 and caused 11 wrong directions after settling. Using the present angle to predict current and adding the charge calculation passed 380 with none. An additional current ripple estimate passed 382 but reversed twice. The [frozen rule](EDGE-TEST.md) excluded it. Timing measured once per block passed 384 and once per carrier passed 386.

The new comparison adds MJ and D63, uses eight new devices and keeps all three stages, all seven motions and the three selected strategies. Each trial runs 2,400 updates. Discard 400 for torque tracking alone. Compare the physical torque averaged inside each 50 µs update with commanded current times the calibrated torque constant. Require root mean square error ≤2%, peak error ≤5%, calibration and the exercise current ceiling. This does not test a weight or an actual joint.

| New cases | Software | 20 kHz history | 60 kHz feedback |
|---|---:|---:|---:|
| Forward / 192 | 162 | 168 | 168 |
| Reverse travel / 192 | 162 | 160 | 164 |
| At rest / 192 | 147 | 189 | 189 |
| Repeated reversals / 192 | 160 | 164 | 165 |
| Sudden slowdown / 192 | 108 | 105 | 109 |
| Vibration / 192 | 165 | 168 | 168 |
| One tenth current at speed / 192 | 70 | 67 | 70 |
| **Total / 1,344** | **974** | **1,021** | **1,033** |
| Separate 1 ms mean screen / 1,344 | 1,249 | 1,302 | 1,297 |
| Wrong direction at any time, including startup | 26 | 25 | 29 |
| Wrong direction after settling | 0 | 0 | 0 |
| Median / 95th percentile torque error, RMS | 0.683 / 5.72% | 0.572 / 3.68% | 0.510 / 3.88% |
| Median pulse area error, equivalent ns at the bus voltage | 10.57 | 10.29 | 7.79 |

The middle option won 67 and lost 20 against software. The fastest won 18 and lost six against the middle. A single simulated device contributed anywhere from −8 to +14 net gains in the first comparison. These repeated trials are related. The differences have no established population confidence. All three methods reached a voltage or timing clamp on 192 trials. See [motors](../../reve/evidence/edge_check-motors.csv), [individual tasks and adverse tests](../../reve/evidence/edge_check-conditions.csv), [stage summaries](../../reve/evidence/edge_check-stages.csv) and [full rows](../../reve/evidence/edge_check-trials.csv.gz).

## The electronics choice changes the payoff

[Three modeled stages](../../reve/lab/learn.py) give distinct results. The named parts motivate approximate charge and drop assumptions. Timing, threshold and variation describe proposed experiments. They have no status as validated part limits.

| Starting stage assumption | Nominal gap and pair capacitance | Software / 448 | 20 kHz / 448 | 60 kHz / 448 |
|---|---:|---:|---:|---:|
| G, EPC2361 | 60 ns, 3.60 nF | 332 | 344 | 344 |
| S, CSD19532Q5B | 180 ns, 5.12 nF | 308 | 331 | 342 |
| I, LMG2100R044RARR | 60 ns, 1.10 nF | 334 | 346 | 347 |

The controller observes the voltage crossing time plus a simulated residual delay error. Three [TLV3501AIDBVR](https://jlcpcb.com/partdetail/TexasInstruments-TLV3501AIDBVR/C193413) comparators alone cost about $5.52 at the first listed tier. Three [TLV3601DBVR](https://jlcpcb.com/partdetail/TexasInstruments-TLV3601DBVR/C5213958) cost $13.76. At 100 parts the corresponding costs per axis are $3.76 and $10.62. Both are extended items. These [assembly catalog snapshots](../../reve/evidence/edge-stock.json) exclude dividers, bias, clamps, input protection, timing logic, calibration and placement.

[TI TLV3501 p. 6](https://www.ti.com/lit/ds/symlink/tlv3501.pdf) lists typical 0.5 ns skew under its specified input step. [TI TLV3601 pp. 7–8](https://www.ti.com/lit/ds/symlink/tlv3601.pdf) describes propagation, overdrive and pulse distortion. Neither guarantees timing through a high-voltage divider during motor switching. A plain 168 MHz counter resolves 5.95 ns. The model uses 0.4 ns per-edge noise, a per-device offset up to ±0.8 ns, ±1% of rail in threshold and one clock phase per device. Common detector delay is assumed removed. Raw bridge propagation remains. The model excludes timing metastability, induced ringing and radiation. A 23.81 ns counter with 2 ns noise and up to 6 ns residual skew gave 152/192 for block feedback versus 154 for software. A different motion subset is used for each stress. Compare within each row.

The fastest implementation would have to finish capture, correction and compare-register loading in time for the next carrier. At a maximum pulse command the last edge is only 667 ns before the boundary and the driver delay consumes part of it. The simulation assigns no processing delay. For the 20 kHz method the latest accepted carrier ends one full carrier before the block starts. Both strategies reconstruct the voltage history only from records complete when the matching current observation closed. [Source and schedule](../../reve/lab/terminal.cpp).

## Poor sensing and unknown temperature remain disqualifying

- A 6% weaker magnetic field, 32% higher winding resistance and 18% higher reverse drop left **six passes out of 192** per method. Correct switching time cannot restore the torque per ampere.
- At 4% of the nominal exercise current, 49, 46 and 46 passed. The corresponding counts of wrong direction after settling were **17, five and five**. Mixed errors including current offset, gain mismatch and reduced inductance caused 21 reversals each.
- Dropping one edge or collapsing the measured pulse to zero stopped the two dependent paths on update 1,200 in all 768 injections. The bad carrier already happened. This checks a software refusal. It cannot demonstrate a cutoff delay or identify a plausible but old timestamp. The software-only control did not depend on that record.
- A [2025 study by Ayano and colleagues](https://www.jstage.jst.go.jp/article/ieejjia/14/6/14_24014418/_pdf/-char/ja) demonstrated tuning from measured current distortion, including nonlinear learning. The experiment on p. 756 used a 120 V link, a 4.7 Ω, 11 mH load, 10 kHz switching and 5 µs dead time without closed current control. This motivates calibration. Its accuracy does not transfer directly to moving, low-inductance robotics.

## Four numerical reversals affect close decisions

The [switched model](../../reve/lab/terminal.hpp) uses a monotone cubic charge function, solves the inverse and integrates voltage against charge. It repeats each floating interval with current estimated from both ends. The [separate test](../../reve/lab/terminal_trial.cpp) found a maximum normalized voltage-area disagreement of 5.65 × 10⁻⁸ or less against numerical integration. The ideal constant-speed test was within 0.023 mA. The [refinement table](../../reve/evidence/transitions-mesh.csv) includes 72 closed loops at three coarser meshes against 0.375 ns floating steps and four subdivisions elsewhere. At 12 ns the largest initial voltage area change was below 0.031 ns equivalent. One subsequent rounded sample can change later commands. The [test suite](../../reve/tests/test_terminal.py) preserves such a branch.

Of 7,056 selection trials, 86 were within 0.04 percentage points of the RMS boundary or 0.12 points of the peak boundary. Repeating them at 2 ns and two subdivisions changed [four decisions](../../reve/evidence/edge_check-refine.csv), all passes to misses. Those four were alternative timing estimators outside the three selected methods. This is a sensitivity check, not a bound for the other cases. Fixed motion, single temperature, calibrated gains in ordinary tasks and lumped reverse conduction remain shortcuts. The bridge model cannot establish overvoltage, switching loss or survival.

[Run instructions](../../reve/README.md#compare-pulse-timing-and-measured-motion) · [Measurement references](../../reve/reference/identification.tsv) · [Paper hashes](../../reve/evidence/compensation-sources.json).
