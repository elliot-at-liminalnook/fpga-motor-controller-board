# Datasheet reference log: baseline

One entry for every connection **we** have added to a chip in `kicad/`,
with where the information came from. Connections that were already in
the upstream design are not logged here; they are the upstream author's.

A choice with no source is marked "no reference, design decision".

## Documents

| Short name | Document | Read? |
|---|---|---|
| TI-66 | Texas Instruments SN74LVC1G66 datasheet, SCES323R, revised September 2025. <https://www.ti.com/lit/ds/symlink/sn74lvc1g66.pdf>. SHA-256 of the copy read on 2026-11-25: `fd95264bb45c277a343e3571ec3512c6d153d403173913b53607d72faca44241`. Not stored here: it is TI's document. | Yes |
| MK5 | Official VESC 6 MK5 schematic, [docs/reference/vesc6](../../docs/reference/vesc6/README.md) | Yes, by eye |
| FW-official | Official VESC firmware, <https://github.com/vedderb/bldc>, commit `8264240b82ad1b536dfaf3269bc507ac348435bc`, file `hwconf/trampa/vesc6/hw_60_core.h`. GPL version 3. Read online, not stored here. | Yes |
| FW-board | The firmware configuration shipped with the upstream board, [hw_V6OHW_core.h](../../docs/reference/vesc6_open_hardware/Software/hwconf/hw_V6OHW_core.h) | Yes |
| ST-F405 | STMicroelectronics STM32F405 datasheet | **No.** ST's server did not answer an automated request, and the link in the upstream schematic returned a web page, not the file. |

## Change 01: switchable filters

### Analog switches U11 to U16 (SN74LVC1G66, SOT-23-5)

An analog switch is a chip that connects or disconnects two of its pins
on command, like a relay with no moving parts.

| Part | Pin | Connected to | Source |
|---|---|---|---|
| U11, U12, U13 | 1 (A, one end of the switch) | Phase filter capacitor C65, C66, C67 | Pin: TI-66 page 3, figure 4-1, and page 4, pin functions. Circuit: MK5 sheet 4 (U14 with C49). |
| U11, U12, U13 | 2 (B, other end) | Ground | Pin: TI-66 pages 3 and 4. Circuit: MK5 sheet 4. |
| U11, U12, U13 | 4 (C, control) | PHASE_FILTER | TI-66 page 4: low is off, high is on. Circuit: MK5 sheet 4, where the signal is named SENS_FILTERED. |
| U14, U15, U16 | 1 (A) | Filtered current signal CURR_A, CURR_B, CURR_C | Pin: TI-66 pages 3 and 4. Circuit: MK5 sheet 6 (U10 with C52). |
| U14, U15, U16 | 2 (B) | Slow-filter capacitor C71, C72, C73 | Pin: TI-66 pages 3 and 4. Circuit: MK5 sheet 6. |
| U14, U15, U16 | 4 (C, control) | CURR_FILTER | TI-66 page 4. Circuit: MK5 sheet 6. |
| all six | 5 (VCC) | Logic supply, 3.3 V | TI-66 page 6, table 5.3: supply 1.65 V to 5.5 V. |
| all six | 3 (GND) | Ground | TI-66 pages 3 and 4. |
| C68 to C70, C74 to C76 | | 100 nF across each switch's supply | TI-66 page 17: a 0.1 µF bypass capacitor on each supply pin, close to the pin. The MK5 schematic shows none. |

Other facts taken from TI-66 and used in the simulation or the reasoning:

| Fact | Value | Where |
|---|---|---|
| On-resistance, 3 V supply | 7.5 Ω typical, 15 Ω maximum | Page 7, table 5.5 |
| Capacitance of the open switch | 6 pF typical, given at a 5 V supply | Page 7, table 5.5 |
| Control input counts as high above | 0.7 × supply = 2.31 V at 3.3 V | Page 6, table 5.3 |
| Signal on the switch pins must stay within | 0 V to the supply voltage | Page 6, table 5.3 |
| Absolute limit on the switch pins | −0.5 V to supply + 0.5 V, which may be exceeded if the current is kept under 50 mA | Page 5, table 5.1 and its note 3 |

**The last row matters for the phase filter.** With the switch open, pin 1
of U11 to U13 is connected only to a charged capacitor, so it follows the
divider's square wave and can dip below ground. The current that can flow
is limited by the divider. At the highest reading the divider allows,
3.3 V, through its 2.08 kΩ:

    3.3 V / 2.08 kΩ = 1.6 mA, against a limit of 50 mA

So the datasheet's condition is met, by hand calculation. The simulation
does not model this: its switch is a plain resistance and capacitance.

**Part choice: no reference, design decision.** The MK5 uses an
MC74VHC1GT66. We use the SN74LVC1G66 because its symbol is in KiCad's own
library and its datasheet could be read; onsemi's datasheet link returned
a web page to an automated request. The MK5's symbol shows the same pin
numbering (1 and 2 switch, 3 ground, 4 control, 5 supply), read by eye.
The two parts' electrical differences have not been compared.

**On the board.** Every pad's net is read from the schematic's netlist by
[the board script](changes/01_switchable_filters_board.py), and KiCad's
schematic-to-board check finds no difference for these parts. Positions
and track routes have no reference: design decisions.

**Footprint: not verified.** SOT-23-5 is TI's "DBV" package (TI-66 page
1). KiCad's `SOT-23-5` footprint has not been compared with TI's drawing.
That belongs to the layout stage.

### Microcontroller U1 (STM32F40x, 64 pins)

| Pin | Connected to | Source |
|---|---|---|
| 54, named PD2 on the symbol | CURR_FILTER | FW-board line 50 and FW-official lines 71 to 72: `CURRENT_FILTER_ON()` sets port D pin 2. Upstream left this pin as an unused label. **Pin number from the upstream symbol only; ST-F405 not read.** |
| 2, named PC13 on the symbol | PHASE_FILTER | FW-official lines 74 to 79: for the MK5 and MK6, `PHASE_FILTER` is port C pin 13. FW-board has no such line, so the upstream firmware would need it added. **Pin number from the upstream symbol only; ST-F405 not read.** How much current PC13 can drive has not been checked; it drives three control inputs. |

`run.py` checks that the PD2 line in FW-board matches the pin we wired.
The PC13 fact was copied by hand from FW-official, which is not stored in
this project, so it is not machine-checked.

### Values

| Parts | Value | Source |
|---|---|---|
| R35, R36, R37 | 1 kΩ (was 100 Ω) | MK5 sheet 6 |
| C29, C30, C45 | 1 nF (was 4.7 nF) | MK5 sheet 6. No stock part chosen yet. |
| C71, C72, C73 | 15 nF | MK5 sheet 6 |
| C65, C66, C67 | 100 nF | MK5 sheet 4 |

The MkVI's own values are not known. No MkVI schematic has been found.
