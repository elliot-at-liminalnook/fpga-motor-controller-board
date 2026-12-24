# Blind check: command-to-torque delay on CAN FD

Written 2026-12-23 from outside sources and hand arithmetic only. No project page was opened, so agreement with one is independent and disagreement is worth checking. Nothing here was measured by us.

## Answer

The delay has two parts. **Dead time** runs from the moment the control program hands over a command until the drive starts to change its voltage. **Current rise** is the time the winding current then needs. Torque follows winding current. Gearbox stretch and backlash are not included.

| Drives on one bus | Dead time, average drive | Time to 90 % torque, average drive | Likely range to 90 % | Worst case to 90 %, no lost frame | Same, counted from an event just after a cycle began |
|---|---|---|---|---|---|
| 3 | 0.4 ms | **2.3 ms** | 2.0 to 3.3 ms | 3.3 ms | 4.4 ms |
| 6 | 0.6 ms | **2.4 ms** | 2.0 to 4.0 ms | 4.0 ms | 5.8 ms |
| 12 | 0.9 ms | **2.8 ms** | 2.0 to 5.5 ms | 5.5 ms | 8.7 ms |

All values are estimates. They assume 32-byte commands, 24-byte replies, a 200 Hz current loop and a real-time Linux host.

- With few drives, the current loop setting matters more than the bus. At 200 Hz it takes 1.8 ms to reach 90 %. At 100 Hz it takes 3.7 ms, which adds 1.8 ms to every column.
- With 12 drives, the bus matters about as much as the current loop. Splitting 12 drives over four buses returns the bus part to the 3-drive row.
- A broken cable is a different case. The firmware default lets a drive keep its last command for **100 ms**.
- An ordinary Linux host can add more than 9 ms on its own.

**How sure:** high for frame times and cycle rate. Medium for dead time. Medium for current rise, because it depends on a setting. Low for the worst case, because nobody has published the drive's own processing time.

## Arithmetic

### 1. One frame

CAN FD sends the address part at 1 Mbit/s and the data part at 5 Mbit/s [1]. **Stuff bits** are extra bits the bus inserts to keep receivers in step, so a frame has a shortest and a longest time.

Shortest, long address, more than 16 data bytes (field sizes from [2]):

- Slow bits: 36 up to the rate switch, plus 13 at the end = 49 bits = 49 us.
- Fast bits: 5 + 8 x bytes + 32 for the check field, at 0.2 us each.

Longest: 57 slow bits + (39 + 10 x bytes) fast bits, equation 15 of [3].

| Frame | Data bytes | Shortest | Longest |
|---|---|---|---|
| Default position and velocity command with query | 19, padded to 20 | 88 us | 105 us |
| Default reply | 22, padded to 24 | 95 us | 113 us |
| Command with torque and both gain scales, with query | 32 | 108 us | 129 us |
| Largest frame | 64 | 159 us | 193 us |

Byte counts come from the default formats [4] and header sizes [5]:

- Default command: 3 (mode) + 2 + 8 (two floats) + 6 (query) = 19.
- Torque command: 3 + 3 + 20 (five floats) + 6 = 32.
- Reply: 3 + 2 + 12 (three floats) + 2 + 3 = 22.

### 2. Waiting for the bus

Mid values are 118 us per command and 104 us per reply.

- **Commands go first.** Drive number k waits k x 118 us. The average drive waits 236 us of 3, 413 us of 6, or 767 us of 12. The last drive waits 354, 708 or 1416 us.
- **Replies cut in.** The last drive waits N x 128.8 + (N - 1) x 112.8 us. That is 612 us for 3, 1337 us for 6 and 2787 us for 12.

Which one happens depends on addresses, because the lowest address wins the bus. Commands use 0x8000 plus the drive number, and replies use the drive number times 0x100 [1]. If replies up to 0x7ff use the short address format, commands beat replies from drives 1 to 7 and lose to replies from drives 8 and up. This is our inference and is untested.

### 3. Fixed steps

| Step | Typical | Worst used | Basis |
|---|---|---|---|
| Host wake-up | in the next row | 224 us | Measured on a Raspberry Pi 5, real-time kernel, under stress [6] |
| Host software and adapter | 100 us | 250 us | Estimate |
| A frame already on the bus | 0 | 193 us | Longest 64-byte frame |
| Drive reads and parses the frame | 30 us | 100 us | Estimate, unpublished |
| Wait for the next control step at 30 kHz | 17 us | 33 us | 1 / 30 000 s = 33.3 us |
| New voltage takes effect | 33 us | 33 us | Allowance of one period; register timing unverified |
| **Sum** | **180 us** | **about 834 us** | |

