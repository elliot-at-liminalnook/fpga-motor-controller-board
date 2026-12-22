# VESC firmware on the shared bench

**The real VESC motor code runs here, unmodified, and is a capable controller once two defaults are changed. Whether it resolves 5 mA depends on a noise level nobody has measured on a VESC.** As shipped it ignores commands below 50 mA and closes its current loop at about 160 Hz under load; around zero current, dead time leaves far less. With the loop set to 1100 Hz, PWM at 30 kHz and the 50 mA cut-off removed, VESC 6 follows 5 mA increments on all three simulated units, even from zero, *if* noise is only 0.6 converter counts. The moteus n1 has the same 80.6 mA count, and its maker's plot shows 2.1 to 2.9. At that level VESC 6 passes 3 of 6 and then 0 of 6 trials.

Four limits stay after tuning, on these simulated motors:

1. **Current noise.** At n1's measured noise, 11 to 15 mA RMS between 10 and 100 Hz on the VESC 6 board, against project screens of 1 mA (small motor) and 10 mA (heavy joint). With the guessed 0.6 counts it is about 3.5 mA, and 1.0 to 1.9 mA on the finer VESC EDU board. This comes from the current-sensing range, not from the software.
2. **Current error at speed.** About 0.09 to 0.16 A low at 10 A and 192 rad/s on motor H. The screen allows 0.07 A.
3. **Undetected faults.** As shipped it does not notice a frozen encoder, a slipped encoder or an encoder line stuck low. A slip reversed the torque while the drive reported the current we asked for. One dead current channel tripled the real current.
4. **Detected faults.** Every fault the firmware detected turned all transistors off, so the motor coasts. After an overcurrent it then restarts by itself when commands continue.

The motor is **our simulation**. No hardware was measured. "Vendor code executed" below means the vendor's C code made the decision.

## Run it

From `independent/commercial`:

```sh
bin/light adapters/vesc/build.sh                                       # 9 s
bin/light python3 -m unittest tests.test_vesc tests.test_vesc_detect   # 30-60 s, 31 tests
bin/light python3 adapters/vesc/characterise.py                        # 50 s, writes results.json
bin/light python3 adapters/vesc/bench_screens.py "1100 Hz"             # 30-60 s per setup, writes bench.json
bin/heavy python3 adapters/vesc/recheck.py encoder                     # rows marked (r) below, writes recheck.json
bin/light adapters/vesc/vendor_tests.sh                                # vendor's own tests
```

In the shared bench use adapter names `libvesc` (VESC 6 MK6) and `libvesc_edu`. `options.f_zv` alone sets a non-default zero-vector rate, because the bench now reads the board after the options. If the motor is already turning, send the first current command at 50 ms or later, so the firmware has seen it turn.

## Which board

Values from the vendor headers in `hwconf/trampa/`.

| | VESC 6 MK6 | VESC EDU |
|---|---|---|
| Header | `vesc6/hw_60_core.h` | `vesc_edu/hw_edu_core.h` |
| Shunt, gain | 0.5 mΩ, 20 (`:207,213`) | 0.5 mΩ, 50 (`:158,161`) |
| One converter count | 80.6 mA | 32.2 mA |
| Current limit (firmware) | 120 A (`:435`) | 50 A (`:308`) |
| Bus range (firmware) | 6 to 57 V (`:439`) | 5.5 to 27 V (`:311`) |
| Dead time | 357 ns (360 asked, `mc_interface.h:149`) | 48 ns from the timer (`:276`); the driver chip's own dead time is **unknown** |

Both sense current in the phase wires with three shunts. **Whether either board can be bought today is unknown.** A search on 2026-12-21 found old listings and undated forum posts only. `market/market.json` lists sibling products; their electronics were not checked against these headers.

## What the firmware does

Paths are inside `vendor/bldc`.

