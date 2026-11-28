# An FPGA on the channel board, with USB-C for a Raspberry Pi or ESP32

A study, 2026-11-27. Nothing here is designed or decided: it lists the
choices for the owner. It follows the owner's question: could each
channel carry its own FPGA, so that PWM, the current loop and
protection are handled at once, with a USB-C connector so a Raspberry
Pi or an ESP32 can send higher-level commands? It builds on
decisions.md entry 26 (one serial link per channel to a small logic
chip on the channel).

The datasheets and notes were read from the makers' and projects' own
sites into a scratch folder; they are not stored in the project. Page
numbers are PDF pages.

| Short name | Document |
|---|---|
| UP-DS | Lattice iCE40 UltraPlus datasheet, FPGA-DS-02008 v2.4 |
| CFG-TN | Lattice iCE40 Programming and Configuration, FPGA-TN-02001 v3.5 |
| HW-TN | Lattice iCE40 Hardware Checklist, FPGA-TN-02006 |
| HX-DS | Lattice iCE40 LP/HX datasheet, FPGA-DS-02029 |
| ECP5-DS | Lattice ECP5 datasheet, FPGA-DS-02012 v3.4 |
| ISO | TI ISO776x, SLLSER1H (as in board/datasheet-log.md) |
| DRV | TI DRV8353, SLVSDY6A (as in board/datasheet-log.md) |
| RP-DS | Raspberry Pi RP2040 datasheet |
| RP-HW | Raspberry Pi "Hardware design with RP2040" |
| CH340 | WCH CH340 datasheet V3D |
| TUSB320 | TI TUSB320, SLLSEN9F |

## What to take away

- **The safest open-source FPGA is a Lattice iCE40.** Its tools
  (Yosys, nextpnr-ice40, IceStorm) are the oldest fully open flow, and
  all are in Ubuntu's archive.
- **The iCE40UP5K in a 48-pin QFN just fits one channel:** 39 usable
  pins against about 34 needed, 8 hardware multipliers. Whether a
  current loop fits in its 5,280 logic cells is **not checked**; a trial
  synthesis would settle it. Fallback: the ECP5 LFE5U-25F in a 144-pin
  TQFP (about five times the logic, one more supply rail).
- **Put the FPGA on the battery side of the isolation barrier.** The 16
  fast signals crossing it today become about 6 to 8 slow ones, and the
  converters' SPI is no longer held to about 8 MHz by the isolators.
- **Handle USB with an RP2040 microcontroller** on a small isolated
  island powered from the Pi's USB. It can also load the FPGA's design
  at every power-up, so an update is one file dragged onto a USB drive.
- **One safety issue must be designed in.** While an iCE40 loads, its
  pins are pulled high inside the chip (CFG-TN p.9; up to 128 µA, UP-DS
  p.32). Today's 10 kΩ pull-downs would let a pin sit at 1.28 V, and the
  gate driver reads low only below 0.8 V (DRV p.12). Pull-downs of
  4.7 kΩ or less, or an enable held off until the FPGA reports it has
  loaded, are needed.

## 1. FPGA families with an open flow

