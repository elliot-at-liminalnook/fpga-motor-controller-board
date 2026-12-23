# One moteus image holds everything, but the first one stopped healthy motors, and the finger board needs a slower rate

**Do not load this image.** *Added on 2026-12-23.* A later [safety review](PATCHREVIEW.md) found faults in these patches that could hurt someone on a loaded joint. A stop command can be thrown away, torque can come back as a jolt, and an expired lease drops the load without reporting a fault. The image also has no health wire, and its watchdog without that wire makes a loaded joint fall further ([fault wire](FAULTWIRE.md)). Use the repaired files named in the review, on a bare board first.

**All eight additions fit in one moteus image and pass the tests below in the emulator.** The image holds the watchdog, a control-step counter, a contact reflex, a 700 ms fault recorder, timed commands, dead-time correction, torque correction and encoder checking. It leaves 184 bytes of the processor's fast memory, so nothing more fits without taking something out.

**The first version was not safe to use, and we said it worked.** Listing all the settings, which the maker's own `moteus_tool --dump-config` does, made our watchdog stop a healthy holding motor on every board and rate we tried. Our test had read the first 3 kB of a 78 kB list. A reviewer read to the end. The patch is changed, the image rebuilt and every test repeated. The new limit costs something: a drive whose main loop is stuck is now switched off after 35 to 42 ms instead of 10 to 17.

**On c1, the finger board, the full image is too slow at 30 kHz for some work.** Holding or following torque at 1,000 messages a second, no reply was late. In field weakening with jerk limits nearly all were. **At 25 kHz and the same message rate, no reply was late in any mode we ran.**

**A fingertip force loop every 0.25 ms is harder.** At 30 kHz the full image cannot take 4,000 messages a second at all. Even stock firmware is late for one in eight. At 20 kHz the full image is late for one in sixteen. [Simulated fingers](SHOWDOWN.md) still tied with the custom drive at 25 and 20 kHz, once their force loop was tuned for the real delays.

We ran the maker's firmware with our patches in a copy of the maker's emulator. **No real drive was tested.** Written 2026-12-22 07:13 UTC, after an independent review.

## Terms

- **Control step:** one pass of the code that reads the currents and sets the motor voltages. By default c1 runs 30,000 a second, n1 20,000 and x1 15,000.
- **Main loop:** the rest of the program, including the bus. It gets the time that control steps leave over.
- **Fast memory:** 32,768 bytes from which the most urgent code runs.
- **Late:** no reply before the next message is due.
- **Field weakening** lets a motor turn faster than its supply voltage normally allows. **Jerk limits** smooth how fast acceleration changes. Together they need the longest calculation.
- **Lease:** permission to make torque that runs out unless the computer renews it.

## Does it fit?

Vendor code built with the maker's build system. One image serves all three boards.

| | Stock | With everything | Limit |
|---|---:|---:|---:|
| Program | 287,712 B | 297,960 B | not a problem |
| **Fast memory** | 30,568 B | **32,584 B** | 32,768 B |
| First half of program memory, still free | not checked | 3,648 B | 0 |
| Longest control step, c1 | 3,933 cycles | 5,390 cycles | 5,666 at 30 kHz |
| Longest control step, n1 | 3,952 cycles | 5,375 cycles | 8,500 at 20 kHz |
| Longest control step, x1 | 3,952 cycles | 5,411 cycles | 11,333 at 15 kHz |

The longest steps are with a timed command waiting and a fault record being made at the same time.

**The first merge did not fit.** It was 112 bytes too large. We moved code that rarely runs, for faults and recording, to slower memory.

The first half of program memory matters because the watchdog patch keeps motor control there during a settings save.

## The false stop, and its repair

**Cause.** moteus writes its settings out in blocks of 2,048 bytes. While it formats a block, the main loop does nothing else. Our watchdog took more than 5 ms of silence for a freeze.

Vendor code executed. The whole list was read while the motor held, with a command every millisecond.

