# moteus adapter: the vendor's real control code on our test bench

**Finding.** The stock moteus firmware already does most of what Revision E lists as reasons to
exist, but **n1 and x1 cannot resolve 5 mA steps of current at the noise their maker measured**. In
simulation n1 passed 1 of 24 trials and x1 passed 0 of 6. Steps of 20 mA mostly pass (6 of 6 on n1, 5 of 6
on x1) and 50 mA steps always did. The c1 board, whose sensor is four times finer, passed 21 of 24 trials at
5 mA across four noise levels. Nobody has published c1's real noise, so that result is a guess.

Passing a step test is not the same as being accurate. At 0.5 A the current is also off by a fixed 23 mA
RMS on n1, 31 mA on x1 and about 6 mA on c1.

Four safety gaps matter more to a robot builder:

- **Only position and stay-within modes have a command timeout.** Current, voltage, PWM, zero-velocity
  and brake modes run their last command for ever.
- **The two limits that catch a bad encoder do nothing in current mode**, and are off by default.
- **The default timeout lets the motor coast** after the vendor's documented torque-only command.
- **The firmware never starts a watchdog**, the timer that resets a hung processor. After a silent hang
  the last switching pattern repeats with no time limit. An outside circuit may be able to stop it through
  the reset line, which nobody has tested ([cut-off study](../../../../docs/independent-commercial/VETO.md)).

Nothing here was measured on hardware. Labels used below:
**[V]** vendor code executed against our simulated motor and electronics;
**[S]** stated in vendor source or documents; **[E]** our estimate.

## Build and run

From `independent/commercial`:

```
adapters/moteus/build_vendor_tests.sh unit     # vendor's own tests, 195 of 195 cases passed
adapters/moteus/build_vendor_tests.sh slow     # vendor's own tests, 62 of 62 cases passed
adapters/moteus/build.sh                       # libmoteus.so (c1), libmoteus_n1.so, libmoteus_x1.so
bin/light python3 -m unittest tests.test_moteus            # 24 tests
bin/light python3 adapters/moteus/characterise.py bandwidth   # or any name in that file's header
bin/light python3 adapters/moteus/recheck.py noise            # rows marked (r) below, kept in recheck.json
```

Vendor tests not run: `serialization_equivalence`, `dummy_host`, `hall_regression`,
`encoder_bw_regression`. Passing the vendor's tests shows the control code compiles and behaves here
as its authors expect. It says nothing about our shims, which those tests do not use.

Source: moteus `dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5`, mjlib
`b6f70e6042a3e6a06fe13fbc4b0cee880b1a47f8`, both Apache-2.0 and unmodified. moteus itself pins an
older mjlib (`9c3837b...`). The two differ only in files that are not compiled here.

## Board constants [S]

Paths are under `vendor/moteus/`. "Code" means one step of the current converter.

| | c1 | n1 | x1 | Source |
|---|---|---|---|---|
| PWM and control rate, default | 30 kHz | 20 kHz | 15 kHz | `fw/bldc_servo_structs.h:505-511` |
| Shunt | 2 mohm | 0.5 mohm | 0.5 mohm | `fw/bldc_servo_structs.h:513-515` |
| One code at gain 20 (3.3 V / 4096 / shunt / 20) | 20.1 mA | 80.6 mA | 80.6 mA | `fw/bldc_servo.cc:326`, hand calculation |
| Largest duty at gain 20 | 0.91 | 0.94 | 0.955 | `fw/bldc_servo_control.h:171-172`, hand calculation |
| Overvoltage trip | 54 V | 56 V | 56 V | `fw/bldc_servo_structs.h:518-525` |
| Carrier half-periods from sample to new duty | 2 | 1 | 1 | derived, see below |