From each project's own pages (read 2026-11-27):
[nextpnr](https://github.com/YosysHQ/nextpnr),
[IceStorm](https://prjicestorm.readthedocs.io/en/latest/overview.html),
[Trellis](https://github.com/YosysHQ/prjtrellis) and its
[device list](https://raw.githubusercontent.com/YosysHQ/prjtrellis/master/devices.json),
[Apicula](https://github.com/YosysHQ/apicula). Package versions are from
`apt-cache policy` on this machine.

| Family | Status | Devices named | In Ubuntu |
|---|---|---|---|
| Lattice iCE40 | IceStorm: "pretty confident" the 1K and 8K are completely documented; UltraPlus supported, including DSPs, oscillators and SPRAM | HX1K, HX4K, HX8K, LP parts, UP5K (SG48 QFN) | fpga-icestorm, nextpnr-ice40 0.9, yosys 0.52 |
| Lattice ECP5 | Trellis: "supports all ECP5 devices" | LFE5U-12F, -25F, -45F in TQFP144 as well as BGAs | nextpnr-ecp5 0.9 |
| Gowin | Apicula names supported boards, including the GW5A-25 on the owner's Tang Primer 25K; larger parts are work in progress | as listed | nextpnr-himbaechel, python3-apycula 0.29 |
| Nexus, MachXO2, Xilinx 7-series, Cyclone V | marked experimental or alpha by nextpnr | | |

Gowin's own datasheets need a login and were not read, so any Gowin pin
or rating would be unverified under the project's rules.

## 2. Candidate parts

Pins one channel needs, FPGA on the battery side: six switch commands,
enable and fault (8); SPI to the driver and both converters with three
chip selects (6); two filter controls (2); two encoders of 3 wires (6);
limit switch and holding brake (2); link to the USB chip (4); clock and
stop line (2); three lights (3). **About 34.**

| | iCE40UP5K-SG48I (first choice) | LFE5U-25F, TQFP144 (fallback) |
|---|---|---|
| Package | 48-pin QFN, 7 × 7 mm, 0.5 mm pitch; centre pad to ground (UP-DS p.9, p.42) | 144-pin TQFP, 20 × 20 mm (ECP5-DS p.12) |
| Logic | 5,280 cells, 8 multiply-accumulate blocks, 120 kbit block memory plus 1 Mbit single-port (UP-DS p.9) | 24k LUTs, 28 multipliers 18 × 18, 1,008 kbit (ECP5-DS p.12) |
| Pins | 39 (UP-DS p.9, p.42) | 98 (ECP5-DS p.12) |
| Core supply | 1.14 to 1.26 V (UP-DS p.29); PLL supply 1.2 V through 100 Ω with 4.7 µF and 100 nF (HW-TN p.8) | 1.045 to 1.155 V (ECP5-DS p.51) |
| Other rails | Pin banks 1.2 to 3.46 V; VPP_2V5 2.30 to 3.46 V, may be tied to 3.3 V (UP-DS p.29) | VCCAUX 2.375 to 2.625 V: one more regulator (ECP5-DS p.51) |
| Power-up order | Core and PLL, then the configuration bank, then VPP_2V5 (UP-DS p.30) | Configuration bank not last unless PROGRAMN or INITN held low (ECP5-DS p.52) |
| Loading its design | External SPI flash, or fed over SPI by another chip (UP-DS p.28); file 104,161 bytes (CFG-TN p.21) | SPI flash or JTAG (ECP5-DS p.12, p.49) |
| Clock | Built-in 48 MHz oscillator, only ±20 % (UP-DS p.34): an external oscillator is wanted for PWM timing | Built-in oscillator for start-up (ECP5-DS p.50) |
| Running current | Not given; points to Lattice's own calculator. **Unverified** | not read |

Stock and price at JLCPCB, PCBWay or MacroFab: not read for any part.

## 3. Which side of the isolation barrier

The barrier is the 3 mm gap with no copper (decisions.md, 16). Each
ISO776x carries six signals, up to 100 Mbit/s (ISO p.7), with up to
18.5 ns delay at 3.3 V (ISO p.20), rated 5,000 V RMS for a minute and
1,500 V RMS working in the wide SOIC (ISO p.9). The "F" parts' outputs go
low when their sending side loses power (ISO p.1).

| | A. FPGA on the battery side, USB isolated | B. FPGA on the logic side, today's isolators kept |
|---|---|---|
| FPGA supplies | 3.3 V from the driver's own regulator (350 mA, DRV p.3) plus a 1.2 V regulator | Its own 3.3 V and 1.2 V from USB or the cable |
| Signals across | About 6 to 8, all slow: one ISO7762 plus a channel for the stop line | 16, as today, three isolators |
| SPI to the converters | Direct | About 8 MHz at most (firmware-notes.md, section 5) |
| USB ground | An island powered by the Pi's USB 5 V | The FPGA's ground, already isolated |
| With the logic side dead | The FPGA can keep the motor safe alone, if it has its own flash and a watchdog | Channel dead; the F isolators turn every switch off (decisions.md, 5) |

Option A is what decision 26 asked for. It needs: the stop line taken to
the driver's enable directly through a gate on the battery side, not
through the FPGA; and the pins held low while the FPGA loads (see the
take-away).

## 4. USB-C to a Raspberry Pi or ESP32

| Route | Parts | Software | Note |
|---|---|---|---|
| a. USB-to-serial bridge | WCH CH340C or CH340K, no crystal, up to 2 Mbit/s (CH340 p.1–2) | Linux's `ch341` driver | Simplest |
| **b. RP2040** (recommended) | QFN-56 7 × 7 mm with full-speed USB (RP-DS p.10, p.13); needs a QSPI flash and a 12 MHz crystal (RP-HW p.10–11) | pico-sdk (BSD-3), TinyUSB (MIT); appears as a standard serial port; its boot loader takes a UF2 file (RP-DS p.10) | Can also load the FPGA |
| c. USB inside the FPGA | [tinyfpga_bx_usbserial](https://github.com/davidthings/tinyfpga_bx_usbserial) (Apache-2.0) took 1,093 cells and every clock network on an HX8K | | A fifth of a UP5K, all 8 clock networks; USB wires would cross the barrier. Not advised |
| d. No USB | UART, SPI or CAN through the isolator | | An ESP32-S3 has a CAN controller but no transceiver ([Espressif TWAI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/twai.html)) |

USB full-speed schedules in frames of about 1 ms: **from memory, the USB
specification was not read.** That delay touches only the higher-level
commands; PWM, the current loop and protection stay in the FPGA.

The connector, for a device that draws no power: each CC pin pulled to
ground through Rd, 5.1 kΩ typical (TUSB320 p.6, figure 7-2 p.10; TI
SLYY109B). The two D+ pairs and the two D− pairs may be joined
(SLYY109B). The USB Type-C specification itself was not read; no ESD
part was chosen.

## 5. Loading and updating the FPGA

- The iCE40 has no JTAG port in the documents read; it loads over SPI.
- **Choice 1 (recommended first):** the RP2040 loads the FPGA at every
  power-up: CRESET_B low at least 200 ns with the select line low, wait
  at least 1,200 µs, send the file (CFG-TN p.30). The four SPI pins are
  ordinary pins afterwards (CFG-TN p.9, p.30), so they carry the link
  too. 104 kB at 10 MHz is about 83 ms, by hand. The cost: the channel
  cannot run without the logic side powered.
- **Choice 2:** the FPGA keeps its own flash and can hold up to four
  designs, with a safe fallback (CFG-TN p.21–27). Updating it needs a
  writer across the barrier.
- **Programmer:** [openFPGALoader](https://trabucayre.github.io/openFPGALoader/compatibility/fpga.html)
  (Apache-2.0, Ubuntu 0.13.1) supports iCE40 HX1K/4K/8K and UP5K through
  their flash, ECP5 -12 to -85, and Gowin GW1N, GW2A and GW5A.

## 6. Rough cost on the channel board

Nothing is laid out; these are estimates.

| | Parts | Area |
|---|---|---|
| Removed: three wide-SOIC isolators and their capacitors, the 20-pin header, 7 pull-downs | about −17 | about −490 mm² |
| Added, battery side: FPGA, 1.2 V regulator, PLL filter, oscillator, about 10 decoupling capacitors, stronger pull-downs, reset pull-up, enable gate | about +25 | about +250 mm² |
| Added, USB island: USB-C connector, ESD part, 2 × 5.1 kΩ, RP2040, flash, crystal, 3.3 V regulator, about 12 capacitors, UART header | about +30 | about +400 mm² |
| Added isolators: one or two | | +120 to 240 mm² |
| **Net** | **about +40 parts** | **about +300 to 500 mm²** |

Since the D2PAK change the channel has a strip about 60 × 13 mm with
no parts, along the bottom edge right of the fifth bulk capacitor
(x 70 to 130 mm), which may hold part of this. Not measured, read off
the board picture.

The smaller DBQ isolator package is a weaker barrier: 3,000 V RMS and
3.7 mm creepage against 5,000 V RMS and 8 mm for the wide SOIC (ISO p.1,
p.9).

## 7. Decisions that are the owner's

1. Which side of the barrier: A (recommended) or B.
2. Which FPGA: the iCE40UP5K after a trial synthesis, or the ECP5-25.
3. Which USB route: the RP2040 (recommended), a CH340 bridge, or UART only.
4. Where the FPGA's design lives: loaded by the RP2040 at every power-up,
   or its own flash, so it can run without the logic side.
5. Where the logic side's power comes from: the Pi's USB alone, or also
   the cable.
6. How several channels on an appendage reach the computer: one USB link
   each, a hub, or CAN. This also decides whether decision 26's central
   FPGA board is still needed.
7. Whether to run the trial synthesis now (exploratory, no permission
   needed).

## What this does not cover

- Gowin's datasheets (login needed), the FPGA's running current, the
  USB specification's timing and clock tolerance, stock and price, the
  no2usb core's licence, a USB isolator (its datasheet download failed),
  any ESD part.
- Whether the current loop fits in the iCE40UP5K.
- Nothing here is drawn or checked by `make check`.
