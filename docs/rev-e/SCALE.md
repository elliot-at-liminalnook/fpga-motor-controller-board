# A reference works only where it shares the fault

**Separate the current paths and test the conversion scale with an independent voltage.** The two protections cover different faults. Even a working reference cannot detect an amplifier upstream of its connection. Two identical amplifiers can fail the same way. Neither guarantees that the torque a mechanism needs reaches the load.

## Low current favors a known voltage

We froze [four candidate paths](SCALE-TEST.md) before exercising six new device lots from 5350. All use the [indexed alarms](ADJACENT.md). The demanded current and fault profile match across choices. Only the observation of the fault differs. The physical torque sequences must agree sample for sample before intervention.

| Assumed location of a scale error | Hidden / 912 | 95th percentile delay among detections | Maximum delay among detections | Sustained error before cut with one extra period / 768 |
|---|---:|---:|---:|---:|
| Both measurements upstream of reference | 658 | 5.05 ms | 11.82 ms | 615 |
| Same fault also affects the reference | 0 | 1.40 ms | 3.12 ms | 5 |
| Backup currents independently scaled | 77 | 1.85 ms | 11.00 ms | 239 |
| Independent scaling and 200 µs accumulated comparison | 0 | 1.83 ms | 9.80 ms | 166 |

A sustained error means three successive pulses outside 25% of demanded torque. 768 of the 912 injected trajectories would reach that threshold without a monitoring cut. At 2.5% demand all five remaining reference-path misses occurred during gradual changes. The error metric includes tracking error from the underlying machine and drive. No option allowed a first reversed or over-limit pulse through the simulated cut in the 40 histories that would have had one. Sudden collapse to zero caused all 40. No stopping or gate behavior enters this table.

The reported delay starts at the boundary after the first affected sample. The extra communication period applies only to the last column and the hazard count here. All methods with coupled signals refused 17 of 288 uncorrupted histories, including eight mismatched magnets and nine low-inductance profiles. All 48 reference-only faults were detected. Identical observations on isolated ordinary histories were counted once.

## Test the actual fault boundary

A 2.5 V [REF3025E](https://www.ti.com/lit/ds/symlink/ref30.pdf) source would yield about 3,103 counts on an ideal 3.3 V, 12-bit converter. Model a separate channel reading that source at the midpoint, source allowance ±0.2%, conversion rail ±0.5%, offset ±3 counts and one count standard deviation. Accept 3,055 through 3,151. The [source record](../../reve/reference/polarity.tsv) identifies the part. The simulation does not establish rail independence, temperature error, loading or the availability of another synchronized channel.

We change the **centered** count about 2,048. A real failing reference rail could instead move the entire transfer, change the amplifier midpoint or cause other circuits to drop out. A deliberately isolated backup sees the unchanged plant through the previous secondary model. Its two 12-sample sums are compared directly and over 12 periods with a 5-count average allowance plus 2% of the absolute backup sums. Shared copper, power, heat, reference, calibration or software faults could invalidate this comparison. Include simultaneous faults and direct output effort measurement in later qualification.

[Results](../../reve/evidence/proof_voltage-summary.csv) · [episodes](../../reve/evidence/proof_voltage-episodes.csv) · [all trials](../../reve/evidence/proof_voltage-trials.csv.gz) · [input receipt](../../reve/evidence/proof_voltage.json) · [replay](../../reve/README.md#check-fault-detection-before-interruption)
