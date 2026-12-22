# ODrive adapter: the last open ODrive firmware on our test bench

**This is not a test of any ODrive you can buy as current product.** It runs firmware v0.5.6, the last *open* release, for the
v3.x board, which the maker marks as not recommended for new designs and no longer
developed (`vendor/ODrive/README.md:3`). The S1, Pro and Micro sold now run newer firmware
whose source is not public (`README.md:5`). Nothing below says how they behave.

**Finding.** As shipped, this firmware is slow and cautious: current bandwidth is about 200 Hz. One setting raises
it to 1.08-1.28 kHz on all four bench motors with 50 degrees or more of margin. It has useful
protection, but the command timeout is off by default and four faults can go unnoticed: a frozen encoder,
swapped motor leads, a hung processor, and a current reading stuck at zero while holding still. It has no dead-time correction, so very small current requests
from rest arrive late or short. It does learn an anti-cogging map, which cut speed ripple by 45 %.

Nothing here was measured on hardware. Labels:
**[V]** vendor code executed against our simulated motor and board; **[S]** stated in vendor source
or a datasheet; **[E]** our estimate; **[A]** assumed, not checked.

Terms. *Bandwidth*: how fast a change in requested current is followed. *Margin*: how far the loop is
from ringing; 45 degrees or more is comfortable. *Dead time*: the short gap when both switches of a
motor lead are off. *iq*: the torque-making current, peak phase amperes. *Cogging*: a motor's natural
notchiness.

## Build and run

From `independent/commercial`:

```
bin/light adapters/odrive/build.sh                          # build/odrive/libodrive56.so
bin/light python3 adapters/odrive/characterise.py odrive loop        # or low wait hold faults setup
QTIMEOUT=500 bin/heavy python3 adapters/odrive/characterise.py odrive cogging          # about 2 min
QTIMEOUT=300 bin/heavy python3 adapters/odrive/characterise.py odrive steps steps_fast  # about 2 min
bin/light python3 -m unittest tests.test_odrive             # 15 tests
```

Do not run two parts together: they share `results.json`, which holds every number below plus hashes
of the bench files and library used. `characterise.py` also serves the SimpleFOC adapter.

Source: ODrive `3a2e4dd1bfbda9e4c534d5c7d8428a99c361e783` (v0.5.6), MIT, unmodified (a test checks). The build
also uses Arch's `python-jinja` 1:3.1.6-3 package (signature checked, unpacked locally) to run
the vendor's own code generator.

## Board constants [S]

Paths are under `vendor/ODrive/Firmware/`. "Code" means one step of the current converter.

| Constant | Value | Source |
|---|---|---|
| PWM / control rate | 24 kHz / 8 kHz | `Board/v3/Inc/main.h:69-75` (168 MHz, 3500 counts, 3 PWM periods per loop) |
| Dead time | 119 + 104 = 223 ns | processor: 20 clocks, `main.h:71`; gate driver: see below |
| Shunt | 0.5 milliohm, on two of three leads | `Board/v3/board.cpp`; third lead is computed, `:434` |
| One code | 20.1 mA at gain 80, 40.3 mA at gain 40 | hand: 3.3 / 4096 / 0.0005 / gain |
| Amplifier gain | 80 for a 30 A range, 40 at the default 60 A | `MotorControl/motor.cpp:318-332` |
| Overvoltage trip | 59.9 V (56 V board) | `MotorControl/odrive_main.h:84` |
| Default current limit, trip | 10 A, limit + 8 A | `MotorControl/motor.hpp:28-29` |

**Gate-driver dead time.** The DRV8301 adds its own dead time to the processor's: 50 ns at 0 ohm to
500 ns at 150 kilohm, linear (TI datasheet, electrical-characteristics table and note 1, printed page 11 [1]).
The v3.5 schematic, sheets 2 and 3, shows 18 kilohm on the DTC pin [2], hence 104 ns. **We found no v3.6 schematic, and
assume v3.6 is the same [A].** Our first runs left this out and looked better than they should have.

## Tuning followed

- The current loop's gains come from motor resistance, inductance and one bandwidth setting
  (`motor.cpp:297-302`). Shipped: 1000 rad/s, or 159 Hz (`motor.hpp:33`).
- Position and velocity gains come from the bench's stiffness and damping. The integrator follows
  the formula in `docs/control.rst`, and is zero unless an option sets it.