Dead time, average drive: 236 + 180 = 416 us; 413 + 180 = 593 us; 767 + 180 = 947 us.
Dead time, worst: 612 + 834 = 1446 us; 1337 + 834 = 2171 us; 2787 + 834 = 3621 us.

### 4. Current rise

The firmware sets its gains from motor resistance, inductance and a bandwidth in Hz [7]. This gives a first-order response [8].

- Time constant = 1 / (2 pi x 200 Hz) = 0.80 ms. Time to 90 % = 2.3 x 0.80 = 1.83 ms.
- At 100 Hz: 1.59 ms and 3.66 ms.
- At the 1 kHz ceiling for a 30 kHz drive [9]: 0.16 ms and 0.37 ms.
- The firmware also limits the current request to 10 000 A/s by default [10]. At 200 Hz this starts to slow steps above about 10 000 / 1257 = 8 A.
- Too little supply voltage at speed would slow the rise further. That is not included.

### 5. Waiting for the next cycle

An event just after a cycle starts waits for the next one. The shortest cycle is N x (command + reply) plus about 380 us of host overhead. Using the longest frames, that is 1.1 ms for 3, 1.8 ms for 6 and 3.3 ms for 12.

## Check against published measurements

mjbots measured full command-and-reply cycles on one bus with its USB adapter [11]: 1000 Hz with 3 drives, 630 Hz with 6 and 410 Hz with 10.

- From 3 to 10 drives the cycle grows from 1000 to 2439 us, so each drive adds 1439 / 7 = 206 us.
- Our default command plus reply is 183 to 218 us. The measurement falls inside.
- The rest is 1000 - 3 x 206 = 382 us of fixed overhead. That is the source of the 380 us above.
- Test at 6 drives: 382 + 6 x 206 = 1618 us, or 618 Hz. The measured value is 630 Hz.
- Extended to 12 drives: 2854 us, or about 350 Hz. This is an extrapolation.

These are round trips. They check the bus arithmetic, not the time to torque.

mjbots also measured 740 us for 12 servos plus a motion sensor on a multi-bus board [12]. The post does not state how many servos were on each bus. It must not be read as 12 drives on one bus.

## Findings

| Claim | Value and conditions | Source | Type | Confidence |
|---|---|---|---|---|
| One drive takes about 0.2 ms of bus time per cycle | 206 us, default formats, one bus | [11], slope by hand | Measured by maker | High: arithmetic and measurement agree |
| Twelve drives on one bus cannot run at 1 kHz with replies | About 350 Hz | [11], extrapolated | Estimate | High |
| Calibration sets a 200 Hz current loop unless told otherwise | 200 Hz, capped at control rate / 30 | [13] | Code reading | Medium: a 2021 post says 100 Hz [8], and the firmware fallback is 100 Hz [10] |
| A command reaches the motor loop after the frame is parsed, on a pass of the main program loop | No time stated | [14] | Code reading | Medium: read through a page summariser |
| A silent bus leaves the last command active | 0.1 s by default, adjustable per command | [10], [15] | Code reading and maker's documentation | High for the value; medium for the action afterwards |
| The USB adapter may hold an unsent frame before dropping it | 50 ms by default | [11] | Maker's specification | High |
| Ordinary Linux can stall the sender | 9424 us worst under stress, normal scheduling | [6] | Measured | High for that computer; medium elsewhere |

Project file affected: not named, because this role may not open project pages.

## Faults, kept apart from normal delay

- **One damaged frame:** up to 31 bits of error signal plus a resend [3]. For a 32-byte command, 31 + 129 = 160 us. Resending is enabled in the drive firmware [16].
- **One lost command:** one more cycle, about 1.1 to 3.3 ms.
- **Host or cable lost:** up to 100 ms of the old command at the default setting. A shorter limit can be sent with each command [15].
- **Late old command:** a frame held in the adapter could arrive up to about 50 ms late.

A stop function should not depend on this path.

## What was not found

