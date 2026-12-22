# SimpleFOC adapter: the real Arduino library on a model of a cheap board

**Finding.** With a 10 kHz loop and its own tuning function, SimpleFOC v2.4.0 controls current
well in simulation: about 1.06 kHz bandwidth with 57 degrees of margin, and average errors
below 2.5 mA on the small motor. What it does not have is protection. In 21 fault trials the
library never switched the motor off, and simulated current reached 238 A. It also has no command
timeout and no anti-cogging. Three setup traps can produce a runaway or a badly tuned loop (below). It
is a good learning and prototyping library. By itself it is not a safe joint drive for a robot:
someone would have to add the safety layer.

Nothing here was measured on hardware. Labels:
**[V]** vendor code executed against our simulated motor and board; **[S]** stated in vendor source
or documents; **[E]** our estimate; **[A]** assumed, not checked.

Terms. *Bandwidth*: how fast a change in requested current is followed. *Margin*: how far the loop is
from ringing; 45 degrees or more is comfortable. *Dead time*: the short gap when both switches of a
motor lead are off. *iq*: the torque-making current, peak phase amperes.

## Build and run

From `independent/commercial`:

```
bin/light adapters/simplefoc/build.sh                       # build/simplefoc/libsimplefoc.so
bin/light python3 adapters/odrive/characterise.py simplefoc loop      # or low wait steps hold cogging faults setup
bin/light python3 -m unittest tests.test_simplefoc          # 12 tests
```

Parts that take over a minute (`steps`, or all at once) go through `bin/heavy`. Do not run two parts for one
adapter together: they share `results.json`. All numbers below are in `results.json`, with
hashes of the bench files and library used.

Source: Arduino-FOC v2.4.0, `b3d8f3931342ae68a980d0140e24b9048eba098b`, MIT, unmodified (a test
checks). Paths below are under `vendor/Arduino-FOC/src/`.

## The board we modelled

ST's B-G431B-ESC1, a small drone speed controller. The library has an example and board-specific code for
it, and its documents list it as supported for low-side current sensing [S, 1]. A third-party
page gives 25 V maximum and 40 A peak [S, 5]; we could not open ST's own manual, so treat those
ratings as unverified. Motor "H" runs at 42 V here only to compare controllers. **That is above the
quoted board limit.**

| Constant | Value | Source |
|---|---|---|
| PWM | 25 kHz | `drivers/hardware_specific/stm32/stm32_mcu.h:35` |
| Shunt, amplifier gain | 3 milliohm, 64/7 (inverting) | `examples/.../B_G431B_ESC1.ino:11` |
| One converter code | 29.4 mA | hand: 3.3 / 4096 / 0.003 / (64/7) |
| Converter scale | 3.3 V / 4096 | `current_sense/hardware_specific/stm32/b_g431/b_g431_mcu.cpp:12-13` |
| Dead time | 800 ns, 2 % of the period | `drivers/BLDCDriver6PWM.cpp:21`, `stm32_mcu.cpp:336-338` |
| Duty step | 1/3400 | `stm32_mcu.cpp:689-694` and a 170 MHz clock **[A]** |
| Amplifier bias | 1.65 V | **[A]** |
| Gate driver's own dead time | not included | **[A]**, not found |

**Loop rate.** SimpleFOC normally runs in the Arduino `loop()`, not in step with the PWM. The
official table [S, 2] gives over 5 kHz for STM32 F4/G4/F7 and ESP32, over 10 kHz for H7 and Teensy 4,
1 to 5 kHz for F1/L4, and under 1 kHz for 8-bit AVR. The official real-time page [S, 3] shows 10 kHz timer examples on
STM32 and ESP32. We use 10 kHz by default and also test 5 kHz (`loop_hz`). A forum post mentions about
3.8 kHz on this exact board with an SPI encoder; we saw only a search excerpt, so it is unverified. At that rate the
maker's own tuning rule would allow at most about 380 Hz.

