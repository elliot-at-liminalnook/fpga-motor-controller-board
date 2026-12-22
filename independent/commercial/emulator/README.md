# moteus firmware in the vendor's emulator

**Finding.** The real moteus control firmware uses 69% of the processor at its
worst when it runs its control loop 30,000 times a second. On that schedule
there is room for about 300 to 800 more processor cycles per control step
(2 to 5 us) before some replies on the bus take longer than 1 ms, and about 1,700
(10 us) before the drive faults. **Do not add anything at 60 kHz PWM.** There
the room is about 200 cycles, and when it is exceeded the control loop drops to
as little as two thirds of its rate and no fault is reported.

**Second finding.** With default settings the drive does not notice a frozen,
stuck or slipped encoder. In the simulated motor a half-turn (electrical) slip
ran away to about 100 rev/s and stayed in position mode with no fault. **In
position mode**, setting two limits that ship switched off catches the three
moving cases we tested. They do not catch an encoder that freezes while holding
still, and in current mode they are never evaluated.

**We have no measurements of our own.** Unless marked otherwise, every number
here is *vendor code executed*: the unmodified firmware image, run in the
vendor's model of the processor, driving the vendor's simulated motor.

## What was run

| item | value |
|---|---|
| vendor source | moteus `dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5`, Apache-2.0 |
| firmware image | built here by the vendor's pinned bazel and compiler, sha256 `425d8948c9fe...` |
| comparison image | official release 1.2.1, sha256 `13fd8e84f3ba...` |
| motor | the vendor's mj5208-like model: 0.047 ohm, 28.6 uH, 7 pole pairs, 24 V bus |

Terms used below:

- **PWM rate**: how often the power switches cycle.
- **Control step** (or control interrupt): the code that reads current and angle
  and works out new switch timings. It runs once per PWM period up to 30 kHz and
  once per two periods above that, so never faster than 30 kHz
  (`fw/bldc_servo_control.h:151-180`).
- **Duty**: the fraction of each PWM period that a phase is switched high.
- **Background**: everything else, including answering the bus. It gets the time
  the control step leaves over.
- **Field weakening**: extra current that lets a motor exceed its normal top speed.
- One cycle is 1/170 us, so 170 cycles are 1 us.

## 1. How long a control step takes

Cycles, median / longest. The default rates are c1 30, n1 20 and x1 15 kHz.

| mode | c1 30 | c1 60 | n1 20 | n1 60 | x1 15 | x1 60 |
|---|---|---|---|---|---|---|
| idle | 2106/2118 | 2080/2093 | 2097/2110 | 2073/2085 | 2085/2098 | 2061/2073 |
| position hold | 3326/3343 | 3322/3335 | 3339/3352 | 3315/3327 | 3327/3340 | 3303/3315 |
| trajectory | 3490/3503 | 3490/3503 | 3507/3520 | 3482/3495 | 3490/3504 | 3470/3483 |
| trajectory, field weakening on | 3722/3735 | 3723/3735 | 3734/3748 | 3714/3727 | 3722/3736 | 3702/3715 |
| jerk limited, field weakening on | 3894/3929 | 3894/3931 | 3652/3946 | 3886/3927 | 3641/3933 | 3874/3914 |
| field weakening active | 3578/3593 | 3577/3593 | 3599/3618 | 3566/3581 | 3587/3606 | 3560/3576 |
| **available per step** | 5666 | 5664 | 8500 | 5664 | 11332 | 5664 |
| **worst share** | 69% | 69% | 46% | 69% | 35% | 69% |

The board hardly matters; the rate does. n1 and x1 at 30 kHz, and all other
modes, are printed by `summarize.py`.

*Hand check.* 170 MHz / 30 kHz = 5667. Worst case left over: 5666 - 3931 = 1735
cycles, or 10.2 us. The added-load test below faults between 1700 and 1800.

## 2. Room for extra algorithms

We added pure waiting time to every control step while a master sent a command
and query 1,000 times a second, with jerk limiting and field weakening on.

