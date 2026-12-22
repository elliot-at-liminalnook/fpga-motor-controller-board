# Trade speed for a lower independent trip point, then check impact

**Keep 12:1 and 28.33 N·m as an M8325s research profile through 18 rad/s.** The more sensitive cutoff survived the modeled disturbance that defeated the [previous proposal](SECONDS.md). A higher reduction can convert a push into braking. A collapsed supply can defeat the current bound even after a correct cutoff. Leave hardware and motion on hold.

## The gearbox gives the independent detector room to operate

A gear multiplies the motor's turning effort. The same motion also spins the motor faster. First ask whether the drive can supply the task under a cautious trip setting. Then ask what happens when the motor generates more voltage than the drive can oppose.

At an assumed 90% conversion, 49.9 A × 0.083 N·m/A × 8 × 0.90 gives 29.82 N·m. A 12:1 reduction needs 33.27 A for that same proxy. We use this convention for both directions to compare commanded effort. It omits gearbox losses during backdrive, breakaway, inertia and backlash. No selected gearbox has been qualified.

The [selection](../../reve/evidence/leverage-select.csv) ran 512 cases across eight ratios, two target torques, four motors, two inductances and four signed speeds. It varied the resistors that set a separate hardware cutoff. The earliest possible trip must exceed normal phase peaks. The latest possible action must keep current within 72 A. That second check includes a 200 mV error of the unfavorable sign, 150 ns of sensing, 55 ns for comparison and 246 ns to withdraw drive.

| Push goal | First-stage result | [16 other motors](../../reve/evidence/leverage-fresh.csv) |
|---|---|---|
| 29.82 N·m | 12:1 was the lowest ratio to pass all 32 | 128/128 met the combined test, only 0.112 A below the early threshold |
| 34.56 N·m | No passing ratio. Keep 15:1 as a failed example | 107/128 tracked. Zero passed both bounds. Four reversed |

This is a 42 V single short branch, four ZU capacitors at minimum capacitance, M8325s at 55% or 100% inductance, 60 kHz switching, hot conducting path and the 11 Ω LMG1205 pulse areas. Each run includes holding, a push and braking. The central 15 ms must put mean torque and mean torque-producing current within 10% of target. Switching heat is accounted separately. [Selection rules](LEVER-TEST.md) and [all trials](../../reve/evidence/leverage-cases.csv.gz) preserve refusals.

## Refuse motion before the motor outruns its supply

The [four reversals](../../reve/evidence/confinement-signals.csv.gz) occurred at +24 rad/s with 15:1, two motors and both inductances. Every one of the 300 decisions in each scoring window ran out of voltage. On motor 12726 at reduced inductance the applied voltage along the torque axis averaged 21.27 V against 21.49 V from the turning motor. The command called for +30.84 A. The model delivered −9.07 A. The drive returned code zero.

The calibrated speed check with a 40.4 V floor refused **all 64** high-speed cases at 15:1, including 43 that otherwise succeeded. A no-load sinusoidal check let through seven tracking failures there. Neither allowed a reversal on this set. The lower floor also refused 36 successful cases out of 64 at 12:1, 29.82 N·m. Use these refusals to motivate better voltage information and tighter identification. Do not rely on software to restrain external overspeed.

On [twelve more motors](../../reve/evidence/confinement-summary.csv), keep the same physical 10.2 and 3.09 kΩ divider and bound the fault calculation at 384 rad/s on the motor. Each cell shows passing replays out of 48 **before** the speed check, then combined passes including it. Sign and inductance vary within motor.

| Ratio and goal | 12 rad/s | 18 rad/s | 24 rad/s |
|---|---:|---:|---:|
| 12 · 29.82 N·m | 48 → 48 | 48 → 48 | 47 → 12 |
| 12 · 28.33 N·m | 48 → 48 | 48 → 48 | 48 → 12 |
| 13 · 29.82 N·m | 48 → 48 | 48 → 48 | 48 → 0 |
| 14 · 34.56 N·m | 48 → 48 | 47 → 47 | 42 → 0 |

One higher 12:1 request reached 42.80 A against a possible 42.07 A trip. Reducing it by 5% brought the worst high-speed peak down to 40.91 A on the low-inductance motors. These are [replays including refused motions](LINE-TEST.md). The limit is a candidate operating region, with uncertainties in the source and encoder still open.

## The lower threshold addresses one electrical failure

With a 55 V ceiling, the maximum assumed rate of current rise is ((55 + 0.0996 × 384) × 2/3 + 0.070 × 72) / 5.445 = 12.34 A/µs. The fixed divider can trip at 42.074 A in normal service or allow 71.651 A at the end of 451 ns under an opposite signed error. That leaves about 28 ns. [Sensor noise assumptions](CREST.md) and simultaneous withdrawal are unverified.

The [fault test](EARLIER-TEST.md) used 12 devices, two push settings, both directions at 24 rad/s, two source voltages and six stuck bridge states. The replay deliberately exceeds the chosen operating speed. It tests commanded switching stuck in one state until a separate veto acts. A welded switch is outside that model.

| [576 corresponding injections](../../reve/evidence/earlier-summary.csv), each with 246 ns withdrawal | Over 72 A, previous divider | Over 72 A, earlier divider |
|---|---:|---:|
| 25 mV background | 0 | 0 |
| 200 mV for 1 µs at first threshold crossing | 440 | 0 |
| 200 mV sustained unfavorable error | 576 | 0 |
| Same sustained error plus sensor delay of 500 ns total | Unrun | 120 |
| Same error plus doubled noise | Unrun | 6 |
| Same error with 25% inductance during fault | Unrun | 205 |

At 196 ns withdrawal the old late-pulse count is 432 and the new one stays zero. The sustained case with 246 ns withdrawal reached 70.42 A. Two continuous solutions agreed within 0.001 A at the same times. Blindly snapping the crossing to a 10 ns grid changes some of the adverse results. Keep the root-solved verdicts.

With the motor still moving, the isolated 480 µF link after cutoff reached 56.42 V rounded up. A fourfold step refinement changed voltage by at most 11 mV. At 2 ms current had vanished in all 576. Replacing that initial voltage with 8 V and then isolating **put 306/576 over 72 A**, up to 95.29 A. The step is an imposed loss-of-supply challenge, without an energy model for the voltage collapse. The motor can drive current through the bridge even with the gates off.

**Next decide whether the loaded motor and interference timing actually fit the bound.** The [gear and impact test](FLIGHT.md), [normal branch limits](REPLACEMENT.md), [interruption failure](SHOCK.md) and [independent support](AFTER.md) are separate decisions. The three experiment receipts are [selection](../../reve/evidence/leverage.json), [speed](../../reve/evidence/confinement.json) and [faults](../../reve/evidence/earlier.json).
