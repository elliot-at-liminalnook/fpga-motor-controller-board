# Modest gearing can recover the burst, but a loaded lift takes more

**Ask the builder for output effort, speed and load together.** In [the stock x1 comparison](COMMERCIAL.md), raising the reduction from 8:1 to 8.5:1 made the difference between missing and finishing a warm 200 ms pulse. Under reduced motor strength and gear efficiency, the first ratio clearing both the motion and stationary screens rose to 10.75:1. Accelerating while lifting needed more again. These are simulated gear ratios on [the synthetic H joint](../../revb/profiles.json). A new gear cannot qualify a controller for the owner's original current targets.

## The motor has to do the same work at each ratio

We kept 17.28 N·m standing torque, 34.56 N·m short torque and a separate 12 rad/s peak speed test. The stage uses [the x1 model from C](../rev-c/JUNCTION.md), its 12 V fan, 15 kHz switching, 40 °C air and a nine-cell supply. We test heat at 37.8 V, motion at 24.795 V after sag, and the conservative 887.5 W transfer ceiling at 37.8 V. Each phase keeps the same 1.419 mΩ lead, even at higher reductions. The controller adds another assumed 3 mΩ to the voltage drop. The [alternative speed column](../../reve/evidence/reductions.csv) also charges that loss against the transfer ceiling.

| Gear | Standing / pulse A | Peak winding heat | Hottest modeled switch | Peak speed ceiling | Reflected rotor inertia relative to 8:1 |
|---|---:|---:|---:|---:|---:|
| 8:1 | 30 / 60 | 211 W | 127.68 °C, reduced to 48.98 A | 17.43 rad/s | 1.00 |
| 8.5:1 | 28.24 / 56.47 | 187 W | 124.34 °C | 18.08 rad/s | 1.13 |
| 9:1 | 26.67 / 53.33 | 166 W | 116.99 °C | 18.62 rad/s | 1.27 |
| 10.5:1 | 22.86 / 45.71 | 122 W | 100.78 °C | 19.64 rad/s | 1.72 |
| 12:1 | 20 / 40 | 94 W | 90.04 °C | 17.59 rad/s | 2.25 |

**Why does extra reduction sometimes increase speed?** The motor needs fewer amperes for the same joint torque, cutting heat in the wires and windings with current squared. That frees transfer power for motion. Eventually the motor must turn so fast that it runs out of voltage. The fastest nominal point in this grid at 40 °C on nine cells used 9:1 at 17.25 kHz and reached a calculated 21.80 rad/s. It missed the 24 rad/s challenge.

The inertia column describes just the spinning rotor. A 10.75:1 ratio increases its contribution by 81%. If the rotor was 10% of the original joint inertia, the whole system becomes about 8% harder to accelerate. Unknown backlash, gear capacity, drag, windage, winding temperatures and rotor speed limits can eliminate the apparent gain.

## Five electrical and mechanical cases narrow the choice

The [grid](../../reve/lab/reduction.py) covers 21,375 settings. It uses 8, 9 or 10 cells, 25, 40 or 50 °C air, 25 ratios spaced by 0.25, 19 switching rates between 15 and 30 kHz and five conditions. Base torque constant is 0.08 N·m per ampere of peak phase current, resistance 39 mΩ, inductance 16 µH, seven pole pairs and gear efficiency 90%.

- Lower efficiency uses 80%.
- A weaker motor uses 10% less torque per ampere and 30% higher resistance.
- A higher voltage demand combines 10% higher flux, 30% higher resistance and 15% higher inductance.
- The combined stress uses the weaker motor and 80% efficiency.

These conditions test sensitivity. They do not form a statistical distribution. The table requires the **same setting** to clear all five. Speed includes power at the motor and leads. In the last column we also require room for internal losses at the first ratio's lowest qualifying frequency.