| board | PWM kHz | background time at start | added cycles with every query answered | added cycles, control on time | 100 more |
|---|---|---|---|---|---|
| c1 | 30 (default) | 29% | 800 (4.7 us) | 1700 (10.0 us) | fault 37 |
| n1 | 20 (default) | 53% | 3200 (18.8 us) | 4500 (26.5 us) | fault 37 |
| x1 | 15 (default) | 65% | 5600 (32.9 us) | 7400 (43.5 us) | fault 37 |
| n1 | 30 | 29% | 800 (4.7 us) | 1700 (10.0 us) | fault 37 |
| x1 | 30 | 30% | 300 (1.8 us) | 1700 (10.0 us) | fault 37 |
| all | 60 | 28% | 200 (1.2 us) | 200 (1.2 us) | **no fault, rate falls to 67-94%** |

Fault 37 is "PWM cycle overrun" (`fw/error.h:41`).

"Answered" means a reply was queued before the next query, 1 ms later; a late one
may still arrive. That column is soft. Each step had only 50 queries, and
x1 at 30 kHz missed 4 at 400 added cycles, then none at 500 to 800. Read it as
"300 to 800", not as a limit. Lengthening the control step also slows replies
smoothly well before any are lost.

**Why 60 kHz is different.** The step masks its own timer interrupt while it
runs. Afterwards the firmware sees only the most recent end of count. A step
longer than 1.5 PWM periods (4,248 cycles at 60 kHz) hides one, and the next
step starts a full PWM period late (`fw/bldc_servo.cc:764-797,853`). *Hand
check:* two periods become three, a rate of 2/3; measured 0.667. The worst
normal step is 3,931, so the real reserve is 317 cycles (1.9 us), not 1,733.

Real added code would cost more than its own cycles, because it would also push
the firmware out of the flash cache. That was not modelled.

## 3. From a command on the bus to the motor terminals

Time from a complete CAN-FD frame in the receive buffer to the new duty acting.
300 commands per row, spaced irregularly; none was lost.

| board | PWM kHz | shortest us | median us | 99% us | longest us | reply queued, median us |
|---|---|---|---|---|---|---|
| c1 | 30 | 179 | 204 | 432 | 632 | 131 |
| c1 | 60 | 173 | 214 | 608 | 674 | 135 |
| n1 | 20 | 130 | 159 | 325 | 445 | 90 |
| n1 | 60 | 171 | 212 | 634 | 679 | 134 |
| x1 | 15 | 119 | 153 | 367 | 411 | 73 |
| x1 | 60 | 173 | 210 | 568 | 635 | 133 |

Two things a builder may not expect:

- Commands are handled in background time, so a *faster* control loop makes the
  command *slower* to act.
- The tail is about three times the median. It comes from other background work.

**Add time on the wire.** *Estimate*, not checked against the CAN standard:
107-129 us for a 32 byte command frame and 81-96 us for a 16 byte reply, at
1 and 5 Mbit/s (`fw/moteus.cc`). A c1 command therefore takes roughly 0.3 ms at
the median and 0.8 ms at worst from the start of the frame.

**Inside the control loop** the delay from sampling current to the new duty
depends on the PWM rate, because switch timings load at the top and the bottom
of each count:

| boards and rate | duty written after sample | takes effect after |
|---|---|---|
| c1, n1, x1 at 30 kHz, position mode | 3184-3813 cycles, half period 2833 | 2 half periods |
| c1 at 30 kHz, raw current mode | about 2700-2720 cycles (*estimate*, see below) | **1 half period** |
| c1 at 30 kHz, raw current mode, release 1.2.1 | about 2890-2920 cycles (*estimate*) | 2 half periods |
| n1 at 20 kHz | 3196-3809, half period 4250 | 1 half period |
| x1 at 15 kHz | 3183-3794, half period 5666 | 1 half period |
| all at 60 kHz | 3184-3820, half period 1416 | 3 half periods |

The other rows are for position mode. Raw current mode (`d dq`) is about 550 cycles
shorter: its `final_timer` reads 2795-2813 against 3337-3357. We did not log its
duty write. In position mode the write comes 91 to 97 cycles before that reading (99 to 105 in
release 1.2.1), and we subtracted the same. The slack at this commit is about 0.6 us, so a little added
code would lose the half period (`adapters/moteus/recheck.py images`).

The effect follows from the register settings and write times. The vendor's motor model
applies duty at the top of the count regardless, so it does not show the difference.

## 4. When commands stop

In position mode the drive enters its timeout state 100 to 101 ms after the last
command, in all 24 cases. **Only position and stay-within modes have a timeout.** By
source, every other mode runs its last command for ever
(`fw/bldc_servo_control.h:1805-1809`). What happens next is set by `servo.timeout_mode`. Load is 0.1 Nm.

