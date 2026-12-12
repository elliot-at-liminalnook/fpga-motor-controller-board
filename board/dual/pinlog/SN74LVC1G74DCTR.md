# SN74LVC1G74DCTR: pin log (U20 trip latch motor 1, U41 trip latch motor 2)

**Rev A update.** [Trip diagnostics](../TRIP.md) and [current pin sources](../../datasheet-log.md) supersede the original wiring below.

Datasheet: TI SCES794G (Oct 2009, revised Sep 2021), docs/datasheets/sn74lvc1g74.pdf, SHA-256 e46a5a867fec7422...
(the same hash as board/datasheet-log.md line 391). Pages are the printed page numbers.
- p4: Figure 5-1 (DCT pinout) and the Pin Functions table
- p5: 6.1 Absolute Maximum Ratings: VCC -0.5 to 6.5 V; VI -0.5 to 6.5 V; VO (high-Z or power-off) -0.5 to 6.5 V; VO (high or low state) -0.5 to VCC+0.5 V; IO +-50 mA
- p6: 6.3 Recommended Operating Conditions: VCC 1.65 to 5.5 V (data retention only, 1.5 V); VIH 2 V and VIL 0.8 V at VCC 3 to 3.6 V; VI 0 to 5.5 V; dt/dv 10 ns/V at 3.3 V; IOH/IOL +-24 mA at 3 V; note (1): "All unused inputs ... must be held at VCC or GND"
- p7: 6.5 II +-5 uA at VCC 0 to 5.5 V; Ioff +-10 uA at VCC = 0 with VI or VO = 5.5 V; Ci 5 pF. 6.6 tw CLK and PRE/CLR low 2.7 ns min; tsu PRE/CLR inactive 1.2 ns (3.3 V)
- p10: 8.1 "Ioff circuitry disables the outputs" with the part powered down; Table 8-1 function table
- p12: section 10, 0.1 uF bypass capacitor for a single-supply device, "as close to the power terminal as possible"
- The datasheet gives no power-up state for Q (Table 8-1 defines only Q0 after an edge or PRE/CLR). Already logged as unverified (datasheet-log.md line 456).

Rails: VCC = +3V3. Every net that drives an input of this part is on +3V3 too: the FPGA bank pins for TRIP_RESET (banks 2 and 7; VCCIO2/3 and VCCIO6/7 are on +3V3, circuit.py socket_nets()), the Schmitt inverter U19/U40 (VCC +3V3), and CLR_N/VCC itself. So no input can be above VCC in any state of the board.
No pin of this part touches the battery bus. The 36 to 60.3 V bus, stop and braking change its pins only through OC_N_CLEAN (the comparators) and through the FPGA.

