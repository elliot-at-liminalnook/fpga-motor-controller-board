# Fast current control alone leaves a sharp peak in joint force

**Keep the force task close to the actuator. Match it to the joint and the load.** In the nominal fixed-output simulation a 164 Hz command produced 4.42 times the requested torque. Adding slow feedback from an accurate torque sensor raised the peak to 6.14. This could turn a gentle tap into a much harder impact. The first frequency where the response drops by 3 decibels would conceal both problems.

The [50 Hz interaction goal](../../REQUIREMENTS.md) is a proposal for torque measured at the load. Test both directions and useful amplitudes. Separately time the first corrective switch command and check stability on contact. These simulations give no physical bandwidth rating.

## Damping works in the smooth model

The [linear analysis](../../revc/elastic.py) represents a motor connected to an output through a spring and a damper. It counts how much of a sine-wave request reaches the test stand. Gain 1 means full amplitude. A negative phase means the load trails the request. The peak is the largest gain on the swept grid. An unstable response grows after a disturbance and gets no score.

| Policy | Gain at 50 Hz | Phase at 50 Hz | Largest gain on fixed stand | Unstable out of 98 | Within ±3 dB to 50 Hz with no larger peak anywhere |
|---|---:|---:|---:|---:|---:|
| Request motor torque directly | 1.097 | −9.6° | 4.42 | 0 | 0 |
| Smooth request twice at 90 Hz | 0.840 | −59.1° | 1.06 | 0 | 40 |
| Correct from shaft torque | 1.120 | −8.2° | 6.14 | 0 | 0 |
| Add rotor speed correction at 2 kHz | 0.988 | −23.7° | 19.01 | 44 | 2 |
| Apply speed correction locally at 20 kHz | 1.044 | −25.3° | 1.05 | 0 | 40 |
| Infer speed from the difference between motor and shaft torque, reject slow drift | 1.058 | −25.8° | 1.08 | 8 | 28 |
| Same inference on a delayed 1 kHz host | Unstable | — | — | 92 | 0 |
| Host force correction with local 20 kHz damping | 1.094 | −49.6° | 1.10 | 0 | 48 |

The first three columns use the nominal fixed stand. The last two include different supports and delays. Cases are engineering challenges with equal counts per policy. Counts have no probability interpretation. The [full screen](../../revc/evidence/effort-screen.csv) covers 12 choices. A large peak can occur beyond the commanded band when the robot hits something. The grid checks neither every frequency nor all possible environments.

The nominal plant places 10% of the example inertia J on the geared rotor and 90% at the output. The coupling spring has stiffness 0.09 J (2π × 175)². The damper uses a damping ratio of 0.12. The load is clamped or rests on a spring of stiffness J (2π f)² with a damping ratio of 0.25 for f equal to 25, 100, 250 or 500 Hz. The [cases](../../revc/effort.py) vary inertia, damping, link frequency, torque response and signal delay. The fixture frequency describes stiffness relative to J. It need not equal a resonance of the complete system.

The motor torque follows a single 1 kHz pole. The local task samples at 2 kHz with a 300 µs old signal and 100 µs to apply the command. The host alternative samples at 1 kHz and takes 1.2 ms to apply it. Torque feedback adds 0.05 times the error and integrates at 2π × 5 per second. Angle damping takes a filtered difference of positions with a 1 kHz filter and a gain set for 0.5 damping ratio on the nominal rotor and spring. The fast version uses the previous 50 µs update. Torque inference integrates acceleration with a 5 Hz leak. The drift-rejecting version adds a second 5 Hz high-pass filter.

The solver advances the continuous equations between exact sample and command times. It tests every closed-loop eigenvalue magnitude against 1 minus 10⁻⁹. It reconstructs the fundamental including the sample hold. Nominal spacing is 0.25 Hz. Other cases use 1 Hz through 100 Hz and 2 Hz afterward up to half the task rate, excluding the endpoint. The ±3 dB comparison uses gains from 1/√2 to √2. The [per-case results](../../revc/evidence/effort.csv) report both the first drop and the first departure in either direction.

