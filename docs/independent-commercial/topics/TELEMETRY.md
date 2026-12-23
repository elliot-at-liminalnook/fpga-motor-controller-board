# Can you tell what went wrong with a bought drive?

**In our simulation, usually yes. Keeping a longer stretch of time helped. Sampling faster did not.** An ordinary computer log, 1,000 samples a second for 700 ms, named the right cause in 91% of cases on 40 unseen joints. A 100 ms recording at 2,000 a second named 82%, and at 30,000 a second 83%.

**This is about recorder settings, not bought against custom hardware.** Revision E's 200-sample memory, spread over 700 ms instead of 100, scored 89%. Its board could also stream the same log to the computer. So recording is no reason to build a custom board, and no argument against one.

**The first version of this report got several things wrong**, listed under "What the review changed". One correction favours bought drives. With a tracking limit switched on, a stock moteus notices 68% of the faults by itself.

Written 2026-12-22, 03:29 UTC. We own no motors, drives or boards. Every accuracy figure is our simulation, with the maker's moteus control code running in it.

## Terms

- **Sample rate:** how many times a second values are saved.
- **Window:** how much time around the event is kept.
- **CAN FD:** the two-wire bus these drives use to talk to the computer.
- **Register:** a named value you can ask the drive for, such as speed or temperature.
- **Tracking error:** how far the motor is from where it was told to be.
- **Unseen joint:** a simulated joint whose friction, load, stiffness and sensor errors the classifier never saw while learning.

## What each drive can record today

Revision E asks for 150 samples before an event and 50 after, at 2,000 a second (`docs/rev-e/EVALUATION.md`, pin `e77d0b5`).

| Drive | Recorder inside the drive | Meets 150 + 50 at 2 kHz? | Evidence |
|---|---|---|---|
| VESC | 1,000 samples, 11 values. We got 750 before and 250 after a fault, evenly spaced | Only for a fault VESC itself detects, and only the first | Maker's code run by us |
| ODrive Pro, S1, Micro | 8,000 a second, up to 9 values, 228 ms with nine | Yes if you trigger it. **Not when it triggers itself** | Maker's web page |
| ODrive 3.x, firmware 0.5.6 | One value, starts at the trigger, nothing connected by default | No | Source read |
| moteus, stock | None found | No | Source read |
| moteus, 241 added lines plus shared hooks | 200 samples, two events held, read in 8.7 ms | Yes | Changed firmware in an emulator, by the firmware study |

Catches to know about:

- **VESC keeps only the first fault** until you arm it again. If a fault comes 100 ms after arming, 550 of the 1,000 samples are left over from the previous recording and nothing marks them.
- **To keep what came before an event, VESC waits for the motor to start or for its own fault code.** We found a way round this in the maker's code: tell it to stop sampling, then read the samples one by one. That kept the last 500 ms. The start of the data is not marked, so the reader has to find it. We found no maker document describing this.
- **VESC does not save** the command, speed, raw position reading or supply voltage as such. **We did not test diagnosis with VESC's values, so no accuracy figure here applies to it.** Reading all 1,000 samples takes about 1.2 s on a 1 Mbit/s bus, by calculation.
- **ODrive triggers itself when it goes idle**, with 98% of the window before that moment. That leaves only about 5 ms after it, against the 25 ms Revision E wants. The page also says the feature needs pre-release firmware.
- **A recorder in the drive is lost if the drive loses power.** This applies to Revision E's design too. A log on the computer survives.

## How fast can the computer ask?

We ran the maker's moteus firmware in an emulator and added worst-case wire time. "Command and report" means each drive gets a 32-byte command and answers with 64 bytes, 15 values.

| Drives on one bus | Wire limit, command and report | Wire limit, 24-byte report instead | Maker's published rate, USB adapter |
|---:|---:|---:|---:|
| 1 | 2,381 per second | 2,941 | 1,600 |
| 3 | 943 | 1,220 | 1,000 |
| 4 | 725 | 943 | 870 |

- **Ask for 500 a second, with up to three drives per USB bus for full reports.** In our simulation that diagnosed as well as 1,000.
- **The table counts wire time only.** [Fleet](../FLEET.md) adds the adapter's and the drives' own delay. On a USB adapter, with a fifth of each period spare, it fits 3 drives with full reports at 500 a second, or 4 with short 20-byte ones, and none at 1,000. Use its figures to plan a robot.
- **The drive is not the limit.** The slowest board we ran, the c1, answered every 64-byte request at 4,000 a second. At 5,000 it fell behind.
- **Do not use the built-in stream for this.** It gives at most 100 records a second. Ask for one every 5 ms or faster and it sends none, without an error.
- **Ask for current as a full-precision number.** The two-byte form moves in steps of 0.1 A.

