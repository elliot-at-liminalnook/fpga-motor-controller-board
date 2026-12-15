# The small joint needs a quieter second current reading

**Carry two separate shunt readings forward for the finger trial.** With a magnetic backup sensor, 9 of 16 simulated 100 ms idle intervals stopped a healthy drive. An additional shunt produced no stops in the same 16 trials. The difference matters for a robot that needs to hold a light object. Neither choice caught a shared gain error.

## A small chance on each reading adds up quickly

The [original two-phase check](WITNESS.md) compares each backup on U and V with its main reading. The [executed calculation](../../revc/m4/step.c) requires a stop on two consecutive warnings on the same phase or a single severe difference. Warning means more than 328/32768 of span plus one sixteenth of backup magnitude. The severe threshold is 1311/32768 of span plus one eighth of backup magnitude. For P at zero these start near 80 and 320 mA. The span is 8 A.

The [58 analytical cases](../../revc/evidence/quiet.csv) approximate white noise through one filter pole with time constant τ. Divide one-sided noise density by `sqrt(4τ)` for its root mean square. Add 0.5 converter counts of independent noise in quadrature. Quantize each Gaussian sample to the nearest code, convolve seven distributions and compare the resulting phase averages with the exact single-precision thresholds. This represents a constant input and independent observations. The seven groups span 50 µs. Each code represents 5.37 mA.

| Second measurement at calibrated zero | Assumed response time constant | Noise density | Standard deviation after seven samples | Model stop probability across U and V in 100 ms | Switching trials stopped |
|---|---:|---:|---:|---:|---:|
| TMCS1133B5AQDVGR | 500 ns | 130 µA/√Hz | 34.76 mA | 63.63% | 9/16 |
| Same density, wider response | 145 ns | 130 µA/√Hz | 64.60 mA | rounds to 100% | 16/16 |
| TMCS1123B5AQDVGR | 637 ns | 170 µA/√Hz | 40.28 mA | 99.46% | 16/16 |
| INA240A2PWR on separate 3 mΩ shunt | 398 ns | 13.33 µA/√Hz | 4.16 mA | below 10⁻⁹ in this model | 0/16 |

The main [INA241A3IDGKR channel](INLINE.md) gives 6.56 mA per averaged phase. Projecting three uncorrelated channels onto the rotating current axis and keeping only 0–100 Hz gives 0.536 mA under ideal filtering. Switching ripple, drift and systematic bias can exceed that figure. The [manufacturer records](datasheet-log.md#a-backup-current-measurement-can-trip-on-its-own-noise) provide typical densities. A single pole does not reproduce a real noise spectrum.

For the first row, 1.603% of single-phase updates exceed the warning threshold. A three-state calculation tracks clear, one warning and stopped at 20,000 updates/s. The estimated waiting time on one phase is 0.198 s. An [independent seeded draw](../../revc/evidence/quiet.json) produced 32,745 warnings in 2,048,000 phase updates and stops in 319 of 512 two-phase trials. Field incidence is unknown. The calculation omits correlated noise, signal-dependent interference and temperature history.

## Real commands expose a separate common failure

The [340 switching cases](../../revc/evidence/sensing.csv) use the [Arm loop](PROCESSOR.md) at 60 kHz with seven spread groups, 12 centered bits, explicit main-channel hold, imposed speed and independent pseudorandom noise from sums of uniforms. Each case adds 0.7 mΩ for a magnetic sensor or 3 mΩ for the second shunt on each of the three leads, though the controller reads only two backups. This keeps the modeled impedances symmetric. At 2 A peak the additional three shunts dissipate about 18 mW total for balanced sinusoidal currents, compared with 4.2 mW in the three magnetic conductors. Sensor supply, board area and cooling remain separate costs.

- A +5 mA request on P with two shunts produced +5.05 mA at rest and +5.45 mA near 2 rad/s. The latter reached 14.15 mA in a winding. All 48 P transfer-inductance trials met the proposed mean limit. These trials used the same assumed inductance and correction on both shunts.
- The heavy joint with magnetic backup saw −52.60 mA and delivered **+36.19 mA** on a −50 mA request near 12 rad/s. The [trigger study](TRIGGER.md) addresses this bias. The arm has no grade for mean precision here.
- At working load all 12 single-channel-group reversals or halvings stopped the drive. All six simultaneous halvings escaped. On P, a 2 A request produced 4.000 A. On H, a 30 A request produced 60.06 A while the largest winding current was only 52.67 A. At a fixed rotor angle the rotating component can exceed the current in any one lead.
- An idle zero reading cannot prove that the scale or sign is correct. Keep an independent reference, a known stimulus and a separate physical trip. Test shared conversion, reference and calibration faults before crediting protection. The [external meter](METER.md) cannot by itself establish the current in each motor lead.

The switching trial also screens a 60 K offset change and initial offset, with a primary error on U and both backups shifted oppositely. It does not characterize production spread. A floating reference, magnetic interference, common shunt geometry errors, pickup and a converter sampling during an edge require separate tests. The next decisive evidence is the joint distribution of the two readings under actual switching, including rare tails and common faults. A logged zero with the bridge stationary is insufficient.

Run `python3 -B -m revc.quiet` and `python3 -B -m revc.sensing`. The [switching manifest](../../revc/evidence/sensing.json) pins the code, profiles, stimuli and raw response hashes.
