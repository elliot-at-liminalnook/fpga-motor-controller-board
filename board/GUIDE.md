# How the two-channel board works — a guide for newcomers

2026-12-10

This guide explains how the two-channel motor controller board is meant to work, one block at a time. It is written for a reader new to motor drives and power electronics.

How to read it:

- **Each section starts with what to take away,** then explains the block, then says what it does not cover, and ends with where to read more.
- **Every figure comes from the source named beside it:** the circuit (`board/dual/circuit.py`), the schematic (`board/dual/kicad/dual.kicad_sch`), a lesson in `sim/`, the FPGA code, a datasheet page, or one of the reviews of 2026-12-10. The guide adds no figures of its own, and nothing was run to write it.
- **Paths are given from the top of the repository.**
- **Each new term is explained the first time it appears,** and all of them are collected in the [glossary](#glossary) at the end. Later sections link back rather than explain a block twice.
- **Nothing here has been built or measured.** The layout is unfinished, and `make check` does not pass today ([12. How we know](#12-how-we-know)).

## Contents

1. [The whole board in one page](#1-the-whole-board-in-one-page)
2. [The power stage](#2-the-power-stage): half bridges, dead time, bus capacitors and heat
3. [The gate driver](#3-the-gate-driver): the DRV8353RS
4. [Current sensing](#4-current-sensing): shunts, amplifiers, filters and converters
5. [Protection](#5-protection): trips, surge diode, fuse, and the missing brake resistor
6. [The supplies](#6-the-supplies): 12 V, 5 V, 3.3 V and the FPGA's core
7. [Stop line and watchdog](#7-stop-line-and-watchdog): how both meet in SYS_OK
8. [CAN and the encoder ports](#8-can-and-the-encoder-ports)
9. [The FPGA module](#9-the-fpga-module): socket, pins, clock and loading
10. [The control design in the FPGA](#10-the-control-design-in-the-fpga): what happens in each PWM period
11. [The host side](#11-the-host-side): CAN frames, the `motorctl` library, identification and tuning
12. [How we know](#12-how-we-know): the checks behind each claim
- [Glossary](#glossary)

## 1. The whole board in one page

### What you should take away

This board takes power from one battery and drives two brushless motors. Each motor has its own **channel** of six switches. A plug-in FPGA module decides, thousands of times a second, when each switch turns on. Every block is drawn in the schematic and most are simulated. Nothing has been built, and the layout is unfinished.

### What a BLDC controller does

A **BLDC motor** (brushless DC motor) has three windings, called **phases**, and no brushes. To make it turn, something outside must push current into the right windings at the right moment as the rotor moves. That is the controller's job.

It does this with **MOSFETs**: transistors used as fast on/off switches. Two MOSFETs in series, between the battery's + and -, make a **half-bridge**. The point between them goes to one motor wire. Three half-bridges, one per phase, make one motor's **bridge**.

Each half-bridge is switched on and off very quickly. How long it stays connected to + in each cycle sets the average voltage on that motor wire. This is called **PWM** (pulse-width modulation). Here one PWM cycle is 50 µs long, which is 20 kHz (`sim/01_half_bridge/DUAL.md`, from `fpga/dual/rtl/dual_top.v`).

The controller measures each phase's current, compares it with the current asked for, and corrects the PWM. A motor's torque (its turning force) follows its current, so controlling current means controlling torque.

### The path from battery to motor

1. **Battery leads** solder to two pads, J15 (+) and J16 (-), each a plated hole for a 6 mm² wire. There is no connector and no switch on the board: both belong on the lead and are not chosen yet (`board/dual/circuit.py`, block 4).
2. **Fuse F1**, Bel Fuse 0ACH-K100: 100 A, 72 V DC. It is there for a short on the board, not for overload (`board/dual/circuit.py`, block 4, citing the Bel Fuse datasheet p1 and p2).
3. **Surge diode D4**, Vishay SMBJ58A. It takes the sharp edge off spikes. It cannot hold the bus voltage down (same place).
4. The **bus** (VBUS): the battery's voltage as it arrives on the board. Both channels share it. Each channel has six 100 µF bulk capacitors beside its bridge (C7 to C12, and C66 to C71). That is twelve in all, 1.2 mF.
5. **Each channel's bridge**: six IPB027N10N5 MOSFETs, a 100 V part ("OptiMOS 5 Power-Transistor, 100 V", `board/datasheet-log.md`, the IFX row). Channel 1 uses Q1 to Q6, channel 2 uses Q7 to Q12.
6. **Shunts**: 0.5 mΩ resistors, one in each motor wire. The small voltage across a shunt is how the current is measured (R1 to R3, and R50 to R52).
7. **Motor wire pads**: J1 to J3 for motor 1, J4 to J6 for motor 2.

The simulations assume a 12-cell battery: full at 50.4 V with 0.05 Ω of resistance, and low at 36 V with 0.10 Ω (`sim/15_limits/README.md`).

### The two channels

A **channel** is everything one motor needs (`board/features.md`, "What it is for"). The two channels are the same circuit. `board/dual/check.py` checks that, and checks that they share no **net** of their own (a net is one electrical connection on the schematic). Each channel has the parts below; channel 2's are in brackets.

- **Gate driver** U1 (U22), a TI DRV8353RS. A MOSFET's gate must be charged to switch it on. The driver turns the FPGA's 3.3 V on/off commands into gate drive strong enough for all six MOSFETs.
- **Current amplifiers** U2, U5, U8 (U23, U26, U29): INA240s, one per shunt.
- **Two converters** U11, U12 (U32, U33): ADS7038s. A **converter** (ADC, analog-to-digital converter) turns a voltage into a number for the FPGA. Between them they read the three currents, the three phase voltages, the bus voltage and two temperatures (the board beside the MOSFETs, and the motor).
- **Switchable filters** on the current and phase-voltage readings. A filter smooths a reading; "switchable" means the FPGA can choose a fast or a slow setting. This is a VESC 6 MkVI feature the owner chose to keep (`board/features.md`, "Changed on 2026-12-09: the board is cut down").
- **A hardware trip**: comparators U16, U17 (U37, U38) and a latch U20 (U41). A **comparator** compares two voltages. A **latch** remembers that something happened until it is reset; here only the FPGA can reset it. Above about ±80 A in a phase, or about 60 V on the bus, they switch the bridge off within microseconds, without waiting for the FPGA (`board/dual/circuit.py`, "the hardware trip"). The bus level is 60.3 V on paper, and 58.2 to 63.1 V once every part's tolerance is counted (same place; [5. Protection](#5-protection) explains both figures).
- **An encoder port**, J10 (J11), with a receiver U48 (U50) and a 5 V supply switch U47 (U49). An **encoder** is a sensor on the motor that reports the rotor's position.

What one channel can do in simulation, on the full battery (`sim/15_limits/README.md`): 76 A with the rotor held still (2.33 N m with the lesson's motor), and about 2.0 kW at the shaft at 60 A, near 11,000 rpm. These are short-term figures. Two limits are lower for running all day:

- The bulk capacitors allow about 35 A in each channel with both running (`sim/09_bus_capacitors/DUAL.md`; `board/dual/circuit.py`, BULK_CAPS).
- Heat: the bare board, in still air at 40 °C, holds about 23 A in each channel with both running (`sim/23_thermal_dual/README.md`). A heatsink raises this.

### The parts the channels share

- **Supplies**: three **buck regulators** (a switch and a coil that step a voltage down with little loss): VBUS to 12 V (U51, LM5164), 12 V to 5 V (U52, TPS62933), 5 V to 3.3 V (U53, TLV62569). Nothing uses the 12 V; it is only a step on the way, because the 5 V regulator takes at most 30 V (`board/dual/circuit.py`, block 3).
- **Watchdog** U43 and **may-run gate** U44. A **watchdog** is a timer the FPGA must keep restarting, by changing a "kick" line. If the kicks stop for about 1 ms, or the stop line says stop, both channels are switched off (`board/dual/circuit.py`, "watchdog and may run").
- **CAN and the stop line.** **CAN** is the two-wire cable network that carries commands from the robot's main computer (the **host**). The parts: an **isolator** U45 (ISO7763, which passes signals across without any wire joining the two sides' grounds), a CAN transceiver U46 (TCAN1044AV), two gates U54 and U55 for the stop line, two CAN sockets J7 and J8, and J9, a jumper fitted only on the last board of the cable, which puts the 120 Ω end-of-cable resistor across the bus (`board/dual/circuit.py`, block 7). The **stop line** is a separate wire in the CAN cable: while it is not held high, the motors may not run.

### The FPGA module

An **FPGA** is a chip whose logic is set by a file loaded at power-up. That lets it run both motors' control loops at the same time, in hardware. It sits on a bought module, Sipeed's Tang Primer 25K, whose chip is a Gowin GW5A-LV25MG121N. The module plugs into two 60-pin sockets, J12 and J13 (the module's own drawings call them J1 and J2), and there is a programming header J14 (`board/dual/circuit.py`, block 2).

The design uses 78 % of the chip's logic cells and meets its 36 MHz clock with the open-source tools. It has never been loaded into a real module (`fpga/dual/README.md`).

The host software talks to the board over **CAN FD** (a faster form of CAN). It reads and writes 33 numbered **registers** (16-bit numbers held in the FPGA). The host must keep sending a **heartbeat**, a regular "I am still here" message. If 10 ms pass without one, the board counts the link as lost and ramps the motor down by itself (`host/README.md`).

### Block diagram

```
  battery +  --J15--[F1 100 A fuse]--+-- VBUS (shared bus) ----------------------+
  battery -  --J16-------------------|-- GND                                     |
                              D4 surge diode                                     |
                                     |                                           |
             +-----------------------+-------------------+                       |
             |                                           |                       v
   CHANNEL 1                                   CHANNEL 2                  SUPPLIES
   C7-C12 bulk caps                            C66-C71 bulk caps          U51  VBUS->12 V
   Q1-Q6  three half-bridges                   Q7-Q12                     U52  12 V->5 V
   R1-R3  shunts --> J1-J3 motor 1 wires       R50-R52 --> J4-J6 motor 2  U53  5 V->3.3 V
   U1     gate driver                          U22                           |
   U2,U5,U8 current amps; U11,U12 ADCs         U23,U26,U29; U32,U33          | 5 V, 3.3 V
   U16,U17,U20 hardware trip                   U37,U38,U41                   | to all logic
   J10 encoder (U47 5 V, U48 receiver)         J11 (U49, U50)                |
             |  switch commands, SPI,                    |                   |
             |  trip, encoder                            |                   |
             +---------------------+---------------------+                   |
                                   |                                         |
                      FPGA MODULE (Tang Primer 25K) <-----5 V----------------+
                      sockets J12, J13; header J14
                         |  WDT_KICK                 |  CAN_TX/RX
                      U43 watchdog                   |
                         |                           |
                      U44 may-run gate <--RUN-- U45 isolator --- U46 CAN transceiver --- J7, J8 CAN cable
                         |                                                               J9 end jumper
                      SYS_OK: to both channels' enable
```

**SPI** in the diagram is the four-wire serial link the FPGA uses to set up the gate driver and to read the converters. **RUN** is the stop line after it has crossed the isolator; **SYS_OK** is high only while the watchdog is fed and RUN says run.

### Where each block is explained

| Block | Parts | Explained in | Main source |
|---|---|---|---|
| Battery entry | J15, J16, F1, D4 | [5. Protection](#5-protection) (fuse, surge diode) | `board/dual/circuit.py`, block 4; `board/decisions.md`, 39 |
| Bridge and bus capacitors | Q1-Q12, C7-C12, C66-C71 | [2. The power stage](#2-the-power-stage) | `sim/01_half_bridge/DUAL.md`, `sim/09_bus_capacitors/DUAL.md` |
| Gate driver | U1, U22 | [3. The gate driver](#3-the-gate-driver) | `sim/02_gate_drive/DUAL.md` |
| Current and voltage sensing, filters | R1-R3, R50-R52, U2-U12, U23-U33 | [4. Current sensing](#4-current-sensing) | `sim/03_switchable_filter/DUAL.md`, `sim/11_inline_current_sensing/DUAL.md` |
| Hardware trip and enable | U13-U21 (channel 1), U34-U42 (channel 2) | [5. Protection](#5-protection); the enable gates in [7](#7-stop-line-and-watchdog) | `sim/08_dead_time_and_overcurrent/DUAL.md`, `sim/13_overvoltage_ladder/DUAL.md` |
| Watchdog, may-run | U43, U44 | [7. Stop line and watchdog](#7-stop-line-and-watchdog) | `board/dual/circuit.py`, "watchdog and may run" |
| Supplies | U51-U53, L1-L3 | [6. The supplies](#6-the-supplies) | `sim/17_supplies/README.md` |
| CAN and stop line | U45, U46, U54, U55, D1-D3, J7-J9 | [8. CAN and the encoder ports](#8-can-and-the-encoder-ports) | `sim/18_can/README.md` |
| Encoder ports | J10, J11, U47-U50, U56, U57 | [8. CAN and the encoder ports](#8-can-and-the-encoder-ports) | `sim/19_encoder_ports/README.md` |
| FPGA module and socket | J12-J14 | [9. The FPGA module](#9-the-fpga-module) | `sim/20_module_socket/README.md`, `fpga/dual/README.md` |
| Heat | the whole board | [2. The power stage](#2-the-power-stage), "Where the heat goes" | `sim/23_thermal_dual/README.md` |

What the FPGA does in each PWM period is in [10. The control design in the FPGA](#10-the-control-design-in-the-fpga), the host software in [11. The host side](#11-the-host-side), and the checks behind every figure in [12. How we know](#12-how-we-know).

In the trip row, U16, U17 and U37, U38 are the comparators and U20, U41 the latches; the rest are the gates that take the switch commands and the driver's enable low on a trip (U13-U15, U21; U34-U36, U42) and the inverters that clean the trip signal's edge (U18, U19; U39, U40).

### What this section does not cover

- It names parts; it gives their ratings only where cited. Each block's section gives the rest.
- The board has not been built. The layout (`board/dual/kicad/dual.kicad_pcb`) is placed and partly routed, does not yet have the 22 parts the audit added, and fails its checks (`board/STATUS.md`, "The two-channel board").
- Open problems this section only mentions (`board/STATUS.md`; `board/dual/circuit.py`, block 4 and block 2):
  - Nothing limits the bus voltage once a bridge is off and the battery's path is open ([5. Protection](#5-protection), "No brake resistor").
  - The fuse cannot break a battery short; a fuse at the battery's own terminals is required, off the board ([5. Protection](#5-protection), "The fuse, F1").
  - A battery connected the wrong way round destroys the board (same place).
  - The module can be plugged in turned half a turn round ([9. The FPGA module](#9-the-fpga-module)).

### Where to read more

- `board/dual/circuit.py` (the circuit, with reasoning and datasheet pages)
- `board/dual/out/dual.pdf` (the schematic as drawn) and `board/dual/kicad/dual.kicad_sch`
- `board/dual/BOM.md` (parts, about $224 for one board)
- `board/features.md`, "Changed on 2026-12-09: the board is cut down"
- `board/STATUS.md`, "The two-channel board"
- `board/decisions.md`, 36 to 42
- `sim/14_closed_loop/README.md` and `sim/15_limits/README.md` (figure: `sim/15_limits/limits.png`)
- `sim/23_thermal_dual/README.md` (figure: `sim/23_thermal_dual/thermal_dual.png`)
- `fpga/dual/README.md`, `host/README.md`

## 2. The power stage

*Half bridges, dead time, bus capacitors and heat.*

### What you should take away

Each motor is driven by three half bridges of MOSFETs. Each half bridge switches its motor wire between the battery and ground 20,000 times a second, and the motor responds to the average of that switching. The circuit is drawn and has been simulated, but three big things are still open:

- the gate drivers' settings are never written, so they run on their reset values;
- the bulk capacitors allow only about 35 A in both motors at once, all day;
- no heatsink has been specified.

### The parts

A **MOSFET** is a switch that a voltage on its **gate** turns on and off. A **half bridge** (or **leg**) is two MOSFETs in series across the battery supply (the **bus**). The **high side** joins the middle point to the bus, and the **low side** joins it to ground. That middle point is the **phase node**, and it goes to one motor wire.

- **Q1 to Q12**, Infineon IPB027N10N5, in the D2PAK package (Infineon's name for it is PG-TO263-3). Q1 to Q6 belong to motor 1 and Q7 to Q12 to motor 2. Odd numbers are high sides (Q1 is "high side A, motor 1", Q2 is "low side A, motor 1"). Source: `board/dual/circuit.py`, `channel()`, and the Note fields in `board/dual/kicad/dual.kicad_sch`.
- When fully on, each MOSFET is a resistance of 2.7 mΩ at most, with 10 V on its gate and at 25 °C (IPB027N10N5 datasheet p4, table 4, as cited in `sim/01_half_bridge/DUAL.md`). Hot, it is higher. It is rated for 100 V (p4, the breakdown voltage, as cited in `board/reviews/fmea-2026-12-10.md`).
- **U1 and U22**, TI DRV8353RS, are the **gate drivers**, one per motor. They turn the FPGA's small logic signals into the current a MOSFET's gate needs. [Section 3](#3-the-gate-driver) is about them.
- **R1 to R3 and R50 to R52** are the current **shunts**: 0.5 mΩ resistors between each phase node and its motor wire, whose small voltage tells the board the current (Bourns CSS2H-2512). They are covered in [4. Current sensing](#4-current-sensing).

### What switching does

The FPGA keeps each leg's high side on for a set share of each period. That share is the **duty cycle**. A motor winding is an **inductor**: it resists quick changes in current, so the current follows the *average* of the square wave, not each edge. Lesson 01's example: a 70 % duty cycle on a 24 V bus looks like about 16.8 V to the motor (`sim/01_half_bridge/README.md`).

On this board the PWM (the on-off switching pattern) runs at 20 kHz. The FPGA's counter runs at 36 MHz, counting up from 0 to 900 and back down again; one trip up and down is one period (`fpga/dual/rtl/dual_top.v`: `HALF = 900`; `fpga/trial/rtl/pwm3.v`). So one step of the duty cycle is 1/900 of the bus. With lesson 15's test motor (39 mΩ and 16 µH a winding) held still, one step is about 0.88 A (`sim/01_half_bridge/DUAL.md`, part 2).

The switching leaves a small saw-tooth on top of the current, called **ripple**. It is largest when the motor turns at about half speed. There its height from bottom to top ("peak to peak") is bus ÷ (12 × L × f), where L is one winding's inductance and f the PWM frequency. On a full 50.4 V battery that is 13.1 A.

This ripple is why the current limit after reset is 70 A and not 76 A. At 70 A the top of the ripple reaches 76.6 A on a full battery, and 77.9 A when braking pushes the bus up to 60.3 V. Both are just under the board's own overcurrent trip at 79.7 A. **A motor with less than 12.9 µH per winding has more ripple and needs a lower limit**, and nothing in the FPGA checks this (`sim/01_half_bridge/DUAL.md`, finding 4). Figure: `sim/01_half_bridge/dual.png`.

### Dead time: the pause that stops a short

If both MOSFETs of a leg were on at once, they would short the battery. That is called **shoot-through**. To prevent it, the FPGA turns both off for a moment at every changeover. That pause is the **dead time**: 15 clocks, 417 ns (`dual_top.v`: `DEAD = 15`). During it the motor current keeps flowing through the MOSFET's built-in **body diode**, which drops 0.92 V typically (1.2 V at most) at 100 A and 25 °C (datasheet p5, table 7).

The pause has two costs:

- **Voltage.** At 50.4 V it takes 0.43 V from each leg. That sounds small, but lesson 15's motor needs only about 3.2 V to push 76 A when held still. Settings that would give 90 A with no dead time give only about 76 A with it: 13.5 A lost. The current loop measures the current and corrects for this (`sim/01_half_bridge/DUAL.md`, take-away 1).
- **Heat.** At 76 A it puts 1.17 W into the diodes of each half bridge. If the gate driver's own pause adds to the FPGA's, that becomes about 2.2 W; the datasheet does not say which, so this is unverified (`sim/08_dead_time_and_overcurrent/DUAL.md`, finding 5).

### Open: the gate drivers run on their reset values

`dual_top.v` line 31 holds the drivers' chip select high (`assign cs_drv_n = 2'b11;`). Chip select is the line that tells a chip "the next serial message is for you", so nothing is ever written to them.

- **Too strong.** At reset a driver pushes 1 A into a gate and pulls 2 A out (DRV8353 p60, p61). Lesson 08 chose 300 mA.
- **The risk.** With the reset values, a fast switching edge can lift the gate that should stay off. Worst case (the highest gate resistance the datasheet allows) the lift is 1.8 V; a typical part gets about 1.1 V. The lowest threshold (the gate voltage where a MOSFET starts to conduct) is 2.2 V at 25 °C, and it falls as the part warms. Lesson 08's estimate is that above about 87 °C the worst-case lift passes it, so a hot MOSFET could briefly turn on. That is a risk in the margin, not a certainty (`sim/08_dead_time_and_overcurrent/DUAL.md`; three of its checks fail for this reason, on purpose).
- **Forgotten at every stop, and the fix not joined up.** The driver forgets its settings whenever its ENABLE pin stays low, which happens at every stop and every trip. `fpga/dual/rtl/drv8353_cfg.v` sends the settings after every enable, but is not yet wired into `dual_top.v`. Both points, and the settings themselves, are in [3. The gate driver](#3-the-gate-driver), "The serial (SPI) settings".

### Open: no resistor from gate to source

The FMEA review (a list of "what if this part fails" cases) found that no MOSFET has a resistor from its gate to its source. If the connection to a gate breaks, the gate floats, and the other MOSFET's edges can lift it enough to turn it on (`board/reviews/fmea-2026-12-10.md`, H2).

A resistor at each MOSFET (12 parts) is proposed, not made. The review's own check found that it covers less than first said. It helps when the break is in the track or via between the driver and the MOSFET's pad. It does **not** help when the MOSFET's gate lead lifts or its solder joint cracks, because the resistor sits on the pad side of that break. For those, only the bring-up checks catch it, and only at assembly.

### Why the bus capacitors are there

The battery sits at the end of a lead, and a lead has **inductance**: it cannot follow current pulses 20,000 times a second. Capacitors on the board supply the pulses, and the battery supplies only the average. The pulsing part is the **ripple current**. It is measured as **RMS**, the steady current that would heat a part by the same amount. Ripple current heats a capacitor, so each capacitor has a ripple rating (`sim/09_bus_capacitors/README.md`, "The idea").

- **C7 to C12** (motor 1) and **C66 to C71** (motor 2): twelve Panasonic EEHZS1K101UP, 100 µF, 80 V. These are the bulk capacitors ("cans").
- **C1 to C6** and **C60 to C65**: 2.2 µF, 100 V ceramics, two beside each half bridge.

**The two motors' ripple adds up in full.** Both channels' PWM counters run in step, so both bridges take their current pulses at the same moments. At 30 A in both motors each can carries 2.47 A, against a rating of 2.98 A. That allows about 35 A in both motors all day. At 60 A each can carries 4.94 A, which is fine for a few seconds but not for longer, and nothing on the board enforces a time limit (`sim/09_bus_capacitors/DUAL.md`; figure `sim/09_bus_capacitors/dual_bus_capacitors.png`).

Starting one channel's counter a quarter of a period later would cut the ripple by 79 %. That has a cost of its own (one channel would read its currents while the other is switching) and has not been made.

**Where the rating comes from.** The 2.98 A is Panasonic's 3.5 A RMS (at 100 kHz and 125 °C) times 0.85, its correction for 20 to 50 kHz. When lesson 09's two-channel check was written, Panasonic's catalogue could not be downloaded, so the check carried the figure over from lesson 09. It has since been read and confirmed (`panasonic_zsu.pdf` p2; `board/datasheet-log.md`, "The bulk capacitors: Panasonic's two files").

### Where the heat goes

Heat leaves each MOSFET along a path. The **thermal resistance** of each step is how many degrees it warms per watt:

| Step | °C/W | Source |
|---|---|---|
| Silicon (**junction**) to the metal tab | 0.60 | datasheet p3, maximum |
| 90 plated holes (**vias**) of 0.3 mm to the back copper | 2.11 | counted on the board; the 25 µm plating is assumed |
| Insulating pad to a heatsink or frame | 1.03 | assumed: 0.5 mm at 3 W/m/K |
| **Total** | **3.74** | `sim/23_thermal_dual/README.md`, section 3 |

With both motors turning at 60 A, one MOSFET makes 5.27 W and the whole board makes about 95 W (34 W at 30 A). Our own limit for the junction is 125 °C. The datasheet allows 175 °C (p3).

- **Without a heatsink,** in still air at 40 °C, the board can hold only about 23 A in both motors at once (14 to 30 A, depending on the assumptions). That is below the 30 A the board is meant to give all day.
- **With a heatsink,** the heatsink decides. With air at 40 °C and the gate drivers as they are now, it needs 2.2 °C/W or better to the air for 30 A, 0.68 for 60 A, and 0.48 for 70 A. (Smaller is better.)
- **No heatsink, pad or frame is specified anywhere.** The thermistors (temperature sensors) TH1 and TH2 sit beside each motor's MOSFETs, but the FPGA does not read them yet. So nothing cuts the current back if the board gets hot (`sim/23_thermal_dual/README.md`, "What it found" 1 and 2).

**Two lessons pull opposite ways.** The 300 mA gate current that lesson 08 wants makes slower switching edges, and a MOSFET makes heat during each edge. At 60 A it raises the board's heat from 95 W to 123 W, and the heatsink needed becomes 1.5, 0.46 and 0.31 °C/W. With the motor held still at 70 A, starting from 60 °C, it brings a MOSFET to 125 °C in about 3 to 4 seconds whatever the heatsink (`sim/23_thermal_dual/README.md`, section 5; `sim/06_heat_path/DUAL.md`, finding 6). The setting has to be decided with both lessons in view; a middle setting may serve both.

**The gate drivers make heat of their own:** 1.92 W each at the datasheet's maximum figures (1.44 W typical), whatever the motor current. The reason is that their supply pin (VM) is fed from the battery, and they drop that whole voltage inside. Feeding VM from the board's 12 V would bring it to 0.78 W each. That change is proposed, not made. It has costs: lower gate voltages, so the MOSFETs conduct a little worse, and about 76 mA more from the 12 V regulator, which has the least to spare (`sim/23_thermal_dual/README.md`, section 2 and "What it found"). Figures: `sim/23_thermal_dual/thermal_dual.png`, `sim/06_heat_path/dual_heat_path.png`.

### What this section does not cover

- **Nothing here is measured.** Every figure is from a datasheet or a model.
- **Not modelled:** the stray inductance of the layout (lesson 08 assumes 10 nH), the body diode's stored charge, and a short inside the bridge.
- **Assumed:** the via plating, the pad and the frame temperature. Lesson 06's sensitivity table shows that any one of them, halved or doubled, can use up the margin.
- **Not covered here:** the current sensing ([section 4](#4-current-sensing)) and the overcurrent trip itself ([section 5](#5-protection)).

### Where to read more

- `sim/01_half_bridge/README.md`, `sim/01_half_bridge/DUAL.md`
- `sim/06_heat_path/README.md`, `sim/06_heat_path/DUAL.md`
- `sim/08_dead_time_and_overcurrent/README.md`, `sim/08_dead_time_and_overcurrent/DUAL.md`
- `sim/09_bus_capacitors/README.md`, `sim/09_bus_capacitors/DUAL.md`
- `sim/23_thermal_dual/README.md`
- `board/dual/circuit.py` (`channel()`, `BULK_CAPS`), `board/dual/kicad/dual.kicad_sch`
- `fpga/dual/rtl/dual_top.v`, `fpga/dual/rtl/drv8353_cfg.v`, `fpga/trial/rtl/pwm3.v`
- `board/decisions.md` (entry on the D2PAK and its costs), `board/reviews/fmea-2026-12-10.md` (H2)
- `board/datasheet-log.md` ("The bulk capacitors: Panasonic's two files")

## 3. The gate driver

*The DRV8353RS: gate current, the charge pump, the short-circuit trip and its settings.*

### What you should take away

Each motor has one TI DRV8353RS gate driver (U1 for motor 1, U22 for motor 2; the
ordering code in the schematic is DRV8353RSRGZR). It does three jobs:

- it turns the FPGA's 3.3 V on/off commands into the large, brief currents that the
  six MOSFET gates need;
- it makes the gate voltages itself, from the battery;
- it switches the bridge off on a short circuit, with no help from the FPGA.

Its settings live in **registers** (small memories inside the chip). It forgets them
every time its ENABLE pin goes low. Today the FPGA never writes them, so the driver runs
at its strongest settings, and **the board must not be run at high current until the
FPGA writes them.**

Sources for this section: `board/dual/circuit.py` (the `drv` table and the parts after
it), `board/dual/kicad/dual.kicad_sch` (references and values), lessons
`sim/02_gate_drive` and `sim/08_dead_time_and_overcurrent` (README.md and DUAL.md),
and `fpga/dual/DRV8353.md`. "DRV pN" means PDF page N of TI's datasheet SLVSDY6A,
`docs/datasheets/drv8353.pdf`.

### Why a gate driver is needed

A MOSFET's **gate** is an insulated plate, so it behaves like a capacitor. To switch the
MOSFET you move electric charge onto the gate or off it. While that happens the MOSFET
has voltage across it and current through it at the same time, and that overlap turns
into heat. The faster the gate charges, the shorter the overlap and the less heat.

Lesson 02 (`sim/02_gate_drive/README.md`) shows this with a made-up MOSFET of
round-number values, switching 10 A on a 24 V supply. With a 2.4 A gate current it makes
0.07 W of switching heat at 20 kHz. With 24 mA, about what a logic pin can give, it
makes 6.7 W. The gate driver exists to supply that large current.

On this board there are 12 MOSFETs (12 x Infineon IPB027N10N5, six per motor). Each of
the 12 gate wires runs from a driver pin straight to a gate, with no gate resistor in
between (`sim/02_gate_drive/DUAL.md`, "What was read from the board").

### How the upper MOSFET gets its gate voltage: a charge pump, not a bootstrap

The **high-side** (upper) MOSFET's source is the **phase node**, the point that goes to
the motor wire. It swings between 0 V and the battery voltage (the **bus**). To turn the
upper MOSFET on, its gate must be about 10 V *above its source*, so above the bus itself.
Something has to make a voltage higher than the battery.

Many drivers do this with a **bootstrap**: a capacitor that charges while the lower
MOSFET is on, then rides up with the phase node to feed the upper gate. Its catch is
that the lower MOSFET must turn on now and then to refill it, so the upper one cannot
stay on forever.

**The DRV8353RS does not use a bootstrap for its gates.** It has a **charge pump** (a
circuit that uses a small switched capacitor to build a higher voltage). TI calls it a
"doubler charge pump". It is held at the bus voltage plus 10.5 V and can supply 25 mA on
average (DRV p34, section 8.3.1.3). Because it never needs refilling, the upper MOSFET
can stay on for the whole switching period: a **100 % duty cycle**, where duty cycle is
the share of each period a MOSFET is on (DRV p1). The lower gates are fed from a
separate **linear regulator** (a circuit that drops a higher voltage to a lower one,
turning the difference into heat), whose output pin is VGLS (DRV p34).

On this board the driver's two supply pins for this, VM and VDRAIN, are both joined to
the bus (`circuit.py`). Per channel (motor 1 / motor 2 references, from
`dual.kicad_sch`):

| Part | Value | Job | Source |
|---|---|---|---|
| C15 / C74 | 1 µF 16 V X7R, VCP to VBUS | charge pump's storage capacitor | `circuit.py`; DRV p34 and p67 ask for 1 µF 16 V |
| C17 / C76 | 47 nF 100 V X7R, CPH to CPL | charge pump's "flying" capacitor, the one that is switched | DRV p34 and p67 ask for 47 nF, rated for the VDRAIN voltage |
| C16 / C75 | 1 µF 25 V X7R, VGLS to GND | low-side gate supply | 25 V, not TI's 16 V: VGLS can reach 16 V (DRV p12), `board/decisions.md` 42 a |

X7R is a type of ceramic capacitor that holds its value fairly well over temperature;
TI asks for X5R or X7R. DRV p34 puts the storage capacitor between VDRAIN and VCP, and
DRV p67 between VCP and VM. On this board both are the bus, so the two readings agree.

(Note: `sim/02_gate_drive/DUAL.md`'s "What was read" table still says "1 µF 16 V on VCP
and VGLS". That is out of date for VGLS; `circuit.py` and the schematic have 25 V since
decision 42 a.)

**The BST pin is not part of this.** It belongs to the chip's built-in step-down
regulator ("Buck regulator bootstrap input", DRV p8), which this board does not use:
its RT/SD pin is grounded, which shuts that regulator down (DRV p49, as cited in
`board/channel/circuit.py`), and `circuit.py` leaves BST and SW unconnected. That
leaving those two pins open is safe has **no reference** in the datasheet: logged as
unverified in `board/channel/circuit.py`.

**Can the pump keep up?** Each time a gate is switched on, the supply has to provide
that gate's charge. TI's rule for motors driven with smooth (sinusoidal) currents is
supply current > 3 x gate charge x switching frequency (DRV p68, equation 12). With the
most charge this MOSFET's gate can need, 165 nC:

    3 x 165 nC x 20 kHz = 9.9 mA, against 25 mA available

(`sim/08_dead_time_and_overcurrent/README.md`, "The driver's gate supply"). So 20 kHz
is fine. The same sum puts the ceiling at about 50 kHz.

**What it costs: heat in the chip.** Because the driver makes all its gate voltages
from the 50.4 V battery, it is warm: about 1.9 W per driver at 50.4 V (charge pump
0.84 W, low-side regulator 0.42 W, the chip's own supply 0.66 W), by TI's sums in
`sim/23_thermal_dual/README.md`, section 2. That lesson proposes, but does not make,
a change that would bring it to about 0.8 W.

### IDRIVE: the driver pushes a set current

This driver does not use a resistor to set how fast the gate switches. Instead it pushes
a chosen current into the gate to turn a MOSFET on (**IDRIVEP**, 50 mA to 1 A) and
pulls a chosen current out to turn it off (**IDRIVEN**, 100 mA to 2 A). Each has 16
register settings; the two lowest give the same current, so there are 15 different
values (DRV p13, p14, p60, p61). Because the current is fixed, every switching time is
simply a charge divided by a current. **TDRIVE** is how long the driver keeps applying
that current, and holds the other gate of the pair firmly off (DRV p37).

The choice is a trade. Two of the five settings compared in
`sim/02_gate_drive/DUAL.md`, part 2:

| Current in / out | Turn-on edge | Switching heat, 76 A | Bump on the off gate | Turn-off peak, 60.3 V and 80 A, 10 nH assumed |
|---|---|---|---|---|
| 1000 / 2000 mA (reset values, today) | 24 ns | 1.8 W | 1.80 V | 197 V on a 100 V MOSFET |
| 300 / 300 mA (lesson 08) | 79 ns | 8.2 W | 0.54 V | 95 V |

The heat is for the MOSFET that switches, with 76 A at every edge (a stalled motor, the
worst case), at 20 kHz.

- **The bump**: when the phase node jumps, some current is pushed into the gate of the
  MOSFET that should stay off. The driver's 2 A pull-down holds that gate's pin down,
  but cannot remove the voltage across the resistance inside the MOSFET's own gate. The
  bump is (the push current of the MOSFET that is switching) x 1.8 Ω, the most that
  resistance can be. A hot MOSFET may start to turn on at about 1.55 V at 125 °C (an
  estimate, `sim/02_gate_drive/DUAL.md`). If the bump goes over that, both MOSFETs of
  a pair could conduct at once and short the battery: **shoot-through**.
- **The spike**: the copper between the capacitors and the MOSFETs has a little
  **stray inductance**, which resists a change of current. Turning the current off
  quickly makes a voltage spike on top of the bus. The 10 nH figure is assumed, not
  measured from the layout.

The figure `sim/02_gate_drive/dual_gate_drive.png` shows the two gate currents side by
side.

Of the five settings that lesson compares, 300 / 300 mA is the only one that keeps the
MOSFET under its 100 V rating. It has two costs:

- about 6.4 W more heat in the switching MOSFET at 76 A (8.2 W against 1.8 W);
- the gate can take up to 469 ns to empty, longer than the FPGA's 417 ns **dead time**
  (the pause with both MOSFETs of a pair off). The driver will not turn the second
  MOSFET on until the first gate is low (its "handshake"), so the pair stays safe, but
  the real pause becomes longer than the FPGA's figure (`sim/02_gate_drive/DUAL.md`,
  part 2).

Which setting to take is the owner's choice.

### The VDS monitor: the short-circuit trip

The board's own 80 A trip ([section 5](#5-protection)) reads shunts (small measuring resistors) in the motor wires,
so it **cannot see** a short straight through both MOSFETs of a pair: that current
never reaches a motor wire. The driver can. While a MOSFET is on, it measures the
voltage across it (**VDS**, which is current x the MOSFET's on-resistance). If that
stays above a set level, **VDS_LVL**, for longer than a set time, **OCP_DEG**, it
switches the MOSFETs off (DRV p50, p62; `fpga/dual/DRV8353.md`, section 3).

The proposed level is 0.6 V. A MOSFET's on-resistance rises as it heats, so the same
voltage means less current when hot:

- earliest trip, on a MOSFET at 175 °C: 95 A, clear of the 80 A the board allows.
  Lesson 08's original 0.5 V could trip at 79 A, under it;
- latest trip, cold: 275 A.

**It is a short-circuit trip, not a current limit.**

### The serial (SPI) settings

**SPI** is a four-wire serial port: clock, data in, data out, chip select (the wire that
tells one chip "you are being spoken to"). Each driver shares its clock and data wires
with its channel's ADS7038 converters (the chips that measure the currents and
voltages); they take turns, each behind its own chip select. The driver's chip select
is `M<n>_CS_DRV`, with a 2.2 kΩ pull-up (R14 / R63) that keeps it unselected while the
FPGA is not driving it. Its data output is **open-drain** (it can only pull the wire
low), so it has a 4.7 kΩ pull-up (R5 / R54) (`circuit.py`; `fpga/dual/DRV8353.md`,
section 2).

The words proposed in `fpga/dual/rtl/drv8353_cfg.v` (`fpga/dual/DRV8353.md`,
section 3). Each register holds 11 bits; the "word" is those 11 bits.

| Register | Word | What it sets |
|---|---|---|
| 2 Driver Control | 0x400 | a trip turns off all three half-bridges |
| 3 Gate Drive HS | 0x343 | high side: 300 mA in, 300 mA out |
| 4 Gate Drive LS | 0x243 | low side: 300 / 300 mA, TDRIVE 2000 ns, CBC = 0 |
| 5 OCP Control | 0x329 | driver's own dead time 400 ns, a trip stays off until cleared, OCP_DEG 4 µs, VDS_LVL 0.6 V |
| 6 CSA Control | 0x2A3 | switches off the trip of the driver's own current amplifiers, which this board does not use |

CBC is a bit that decides whether a new switching command can clear a short-circuit
trip (`fpga/dual/DRV8353.md`, section 3).

Two points the owner still has to decide:

- **VDS_LVL 0.6 V.** Lesson 08's README chose 0.5 V (word 0x328); its DUAL.md already
  moves to 0.6 V for this board.
- **CBC = 0.** Lesson 08 and `sim/02_gate_drive/DUAL.md` give CBC = 1 (word 0x643).
  CBC = 0 is a design decision with no reference.

**Where it has got to.** The module and its test exist. It is **not joined** to the
design: `fpga/dual/rtl/dual_top.v` line 31 still reads `assign cs_drv_n = 2'b11;`, which
holds both chip selects high, so both drivers run at their reset values. Because "In
sleep mode all the device registers will reset" (DRV p53), and the driver sleeps
whenever ENABLE is low, the words must be written and read back after **every** rise of
ENABLE. `fpga/dual/DRV8353.md` section 7 notes one hole the planned changes leave:
ENABLE can fall through SYS_OK (the stop line and the watchdog) without the FPGA
knowing, and the driver then wakes at its reset values.

### What this section does not cover

- Nothing here is measured on a board; every figure is a hand sum or a simulation.
- The stray inductance (10 nH) is assumed, not taken from `dual.kicad_pcb`.
- The MOSFET model uses fixed capacitances, so the switching heat figures are upper
  estimates.
- The gate voltage at which the driver's dead-time "handshake" decides a gate is off is
  not given by TI: unverified.
- TI gives the gate currents as typical figures with no tolerance (`fpga/dual/DRV8353.md`).
- Whether the extra heat fits is lesson 06's and lesson 23's question.

### Where to read more

- `sim/02_gate_drive/README.md`, `sim/02_gate_drive/DUAL.md`, `sim/02_gate_drive/dual_gate_drive.png`
- `sim/08_dead_time_and_overcurrent/README.md`, `sim/08_dead_time_and_overcurrent/DUAL.md`, `sim/08_dead_time_and_overcurrent/dual_handover.png`
- `fpga/dual/DRV8353.md`, `fpga/dual/rtl/drv8353_cfg.v`
- `board/dual/circuit.py` (the gate driver block of `channel()`)
- `sim/23_thermal_dual/README.md` (section 2, the driver's own heat)
- `board/reviews/audit-2026-12-10.md` (findings 7, 9 and 10)
- `docs/datasheets/drv8353.pdf` (SLVSDY6A)

## 4. Current sensing

*Shunts, amplifiers, filters and converters.*

### What you should take away

Each motor wire carries a 0.5 mΩ shunt, read by its own INA240A1 amplifier. Two ADS7038 converters per channel read phases A and B at the same instant. The chain reads −160 to +145 A, in steps of 81 mA. No fault in the circuit is confirmed. Two things are open: the FPGA reads at the wrong moments for high speeds, and a disturbance at each switching edge may upset both the readings and the board's overcurrent trip. That disturbance must be measured on the first board.

### Terms used in this section

- **PWM period, duty and switch node.** These are explained in [2. The power stage](#2-the-power-stage). In short: one period is 50 µs (`sim/03_switchable_filter/DUAL.md`, "What is the same"); duty is the share of it that a phase's high-side MOSFET is on; the switch node is the point between a phase's two MOSFETs, which section 2 calls the phase node.
- **Quiet stretch.** The part of a period when all three phases are switched the same way, so the current is not being pushed. There are two in each period: one at the middle and one at the start.
- **Count.** The converter turns a voltage into a whole number from 0 to 4095. One step of that number is a count.
- **Trip.** The board's own overcurrent stop: comparators that switch the bridge off without asking the FPGA. It is explained in [5. Protection](#5-protection).

(`sim/11_inline_current_sensing/DUAL.md`, "Terms, once each"; `sim/10_current_sensing/README.md`, "The chain".)

### The chain, part by part

A **shunt** is a very small resistor that the motor current flows through. The current makes a small voltage across it: 0.5 mV per amp here. An **amplifier** multiplies that voltage. A **filter** (a resistor and a capacitor) smooths it. A **converter** (analog-to-digital converter, ADC) turns it into a number for the FPGA.

    switch node -> shunt -> motor     shunt -> INA240A1 -> 1 kΩ, 1 nF -> ADS7038 -> FPGA
                   0.5 mΩ                      x20          (+15 nF       two per
                                                             switched)    channel

(`sim/10_current_sensing/DUAL.md`, "What changed since lesson 10")

The parts, as drawn in `board/dual/circuit.py` and numbered in `board/dual/kicad/dual.kicad_sch`:

| What | Motor 1 | Motor 2 | Value |
|---|---|---|---|
| Shunts | R1, R2, R3 | R50, R51, R52 | Bourns CSS2H-2512R-L500F, 0.5 mΩ, 1 %, four-terminal |
| Amplifiers | U2, U5, U8 | U23, U26, U29 | TI INA240A1PWR, gain 20 |
| Converters | U11, U12 | U32, U33 | TI ADS7038IRTER, 12 bits, 8 inputs |
| Trip comparators | U16, U17 | U37, U38 | TI LM339LVPWR, four comparators each; the second package also holds the over-voltage trip |

The designators come from the schematic file. That file was last written seven minutes before `circuit.py` was last changed, so check them again after the schematic is next rebuilt.

- **Four-terminal shunt.** Two pads carry the current. Two thin "sense" pads carry only the voltage to the amplifier. This is a **Kelvin connection**. Lesson 10's two-channel script checks, for all six shunts, that each amplifier input touches only a sense pad. Without that, 1 mm of power copper in the sense path would add 14 % to every reading (`sim/10_current_sensing/DUAL.md`, section 4).
- **Amplifier output at mid-supply.** REF1 goes to ground and REF2 to 3.3 V. The output then rests at 1.65 V when no current flows, so current in either direction can be read (`board/decisions.md`, entry 25, citing INA240 SBOS662C page 14).
- **Two converters per channel.** They share a clock and a chip select (the wire that starts a reading), so they sample at the same instant. Converter 1 reads A, then C. Converter 2 reads B, then the bus voltage. The FPGA works phase C out as −(A + B); the reading of C is kept as a cross-check (`board/decisions.md`, entry 4; `board/dual/circuit.py`, the two `ADS7038` lines).
- **Reference.** The converters measure against their own supply. It comes from the 3.3 V rail through a 2.2 Ω resistor, which makes the regulator's ripple about 40 times smaller (`board/decisions.md`, entry 35, row l). The converters' own current drops 2.4 mV across it, so zero current reads 1.5 counts high. The FPGA measures zero each time a bridge starts, which removes it (`sim/10_current_sensing/DUAL.md`, section 1).

### Why the shunt is in the motor wire

The owner decided this on 2026-11-27 (`board/decisions.md`, entry 25).

The older design put a shunt under each low-side MOSFET. Current flows there only while that MOSFET is on. Lesson 10 found that after the MOSFET turns on, the reading needs about 7.6 µs to become true. At high speed the low-side MOSFET is not on that long. So **the top 30 % of the speed range had no trustworthy current reading** (`sim/10_current_sensing/README.md`, opening paragraph).

With the shunt between the switch node and the motor, current flows through it all the time. Lesson 11 shows that every phase can be read in every PWM period at every speed. There is one condition: each phase must be read in whichever of the period's two quiet stretches is further from its own last switching edge (`sim/11_inline_current_sensing/README.md`, opening paragraph).

What it cost (`board/decisions.md`, entry 25, "Costs"; these were counted on the single-channel prototype's layout):

- Three amplifiers and three 100 nF capacitors per channel.
- The motor current changes copper layer twice more at each shunt.
- The amplifier's inputs now sit at the switch node, which swings with the bus voltage. On this board the switch node reaches at most 65.8 V (after both channels trip at the latest bus-trip level). The amplifier is recommended up to 80 V, so the margin is 14 V (`sim/11_inline_current_sensing/DUAL.md`, finding 4, citing SBOS662C page 4).

### Range, resolution and gain

    largest current into the motor   = (3.3 − 0.2 − 1.65) V / (20 × 0.5 mΩ) = 145 A
    largest current out of the motor = (1.65 − 0.05) V / (20 × 0.5 mΩ)      = 160 A
    one count = 3.3 V / 4096 / (20 × 0.5 mΩ) = 80.6 mA

(`sim/10_current_sensing/DUAL.md`, section 1. The 0.05 V and 0.2 V are how close to the rails the INA240's gain error is still stated, INA240 page 5.)

Gain 20 is the only one of the INA240's four gains that fits. Gain 50 stops at +58 A, under the 76 A the board holds (`sim/10_current_sensing/DUAL.md`, section 1).

The trip is six comparators per channel, two for each phase (one for each direction of current). It acts at ±79.7 A. The levels, 0.853 V and 2.447 V, come from a 10 kΩ, 18.7 kΩ, 10 kΩ divider across the 3.3 V rail (`board/dual/circuit.py`, "trip thresholds"; `sim/10_current_sensing/DUAL.md`, section 1).

The room under the trip is small. While braking with the bus at 60.3 V, the 70 A limit has ripple peaks of 77.9 A. The shunt's 1 % and the amplifier's 0.2 % gain error can bring the trip down to 78.8 A, leaving about 0.9 A. No change is proposed; the owner decides (`board/reviews/lessons-dual-2026-12-10.md`, owner-decision-2).

### The filters

A filter trades noise for delay. A slower filter leaves less ripple on the signal but shows the current later (`sim/03_switchable_filter/README.md`, "The idea").

- **Fast setting:** 1 kΩ into 1 nF. With the amplifier in front of it, the chain shows the current 1.40 µs late (`sim/10_current_sensing/DUAL.md`, results table). The FPGA reads 1.61 µs after the middle of the PWM period. That cancels this lateness and the gate driver's 0.2 µs delay (`sim/11_inline_current_sensing/DUAL.md`, finding 1).
- **Slow setting:** an SN74LVC1G66 switch adds 15 nF. A 100 kΩ resistor across the switch keeps that capacitor charged, so changing the setting no longer trips the bridge (`board/dual/circuit.py`, comment above that resistor). The cost: the fast setting reads 1 % low for any current that changes faster than about 105 Hz, which is about 900 rpm for this motor (`sim/03_switchable_filter/DUAL.md`, finding 5).
- **Trip filter:** since the audit of 2026-12-10, each comparator has its own fixed 1 kΩ and 1 nF straight from the amplifier, which no setting touches (`board/dual/circuit.py`, "trip filter ... fixed"; `board/decisions.md`, entry 41 f). Before, a motor wire shorted to battery negative on the slow setting reached 491 A before the gates went off. Now it is 132 A on either setting (`sim/03_switchable_filter/DUAL.md`, take-away and section 2).

The slow setting has no use shown yet. Read at the FPGA's one fixed moment, it is up to 3.4 A out at 11,000 rpm, against 0.3 A on the fast setting. And the amplifier's random noise (34 mA on the fast setting) is already smaller than one count (81 mA), so there is nothing for the slow setting to hide (`sim/03_switchable_filter/DUAL.md`, findings 3 and 4).

Figures: `sim/03_switchable_filter/dual.png` and `sim/10_current_sensing/dual_current_sensing.png`.

### Errors, and what is open

| Error | Size | Source |
|---|---|---|
| Shunt tolerance | 1 %: 0.76 A at 76 A | `sim/10_current_sensing/DUAL.md`, section 1 |
| Amplifier offset | ±50 mA | same, results table |
| Readings the loop uses (A, B) | 0.24 A at 60 A | same, section 3 |
| Fast setting on a turning motor (the 100 kΩ) | 1 % low | `sim/03_switchable_filter/DUAL.md`, finding 5 |

Three items are open. None is a circuit change yet.

1. **Phase C's timing constant is wrong in the FPGA code.** `C_LATE = 27` in `fpga/dual/rtl/channel_core.v` (line 35) assumes C is read 5.3 µs after A and B. The converter link reads it 1.97 µs after. The proposed value is 10. `sim/10_current_sensing/dual.py` fails on this line until it is changed. C is used only by the check that the three currents add to zero; the wrong constant uses up margin on that check (4.3 A of its 5 A), but no false stop is expected (`sim/10_current_sensing/DUAL.md`, "The fault found"; `board/reviews/lessons-dual-2026-12-10.md`, fpga-11).
2. **The switching-edge disturbance.** The INA240's output jumps briefly when its inputs swing with the bus. The FPGA reads once per period, 1.61 µs after the middle. Above about 79.5 % duty (about 8,000 rpm on a full battery) that moment comes too soon after an edge. Taking the datasheet's picture as drawn, a reading is then 0.4 A out at 10,900 rpm, 1.4 A out at 12,200 rpm, and up to 22 A out at the very top (13,600 rpm). The same dip reaches the trip comparators: it could make 76 A held still, flowing into the bridge, or 70 A turning, trip the board with no real overcurrent. All of this rests on one datasheet picture (SBOS662C page 9, figures 7-21 and 7-22), read by eye, of a part whose gain TI does not state. If it is the gain-200 part, both effects are ten times smaller: readings are fine up to about 12,000 rpm and nothing trips. **It must be measured on the first board** (`sim/11_inline_current_sensing/DUAL.md`, take-away and findings 1 and 2; figure `sim/11_inline_current_sensing/dual_inline_current_sensing.png`). If it is confirmed, the lesson offers two ways out for the trip: raise it to about ±90.5 A, or lower the turning limit to about 65 A.
3. **The FPGA reads at one moment only.** Lesson 11's condition (read each phase in its better quiet stretch) is not yet in `channel_core.v`. That is a design change, not a one-line edit: a reading taken at the start of the period is 25 µs older than one at the middle, so the loop must use it with the rotor angle of its own moment (`sim/11_inline_current_sensing/DUAL.md`, finding 1, "Proposed"; review fpga-8).

### What this section does not cover

- Switching noise and ringing on the bridge output, and noise from the other channel's switching. Neither lesson models them.
- The routed board's sense tracks. Only the netlist and the footprint are checked.
- The amplifier at 3.3 V. Its datasheet table is for a 5 V supply; the lessons take its limits relative to the rails and assume the rest is the same.
- Shunt heat. At 76 A held still the shunt makes 2.89 W, against a 6 W rating that holds up to a 70 °C terminal (Bourns page 1). The derating curve, read by eye (page 3), allows 2.89 W up to a 122 °C terminal. The terminal's real temperature is not modelled (`sim/11_inline_current_sensing/DUAL.md`, finding 5).
- Nothing was run to write this section. Every figure is as the lessons' DUAL.md files record it.

### Where to read more

- `board/dual/circuit.py` (the `sense` and `trip` blocks, and `audit_fixes`)
- `board/dual/kicad/dual.kicad_sch`
- `board/decisions.md`, entries 4, 25, 35 (row l) and 41 (row f)
- `sim/03_switchable_filter/README.md` and `DUAL.md`
- `sim/10_current_sensing/README.md` and `DUAL.md`
- `sim/11_inline_current_sensing/README.md` and `DUAL.md`
- `fpga/dual/rtl/channel_core.v` (`C_LATE`, `SAMPLE_LAG`)
- `board/reviews/lessons-dual-2026-12-10.md` (fpga-8, fpga-9, fpga-11, owner-decision-2, owner-decision-9)
- `board/features.md`, row 4

## 5. Protection

*Trips, surge diode, fuse, and the missing brake resistor.*

### What you should take away

Each channel has a hardware **trip**: a circuit that switches that channel's six MOSFETs off, within a couple of microseconds, when a winding carries more than about 80 A or the bus rises past about 60 V. Since the audit of 2026-12-10, the simulated worst case keeps the bus at 68.0 V, under the 80 V the parts are rated for. But a trip only switches the bridge off. It does not hold the bus voltage down, and it does not clear a short. The board has no brake resistor, so it relies on three things it does not control: the battery taking the braking energy, limits the FPGA must keep, and a fuse the builder adds at the battery.

Words used in this section. The **bus**, the **bridge**, the **comparator** and the **gate driver** are explained in [section 1](#1-the-whole-board-in-one-page) and [section 3](#3-the-gate-driver). Two are new:

- **Back-EMF:** the voltage a turning motor makes by itself, like a generator. It grows with speed.
- **Field weakening:** a way of driving the motor above the speed the bus could otherwise reach, by pushing extra current that cancels part of the motor's magnetism. [Section 10](#10-the-control-design-in-the-fpga) shows how the FPGA does it.

The gate driver's **ENABLE** pin must be high for it to work at all.

### The over-current trip

Each winding's current flows through a 0.5 mΩ **shunt**, and the voltage across it is amplified by an INA240A1 (gain 20), so 1 A gives 10 mV more at the amplifier's output. [4. Current sensing](#4-current-sensing) explains that chain.

Per channel, six comparators watch the three amplifier outputs. They sit in two LM339LV packages of four comparators each: U16 and U17 for motor 1, U37 and U38 for motor 2. Each phase has one comparator for too much current in each direction. They compare the reading against two levels made by a chain of three resistors from the 3.3 V rail: 10 kΩ, 18.7 kΩ, 10 kΩ. Those levels are 2.447 V and 0.853 V, which is ±80 A (`board/dual/circuit.py`, "the hardware trip").

If any comparator fires, it sets a **flip-flop**, a one-bit memory, called the **trip latch** (U20 for motor 1, U41 for motor 2). The latch then forces all six gate commands low and takes the gate driver's ENABLE low. It stays that way until the FPGA clears it.

- **Its speed does not depend on the FPGA.** Since the audit, each phase has a fixed filter of its own, 1 kΩ and 1 nF, between its amplifier and its two comparators (R146 to R148 for motor 1, R152 to R154 for motor 2). Before, the comparators read a filter the FPGA can switch to a slower setting, which could make the trip 11 µs late instead of 0.7 µs (`board/decisions.md` 41 f).
- **Its level sits close to what the FPGA may ask for.** The nominal level is 79.7 A. The FPGA's current limit after reset is 70 A, and the ripple of the switching lifts that to a peak of 76.6 to 77.9 A (`sim/01_half_bridge/DUAL.md`, item 3 of its summary). With real part tolerances, lesson 22 (not yet merged) puts the trip anywhere between 74.4 and 86.1 A. In its run, a simulated board with the trip at its lowest tripped when 70 A was asked with field weakening, a run that a board with perfect parts passes. The lesson proposes 20.5 kΩ in place of the 18.7 kΩ (R43, R92), or a 66 A limit after reset. Neither is done.
- **Backups.** The FPGA has its own check: 80 A for 3 PWM periods, which takes 100 to 150 µs. Its 80 A is still marked as a placeholder in the code (FMEA H9). The gate driver can also watch the voltage across each MOSFET that is on, but the FPGA never writes its settings, so it runs on its power-up values. Lesson 08 asks for a level of 0.6 V, so that the driver does not trip before the board's own trip does (`sim/08_dead_time_and_overcurrent/DUAL.md`, finding 3).

### The over-voltage trip

One more comparator in the same packages (comparator 3 of U17 for motor 1, of U38 for motor 2) watches the bus.

- **What it reads.** A divider of its own scales the bus down to under 3.3 V. For motor 1 that is R149 and R150 (41.2 kΩ each) above R151 (3.3 kΩ), with 1 nF across R151; motor 2 uses R155 to R157. That filter has a time constant of 3.2 µs, so the reading follows the bus closely. (A **time constant** is how long a filter takes to cover 63 % of a sudden step.)
- **What it compares against.** A level from R45 and R46 (10 kΩ over 23.7 kΩ; motor 2: R94 and R95).
- **How exact it is.** All five of these resistors are 0.1 % parts. The trip level is 60.6 V, and anywhere from 58.2 to 63.1 V once every tolerance is counted. The "60.3 V" you will see in the lessons is the same sum with the 3.3 V rail at exactly 3.3 V; the real rail is 3.318 V (`sim/13_overvoltage_ladder/DUAL.md`).

### The "ladder": what acts, in order, as the bus rises

The **ladder** is the order in which things act as the bus voltage climbs:

1. the over-voltage trip (58.2 to 63.1 V);
2. the surge diode (starts between 64.4 and 71.2 V);
3. the limit of the parts themselves: 80 V, the gate driver's absolute maximum (DRV8353 p10) and the bulk capacitors' rating (Panasonic ZSU p2).

Each step must act before the next one up, even with the worst part tolerances, so their bands must not overlap. They do not, but the room is small on both sides:

- the trip's highest level, 63.1 V, is 1.3 V under the surge diode's earliest start, 64.4 V;
- the trip's lowest level, 58.2 V, is 2.8 V above the 55.4 V the bus reaches when both motors brake hard into a battery. If the trip were lower, ordinary braking would trip it (lesson 13 DUAL, items 3, 4 and 8).

**What the audit changed.** Before it, the comparator read the converter's divider, which has 100 nF and a 317 µs time constant. On a fast-rising bus the trip came 8 to 14 V late, and the worst case reached 81.1 V, over the 80 V parts. Now the worst case is 68.0 V (`decisions.md` 41 j; lesson 13). Lesson 04 agrees: 82.7 V before, 67.5 V now. Figures: `sim/13_overvoltage_ladder/dual_overvoltage.png`, `sim/04_brake_resistor/dual_brake.png`.

### The surge diode, D4

A **surge diode** (also called a TVS) does nothing at normal voltage and starts to conduct above a set voltage, to absorb short spikes.

D4 is a Vishay SMBJ58A across the bus, on the board side of the fuse. It starts to conduct between 64.4 and 71.2 V, and is rated to hold the bus at 93.6 V while carrying 6.4 A in a surge of 1 ms (Vishay doc. 88392 p2, cited in `circuit.py` block 4). In lesson 04's worst case it takes 22 % of the pulse its datasheet allows from 60 °C. That figure is read by eye from the datasheet's graphs.

**It is not over-voltage protection.** At 93.6 V it is already over the 80 V parts. And it cannot carry a current for long: on this board's small pads it cannot even take its datasheet's 5 W, which needs an infinite heatsink (`circuit.py` block 4).

### No brake resistor: what that means

A **brake resistor** is a resistor switched across the bus to turn braking energy into heat. The owner cut it from this board (`board/features.md`, "the board is cut down", row 5).

When a motor is slowed by the board, it works as a generator and pushes energy back into the bus. Where that energy goes decides what happens:

- **With a battery joined, the battery takes it.** Both motors braking at 76 A from top speed lift the bus to 55.4 V (a 50.4 V battery with 0.05 Ω of resistance), and nothing trips. But that pushes about 100 A *into* the battery. That is more than the fuse is sure to carry when warm, and no chosen battery is known to accept it. The FPGA has a limit on this charging current (register 31), but after reset it is 0, which means no limit (`sim/04_brake_resistor/DUAL.md`, findings 1 and 7).
- **With the battery's path open, only the trip acts.** That path opens if the battery's own protection refuses charge, the fuse blows, or the plug is pulled. The capacitors alone can take only 0.66 J going from 50.4 V up to the trip, while one rotor at top speed holds about 91 J (lesson 04 DUAL, finding 2).
- **The trip cannot stop a fast motor.** Each MOSFET has a built-in diode. With the bridge off, those diodes still let a turning motor charge the bus up to its own back-EMF. Lesson 15's motor reaches the surge diode's 64.4 V at about 17,400 to 17,800 rpm (17,390 rpm in `circuit.py`; 17,770 rpm in lesson 21, which subtracts two diode drops). It can only turn that fast with field weakening. Lesson 21 (not yet merged) found that D4 would then have to carry about 23 W for as long as the rotor stays above that speed, and it cannot. So the FPGA **must** keep each motor's back-EMF under 58 V line to line, at the peak (15,660 rpm for lesson 15's motor; `decisions.md` 41 d; `circuit.py` `FPGA_MUST`). Nothing in the FPGA enforces this yet.
- **After a trip the bus stays charged.** Nothing drains it quickly (lesson 13 DUAL, item 10).

### The fuse, F1

F1 is a Bel Fuse 0ACH-K100, rated 100 A and 72 V DC, in the battery's + lead (`circuit.py` block 4, citing Bel p1 to p3).

- **It is for a hard short on the board, not for overload.** It is made to carry 100 % of its rating for at least 4 hours, and is only sure to open within 10 s at 350 % (350 A). Between those, the datasheet promises nothing quick.
- **Warm, it is sure of only about 83 A.** That is its rating at 60 °C, read by eye from Bel's curve (p2). Two channels at their worst-case operating point draw about 95 A from the battery.
- **It cannot break a battery short.** A battery that meets `features.md` (0.05 Ω or less, lead included) can push 1206 A or more into a short, and F1 can only break 1000 A. **So a fuse at the battery's terminals, off the board, is required.** So is **pre-charge**: charging the bus through 1 Ω or more before the main contact closes, for example with an anti-spark plug (`decisions.md` 41 b, e).
- **A reversed battery destroys the board.** Nothing on the board stops it. Only a keyed plug on the lead, one that fits only the right way round, prevents it (`circuit.py` block 4).

### Single faults that defeat the protection

The **FMEA** (failure modes and effects analysis, `board/reviews/fmea-2026-12-10.md`) asked what happens when any one part fails. It lists single failures that nothing on the board sees or stops. Each has a proposed fix, and none has been applied yet.

- **H0 and H37:** a part across the bus fails to a resistance rather than a dead short: a cracked ceramic capacitor, or a leaking bulk capacitor. It draws from a few amperes to a few hundred (1.7 to 78 A in H0's sums, 5 to 252 A in H37's) and burns. F1 is not sure to open at any of those currents, and nothing measures the battery current.
- **H1:** a shorted MOSFET with the motor turning. The motor drives current around its own windings, up to about 180 A, and brakes hard. The bridge is already off, so nothing on the board can stop it.
- **H9:** if R43 or R92 (the 18.7 kΩ) goes open, all six current comparators of that channel can never fire, and nothing notices.
- **H13:** the FPGA answers the trip signal by ramping down, not by stopping at once. If the latch's output side fails, the bridge keeps switching until the FPGA's own 80 A check acts, 100 to 150 µs later.
- **H14:** any one of several open or shorted parts in the over-voltage path silently removes that channel's over-voltage trip.
- **H15:** if R151 or R157 (the 3.3 kΩ) goes open, the comparator's input is pulled far above its 6 V limit. That package also holds phase C's current comparators, which may be damaged with it.

### What this section does not cover

- Nothing here is measured on a real board.
- Lessons 21 and 22 are on unmerged branches (`board/HANDOVER.md` section 3). Both ran before the audit's new over-voltage divider, so their over-voltage figures are out of date: lesson 21 shows a peak of 74.2 V by hand (72.3 V simulated), and lesson 22 uses a trip level of 56.9 to 64.5 V. Their over-current findings still stand.
- Lessons 04 and 13 leave out the FPGA's control loop. Lesson 04 also averages the switching, so there is no ripple on the bus in it. With a 1 nF filter almost all ripple reaches the comparator; whether it could trip it falsely is not simulated.

### Where to read more

- `board/dual/circuit.py`: the trip block in `channel()`; `audit_fixes()`; block 4, "the battery entry"; `REQUIRED_OFF_BOARD`; `FPGA_MUST`
- `sim/01_half_bridge/DUAL.md`
- `sim/04_brake_resistor/DUAL.md`
- `sim/08_dead_time_and_overcurrent/DUAL.md`
- `sim/13_overvoltage_ladder/DUAL.md`
- `.claude/worktrees/agent-a5f06cdf5fdd45424/sim/21_faults/README.md` (lesson 21, on its branch)
- `.claude/worktrees/agent-aaabf56e3ba05300d/sim/22_tolerances/README.md` (lesson 22, on its branch)
- `board/decisions.md`, entry 41
- `board/features.md`
- `board/reviews/fmea-2026-12-10.md`
- `board/HANDOVER.md`, section 1.1

## 6. The supplies

*From the battery to 12 V, 5 V, 3.3 V and the FPGA's core.*

### What you should take away

Three regulators in a row turn the battery's voltage into the board's low voltages: U51 (LM5164) makes 12 V, U52 (TPS62933) makes 5 V from that, and U53 (TLV62569P) makes 3.3 V from the 5 V. Four things follow:

- They start by themselves when the battery is plugged in. There is no switch.
- No motor may be driven until the 3.3 V regulator says its output is good.
- The 12 V step has the least spare current.
- The FPGA's core supply (about 1 V) is made on the plug-in module, not on this board.

### The chain

A **rail** is a supply voltage shared by many parts. A **buck regulator** makes a lower voltage from a higher one with a switch and a coil (an inductor), wasting little as heat. A **feedback divider** is two resistors that show the chip a fixed share of its output. The chip moves its output until that share equals a fixed voltage inside it (its **reference**), so the divider sets the output voltage.

    VBUS (battery, after fuse F1 and surge diode D4) -> U51 -> +12V -> U52 -> +5V -> U53 -> +3V3

The battery is 12 lithium-ion cells: 50.4 V full (`board/features.md`, row N). The lessons take 36 V as "empty"; that is an assumption, because `features.md` gives no lowest voltage (`sim/17_supplies/README.md`, "What this does not cover").

| Step | Part (ref) | Coil | Divider (upper / lower) | Output | Rated | Worst load |
|---|---|---|---|---|---|---|
| 12 V | LM5164DDAR (U51) | SRR1208-680YL, 68 µH (L1) | R132 453k / R133 49.9k | 12.20 V | 1 A (BK12 p1) | 765 mA |
| 5 V | TPS62933DRLR (U52) | SRP7028A-6R8M, 6.8 µH (L2) | R135 53.6k / R136 10.2k | 5.004 V | 3 A (BK5 p3) | 1560 mA |
| 3.3 V | TLV62569PDDCR (U53) | SRP4020TA-2R2M, 2.2 µH (L3) | R137 453k / R138 100k, both 1 % | 3.318 V | 2 A (BK3 p1, p8) | 180 mA |

Sources: parts and pages from `board/dual/circuit.py` (block 3, lines 682 to 843); reference designators from `board/dual/kicad/dual.kicad_sch`; output voltages from `sim/17_supplies/README.md`. BK12, BK5 and BK3 are TI's datasheets SNVSAU4D (LM5164), SLUSEA4D (TPS62933) and SLVSDG1C (TLV62569) in `docs/datasheets/`. "Worst load" means both encoder cables shorted. It is the hand sum in `circuit.py` (lines 696 to 723, and the table `LOADS`), added up again by `board/dual/check.py` part 5. It assumes each regulator is 85 % efficient, which is an allowance: no efficiency curve was read at these loads.

The 12 V divider on its own gives 12.09 V (BK12 p5, a 1.2 V reference). Lesson 17 explains why the output sits about 0.1 V higher: this kind of chip switches on at the lowest point of the ripple at its feedback pin, so the average sits a little above the divider's figure.

**Why 12 V when nothing uses it?** The 5 V chip takes 30 V at most in normal running (BK5 p6), less than the battery. The chip that can take the battery gives only 1 A (BK12 p1), too little to supply 1.56 A at 5 V straight from the battery (`circuit.py`, lines 693 to 694). So the 12 V rail is only a step on the way.

### The tight rail is 12 V

The coil's current rises and falls in a saw-tooth around the load current; that rise and fall is the **ripple current**. The LM5164 has a **peak current limit**: the coil current at which the chip cuts each pulse short. On different chips it lies anywhere from 1.25 A to 1.75 A (BK12 p6). At the worst load the coil's peak is about 1.0 A (hand figure 1.01 A, worked at 75 V in, more than the bus ever reaches). That leaves 0.24 A below the lowest possible limit. So the chip's headline 1 A "is not to be planned on" (`circuit.py`, lines 741 to 745).

Lesson 17 found the one fault in this block. A coil **saturates** when its current passes what its magnetic core can carry. It then stops acting as a coil, and the current runs away. TI asks for a coil whose saturation current is "well above" the current limit (BK12 p18). The old coil (Bourns SRN8040TA-680M) saturated at 1.75 A, exactly the highest limit. On 2026-12-10 it was changed to the Bourns SRR1208-680YL. That one saturates at 2.6 A, 1.49 times the highest limit (`docs/datasheets/bourns_srr1208.pdf`, p1). 2.6 A is the maker's typical figure, the current at which the inductance has fallen 10 %. The datasheet gives no minimum. **Cost:** it is 12.7 mm square and 8.5 mm tall, against 8 mm square and 4 mm for the old one: about 97 mm² more board, the tallest part of the supplies, and a footprint the project had to draw itself (`board/decisions.md`, 40 a).

The module's current is **not known**. Neither Sipeed (who make the module) nor Gowin (who make its FPGA) publish a running current, so the module's 200 mA at 5 V in the sum is an allowance, not a sourced figure. What can be checked is the room behind it: with both encoder cables shorted, the module could draw about 680 mA at 5 V, 3.4 times the allowance, before U51 reaches its 1 A rating (`circuit.py`, lines 732 to 735). Lesson 17 found the same by simulation: about 0.7 A. If the module is measured above that, the answer changes.

### About 1 V: made on the module

This board has no 1 V regulator. The Tang Primer 25K module takes the board's +5V and makes its own rails. It has a three-output regulator (TMI7003C) for 1.8, 3.3 and 2.5 V, and two SY8089AAC regulators for 1.2 V and 0.9 V (Sipeed's module schematic, p4, quoted in `circuit.py`, lines 725 to 727). The datasheets of those regulators were not read, so their limits are not known here.

Gowin gives the FPGA core's **standing current** (drawn with no design running) as 30 mA at 0.9 V, typical, at 25 °C (DS1103, table 3-19, quoted in `circuit.py`, lines 728 to 731). The running current depends on the design loaded and is not published.

The FPGA's pins come in groups called **I/O banks**; each bank has its own supply, which sets the voltage of its pins. The board's +3V3 feeds three of the module's bank supplies, so every signal on this board is at 3.3 V (`circuit.py`, "THE MODULE'S SUPPLIES", item 2).

### Power-on order

An **enable pin** switches a regulator on or off. **Soft start** is a deliberately slow rise of the output at switch-on, so the regulator does not draw a large rush of current.

- U51's enable pin (EN/UVLO) is tied straight to VBUS, which TI allows (BK12 p14). So 12 V starts whenever the battery is joined.
- U52's EN is left unconnected, which means enabled (BK5 p3). C143 (33 nF) sets a soft start of about 5 ms (BK5 p29).
- U53's EN is tied to +5V. TI says it must not be left unconnected (BK3 p3).

Simulated in lesson 17 (`sim/17_supplies/supplies.png`): 12 V is up in 2.9 ms. U52 starts when the 12 V rail passes 3.6 V, and takes 4.8 ms. U53 starts when the 5 V rail passes 2.4 V. No regulator starts twice. **A surprise, but not a fault:** 3.3 V is up *before* 5 V, because U53 starts on a half-risen input and follows it up. The chip allows this. Whether the module minds is not known. Gowin asks for no order between the FPGA's core and pin supplies (UG304, section 3.3, quoted in `circuit.py`, lines 753 to 754).

There is no on/off switch. The owner cut the old button and battery switch on 2026-12-09, so the board is on whenever the battery is joined. At the heaviest load `circuit.py` lists (both encoder cables shorted), that is 10.8 W from the battery (`sim/12_power_on/DUAL.md`, "What the cut costs besides"; `circuit.py`, line 721). The everyday figure is lower and has not been measured.

### PG and RUN: no motor runs on a bad 3.3 V rail

A **power-good** (PG) output tells other parts that a rail has reached its voltage. U53's PG is **open-drain**: it can only pull a line down to ground, or let go of it. It lets go once the rail is above 95 % of its set voltage. It pulls low below 90 % (typical), when the chip is switched off, and while the chip's input is between 1.4 V and its **under-voltage lock-out** (the input voltage below which the chip refuses to run: 2.45 V at most, falling) (BK3 p7, table 1; p4).

PG sits on the net `RUN`, the board's "motors may run" line. RUN is normally driven by the stop line's NOR gate (U55), through R159 (10 kΩ). The resistor is what lets PG win: when PG pulls low, the gate's output current has to pass through 10 kΩ, which limits it to 3.6 V / 10 kΩ = 0.36 mA. PG can sink up to 1 mA, and its low level is then 0.4 V at most (BK3 p4).

RUN goes to U44, the **may-run gate**: an AND gate whose other input is the **watchdog** ([7. Stop line and watchdog](#7-stop-line-and-watchdog)). Its output, `SYS_OK`, is an input to each channel's enable gate. So when the 3.3 V rail is below about 3.0 V, neither bridge can switch, whatever the isolator ([section 8](#8-can-and-the-encoder-ports)) outputs. Below 1.4 V of input PG lets go again, but the rail is then too low for the logic gates (1.65 V) and the gate driver (1.5 V) to work at all.

This was finding 18 of the audit of 2026-12-10 (`board/reviews/audit-2026-12-10.md`; the choice is `board/decisions.md`, 41 h). It is worked out by hand in `check.py` part 13, **not simulated**. U51's own power-good pin (PGOOD) is left unconnected.

**Open for the owner** (`decisions.md`, 42 r): because R159 slows RUN's edges, RUN's edge into U44 is slower than the 10 ns/V that gate asks for (SN74LVC1G08, SCES217AA p5): 12.1 ns/V at best with the gate's own 4 pF. SYS_OK may chatter (switch on and off several times) on a run or stop edge. The fixes considered each have a cost and none is chosen.

### What lessons 07 and 12 became

- **Lesson 07** studied the small regulator built into the DRV8353 gate driver. This board has two gate drivers, so two of those regulators, and both are switched off by grounding their RT/SD pin (DRV8353 datasheet, p49). They still draw about 11 mW together (`sim/07_buck_regulator/DUAL.md`). The lesson's real question was about a kind of regulator: **constant on-time**, which has no clock and needs a small ripple at its feedback pin to know when to switch. U51 is of that kind. It has 18 mV of that ripple with the battery empty (36 V), where TI asks for 12 mV at least (BK12 p19). With the motors stopped and no encoder plugged in, its pulses slow to tens of kHz, so a 20 to 30 kHz tone measured on a quiet board would not be a fault. **To be measured.**
- **Lesson 12** studied the old power-on button. On this board, switching on means plugging in. **Inrush** (the rush of current that charges the empty bus capacitors) is safe with the battery `circuit.py` assumes: 50.4 V and 0.05 Ω, about 790 A for a tenth of a millisecond. With a much stiffer battery it is not shown to be safe. A **pre-charge** (charging the bus through 1 Ω or more, by a resistor or an anti-spark plug, before the main contact closes) is listed as required, off the board, for builders (`circuit.py`, `REQUIRED_OFF_BOARD`; `sim/12_power_on/dual.png`). No part is chosen.

### What this section does not cover

- Nothing is built or measured. TI publishes no SPICE model of these chips that the open simulator reads, so lesson 17's regulator models are written from the datasheets' sentences and tables.
- Heat is worked by hand from TI's efficiency curves, read by eye: U51 runs hottest, about 32 °C above the board at 48 V in.
- Capacitance lost to voltage (a ceramic capacitor holds less than its printed value with voltage across it). No capacitor maker's curve was read. With half the printed value, a dead short at an encoder plug takes 5 V to 4.1 V if the encoder's supply switch reacts in its typical 2 µs, and to 3.1 V, under the module's 3.6 V minimum, if it takes 5 µs (`circuit.py`, lines 812 to 813). Open.
- U51 has an **exposed pad** (a metal pad under the chip that carries its heat into the board). It needs **thermal vias** (small plated holes that lead the heat to the inner copper), and the layout does not have them yet (`board/reviews/footprints-2026-12-10.md`, finding 14, from line 336).
- A battery bus that rises slowly or bounces: lesson 17 takes it to rise in 0.2 ms. Whether the module minds the order its rails come up in.

### Where to read more

- `board/dual/circuit.py`: block 3 (lines 682 to 843); the PG fix (lines 1250 to 1265)
- `sim/17_supplies/README.md`, `sim/17_supplies/supplies.png`
- `sim/07_buck_regulator/DUAL.md`, `sim/07_buck_regulator/dual_buck_regulator.png`
- `sim/12_power_on/DUAL.md`, `sim/12_power_on/dual.png`
- `board/decisions.md`: 40 a (the coil), 41 h (PG on RUN), 42 r (RUN's edge)
- `board/features.md`: row "3. Supplies (12 V, 5 V, 3.3 V)"
- `board/datasheet-log.md`: "The two-channel board: the supplies (block 3, added 2026-12-09)"
- `docs/datasheets/lm5164.pdf`, `tps62933.pdf`, `tlv62569.pdf`, `bourns_srr1208.pdf`, `srp7028a.pdf`, `srp4020ta.pdf`

## 7. Stop line and watchdog

*How the stop line and the watchdog meet in SYS_OK and switch the gate drivers off.*

### What you should take away

The stop wire and the watchdog meet in one signal, `SYS_OK`. When `SYS_OK` goes low, both gate drivers are put to sleep by hardware alone, with no help from the FPGA. But the FPGA does not yet read `SYS_OK`. So if a stop is released while a "run" command is still standing, the bridge starts again by itself, with far too much voltage (lesson 21). That is the main open fix here.

### Terms

The **gate driver** (U1 for motor 1, U22 for motor 2), the **bridge**, the **stop line**, the **isolator**, the **watchdog** and the **latch** are explained in [section 1](#1-the-whole-board-in-one-page); the **trip** in [section 5](#5-protection). New here:

- **ENABLE:** a pin on the gate driver. Low puts the driver to **sleep**: all MOSFETs off, and its settings wiped. The datasheet gives up to 1 ms to fall asleep (tSLEEP) and up to 1 ms to wake (tWAKE) (DRV8353 datasheet SLVSDY6A, p12 for both times, p53 for sleep mode; `board/datasheet-log.md`).
- **AND gate:** a small logic chip whose output is high only when all its inputs are high. A **NOR gate**'s output is high only when all its inputs are low.
- **Pull-down resistor:** a resistor to ground that holds a wire low when nothing else drives it.

### How the gates are forced off

Each channel has two paths (`board/dual/circuit.py`, the trip gates and "THE CHANNEL'S ENABLE"):

1. **ENABLE: slow, up to 1 ms.** An AND gate per channel (U21, U42; SN74LVC2G08) makes `M<n>_EN = M<n>_FPGA_EN AND M<n>_TRIP_OK AND SYS_OK`. A 10 kΩ pull-down on the ENABLE wire (R6, R55) keeps the driver asleep when nothing drives it.
2. **The six switch commands: fast, about 2 µs.** AND gates U13 to U15 (motor 1) and U34 to U36 (motor 2) pass each of the six commands only while `TRIP_OK` is high. Only the trip uses this path. In lesson 14 every gate was off 2.08 µs after the current reached 80 A (`sim/14_closed_loop/README.md`).

**The stop line and the watchdog reach only path 1, the slow one.** After the stop wire goes low, the driver may take up to 1 ms to sleep. The watchdog first needs 1.0 to 1.1 ms to notice that the kicks have stopped, then the driver's up to 1 ms, so up to about 2.1 ms in all (lesson 21 simulated 1.94 ms).

### The stop line

The stop wire's parts (R102, R103, D2, the Schmitt inverter U54, the isolator U45 and the NOR gate U55; `circuit.py`, block 7) are explained in [8. CAN and the encoder ports](#8-can-and-the-encoder-ports), "The stop line crosses the isolator upside down". What matters here:

- **The result is `RUN`.** U55 drives `RUN` high only when the wire is held high and the cable's far side has power, so a low wire, a broken wire or a pulled cable all read "stop". It reaches `RUN` through R159 (10 kΩ), which lets the 3.3 V regulator's power-good pin hold `RUN` low while the supply is not yet good ([6. The supplies](#6-the-supplies), "PG and RUN").
- **A wrong voltage on the wire.** D2 (BAS16L, a small diode) runs from the wire up to the cable's 5 V, so a wrong voltage plugged onto the wire cannot lift it more than one diode drop above that 5 V.
- **How fast** (`sim/18_can/README.md`): `RUN` falls below 0.8 V 0.24 µs after the wire is driven low, and 0.32 µs after the cable is pulled out.
- **Drive the wire from the cable's 5 V.** The inverter is only sure to read "run" above 3.33 V (its highest switching level, with the cable's 5 V at 5.5 V: SN74LVC1G14 p7, as cited in `circuit.py`). 3.3 V logic is not enough.

### The watchdog

- **The part:** U43 (SN74LVC1G123), a "one-shot": each rising edge (low to high) on its input starts its output, `WDT_OK`, high for a set time. A new rising edge before the time is up starts the time again.
- **The time:** R99 (10 kΩ) and C119 (100 nF) give 1.0 to 1.1 ms at 3.3 V (SN74LVC1G123 datasheet SCES586E p7, cited in `board/channel/circuit.py`, "THE WATCHDOG").
- **The kicks:** the FPGA flips `WDT_KICK` each time channel 1 finishes its current-loop sum (the calculation that sets the motor's voltage), then each time channel 2 does, taking turns (`fpga/dual/rtl/dual_top.v` lines 108 to 112). If either channel stalls, the flipping stops and so do the rising edges. R100 (1.5 kΩ) pulls the line low while the FPGA is not driving it.
- **Simulated:** with the FPGA's clock stopped, `WDT_OK` fell and both bridges were off 0.94 ms later (lesson 14). Lesson 14's model switches the gates off the moment ENABLE falls, so it leaves out the driver's own up to 1 ms.
- **Not an overcurrent guard:** if the clock stops while the bridge is putting the full bus across the motor, the current climbs at 2 A/µs and passes 80 A in 30 µs. The watchdog needs a millisecond. The trip is what stops that (35 µs, peak 84 A, lesson 14).

### SYS_OK

- **What it is:** U44 (SN74LVC1G08, an AND gate) makes `SYS_OK = WDT_OK AND RUN`, and feeds both channels' enable gates.
- **What that means:** losing the cable stops both motors at once, and they coast (spin down freely, with no braking). The owner has not yet confirmed that this is wanted (`board/HANDOVER.md` A6; `circuit.py` cites `decisions.md` 36 b).
- **Its route to the FPGA:** since 2026-12-10 it goes through R158 (1 kΩ) to the module socket J1, pin 18, which is the FPGA chip's pin (ball) G8, as the FPGA input `sys_ok` (`decisions.md` 41 a).
- **The FPGA side is not done.** Neither `dual_top.v` nor `tang25k_top.v` has a `sys_ok` port. `channel_core.v` sets `fpga_en = run`, and nothing that sets `run` looks at the stop line. `circuit.py` lists the duty as `FPGA_MUST["sys_ok"]`: treat `sys_ok` low as a stop, and ask for a new run command after it returns.

### What lesson 21 found about restarting

Lesson 21 is not merged yet: `sim/21_faults/README.md`, results part 3, on branch `worktree-agent-a5f06cdf5fdd45424`. It found that the FPGA never learns it was stopped. Its status reads "running", its current-loop sums keep growing because the bridge they drive is switched off, and so the first pulses after release are far too large:

| case | result | wanted |
|---|---|---|
| stop line back, motor at speed | starts by itself 1.0 ms later, trips at 83 A 54 µs after that | stay off |
| stop line back, motor still, 30 A asked | starts by itself, trips at 84 A 51 µs later | stay off |
| watchdog line back | starts by itself, trips at 84 A 73 µs later | stay off |

It found two more problems with starting again:

- "Run" sent to a motor that is still turning ends in an overcurrent trip within about 60 µs.
- After a trip at top speed, "clear faults" is ignored until the motor has coasted below its base speed.

**Proposed, none made yet:**

- **Treat `sys_ok` low like a trip** (lesson 21 proposal B; audit finding 0). Set the same latch as a trip, so only "clear faults" brings the motor back.
- **Faster cut, optional.** One more SN74LVC1G08 per channel ANDs `SYS_OK` into the trip gates. The six commands then fall within 0.2 µs, not up to 1 ms.
- **Pull `sys_ok` down, not up** (`board/reviews/fmea-2026-12-10.md` H23). As it stands, `fpga/dual/make_cst.py` would give the pin the FPGA's own pull-up. With that, a broken R158 or socket contact would always read "may run".
- **Prove the stop at each power-up** (FMEA H26). If D2 failed as a short circuit, it would hold the wire at the cable's 5 V: pressing stop would do nothing (pulling the cable would still stop). Refusing "run" until `sys_ok` has been seen low and then high after power-up would catch that. The cost is that the operator presses and releases the stop once each time the board is switched on.

**Until then:** send `clear` before releasing a stop (`board/dual/BRINGUP.md`, Safety, rule 6). Whether a released stop should wait for "clear faults" (a latch) or restart by itself is still open (`HANDOVER.md` A5).

### What this section does not cover

- Lesson 21 ran on older FPGA code (commit 8d0393e).
- Lessons 14 and 21 drive `RUN` directly, without the stop line's parts. Lesson 18 simulates those parts but stops at `RUN`.
- What the gates do during the driver's up to 1 ms of falling asleep is not modelled: lesson 21 assumes they still obey their commands.
- `SYS_OK` may chatter (flip several times) on a stop or run edge. U44 has no hysteresis and wants an input edge of 10 ns per volt or faster (SN74LVC1G08 p5); R159 into its input gives 12.1 ns/V. This is open for the owner ([6. The supplies](#6-the-supplies), "PG and RUN").
- The watchdog's output level at power-up, before the first kick, is unverified: the datasheet says only "glitch-free power-up reset".

### Where to read more

- `board/dual/circuit.py` (enable gates ~362, watchdog ~374, "THE STOP LINE" ~413, R158 and power-good ~1248, `FPGA_MUST` ~1288); `board/channel/circuit.py` ~485
- `board/dual/kicad/dual.kicad_sch`
- `fpga/dual/rtl/dual_top.v`, `fpga/dual/rtl/channel_core.v`, `fpga/dual/rtl/tang25k_top.v`
- `sim/18_can/README.md`, `sim/18_can/can.png`; `sim/14_closed_loop/README.md`, `sim/14_closed_loop/closed_loop.png`
- `sim/21_faults/README.md` and `faults.png` on branch `worktree-agent-a5f06cdf5fdd45424`
- `board/reviews/audit-2026-12-10.md` (0, 7); `board/reviews/fmea-2026-12-10.md` (H13, H23, H26)
- `board/decisions.md` (36, 41); `board/HANDOVER.md` (A5, A6, 3.2); `board/dual/BRINGUP.md` (stage 3)

## 8. CAN and the encoder ports

*The CAN link, the stop wire's parts, and the encoder ports with their 5 V supplies.*

### What you should take away

The CAN link and its stop wire pass through an isolator. They are arranged so that a pulled cable, a broken wire or an unpowered far side all read "stop". Each motor has its own encoder port with its own current-limited 5 V supply, so a shorted encoder cable cannot take down the board.

One question is still open: the voltage the encoder gets at full current (`board/decisions.md`, 42 s). One fix is decided but not yet copied everywhere: the encoder bias resistors are 2.2 kΩ in `circuit.py`, but the KiCad schematic still shows 4.7 kΩ.

### The CAN link

**CAN** is a two-wire bus (CANH and CANL) that several boards share. To send a **dominant** bit, a node pulls the two wires apart. To send a **recessive** bit, it lets go. A 120 Ω **end-of-bus resistor** at each end of the cable then pulls the wires back together (`sim/18_can/README.md`).

The CAN parts (`board/dual/circuit.py`, block 7):

- **U46 (TCAN1044AVDRQ1)** is the **transceiver**: it converts between the FPGA's logic levels and the levels on the bus wires. It runs from the cable's own 5 V.
- **U45 (ISO7763DWR)** is the **isolator**: it passes signals across a gap with no electrical connection.
  - The "far side" is the cable's side. It runs on the 5 V and ground that come in on the cable (`+5V_F`, `GND_F`). The battery side runs on the board's 3.3 V.
  - An output goes HIGH when its input side loses power (ISO p29, table 7-2). So every signal was arranged so that HIGH is the harmless level: recessive for CAN, "stop" for the stop line.
- **J7 and J8** are two identical 5-pin JST GH connectors, wired pin to pin, so the cable can run on to the next board.
- **R104 (120 Ω)** is this board's end-of-bus resistor. It is connected only when the **J9 "CAN END"** jumper is fitted, and that is done on the last board of the cable only.
- **D1 (ESD2CAN24DBZRQ1)** protects the two bus wires against static.

**What lesson 18 shows** (21 checks pass):

- With the weakest driver the datasheet allows, 1.68 V sits between the wires. A receiver needs 0.9 V.
- **Without the end resistors the bus does not work.** Letting go takes 12 µs, which is twelve bits at 1 Mbit/s.
- At 1 Mbit/s, two worst-case boards can share 15 m of cable.

Figure: `sim/18_can/can.png`.

### The stop line crosses the isolator "upside down"

The stop wire is one more wire in the CAN cable. It is held high to mean "run". The board must stop if the wire goes low, if it breaks, or if the cable is pulled out.

On the battery side, the answer is a signal called **RUN**: high lets the motors run. RUN and the watchdog together switch the gate drivers on and off ([7. Stop line and watchdog](#7-stop-line-and-watchdog)).

Lesson 18 found a fault in the design drawn on 2026-12-09. While the cable's 5 V (the isolator's far-side supply) is between 1.7 V and 2.25 V, the datasheet calls the isolator's outputs "undetermined" (ISO p29, note 1). In that band the old circuit could read "run" for up to 2.2 ms.

The fix (`circuit.py`, "THE STOP LINE"):

- **U54 (SN74LVC1G14)** is a **Schmitt inverter** on the far side. An inverter turns high into low and low into high. A Schmitt input has two switching levels, so a slow edge switches it only once. It turns "run" into LOW before the isolator.
- **U55 (SN74LVC1G02)** is a NOR gate on the battery side. Its output is high only when both its inputs are low. It gives RUN = NOT(STOP_ISO) AND NOT(FAR_LOST).
- `FAR_LOST` comes from a spare isolator channel with its input tied low. It reads high only when the far side has no power.
- So "run" needs two isolator outputs held LOW. The isolator can only do that while it is working.
- The NOR gate's output reaches RUN through a 10 kΩ resistor (R159), so that the 3.3 V regulator's power-good pin can hold RUN low ([6. The supplies](#6-the-supplies), "PG and RUN"; `decisions.md`, 41 h).

The stop wire's own parts:

- **R102 (10 kΩ)** is a pull-down to the cable's ground. An open wire therefore reads "stop".
- **R103 (10 kΩ)** is in series with the wire, between the connector and the inverter.
- **D2 (BAS16LT1G)** is a diode from the wire up to `+5V_F`.
- **R145 (2.7 kΩ)** is a **bleed resistor**: a resistor across the far side's 5 V that always draws a little current, 1.9 mA from the cable's 5 V.

What D2 and R145 do together:
- If 24 V is plugged onto the stop wire by mistake while the cable's 5 V is present, they keep the far side's 5 V from rising.
- If the cable's 5 V wire breaks while the stop wire is high, the stop wire cannot power the far side. The far side's rail reaches 1.19 V at most, under the isolator's 1.7 V, so the board stops.

How fast it stops: RUN falls below 0.8 V within 0.24 µs of the wire going low, and within 0.32 µs of the cable being pulled out (`sim/18_can/README.md`). How the gate drivers then switch off, and how long that takes, is in [section 7](#7-stop-line-and-watchdog).

**Not covered:**
- The stop wire must be driven to the cable's 5 V. A 3.3 V logic signal is not surely read as high.
- 24 V on the stop wire with the cable's 5 V absent powers the far side from the stop wire, and the board reads "run". The mistake is survived, not detected.
- A cable with 5 V and ground swapped is not survived (`board/decisions.md`, 42 p).

### The encoder ports

An **encoder** reports the rotor's position as two square waves a quarter step apart (A and B) and one pulse per turn (Z). Each motor has a 10-pin JST GH connector, **J10** (motor 1) or **J11** (motor 2). Pin 9 also carries the motor's thermistor (a temperature sensor) and pin 10 its ground return.

Two kinds of encoder can be plugged in:
- A **differential** encoder drives two wires for each signal, one going up while the other goes down. Noise that lands on both wires cancels.
- A **single-ended** encoder drives one wire against ground. An **open-collector** output is a single-ended output that can only pull its wire down.

The parts:

- **U48 (motor 1) and U50 (motor 2), AM26LV32EIPWR**, are **differential line receivers**. Each compares two wires with each other rather than one wire with ground.
  - The output is high when the + wire is 0.2 V above the − wire, and low when it is 0.2 V below (RX p4, p5).
  - Between those two levels the output is not defined: it may read either way (RX p8, p9).
- **AC termination.** Each pair has 120 Ω in series with 4.7 nF across it, connected through a solder jumper:
  - motor 1: R106, R110, R114 with C156 to C158 and JP1 to JP3;
  - motor 2: R119, R123, R127 with C159 to C161 and JP4 to JP6.

  A fast edge sees the 120 Ω, which matches the cable and stops the edge bouncing back. A steady level sees an open circuit, because the capacitor blocks steady current.
- **The jumpers are open as delivered.** Bridge them only for a differential encoder. A single-ended encoder on a bridged jumper reads correctly when turned by hand but loses counts at speed (lesson 19). Nothing on the board detects that mistake.
- **Bias resistors (the pull-ups).**
  - Each + wire is pulled up to 3.3 V: R107, R111, R115 (motor 1) and R120, R124, R128 (motor 2).
  - Each − wire sits at 1.65 V, halfway between two 4.7 kΩ resistors.
  - With nothing plugged in, this makes each receiver read a defined HIGH.
  - The pull-up also brings an open-collector encoder's wire back up, since that kind of output can only pull down.

**The + pull-up value differs between files.** Lesson 19 found that if the receiver's two inputs are unequal, an idle pair could sit at +68 mV, which is in the undefined band. So the + pull-up was changed from 4.7 kΩ to **2.2 kΩ**, which gives at least +479 mV (`decisions.md`, 42 q; `circuit.py` line 672).

These still show 4.7 kΩ:
- the KiCad schematic, `board/dual/kicad/dual.kicad_sch`, and the netlist made from it, `board/dual/out/dual.xml`;
- the comment at the top of block 8 in `circuit.py` (which also still says the jumpers are made at the factory);
- lesson 19's speed table. With 4.7 kΩ, an open-collector encoder on 2 m of cable manages 314 kHz, too slow for the fastest test motor's 464 kHz. With 2.2 kΩ the README gives 648 kHz, which is enough, but the table has not been redone.

A differential encoder with 2048 lines is fast enough for all five of lesson 16's motors. No encoder has been chosen yet; 2048 lines is a placeholder.

Figure: `sim/19_encoder_ports/encoder_ports.png`.

### The two 5 V supplies

**The cable's 5 V (`+5V_F`)** powers only the far side of the CAN isolator. **D3 (SMBJ5.0A)** absorbs short surges on it. It does not make a steady over-voltage on that pin survivable.

**The board's 5 V** comes from **U52 (TPS62933)**, a buck regulator. R135 and R136 set it to 5.004 V (`sim/17_supplies/README.md`; [6. The supplies](#6-the-supplies)).

Each encoder port takes the board's 5 V through its own **load switch**, a chip that turns a supply on and limits its current:
- U47 (motor 1) or U49 (motor 2), TPS2553DBVR;
- R105 or R118 (47.5 kΩ) sets the limit to 499 to 610 mA (LIM p16, p17).

**R143 and R144 (0.27 Ω)** sit between each switch and its connector. The switch takes about 2 µs to react to a short (a typical figure, not a guaranteed one: LIM p7). Without these resistors, a dead short at the connector's pins pulled the board's 5 V rail down to 3.5 V during that time. That is under the 3.6 V the FPGA module needs. With them, the rail dips only 0.33 V (lesson 19).

**Open** (`decisions.md`, 42 s):
- At 610 mA and at high temperature, the encoder gets 4.748 V even if the board's 5 V were exactly 5 V. The 4.75 V it is compared with is an allowance, since no encoder is chosen. Once the regulator's own tolerance is counted, no value of the series resistor gets the encoder 4.75 V at 610 mA. The owner decides.

**A known limit:** the switches' FAULT pins are left unconnected, so the FPGA is not told about a short. It only sees the encoder's signals stop (`circuit.py`, block 8, "TWO DIFFERENCES"; a design decision with no reference).

**Not covered:**
- Static protection on the six signal wires: the board relies on the receiver's own rating (`decisions.md`, 40 f). U56 and U57 (TPD4E1U06DBVR) guard only the 5 V pin and the thermistor pin.
- Whether the 0.27 Ω resistors survive the first 2 µs of a dead short (about 14 A). Their datasheet gives no pulse rating.

### What this section does not cover

Each part above lists its own gaps: the stop line and the two 5 V supplies under **Not covered**, the encoder's supply voltage under **Open**. The CAN link's limits are in lesson 18 (`sim/18_can/README.md`).

### Where to read more

- `sim/18_can/README.md`, `sim/18_can/can.png`
- `sim/19_encoder_ports/README.md`, `sim/19_encoder_ports/encoder_ports.png`
- `sim/17_supplies/README.md`
- `board/dual/circuit.py`: blocks 7, 8 and 3, "THE 3.3 V RAIL MUST BE GOOD", and `OPEN`
- `board/decisions.md`: entries 40 b to f, 41 c and h, 42 b, p, q and s
- `board/features.md`: blocks 7 (CAN) and 8 (position sensor port) in the table "How far the cut-down board is drawn". Block 7's row still describes the Zener diode that was removed on 2026-12-10.

## 9. The FPGA module

*Socket, pins, clock and loading.*

### What you should take away

The FPGA (a chip whose logic is set by a file loaded into it) is not soldered to this board. It sits on a small bought board, Sipeed's Tang Primer 25K module, which plugs into two 60-pin sockets. Our board does four things for it: it powers it, it holds every motor line off while the FPGA starts, it brings the programming pins out to a header, and it connects 41 signals to it. The module's 50 MHz clock is turned into the 36 MHz the design needs by a PLL inside the FPGA. The design has been built for this exact chip with open-source tools, but it has never been loaded into a real module.

### The module and its two sockets

The module carries a Gowin GW5A-LV25MG121N FPGA, its flash memory (the chip it reads its design from at power-up) and its own voltage regulators (`fpga/dual/README.md`; `board/dual/circuit.py`, block 2). The module is 22.86 × 17.78 mm. It has four 1.7 mm holes at the corners of a 19.05 × 13.97 mm rectangle. These sizes come from Sipeed's outline drawing; nobody has measured a real module.

On our board the sockets are **J12** and **J13**. Sipeed calls them J1 and J2, and this guide uses Sipeed's names when it gives pin numbers (`board/dual/kicad/dual.kicad_sch`: J12 is "MODULE J1", J13 is "MODULE J2"). Both are Hirose DF40C-60DS-0.4V(51): 60 contacts each, 0.4 mm apart. Hirose rates each contact at 0.3 A and 50 V (Hirose DF40 catalogue p5, cited in `circuit.py`).

Rules for the layout (`circuit.py`, "WHICH PAD IS PIN 1, AND WHERE THE TWO SOCKETS GO"):
- Both sockets face the same way, their centres 13.97 mm apart (from Sipeed's own footprint file).
- Nothing goes under the module. The module has parts on its underside whose heights are not given (Sipeed's outline drawing).
- The module stands 1.5 mm above our board (Hirose p8). Hirose advises against holding a board up by its connectors alone (p21), so the four holes take 1.5 mm spacers.

**Not prevented:** the plug has no key (no shape that only fits one way), and the hole pattern is symmetric. So the module can be plugged in turned half a turn, which puts 5 V on the wrong pins. Only a printed outline on the board with one corner marked guards against it (`circuit.py`; `board/features.md`, row 2 of the two-channel table).

### Supplies to the module

- **5 V:** Sipeed's J2 pins 52, 54, 56, 58 and 60 take the board's +5V. Five contacts at 0.3 A each can carry 1.5 A; the board allows 200 mA for the module (lesson 20, part 4). The module's real running current is **not known**: neither Sipeed nor Gowin publishes one. So 200 mA is an allowance (a figure assumed, not sourced), to be measured on the first module (`circuit.py`, "THE MODULE'S CURRENT"). [Section 6](#6-the-supplies) shows how much room the 5 V chain leaves for it.
- **Bank supplies:** a *bank* is a group of FPGA pins that share one supply, and that supply sets the voltage their signals swing to ([6. The supplies](#6-the-supplies), "About 1 V: made on the module"). VCCIO0/1, VCCIO2/3 and VCCIO6/7 all go to the board's +3V3, so every signal on the board is 3.3 V. Banks 4, 5 and 10 are fed inside the module from the module's own 3.3 V (`circuit.py`, "THE MODULE'S SUPPLIES").
- **Capacitors:** C149, C150 and C151 (100 nF each) at the three bank supplies; C152 (10 µF) and C153 (100 nF) at the 5 V pins. Their values have no source: "no reference, design decision".
- **Open review point:** Gowin asks for a ferrite bead (a small part that blocks high-frequency noise) and a capacitor on each FPGA supply (Gowin UG987 section 2.4, figure 2-1), and Sipeed's own base board has a bead on each bank supply. This board has none (`board/reviews/pins-2026-12-10.md`, P41).

### Which pin carries what

The board uses 41 of the module's 75 FPGA pins for signals and 4 for programming (`board/features.md`). Each module pin connects to one *ball* (a solder contact under the FPGA chip). The rules, from `circuit.py`, "WHICH PIN CARRIES WHAT":
- Motor 1 is on J2, banks 2 and 3, plus its three encoder inputs on bank 5.
- Motor 2 is on J1, banks 7 and 6.
- CAN, the watchdog and SYS_OK are on J1, bank 1.
- No pin is used that also has a job while the FPGA loads its design. Two encoder lines were moved to keep this rule: M1_ENC_A went to J2 pin 7 and M1_ENC_Z to J2 pin 9 (`board/decisions.md`, 39 f).

The full table is in `circuit.py`, "THE TABLE FOR THE FPGA'S CONSTRAINT FILE". `fpga/dual/make_cst.py` writes the FPGA's pin file, `tang25k.cst`, from that table, and `fpga/dual/test_cst.py` checks that the two agree.

**Open review point:** bank 5 is powered by the module's own 3.3 V, but motor 1's encoder receiver (U48), which drives three bank-5 pins, is powered by the board's +3V3. Nothing makes one rail come up before the other, so the receiver may drive pins of a bank that has no supply yet (`pins-2026-12-10.md`, P33).

### While the FPGA is loading

For some hundreds of milliseconds after power-on, the FPGA drives none of its pins (lesson 20, part 2). Instead each pin is pulled up by a weak current inside the chip. A pull-down resistor (explained in [section 7](#7-stop-line-and-watchdog)) holds a line low against that.

The 17 lines that must stay low (the twelve switch commands, the two enable requests, the two trip resets and the watchdog kick) each have a 1.5 kΩ pull-down. Gowin's data sheet gives the pull-up current as 400 µA at most on its strongest setting (DS1103 table 3-16). Lesson 20 shows that even against 400 µA a line sits at 0.61 V, under the 0.8 V that the logic gates still read as low. Gowin's manual says this part actually uses its weaker "Medium" pull-up while loading (UG987 section 3.3.1): 150 µA at most, which gives 0.23 V (`sim/20_module_socket/README.md`).

The cost: 2.2 mA from the module for each line the FPGA later drives high (`features.md`, two-channel table, row 1).

### Start-up resistors and the programming header

*JTAG* is a standard four-wire port used to program chips. Its wires are a clock (TCK), a mode line (TMS), data in (TDI) and data out (TDO). The board brings it out on **J14**, a six-pin header: pin 1 MOD_3V3, 2 GND, 3 TCK, 4 TDO, 5 TDI, 6 TMS. The pin order is ours: "no reference, design decision" (`circuit.py`).

MOD_3V3 is the module's own 3.3 V output (J2 pins 46, 48, 50). It is the supply of the programming pins, so the header's reference pin and the pull-ups use it. Nothing else may be hung on it, and it is never joined to +3V3 (`circuit.py`).

The module has no pull resistors on its start-up and programming pins, so the board adds four, all 4.7 kΩ (`circuit.py`, "THE START-UP RESISTORS"; `dual.kicad_sch`):
- **R139** pulls READY up to MOD_3V3. READY is *open-drain*: it can pull the line low but cannot drive it high, so it needs a pull-up (Gowin UG987 figure 3-1). If READY is held low the FPGA does not load at all (`circuit.py`).
- **R140** pulls DONE up to MOD_3V3. DONE is open-drain too (UG987 figure 3-1).
- **R141** pulls TCK **down** to ground (UG987 figure 4-1).
- **R142** pulls TMS up to MOD_3V3. After loading, the same ball becomes SSPI_CSN, the chip-select of a second programming mode; the pull-up keeps that mode switched off (UG987 section 4.1.1).

RECONFIG_N (J2 pin 13) is left unconnected; it has a weak pull-up inside the chip. The MODE pins, which choose where the FPGA loads from, are wired inside the package so that it loads from the module's own flash (Gowin UG985, MG121N pin list).

**Open:** J14's ground is the battery's negative. A programmer plugged into a computer's USB port joins the computer's ground to the battery (`decisions.md`, 42 j).

### The clock and the PLL

The clock is on the module, not on this board: a 50 MHz oscillator, Y1100, feeds ball E2 (Sipeed's module schematic, p3, cited in `circuit.py`). The design is written for a 36 MHz clock.

A *PLL* (phase-locked loop) is the FPGA's own clock multiplier. It steers an oscillator inside the chip until that oscillator, divided down, keeps step with the incoming clock. Its settings are in `fpga/dual/rtl/tang25k_top.v`, with formulas from Gowin UG306 p71 and limits from DS1103 table 3-37:
- 50 MHz ÷ 1 = 50 MHz at the phase detector, the part that compares the two clocks (allowed: 19 to 87.5 MHz).
- × 18 = 900 MHz for the oscillator inside (allowed: 700 to 1400 MHz).
- ÷ 25 = exactly 36 MHz out.

`test_cst.py` (part 4) tries every whole-number divider: 900 MHz is the only oscillator frequency that gives exactly 36 MHz.

**The hold.** The PLL's LOCK signal says it is keeping step, but it can flicker while it settles. Gowin asks that it be watched for at least 2 ms (UG306 p74). So the design counts the PLL as locked only after LOCK has stayed high for 2.62 ms without a break (2^17 ticks of the 50 MHz clock). Until then, and again the moment lock is lost, `tang25k_top.v` drives the 17 pulled-down lines low, drives the converters' clock and data lines low, and leaves the chip selects and CAN_TX undriven. The board's own resistors then hold the chip selects at "not selected", and the isolator reads an undriven CAN_TX as "leave the bus alone" (`fpga/dual/README.md`, "The hold").

**Not verified:** the PLL's loop-filter settings (the values that set how the PLL settles). These are chosen by the open tool, gowin_pack, rather than by Gowin's own software. Whether the PLL locks with them is not known. Nor is the jitter (timing wobble) that comes from bringing E2's clock to the PLL over the chip's ordinary clock wiring (`fpga/dual/README.md`, "The PLL").

### How the FPGA is loaded

Building the design (yosys, then nextpnr, then gowin_pack) makes `fpga/dual/build/tang25k.fs`, 6,269,796 bytes. It uses 78 % of the part's logic cells (18,028 of 23,040) and could run at 65.7 MHz against the 36 MHz needed (`fpga/dual/README.md`).

At power-up the FPGA loads from the module's flash. Writing that flash through J14 needs a loader program, which must be open source. **No loader has been chosen, and nothing has been loaded into a module** (`fpga/dual/README.md`, section 4).

### What this section does not cover

- The FPGA's own pin timing.
- The instant each pin changes from pulled-up to driven, and whether a pin can pulse then.
- The module's real current.
- The start-up resistors and the programming pins: lesson 20 does not simulate them.

Lesson 20 and `fpga/dual/README.md` list these as not covered.

### Where to read more

- `board/dual/circuit.py`: block 2, "the module's socket", and "WHILE THE MODULE IS LOADING"
- `board/dual/kicad/dual.kicad_sch`: J12, J13, J14, R139 to R142, C149 to C153
- `sim/20_module_socket/README.md` and `sim/20_module_socket/module_socket.png`
- `fpga/dual/README.md`, `fpga/dual/rtl/tang25k_top.v`, `fpga/dual/make_cst.py`, `fpga/dual/tang25k.cst`
- `board/features.md`, two-channel table rows 1 and 2; `board/decisions.md`, 39 e, f and g, 42 j
- `board/reviews/pins-2026-12-10.md`: P33 and P41
- `board/datasheet-log.md`: "The two-channel board: the last five" (Sipeed and Gowin documents)

## 10. The control design in the FPGA

*What happens in each PWM period.*

### What you should take away

Every 50 µs, each channel's logic does the same four jobs, in order:

1. it reads the motor currents;
2. it turns them into two numbers it can control: the current that makes torque, and the current along the magnets;
3. it works out new switch timings;
4. it checks for faults.

The limits, field weakening, motor identification and the safety state machine all run on that same once-a-period
rhythm. All of it has been tested only in simulation (lessons 14 to 16). None of it has run on a real FPGA.

### The rhythm: one PWM period

**PWM** and the **half-bridge** are explained in [section 1](#1-the-whole-board-in-one-page) and
[section 2](#2-the-power-stage): how long the top switch of each half-bridge stays on in each period sets the
*average* voltage on its motor wire. Here is how the FPGA keeps that rhythm.

- **The clock.** The design runs on a 36 MHz clock, so one tick is 27.8 ns.
- **The period.** A counter counts up from 0 to `HALF = 900` and back down again. That is 1,800 ticks: 50 µs, or
  20 kHz (`fpga/trial/rtl/pwm3.v`; `sim/14_closed_loop/README.md`).
- **The compare value.** Each phase has a number. Its top switch is on while the counter is below that number. A
  larger number means a longer on-time and a higher average voltage.
- **Dead time.** This is a short gap during which both MOSFETs of one half-bridge are off ([section 2](#2-the-power-stage),
  "Dead time"). It is `DEAD = 15` ticks, about 0.42 µs (`fpga/trial/rtl/pwm3.v`;
  the value is set in `fpga/dual/rtl/dual_top.v` and `channel_core.v`).

`fpga/dual/rtl/dual_top.v` holds:

- two copies of `channel_core.v`, one for each motor;
- one CAN register block for each channel (`can_regs2.v`). A **register** is a numbered setting or reading that the
  host computer writes or reads over CAN;
- one `identify.v`, which the two channels share.

### Step 1: sampling the currents

**When.** The currents are read near the top of the count. That is the middle of the time the low-side switches are
on. The read is not exactly at the top, though: it comes `SAMPLE_LAG = 58` ticks (1.6 µs) later. That lag is three
delays added up (`channel_core.v` header; lesson 14, finding 4):

| Delay | Size | Source cited in `channel_core.v` |
|---|---|---|
| the DRV8353 gate driver passing each edge on | 0.2 µs | SLVSDY6A p12 |
| the INA240 current amplifier | 0.4 µs | SBOS662C p5 |
| the fast filter (1 kΩ, 1 nF) | 1.0 µs | |

**How.** `ads7038_link.v` reads the channel's two ADS7038 converters. A **converter** (ADC) turns a voltage into a
number, here 12 bits. The reads go like this:

- Phases A and B are sampled at the same instant.
- Phase C and the bus voltage are sampled next, about 2.0 µs later. That is 71 ticks: 22 ticks of gap and 48 ticks
  of data in `ads7038_link.v`, plus one.
- The current loop uses only A and B.
- Phase C is used for a check. It is corrected back to A and B's moment, and then the three are checked to see
  that they add up to zero (lesson 15, finding 3).

**A known mistake in that correction.** `channel_core.v` assumes the gap is 5.3 µs (`C_LATE = 27`), and lesson 15
says the same. The review confirmed that the real gap is 1.97 µs. So phase C is over-corrected by almost three times
(`board/reviews/lessons-dual-2026-12-10.md`, fpga-11). This is not fixed yet.

**Where "zero current" is.** The reading for zero current is measured, not assumed. Each time the bridge starts, all
three legs are driven alike for 40 periods (2 ms). Driven alike, no current flows. The last 32 readings of each phase
are averaged and kept as that phase's zero (`ZERO_SKIP = 8`, plus 32, in `channel_core.v`; lesson 15, finding 6). If
the rotor moves by even one sensor count during this, the new measurement is dropped and the zeros from the last
start are kept.

### Step 2: Clarke, Park and the current loop

`fpga/dual/rtl/foc_core2.v` does this step in 66 ticks (1.8 µs). It uses one multiplier and one adder over and over.
The multiplier is one of the FPGA's own multiplier blocks (`mul_dsp.v`).

- **Clarke** turns the three phase currents into two currents at right angles to each other, called alpha and beta.
- **Park** rotates alpha and beta by the rotor's electrical angle. The result is two currents:
  - **d**: the current along the magnets;
  - **q**: the current across the magnets. Only q makes torque.
- Two **PI controllers**, one for d and one for q, each give a voltage. "PI" means proportional plus integral. Each
  output is a gain times the error, plus a running sum of the error. The two gains are `kp` and `ki`, in registers 3
  and 4.
- **Inverse Park and inverse Clarke** turn the two voltages back into three, one for each phase.
- **Centring** then shifts all three by the same amount, so that they sit evenly about the middle. This gives about
  15 % more voltage than plain sine-wave PWM. The results become the three compare values.

**The number format.** The numbers are in **Q15**: a 16-bit fraction in which 32,768 would mean 1.0.

- A current of 1.0 is the converter's full scale, 165 A (`channel_core.v`, "Q15 of 165 A").
- A voltage of 1.0 is the bus voltage divided by √3 (lesson 15, finding 1).

**Fixes the simulations forced.** Each one is in the code now.

- **No wind-up.** Wind-up is a running sum that keeps growing while the output can no longer follow it. Here a sum
  stops growing while its output is at the voltage limit and the error pushes further (lesson 15, finding 2).
- **Back-EMF feed-forward.** Back-EMF is the voltage a turning motor makes by itself, like a generator. Speed times
  the constant in register 29 is added to the q voltage ahead of time (lesson 15, finding 4).
- **Angle a period ahead.** The new voltages are applied over the next period, and the rotor turns on in the
  meantime. So the trip back to three phases uses the angle the rotor will have one period later (lesson 15,
  finding 5).
- **Angle at the moment of reading.** The currents are rotated by the angle they had when they were read, not by
  the angle when the sums start, which is later (lesson 15, run 5, "the fault found").
- **Carried rounding.** Each compare value is a whole number of ticks. What its rounding leaves over is carried into
  the next period, so the average voltage comes out exact (lesson 16, finding 1).

### Step 3: the outer loop and the limits on the target

`fpga/dual/rtl/motion.v` runs once every 20 periods (1 ms). Register 6, bits 3:2, picks the mode:

- **mode 0, torque.** The current asked for in register 1 passes straight through.
- **mode 1, speed, and mode 2, position.** The outer loop works out the current itself. Register 1 then becomes the
  current limit.

Before that current reaches the inner loop, `channel_core.v` applies these limits, in this order:

1. **Battery current limits.** Register 30 limits the current drawn from the battery, and register 31 the current
   sent back into it when braking. 0 means no limit. The battery current is worked out from the loop's own numbers as
   √3/2 × (vd·id + vq·iq), so no extra sensor is needed. Lesson 15 measured 15.0 A and 14.7 A drawn with 15 A set,
   and 8.0 A returned with 8 A set.
2. **The whole current in the windings.** Register 32, 70 A after reset. The torque current and the field-weakening
   current (below) are at right angles, so a winding carries √(id² + iq²). The code uses a quick estimate of that:
   the larger plus 3/8 of the smaller. In lesson 15, run 5, with 70 A asked and up to 60 A of field weakening, the
   current never went above 73.0 A.
3. **Rate of change.** The target moves by at most 8 A per period (`I_SLEW`).

### Field weakening

**Field weakening** means putting current *against* the magnets (negative d current). That lowers the voltage the
motor makes by itself, so it can spin faster than the battery voltage alone would allow. **Base speed** is the speed
above which field weakening is needed.

- **The setting.** Register 6, bits 15:8, sets the most current it may use, in amps. 0 turns it off.
- **How it works.** A running sum holds the applied voltage at about 95 % of the most the PWM can make.
- **What it gave.** Lesson 15 reached 15,600 rpm, against 13,300 rpm without it, with 30 A allowed.
- **What it costs.** It makes no torque and it heats the motor.
- **Why it is also a safety setting.** If the bridge stops while the motor is above base speed, the motor's own
  voltage is above the battery's. Current then flows back through the MOSFETs' built-in diodes without being asked
  for. Lesson 15 measured 12.5 A at 15,600 rpm. With this motor 30 A is safe; much more is not, and nothing in the
  FPGA stops it (`sim/15_limits/README.md`). [5. Protection](#5-protection), "No brake resistor", shows what this means for the bus.

### Identify

**Identify** finds out what motor is connected. (The host's side of it is in [11. The host side](#11-the-host-side).) To start it, write 1 to register 16, with a test current in
register 17. `fpga/dual/rtl/identify.v` then takes about 1.1 s to measure:

- resistance and inductance;
- the number of pole pairs;
- which way the sensor counts, and its offset;
- the back-EMF constant.

It then sets the current-loop gains itself.

There is only one copy on the FPGA, and it serves both channels, one motor at a time. That saves about 3,700 logic
places (`sim/16_identify/README.md`, which cites `board/decisions.md` 38). In simulation it measured five made-up
motors within its tolerances (`sim/16_identify/README.md`).

### The state machine and faults

`fpga/trial/rtl/safety.v` decides whether the bridge may run. It has three states:

- **OFF:** all switches off.
- **RUN:** the current targets are followed.
- **RAMP:** both targets step towards zero, then the state goes to OFF. If zero is not reached within 2,000 periods
  (100 ms), it goes to OFF anyway.

**Leaving OFF** needs all of these:

- a run request (register 0, bit 0);
- a **heartbeat** within the last 200 periods (10 ms). A heartbeat is any write to register 5. It tells the FPGA the
  host is still alive;
- no latched fault. A **latched** fault stays set until the host clears it (register 0, bit 1);
- the gate driver's nFAULT line high, which means the driver reports no fault;
- the board's trip latch clear;
- the converters set up and ready;
- every multiplier block has passed its start-up self-check. If one has not, status bit 10 says so
  (`fpga/dual/README.md`).

**Faults that go straight to OFF** and stay latched until cleared:

- more than 80 A on any phase for 3 periods in a row;
- the three currents not adding up to zero, within 5 A (`SENSE_LIMIT`), for about 19 periods in a row. That is 16
  periods counted in `channel_core.v` (`SENSE_N`), then 3 more in `safety.v` (`TRIP_N`).

**What goes to RAMP instead:**

- **A lost heartbeat.** This also latches a link fault, so the host must clear it before running again.
- **A dropped run request.**

If the motor is above base speed at that moment, it brakes first at 10 A (`I_BRAKE`), with field weakening kept on.
It switches off only when field weakening has let go (lesson 15, run 5).

**Waiting for the gate driver.** Before the loop runs, the code waits 1.2 ms (`WAKE`, 24 periods). The DRV8353 gate
driver takes up to 1 ms to wake after its ENABLE pin goes high (SLVSDY6A p12, as cited in `channel_core.v`).

**The board's own hardware trip** ([5. Protection](#5-protection)). It acts at 80 A, or at about 60 V on the bus (60.3 V at rest,
`board/dual/circuit.py`), and cuts the gates by itself. The FPGA then only stops its loop and latches `tripped`
(`channel_core.v` header). Status register 8 reports every one of these flags (`can_regs2.v`).

### What this section does not cover

- **Real hardware.** Nothing has been loaded into a module (`fpga/dual/README.md`).
- **Gate driver settings.** They are never written. `dual_top.v` holds the driver's chip select high, so the DRV8353
  runs on its reset settings: 1 A to turn a MOSFET on, 2 A to turn it off, and its own 100 ns dead time. `drv8353_cfg.v`
  exists but is not wired in (`board/reviews/lessons-dual-2026-12-10.md`, fpga-1 to fpga-4, fpga-6, fpga-7 and
  fpga-10, citing SLVSDY6A p60 to p62). The settings proposed are in [3. The gate driver](#3-the-gate-driver).
- **No temperature reading.** The MOSFET temperature input is not read, so there is no over-temperature cut
  (fpga-5).
- **Sampling.** The currents are read once per period, not at each phase's best moment (fpga-8). The 1.6 µs lag is
  right for the fast filter only (fpga-9).
- **Phase C's correction.** It assumes 5.3 µs where the real gap is about 2.0 µs (fpga-11, above; [4. Current sensing](#4-current-sensing), "Errors, and what is open").
- **Trip response.** On a hardware trip the FPGA goes to RAMP, not straight to OFF (`board/reviews/fmea-2026-12-10.md`,
  H13). The FPGA has no over-voltage action of its own.
- **Limits the FPGA must keep but does not yet.** `board/features.md` lists three, and `board/dual/check.py` part 13
  reports them as OPEN (`board/decisions.md` 41 a, d, k):
  - back-EMF under 58 V line to line;
  - about 35 A held in both motors at once;
  - a stop when `sys_ok` is low.
- **Placeholders, not yet chosen:**
  - 8,192 encoder counts per turn;
  - the trip and timeout figures in `safety.v`;
  - `SENSE_LIMIT` and `SENSE_N` in `channel_core.v`;
  - the CAN identifier in `dual_top.v`.

### Where to read more

- `fpga/dual/rtl/channel_core.v`, `foc_core2.v`, `identify.v`, `motion.v`, `ads7038_link.v`, `can_regs2.v`,
  `dual_top.v`, `mul_dsp.v`
- `fpga/trial/rtl/safety.v`, `pwm3.v`
- `fpga/dual/README.md`, `fpga/dual/DRV8353.md`
- `sim/14_closed_loop/README.md` and `sim/14_closed_loop/closed_loop.png`
- `sim/15_limits/README.md` and `sim/15_limits/limits.png`
- `sim/16_identify/README.md`
- `board/decisions.md` (entries 37, 38, 41), `board/features.md`
- `board/reviews/lessons-dual-2026-12-10.md`, `board/reviews/fmea-2026-12-10.md`

## 11. The host side

*CAN frames, the motorctl library, identification and tuning.*

### What you should take away

A computer (the **host**) controls each motor channel by reading and writing **registers** in the FPGA (the board's programmable logic chip). A register is one numbered 16-bit number; each channel has 33 of them, numbered 0 to 32. The host reaches them over CAN FD. The Python package in `host/motorctl` turns amperes, rpm and turns into those numbers. It also keeps the motor safe by sending a regular "I am still here" message, the **heartbeat**. It has been tested against the board's real Verilog (the FPGA's source code) in simulation. It has never been run against a real CAN adapter, a real board or a real motor. The speed and position loops still have no method for choosing their gains.

### The wire: from the host's adapter to the FPGA

**CAN** is the two-wire bus (CANH and CANL) explained in [8. CAN and the encoder ports](#8-can-and-the-encoder-ports), which also describes the parts in its path: the transceiver U46, the isolator U45, the static protection D1, and the end-of-bus resistor R104 (120 Ω, 1206 size) with its jumper J9 "CAN END" (fit the jumper only on the last board of a cable). **CAN FD** is CAN's newer form. It allows longer messages and can switch to a faster bit rate for the data part of each message.

Three details matter to the host:

- **The connector.** The cable comes in on J7 "CAN 1" and J8 "CAN 2", two identical JST GH 5-pin connectors wired pin to pin. Pins: 1 +5V_F, 2 GND_F, 3 CANH, 4 CANL, 5 the stop wire (`board/dual/circuit.py`, block 7; references from `board/dual/kicad/dual.kicad_sch`).
- **The transceiver's speed.** U46 (TCAN1044AVDRQ1) turns the logic "send" signal into the bus's two-wire form, and the bus back into a logic "receive" signal. Its datasheet gives CAN FD up to 5 Mbit/s (`circuit.py` comment citing TCAN1044A-Q1 p1).
- **What was simulated.** Lesson 18 shows the path works at 1 Mbit/s with time to spare: two worst-case boards can share 15 m of cable. Without the end resistor the bus does not work (`sim/18_can/README.md`, figure `sim/18_can/can.png`).

### The frames: what the host actually sends

A **frame** is one CAN message. The protocol lives in `fpga/dual/rtl/can_regs2.v`, which itself calls it a PLACEHOLDER (a first version, to be replaced). The host's copy of it is `host/motorctl/protocol.py`.

- Each frame has an 11-bit **identifier** (the number that says who a frame is for) and three data bytes. It never switches to the faster bit rate. The bit rate is 1 Mbit/s: one bit lasts 36 clocks of the FPGA's 36 MHz clock, and the bit is read 29 clocks in, at 81 % of the bit (`fpga/can/can_fd.v`, line 30).
- Channel 1 listens on `0x100`, channel 2 on `0x110` (`fpga/dual/rtl/dual_top.v`: `CAN_ID + 16 * n`).
- Byte 1 is the register address. Add `0x80` to make it a write. Bytes 2 and 3 are the value, high byte first. The address field can hold 0 to 63; only 0 to 32 are used.
- A read is answered with one frame on the identifier one higher (`0x101`, `0x111`). A write is not answered.
- There is no sequence number, and no check beyond CAN's own checksum.

Example: "5 A of torque current on channel 1" is identifier `0x100`, bytes `81 03 E1`. That is a write (`0x80`) to register 1, value `0x03E1` = 993. The sum is 5 / 165 × 32768 = 993 (`host/motorctl/registers.py`); one step is about 5 mA.

One known weakness: if the host sends a second read before the first reply has gone out, only one reply comes back, and it carries the second answer (`board/reviews/lessons-dual-2026-12-10.md`, item fpga-15). The library avoids this: each `Channel` object asks one question at a time. Whether to fix it in the FPGA, or only to write down "wait for the reply", is the owner's choice.

### The registers and their units

`host/motorctl/registers.py` lists all 33, each with its unit and the file it was read from. The ones you will use most:

| Register | What | Unit |
|---|---|---|
| 1 | torque current target; in speed and position modes, the current **limit** instead | 5 mA steps |
| 5 | heartbeat: write anything | - |
| 7 | speed target, or position target | speed: encoder counts per ms, 7.32 rpm a step. Position: counts, 8192 a turn, so -4 to +4 turns |
| 8 | status word (state, faults) | bits |
| 32 | the most current allowed in the windings; 70 A after reset | 5 mA steps |

Register 0 is "run" (bit 0) and "clear faults" (bit 1). Registers 30 and 31 are the battery current limits, drawing and charging. Register 6 holds the mode (torque, speed or position). The status bits are tabled in `host/README.md`. Watch bit 5, `driver_ok`: it is the one where **0** means trouble (the gate driver reports a fault).

### The library: why its methods are shaped the way they are

`host/motorctl/controller.py` gives a `Channel` object, one per motor channel. Each rule below was read from the Verilog, and the file cites the lines.

- **Heartbeat.** A PWM period is 50 µs on this board ([section 2](#2-the-power-stage)). If register 5 is not written for 200 PWM periods (10 ms), the board ramps the current down (up to about 100 ms), switches off and sets `fault_link`. `heartbeat_running()` starts a thread that writes register 5 every 2 ms. When it ends it writes "stop" first, so the board stops on command rather than by noticing the silence.
- **The run request is remembered.** A "run" written while no heartbeat is arriving waits in the register, and starts the bridge when the next heartbeat arrives. So `enable()` sends a heartbeat first, then waits until the status says RUN and "gate driver awake". If the channel does not start, it takes the run request back.
- **Faults clear only while OFF.** A clear sent while the channel is still ramping down is ignored, with no sign. So `clear_faults()` stops, waits for OFF, clears, and reads the status back.
- **Register 1 changes meaning with the mode.** When changing mode, the library writes 0 to register 1 first, then the target (and gains, if given), then the mode, and only then the limit. At no step is a limit read as a torque.
- **Limits are checked.** A battery limit smaller than one 5 mA step is refused: it would round to 0, which the board reads as "no limit". A winding limit above 70 A is refused unless insisted on, because at 76 A the current's ripple reached the board's 80 A hardware trip (`registers.py`, citing `can_regs2.v` and lesson 15). The trip and its margins are in [5. Protection](#5-protection).

### The command line

Run `python3 -m motorctl` from `host/`. `--sim` uses a board simulated in Python; without it, `--interface socketcan --bus can0` uses a real adapter (untested). The commands (`host/motorctl/cli.py`) are: status, the register list, self-test, raw register reads and writes, clearing faults, identify, save and load, limits, and timed torque, speed and position runs. Exit status: 0 done, 1 a check failed or the board refused, 2 wrong usage.

### Identification: the board measures the motor

**Identification** means the board finds out the motor's figures by itself. The FPGA's side is in [10. The control design in the FPGA](#10-the-control-design-in-the-fpga), "Identify". You give one number: a test current that is safe for that motor. The FPGA (`fpga/dual/rtl/identify.v`) then measures the motor's resistance, inductance, pole pairs, sensor direction and sensor offset, and its **back-EMF constant** (the voltage the motor makes per unit of speed). From these it sets the current loop's gains, aimed at a 1 kHz loop, and the back-EMF figure the loop uses. It takes about 1.1 s, and **the motor turns** (`sim/16_identify/README.md`).

The host's part (`host/motorctl/identify.py`) reads registers 21 to 29 and repeats lesson 16's sums line for line. Two differences from the lesson:

- register 24 holds only the low 16 bits of the movement count (no sum uses it);
- the bus voltage is read when the results are read, not at the moment of measuring.

The measured resistance includes the board's own 3.2 mΩ (one MOSFET, 2.7 mΩ, and the 0.5 mΩ shunt), so the library prints both the measured figure and the winding alone. Lesson 16 tested the FPGA's identification, in simulation, on five made-up motors from 25 to 350 mΩ. `host/tests/test_identify.py` checks the host's sums against lesson 16's own lines.

`identify --save motor.json` stores the six registers a motor needs (pole pairs, sensor offset, direction, the two current-loop gains kp and ki, and the back-EMF figure). `load` puts them back, and only while the channel is OFF.

### Tuning: what is and is not done

- **Current loop:** tuned by identification. `gains_by_rule()` in `identify.py` repeats the rule, so you can compare.
- **Speed and position loops:** **not tuned by anything.** Their gains, g1 and g2 (registers 12 and 13), reset to 0. The `speed` and `position` commands keep whatever the board holds unless `--g1`/`--g2` are given, so after a power-up they run with zero gains. No document says what values to use. Lesson 14 used about 2470 and 1976 for an assumed rotor inertia (how hard the rotor is to speed up), and inertia is not measured (`board/reviews/ship-readiness-2026-12-10.md`).
- **Nothing is stored on the board.** Every power-up resets pole pairs to 7, the gains to 0, and the charging limit to 0 ("no limit"). So each power-up needs `clear`, `load`, `limits` before running (same review).
- **The winding limit is not tied to inductance.** With the limit at 70 A, a motor with less than about 12.9 µH per winding, on a 60 V bus, can have enough ripple to reach the hardware trip (79.7 A, the "80 A" above) (`board/reviews/lessons-dual-2026-12-10.md`, owner-decision-1). The owner chooses the fix.

### What the checks cover, and what they do not

Five test files in `host/tests/` check the library: frames against bytes worked out by hand, against the project's reference CAN FD encoder, and against `can_regs2.v` run in Verilator (a simulator for Verilog) one clock at a time (`host/README.md`, "The tests"). They are **not part of `make check`**.

Not covered:

- a real adapter (`PythonCanTransport` was written from memory of the `python-can` package, which is not installed);
- the SocketCAN set-up command (the Linux command that sets the adapter's bit rate);
- heartbeat timing on a real, busy computer;
- both channels on one bus at once;
- a real board or motor. The simulated board behind the registers has no motor and no ramp-down.

`selftest` expects 36 to 60 V on the bus, so it fails at the 24 V bench voltage that bring-up uses (`ship-readiness-2026-12-10.md`).

### Where to read more

- `host/README.md`, `host/motorctl/protocol.py`, `host/motorctl/registers.py`, `host/motorctl/controller.py`, `host/motorctl/identify.py`, `host/motorctl/cli.py`
- `fpga/dual/rtl/can_regs2.v`, `fpga/can/can_fd.v`, `fpga/dual/rtl/identify.v`
- `board/dual/circuit.py` (block 7, CAN), `sim/18_can/README.md`, `sim/18_can/can.png`
- `sim/16_identify/README.md`
- `board/reviews/ship-readiness-2026-12-10.md` (firmware-host items), `board/reviews/lessons-dual-2026-12-10.md`

## 12. How we know

*The checks behind each claim.*

### What you should take away

The project's rule is that every number rests on a check that can be rerun: a sum worked by hand, a simulation that should agree with it, and a script that fails if they do not. Not every number meets that rule yet; one of the reviews below lists the claims that still have no check. Those checks, and the eight reviews of 2026-12-10, show what the *design* says. None of them can show what a *built board* does, because no board exists yet (`board/dual/BRINGUP.md`, line 9).

### The basic unit: a hand sum, a simulation and a tolerance

Each lesson in `sim/` works a figure twice.

- A **hand calculation** is the figure worked out on paper from the datasheet and a simple formula.
- A **simulation** is the same circuit worked out by a program. Lessons 01 to 13 and 17 to 20 use ngspice, an open-source circuit simulator (`board/HANDOVER.md`, section 7.2). Some other lessons use a model written in Python, or run the FPGA's own code. Lesson 17, for example, reads the part values from `board/dual/circuit.py` each time it runs, so it always checks the circuit as it is now drawn.
- The **tolerance** is how far apart the two may be before the script calls it a failure. It is printed beside each check (`sim/17_supplies/run.py`, line 27).

The comparison itself is one line of code: `abs(sim - hand) <= tol * abs(hand)` (`sim/17_supplies/run.py`, line 101). In words: the gap between the two must be no more than the tolerance times the hand figure. Each check prints PASS or FAIL, and the script exits with an error if any line fails.

An example from lesson 17. A **rail** is one of the board's supply lines, here the 5 V one. When both encoder cables are shorted at once, the current drawn from the 5 V rail jumps within a microsecond and the rail dips for a moment. The hand sum uses the regulator's **loop bandwidth** (roughly, how fast its control circuit can react) and the size of its output capacitors: dip = current step / (2 pi x bandwidth x capacitance) (`sim/17_supplies/run.py`, lines 535 to 540). The README gives the result as about 60 mV, 1.2 % of the rail (`sim/17_supplies/README.md`, "What it shows"). In one run, the claims review recorded 61 mV by hand and 62 mV simulated (`board/reviews/claims-2026-12-10.md`, finding 0). The tolerance there is 40 %, a wide one, and the script says why: the hand figure is a rule of thumb for a control loop whose inside TI does not publish (`sim/17_supplies/run.py`, line 540). A wide tolerance is allowed, but it must be explained.

### Why work it twice

A simulation can be wrong in ways that look convincing: a model set up badly, a unit slip. A hand sum can be wrong too. When two independent methods agree, a mistake would have to appear in both. When they disagree, that is how faults are found.

Lesson 17 found one. The 12 V regulator's coil **saturated** (stopped acting as a coil) at 1.75 A, exactly the top of the range in which the chip limits its peak current, where TI asks for a coil that saturates "well above" it. It was changed to a larger coil that saturates at 2.6 A (`sim/17_supplies/README.md`, "What it found, and what was changed"). The details and the cost are in [6. The supplies](#6-the-supplies), "The tight rail is 12 V".

Each lesson also has a section called **"What this does not cover"**. For lesson 17 that list includes switching losses, ceramic capacitors losing capacitance when a voltage is across them, and layout (`sim/17_supplies/README.md`). Read that list before trusting the result.

### The same lessons, redone on this board

Lessons 01 to 13 were written before this board existed, with their own example values. Each now has a `DUAL.md` and a `dual.py` that rerun it with this board's parts. Some fail on purpose, to keep a known fault visible. Lesson 08 on this board ends with 3 FAIL and 49 PASS because the FPGA does not yet write the gate drivers' settings (`sim/08_dead_time_and_overcurrent/DUAL.md`, first lines).

### Checks of the circuit, the layout and the FPGA code

`make check` (the `Makefile`) is the one command meant to rerun everything. Besides the lessons, it runs:

- **`board/dual/check.py`**: KiCad's **electrical rule check** (ERC: a program that looks for wiring mistakes such as two outputs joined); the schematic against `circuit.py`; that channel 2 is channel 1 with `M1_` read as `M2_`; the supplies' load sums; the FPGA socket's pins; the stop line worked through every case of power and wire state (`board/dual/check.py`, lines 1 to 40).
- **The layout checks**, run by `check.py` as its part 12 (`board/dual/check.py`, line 975):
  - `board/dual/layoutcheck.py`: the copper that carries power, the fuse, the sockets, the isolation gap, and KiCad's **design rule check** (DRC: a check of track widths and clearances on the board drawing).
  - `board/dual/layoutplanted.py`: the planted-fault test described below.
- **`board/dual/bom.py`**: every part's rating against the voltage and current on its net (a **net** is one set of points wired together).
- **The FPGA tests** in `fpga/dual/tests/`: the logic run in Verilator, an open-source tool that simulates the FPGA code. Also `fpga/dual/build.py`, which places and routes the design for the real chip and checks its timing.

For the FPGA tests and `build.py`, a tool that is missing is reported as "NOT RUN" and counts as a failure: "not run is not a pass" (`Makefile`; `fpga/dual/README.md`, lines 92 to 93). Not every check works this way. Part 11 of `check.py` is skipped when Sipeed's own KiCad file is absent; it says so, and does not count it as a pass (`board/dual/check.py`, part 11).

### Planted faults: does the check itself work?

A check that can never fail proves nothing. So several scripts plant a fault on purpose and confirm the check catches it.

- `board/dual/layoutplanted.py` works on a copy of the board. It lays a battery-voltage track 0.4 mm from a 3.3 V track, and requires KiCad to report it under the board's 0.6 mm rule. A second pair 0.7 mm apart must not be reported (its opening comment).
- Lesson 17 puts the old coil through the same saturation check as the new one, and passes only if the old coil is refused (`sim/17_supplies/run.py`, lines 438 to 441).

### The reviews of 2026-12-10

On 2026-12-10 eight reviews read the design. In most, one reviewer found a fault and a second was told to *refute* it (try to show it was wrong), and only faults that survived are listed. In the hand-calculation review, a third reviewer settled each disagreement.

| Review | What it did | Faults |
|---|---|---|
| `audit-2026-12-10.md` | Ten reviewers over the board and FPGA code | 32 |
| `claims-2026-12-10.md` | Each claim set against a rerunnable check | 45 |
| `fmea-2026-12-10.md` | Failure modes and effects (FMEA): what happens if one part, joint or wire fails | 40 |
| `footprints-2026-12-10.md` | Each footprint (the copper pads a part is soldered to) against the maker's drawing | 26 |
| `pins-2026-12-10.md` | Every pin of every type of chip against its datasheet; tables in `board/dual/pinlog/` | 45 |
| `lessons-dual-2026-12-10.md` | Lessons 01 to 13 redone on this board | 58 |
| `hand-calcs-2026-12-10.md` | 478 hand figures re-derived without reading the lessons' working | 55 lesson figures judged wrong |

(Counts from `board/HANDOVER.md`, section 2.1, and the head of each review. An eighth, `ship-readiness-2026-12-10.md`, lists 47 gaps between the design today and a board that could be ordered, built and published.)

The claims review is the one that checks the checks. It found 6 checks that cannot fail and 5 tolerances wide enough to hide an error (counted from its headings). One example: lesson 14's stop check has no lower limit, so a driver cut off instantly, with no ramp, would still pass (`claims-2026-12-10.md`, finding 13).

`board/HANDOVER.md` merges six of these reviews, plus two new lessons (21 and 22), into one list. Together they raised 256 faults; once a fault found by several reviews is counted once, there are 104. Of those 104 (`board/HANDOVER.md`, section 2):

- 18 are fixed in the main copy of the project.
- 19 are fixed only on **branches** (side copies of the work kept in git) that are not yet merged and have never been rerun.
- 12 have been given to someone but are not finished.
- 55 are not fixed.

The hand-calculation review and the ship-readiness review are not part of that count.

### Where things stand today

**`make check` does not pass today.** `board/dual/check.py`, run on its own from 14:48 to 14:55, exited with 85 PASS, 6 FAIL, 11 OPEN (`board/STATUS.md`, "Checked by" row). An OPEN line is a known shortfall that is written down but not settled; it is never counted as a pass. A full `make check` would stop earlier still: `fpga/dual/tests/test_can_regs2.py` fails on purpose, and two older checks that failed on 2026-12-09 may stop it before that (`board/HANDOVER.md`, section 1.2). Nothing was rerun after the machine crashed at 15:08, so every count above may already be out of date. This guide has not rerun them either.

### What none of these checks can prove

All of the above tests the design against itself and against datasheets. They cannot show:

- **That the FPGA works in the real chip.** Nothing has been loaded into a module. Whether the PLL (the FPGA's clock multiplier) locks is not known (`fpga/dual/README.md`, "Not checked"). See [9. The FPGA module](#9-the-fpga-module).
- **Real heat.** Lesson 23's heat figures are worked out, not measured, and no heatsink has been chosen (`sim/23_thermal_dual/README.md`, "What this does not cover"). Lesson 17's regulator heat uses thermal figures from TI's test boards, not this board (`sim/17_supplies/README.md`). See [2. The power stage](#2-the-power-stage), "Where the heat goes".
- **The layout's own effects:** stray inductance in the copper, radio noise, ringing at the switching edges (`board/HANDOVER.md`, section 6.3).
- **Figures no maker publishes**, such as the FPGA module's current draw. That is an **allowance**: a figure assumed, not read from a datasheet (`board/dual/check.py`, part 5).
- **Part-to-part spread and ageing** beyond the cases each lesson names.
- **Single failures nobody listed.** The FMEA covers the failures its reviewers thought of.

Those are what `board/dual/BRINGUP.md` is for: eight stages, each with a table of expected readings, starting with no power at all. Its own warning applies to every number in this guide: each "expect" is what the design says, not what a board did.

### Where to read more

- `Makefile`
- `sim/17_supplies/README.md` and `run.py`
- `sim/08_dead_time_and_overcurrent/DUAL.md`
- `board/dual/check.py`, `layoutcheck.py`, `layoutplanted.py`, `bom.py`
- `fpga/dual/README.md`
- `board/reviews/` (the eight `*-2026-12-10.md` files)
- `board/HANDOVER.md`, sections 1.2 and 2
- `board/STATUS.md`
- `board/dual/BRINGUP.md`
- `board/datasheet-log.md` and `board/dual/pinlog/`

## Glossary

Each term is given in a line, with the section that explains it.

- **AC termination:** 120 Ω in series with 4.7 nF across an encoder pair: a fast edge sees the resistor, a steady level sees an open circuit. Section [8](#8-can-and-the-encoder-ports).
- **ADC:** see *converter*.
- **Allowance:** a figure assumed, not read from a datasheet, such as the FPGA module's current. Sections [9](#9-the-fpga-module), [12](#12-how-we-know).
- **AND gate:** a logic chip whose output is high only when all its inputs are high. Section [7](#7-stop-line-and-watchdog).
- **Back-EMF:** the voltage a turning motor makes by itself, like a generator. It grows with speed. Section [5](#5-protection).
- **Back-EMF constant:** the voltage the motor makes per unit of speed. Section [11](#11-the-host-side).
- **Ball:** a solder contact under the FPGA chip. Section [9](#9-the-fpga-module).
- **Bank (I/O bank):** a group of FPGA pins sharing one supply, which sets the voltage their signals swing to. Sections [6](#6-the-supplies), [9](#9-the-fpga-module).
- **Base speed:** the speed above which field weakening is needed. Section [10](#10-the-control-design-in-the-fpga).
- **BLDC motor:** a brushless DC motor: three windings and no brushes. Section [1](#1-the-whole-board-in-one-page).
- **Bleed resistor:** a resistor that always draws a little current from a supply (R145 on the cable's 5 V). Section [8](#8-can-and-the-encoder-ports).
- **Body diode:** the diode built into every MOSFET, which carries the motor current during dead time. Section [2](#2-the-power-stage).
- **Bootstrap:** a capacitor that feeds an upper gate and must be refilled by the lower MOSFET turning on. This board's driver does not use one. Section [3](#3-the-gate-driver).
- **Brake resistor:** a resistor switched across the bus to turn braking energy into heat. This board has none. Section [5](#5-protection).
- **Branch:** a side copy of the work kept in git. Section [12](#12-how-we-know).
- **Bridge:** the three half-bridges (six MOSFETs) that drive one motor. Section [1](#1-the-whole-board-in-one-page).
- **Buck regulator:** a switch and a coil that step a voltage down with little loss. Sections [1](#1-the-whole-board-in-one-page), [6](#6-the-supplies).
- **Bus (VBUS):** the battery's voltage as it arrives on the board, shared by both channels. Section [1](#1-the-whole-board-in-one-page).
- **CAN:** the two-wire cable network (CANH and CANL) that carries commands from the host. Sections [1](#1-the-whole-board-in-one-page), [8](#8-can-and-the-encoder-ports).
- **CAN FD:** CAN's newer, faster form, with longer messages. Section [11](#11-the-host-side).
- **CBC:** a gate-driver bit that decides whether a new switching command can clear a short-circuit trip. Section [3](#3-the-gate-driver).
- **Channel:** everything one motor needs. The board has two. Section [1](#1-the-whole-board-in-one-page).
- **Charge pump:** a circuit that uses a small switched capacitor to build a voltage higher than its supply. Section [3](#3-the-gate-driver).
- **Chip select:** the line that tells one chip "the next serial message is for you". Sections [2](#2-the-power-stage), [3](#3-the-gate-driver).
- **Clarke transform:** turns three phase currents into two at right angles (alpha and beta). Section [10](#10-the-control-design-in-the-fpga).
- **Coast:** spin down freely, with no braking. Section [7](#7-stop-line-and-watchdog).
- **Comparator:** a chip that says which of two voltages is higher. Section [1](#1-the-whole-board-in-one-page).
- **Constant on-time regulator:** a regulator with no clock, which needs a small ripple at its feedback pin to know when to switch. Section [6](#6-the-supplies).
- **Converter (ADC):** a chip that turns a voltage into a number for the FPGA. Sections [1](#1-the-whole-board-in-one-page), [4](#4-current-sensing).
- **Count:** one step of the converter's number, 0 to 4095. Section [4](#4-current-sensing).
- **d and q currents:** the current along the magnets (d) and across them (q). Only q makes torque. Section [10](#10-the-control-design-in-the-fpga).
- **Dead time:** a pause, at every changeover, with both MOSFETs of a half-bridge off. Section [2](#2-the-power-stage).
- **Differential encoder:** an encoder that drives two wires per signal, one up while the other goes down. Section [8](#8-can-and-the-encoder-ports).
- **Differential line receiver:** a chip that compares two wires with each other rather than one wire with ground. Section [8](#8-can-and-the-encoder-ports).
- **Dominant and recessive bits:** on CAN, a node pulls the two wires apart for dominant, and lets go for recessive. Section [8](#8-can-and-the-encoder-ports).
- **DRC (design rule check):** KiCad's check of track widths and clearances on the board drawing. Section [12](#12-how-we-know).
- **Duty cycle:** the share of each PWM period that a high-side MOSFET is on. Section [2](#2-the-power-stage).
- **Enable pin / ENABLE:** a pin that switches a chip on. Low on the gate driver puts it to sleep and wipes its settings. Sections [6](#6-the-supplies), [7](#7-stop-line-and-watchdog).
- **Encoder:** a sensor on the motor that reports the rotor's position. Sections [1](#1-the-whole-board-in-one-page), [8](#8-can-and-the-encoder-ports).
- **End-of-bus resistor:** a 120 Ω resistor at each end of a CAN cable that pulls the wires back together. Section [8](#8-can-and-the-encoder-ports).
- **ERC (electrical rule check):** KiCad's search for wiring mistakes such as two outputs joined. Section [12](#12-how-we-know).
- **Exposed pad:** a metal pad under a chip that carries its heat into the board. Section [6](#6-the-supplies).
- **Far side:** the CAN cable's side of the isolator, powered by the cable's own 5 V. Section [8](#8-can-and-the-encoder-ports).
- **Feedback divider:** two resistors that show a regulator a share of its output, and so set the output voltage. Section [6](#6-the-supplies).
- **Ferrite bead:** a small part that blocks high-frequency noise. Section [9](#9-the-fpga-module).
- **Field weakening:** current against the magnets (negative d current) so the motor can spin faster than the bus alone allows. Sections [5](#5-protection), [10](#10-the-control-design-in-the-fpga).
- **Filter:** a resistor and capacitor that smooth a reading, at the cost of delay. Sections [1](#1-the-whole-board-in-one-page), [4](#4-current-sensing).
- **FMEA (failure modes and effects analysis):** a list of "what if this part fails" cases. Sections [2](#2-the-power-stage), [5](#5-protection).
- **FPGA:** a chip whose logic is set by a file loaded at power-up. Section [1](#1-the-whole-board-in-one-page).
- **Frame:** one CAN message. Section [11](#11-the-host-side).
- **Gate:** the insulated control plate of a MOSFET; it behaves like a capacitor. Sections [2](#2-the-power-stage), [3](#3-the-gate-driver).
- **Gate driver:** the chip that turns the FPGA's 3.3 V commands into gate drive strong enough for the MOSFETs. Sections [1](#1-the-whole-board-in-one-page), [3](#3-the-gate-driver).
- **Half-bridge (leg):** two MOSFETs in series across the bus; the point between them goes to one motor wire. Sections [1](#1-the-whole-board-in-one-page), [2](#2-the-power-stage).
- **Hand calculation:** a figure worked out on paper from the datasheet and a simple formula. Section [12](#12-how-we-know).
- **Heartbeat:** a regular "I am still here" message from the host (any write to register 5). Sections [1](#1-the-whole-board-in-one-page), [10](#10-the-control-design-in-the-fpga), [11](#11-the-host-side).
- **High side, low side:** the MOSFET joining the phase node to the bus, and the one joining it to ground. Section [2](#2-the-power-stage).
- **Host:** the computer that commands the board over CAN. Sections [1](#1-the-whole-board-in-one-page), [11](#11-the-host-side).
- **Identification (Identify):** the board measuring the motor's figures by itself. Sections [10](#10-the-control-design-in-the-fpga), [11](#11-the-host-side).
- **IDRIVE (IDRIVEP, IDRIVEN):** the set currents the gate driver pushes into, and pulls out of, a gate. Section [3](#3-the-gate-driver).
- **Inductor, inductance:** a winding or coil resists quick changes in current; that property is its inductance. Section [2](#2-the-power-stage).
- **Inrush:** the rush of current that charges the empty bus capacitors at switch-on. Section [6](#6-the-supplies).
- **Isolator:** a chip that passes signals across a gap with no wire joining the two sides' grounds. Sections [1](#1-the-whole-board-in-one-page), [8](#8-can-and-the-encoder-ports).
- **JTAG:** a standard four-wire port used to program chips (TCK, TMS, TDI, TDO). Section [9](#9-the-fpga-module).
- **Junction:** the silicon inside a MOSFET, where its heat is made. Section [2](#2-the-power-stage).
- **Kelvin connection:** separate thin sense pads that carry only the shunt's voltage to the amplifier. Section [4](#4-current-sensing).
- **Key:** a shape that lets a plug fit only one way. Section [9](#9-the-fpga-module).
- **Ladder:** the order in which things act as the bus voltage climbs. Section [5](#5-protection).
- **Latch (trip latch, flip-flop):** a one-bit memory that stays set until it is cleared. Sections [1](#1-the-whole-board-in-one-page), [5](#5-protection).
- **Latched fault:** a fault that stays set until the host clears it. Section [10](#10-the-control-design-in-the-fpga).
- **Linear regulator:** a circuit that drops a higher voltage to a lower one, turning the difference into heat. Section [3](#3-the-gate-driver).
- **Load switch:** a chip that turns a supply on and limits its current. Section [8](#8-can-and-the-encoder-ports).
- **MOSFET:** a transistor used as a fast on/off switch. Sections [1](#1-the-whole-board-in-one-page), [2](#2-the-power-stage).
- **Net:** one electrical connection on the schematic. Section [1](#1-the-whole-board-in-one-page).
- **NOR gate:** a logic chip whose output is high only when all its inputs are low. Section [7](#7-stop-line-and-watchdog).
- **Open-collector:** a single-ended output that can only pull its wire down. Section [8](#8-can-and-the-encoder-ports).
- **Open-drain:** an output that can only pull a line low, or let go of it. Sections [3](#3-the-gate-driver), [6](#6-the-supplies).
- **Park transform:** rotates alpha and beta by the rotor's angle, giving the d and q currents. Section [10](#10-the-control-design-in-the-fpga).
- **Peak current limit:** the coil current at which a regulator cuts each pulse short. Section [6](#6-the-supplies).
- **Phase:** one of a BLDC motor's three windings. Section [1](#1-the-whole-board-in-one-page).
- **Phase node (switch node):** the middle point of a half-bridge, which goes to a motor wire. Sections [2](#2-the-power-stage), [4](#4-current-sensing).
- **PI controller:** a controller whose output is a gain times the error plus a running sum of the error. Section [10](#10-the-control-design-in-the-fpga).
- **PLL (phase-locked loop):** the FPGA's own clock multiplier. Section [9](#9-the-fpga-module).
- **Power-good (PG):** an output that tells other parts a rail has reached its voltage. Section [6](#6-the-supplies).
- **Pre-charge:** charging the bus through 1 Ω or more before the main contact closes. Sections [5](#5-protection), [6](#6-the-supplies).
- **Pull-down resistor:** a resistor to ground that holds a wire low when nothing drives it. Section [7](#7-stop-line-and-watchdog).
- **PWM (pulse-width modulation):** fast on/off switching whose on-share sets the average voltage. One period here is 50 µs (20 kHz). Sections [1](#1-the-whole-board-in-one-page), [2](#2-the-power-stage).
- **Q15:** a 16-bit fraction in which 32,768 would mean 1.0. Section [10](#10-the-control-design-in-the-fpga).
- **Quiet stretch:** the part of a PWM period when all three phases are switched the same way. Section [4](#4-current-sensing).
- **Rail:** a supply voltage shared by many parts. Section [6](#6-the-supplies).
- **Register:** a numbered 16-bit setting or reading in the FPGA (or a small memory inside a chip such as the gate driver). Sections [1](#1-the-whole-board-in-one-page), [3](#3-the-gate-driver), [11](#11-the-host-side).
- **Ripple:** the small saw-tooth that switching leaves on top of a current. Section [2](#2-the-power-stage).
- **Ripple current:** the pulsing part of a current, which heats a capacitor or rises and falls in a coil. Sections [2](#2-the-power-stage), [6](#6-the-supplies).
- **RMS:** the steady current that would heat a part by the same amount. Section [2](#2-the-power-stage).
- **RUN:** the stop line's "motors may run" signal on the battery side. Sections [1](#1-the-whole-board-in-one-page), [8](#8-can-and-the-encoder-ports).
- **Saturation:** a coil whose current passes what its core can carry stops acting as a coil. Section [6](#6-the-supplies).
- **Schmitt inverter:** an inverter with two switching levels, so a slow edge switches it only once. Section [8](#8-can-and-the-encoder-ports).
- **Shoot-through:** both MOSFETs of a half-bridge on at once, shorting the battery. Sections [2](#2-the-power-stage), [3](#3-the-gate-driver).
- **Shunt:** a very small resistor whose voltage tells the board the current. Sections [1](#1-the-whole-board-in-one-page), [4](#4-current-sensing).
- **Simulation:** the same circuit worked out by a program. Section [12](#12-how-we-know).
- **Single-ended encoder:** an encoder that drives one wire per signal against ground. Section [8](#8-can-and-the-encoder-ports).
- **Soft start:** a deliberately slow rise of a regulator's output at switch-on. Section [6](#6-the-supplies).
- **SPI:** the four-wire serial link the FPGA uses to set up the gate driver and read the converters. Sections [1](#1-the-whole-board-in-one-page), [3](#3-the-gate-driver).
- **Standing current:** current drawn with no design running. Section [6](#6-the-supplies).
- **Stop line:** a separate wire in the CAN cable; while it is not held high, the motors may not run. Sections [1](#1-the-whole-board-in-one-page), [8](#8-can-and-the-encoder-ports).
- **Stray inductance:** the small inductance of the copper between parts, which makes a voltage spike when current is cut quickly. Section [3](#3-the-gate-driver).
- **Surge diode (TVS):** a diode that does nothing at normal voltage and conducts above a set voltage, to absorb short spikes. Section [5](#5-protection).
- **SYS_OK:** high only while the watchdog is fed and RUN says run; it feeds both channels' enable. Sections [1](#1-the-whole-board-in-one-page), [7](#7-stop-line-and-watchdog).
- **TDRIVE:** how long the gate driver keeps applying its gate current. Section [3](#3-the-gate-driver).
- **Thermal resistance:** how many degrees a step in the heat path warms per watt. Section [2](#2-the-power-stage).
- **Thermal vias:** small plated holes that lead a chip's heat to the inner copper. Section [6](#6-the-supplies).
- **Thermistor:** a temperature sensor. Section [2](#2-the-power-stage).
- **Time constant:** how long a filter takes to cover 63 % of a sudden step. Section [5](#5-protection).
- **Tolerance (of a check):** how far a simulation and its hand calculation may differ before the script fails. Section [12](#12-how-we-know).
- **Transceiver:** the chip that converts between logic levels and CAN's bus levels. Section [8](#8-can-and-the-encoder-ports).
- **Trip:** the board's own hardware cut, for too much current or too much bus voltage, without waiting for the FPGA. Sections [4](#4-current-sensing), [5](#5-protection).
- **Under-voltage lock-out:** the input voltage below which a chip refuses to run. Section [6](#6-the-supplies).
- **VDS monitor (VDS_LVL, OCP_DEG):** the gate driver's short-circuit trip, which watches the voltage across each MOSFET that is on: the level, and how long it must last. Section [3](#3-the-gate-driver).
- **Vias:** plated holes between copper layers. Section [2](#2-the-power-stage).
- **Watchdog:** a timer the FPGA must keep restarting ("kicking"); if the kicks stop, both channels are switched off. Sections [1](#1-the-whole-board-in-one-page), [7](#7-stop-line-and-watchdog).
- **Wind-up:** a running sum that keeps growing while the output can no longer follow it. Section [10](#10-the-control-design-in-the-fpga).
- **X7R:** a type of ceramic capacitor that holds its value fairly well over temperature. Section [3](#3-the-gate-driver).

