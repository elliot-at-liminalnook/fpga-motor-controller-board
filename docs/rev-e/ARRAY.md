# Every half of the robot can agree on the wrong time

**Two million simulated robot periods met the 5 µs target with honest clock bounds.** A slowly wrong time source defeated every timer without losing a command. Keep an independent [date check](DATES.md) ahead of scheduling and keep a hardware stop independent of robot time.

[Target](REGION-TEST.md) · [Spread in picoseconds](../../reve/evidence/array-spread.csv) · [Per-axis counts and limits](../../reve/evidence/array-units.csv) · [Clock and receiver code](../../reve/lab/array_run.cpp)

## A real command receiver can share the same epoch with a local reflex

One million periods per population at 1 kHz represent 1,000 seconds each. Every group of four mixes two independent [C motion receivers](../../revc/network/route.hpp) with two [local behavior permissions](STANDING.md). A 48-byte version 2 motion target names a point 2 ms ahead. After the two-period fill, verify every linear torque interpolation at 50 µs spacing against independent integer arithmetic. A version 3 permission names the next millisecond with a 2 ms lease. Check each 500 µs step. It permits an installed behavior, without carrying any force from the host.

| Worst simultaneous spread, µs | 24 axes | 48 axes |
|---|---:|---:|
| Named epoch | 2.647 | 2.590 |
| Beginning of sampling window | 2.726 | 2.659 |
| Last current measurement | 2.727 | 2.661 |
| First driven period after boundary | 3.051 | 2.984 |
| Midpoint behavior update | 2.493 | 2.462 |
| All 20 computation boundaries, conservative span | 2.667 | 2.630 |
| All 20 first outputs, conservative span | 3.071 | 3.033 |

The [test](../../reve/lab/array_test.py) executed 792 million scheduled decisions after fill. Across the normal two populations the simulated 32-bit 480 MHz timers wrapped 8,064 times. Retain the last queued messages without scoring future periods. Do not treat decisions as distinct network packets. A command passes through version, session, epoch, cyclic redundancy check (CRC), mode, profile and time validation. The independent CRC comparison and Python [sample checks](../../reve/evidence/array-messages.csv.gz) cover five periods per axis per trial, including startup. The final generated renewal stays pending. Tests of expiry, corruption and stop are separate in [Standing](STANDING.md) and [C commands](../rev-c/COMMANDS.md).

Use the latest rounded-up [two-switch Ethernet appointment](REGIONS.md) on each motor in the million-period run. Hold transfer duration at the reserved value. Every four motors share a static shift up to ±750 ns and a changing shift up to ±300 ns. Add per-device error up to ±150 ns. Independent rates vary within ±100 parts per million and can change every half second. Add ±2 capture ticks, ±40 ns acquisition offset and 0–400 ns of output delay after the first 16.67 µs carrier. The [timer implementation](TEMPO.md) reacts to an observed marker 100 µs early, altering future intervals only. The last two rows compare extreme offsets even if those occur at different positions within the same millisecond. Separate 20,000-period runs at each population with EtherCAT delayed-log appointments, opposite endpoint errors of ±1,200 ns and sign changes every 12 ms stayed within 3.068 µs.

These are simulated release times. Packet creation, application and clock code executed. The trials assume the timing service, valid configuration and power, reserved processor time, successful transfers and a peripheral that obeys the timer table. The motor current loop and electrical outputs did **not** run 792 million times. A real pin, interrupt, protection decision, actuator and contact can add different delays. Log pressure is covered by budgeting identical motion appointments, with neither a full network stack nor random loss in this timing trial.

## Send evidence of what happened before this command

The [state encoder](../../reve/controller/stamp.h) and [host decoder](../../reve/controller/status.py) share a 48-byte little-endian snapshot. The host supplies the expected axis, installed profile, session and epoch independently. Reject broken or inconsistent fields. A CRC supplies error detection only. State precedes the new command. A recent state may therefore name an older applied target.

| Bytes | Meaning |
|---|---|
| 0–3 | 0x32, axis, status flags and installed profile |
| 4–15 | 64-bit session and 32-bit epoch |
| 16–23 | Estimated acquisition instant of last current sample, ns |
| 24–31 | Signed torque-producing current, mA, then unsigned bus mV and rotor code in 16,384 counts per turn |
| 32–39 | Optional signed output torque in µNm, normal force or shear force in µN, then applied sequence |
| 40–47 | Optional channel age in µs, time uncertainty in ns, CRC-32 |

Flag bits 0–1 identify absent, output, normal or shear. The next four bits mean active, cut, hold and reduced braking. Missing measurement uses value zero and age 65,535. Report device health and additional channels separately. An estimated current cannot fill an absent contact measurement. Here current, rotor, bus, optional channels and their ages are **test patterns**. The time field comes from the local capture. In the two main runs its absolute error stayed below 1.255 µs against an asserted 1.3 µs bound.

## An erroneous but plausible marker escaped

A fourth test let opposite markers drift by 100 ns per millisecond until each reached 15 µs of error. The timing status still claimed validity. The 48-axis trial accepted every renewal, yet 46,488 of 48,096 snapshots exceeded their stated time error. Epoch spacing exceeded 5 µs for 957 of 1,000 periods. The widest output span reached 30.666 µs. Accurate packet arrival alone says little about synchronization.

Run `python3 -Bm reve.lab.array_test --quick` for a short unrecorded exercise. Use `python3 -Bm reve.lab.array_test` under the project queue for exact verification.
