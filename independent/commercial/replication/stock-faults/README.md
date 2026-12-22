# What stock moteus and VESC firmware do when something breaks

> **Read with [COMPARE.md](COMPARE.md).** The text below is the blind record and is left as written. Corrections found since:
>
> - **VESC, AS5047 line dead:** the build option is `AS504x_MOSI_GPIO` in `encoder/encoder_cfg.c:43-47`, not `conf_general.h:136-139`. No supplied board defines it.
> - **VESC, line dead on other sensors:** an MT6835 line stuck low passes its check, so it is not caught.
> - **moteus, bus rises:** flux braking held the supply to 51.2 V at the shipped acceleration limit. In a hard stop it did not, and the supply reached 83.0 V.
> - **moteus watchdog:** the compiled image was searched too, and no code in it reaches the chip's watchdog.

Blind replication, written 2026-12-21T23:12Z. No hardware was used. We have no measurements of our own.

**Finding.** With default settings, both products keep driving on a plausible but wrong encoder value. moteus also keeps driving
through a wrong current channel, and through a lost host in every mode except its two position modes. Settings fix part of this and
extra firmware could fix most of the rest. Three jobs need something outside the processor: stopping the bridge faster than a
watchdog can when the processor hangs, holding the gates off while the processor is dead or resetting, and absorbing returned
energy once the bridge is off.

Sources: moteus `dfd74db6` (Apache-2.0), bldc `87253a99` (GPL-3.0-or-later). Paths are relative to each vendor's root.
`bsc` = `fw/bldc_servo_control.h`, `bs` = `fw/bldc_servo.cc`, `st` = `fw/bldc_servo_structs.h`, `mp` = `fw/motor_position.h`.

Terms. *Hi-Z*: all power switches off, motor coasts. *Watchdog*: a separate timer that resets the processor unless firmware keeps
feeding it. *Observer*: an estimate of rotor angle from motor voltage and current. *Electrical turn*: one magnet pole pair passing.
*ERPM*: electrical turns per minute. *Flux braking*: burning energy in the winding with current that makes no torque.

Labels. **[X]** vendor code executed on this PC. **[S]** source reading only. **[E]** estimate by hand. **[D]** vendor document.
In [X] rows the times and currents come from a simulated motor, not a real one.

## Run it

`../../bin/light ./build.sh` takes about 4 s, one thread. Output is in `results.txt` (98 checks, all passing).

## moteus

| Fault | Default | Best settings | Where |
|---|---|---|---|
| Encoder value freezes, moving | **[X]** No fault in 2 s. Rotor locks to a fixed field, 18 A (the commanded torque limit) keeps flowing | **[X]** `fault_position_error` 0.1 rev trips in 20 ms at 5 rev/s; `fault_velocity_error` 2 rev/s in 1.4 ms. **Neither works in current mode** | bsc:1365-1378; st:574-575 |
| Freezes at rest | **[X]** No fault. A 0.05 Nm push turned the shaft 9.7 rev in 1 s while firmware reported 0 | **[X]** Same, with both checks on | same |
| Slips half an electrical turn | **[X]** Torque reverses. Position mode runs away to about 100 rev/s, no fault | **[X]** Velocity check trips in 1 cycle; position check alone in 7.8 ms, by which time the rotor had reached 9 rev/s. Current mode: never | no jump check; `max_position_delta` is set at bsc:184 and used nowhere |
| Line dies, plain SPI sensor | **[X]** All-zero data counts as a good reading. Same as frozen | As frozen | fw/as5047.h:43-45, fw/ma732.h:62-64, fw/aux_port.h:165-174 |
| Line dies, sensor type that stops updating (BiSS-C, UART) | **[X]** Fault after 200 ms (`timeout_s`), running on extrapolated angle. The last duty then stays on the bridge a further **192 cycles (6.4 ms)** before Hi-Z | Lower the source's `timeout_s` | mp:1351-1359; bsc:949-953, 1565-1574 |
| Commutation encoder stops, separate output encoder fine | **[X]** **Never faults**. Source is marked inactive but `theta_valid` stays true | Position or velocity check, position modes only | mp:846-859, 946-956 |
| Host silent: position, stay-within | **[X]** 0.1 s, then zero-velocity hold at up to 5 Nm. If the last command had `kd_scale` 0, there is no braking and it coasts | `timeout_mode` 0, 10, 12 or 15 | bsc:1805-1809, 1582-1611; st:644-654 |
| Host silent: PWM, voltage (3 kinds), current, zero-velocity, inductance, brake | **[X]** **Last command runs for ever** | None. Use position mode with zero gains plus feed-forward torque instead of current mode | bsc:1805-1806 |
| One current channel at 0 or half | **[X]** No fault. True current reaches **3x** or **1.5x** the command at the worst angle | None. Offset is checked only on leaving stop | bs:1018-1029, 1097-1108; fw/foc.h `DqTransform` |
| Processor crash with an exception | **[S]** Driver disabled at once, then loops for ever, no reset | - | fw/moteus_hw.cc:752-771; fw/moteus_hardfault_handler.cc:52-76 |
| Processor hang, no exception | **[S]** **No watchdog found in `fw/`.** Timers repeat the last duty with the gate driver on. **[X]** From 10 rev/s at 0.1 Nm: 30 A peak, then a steady 28 A | None. `timing_fault` runs in the main loop, so it only sees a stall that ends | fw/moteus.cc:376-380; unbounded waits at bs:755, 862 |
| Bus rises | **[X]** Fault on one sample over `max_voltage`. Flux braking starts 3 V below at 40 A per volt, **position modes only** | `max_voltage`, flux-brake settings, `max_regen_power_W` | bsc:1786-1789, 1431-1481 |