| Board and rate | Longest silence, holding | In the most demanding mode | First image, 5 ms limit | New image, 30 ms limit |
|---|---:|---:|---|---|
| n1, 20 kHz | 6.4 ms | 7.8 ms | **stopped, fault 64** | kept holding |
| x1, 15 kHz | 5.5 ms | 6.1 ms | **stopped, fault 64** | kept holding |
| c1, 20 kHz | 6.6 ms | 7.4 ms | **stopped, fault 64** | kept holding |
| c1, 25 kHz | 9.2 ms | 11.8 ms | **stopped, fault 64** | kept holding |
| c1, 30 kHz | 14.0 ms | 23.9 ms, list never finished | **stopped, fault 64** | kept holding |
| c1, 30 kHz, no encoder check | 10.8 ms | 15.6 ms | not run | kept holding |

Stock firmware is silent too, but nothing watches it. We also read the layout and values of every settings and telemetry group, as newer tools do. That needed at most 4.1 ms.

**Why 30 ms.** It is almost twice the longest silence in any setup we would use. The motor is still controlled while the main loop is stuck, but it follows the last command. moteus's own command timeout, 100 ms unless changed, also still works. A joint turning at 3 rad/s goes about 0.08 rad further than with the old limit. The 0.2 ms guard on motor control itself is unchanged.

**[WATCHDOG.md](WATCHDOG.md) had the same fault.** Its separate patch also used 5 ms, and its "no false trips" result used the same short read. *Updated on 2026-12-22:* that patch now uses 30 ms too, and was tested again.

## Can it still talk?

**One message a millisecond.** The first table has the motor in its most demanding mode, 500 messages at random moments.

| Board and rate | Image | Asked for the step count | Also a lease and a clock |
|---|---|---|---|
| n1, 20 kHz | everything | 0 late, slowest 0.19 ms | 0 late, 0.20 ms |
| x1, 15 kHz | everything | 0 late, slowest 0.13 ms | 0 late, 0.16 ms |

With stock firmware and a plain query, none of 500 was late on any of the three boards.

**On c1 it depends on what the motor is doing.** Late replies of 1,000, with a lease, a clock and the step count in each message (stock: a plain question):

| Rate | Image | Holding | Following torque | Trajectory | Field weakening with jerk limits |
| --- | --- | ---: | ---: | ---: | ---: |
| 30 kHz | stock | 0, slowest 0.28 ms | 0, slowest 0.28 ms | 0, slowest 0.32 ms | 0, slowest 0.45 ms |
| 30 kHz | everything | 0, slowest 0.60 ms | 0, slowest 0.59 ms | 0, slowest 0.70 ms | **998** |
| 25 kHz | everything | 0, slowest 0.44 ms | 0, slowest 0.43 ms | 0, slowest 0.31 ms | 0, slowest 0.67 ms |
| 20 kHz | everything | 0, slowest 0.30 ms | 0, slowest 0.30 ms | 0, slowest 0.19 ms | 0, slowest 0.25 ms |
| 30 kHz | no encoder check | 0, slowest 0.26 ms | 0, slowest 0.26 ms | 0, slowest 0.30 ms | 0, slowest 0.71 ms |

**Why.** At 30 kHz the control steps leave the main loop 23% of the time when holding and 16% in the last column. That is 27,000 of the 170,000 cycles in a millisecond, and one such message needs more. Switching the encoder check off in the settings does not help, because it calculates anyway. Our patch should skip that. We have not changed it.

## How many messages a second can c1 take?

Short torque commands, each with a question, 2,000 at each rate. Late means after the next message was due. **Time on the bus wire is not included.**