Common to all three: amplifier gain 20, selectable 5/10/20/40 (`fw/drv8323.h:328`); 12-bit
converter; three low-side shunts; 50 ns dead time inserted by the gate driver
(`fw/drv8323.h:295`, choices 50/100/200/400 at `fw/drv8323.cc:339`); PWM 15 to 60 kHz with control at
half rate above 30 kHz (`fw/bldc_servo_control.h:154-162`). Blanking is the time the low-side switch
must be on before the shunt is read. It is the larger of 0.6 us (`fw/bldc_servo_control.h:121`)
and the amplifier settling time, 1.5 us at gain 20 (`fw/drv8323.h:58`).

**Dead-time compensation: none.** Dead time is the short gap when both switches of a leg are off.
This firmware does not correct for it. A voltage-compensation table survives only in `moteus_tool`
code that migrates old configurations.

**Sample-to-duty delay is derived, not documented.** It uses the vendor's emulator cycle count for
position mode (`fw/emulator/tests/modes_test.rs:198`): 3316 cycles exceeds the c1 half-period of 2833.
**Raw current mode is shorter.** The vendor's emulator gives 2795 to 2813 cycles at this commit, so on c1
the new duty makes the half-period: set `latch_halves_current_mode` to 1. Release 1.2.1 takes 2993 to 3021 and
misses it. The slack is under 1 us, so added code could lose it again. The default stays at 2 for every mode,
which is right for the torque command and for release 1.2.1 and slightly pessimistic for current mode here.

## Settings mapping

`init()` applies what `lib/python/moteus/moteus_tool.py` would write after calibration, through the
firmware's own `conf set` command.

| Bench value | moteus setting |
|---|---|
| pole pairs, wiring order, encoder offset | `motor.poles`, `motor.phase_invert`, `motor.offset` (tool lines 2036-2048) |
| resistance, inductance | motor values (2157, 2271-2272) |
| magnet flux | `motor.Kv` = 60 / (sqrt(3) x volts per electrical Hz) (2676) |
| current bandwidth | `servo.pid_dq_hz`, capped at control rate / 30 (2459-2500) |
| encoder filter | min(control rate / 10, max(10, torque bandwidth)) (2389-2457) |

Not applied: the tool's voltage-mode heuristic for high-resistance motors (1663-1667), and any
encoder-error table. `adc_offset_code` is ignored because the firmware measures its own offset at every
enable. The bench gives us true motor values plus small errors; we did not run the tool's
calibration routine itself.

Options for `set_option`: `pwm_hz`, `csa_gain`, `latch_halves`, `encoder_fail`, `clear_settings`,
`latch_halves_current_mode`, `driver_fault`, `zero_position_rad`, `output_encoder_cpr`, `board` (1 n1,
2 c1, 3 x1; the three libraries differ only in its default), and any vendor setting by
its own dotted name, for example `servo.pid_dq_hz`.

## Results

Motor `mj5208` from `bench/motors.json` unless stated. Currents are peak-phase amperes.

### Current-loop bandwidth [V]

"Crossover" is where loop gain falls to one, which is what the setting controls. "-3 dB" is where the
delivered current falls to 71% of the request. It is higher because the firmware also feeds the
requested current forward through the motor resistance. Every row is a **1 A swing on top of a steady
3 A**. Raw current mode was used, with the longer delay described above.

