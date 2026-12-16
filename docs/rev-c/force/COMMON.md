# Learning a repeatable motion changed the answer more than the chip

**Both controller implementations recovered almost the entire 50 Hz variation at the object.** With a light instrument, an acceleration correction, a repeating command and calibration under motion, the median tracking error fell to about 0.106 gram-force (gf). The control program first had to learn the movement. During the first cycle it still missed by about 0.8 gf on average in the root mean square sense.

A [fresh set of 16 devices](REPEAT_START.md) started with a saved correction. That halved typical settling time to 40 ms. None met the 0.25 gf RMS target in the first 20 ms.

Use this design for a scheduled movement only. Do not assume it can avoid an unexpected impact. All results here are simulated.

## Match the actual command before comparing errors

We gave each system the [Revision C command](CLAMP.md) for the first small axis. The demand starts at 4 N, about 408 gf, and varies by ±0.020 N, or ±2.039 gf, at 50 cycles per second. It updates every 0.5 ms and stays constant for ten 50 µs motor frames. The 40 updates per period leave a staircase. Even a perfect reproduction has 0.13054 gf root mean square (RMS) error relative to a continuous sine sampled at the frame centres.

The [new experiment](../../../revc/force/common_command.py) computes RMS error against the **held command**. For each frame, subtract its requested force from the force actually transferred to the object. Square the errors, average them, then take the square root. We also report the earlier smooth-reference score. We analyze four complete cycles from 660 to 740 ms after the variation began. The early preload history differs between the locked shaft and the finger. It matches across controller variants on the moving finger.

| Mechanism and feedback | Arm processor, median RMS | FPGA, median RMS | Both signs within 0.25 gf RMS, Arm / FPGA |
|---|---:|---:|---:|
| Original locked shaft, one axis at a 35 mm lever | 1.443 gf | 1.443 gf | 0/1 · 0/1 |
| Moving finger with a sensor at the pad | 0.999 gf | 0.994 gf | 0/15 · 0/15 |
| Lighter instrument and acceleration feedback | 0.945 gf | 0.941 gf | 0/15 · 0/15 |
| Also learn the repeating variation | 0.146 gf | 0.146 gf | 13/15 · 13/15 |
| Also calibrate with moving weights | **0.106 gf** | **0.106 gf** | **15/15 · 15/15** |

The medians use the positive-start record. Both signs count for the last column. For the moving finger we also require continuing contact during the waveform, no clipping or loss of learning permission, less than 8 mm of travel, and peak force below 4.4 N throughout the simulation. The original clamp uses the existing uninterrupted electrical record and reports the load reaction torque divided by 35 mm. It has no moving contact. The improvement from that first row includes different mechanics, measurement and control. The remaining comparisons use the same devices and surfaces.

## Isolate changes that the controller caused

Each device sees three requests. One starts by increasing pressure, one starts by reducing it and one stays flat. The difference between opposite responses, divided by two, suppresses common background vibration. Compare its 50 Hz amplitude with the held command's amplitude. The [original clamp](index.html#replay/arm_clamp_-1_1) gave less than 0.007% for both controllers. The [calibrated finger](index.html#replay/arm_calibrated_6_1) delivered 98.59–100.18% across the 30 moving records. A good amplitude can still have the wrong phase, a constant bias or a large error during startup. The RMS test includes these effects within its time window.

Across the matched moving fingers, the processor version reduced RMS error by a factor of 5.34 to 18.60 between the first and final moving designs. The median improvement factor was 9.70. Repeating this comparison using programmable logic gave 5.36 to 18.60, with a median of 9.64. On the final design the largest difference between the two current calculations on the same finger was **0.00183 gf RMS**. Neither implementation won every pair.

The original test executed Arm instructions in emulation and the field-programmable gate array (FPGA) in Verilator. These new moving-finger records use the C current function compiled for the host or the [17-bit current logic](CLOCK.md) clocked in Verilator. The host runs the outer force loop and the mechanics. This comparison does not prove real-time execution, input wiring, sensor timing, power switching or physical protection.

## Challenge the result before using it

- **Time.** The [learned correction](HARMONY.md) needs the expected period. On the final design, the largest first-cycle RMS error was 1.216 gf. The worst 50 µs average missed by 2.06 gf over the positive-start waveform, or 0.502 gf in the late window. The median late error against the original smooth sine was 0.138 gf on Arm and 0.139 gf on FPGA. None of these values bounds an instantaneous impact.
- **Instrument.** The trial assumes a 1 g moving part and 0.35 g for motion sensing and mounting. The extra calibration uses known mean loads under periodic movement at 40, 62.5 and 125 Hz. It receives no 50 Hz calibration example. The [heavy instrument](OSCILLATION.md) can lose sight of a real force while learning makes it larger.
- **Numerical resolution.** Fourfold mechanical refinement on devices 0, 4, 6 and 8 kept both signs within the proposed limit with both current controllers. The positive-start RMS changed by up to 0.00197 gf. That exceeds the largest difference between processors in the final panel. Do not rank chips by this small difference.
- **Generalization.** The 15 simulated devices were used in earlier development. The earlier [new-device study](HARMONY.md) used smooth commands and different contact losses. Test new devices, shifted frequencies and [unexpected motion](WALL.md) before relying on a learned correction. The [irregular test](BALANCE.md) uses a different design.

[All 130 cases](../../../revc/force/evidence/common_command.csv) · [Source identities and signals](../../../revc/force/evidence/common_command.json) · [Rebuild and compare](../../../revc/force/README.md)
