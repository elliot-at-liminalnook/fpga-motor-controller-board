# The branch switch still lacks a credible driver

**Keep the 42 V, 2.2 µH inlet on hold.** The two transistors can both be under their voltage ratings while the driver that should open them sees a destructive transient. Increasing local capacitance helps voltage stress and can raise current above the point where we trust the inductor model. No full protection solution passed.

## The current has to go somewhere

The [inlet study](INLET.md) found reverse interruption near 100 A when the shared supply shorts. The motor controller's own charged capacitors briefly feed the short. Opening a switch cannot instantly stop the current in a wire with inductance. A local suppressor must carry that current. A few nanohenries **between** it and the switch can still create a fast transient. A change of 100 A in 20 ns across just 10 nH needs 50 V.

[Forty signed circuit calculations](../../reve/evidence/lead_check-signed.csv) reproduced the [wire integral](../../reve/lab/freewheel.py) within 0.192% for clamp energy and 0.000054% for duration. At −99 A, 1.812 µH and a dead short, the assumed 1 V plus 5 mΩ rectifier conducts for 136 µs and absorbs 8.08 mJ. At +38 A, 2.23 µH and a live 42 V source the upper comparison reaches 5.10 mJ. The positive path uses two slopes from [ST SM30T56AY table 2](https://www.st.com/resource/en/datasheet/sm30t56ay.pdf#page=3). Extrapolations, rectifier identity, recovery, repeated pulses and the nanosecond response need separate tests. An 8/20 µs waveform rating does not specify the first few ns.

## The published switch model understates charge

[TI's older simulation archive](https://www.ti.com/lit/mo/slpm159a/slpm159a.zip) and the [current CSD19536KTT data sheet, pp. 1 and 3](https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf#page=3) give different typical values. Integrating the two original tables gives 187.50 nC at 50 V. The [two programs](../../reve/evidence/ktt-screen.csv) give 187.32 nC across 0.5 and 2 µs ramps versus **335 nC** in the data sheet. At 25 °C the programs reproduce 2.077 mΩ under 100 A with 10 V at the gate and 0.891 V reverse drop. At 125 °C they give 3.654 mΩ and 0.790 V. Good resistance does not validate charge or recovery.

The [adapter](../../reve/lab/ktt.py) checks the archive and member digests before reading a single text member locally. Texas Instruments retains its 2015 model and notices. Only the adapter, [hashes, tool attribution](../../reve/evidence/ktt.json) and test results are in this project. It translates the channel model to BSIM3 level 49 in ngspice 47 and level 9 in Xyce 7.10, resolves the resistance temperature terms, and integrates piecewise-linear capacitances into paired charge laws. The tables use 559 points each before reduction with a 2% interpolation criterion. This translation has no supplier validation. Use the original terminal sensing, alternate injection points and a separate linear 2.95 nF increment to reach 335 nC at 50 V as sensitivity tests. Equal charge at one voltage cannot reproduce the full capacitance curve.

## The two switching programs agree only after a material change

Neither program finished the two opposed switches with original charge sensing and injection points. The source model differentiates a voltage at a different pair of nodes than where it delivers current. Across package inductance this poses a numerical problem. The [internal approximation](../../reve/lab/open_pair.py) colocates sensed voltage and applied charge at the respective internal terminals. It changes the circuit. Results for this approximation can falsify a comfortable margin. They cannot qualify the transistors.

[Seventy-eight attempts](../../reve/evidence/interrupt_branch-runs.csv) yielded 69 completed traces. [Five comparison groups](../../reve/evidence/interrupt_branch-summary.csv) lack one or both traces, 22 ran in one program and 23 agreed in both within 0.030 V on peak blocking voltage and 0.202% on positive terminal work. Tightening the nominal step from 0.5 to 0.125 ns changed peak blocking voltage by under 0.1 V. Some currents still exceeded 19 A in the last 20 ns of the 350 ns window. Positive terminal work includes displacement current and stored energy. It is unsuitable as a direct heat estimate. See [waveforms](../../reve/evidence/interrupt_branch-waves.csv.gz).

Two common-source transistors separate side A, the cable, from side B, the 42 V local supply. The simulated far end settles to 0 V by 15 ns in the reverse case. An ideal 10 V common drive falls from 30 to 40 ns through 1.35 Ω with individual 2.7 Ω gates. Assume 1 nH on the local side, 1.812 µH in the cable and 200 pF on A. The approximate opening demand of −96 A is below the [99.25 A pre-opening finding](INLET.md). This test alone cannot establish a worst case.

| Initial current | Path to suppressor | Highest blocking voltage | Lowest shared source | Extreme at cable | Peak slew on B |
|---:|---:|---:|---:|---:|---:|
| −96 A | 2 nH | 64.78 V | −15.86 V | −16.66 V | 1,559 V/µs |
| −96 A | 10 nH | 101.24 V | −54.87 V | −55.70 V | 1,728 V/µs |
| −96 A | 20 nH | 101.31 V | −58.52 V | −59.38 V | 2,538 V/µs |
| +38 A | 2 nH | 29.44 V | 38.86 V | 68.70 V | 692 V/µs |
| +38 A | 20 nH | 71.64 V | 2.51 V | 111.94 V | 483 V/µs |

These are ngspice examples with extra output charge at 25 °C. At 20 nH, +38 A, side A exceeds 100 V even while the transistors stay well below it. At 2 nH and −96 A, using the file's charge alone shifts the blocking peak from 64.78 to 62.04 V. Raising the local connection to 8 nH with extra charge gives 99.18 V. Seven completed traces exceed the transistor rating and 17 violate at least one tracked source or gate-driver pin bound. Count both programs as calculations on shared assumptions.

## A larger capacitor trades voltage against current

With 20 nH to the suppressor, a capacitor at A with 40 mΩ and its own 1 nH connection produces the following [extended 2 µs examples](../../reve/evidence/bypass-cases.csv). These are **effective** capacitances at 42 V and 25 °C under −96 A initial demand.

| Capacitance | Blocking peak | Lowest shared source | Peak cable magnitude | Last switch current over 9.6 A after gate release |
|---:|---:|---:|---:|---:|
| 220 nF | 68.73 V | −26.57 V | 99.35 A | 107 ns |
| 470 nF | 59.99 V | −17.98 V | 100.28 A | 104 ns |
| 1 µF | 54.12 V | −12.12 V | 102.25 A | 104 ns |

A charged bypass feeds the short until it discharges. At 470 nF, 15 of 20 calculations pass 100 A, the [inductor's 10% drop reference](https://www.coilcraft.com/getmedia/a2805f49-c9b8-42c0-9939-b2d75eed7288/ser2900.pdf), including repeats between programs. At 1 µF the maximum is 102.97 A. This invalidates reliance on that inductance bound even if the transistor blocks. At 100 nF and 20 nH all four calculations breach −30 V. Across [the expanded test](BYPASS-TEST.md) all 70 finished, [16 pairs](../../reve/evidence/bypass-pairs.csv) agreed within 0.005 V and 0.042%, and 38 were single calculations. These are parameter challenges without part, layout or survival credit.

## Direct connection of the control inputs remains rejected

Both drains exceeded 60 V/µs over a 1 ns interval in every completed trace. For the 70 bypass traces, even the smallest peak exceeded 313 V/µs. [TI TPS4811-Q1 §6.1](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf#page=7) specifies the 60 V/µs maximum separately for VS, CS+, CS− and ISCP. The source must stay between −30 and 100 V. The gate output must stay between −0.3 and 16 V relative to that source, with separate limits to ground. The 4 A peak sink comparison is a capability screen under an assumed drive waveform.

Filtering only VS on B with an ideal 10 µs time constant drops simulated slew below 2.5 V/µs in all 70 bypass traces. This omits supply loading, startup, noise injection and a physical charge pump. It cannot protect raw sense inputs. The column `comparisons` omits those direct pins, inductor bias, other driver pins, pulse limits and diagnostic timing. **Zero complete protection passes.**

Next evaluate an independently supplied, source-referenced discharge path with isolated control and separately supervised current sensing. Check package common-source inductance, independent veto latency at low supply, direct pin stresses, repetitive avalanche and [hot safe operating area](https://www.ti.com/lit/an/sluaao2/sluaao2.pdf) before permitting reliance. Challenge both branches at the full pre-trip extremes, including loss of gate power. A future measured double-pulse and signed interruption campaign would need separate authorization. Preserve [the design hold](../../VERIFICATION.md).

Protocols and source records are in [INTERRUPT-TEST](INTERRUPT-TEST.md), [LOCAL-TEST](LOCAL-TEST.md), [the parts index](../../reve/reference/branch.tsv) and [the source fingerprints](../../reve/evidence/branch-sources.json).