## Tuning followed

The maker's current-loop guide [S, 4] says to set bandwidth at 5 to 10 % of the loop rate and never above half. The
adapter calls the library's `tuneCurrentController()` (`common/base_classes/FOCMotor.cpp:538-574`)
with the true resistance and inductance, capped at 10 % of loop rate. Space-vector PWM is on.
Velocity filter is the shipped 5 ms (`common/defaults.h:48`). Position gains come from the bench's
requested stiffness and damping. The bench's current limit replaces the shipped 2 A.

Modes: current, torque, velocity and position are the library's own. **The library has no impedance
mode** (a programmable spring and damper). The adapter adds one through the library's documented user
hook, `linkCustomMotionControl`; those two lines are ours.

## Results [V]

**Current loop.** Motor P is a small 0.365 ohm motor; mj5208 and H gave the same within 2 %.

| Loop rate | Bandwidth set | Measured -3 dB | Margin | Overshoot |
|---|---|---|---|---|
| 5 kHz | 250 Hz | 471 Hz | 64 deg | 1 % |
| 5 kHz | 500 Hz | 988 Hz | 51 deg | 7 % |
| 10 kHz | 500 Hz | 1057 Hz | 57 deg | 1 % |
| 10 kHz | 750 Hz | 1596 Hz | 47 deg | 16 % |
| 10 kHz | 1000 Hz | 2022 Hz | 37 deg | 35 % |
| 10 kHz | library default gains, no tuning | 896 Hz | 38 deg | 41 % |

Hand check: margin is about 90 degrees minus the lag of 130 us of delay and of the library's filter; the
test requires agreement. The upper end of the maker's 5-10 % rule rings on these motors. 5 % is the
better choice.

**Low current, 800 ns dead time on.** Four imperfect units (offset, gain and noise spreads are [E]).

| Motor, 1 kHz setting | Request | Worst average error | Units inside the bench limit |
|---|---|---|---|
| P, still or 20 rad/s | 0 to 0.5 A | 2.4 mA | 31 of 32 |
| mj5208, still | 0 to 3 A | 9.6 mA | 16 of 16 |
| mj5208, 96 rad/s | 0 to 0.05 A | 4.1 mA | 8 of 8 |
| mj5208, 96 rad/s | 0.5 to 3 A | 34.7 mA | 7 of 8 |

The slow wander limit (1 mA in 10-100 Hz) fails on motor P in nearly every loaded case and passes on mj5208.

**Small steps.** A 5 mA request does not appear at once. The loop's integrator must first climb
through the voltage lost to dead time. On motor P half the current arrives after 71 ms at
1000 Hz, and 125 ms at 500 Hz (hand: 56 and 112 ms). Two units per case:

| Step | Starting from | P | mj5208 |
|---|---|---|---|
| 5 mA | zero | 0 of 4 pass (3.2-6.5 mA seen) | still 0 of 2, turning 2 of 2 |
| 50 mA | zero | 4 of 4 | still 1 of 2, turning 2 of 2 |
| 5 or 50 mA | a steady load | 8 of 8 | 8 of 8 |

**Stiffness.** 0.05 N·m/rad on P and 0.60 on mj5208 were delivered within 0.6 %, in both position and
(our) impedance mode. mj5208 idles with a 9 mrad ripple.

**Anti-cogging.** None in this library [S: searched `src`]. A simulated 0.05 N·m cogging torque left
0.10 rad/s rms of speed ripple at 0.5 rad/s.

**Faults**, mj5208, holding 0.08 N·m or turning at 20 rad/s. "Off" means the library stopped switching.

| Event | Off? | Worst seen |
|---|---|---|
| Host stops talking | never | keeps pushing or turning |
| Encoder line dead | never | 238 A |
| Encoder frozen at a valid value | never | 30 A |
| Encoder jumps 0.5 rad | never | runs away to 207 rad/s |
| Current reading stuck high | never | 218 A, 230 rad/s |
| Current reading stuck at zero | never | 6.8 A |
| Motor lead opens | never | 17 A |
| Two leads swapped | never | 29 A |
| Hard braking, supply cannot absorb it | never | bus 24 V to 68 V, 132 A |
| Processor hangs, bridge left as it was | never | 10 A |

