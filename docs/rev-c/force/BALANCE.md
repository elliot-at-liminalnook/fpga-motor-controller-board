# A small second motor buys speed. Friction can take it away.

**Keep the second drive as an optional fast path for a fingertip that must change pressure rapidly.** At 4 N of grip in simulation it cut the median error on an unpredictable sequence by 70%. All 24 fingertips managed a 0.25 gram-force (gf) sequence at light touch with the fixed version. One missed when I let the controller adjust its own gain. The simpler motor remains competitive when a change can take 50 ms.

These are moving, closed-loop simulations with the [wide support](GUIDERS.md), under a fixed normal contact at a fixed but unknown offset. The primary controller includes [calibration under motion](HARMONY.md). We have no physical force trace to confirm the result. The [previous comparison](VOICE.md) explains the independent mechanical model and why the second actuator needs to act across two springs.

## The best control choice depends on grip

Use a fixed correction at light touch. Re-estimate it during frequent changes on a firm grip. Always bound the correction.

I tuned on twelve simulated fingers, then drew **24 different devices and 24 new pressure sequences**. Each initial squeeze used a one-gram touch. The same commands ran with the primary motor alone, with fixed voltage scaling based on the measured squeeze, and with a further automatic adjustment. All three used identical contact conditions for a device. The last two shared the same varied actuator. The first omitted its mass, spring and friction.

| Hold and command range | Main motor | Two drives | Two drives learning | Project screen |
|---|---:|---:|---:|---|
| 1 gf ±0.25 gf | 0.101 / 8 | **0.062 / 24** | 0.046 / 23 | ≤0.10 gf RMS, ≤0.50 gf peak |
| 4 N ±1 gf | 0.375 / 0 | 0.169 / 17 | **0.112 / 20** | ≤0.25 gf RMS, ≤1 gf peak |
| 10.5 N ±1 gf | 0.400 / 0 | 0.209 / 8 | **0.132 / 16** | Same as 4 N |

Each cell gives median root mean square (RMS) error in gf over the changes and the number of complete passes out of 24. The robot cannot score a pass by letting go and touching again. I checked every integration interval for separation and peaks. I also kept the approach, return to hold, tilt, spring range, existing trips, provisional 8 mm motor travel, rated coil excursion and a proposed 0.20 A peak limit. [Results](../../../revc/force/evidence/balance.csv) and [input and outcome for each device](../../../revc/force/evidence/balance_cases.csv).

- A pass does not ensure faithful amplitude. During the last third of the light sequences the middle 90% of gains spanned 0.62–1.09 with fixed settings and 0.89–1.05 with learning. For a buyer who cares about amplitude that single missed peak deserves investigation before choosing.
- Device 13 reached **0.527 gf** of momentary error under light contact with learning. It averaged 0.044 gf RMS. A good average hid the peak.
- All four 4 N misses with learning involved the softer 2 N/mm object. Device 3 missed by the most on average. Its 0.161 gf mean bias accounts for 26% of its mean square error. The final gain was close to one.
- At 10.5 N all eight 2 N/mm objects exceeded 8 mm. The object alone takes 5.25 mm. The whole mechanism needed as much as 10.85 mm including approach and elasticity. A longer stroke could address that limit. It would leave two of these eight outside the peak limit and one outside the RMS limit. The 8 mm screen is an engineering assumption.
- With learning the worst average additional coil heating during a sequence was 0.083, 34.7 and 57.8 mW respectively. The largest **combined** winding losses were 0.019, 0.630 and 3.35 W. Account separately for the amplifier, conversion, logic, wiring and host. The maximum current in the second winding was 190 mA.

A sequence contains 32 changes among five equally spaced levels. Each change takes 1, 2, 4, 8 or 12 ms on a smooth curve, followed by a 2–19 ms pause. The experiment also returns to the original pressure. The controller receives the new value each 50 microseconds. It cannot see future samples. The gain is the projection of actual force change onto requested change, relative to the original command. The RMS score includes the error already present at the start.

## The ratio matters more than the advertised power

The larger speaker gave the worst light contact in the [initial sweep](../../../revc/force/evidence/tandem.csv). A high force per amp can come with a stiff suspension. The suspension acts even with the amplifier commanding zero volts.

| Twelve tuning devices | Median RMS at 1 gf | At 4 N | At 10.5 N | Worst use of rated excursion |
|---|---:|---:|---:|---:|
| Main motor | 0.091 gf | 0.319 gf | 0.354 gf | — |
| One PMT20 | 0.034 | 0.178 | 0.413 | 89% |
| Two PMT20 in series | 0.035 | 0.148 | 0.374 | 89% |
| W1 initially | 0.033 | 0.163 | 0.184 | 88% |
| DMA45 | 0.114 | 0.144 | 0.306 | 73% |
| W1 rebalanced | 0.037 | 0.117 | 0.151 | 81% |

