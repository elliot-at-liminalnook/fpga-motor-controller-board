# Re-check: board/dual/pinlog/TPD4E1U06DBVR.md (U56, U57)

Datasheet: docs/datasheets/tpd4e1u06.pdf, TI SLVSBQ9E (Rev. E, Dec 2012, revised Oct 2026), 27 pages. Read with pdftotext.
Nothing was run in the project; netlist read from board/dual/out/dual.xml as it stands.

## Pinout (datasheet p3, Figure 4-2 DBV top view, Table 4-1)
1 D1+ I/O, 2 GND, 3 D2+ I/O, 4 D2- I/O, 5 NC ("can be left floating, grounded, or connected to VCC"), 6 D1- I/O.
Embedded symbol channel:TPD4E1U06 in board/dual/kicad/dual.kicad_sch: 1 D1+, 2 GND, 3 D2+, 4 D2-, 5 NC, 6 D1- -- matches.
Netlist: U56 1 M1_+5V_ENC, 6 M1_TEMP_MOTOR_IN, 2/3/4 GND, 5 unconnected; U57 the same for M2 -- matches circuit.py line 1219-1220.

## Rows checked: 6

| # | Row | Result |
|---|---|---|
| 1 | 6 D1-, ILEAK 1 nA typ / 10 nA max at VIO = 2.5 V, over recommended temperature range, p5 table 5.6 | CORRECT (p5, 5.6; header "over recommended operating free-air temperature range") |
| 2 | 6 D1-, VRWM 5.5 V at IIO = 10 uA, p5 | CORRECT (p5, 5.6) |
| 3 | 6 D1-, Fig 5-6 ILEAK vs temperature at VIN = 2.5 V only, p6 | CORRECT (p6; axis in pA, 0-500 pA, -55 to 125 C) |
| 4 | 6 D1-, Fig 5-5 diode curve mA scale, p6 | CORRECT (p6; +-1.0 mA, -2 to 10 V, TA = 25 C) |
| 5 | 6 D1-, VIO 0 to 5.5 V recommended, p4 table 5.4 | CORRECT (p4, 5.4) |
| 6 | 1 D1+, M<n>_+5V_ENC, p3, p5 | CORRECT (pin 1 = D1+ p3; net matches) |

Net column: M<n>_TEMP_MOTOR_IN = 10k to +3V3 (circuit.py line 272) and 1k on to M<n>_TEMP_MOTOR (line 273) -- CORRECT.
Also on connector pin 9 (line 661).

## Rows wrong: 0

## Minor points (not row errors)
- The Finding cites "circuit.py lines 629-634" for the 10 nA -> 0.1 mV figure. In the current file the TPD4E1U06
  paragraph is lines 632-638 and the 2.5 V leakage / "0.1 mV" text is on lines 635 and 637. Correction: "lines 635-637".
- datasheet-log.md line 1577 citation is right (the 1 D1+ row of "The encoder ports as drawn now").
- The Finding itself holds: Table 5.6 gives ILEAK only at VIO = 2.5 V; above that the only bound is VRWM's 10 uA at
  5.5 V, i.e. up to 0.1 V across the 10 kohm pull-up. Fig 5-6 is also 2.5 V only; Fig 5-5 cannot resolve it.
- The pin log has no rows for pins 2 GND, 3 D2+, 4 D2- (tied to GND) and 5 NC (open). They are correct in circuit.py
  and the netlist, and are covered in board/datasheet-log.md (lines ~1578-1580, p3), but are missing from this pin log.

## Ratings check
- Table 5.1 Absolute Maximum Ratings (p4) gives NO DC voltage limit on the I/O pins: only EFT 80 A, IPP 3 A, PPP 45 W,
  operating -40..125 C, storage -65..115 C. The applicable DC limits are VIO 0-5.5 V recommended (p4, 5.4) and
  VRWM 5.5 V (p5); breakdown 6.5 V min at 1 mA (p5).
- Pin 6 on M<n>_TEMP_MOTOR_IN: at most +3V3 (open or cold thermistor). Inside 0-5.5 V. OK.
- Pin 1 on M<n>_+5V_ENC: +5V through the TPS2553 switch and 0.27 ohm. +5V = TPS62933 VFB x (1 + 53.6k/10.2k):
  VFB 784/800/816 mV over TJ -40..150 C (SLUSEA4D p6) -> 4.92 / 5.00 / 5.10 V; with 1 % resistors (tolerance assumed,
  not stated at circuit.py line 823-824) worst high about 5.19 V. Below 5.5 V. OK, margin about 0.3 V.
- Fault case: thermistor wire shorted to the 5 V wire in the cable puts at most about 5.2 V on pin 6: still <= 5.5 V.
- Pins 2, 3, 4 at GND; pin 5 open (allowed, p3). OK.
- Not covered: transient overshoot on +5V at hot-plug or load release; +3V3 regulator tolerance not re-read here.