- Three shipped values are changed for the main runs, because the board is unusable for this work otherwise:
  - `bEMF_FF_enable` on. With it off (as shipped), arming motor H at 96 rad/s gave 70 A and a trip.
  - The regeneration limit is disabled. The shipped -10 mA (`odrive_main.h:111`) tripped the drive under gentle braking.
  - The 2 turn/s speed limit is raised to what the bus voltage allows.
- `R_wL_FF_enable` stays off. It reached 820 Hz on motor H but with a 1.31 peak in the response.

Modes: torque, velocity and position are the firmware's own. **There is no separate impedance mode**, but position mode
with a zero integrator is exactly a spring and damper, so the adapter uses that, setting gains over CAN.
Damping must be above zero. The firmware takes no d-axis current command, so that is refused.

## Results [V]

**Current loop.** H is a 0.044 ohm, 16 uH joint motor; P is a small 0.365 ohm motor.

| Bandwidth set | -3 dB, P / H | Margin, P / H | Overshoot, P / H |
|---|---|---|---|
| 159 Hz (shipped) | 195 / 208 Hz | 78 / 75 deg | 0 / 0 % |
| 440 Hz | 953 / 822 Hz | 60 / 57 deg | 1 / 3 % |
| **550 Hz** | **1278 / 1081 Hz** | **53 / 50 deg** | **10 / 6 %** |
| 660 Hz | 1503 / 1316 Hz | 46 / 45 deg | 22 / 12 % |
| 1100 Hz | 1959 / 1826 Hz | 15 / 21 deg | 72 / 49 % |

The bench asks for 1 kHz with 45 degrees and at most 15 % overshoot. 550 Hz meets that on all four motors. Hand check:
margin is about 90 degrees minus 360 x crossover x 187.5 us of delay.

**Low current, 223 ns dead time on, shipped 159 Hz.** Four imperfect units (offset, gain and noise
spreads are [E]). The bench limit is 2 mA (P) or 20 mA (H) plus 0.5 %.

| Case | Worst average error | Units inside the limit |
|---|---|---|
| P, 5 mA request, still or 20 rad/s | 2.7 mA short | 0 of 8 |
| P, 0, 50 and 500 mA, still or 20 rad/s | 2.2 mA | 24 of 24 |
| H, 50 mA request, still | 48 mA short: almost nothing | 0 of 4 |
| H, 0, 0.5 and 6 A, still | 28 mA | 12 of 12 |
| H, 0, 50 and 500 mA, 96 rad/s | 16.8 mA | 12 of 12 |
| H, 6 A, 96 rad/s | 53 mA | 1 of 4 |

The slow wander limit (10-100 Hz) also fails in most loaded cases on P, and always on H at 96 rad/s. H at that speed also
carries about 0.28 A of current that makes no torque; we did not trace why.

**Why small requests fail: they are late.** From rest, the loop's integrator must climb through the
voltage lost to dead time before any current flows. After 1 s the error is under 1 mA (P) or 8 mA (H).

| Request | Setting | Half the current after | Hand |
|---|---|---|---|
| P 5 mA | 159 Hz | 84 ms | 94 ms |
| P 5 mA | 440 Hz | 31 ms | 34 ms |
| H 50 mA | 159 Hz | 149 ms | 136 ms |
| H 50 mA | 440 Hz | 51 ms | 49 ms |

**Small steps** (repeated on/off, 30 pairs; pass = within 20 % and 29 of 30 with the right sign):

| Step | From | Shipped 159 Hz | 440 Hz |
|---|---|---|---|
| 5 mA, P | zero | 0 of 4 | 7 of 14 |
| 5 mA, P | 0.5 A | 2 of 4 | not run |
| 50 mA, P | zero or 0.5 A | 8 of 8 | not run |
| 5 mA, H | zero, still | 0 of 2 | not run |
| 5 mA, H | zero turning, or 6 A | 5 of 6 | not run |
| 50 mA, H | zero, still | 0 of 2 | 0 of 7 (27-37 mA seen) |
| 50 mA, H | zero turning, or 6 A | 6 of 6 | 7 of 7 (zero, turning) |

With only the processor's 119 ns of dead time, the two units tried passed every 440 Hz case. So the limit at
rest is dead time, not converter resolution.

**Stiffness.** 0.05 N·m/rad on P and 4.0 on H were delivered within 0.3 %.