Older VESCs and ODrives use slower classic CAN. At 1 Mbit/s, three message types from four drives fill the wire at about 520 and 620 a second.

## The debug serial port is fast but fragile

moteus can send one record every control cycle, 30,000 a second on the c1. In the emulator one value came through intact at the default 921,600 baud. Three values, the maximum, lost 56% of their bytes there and nothing at 3,000,000 baud. By hand, three values need 7 bytes × 10 bits × 30,000 = 2.1 million baud, so this fits.

This port can send the three separate phase currents, which the register list cannot. But records carry no counter or checksum, and each drive needs its own cable. It is a bench tool, not a robot-wide logger.

## Can the cause be told?

We simulated 12 causes. The program learned on 40 joints and chose its settings on 20. After the review we simulated 40 new joints and scored them once. Those are the figures here, 480 recordings. Guessing would score 8%. "Right repair" counts answers that point to the same kind of fix.

| What was recorded | Right cause | Range, 95% | Right repair |
|---|---:|---:|---:|
| 1 kHz, 6 values, 400 ms | 82% | 79–85% | 87% |
| 1 kHz, 10 values, 400 ms | 87% | 84–90% | 93% |
| **1 kHz, 10 values, 700 ms** | **91%** | 89–93% | **97%** |
| 700 Hz, 700 ms | 90% | 88–92% | 95% |
| 500 Hz, 700 ms | 92% | 90–94% | 96% |
| 2 kHz, 100 ms: Revision E's recorder setting | 82% | 79–85% | 89% |
| The same 200 samples over 700 ms | 89% | 87–92% | 97% |
| 30 kHz, 100 ms | 83% | 80–86% | 89% |
| 30 kHz, 700 ms, plus raw phase currents | 88% | 85–91% | 95% |

The computer log uses ten drive values: position, speed, torque, supply voltage, mode, fault code, and the two current and two voltage parts. It also knows the command. The first six are the basic set.

- **Longer helped by roughly 3 to 10 points.** Going from 2 kHz for 100 ms to 1 kHz for 700 ms gained 9.6 points, range 6.9 to 12.1. The size depends on when the recording starts, whether the drive has its tracking limit on, and which program diagnoses. The lowest of eight such comparisons was 3.3 points, and its range included zero.
- **Faster did not.** Going from 2 to 30 kHz gained 1.3 points, range −0.4 to +3.1. A second program lost 3.5.
- **The four extra values helped** by 4.8 points, range 2.3 to 7.3.

**Part of the length effect comes from how we pressed the button.** When no alarm fired, we recorded 150 ms after the fault. A 100 ms window then misses the start of the fault. That happened in 211 of 440 fault recordings, counting late alarms. Pressing within 75 ms instead cut the gain to 6.9 points. For faults an alarm did notice, it was 5.7.

### It also blames healthy joints

The 1 kHz, 700 ms log blamed 7 of 80 healthy joints for a fault: 2 of the new 40 and 5 of the first 40. The reviewer's rerun on the first 40, with different random timing, blamed 9. The 2 kHz, 100 ms recording blamed 17 of 80.

Suppose 1 in 20 recordings holds a real fault. Then 1,000 recordings give about 45 rightly named faults and 48 to 119 false ones. **Treat its answer as a hint about where to look.**

## Switch the drive's own tracking limit on

moteus can switch itself off with fault 49 when tracking error passes a limit, `servo.fault_position_error`. **The motor then lets go. It does not hold, so a loaded joint without a working brake falls.** The limit is off as shipped. Our [protection study](../PROTECTION.md) recommends it. The first version of this report left it off and called the fault code nearly useless.

With the limit at 1.3 times each joint's own healthy error, on the same 40 new joints:

- The drive noticed 301 of 440 faults. With the limit off it was 40, all lost supply.
- It stopped none of the 40 healthy joints. That is a gentle test, because each limit came from the same motion.
- **It says something is wrong, not what.** Fault 49 covers nine causes. The code alone named the right cause 25% of the time.
- **It works only when the drive runs its own position control.** In current mode the same limit catches nothing ([fault comparison](../../../independent/commercial/replication/stock-faults/COMPARE.md)). A robot that sends only torque commands needs its own check.
- **It was set for one moving joint, not for walking.** A loaded walking leg leaves its plan further. With the package's limit only 5 of 12 simulated walks finished ([walking study](STEPPING.md)). *Added on 2026-12-22.*
- It noticed 2 of 80 bad current readings.
- It gives a recorder in the drive something to start on.