| ref | pin | name | net | datasheet requirement (page) | as drawn | OK/defect |
|---|---|---|---|---|---|---|
| U20 | 1 | CLK | M1_TRIP_RESET | Clock input (p4). VIH 2 V / VIL 0.8 V at 3-3.6 V; dt/dv 10 ns/V or faster (p6); tw high 2.7 ns min (p7); VI 0 to 5.5 V recommended, -0.5 to 6.5 V abs max, with VCC = 0 too (p5, p7 II and Ioff); must not float (p6 note 1) | FPGA ball L4 (bank 2, VCCIO = +3V3) through socket J13 pin 22; R48 1.5 kohm to GND. Unplugged or blank module: 0 V. Module loading: 0.6 V at most with 400 uA, 0.23 V at the stated 150 uA (circuit.py 193-207), under VIL 0.8 V. Running: push-pull, an 8-clock pulse (about 222 ns at 36 MHz, channel_core.v 278, 295) for clear-faults and once after reset. +3V3 off: the bank is off too, so CLK sits at 0 V | OK |
| U20 | 2 | D | GND | Data input (p4); must be held at VCC or GND (p6 note 1) | GND: a rising CLK edge always sets Q low (clears the trip) (p10 Table 8-1) | OK |
| U20 | 3 | Q_N | M1_TRIP_OK | Inverted output (p4). IOL/IOH +-24 mA at 3 V (p6); VO -0.5 to VCC+0.5 in high or low state (p5); with VCC = 0, disabled by Ioff (p10) | Drives 7 CMOS inputs on +3V3: U13/U14/U15 pins 2 and 6 (trip gates) and U21 pin 2 (enable gate). About 7 x 5 pF of inputs (Ci, p7). Nothing else drives the net. Power-up state not given (see the note above): FPGA_EN's pull-down keeps the driver's ENABLE low until the FPGA clocks the latch | OK |
| U20 | 4 | GND | GND | Ground (p4) | GND | OK |
| U20 | 5 | Q | M1_TRIP | Output (p4); same limits as pin 3 | FPGA ball G1 (bank 2, input) through J13 pin 20, no series resistor. The FPGA's weak pull-up during loading goes to VCCIO = +3V3, so never above VCC + 0.5 V. Module unplugged: open | OK electrically. See the finding: the FPGA uses this level only while it is running (channel_core.v 277), and the status word does not report it |
| U20 | 6 | CLR_N | +3V3 | Clear input, active low (p4). Unused inputs held at VCC or GND (p6 note 1) | +3V3: clear never asserted, so the PRE-and-CLR-both-low state (p10 Table 8-1, note 1) cannot happen | OK |
| U20 | 7 | PRE_N | M1_OC_N_CLEAN | Preset input, active low: "Pull low to set Q output high" (p4); works whatever CLK and D are (p10 Table 8-1); tw low 2.7 ns min (p7); VIH/VIL as pin 1 (p6) | Output of Schmitt inverter U19 (SN74LVC1G14, pin 4, VCC +3V3), push-pull with fast edges. Low while any of the comparators pulls OC_N low (80 A either way, or the bus over the trip level). The comparator pulse is at least the 1 kohm / 1 nF filter's length, far above 2.7 ns. A clock edge while PRE is low leaves Q high (p10) | OK |
| U20 | 8 | VCC | +3V3 | 1.65 to 5.5 V (p6); 6.5 V abs max (p5); 0.1 uF bypass as close to the pin as possible (p12) | +3V3 (3.3 V regulator, TLV62569). C58 100 nF +3V3 to GND, note "trip latch decoupling". In kicad/dual.kicad_pcb as it stands, C58 pad 1 is 1.9 mm from pin 8 (not checked against the newest refs, since the layout predates the audit fixes) | OK |
| U41 | 1 | CLK | M2_TRIP_RESET | as U20 pin 1 | FPGA ball K11 (bank 7, VCCIO = +3V3) through J12 pin 46; R97 1.5 kohm to GND. The same levels as U20 | OK |
| U41 | 2 | D | GND | as U20 pin 2 | GND | OK |
| U41 | 3 | Q_N | M2_TRIP_OK | as U20 pin 3 | U34/U35/U36 pins 2 and 6, U42 pin 2 (7 inputs on +3V3) | OK |
| U41 | 4 | GND | GND | Ground (p4) | GND | OK |
| U41 | 5 | Q | M2_TRIP | as U20 pin 5 | FPGA ball K10 (bank 7, input) through J12 pin 44 | OK electrically. Same finding as U20 pin 5 |
| U41 | 6 | CLR_N | +3V3 | as U20 pin 6 | +3V3 | OK |
| U41 | 7 | PRE_N | M2_OC_N_CLEAN | as U20 pin 7 | U40 (SN74LVC1G14) pin 4 | OK |
| U41 | 8 | VCC | +3V3 | as U20 pin 8 | C117 100 nF; pad 1 1.9 mm from pin 8 in kicad/dual.kicad_pcb | OK |

## The states of the board

| state | pins of U20/U41 | result |
|---|---|---|
| battery 36 to 60.3 V, running | all inputs 0 V or +3V3; outputs 0 V or +3V3 | inside p5 and p6 |
| stop (stop line low), braking | not changed: only RUN, SYS_OK and EN change. A braking over-voltage presets the latch through PRE_N | as intended |
| module unplugged | CLK held at 0 V by 1.5 kohm; Q drives an open pin | the latch holds its state; no edge can clear it |
| module loading, or reloading over JTAG | CLK at 0.23 to 0.6 V against VIL 0.8 V (p6) | no edge |
| +3V3 off, +5V and the module on | VCC = 0. Every input is driven from +3V3 too (bank VCCIO, the 1G14, CLR_N), so they are at 0 V; Ioff (p7, p10) covers any slow fall | no back-powering |
| +3V3 falling below 1.5 V (data retention, p6) while the module stays on | the latch loses its state; it comes back in an unknown state (no power-up state given) | safe: FPGA_EN and the regulator's power-good hold ENABLE low. See the finding: the FPGA does not clock the latch again |
| 12 V or 5 V off | +3V3 comes from 5 V, which comes from 12 V, so +3V3 is off too | as "+3V3 off" |

## Findings not in the earlier reviews

1. minor (diagnosis and availability, not safety): if the latch is set while the FPGA is not running, the channel will not run and the status word gives no reason.
   - When the latch is set: a power-up into the set state if the boot pulse is missed, after a +3V3 dip, or an over-voltage or overcurrent trip that comes after `run` has fallen.
   - channel_core.v 277 sets `tripped` only `if (t2 && run)`. But run_req needs `!t2` (line 305), and the status word (line 324) carries `tripped`, not `t2`.
   - So `run` is refused while status shows state 0, no fault and tripped = 0. Only a clear-faults command (line 278) clocks the latch, and nothing tells the host to send one.
   - The FPGA clocks the latch only once after its own reset (line 276). The module's core runs from +5V, not +3V3, so a +3V3-only brown-out does not reset the FPGA.
2. minor (documentation; the project rule that every IC connection is logged): there is no pin-by-pin log entry for U20 and U41 on the two-channel board.
   - The only entry for this part is the old board's: datasheet-log.md line 432, "The full-feature blocks".
   - That entry cites "FF p3 (pins)", but SCES794G has the pinout on p4.
   - It also says "TRIP_RESET (10 kohm down)", but the two-channel board uses 1.5 kohm (circuit.py 346, PULL_DOWN).