| Supply | First ratio at 25 °C | At 40 °C | At 50 °C | At 40 °C including internal loss |
|---|---:|---:|---:|---:|
| 8 cells | 9.50 | 10.50 | 11.25 | 15.03 rad/s at 15 kHz |
| 9 cells | 9.75 | 10.75 | 11.75 | 14.58 rad/s at 15 kHz |
| 10 cells | 10.75 | 11.75 | 12.75 | **11.89 rad/s at 17.5 kHz**, misses 12 |

The ten-cell example shows why internal loss assumptions matter. The fastest ten-cell compromise under the original rule at 40 °C, 13.25:1 and 20 kHz, still allows 15.37 rad/s including internal losses. Do not infer the best battery voltage from the peak voltage alone. The x1's programmed power table changes with both voltage and switching rate.

## Lifting and accelerating at the same time costs more

The [lift calculation](../../reve/lab/lift.py) holds 17.28 N·m against gravity and demands 100 rad/s² until 12 rad/s, reaching it after 120 ms. The total starting inertia at 8:1 is 0.2 kg·m². We varied how much of that came from the rotor and kept the remaining load fixed when changing ratio. The external load and gravity pay the gearbox loss. Accelerating the rotor itself bypasses it. Independently integrating kinetic and gravitational energy gives the same motor work within 10⁻¹⁰ J on this ideal ramp.

The following minimum ratios meet the loaded speed, 60 A current budget and separate warm 200 ms stationary screen. They include internal losses at nine cells in 40 °C air. We sampled 15, 16, 17, 18 and 20 kHz with no field weakening.

| Original rotor share | Nominal first gear | Combined stress first gear | Stressed phase amplitude | Stressed speed ceiling |
|---|---:|---:|---:|---:|
| 0% | 8.75 | 11 at 15 kHz | 58.84 A | 12.90 rad/s |
| 10% | 8.75 | 11.25 at 15 kHz | 59.33 A | 12.41 rad/s |
| 30% | 8.75 | 12.50 at 16 kHz | 59.72 A | 12.13 rad/s |

A 10% starting share at 12:1 under combined stress needs 25 A to hold and 56.25 A to accelerate. At 15 kHz the separate stationary test ends 240 ms at 116.83 °C. Extending the same request to two seconds causes current reduction at 797 ms. A 13:1 trial sees no command reduction but reaches 126.90 °C, above the 125 °C screen. Of the twelve stressed long cases sampled, only 14:1 at 15 kHz clears all three screens. **Do not treat a full command as proof of acceptable heat.** A two-second acceleration was never assumed. See [all 798 lift and stationary cases](../../reve/evidence/lift.csv).

## Two near-threshold results reverse on refinement

All [28 comparable C decisions](../../revc/evidence/buyer-pulse.csv) reproduced. Maximum changes were 1 ms in reduction onset, 0.036 A at the end and 0.011 °C in standing temperature. The starting grid uses 180 fixed electrical orientations, 1 ms steps, a 10,000 A/s request rise and C's coupled local temperature model. We reran [1,168 points](../../reve/evidence/reduction-refine.csv) with 720 angles and 0.25 ms steps. Two screens moved from about 125.002 °C to 124.988 °C. A third calculation at 1,440 angles and 0.125 ms gives 124.986 °C in both cases. That numerical change is much smaller than the unknown physical error. Treat either setting as marginal. [Grid receipt](../../reve/evidence/reduction.json) and [lift receipt](../../reve/evidence/lift.json).

**Reversal test.** Retain the commercial comparator if a known motor at the selected speed, real gearbox, cooling, wiring and actual load can repeat the required work. Verify power limits, independent inhibition, brake handling, support and direction-dependent transmission loss. These calculations execute a thermal model derived from [the pinned mjbots project](../../revc/reference/mjbots/README.md). They do not execute vendor control firmware or establish a continuous rating. The thermal screen uses a virtual sensor and a modeled junction that real hardware cannot measure directly.