## Realistic signal limitations change the decision

**Differentiating a coarse angle can command a large kick.** On the heavy example one transition of a 4,096-count motor encoder at 20 kHz requests a 21.57 N·m correction before clipping. The nominal working torque is 17.28 N·m. Even 16 ideal bits give a 1.35 N·m step. A 22-bit theoretical step gives 0.021 N·m against the small request of 0.0288 N·m. [All resolutions](../../revc/evidence/effort-counts.csv) assume exact transitions. Check noise, delay, effective resolution and periodic angle error before paying for a higher bit count.

**Gear drag can hide a small command.** The [time simulation](../../revc/tools/effort.cpp) includes a voltage limit, sample timing, quantization, a flexible joint and optional dry friction. For the heavy profile with 8.64 N·m preload and a 3.456 N·m sine, torque feedback gave 1.057 gain and −24.9° phase. Drift-rejecting inference fell to 0.258 gain with substantial distortion. The inference treated gearbox drag as rotor acceleration. With torque feedback even a separate fixed drag of 0.2% of working torque reduced the small signal to 0.0044 gain. None of these friction values is a measured gear property.

**Mechanical play can dominate reversal.** Remove preload and add 0.33° of clearance. Direct drive reached 28.44 N·m and shaft torque correction reached 31.19 N·m for the same 3.456 N·m request. Fast angle damping reduced the peak to 2.89 N·m and also lost nearly all of the commanded tone. A small peak alone cannot demonstrate control. Compare a preloaded drive, lower friction and sensing on the load side of the clearance before tuning harder.

## The two calculations agree where their assumptions overlap

The [504 time trials](../../revc/evidence/delivery.csv) ramp the static request from 5 to 40 ms and start the tone at 100 ms. They score the final 200 of 400 ms against the physical load reaction. The motor voltage ceiling is 0.84 times the supply divided by √3. Where included, the friction model scales with the sum of motor and transmitted torque magnitudes using (1 − efficiency)/(1 + efficiency). Encoder resolution is 4,096 counts where specified. The synthetic [strain measurement](INTERACTION.md) gives 7,200 readings per second, with an assumed 20 µs transfer. Age at use spans 233–345 µs. The simple current source bypasses the actual switch commands and digital current loop.

All [32 matched linear comparisons](../../revc/evidence/delivery-linear.csv) agree within 0.025 gain and 1° at 50 Hz. This allows the varying sample age and the difference between an instantaneous sample and a filtered reading. Direct and smoothed cases agree within 0.001 gain and 0.1°. The [12 integration checks](../../revc/evidence/delivery-mesh.csv) use 18, 36 and 72 steps per 50 µs. The last refinement changed gain by at most 0.00041 and peak torque by 0.0063 N·m. These comparisons check numerical implementation. They leave the assumed mechanism, load and sensing uncertain.

Published robots illustrate why these distinctions matter. [Wensing et al., Fig. 11](https://www.mit.edu/~pwensing/Papers/Wensing_et_al-2017-TRO.pdf) report 0.875 ms current rise and 3.38 ms foot force rise. [Yu et al., Figs. 11–12](https://arxiv.org/abs/2004.00467v1) report 57.8–62.4 Hz torque bandwidth at three amplitudes. [Gealy et al., Fig. 6](https://arxiv.org/abs/1904.03815v2) report substantial hysteresis including motor detent torque. Those measurements apply to their mechanisms. See the [source log](datasheet-log.md).

Run `python3 -B -m revc.effort` and `python3 -B -m revc.delivery`. Keep [faults and limits](AUTHORITY.md) in the same review. The decisive physical test would measure motor current, rotor and joint angles, shaft torque and an independent load at the same time through both reversals and a disturbance.
