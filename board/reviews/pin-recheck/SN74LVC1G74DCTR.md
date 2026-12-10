# Re-check: board/dual/pinlog/SN74LVC1G74DCTR.md (U20, U41)

Read-only re-check, 2026-12-10. Nothing in the project was run or changed.

Sources read:
- Datasheet docs/datasheets/sn74lvc1g74.pdf, TI SCES794G (Oct 2009, rev. Sep 2021). SHA-256 e46a5a867fec7422... matches the log and datasheet-log.md line 391. Text taken with pdftotext. PDF page numbers equal the printed page numbers.
- board/channel/pins/SN74LVC1G74.csv: the pin table the symbol is built from. It cites Figure 5-1 and Pin Functions, p4.
- board/dual/circuit.py lines 354-361: the trip block. Also MODULE_IO, the socket table (lines 949-993) and socket_nets().
- board/dual/out/dual.xml: the netlist from 14:56. circuit.py was saved later, at 15:03. The trip block in circuit.py gives the same nets as the netlist.
- board/dual/kicad/dual.kicad_pcb: pad positions and nets of U20, U41, C58 and C117, read as text.
- fpga/dual/rtl/channel_core.v lines 270-330.
- The SN74LVC1G14 datasheet, p4 Table 4-1 (DBV pin 4 = Y), for the PRE_N row.

## What the datasheet says, page by page (each one confirmed)

- **p4, Figure 5-1 (DCT) and Pin Functions.** The pins are:
  - 1 CLK: clock input
  - 2 D: input
  - 3 Q-bar: inverted output
  - 4 GND
  - 5 Q: output
  - 6 CLR-bar: "Pull low to set Q output low"
  - 7 PRE-bar: "Pull low to set Q output high"
  - 8 VCC

  pdftotext loses the overbars. The CSV header records them.
- **p5, 6.1 Absolute Maximum Ratings.**
  - VCC and VI: -0.5 to 6.5 V.
  - VO in the high-Z or power-off state: -0.5 to 6.5 V.
  - VO in the high or low state: -0.5 to VCC + 0.5 V.
  - IO: +-50 mA.
- **p6, 6.3 Recommended Operating Conditions.**
  - VCC: 1.65 to 5.5 V, or 1.5 V for data retention only.
  - At VCC = 3 to 3.6 V: VIH is 2 V and VIL is 0.8 V.
  - VI: 0 to 5.5 V.
  - IOH and IOL: +-24 mA at 3 V.
  - dt/dv: 10 ns/V at 3.3 V +- 0.3 V.
  - Note (1): unused inputs must be held at VCC or GND.
- **p7, 6.5 Electrical Characteristics.**
  - II: +-5 uA at VCC = 0 to 5.5 V.
  - Ioff: +-10 uA at VCC = 0 with VI or VO = 5.5 V.
  - Ci: 5 pF.
- **p7, 6.6 Timing Requirements, at 3.3 V.**
  - tw for CLK, and for PRE or CLR low: 2.7 ns.
  - tsu, PRE or CLR inactive: 1.2 ns.
- **p10.** Section 8.1 says the Ioff circuitry disables the outputs when the part is powered down. Table 8-1 is the function table, with note (1): PRE and CLR both low is not a stable state. No power-up state is given.
- **p12, section 10.** A 0.1 uF bypass capacitor for a single-supply device, "as close to the power terminal as possible".

## Rows checked: 16. Rows wrong: 0