## Which causes were hard

New joints, 40 recordings of each cause:

| Cause | 2 kHz, 100 ms | 1 kHz, 700 ms | 30 kHz, 700 ms + phase currents |
|---|---:|---:|---:|
| Open motor wire, lost supply, frozen encoder | 100% | 100% | 100% |
| Slipped encoder magnet | 100% | 100% | 95% |
| Bursts of bad encoder readings | 98% | 100% | 100% |
| Current reading stuck | 95% | 100% | 100% |
| One current reading mis-scaled | 83% | 85% | 100% |
| Joint hits a stop | 80% | 93% | 90% |
| Someone pushes it | 38% | 70% | 63% |
| Drag at the output | 65% | 78% | 55% |
| Drag at the motor | 48% | 75% | 63% |
| Nothing wrong | 75% | 95% | 93% |

**Bad current sensing is quiet.** A simple alarm on tracking error, current and supply voltage noticed 1 of 80. We recorded these at a known time, which a real robot could not do. Raw phase currents identified all 80 with a 400 ms or longer window, even at 1 kHz. They did not help much elsewhere. The cheap fix is a check in the drive's firmware that the three currents add to zero. We have written one, as part of the [encoder and current checks](../FIRMWARE.md) (fault 61, off until `sum_limit_A` is set). It has run only in an emulator, and the [safety review](PATCHREVIEW.md) says to leave that patch out until another fault in it is repaired. *Corrected on 2026-12-23:* we had said that nobody had written it.

**Where the drag is** remains the main mix-up: 15 of 80 swapped. A 14-bit encoder on the output did not help (−1.0 points, range −2.7 to +0.6).

## What a recording alone cannot settle

A ratio near 1 means two causes differ by no more than sensor noise at 30 kHz. One simulated joint each.

| Pair | Difference ÷ noise | What settles it |
|---|---:|---|
| Drag at the output, or a steady push against the motion | 1.1 moving one way, 434 after reversing | Reverse the joint. No sensor needed |
| All currents read 10% high, or a new payload and winding temperature | 18 at the closest of 18 payloads tried | An earlier recording of that joint |
| All currents read 10% high, or every torque, inertia, friction and gear stiffness 10% larger | 0.7 | Needs a torque reference, but no single real change does this |
| Drag before or after the gears | 37 on a known joint | An earlier recording might. Not tested |

The first version called the third row "a heavier load with a cooler winding". That was wrong.

**An earlier healthy recording is what makes a current-scale error visible.** We tested it on the 40 new joints. Guessing scores 50%.

| All currents 10% high, or… | Recording alone | With an earlier healthy recording |
|---|---:|---:|
| nothing wrong | 75% (68–83) | 100% |
| new payload and winding temperature | 78% (70–85) | 95% (90–99) |
| the same, and friction changed by −30% to +40% | 73% (65–80) | 98% (94–100) |

If the reading was wrong from the first day, there is no good earlier recording. Then you need a known weight, torque sensor or separate current meter.

## What to do, starting from nothing

| Step | Cost | Why |
|---|---:|---|
| Log every reply on the computer, always, and keep at least 700 ms around any event | $0 | Longer windows helped most |
| One mjcanfd USB adapter per bus | $39 | Price from the fleet study |
| Ask for the two current and two voltage parts, not only the default set | $0 | About +5 points |
| Set `servo.fault_position_error` for each joint, **once the joint has a working brake or carries no load** | $0 | Drive notices 68% of the faults instead of 9%, in position control only. When it trips, the motor lets go |
| Save one healthy recording per joint | $0 | Exposes a wrong current scale. May help with drag, untested |
| Move the joint both ways after an odd event | $0 | Separates a steady push from drag |
| 3.3 V USB serial cable for bench work, such as FTDI C232HD-DDHSP-0 | about $26 | Old catalogue price seen in a search index. Check the speed before buying |
| Add the firmware recorder and phase-current check to moteus | Your time | Both are written and have run in our emulator only. Leave the phase-current check out until its patch is repaired ([review](PATCHREVIEW.md)). The separate [current check](CURRENTCHECK.md) looks for too much current, not for three phases that do not add up |