- No published time from command to measured torque for this drive. Six web searches covered reply latency, torque step response and actuator delay on legged robots.
- No published processing time inside the drive. The two estimates in section 3 fill that place and are labelled as such.
- A maker's post reports oscilloscope checks of a 4 A step close to the target bandwidth, but its text gives no rise times [8].

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** how long from handing over a command to 63 % and 90 % of winding current?
- **Why it matters:** with few drives, the two estimated steps are the least certain part of dead time.
- **Method:** fix the rotor of an unloaded bench motor. Raise a spare host pin when the command is handed over. Record that pin, the bus and one phase current on an oscilloscope. Repeat with 1, 3, 6 and 12 drives answering, at least 10 000 commands each. Repeat at 100, 200 and 400 Hz current-loop settings.
- **Expected by hand:** 200 Hz, 3 drives, average drive: starts at 0.4 ms, 63 % at 1.2 ms, 90 % at 2.3 ms.
- **Would change our minds:** dead time above 1.5 ms with 3 drives, or current rise more than 30 % away from the first-order value.
- **Load:** hardware. **Priority:** high before any balance or contact control is designed; low for slow motion.

## Sources opened

Web pages were read through a summarising tool, so exact code lines should be rechecked before being relied on. Papers [3] and [6] were read as text.

1. moteus CAN protocol: https://raw.githubusercontent.com/mjbots/moteus/main/docs/protocol/can.md
2. Linux CAN frame lengths: https://android.googlesource.com/kernel/common.git/+/76541556a9a3540/include/linux/can/length.h
3. Ikumapayi and others, schedulability of CAN and CAN FD authentication, equations 9 and 15: https://par.nsf.gov/servlets/purl/10498715
4. Default formats: https://raw.githubusercontent.com/mjbots/moteus/main/lib/cpp/mjbots/moteus/moteus_protocol.h
5. Header sizes: https://raw.githubusercontent.com/mjbots/moteus/main/lib/cpp/mjbots/moteus/moteus_multiplex.h
6. Flight control scheduling on a Raspberry Pi 5, table 4 and section 6.1: https://arxiv.org/pdf/2604.19275
7. Current loop: https://raw.githubusercontent.com/mjbots/moteus/main/fw/bldc_servo_control.h and https://raw.githubusercontent.com/mjbots/moteus/main/fw/simple_pi.h
8. Current loop tuning, 2021: https://blog.mjbots.com/2021/04/13/auto-tuning-current-control-loops/
9. Default bandwidths, 2024: https://blog.mjbots.com/2024/01/16/default-bandwidths-for-moteus/
10. Firmware defaults: https://raw.githubusercontent.com/mjbots/moteus/main/fw/bldc_servo_structs.h
11. USB adapter benchmark, 2025: https://blog.mjbots.com/2025/09/25/improved-performance-for-mjcanfd-usb-1x/
12. Multi-bus board measurement, 2020: https://blog.mjbots.com/2020/06/26/measuring-the-pi3hat-r4-2-performance/
13. Calibration tool: https://raw.githubusercontent.com/mjbots/moteus/main/lib/python/moteus/moteus_tool.py
14. Command hand-over: https://raw.githubusercontent.com/mjbots/moteus/main/fw/moteus_controller.cc, https://raw.githubusercontent.com/mjbots/moteus/main/fw/bldc_servo.cc and https://raw.githubusercontent.com/mjbots/moteus/main/fw/fdcan_micro_server.h
15. Registers and settings: https://raw.githubusercontent.com/mjbots/moteus/main/docs/protocol/registers.md and https://raw.githubusercontent.com/mjbots/moteus/main/docs/reference/configuration.md
16. Main program: https://raw.githubusercontent.com/mjbots/moteus/main/fw/moteus.cc

Also opened for background: the 2024 command-rate post (https://blog.mjbots.com/2024/05/16/optimizing-moteus-command-rate/), the multi-bus board driver (https://raw.githubusercontent.com/mjbots/pi3hat/master/lib/cpp/mjbots/pi3hat/pi3hat.h and pi3hat.cc), the frame parser (https://raw.githubusercontent.com/mjbots/mjlib/master/mjlib/multiplex/micro_server.cc), the bit-timing page (https://mjbots.github.io/moteus/integration/can-fd) and a Linux latency article (https://bootlin.com/blog/linux-real-time-performance-enabling-preempt_rt-and-investigating-latency-spikes/).