| Topic | Fact |
|---|---|
| Sampling | At the centre of the zero vector, about 12 to 24 ns after the timer update (`motor/mcpwm_foc.c:337,648`). V0 is all-low, V7 all-high. |
| Loop rate | Default 15 kHz with 15 kHz PWM. Limit is 30 kHz, reached with 30 kHz PWM (V0) or 15 kHz PWM (V0+V7) (`comm/commands.c:1965-1979`). The vendor says one calculation takes about 25 µs (`conf_general.h:161`), so at 30 kHz PWM the new duty misses the 16.7 µs load point and acts after a full period. We did not measure run time. |
| Dead-time compensation | Only in the voltage estimate. It does not change switching (`mcpwm_foc.c:4701`). |
| Decoupling | Off by default; cross, back-EMF or both can be chosen (`mcconf_default.h:410`). |
| Angle source | Encoder until speed passes 3,675 electrical rpm, then flux observer until it falls below 3,325 (`mcconf_default.h:386`, `foc_math.c:587-604`). |
| Modes over CAN | Duty, current, brake, speed, position, handbrake (`comm/comm_can.c:1617-1843`). |
| Not found in the C source | A position + velocity + torque ("impedance" or MIT-style) command, a torque feed-forward input to position mode, or cogging compensation. A script in the board's LispBM language could add some of these; not examined. |
| Position loop | PID in degrees, one turn, shortest way, 1 kHz default, up to 10 kHz (`motor/foc_math.c:394`). |

## Current control

Gains use the vendor's rule: `kp = L/tc`, `ki = R/tc` (`conf_general.c:1521`). Its detection uses `tc` = 1000 µs, or 159 Hz.

| Setting | Time to 63% | Overshoot |
|---|---|---|
| Default, 159 Hz, 15 kHz loop | 946 µs | 0% |
| 1000 Hz, 15 kHz loop | 134 µs | 0% |
| 2000 Hz, 15 kHz loop | 79 µs | 37% |
| 2000 Hz, 30 kHz loop, 30 kHz PWM (r) | 81 µs | 17% |

The first three agree within 2% with the same control law written out by hand on a resistor and inductor. The last row *is* that hand model, with the delay the vendor's 25 µs implies. The small rig can only run the shorter delay, which gives 69 µs and 2%.

Shared bench, motor H, small swing (r):

| Setting | Swing | −3 dB point | Phase margin |
|---|---|---|---|
| Default | on 12 A | about 160 Hz | 88° |
| 1100 Hz, 15 kHz loop | on 12 A | 2.4 kHz | 63° |
| 1100 Hz, 30 kHz PWM | on 12 A | **2.0 kHz** | **70°** |
| **Default** | **around zero** | **never reaches 71%; at most 15 to 38% gets through at 60 Hz and above** | |
| **1100 Hz, 15 kHz loop** | **around zero** | **124 to 173 Hz** | |

**The figures on 12 A do not apply near zero current**, where dead time swallows most of a small voltage. The two values in the last rows are for 1 and 4 nF of charge stored at each switching node; both are guesses. The 30 kHz PWM row needs option `latch_halves` = 2. The adapter's default of 1 assumes the calculation fits in 16.7 µs and gives 1.5 kHz and 77°, which is better margin than the vendor's timing allows.

### Small currents

VESC 6 board, shared bench. "Tuned" is 1100 Hz, 30 kHz PWM, `cc_min_current` = 0. Tuned columns (r) use the longer delay.

| Three imperfect units | Default, 0.6 counts | Tuned, 0.6 counts | **Tuned, 2.1 counts** | **Tuned, 2.9 counts** |
|---|---|---|---|---|
| Motor P, ±5 mA around 0 A | 0 of 3 pass, bridge off | 3 of 3 | **2 of 3** | **0 of 3** |
| Motor P, ±5 mA around 0.5 A | 3 of 3 | 3 of 3 | **1 of 3** | **0 of 3** |
| Motor H, ±50 mA around 5 A | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| Motor H, ±50 mA around 0 A (gets 37 to 41 mA tuned) | 0 of 3 | 1 of 3 | 2 of 3 | 2 of 3 |