A moteus-r4.11 is about $94 for one, from the market study's search-index price.

**For Revision E:** keep the 200-sample memory but consider recording more slowly over a longer time, or streaming a log at 500 to 1,000 a second. Its evaluation plan already has a 48-byte state message per joint at 1 kHz. Raw phase currents are worth adding only to catch current-sensor faults. Its recorder requirement also asks for things we did not compare here: active settings, the reason power was allowed, a protected first event and counted losses (need E24).

## What the review changed

| Objection | Our check | Result |
|---|---|---|
| Short windows were aimed past the fault | Confirmed: 224 of 440 on the first joints, 142 of them hand-triggered | Gain now given as 3 to 10 points |
| We compared settings, not hardware | Confirmed | Headline changed |
| "Heavier load, cooler winding" was a different case | Confirmed: 18 times noise, not 0.7 | Withdrawn, and tested across 80 joints |
| Fault code tested with the limit off | Confirmed | Rerun on 100 joints |
| VESC claim too broad | Mostly confirmed. "No way for the computer to stop it and keep the past" is wrong: the maker's code allows it, as above | Reworded, with a test |
| No false-blame rate | Confirmed | Added |
| "16 values" | Confirmed. The classifier uses 10, and the reply holds 15 | Corrected |
| 500 to 700 a second untested | Confirmed | Tested |

## Failures kept

- Our first polling run counted one test's late replies as the next test's answers. A test now fails if that returns.
- Our first serial test had stopped the motor with a "settings changed" fault, so its processor-time figures were wrong.
- We chose 700 ms after seeing development joints score low at 100 and 400 ms.
- The first 40 test joints were scored many times during the review. Their figures are kept under `first`, and the 91% and 81% first published still come out. Here we quote the new joints, under `fresh`, unless a line says otherwise.

## Reproduce

From `independent/commercial`. Results are in `studies/telemetry/results/`.

```
studies/telemetry/probe/build.sh && studies/telemetry/probe/run.sh      # rates.jsonl
bin/light python3 -B -m studies.telemetry.rates                         # rates.json
bin/light python3 -B -m studies.telemetry.vesc_scope                    # vesc_scope.json
bin/heavy python3 -B -m studies.telemetry.twins                         # twins.json
bin/heavy python3 -B -m studies.telemetry.faults development 40 selection 20 confirmation 40 confirmation@40 40
bin/heavy python3 -B -m studies.telemetry.faults limit:confirmation@40 40 limit:selection 20 limit:development 40
QTHREADS=1 bin/heavy python3 -B -m studies.telemetry.diagnose           # diagnosis.json
bin/light python3 -B -m unittest tests.test_telemetry
```

The fault runs take over an hour on a busy machine and 6 GB of untracked disk. ODrive facts are in `documented.json`, from its [odrivetool page](https://docs.odriverobotics.com/v/latest/interfaces/odrivetool.html), read 2026-12-21. The moteus recorder numbers are in `firmware/results/function.jsonl`.

Source lines, under `vendor/`: VESC recorder `bldc/motor/mc_interface.c:109-122`, `1518-1542` and `2060-2230`. moteus registers `moteus/fw/moteus_controller.cc:234-378`, stream limit `mjlib/mjlib/micro/telemetry_manager.cc:33`, debug port `moteus/fw/bldc_servo.cc:1116-1254`, tracking limit `moteus/fw/bldc_servo_control.h:1365-1371`, off by default `moteus/fw/bldc_servo_structs.h:574`. ODrive `ODrive/Firmware/MotorControl/oscilloscope.cpp`.

## What this does not show

- **How a real joint would score.** One motor type, one 9:1 gearbox and one kind of motion. Test joints came from the same recipe as training joints, so a real joint would probably score lower.
- **How often each fault happens.** Fault sizes and joint spreads are our estimates. Each case had one fault, and all were equally common.
- **Diagnosis on VESC, ODrive or Revision E.** Only moteus control code was run for the accuracy figures. ODrive's current firmware is closed, so its recorder is the maker's claim.
- **What an engineer would conclude.** Two small programs did the diagnosing.
- **Lost messages, bus electronics or adapter delay.** Wire times are calculated.
- **Whether the tracking limit suits other motions.** We set it from one motion per joint, and sent no speed command, which makes healthy error large. We did not test the speed-error limit.
- **Whether an earlier recording still helps after months.** We changed payload, winding resistance and friction, not temperature, gear wear or magnets. Wrong settings and firmware bugs were not tested either.