These currents have no fuse, MOSFET failure or board-level cut-out in the model. A real board would
probably fail first, or its own hardware protection would act; we did not model or check that protection. The encoder class
has no parity check, so a dead line reads as a real position.

**Its own motor measurement** reads high because dead time eats part of the test voltage:
resistance 2.7 times (P) and 3.0 times (mj5208), inductance 1.5 and 1.8 times. Tuning P from those
values at 1000 Hz leaves 14 degrees of margin and 83 % overshoot. **Enter the motor's datasheet values
instead.** With dead time set to zero in the model, resistance still reads 4/3 high.

## Three traps, each kept as a test

1. **Give both inductances.** If the constructor gets only Lq, Ld stays at the marker value
   -12345 (`common/foc_utils.h:34`, `BLDCMotor.h:27`) and the tuning function gives the d axis a huge negative
   gain. We saw -32 A of useless current.
2. **Create the motor as a global.** `feed_forward_current` is never initialised
   (`common/base_classes/FOCMotor.h:223`) but is added to every request (`FOCMotor.cpp:612`). A motor
   made with `new` on used memory ran away in our first trials.
3. **Raise the alignment voltage on low-resistance motors and high buses.** It must exceed the dead-time loss,
   about 4/3 x 2 % of bus voltage, or alignment fails or is wrong (0.40 rad seen).

Also, the "bandwidth too high" check is skipped during setup, because the loop time it needs has not
been measured yet.

## What we replaced

| Real | Ours |
|---|---|
| Arduino core (time, printing, pins) | `shim/Arduino.h`, on simulated time |
| SPI bus and AMS encoder | `shim/SPI.h`: 14-bit reading; a word costs 16 bit times (1 MHz default) |
| STM32 timer and converter files | `adapter.cpp`: same duty arithmetic, newest finished current reading |
| Processor run time | 40 us from current read to PWM write **[E]** (`foc_compute_us`) |
| `loop()` timing | exact `loop_hz`; real loops jitter |
| Alignment at power-up | skipped with true values unless `run_align=1` |

Compiled unmodified: `BLDCMotor`, `FOCMotor`, `CurrentSense`, `LowsideCurrentSense`, `Sensor`,
`BLDCDriver6PWM`, `MagneticSensorSPI`, `SimpleFOCDebug`, `foc_utils`, `pid`, `lowpass_filter`, `time_utils`.

Options: `loop_hz foc_compute_us current_bw_hz modulation torque_mode velocity_filter_s
velocity_integral velocity_limit_rad_s voltage_limit_v library_default_gains spi_clock_hz run_align
run_characterise align_voltage_v motion_downsample dirty_memory omit_ld`.

## Not covered

- Loop jitter, interrupt load, serial printing, and the time between the three current conversions.
- Hall, quadrature and I2C sensors, sinusoidal PWM, inline sensing, estimated-current mode, field weakening.
  How an SPI encoder is wired to this board was not checked; its shipped example uses a quadrature encoder.
- Board heating, real MOSFET switching, converter bias error, switch-node capacitance. At exactly
  zero current the bench gives a perfect zero, which is an idealisation.
- Other boards SimpleFOC runs on, and forks or add-on libraries that may add the missing protection.

## Sources (web pages accessed 2026-12-21)

1. https://docs.simplefoc.com/low_side_current_sense
2. https://docs.simplefoc.com/microcontrollers
3. https://docs.simplefoc.com/real_time_loop
4. https://docs.simplefoc.com/tuning_current_loop
5. https://nuttx.apache.org/docs/12.6.0/platforms/arm/stm32g4/boards/b-g431b-esc1/index.html