**Where the noise levels come from.** 0.6 counts is the bench's guess at a good design. 2.1 and 2.9 are what the maker of the moteus n1 measured on its own board, away from and at zero current ([source](../../../../docs/independent-commercial/EVIDENCE-DRIVES.md)). VESC 6 has the same shunt and gain, so we *assume* a similar level. We found no usable measurement for any VESC.

**Dead time delays small currents; it does not block them.** The loop's integrator must first climb over the lost voltage. By hand that is 0.59 s for 5 mA at default gain; the simulation gives 0.58 s. At 1000 Hz it takes 0.06 s against 0.09 s by hand; noise probably helps it over early, but we did not prove that. This is also why motor H falls short around zero: the test waits only 20 ms.

**A little noise helps, more hurts.** With a noiseless converter, 5 mA steps on the VESC 6 board come out anywhere from 0.3 to 71 mA, because one count is 80.6 mA. About 0.6 counts smooths that out. At 2 to 3 counts the steps are still there on average, but noise hides some of them.

### Error at speed

Dead time delays rising edges, so the current ripple shifts by half the dead time while the sample does not. The error is `dead time / 2 × back-EMF / L`. For motor H at 192 rad/s that is 0.114 A by hand and 0.116 A simulated, at either PWM rate. It matters for low inductance and high speed. Any controller sampling at the nominal centre without correction would share it.

## Position hold

Stiffness equals the requested gain when the loop is stable. On a bare rotor of 5×10⁻⁵ kg·m²:

| Position loop | Highest stable stiffness tried |
|---|---|
| 1 kHz (default) | 1 N·m/rad |
| 10 kHz | 20 N·m/rad |
| 10 kHz, 1000 Hz current loop | 50 N·m/rad |

A rotor six times heavier reached 5, 50 and 100. We tried six gain pairs, so these are not optimised limits. There was no gearbox, friction model or load inertia. The I term was off.

## Faults and lost commands

| Event | Vendor code did | Hand value |
|---|---|---|
| Overcurrent | All off within 33 µs of crossing; **restarts after about 0.52 s** while commands continue | 0.5 s setting |
| Bus 0.5 V over the 57 V limit | Off after 333 µs | 6 samples, 400 µs |
| Bus 3 V over | Off at the first sample | 1 sample |
| Encoder data fails its check (MT6835) | Off after **51.7 ms** | 51.3 ms |
| **MT6835 line stuck low** (r) | **No fault.** An all-zero reply passes its own check | |
| **Encoder slips half an electrical turn**, 1,000 or 2,500 electrical rpm (r) | **No fault. Torque reverses:** −5 A real, +5 A reported, up to 32 A on the way | −5 A |
| Same at 5,000 electrical rpm (r) | Carries on correctly, because the observer is in charge | +5 A |
| **Encoder freezes**, 1,000 or 2,500 electrical rpm (r) | **No fault** | |
| **One current channel reads zero** (r) | **True current up to 3 times the request.** 10 A asked: 30 A, no fault. 30 A asked: 90 A, off after 550 ms | 30, 90 A |
| One current channel reads half, 30 A asked (r) | 45 A, no fault | 45 A |
| Processor hang | *Not run.* By source, the watchdog resets 12 to 33 ms after its last feed and the last duty stays on until then (`timeout.c:51-80`) | |
| Gate-driver fault pin | Off at the next interrupt | |
| Host goes silent | Coast after the set time plus up to 10 ms (111 ms for 100). Default 1000 ms. Clears on the next command. | |
| Transistor at 82 °C | Limit falls to 10.56 of 20 A; no drive current above 88.75 °C | 10.59 A |

**An encoder failure is the serious one.** If the reply fails its check, the drive uses the last angle for 51 ms and then trips. The error is averaged over one second and trips at 5%. With the motor turned at 20 rad/s, torque swung from +0.27 to −0.29 N·m before the trip. **If the reply is well formed but wrong, the drive never trips as shipped.**