**A trip is not a voltage limit.** After any moteus fault the firmware asks for zero current for 192 cycles, but it empties the current
loop's integrator every cycle in fault mode (bsc:742-771, `kFault`). About 21 A of braking current remained 4 ms after a trip in
our case (hand value E/(R+kp) = 20.8 A) **[X]**. With 500 uF and a supply that cannot absorb power, a bus with a 30 V limit reached
45.6 V. With flux braking on it peaked at 27.4 V and did not trip. The bus values depend on our motor, capacitor and speed.

## VESC

| Fault | Default | Best settings | Where |
|---|---|---|---|
| Encoder value freezes, below about 3675 ERPM | **[X]** No fault | **[X]** The optional slip check **does not catch it**. Reported speed follows the stuck angle to zero, under the check's own 1650 ERPM gate | encoder/encoder.c:817-841; motor/mcpwm_foc.c:3809-3819 |
| Freezes above about 3675 ERPM | **[X]** Rides through on the observer, then hands back to the stuck encoder below 3325 ERPM | Same | motor/foc_math.c:587-604 |
| Freezes at rest | **[S]** Not detected | Same | as above |
| Slips half an electrical turn | **[X]** Not detected | **[X]** Slip check (`l_additional_faults` bit 0) trips after 501 ms, only between 1650 and about 3675 ERPM. Not at 1000 ERPM or standstill | encoder/encoder.c:817-841; motor/mcconf_default.h:140-141, 331, 385 |
| AS5047 line dead | **[X]** **Not detected** for stuck-low or stuck-high. Firmware marks it disconnected but only tests that mark when a MOSI wire is configured, and that is off by default | **[X]** With MOSI: 50 ms stuck low, 1 ms stuck high. This is a build option, not a runtime setting | encoder/encoder.c:696-712; encoder/enc_as504x.c:119-145; conf_general.h:136-139 |
| Line dead, other sensors | **[S]** Error-rate checks for MT6835, TLE5012, sin/cos, BiSS-C and others. **None** for ABI, PWM, TS5700 | Choose a sensor with a checked reply | encoder/encoder.c:715-811 |
| Host silent, every mode | **[S]** 1000 ms, then brake current 0, which releases the motor. One timer for all modes. Any packet that resets it keeps it alive | Shorter `timeout_msec`, non-zero brake current. 0 ms turns it off | timeout.c:244-258; applications/appconf_default.h:27-31; motor/mcpwm_foc.c:3940-3960 |
| Current channel 0 or half, three-shunt board | **[X]** Sum check trips after 357 ms if steadily over 512 counts. Turning motor: true peak must pass 572 counts (0) or 1143 (half), about **46 A or 92 A** at 0.5 mohm and gain 20 | Not a runtime setting. Avoid HIGH_CURRENT sampling, which skips it. Also skipped above 0.8 duty on low-side-shunt boards | motor/mc_interface.c:2741-2764; hwconf/hw.h:440-444 |
| Same, two-shunt board | **[S]** Undetectable: the third current is calculated from the other two | Three-shunt board | motor/mcpwm_foc.c:3064-3067 |
| Processor crash | **[S]** Outputs forced off, then reset | - | irq_handlers.c:128-146; main.c:449-488 |
| Processor hang | **[S]** Watchdog resets 12 to 33 ms after the last feed (17.6 ms typical **[E]**). Last duty stays on until then. Fed only if the motor interrupt and CAN thread both ran | Same. Slowed to about 32 s during flash writes | timeout.c:51-80, 129-154, 273-299 |
| Bus rises | **[X]** Trips when volts over the limit, added up per interrupt, pass 5 % of the limit: 3 interrupts at 1 V over 57 V. Bridge off, nothing absorbs the energy | `l_battery_regen_cut_start/end` reduces braking current; defaults of 1000/1100 V mean off | motor/mc_interface.c:1919-1945; motor/mcconf_default.h:71-75 |

