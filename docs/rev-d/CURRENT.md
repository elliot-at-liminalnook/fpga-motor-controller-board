# Qualify the winding before substituting another 6 V motor

**A cheaper motor can perform the motion and still draw too much peak current.** In the low-inductance case at 40 kHz, 74 of 96 simulated motors exceeded the 0.75 A search target. The largest recorded peak was 0.897 A. None reached the separate 1.35 A trip model. A command limit, a measured current and a physical protection threshold answer different questions.

[Sampled current simulation](../../revd/sample.cpp) · [2,016 cases](../../revd/evidence/sample.jsonl.gz) · [768 refinement cases](../../revd/evidence/integration.jsonl.gz) · [Independent tests](../../revd/tests/test_sample.py)

## A driver and a separate current measurement are required

The [TI DRV8833, SLVSAR1E, section 6.5](https://www.ti.com/lit/ds/symlink/drv8833.pdf#page=6) gives 200 and 160 mΩ typical on its two conducting switches at 5 V, 500 mA and 25 °C. The 85 °C maximum values sum to 600 mΩ. Use 0.49 Ω including the two switches, 50 mΩ shunt and an 80 mΩ wiring allowance. Also try 0.74 Ω and the former 0.16 Ω total. None is a measured loop value. The modeled zero-voltage interval recirculates motor current, similar to the slow decay mode of Table 2. The 50 kHz listing is for internal regulation.

The same table of electrical properties gives typical 1.1 µs propagation and 450 ns dead time. The output transition times are 180 and 160 ns under a specified load. Propagation delay alone cannot tell whether a short input survives. Test disappearing pulses below 0.35 or 1.1 µs and up to 0.30 µs of polarity-dependent time loss. The latter group also includes 0.04 µs asymmetry. These interventions test uncertainty. They are not guarantees of the external switching rate or the driver transfer curve.

The listed minimum internal overcurrent trip is 2 A, already above the modeled 1.35 A. Independent electrical permission, signed measurement and interruption remain required. The [INA240A1](https://www.ti.com/lit/ds/symlink/ina240.pdf#page=5) has nominal gain 20 V/V, 400 kHz bandwidth and up to 25 µV offset. A 50 mΩ series measurement gives 1 V/A and the amplifier offset alone can contribute 0.5 mA. Approximate the response by a single pole, including a 35 kHz challenge. Switching recovery, parasitics, output swing, zero crossing, polarity, filtering and analog veto timing still need independent checks.

## Eight measurement channels do not eliminate the preamplifiers

The [ADS131M08, SBAS950B, p. 7](https://www.ti.com/lit/ds/symlink/ads131m08.pdf#page=7) limits each analog input to the analog supply minus 1.8 V at gains of eight or higher. At 3.3 V that leaves 1.5 V, while a balanced 3.3 V load bridge sits near 1.65 V. [Table 7-1](https://www.ti.com/lit/ds/symlink/ads131m08.pdf#page=19) gives 5.35 µV root mean square noise at gain one and 1.20 µV at gains 32–128 for 4,000 samples/s. Retain the [differential front end](../rev-c/force/affordable/BRIDGE.md) using the [OPA2388](https://www.ti.com/lit/ds/symlink/opa2388.pdf#page=8), nominal voltage gain 301 and converter gain one until the installed chain has evidence for a cheaper solution.

The [MT6701 datasheet rev. 1.8, pp. 25–26](https://www.magntek.com.cn/upload/pdf/202407/MT6701_Rev.1.8.pdf) describes a 24-clock transfer with 14-bit angle. With a proposed 10 MHz serial clock and 150 ns overhead it takes 2.55 µs per sensor. Eight sequential reads would take 20.4 µs out of a 50 µs frame, before processing and delivery. Clock limits, chip select timing, cable load, coherent acquisition, status flags and per-processor deadlines require an actual interface check. No real firmware was timed in this study.

## Phase sampling matters less than inductance in this model

Use seed 7431589 and the normally assembled [wide cassette](BUILD.md). Keep the same controller constants and calibration unless explicitly retuning. Reconstruct current from the modeled voltage pulse and the previous state, filter and sample the pulse, then feed it into the executed servo. Hold one observation per carrier and average those observations once per 20 kHz controller tick. The other arms change the sample instant, keep only the last, add one frame of latency, accumulate short pulse area, retune, vary resistance or substitute a winding. All 21 settings are in [the script](../../revd/sample.py). A matrix exponential independently checks the sampled response at five phases and two bandwidths. An untouched replay checks the original trajectory.

| Condition | Pass all seven single-axis jobs of 96 | Peak A | Axes over 0.75 A | 95th percentile largest winding energy per recorded job |
|---|---:|---:|---:|---:|
| Original feed and averaged current | 63 | 0.679 | 0 | 0.445 J |
| 0.49 Ω feed, 250 µH, 80 kHz, 0.35 µs cutoff | 63 | 0.675 | 0 | 0.445 J |
| 0.49 Ω, 250 µH, 40 kHz, 1.1 µs cutoff | 63 | 0.712 | 0 | 0.449 J |
| Same at 20 kHz, 16 substeps | 63 | 0.783 | 4 | 0.465 J |
| 65 µH, 80 kHz, 0.35 µs cutoff | 61 | 0.772 | 1 | 0.464 J |
| Same at 40 kHz | 62 | 0.897 | 74 | 0.516 J |
| 650 µH, 80 kHz, 0.35 µs cutoff | 63 | 0.661 | 0 | 0.444 J |

The peak is the largest recorded in the five scalar pressure tasks plus all three legs of the small-adjustment task. The obstacle summary lacks current and energy. These values give a floor on the required capability. The force criterion is independent. The 65 µH and 650 µH values are stress assumptions. Measure winding inductance versus rotor position, brush transitions, motor spread and current before claiming coverage.

## Preserve the failed time step

Ten of 96 at 20 kHz stopped with a transmission integration error at 50 µs. Keep those recorded exceptions. [Reducing the step](../../revd/integration.py) to 25 µs completed all 96. Comparing 25 µs to 3.125 µs changed zero seven-job verdicts and shifted relative force error by at most 0.00127 gram-force. One full carrier step shifted that error by up to 0.07708 gram-force on the 86 common cases. At 40 and 80 kHz all verdicts agreed between one and four subdivisions under the harsher cutoff. This tests discretization of the selected equations. It cannot validate the physical driver or establish convergence at every step.