These rows use nominal transducers, different approaches to leverage and tuned gains. They compare systems. The smaller [PMT20](SOURCES.md) remains interesting for a light-only finger. The [W1](SOURCES.md#an-intermediate-actuator-also-needs-room-for-its-frame) is 40 mm across and costs $27.30 before a bracket, transmission and driver. Its case must stay off the light fingertip.

I used two lever ratios. The coil follows 0.1247 times the extension of the tendon spring plus 0.29 times the extension of the fingertip cushion. A common armature pushes on both. Equal and opposite reactions at both ends of each spring let the main sensor see static force. The light cap moves rapidly. The heavy carrier should barely move.

Consider a temporarily stuck motor, a stiff force sensor, a backing stiffness K and object stiffness S. If rod force R pushes the cap with fraction p, the cap moves pR/(K+S) at equilibrium with the carrier held. That transfers KpR/(K+S) to the carrier. The two levers also push the carrier directly with (g−p)R. To avoid accelerating it the forces must cancel, so **g/p = S/(K+S)** in this ideal limit. The best ratio changes with the object. Real masses, damping, initial compressions and irregular seating change it further.

This calculation suggested lowering the initial ratio of 1.33. With a representative 21 N/mm backing, the static answer is about 0.08–0.30. I compared both sides of this range and chose **0.43** for the mixed dynamic cases. I also reduced the lead applied to fast changes. The [nonlinear trial](../../../revc/force/evidence/armature.csv) evaluates the compromise. The transmission still assumes ideal alignment, a single elastic rod and a low-mass linkage. It lacks lateral forces, cross-axis vibration, cable binding, flexure buckling, magnetic interference and a full hand packaging study.

## Learning follows the part of the error that moves with the command

The controller observes the distance the motor moved from first touch to the main grip. For each new series it uses that distance per newton to adjust the voltage needed to make a small correction. It also uses the existing force estimate. A separate low-pass filter smooths the requested change. The voltage includes a term proportional to the slope of that smoothed value.

The adaptive version filters the command change and the estimated tracking error over roughly 6–65 Hz. A positive correlation suggests that correcting a little harder may help. It limits the multiplier to 0.69–1.56 of the starting value. It has no access to physical force, rod effort, winding temperature or object parameters. An erroneous sensor or a disturbance correlated with the command can fool the update. Do not treat it as a protection function.

## When the mechanism gets sticky, the smallest command goes first

On twelve tuning devices, adding 20 mN of sliding resistance raised nominal median light error from 0.037 to 0.082 gf. Only nine met the screen. Raising winding resistance by 20% on its own increased the median 4 N error from 0.117 to 0.152 gf. Replacing the W1 suspension stiffness with the value implied by its listed 200 Hz resonance changed that result to 0.124 gf. The published mass and compliance imply 219.5 Hz. [Cases](../../../revc/force/evidence/armature_cases.csv).

The 24 new trials vary winding resistance by ±5% and another −5% to +20% for temperature. They also vary force constant by ±9%, inductance ±30%, moving mass ±12%, spring rate ±20%, damping ±35%, rod stiffness ±55%, rod damping ±75%, each ratio ±3.5% and voltage conversion ±2.5%. These are independent challenge ranges, without a measured population distribution. The mechanism slides at 0–4 mN after elastic movement against 4–16 N/mm.

Magnetic coupling drops away from an uncertain centre with a rounded response. The coil suspension gets harder with compression. I used the [published mechanisms](SOURCES.md#exercise-the-winding-away-from-the-centre) to select adverse curves. The same magnetic factor sets force per amp and induced voltage per speed. The discrete spring force accounts for stored energy. A separate [static balance](../../../revc/force/evidence/equilibrium.csv) bounds 18 tests with an independently calculated elastic force and possible sliding force. Agreement was within 1 nN of those bounds. It checks algebra and units. Only a physical measurement can establish the actual curves.

## A pulse arrives much earlier than it settles

**A second drive cuts the wait for a nudge. It can also press too hard at first.** I put the same mechanism through a complete cycle. It held 1 gf, added 0.25 gf and removed it, squeezed to 4 or 10.5 N, added and removed 1 gf, came back to 1 gf, repeated the 0.25 gf test and let go. The second motor was physically present throughout its runs. Fixed light gain and adaptive heavy gain used a common 770 Hz filter during the three tests. A paired replay removes only one pulse at a time to measure how much pressure it actually caused.

| Full cycle, 24 runs each | 90% of light change | 90% of loaded change | Loaded settling | Worst loaded change from a +1 gf request | Overall within 8 mm |
|---|---:|---:|---:|---:|---:|
| One motor, 4 N | 44.9 ms | 11.13 ms | 14.05 ms | 1.49 gf | 23 |
| Both motors, 4 N | 0.78 ms | 0.33 ms | 5.95 ms | 1.68 gf | 23 |
| One motor, 10.5 N | 44.85 ms | 10.75 ms | 15.98 ms | 1.75 gf | 15 |
| Both motors, 10.5 N | 0.78 ms | 0.35 ms | 6.38 ms | 1.42 gf | 16 |

The three time columns show medians. Settling means the slower of adding and removing pressure, within 25% of step size for the rest of a 200 ms hold. Two 4 N runs with the additional winding missed this timing condition on at least one adjustment. The original paired force screen checks the last 45 ms on each plateau separately. It requires agreement within a quarter of the step, maximum absolute error within 0.25 gf, contact and a clear release. Every run eventually had zero normal force for at least 50 ms. Read [cycle statistics](../../../revc/force/evidence/pressure_lap.csv) with the [individual failures](../../../revc/force/evidence/pressure_lap_cases.csv). The rapid arrival is measured in 50 µs intervals on known commands. It excludes network latency. The test does not demonstrate a reaction to an unexpected disturbance.

## Let go of the strong grip earlier

**Spend more of the planned return near the delicate pressure.** When the old request arrived back at one gram-force the actual object could still be under much higher pressure. The main motor had not finished removing the stored compression.

For the same total return time let v be the fraction of time remaining. Change the interpolation weight from v²(3−2v) to v⁴(5−4v) on the existing fractional-force trajectory. The robot initially backs off faster, then eases into the delicate touch. I tested 18 further devices. The table gives the largest force from the end of the descent until the next planned adjustment and the number of devices already within ±0.25 gf for the rest of that interval.

| Return | Old peak / count | New peak / count | Worst speed before → after |
|---|---:|---:|---:|
| Main, 4 N over 150 ms | 2.73 gf / 0 | 1.89 gf / 8 | 48 → 82 mm/s |
| Both, 4 N over 150 ms | 2.31 gf / 2 | 1.45 gf / 14 | 48 → 82 mm/s |
| Main, 10.5 N over 320 ms | 2.24 gf / 7 | 1.21 gf / 18 | 56 → 88 mm/s |
| Both, 10.5 N over 320 ms | 1.62 gf / 12 | 1.07 gf / 18 | 56 → 88 mm/s |

All retained contact and released. Six of the 18 strong cases still needed more than 8 mm. On the primary-only 4 N return, worst tracking error **during** the descent rose from 13.95 to 15.25 gf. The method helps the endpoint. It spends speed and pressure error on the way there. [Summary](../../../revc/force/evidence/ease.csv) and [cases](../../../revc/force/evidence/ease_cases.csv).

## A plausible driver needs hundreds of milliwatts

**Budget at least $33.63 in parts for one extra drive before the transmission and protection.** The W1 plus a 12-bit digital-to-analog converter and dual linear amplifier set that floor for this example. See [device conditions and pricing](SOURCES.md#the-auxiliary-driver-adds-standing-power). This mechanism belongs in a comparison with a slower single motor and a smaller light-only actuator.

Both amplifier channels buffer voltages near 2.5 V from a 5 V supply. One follows the reference, one the programmed output. Their difference drives the winding. I tested the resulting 1.221 mV increments, one code of sinusoidal error over eight codes, 0.14 Ω and 1 µH additional series impedance, a 0.6 mV residual offset, a further 2 mV ramp and one frame of delivery delay. The winding uses the actual voltage difference. The simulation assumes adequate amplifier settling before the effective delivery time. There is no amplifier stability or switching-transient qualification.

| Condition | Passes | Median RMS | Peak error | Largest average 5 V power allowance |
|---|---:|---:|---:|---:|
| 1 gf, fixed | 23/24 | 0.071 gf | 0.462 gf | 76 mW |
| 4 N, learning | 20/24 | 0.121 gf | 1.227 gf | 520 mW |
| 10.5 N, learning | 16/24 | 0.142 gf | 1.455 gf | 673 mW |

For each sequence I bounded mean absolute current by RMS current calculated from resistive losses. I added a 12 mA allowance for quiescent current and a static converter. This covers an ideal class B output with that allowance. It excludes the supply converter, dynamic overhead, digital logic, idle time, leakage and fault recovery. Subtracting actual electrical output from that allowance gives up to 618 mW for electronics. Applying the amplifier data sheet's test thermal resistance to all of it would suggest about 29 °C rise. Neither this estimate nor the winding resistance sweep establishes temperature in a hand.

A steady 35 mV error from the start was less troublesome than a 14 mV sudden change. The macro controller could already feel the steady error. Injecting a 200 mV positive disturbance for one 50 µs frame when enabling trim left only **5 of 12** light trials inside the limits. The contact reached 1.96 gf. The duration is a stress assumption. Keep reset, changed calibration and independent inhibition in the protection tests. [Driver comparison](../../../revc/force/evidence/coil_driver.csv) and [cases](../../../revc/force/evidence/coil_driver_cases.csv).

## Four comparisons survive smaller integration steps

I held the controller and sensor clocks fixed and repeated three altered devices and a power glitch at 120, 240 and 480 kHz internal integration rates. The [differences from the finest run](../../../revc/force/evidence/coil_refine.csv) reached 0.0020 gf RMS and 0.0193 gf peak. All four retained their classifications. The deviations did not always shrink monotonically. Do not resolve a marginal decision on the basis of the last digit.

See the [replay instructions](../../../revc/force/README.md#compare-two-drives-through-a-complete-pressure-cycle). The calculations use the force bench and the documented digital control implementation. The additional pressure law and analog driver are research models. The motor controller still needs actual hardware integration and independent protection.