The vendor has an optional slip check (`l_additional_faults` bit 0, `encoder/encoder.c:817`; adapter option `additional_faults` = 1). In our runs it caught the slip at 2,500 electrical rpm after 502 ms. It missed the slip at 1,000 and never caught a frozen encoder. By source it needs more than 1,650 electrical rpm, and the encoder must still be in charge, so it stops at about 3,675.

A small braking current can be chosen for command timeout, but not for faults. None of this is a safety function.

## Commissioning with the vendor's own routines

Started from wrong values (R and L at 40%, flux at 60%):

| Quantity | True | Vendor detected |
|---|---|---|
| Resistance | 50 mΩ | 50.1 mΩ |
| Inductance | 20 µH | 19.9 µH alone, 21.6 µH in the full wizard |
| Flux linkage | 5.00 mWb | 5.00 mWb |
| Encoder offset | 0.96° | 0.95°; also right with a reversed encoder or swapped leads |
| Pole pairs | 7 | 7 |

The simulated motor has equal d and q inductance, no saturation and no cogging, so this is an easy case.

## The vendor's own tests

**4 pass, 0 fail, 2 only print.** `angles`, `virtual_motor` and `uavcan_vesc_frames` build and pass as supplied. `utils_math` cannot build as supplied: its Makefile names a file that has moved. With our build line and the vendor's compiler flag, 10 of 10 cases pass. `float_serialization` and `packet_recovery` print output without checking it.

## What we substituted

Vendor files are byte-identical; `build.sh` refuses to run otherwise.

| Real | Here |
|---|---|
| STM32F405 | PC compiler, x86-64. No fused multiply-add, so results are not bit-exact. |
| Registers | Ordinary memory at the real addresses. The timer's preload and commutation logic is our model. The timer's break input is not modelled. |
| ChibiOS | Coroutines on simulated time at the real 10 kHz tick. **Code takes zero time** and nothing is interrupted midway, so processor overload cannot appear. |
| Host commands | `command()` repeats what `comm_can.c` does, including number rounding. CAN itself, USB, apps, battery management and LispBM are left out. |
| Limit clamp | Copied word for word from `comm/commands.c` at build time. |
| Settings memory | Starts empty, so vendor defaults load. `conf_general_init()` is skipped: it reads through a null pointer, harmless on the STM32 where address 0 is readable, fatal on a PC. It loads only odometer and encoder-correction data. |
| Null-pointer store | `mcpwm_foc.c:2078` passes null results to a function that writes them (`:2048`). During detection only, that exact store is skipped and counted. |
| Encoder | The bench's word is served as an MT6835 chip (21-bit) over SPI. Chip delay and transfer time are ignored. |
| Phase-voltage readings | While switching they come from our own duty. While off they are the bench's lead-voltage codes (`emf_sense=1`, default), or a value computed from the configured flux and the encoder (`emf_sense=2`, also used when no codes exist). With zeros (`emf_sense=0`) switching on into a turning motor falsely trips the overcurrent limit. |
| Current offsets | The bench's calibration replaces the boot calibration. The vendor's own calibration also works (within 0.1 count) and is tested in the detection cases. |
| Gate driver chip | SPI reads zeros; only its fault pin is modelled. |
| Overcurrent limit | 1.5 × `i_max_a`, the vendor detection rule (`conf_general.c:1981`), not the board default of 150 A. |

## What was not checked

Converter noise on any VESC, processor load at 30 kHz, the gate driver's own overcurrent trip, sensorless start and signal injection, field weakening, real gate-drive delay, two motors, LispBM, dual-encoder use, and the bench's thermal or gearbox cases. `bm_config.v_max_v` is ignored; the board's own 57 V limit is used. One firmware version was tested: 8.00 test 1, a development build, not a release.

Files: `adapter.c` (interface), `port.c` and `shim/` (operating system and chip), `stubs.c` (left-out modules), `rig.c` (our small motor), `vesc.py`, `characterise.py`, `bench_screens.py`, `recheck.py`. Licence: [COPYING.md](COPYING.md).