| Board and rate | Image | 2,000 a second | 3,000 | 4,000 | 4,000, no reply asked |
| --- | --- | ---: | ---: | ---: | ---: |
| c1, 30 kHz | stock | 0% | 4% | 12% | 3% |
| c1, 20 kHz | stock | 0% | 1% | 2% | 0% |
| c1, 30 kHz | everything | 16% | **fails** | **fails** | 46% |
| c1, 25 kHz | everything | 0% | 7% | 31% | 5% |
| c1, 20 kHz | everything | 0% | 2% | 6% | 1% |
| c1, 30 kHz | no encoder check | 5% | 20% | **fails** | 9% |
| n1, 20 kHz | everything | 0% | 2% | 5% | 2% |
| x1, 15 kHz | everything | 0% | 1% | 2% | 0% |

"Fails" means messages arrive faster than they are handled, so the delay keeps growing. The emulator lets them queue without limit. A real chip would lose some.

**Take away:** the full image needs 25 kHz or less for a 0.25 ms loop, and is late least at 20 kHz. Leaving out the encoder check is not enough.

| Way out for c1 | Cost |
|---|---|
| **25 kHz**, up to 2,000 messages a second | Current ripple grows by about a fifth, since it goes as one over the rate. Each control step comes 7 µs later |
| **20 kHz**, for the fewest late commands | Ripple grows by about half. Each step comes 17 µs later. In the finger simulation this cost about 4 points on a hard wall when current noise was high |
| 30 kHz without the encoder check, up to 1,000 messages a second | A frozen or slipped encoder is not noticed by the drive |

The first and the last then passed the save, reflex, recorder and freeze tests on c1. The encoder check is also the least certain addition. With limits high enough for normal use, it caught an encoder frozen at 2 and 7.5 turns per second within 68 ms. It missed one frozen at 0.15.

## Did each part work?

Vendor code executed, with all additions on. c1 at 30 kHz except where stated, n1 at 20 and x1 at 15.

| Test | Result |
|---|---|
| Control code or processor frozen, 35 runs | All six transistors off in 162–199 µs |
| Program error caught by the processor, 10 runs on c1 | Off in 4–30 µs |
| Processor clock stopped, 11 runs | Off in 0.81–1.02 ms |
| Main loop alone frozen, 3 runs | Off in 35–42 ms |
| Settings saved while holding, all boards | Kept holding, no fault, settings still there. Stock c1 dropped the motor with fault 37. **With a 20 ms lease the load falls during the save** ([review](PATCHREVIEW.md), hazard 8). Never save while holding |
| Contact reflex, 60 per board | 60 of 60. New output within 49 µs (c1), 66 µs (n1), 78 µs (x1) |
| Lease of 20 ms | Torque gone after 20.0–20.1 ms, but no fault is reported |
| Recorder | 700 of 700 samples, 300 of them before the fault, read in 234 messages. Speed within 0.10 turns/s and current within 0.12 A of the simulated motor |
| Timed commands, two drives, 120 each | None missed. Both acted within 35 µs of each other on c1 at 25 kHz, 50 on n1 and 75 on x1, about one control step |
| Friction correction, 0.03 Nm of simulated friction | Tracking error falls to a third, 0.019 to 0.006 of a turn. With the friction guessed 20% wrong, to about a half |
| Dead-time correction, 400 ns simulated | Torque ripple falls to between a seventh and a thirteenth. With the blending band set to 0.5 A instead of 0.1, it falls by only 12 to 28% |
| Software update after the watchdog has started | Reaches the maker's loader |

**The step count is new.** [PROTECTION.md](../PROTECTION.md) needs it and moteus had nothing like it. Any reply can now carry it, for 7 more bytes. We stopped only the control steps, 20 times on each board, with the counter as the only addition. The next one or two replies showed the same number, within 1.96 ms. In the full image the watchdog acts first.

**The recorder keeps one record, not several.** At 1 kHz for 700 ms it needs 14,000 of 16,384 bytes. A second fault is only counted until the first record has been read.

**Friction correction makes a held motor move slightly**, by 0.003 to 0.005 of a turn at the motor with our example values. Without it, the motor stayed within 0.00002.

## Is stock behaviour unchanged with everything off?

