# Which cheap sensor still lets a finger do the work? (Investigator 3, sensing)

**Status: in progress, last update 16:42 EST 2026-12-16.** All results are simulation or calculation. No physical measurement of any of these sensors in a finger exists.

## Conclusion so far

1. **No family in the bench survives without a force or deflection sensor at the contact.** Motor current plus encoder, even with a friction model and cogging map fitted per device on the same data (optimistic), leaves 16–19 gram-force (gf) root-mean-square (RMS) error on the gm28 direct drive and 32–72 gf on the geared motors. The tasks need 0.5 gf (Touch), 1 gf (Fragile), 2.5 gf RMS (Track) and 5 gf (Hold). Hand calculation: a stationary transmission can hold any force inside ±(dry friction + efficiency loss × force) = ±12.3 gf at 1 N for the gm28 without changing current.
2. **Converter speed is not the constraint.** Down to a 400 Hz output and with 5 ms extra latency, nothing is lost. Per-sample noise up to 0.01 N at 4 kHz costs almost nothing. What decides success is noise *density* (noise per root hertz), gain accuracy (adversary: <1.5–2 %), hysteresis (<~0.2 gf) and creep.
3. **Cheapest candidate that keeps all six bench families (provisional):** _pending the 24-device candidate run._ On an 8-device preview, a $3–6 Hall-effect spring design is marginal on Squeeze and One gram; the $12.62 amplified bridge keeps everything; HX711 (80 samples/s) fails even as an optimistic bound; force-sensing resistors, magnetic skins and sensorless fail.

## Terms

- **gf (gram-force)**: 0.00980665 N, the weight of one gram.
- **Noise density**: noise RMS divided by the square root of the measurement bandwidth. A slower converter with the same per-sample noise has a *higher* density because it averages fewer samples per second.
- **Hysteresis**: the reading on the way up differs from the reading on the way down at the same force.
- **Creep**: the reading keeps changing under a constant force.
- **Series spring / Hall sensor**: a small spring carries the contact force; a magnet on it moves towards a magnetic-field sensor (Hall-effect sensor), so field indicates deflection, hence force.
- **Sensorless**: estimating contact force from motor current (torque) and encoder motion only.

## Method

The bench (`common.cheap`, gm28 motor, mode-4 controller, 24 development devices 0–23) reads force at the contact face (`sim/measure.hpp`). Sensor imperfections are rig fields: `force_rms` (noise per output sample), `force_period` (output period, 50 µs ticks), `latency`, `force_code` (quantization), `beta` (gain), `bias`, `memory` (hysteresis), `relax` (creep), `nonlin`, `sensor_mass`. The controller is unchanged and is not told about the error. Families 6–9 are not in the bench and are argued by calculation only.

## Results

### Experiment 1: one sensor field at a time (simulation, 24 devices)

Successes per family out of 24. Reference ($805 hinge) on the same devices: Touch 24, Fragile 24, One gram 10, Hold 24, Squeeze 20, Track 24. Cheap baseline (bridge + amplifier): 24, 24, 11, 24, 19, 24.

| Setting | Touch | Fragile | One gram | Hold | Squeeze | Track |
|---|---:|---:|---:|---:|---:|---:|
| baseline (noise 0.00104 N at 4 kHz) | 24 | 24 | 11 | 24 | 19 | 24 |
| noise 0.003 N | 24 | 24 | 11 | 24 | 19 | 24 |
| noise 0.01 N | 23 | 24 | 8 | 24 | 17 | 24 |
| noise 0.03 N | 4 | 21 | 2 | 24 | 1 | 24 |
| noise 0.1 N | 0 | 1 | 0 | 9 | 0 | 19 |
| 2 kHz output | 24 | 24 | 11 | 24 | 19 | 24 |
| 1 kHz | 24 | 24 | 10 | 24 | 19 | 24 |
| 400 Hz | 24 | 24 | 9 | 24 | 19 | 24 |
| 200 Hz | 24 | 21 | 3 | 23 | 10 | 16 |
| +0.5 ms latency | 24 | 24 | 11 | 24 | 19 | 24 |
| +1 ms | 24 | 24 | 10 | 24 | 19 | 24 |
| +2 ms | 24 | 24 | 10 | 24 | 19 | 24 |
| +5 ms | 24 | 24 | 9 | 24 | 19 | 24 |
| quantization 0.001 N | 24 | 24 | 11 | 24 | 19 | 24 |
| quantization 0.003 N | 24 | 24 | 11 | 24 | 19 | 24 |

Hand calculation (test `NoiseThreshold`): the mode-4 loop (ω = 95 rad/s, about 15 Hz) passes noise with an equivalent bandwidth of π/2 × 15 = 23.6 Hz out of a 2 kHz band, so contact force noise ≈ 0.109 × sensor noise. Touch needs 3 × that < 0.5 gf, giving a threshold near 0.015 N. The simulation loses 1/24 at 0.01 N and 20/24 at 0.03 N. The test fails if 0.01 N keeps under 90 % of baseline or 0.03 N keeps over 50 %.

### Experiment 2: sensorless observability (simulation)

_See conclusion 1._ Files: `revc/out/affordable/team/sensing/sensorless_<motor>_<dither>.csv`.

## Failed hypotheses

- *Motor current with a calibrated friction model can replace a force sensor on a low-friction direct drive.* Falsified in the bench: 16–19 gf RMS (gm28, no dither), 8–10 gf with dither, vs 0.5–5 gf needed.

## What this does not cover

- Families 6 Lift, 7 Slip, 8 Obstruction, 9 Let go are not in the bench.
- No physical measurement of any sensor in this finger.
- The bench friction model of each drive is itself an uncertain assumption (`prototype.configuration`).