| timeout_mode | was moving at 5 rev/s | was holding a load |
|---|---|---|
| 12, **default**: hold zero speed | stops within about 15 deg, 7.4 A peak phase | **load sinks at 2.0 rev/s** |
| 0: switch off | coasts, 4.3 rev/s after 0.3 s | load free-falls, 79 rev/s after 0.3 s |
| 10: decelerate, then hold position | stops within 0.25 rev | holds |
| 15: short the windings | stops within about 10 deg, 8.8 A peak phase | sinks at 1.5 rev/s |

The default does not hold a robot joint up. It only resists speed. *Hand check:*
load / (damping gain + drag) = 0.1 / (0.05 + 0.0002) = 1.99 rev/s; measured 1.98.
The state stays until a stop command (`docs/troubleshooting/timeout-mode-11.md`).

## 5. Encoder faults

Error limits means `servo.fault_position_error` 0.05 rev and
`servo.fault_velocity_error` 20 rev/s. **Our choice, not a recommendation from
the vendor;** both are off by default (`docs/reference/configuration.md:264-277`).
Current is the largest instantaneous single-phase current.

| fault, default settings | c1 | n1 | x1 | fault raised |
|---|---|---|---|---|
| frozen while turning at 2 rev/s | jams, 19 A | jams, 68 A | jams, 83 A and rising | none |
| stuck at all ones or zeros | jams, 29 A | jams, 66 A | jams, 96 A | none |
| slipped 180 deg electrical | runs away, 103 rev/s | 120 rev/s | 128 rev/s | none |
| slipped 90 deg electrical | drags, 16 A | 17 A | 17 A | none |
| frozen while holding 0.1 Nm | held for 0.3 s | slipped 1.2 rev | slipped 1.1 rev | none |

**The c1 row for holding a load is not a safe hold.** With a new 0.05 Nm push after the freeze,
c1, n1 and x1 turned 13, 11 and 10 times in 1 s with both limits on and no fault (vendor code on
the shared bench, `adapters/moteus/recheck.json`).

With the limits set, the three moving cases tested (frozen, all ones, 180 deg)
fault with code 49 or 50, and the bridge is off after 7 to 38 ms. The frozen
encoder at standstill still raises nothing. All of this is position mode: the limits
sit inside the position routine (`fw/bldc_servo_control.h:1365-1378`), and on the shared
bench a freeze and a slip in current mode raised no fault with both set.

- *Hand check:* after 0.3 s at 2 rev/s, (4 x 0.6 + 0.05 x 2) Nm / 0.0273 Nm/A =
  92 A peak. We saw 83 A in the largest phase; with a stopped rotor that is
  between 0.866 and 1 times the peak.
- c1 is lower because of its 20 A limit and because the firmware's
  switch-temperature estimate cuts current (code 106, a notice, not a fault).
- The encoder driver drops the sensor's own parity and error bits
  (`fw/as5047.h`, `& 0x3fff`), so stuck lines look like a valid angle.
- The motor is small and unloaded. Treat currents and speeds as "what the
  firmware asks for", not as predictions for another actuator.

## 6. Gate driver faults

The gate driver is the chip between the processor and the power switches. It
reports trouble on one wire, nFAULT, and is configured over a serial link (SPI).

| fault | result, same on all three boards |
|---|---|
| disconnected before enable | refuses to run, fault 33 after 1.6-2.7 ms |
| nFAULT asserted while running | fault 33 at once, bridge off after 6-13 ms |
| serial link lost while running, outputs good | keeps running, **not noticed** |
| outputs dead while running, nFAULT silent | reports position mode and no fault, **motor coasts** |

Watch position or speed error from the host to catch the last one. The 6-13 ms
is the firmware's own shutdown; a real driver chip also turns itself off, which
is not modelled.

## 7. Against the vendor's hardware measurements

**Single instructions** (*published measurement*, `calibration/hardware_cycles_x1.txt`).
Of 3,144 short sequences timed on one moteus-x1, the model matches 2,630 exactly.
The 514 others are off by -15 to +12 cycles. Summed over all, it is 0.38% slow.

**Whole control step** on x1 at 15 kHz, motor still (*published measurement*,
`fw/emulator/README.md:169-179`):