VESC faults signal a thread that then turns the bridge off (motor/mc_interface.c:1876-1893, 2984-3078), so the delay depends on the
scheduler. A hardware break input exists (motor/mcpwm_foc.c:245-263) but only a few third-party boards define it.

Gate driver in reset: moteus says its on-board pull-downs hold the driver off (**[D]** fw/moteus_hw.cc:749-751). On VESC boards with a
DRV8301, that chip has 100 kohm internal pull-downs on its enable and PWM inputs (**[D]** DRV8301, SLOS719F, p. 8). Other VESC boards: unknown.

## What can catch what

| Fault | Settings | Added firmware | Only outside the processor |
|---|---|---|---|
| Frozen while moving | moteus position modes. VESC: no | Compare encoder with observer, all modes | - |
| Frozen at rest | No | Needs a second encoder, or a test current that shows the angle | Second sensor |
| Half-turn slip | moteus position modes; VESC in one speed band, 0.5 s | Jump check, and observer comparison when moving | Second sensor if it slips while unpowered or at rest |
| Dead line | Sensor choice | Check parity, stuck all-0 or all-1; VESC: test `is_connected` without MOSI | - |
| Host silent | VESC yes. moteus only by avoiding current mode | Timeout in every mode (small change) | - |
| Bad current channel | No | moteus: sum the three readings it already takes. VESC: lower the threshold | Overcurrent trip on its own sensor, for fast faults |
| Processor hang | No | moteus: turn on the chip's watchdog (tens of ms) | Anything faster, or independent of the chip's clock and code |
| Bus rises | Flux braking or regen cut while the bridge runs | Keep the integrator during fault stop; flux braking in current mode | Clamp or brake resistor once the bridge is off or the processor is dead |

"Added firmware" is our judgement from the source. We did not write or test those changes.

## Method and what stood in for the real thing

- moteus: unmodified control and position headers, `fw/foc.cc`, and moteus's own simulation fixture and motor model. `moteus/shim/`
  replaces three support headers that need Boost (settings storage, telemetry, their fixture). They store nothing. `Rig::Step` is the
  vendor's `StepSimulation` with faulty sensor values fed in. The fixture uses position gains equal to the defaults and a 40 A limit.
- VESC: `foc_math.c`, `enc_as504x.c` and `utils_math.c` compiled whole. Six blocks from files that need the full firmware are cut out
  unchanged at build time; `vesc/pins.sha256` stops the build if a line could have moved. `vesc/shim/` holds empty types.
  Rotor speed is prescribed and the observer is perfect, which **flatters VESC**. `vesc/faults.c` is GPL-3.0-or-later.
- Each check compares with a hand value and fails outside its printed tolerance.
- No project file was needed, so neither project commit was read.

## Failures along the way

- Wrong expectation: we assumed the integrator was zero after a fault. It holds one cycle's worth. The check now tests that value.
- Harness bug: our reset started VESC's static slip timer instead of clearing it, giving false trips at 845 ms. Fixed in the harness.
- Rule missed: the source-reading commands before the first build ran without `bin/light`. All were short reads. Every build and test used it.

## Not settled

- Nothing ran on a real board. Interrupt timing, thread delay, ADC behaviour and gate-driver response are source reading or unknown.
- The moteus overcurrent backstop (the DRV8323's own trip, fw/drv8323.h:305-320) was not modelled. It may stop the worst cases.
- We found no watchdog in moteus `fw/`. We did not check the chip's option bytes or the mbed platform code, which is not in `vendor/`.
- What a dead line reads (0, 1 or noise) depends on the board's pulls. Noise would behave differently.
- VESC's real observer after a slip, and the torque while its encoder is wrong, were not simulated.
- VESC results use firmware defaults. Boards override limits, and some builds differ.