| ref | pin | name | log net | netlist and circuit.py net | datasheet citation | ratings | result |
|---|---|---|---|---|---|---|---|
| U20 | 1 | CLK | M1_TRIP_RESET | M1_TRIP_RESET. Also on J13 (module J2) pin 22, which MODULE_IO gives as ball L4, bank 2. Also on R48 1.5k to GND | p4, p5, p6, p7: correct | 0 to 3.3 V from bank 2, VCCIO2/3 = +3V3 (J13 pins 2 and 4 are on +3V3). Under VI 5.5 V recommended and 6.5 V abs max | OK |
| U20 | 2 | D | GND | GND | p4, p6 note 1, p10: correct | 0 V | OK |
| U20 | 3 | Q_N | M1_TRIP_OK | M1_TRIP_OK. Loads: U13, U14 and U15 pins 2 and 6, and U21 pin 2. That is 7 inputs, and no other driver | p4, p5, p6, p7 Ci, p10 Ioff: correct | It drives only CMOS inputs on +3V3. VO stays within 0 to VCC | OK |
| U20 | 4 | GND | GND | GND | p4 | - | OK |
| U20 | 5 | Q | M1_TRIP | M1_TRIP. Also on J13 pin 20: ball G1, bank 2 | p4, p5: correct | The FPGA's pull-up goes to VCCIO = +3V3, the same rail as VCC. So VO is never above VCC + 0.5 V | OK |
| U20 | 6 | CLR_N | +3V3 | +3V3 | p4, p6 note 1, p10 note 1: correct | 3.3 V | OK |
| U20 | 7 | PRE_N | M1_OC_N_CLEAN | M1_OC_N_CLEAN. Driven by U19 pin 4, which is Y on the SN74LVC1G14 DBV package (1G14 datasheet p4, Table 4-1). U19's VCC is +3V3 | p4, p7 tw, p10: correct | 0 to 3.3 V | OK |
| U20 | 8 | VCC | +3V3 | +3V3. C58 100n is between +3V3 and GND | p5, p6, p12: correct | 3.3 V. Inside 1.65 to 5.5 V; abs max 6.5 V | OK (see the note on 1.9 mm below) |
| U41 | 1 | CLK | M2_TRIP_RESET | M2_TRIP_RESET. Also on J12 (module J1) pin 46: ball K11, bank 7. Also on R97 1.5k to GND | as U20 pin 1 | Bank 7, VCCIO6/7 = +3V3 (J12 pins 29 and 31) | OK |
| U41 | 2 | D | GND | GND | as U20 | 0 V | OK |
| U41 | 3 | Q_N | M2_TRIP_OK | M2_TRIP_OK. Loads: U34, U35 and U36 pins 2 and 6, and U42 pin 2. That is 7 inputs | as U20 | as U20 | OK |
| U41 | 4 | GND | GND | GND | p4 | - | OK |
| U41 | 5 | Q | M2_TRIP | M2_TRIP. Also on J12 pin 44: ball K10, bank 7 | as U20 | as U20 | OK |
| U41 | 6 | CLR_N | +3V3 | +3V3 | as U20 | 3.3 V | OK |
| U41 | 7 | PRE_N | M2_OC_N_CLEAN | M2_OC_N_CLEAN. Driven by U40 pin 4 (Y) | as U20 | 0 to 3.3 V | OK |
| U41 | 8 | VCC | +3V3 | +3V3, with C117 100n | as U20 | 3.3 V | OK (same note) |

The symbol's pin numbers match Figure 5-1, p4. board/channel/pins/SN74LVC1G74.csv gives:

1 CLK, 2 D, 3 Q_N, 4 GND, 5 Q, 6 CLR_N, 7 PRE_N, 8 VCC.

In dual.kicad_pcb, the pad nets of U20 and U41 match the netlist on all 8 pins.

**Ratings.** Every net on these pins stays between 0 V and +3V3:
- the FPGA's banks 2 and 7, which run from +3V3
- the 1G14 inverters, which run from +3V3
- the CLR_N tie, which is +3V3

So no pin goes near VI or VO 6.5 V (p5), or above VCC + 0.5 V while powered. The 36 to 60.3 V bus does not reach any pin of this part. When +3V3 is off, the parts that drive these pins are off as well, and Ioff (p7, p10) covers the time while they fall.

## Not errors, but worth noting

1. **The 1.9 mm figure in the U20 pin 8 and U41 pin 8 rows.**
   - Measured from dual.kicad_pcb as it stands, U20 pad 8 is at (74.435, 91.345) and C58 pad 1 is at (76.205, 91.345). Centre to centre that is **1.77 mm**. U41 to C117 is also 1.77 mm.
   - The log rounds this up to 1.9 mm. It does not say what the 1.9 mm is measured between.
   - Suggested correction: "C58 pad 1 is 1.77 mm centre to centre from pin 8". Do the same for C117.
   - The log already says this is a layout figure, not a datasheet one. Either way, the cap is close to the pin.
2. **The netlist is older than circuit.py.** out/dual.xml dates from 14:56 and circuit.py from 15:03. The trip block in circuit.py gives the same nets as the netlist. The reference designators (U20, U41, C58, C117, R48, R97, U19, U40) are taken from the netlist. They could move if parts are added earlier in circuit.py before the netlist is made again.
3. **The datasheet's own wording.**
   - The CLK row says "tw high 2.7 ns min". The datasheet's tw row for CLK (p7) does not say whether it is the high or the low pulse; it just says "CLK". That does not affect the result, because the pulse is 222 ns.
   - The 222 ns comes from pulse = 8 clocks at 36 MHz. channel_core.v sets this on line 276 (once after reset) and line 278 (on a clear-faults command), and drives the pin on line 295 (trip_reset = pulse != 0). The log is right about this.
4. **The findings at the end of the log.**
   - Finding 1: channel_core.v line 277 sets tripped only when t2 and run are both true. Line 305 needs !t2 before it will run. Line 324 puts tripped, not t2, in the status word. This is as the log states.
   - Finding 2: datasheet-log.md line 432 does say "FF p3 (pins)" and "10 kohm down". In SCES794G the pins are on p4, and this board pulls TRIP_RESET down with 1.5 kohm. So both of the log's corrections are right.

## Not covered by this check

- Nothing was simulated or run.
- The pull-down voltages during loading (0.23 V and 0.6 V) were not worked out again. They are the comment's own sums in circuit.py lines 193-207.
- The FPGA's pin ratings and the Gowin figures were not opened.