**The behaviour is the same, but not the timing.** We gave stock and full images the same 0.6 s of commands, load steps and a fault. Modes, faults and reply lengths were identical. Commands took effect later: up to 0.23 ms on c1, 0.05 ms on n1 and 0.02 ms on x1. On c1 that put a freely spinning motor up to 0.006 of a turn behind. An image built without any addition is stock, apart from its build stamp.

On c1, all of the maker's settings kept their names and defaults. Settings saved by stock firmware load in the new image, and the other way round.

## The lower trip level must be a setting, not a patch

The gate driver chip can switch off by itself at a high current. [RESETSTOP.md](RESETSTOP.md) asks for a lower level. **Changing the default in the firmware does that, but the drive then forgets the owner's other saved gate-driver settings.** moteus throws a saved group away when its defaults change. So we supply the level as a settings file, which works with stock firmware too.

| Board | Maker's level | Ours |
|---|---:|---:|
| c1 | 940 mV | 260 mV |
| n1, x1 | 700 mV | 200 mV |

We checked the value written to the driver chip, and that it survives a save and restart. We did not test a real trip.

**Do not load the lower level yet.** *Added on 2026-12-22.* In harsh but healthy simulated work, current passed the earliest trip of the 200 mV level on 173 of 200 x1 machines and on all 200 n1 machines ([current check](CURRENTCHECK.md)). First measure where your board trips.

## The patches

**For the record, not for loading:** the repaired files are in [patch review](PATCHREVIEW.md#what-to-load). They apply in order to moteus `dfd74db`, are under its Apache-2.0 licence, and say that they never ran on hardware. We have not offered them to the maker. That is the owner's decision.

| Patch | Lines added |
|---|---:|
| 1 Watchdog | 378 |
| 2 Step counter | 46 |
| 3 Contact reflex and lease | 164 |
| 4 Recorder | 229 |
| 5 Timed commands | 246 |
| 6 Dead-time correction | 73 |
| 7 Torque and friction correction | 148 |
| 8 Encoder check: **leave out on every board until repaired** | 278 |

The counter is the smallest and is useful alone. We would offer it first, then the watchdog. Files, hand checks and commands are in [studies/image](../../../independent/commercial/studies/image/README.md).

## What the review changed

| Objection | Outcome |
|---|---|
| Listing all settings stops a holding motor | Valid, repeated on all three boards. Limit raised, image rebuilt, old image kept as a failing case |
| 25 kHz or no encoder check does not cure that stop | Valid. They are now only answers to the message rate |
| The c1 overload happens only in the most demanding mode | Valid at 1,000 messages a second. At 2,000 it is late in torque mode too |
| No message rate given for a finger | Valid. Table added |
| Timed commands, friction and dead-time correction never tested together with the rest | Valid. Three tests added |
| Nothing tied the image to the patches | Valid. The source's hash is stored when the image is built, and a test compares it |

**One repair we did not use:** writing the settings in smaller blocks. moteus needs the full 2,048 bytes for the longest layout description, and that code is in the maker's separate library.

## What this does not show

- **Anything about a real drive.** The emulator's timing is a model. With 276 cycles to spare on c1 at 30 kHz, a small error in it matters.
- **That these are the longest possible steps.** They are the longest we saw. The CAN bus, aux-port sensors and other encoder types add work we did not test.
- **c1 between 25 and 30 kHz.**
- **That no other command keeps the main loop away longer.** We tried the ones above and the 13 activities in [WATCHDOG.md](WATCHDOG.md).
- **A 0.25 ms loop over a real bus.** Wire time, the adapter and the helper computer all add delay.
- **Every freeze on every board.** This was a smaller set than in [WATCHDOG.md](WATCHDOG.md). Only c1 got all of them.
- **That a stopped clock is harmless.** In one of 11 runs the outputs froze with the motor powered, and the simulated current reached 259 A before the reset.
- **That a real short trips the lower level**, or that normal current never does.
- **That the maker would accept any of this.**