| mode | hardware | release 1.2.1, emulated here | pinned commit, emulated here |
|---|---|---|---|
| idle | 2183 | 2173 (-0.5%) | 2041 (-6.5%) |
| position hold | 3491/3495 | 3481 (-0.3%) | 3279 (-6.1%) |
| trajectory | 3665/3671 | 3655 (-0.4%) | 3444 (-6.1%) |
| trajectory, field weakening on | 3907 | 3895 (-0.3%) | 3674 (-6.0%) |

These are the firmware's own `final_timer`, which reads slightly below the
cycle counts in section 1.

So the emulator reproduces the published hardware to within about 0.5%, **but
with release firmware, not with the pinned commit**. The vendor's table says
"built from this revision". It does not describe this one, whose step is about
6% shorter. The vendor's own test values for this commit agree with ours (21
modes, within 25 over and 60 under). We infer the table was not updated after a
later speed-up; no hardware reading for the pinned commit exists that we know of.

## 8. Reproduce

From `independent/commercial/`. Nothing here writes to `vendor/`.

```
emulator/vendor-bazel test //fw/emulator:host            # vendor's suite, 9 of 9 pass, ~4 min
bin/light python3 -B emulator/record_dependencies.py     # straight after a first build only
emulator/vendor-bazel build //fw/emulator:emulator
mkdir -p build/firmware
cp build/bazel/*/execroot/com_github_mjbots_moteus/bazel-out/stm32g4-opt-*/bin/fw/moteus.elf build/firmware/
cp build/bazel/*/execroot/com_github_mjbots_moteus/bazel-out/k8-opt/bin/fw/emulator/emulator build/firmware/vendor-emulator
emulator/cargo build --release --locked                  # our instrumented copy
bin/heavy python3 -B emulator/measure.py                 # 411 rows into emulator/results/, ~3 min
python3 -B emulator/summarize.py                         # every table
bin/light python3 -B -m unittest tests/test_emulator.py  # 27 tests, ~20 s
```

One case by itself:
`bin/light build/emu-target/release/probe build/firmware/moteus.elf c1 0 encoder`

Release images go in `data/raw/moteus/`, from
`https://github.com/mjbots/moteus/releases`; see `SHA256SUMS` there.

## 9. What was changed

- **LLVM was not downloaded.** The vendor's host compiler archive is 2.0 GB, over
  our 500 MB limit. `llvm_stub/` replaces it and the system gcc 16.2.1 builds the
  *host* tools, with `-std=c++20` passed explicitly. The *firmware* still uses the
  vendor's pinned Arm compiler (15.2.rel1).
- **Our emulator copy** adds fault injection and logging. `prepare.py` is the full
  list of substitutions, applied to a copy in `build/`. With nothing injected its
  output is byte-identical to the vendor's emulator (tested).
- **Switch temperature input** is set to 30 C. The vendor's emulator leaves it at
  mid-scale, which the firmware reads as about 63 C and cuts current for.
- **97 fetched files**, 686 MB, are listed with origins and hashes in `dependencies.tsv`.

## 10. Mistakes found on the way

| mistake | effect | guarded by |
|---|---|---|
| added load applied twice per step | margin looked half as large | `test_margin_costs_what_it_should` |
| commands sent in step with the 1 ms housekeeping | n1 and x1 latency wrong | `test_command_latency`; gaps are now irregular |
| `servo.pid_dq.kp` does not exist in this version | command rejected | the probe stops on any rejected setting; no separate test |
| median used where a mean was needed in a hand check | false failure of 13 cycles in jerk mode | test now bounds it by shortest and longest step |

## 11. What this does not cover

- No hardware. The model was compared with one x1, motor stationary.
- A processor hang, a wrong current channel and any fault or timeout outside position mode were
  not run here. The [moteus adapter](../adapters/moteus/README.md) covers the first two: the
  firmware starts no watchdog, and a dead current channel triples the real current with no fault.
- Background code runs from flash and is checked less closely by the vendor, so
  the latency and "queries answered" figures are less certain than step lengths.
- The vendor states that other interrupts never preempt the control step in the model.
- One motor, one bus voltage, no gearbox, no electrical noise, no bus errors and
  no other traffic on the bus.
- Extra encoders, extra telemetry and other configurations would lengthen the step.
- r4 and r5 boards ran only in the vendor's own tests.