**Anti-cogging.** Supported: the drive visits 3600 positions and stores the holding torque
(`MotorControl/controller.cpp:50-103`). On motor H with 0.050 N·m (42 per turn) plus 0.015 N·m (84 per
turn) of cogging, it learned 0.048 and 0.012 N·m in 366 s. Speed ripple at 0.5 rad/s fell from 0.115
to 0.064 rad/s rms. A first attempt cut off at 220 s stored nothing usable. The map is lost at
power-off unless the drive is set up as pre-calibrated with an absolute or indexed encoder.

**Faults**, motor H at 42 V, holding 0.48 N·m or turning at 20 rad/s. "Off" means all switches open, so the
motor coasts; there is no braking.

| Event | Off after | Worst seen |
|---|---|---|
| Host stops talking, timeout set to 0.1 s | 100 ms | 6.6 A |
| Host stops talking, as shipped | never: `enable_watchdog = false`, `axis.hpp:87` | not simulated |
| Encoder line dead | 52 ms | 28 A |
| **Encoder frozen at a valid value** | **never** | 55 A when turning |
| Encoder jumps 0.5 rad | under 1 ms | 119 A |
| Current reading stuck high | 0.3 ms | 6.2 A |
| Current reading stuck at zero | holding: never. Turning: 48 ms | 207 A, 63 rad/s |
| Motor lead opens | 72 to 243 ms | 65 A |
| **Two leads swapped** | **never** | 60 A |
| Supply disconnects | 74 to 344 ms | 6.6 A |
| Hard braking, supply cannot absorb it | trips | bus 60.9 V, 22 A |
| **Processor hangs** | **never**: no hardware watchdog is started | 29 A |

The model has no fuse, MOSFET failure or DRV8301 overcurrent cut-out. A real board has the last one, so real peaks may be lower.

**Its own calibration** takes 13 s. It got direction right and electrical angle within 0.010 rad. It reads
resistance 25 % (P) and 30 % (H) high, which dead time explains, and inductance 15 % and 4 % high.

## What we replaced

| Real | Ours |
|---|---|
| STM32F405 registers | plain memory at the same addresses; `adapter.cpp` fills the converter values and raises the timer interrupts |
| FreeRTOS | `shim/shim_rtos.cpp`: each thread runs until it waits, taking no time |
| DRV8301, encoder on SPI | `shim/shim_hal.cpp`: register-level model; 14-bit encoder with parity; a dead line reads all ones |
| CAN hardware | a queue; the frames go to the vendor's own decoder |
| USB, UART, I2C, flash, property tree | empty stubs; settings are written directly, then applied by the vendor's functions |
| Sine table in ARM's library | regenerated by `sintable.py` from the pinned library, checked against `sin` |
| Leads A, B, C | bench leads 1, 2, 3 go to B, C, A, because lead A has no shunt. Encoder offset is shifted by 120 degrees to match |
| Power-up | 2.1 s simulated before the test, then 10 ms idle so the encoder filter locks before arming |

Compiled unmodified: all of `MotorControl` that this board uses (including `foc`, `motor`, `controller`,
`encoder`, `trapTraj`, `axis`, the limiters), the CAN code, DRV8301 and SPI drivers, `Board/v3/board.cpp`, and ST's
timer library. One axis (M1) drives a motor.

Options: every name in the `opt` table at the top of `adapter.cpp`. Option `csa_gain` or
the bench's `board.csa_gain` sets the amplifier gain (80, 40, 20 or 10).

## Not covered

- The S1, Pro, Micro, and any firmware newer than v0.5.6.
- Processor load: whether the real chip finishes each loop in time. Threads here take no time.
- Sensorless mode, Hall sensors, induction motors, endstops, step/direction input, mechanical brake, brake resistor. Trajectory mode and incremental encoders
  are available as options but were not characterised.
- Amplifier settling, converter bias error, switch-node capacitance, heating. At exactly zero current the bench gives a perfect zero, which is an idealisation.
- The anti-cogging result has no automatic test, because it takes about two minutes.

## Sources (accessed 2026-12-21)

1. https://www.ti.com/lit/ds/symlink/drv8301.pdf, sha256 `a076588a46178d215b3172f60dfa2635bf31869b3722086ac77bd713203bdd52`
2. `v3/v3.5docs/schematic_v3.5.pdf` in https://github.com/odriverobotics/ODriveHardware at
   `079f30ac58f193226fcc552e4d6ba24553027ee1` (MIT), sha256 `28e49793f5d6b3e228287c4789fdb367ed09a1605dbf53d8627e741f0673489d`