| Board, setting | Crossover | -3 dB | Phase margin |
|---|---|---|---|
| c1, 100 Hz (firmware default) | 102 Hz | 475 Hz | 89 deg |
| c1, 200 Hz (calibration default) | 199 Hz | 652 Hz | 87 deg |
| c1, 1000 Hz (tool's ceiling) | 1028 Hz | 2115 Hz | 72 deg |
| c1, 2000 Hz (set by hand, beyond the tool) | 2076 Hz | 3601 Hz | 53 deg |
| n1, 667 Hz (tool's ceiling) | 684 Hz | 1531 Hz | 79 deg |
| n1, 1500 Hz (set by hand) | 1525 Hz | 2772 Hz | 63 deg |
| x1, 500 Hz (tool's ceiling) | 520 Hz | 1292 Hz | 79 deg |

**The 1000, 1500 and 2000 Hz rows are held down by a setting.** The firmware changes its requested current by
at most 10,000 A/s (`servo.max_current_desired_rate`, `fw/bldc_servo_structs.h:597`; 0 removes the limit).
By hand, a swing of A amperes reaches that at 10,000 / (2 pi A) hertz: 1592 Hz for 1 A, 318 Hz for 5 A.

| Case (r) | -3 dB | Phase margin |
|---|---|---|
| c1, 1000 Hz, 1 A swing, limit on / off | 2135 / 2391 Hz | 72 deg |
| c1, 1000 Hz, 0.3 A swing, limit on / off | 2391 / 2392 Hz | 72 deg |
| **n1, 667 Hz, 5 A swing on 6 A, limit on / off** | **641 / 1530 Hz** | 79 deg |
| c1, 1000 Hz, 1 A swing, shorter current-mode delay | 1890 Hz | 78 deg |
| c1, 200 Hz, 1 A swing on 3 A | 643 Hz | 88 deg |
| **c1, 200 Hz, 2 A / 0.3 A swing around zero** | **451 / 207 Hz** | |

So a large torque change is slower than the first table suggests until the limit is raised, and small
swings around zero current are slower because of dead time. The last two rows use 0.6 code of noise and an
estimated transistor capacitance. Reading a crossing between test tones adds up to about 2%, which is why
2115 and 2135 Hz differ. A formula written separately, without the limit, gives 660, 2445 and 5637 Hz for c1 at
200, 1000 and 2000 Hz (`replication/loop/`); the small-swing value is within 3% of it at 1000 Hz.

### Low-current accuracy [V], with estimated electronics [E]

Twenty-four simulated units per cell, "development" stream, 0.5 A, shaft held, tool's ceiling bandwidth (r).
**Fixed error** is the steady offset. **Wander** is 10 to 100 Hz RMS noise in true current.

| Board | Noise per phase | Where the noise figure comes from | Fixed error, RMS / worst | Wander |
|---|---|---|---|---|
| **n1** | **2.1 codes** | vendor's plot of one n1, usual level | 23 / 51 mA | **14 mA** |
| **n1** | **2.9 codes** | same plot, at zero motor current | 23 / 52 mA | **20 mA** |
| **x1** | **4.5 codes** | vendor's 0.36 A figure from an x1 rig | 31 / 61 mA | **35 mA** |
| c1 | 2.1 codes | *n1's level assumed; c1 is unmeasured* | 6.0 / 15 mA | 2.7 mA |
| c1 | 4.5 codes | *x1's level assumed; c1 is unmeasured* | 6.8 / 16 mA | 5.9 mA |

The project's limit for wander is 10 mA on the heavy joint and 1 mA on the small motor. On these figures
n1 and x1 miss both, and c1 misses the second.

- **n1 noise** is a *published measurement* that we read off a plot
  ([source and method](../../../../docs/independent-commercial/EVIDENCE-DRIVES.md)). Its three channels run from 1.8 to
  4.7 codes; 2.1 and 2.9 are the equal-phase values with the same effect.
- **x1 noise** is stated by the vendor without raw data (`fw/test/simulation_fixture.h:194-201`). The rig is named
  as an x1 in `fw/test/simulation_test.cc:1312-1313`.
- We assume equal noise at every frequency. The n1 plot shows distinct tones, so real wander could be lower
  or higher. **Raw converter codes at zero current from a c1 and an n1 would settle most of this table.**
- The earlier version of this page led with 0.6 code, the bench's guess at a good design. It gives 18, 19 and
  5.0 mA RMS and 4.3, 5.2 and 0.9 mA of wander on n1, x1 and c1. No moteus is known to be that quiet.

Hand check of wander on n1: 2.06 x 80.6 mA x sqrt(2/3) x sqrt(90 Hz / 10 kHz) = 12.9 mA, against 13.7.

**Rounding in firmware causes most of the fixed error on n1 and c1, and about half on x1.** The offset is averaged over 256 samples and then stored as a
whole number, always rounding down (`fw/bldc_servo.cc:1097`). That leaves up to one code of error per phase, renewed at
every enable. By hand it is worth 19 mA RMS on n1. Keeping the fraction would leave 8.5 mA from the averaged noise
at 2.1 codes, or 18 mA at 4.5 codes (*estimate*, not run). Averaging at standstill cannot remove it.

### 5 and 50 mA steps [V], with estimated electronics [E]

Thirty random pairs, starting at 0 and at 2 A. A trial passes if the mean change is within 20% and at least
29 of 30 have the right sign.

| Board | Noise | 5 mA | 20 mA | 50 mA |
|---|---|---|---|---|
| **n1** | **2.1 codes, measured** | **1 of 12** | not run | not run |
| **n1** | **2.9 codes, measured, at zero current** | **0 of 12** | 6 of 6 | not run |
| **x1** | **4.5 codes, vendor's figure** | **0 of 6** | 5 of 6 | 6 of 6 |
| n1 | 4.5 codes, harsher than measured | 0 of 6 | not run | 6 of 6 |
| c1 | 2.1 codes, assumed (r) | 5 of 6 | not run | not run |
| c1 | 2.9 codes, assumed (r) | 5 of 6 | not run | not run |
| c1 | 4.5 codes, assumed | 6 of 6 | not run | 6 of 6 |
| n1, x1, c1 | 0.6 code, too quiet | 6, 6 and 5 of 6 | not run | 6 of 6 each |

Six units in the measured n1 rows, three elsewhere, except that the 20 mA cells are six units from zero current.
The measured-noise rows are in `external/drives/replay.json`. On n1 the 5 mA steps are there on average but noise
hides many single ones; averaging each reading for longer would help, at the cost of speed. We did not test that.

The three c1 failures are all the same unit, starting from zero current, which moved 3.2 to 3.7 mA instead of 5.
These are changes in *current*. The step result is limited by shunt size and noise. Torque at the shaft also
contains cogging and friction, which are usually far larger and are not in this table.

### Dead time [V], effective length estimated [E]

The register setting is 50 ns. The real gap may be longer. The vendor's fitted loss constant is diode drop
times dead time per edge (`fw/fet_thermal_model.h:180-183`; values `fw/moteus_hw.cc:494,567,653`).
Dividing by an **assumed** 0.8 V drop implies 231 ns on c1, 118 ns on n1 and 875 ns on x1. Other losses
may be folded into that fit, so treat these as a pessimistic guess.

Current ripple at 0.5 A and 5 rad/s, perfect sensors, 200 Hz bandwidth:

| Board | No dead time | 50 ns | Implied |
|---|---|---|---|
| c1 | 17 mA | 20 mA | 49 mA |
| n1 | 17 mA | 20 mA | 21 mA |
| x1 | 15 mA | 14 mA | 81 mA |

The floor near 15 mA is the converter's step size with no noise to smooth it.

5 mA steps with the implied dead time, three units. These used 0.6 code of noise, to isolate dead time. At
measured noise n1 and x1 already fail with 50 ns, so only the c1 row bears on a choice of board:

| Board | From zero current | From 2 A |
|---|---|---|
| c1 | **1 of 3** | 3 of 3 |
| n1 | **2 of 3** | 3 of 3 |
| x1 | **2 of 3** | 3 of 3 |

Failing units moved 2.6 to 3.6 mA instead of 5. Mean error at 0.5 A did not change. Near zero current,
dead time produces a flat spot that the firmware does not correct. The bench tables above use 50 ns.

### Impedance (virtual spring and damper) [V]

Requested stiffness 1, 5 and 20 Nm/rad on a free motor. Measured stiffness was within 1.1% on all three
boards. Damping, asked 0.30:

| Stiffness | Natural frequency | c1 | n1 | x1 |
|---|---|---|---|---|
| 5 Nm/rad | 48 Hz | 0.32 | 0.32 | 0.30 |
| 20 Nm/rad, tool's default filter | 95 Hz | 0.30 | 0.22 | **0.15** |
| 20 Nm/rad, widest filter | 95 Hz | 0.33 | 0.35 | 0.34 |

The default speed filter costs x1 half its damping at 95 Hz. It is a setting, not a hardware limit.

### Encoder filter [V]

The reported speed is 3 dB down at about **a quarter** of the filter setting: 25.9, 51.7, 103, 254 and
731 Hz for settings of 100, 200, 400, 1000 and 3000 Hz. The hand value is 0.26 x setting, within 7%.

### Faults [V]

c1, free shaft with added inertia, turning at 40 rad/s, 20 ms timeout. Codes are the vendor's.

| Event | What the firmware does |
|---|---|
| Commands stop, mode 12 (default), after a velocity command | brakes to zero speed |
| Commands stop, mode 0 | bridge off, coasts |
| Commands stop, mode 10 | slows on its trajectory limit, then holds |
| Commands stop, mode 15 | shorts the windings, stops |
| **Commands stop in current mode** (by source, also voltage, PWM, zero-velocity and brake) | **nothing: keeps 2 A, reached 240 rad/s** |
| **Commands stop after a torque command, mode 12** | **no braking: coasts at 108 rad/s** |
| Encoder frames flagged missing | code 43 after 200 ms, 19 A peak on the way. The last duty then stays on the bridge for 192 more steps, 6.4 ms on c1 |
| **Encoder value frozen, or onboard line dead** | **no fault; 20 A peaks, shaft oscillates or reverses** |
| Frozen, with `servo.fault_velocity_error` = 3, position-type modes only | code 50 in 0.6 ms, bridge off at 7.1 ms, 5.8 A peak |
| **Frozen or slipped in current mode, both encoder limits set** (r) | **no fault** |
| **Frozen at rest, both limits set, then a 0.05 Nm push** (r) | **no fault; 13, 11 and 10 turns in 1 s on c1, n1 and x1** |
| **Current channel stuck at zero** (r) | **no fault. True current reaches 3 times the request at the worst angle: 15 A for 5 A.** 1.5 times if the channel reads half |
| One phase open, light load | no fault noticed |
| Current channel stuck high | code 51 after 16 ms, **196 A simulated peak** |
| Supply refuses braking energy, 200 uF, stop at 5,000 rev/s2 | code 34 in 3.2 ms. Braking current continues for 192 steps after the trip and the simulated bus reached 83 V |
| Same, at the shipped 50 rev/s2 limit (r) | no trip, bus peaked at 51 V |
| **Processor hang, timers still running** (r) | **no watchdog: the last duty repeats with no time limit.** From 10 rev/s, 35 A peak, then a steady 26 A |
| Supply lost, 50 uF | code 40 after 100 ms |
| Gate driver fault pin, bus over 54 V, bus under 4 V | codes 33, 34, 40 on the next cycle |
| Current offset over 200 codes at enable | code 32, will not start |

Why the torque case coasts: the default timeout reuses the *last command's* damping scale
(`fw/bldc_servo_control.h:1274`), and the documented torque recipe sends zero
(`docs/guides/control-modes.md:168-206`). Setting `servo.timeout_mode` to 15 brakes instead. The timeout
is only checked in position and stay-within modes (`fw/bldc_servo_control.h:1805`). The two encoder limits sit inside the
position routine (`fw/bldc_servo_control.h:1365-1378`), which current mode never calls. The watchdog's register address appears
nowhere in the built image; the chip's factory watchdog setting is unverified. Neither the 196 A nor the 83 V
is a prediction for a real board: the gate driver's own overcurrent trip and any bus clamp are not modelled.

### Cogging table [V]

Cogging is the motor's magnetic detent torque. Building the table the vendor's way (slow turns both
directions, 1024 bins) cut simulated ripple from 7.27 to 1.06 mNm RMS in a position-family torque
command. **In current mode the table is not applied** and ripple stayed at 7.28. This is a best case: the
simulated cogging never changes with load, temperature or time.

### Features Revision E claims to need

| Feature | In stock moteus? | Checked here |
|---|---|---|
| Field weakening (more speed for more current) | yes, off by default | [V] 0.71 to 1.25 times base speed on motor `P`; 1.25 was the request, not the limit |
| Second encoder on the gearbox output | yes | [V] with 50 mrad backlash, output error fell from 25 to 7 mrad at the final instant, but the output **hunted by 34 to 38 mrad** with our gains |
| Acceleration and speed limits | yes | [V] 50.1 of 50 rev/s2, 5.06 of 5 rev/s |
| Command timeout with selectable action | yes, in position and stay-within modes only | [V] above |
| Data logging | telemetry over CAN; full-rate debug serial stream (`servo.emit_debug`) | [S] only; the serial and CAN hardware is not modelled |

**c1 power-up limit.** The firmware assumes hot transistors at boot. In the first 0.4 s after power-up a
15 A request on c1 gave about 8 A. The estimate reached room temperature within 30 s of idling. Short
bench runs above roughly 8 A must set `servo.fet_junction_hot_start` to 0 or they understate c1.

## What was substituted

1. STM32 registers are plain memory (`shim/mbed.h`). No DMA, low-power timer, CAN, serial or real interrupt timing.
2. The chip's sine/cosine unit is replaced by exact values rounded to 32 bits.
3. The auxiliary-port driver is replaced (`shim/fw/aux_port.h`). The encoder word enters where the real driver would store it.
4. Converter start-up (`EnableAdc`) is a stub. Raw codes are written to the result registers.
5. The gate driver is a small register model with a fault pin. Its overcurrent trip is absent.
6. The "control loop overran" check cannot trigger, so fault 37 never occurs.
7. Busy-wait loops advance 1 us per read. Flash starts blank. Hardware revision is 0.
8. Transistor temperature is turned back into a thermistor code by inverting the vendor's own table.
9. Floating point is x86, not Cortex-M4. 64-bit pointers are cut to 32 bits where the vendor stores them in registers.
10. A missing encoder frame means "no new sample". Option `encoder_fail=1` feeds all-ones instead, as a dead onboard line would. The onboard AS5047 and MA732 readers do not check their data (`fw/as5047.h:44`, `fw/ma732.h:62`).
11. If the bridge is switched off and on in one interrupt, it is treated as off.
12. The adapter clears the firmware's single-instance pointer between runs. The firmware never restarts without a reset.

## Not covered

- No hardware, no vendor calibration run, no real interrupt duration, no CAN timing.
- r4, r5 and other boards; hall, sine/cosine and index encoders; thermal and lifetime limits.
- c1 converter noise, and the spectrum of noise on any board.
- One motor for nearly every result. Three to six units per step cell is a small sample.
- Shaft torque accuracy. The bench reports it, but friction and cogging there are estimates.

## Log: confirmation stream opened by mistake

On 2026-12-21, between about 21:51 and 21:56 UTC, `characterise.py` picked its random stream with a bad
fallback and ran **confirmation** units 0 to 11 (current error) and 0 to 2 (steps) for all three boards on
`mj5208`. No setting was chosen from them. The script now names `development`, a test guards it, and every
number above was rerun. The two sets agree in substance: on confirmation c1 passed 6 of 6 quiet 5 mA
trials, not 5 of 6. The original output is in `build/moteus/confirmation-opened-by-mistake/`. Those units
should not count as unseen for this adapter.
