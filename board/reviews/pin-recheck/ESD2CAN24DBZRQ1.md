# Re-check: board/dual/pinlog/ESD2CAN24DBZRQ1.md (2026-12-10)

Read-only. Sources: docs/datasheets/esd2can24-q1.pdf (TI SLVSFW5D, rev. D, March 2026) and
docs/datasheets/tcan1044a-q1.pdf (TI SLLSFJ3D, rev. D, October 2024), read with pdftotext. Nets from
board/dual/circuit.py line 531-532 (D1), 506-507 (U, TCAN1044AV), 522-523 (connectors). Symbol pin tables
board/channel/pins/ESD2CAN24.csv and TCAN1044AV.csv also agree with the datasheets.

## Rows checked: 7. Rows wrong: 0.

| Row | Datasheet says | Net in circuit.py | Verdict |
|---|---|---|---|
| D1 pin 1, CANH | p6, 5.7 Electrical Characteristics: VRWM -24 / 24 V; VBRF 25.5 min, 35.5 max at IIO = 10 mA; note 2: "before the device latches into the snapback state". p3 Table 4-1: pin 1 = IO | "1": "CANH" | correct |
| D1 pin 2, CANL | p6: VHold (after snapback, TLP) ESD2CAN24-Q1 30 V typical, no min/max column filled. p3: pin 2 = IO | "2": "CANL" | correct |
| D1 pin 3, GND_F | p3 Figure 4-1 / Table 4-1: pin 3 GND, "Connect to ground" | "3": "GND_F" | correct (GND_F is the far side's ground, the transceiver's ground too) |
| D1 all IO, VIN | p5, 5.5 Recommended Operating Conditions: VIN -24 to 24 V | - | correct |
| D1 all IO, abs max | p4, 5.1 Absolute Maximum Ratings: PPP 210 W, IPP 5.7 A (IEC 61000-4-5, 8/20 us, 25 C) for ESD2CAN24-Q1; otherwise only TA, TJ, Tstg. No DC voltage or steady power rating | - | correct |
| D1 design target | p12, Table 7-1: "Jumpstart short to battery event on VIO" +-24 V, VRWM +-24 V; 7.2.2 explains VRWM +-24 V for jump-start reversal | - | correct. Note: p12 says section 7 "is not part of the TI component specification" - worth one word in the row that it is an application example, not a rating |
| U pins 7 CANH, 6 CANL | p3 Table 5-1: 6 CANL, 7 CANH (Figure 5-2, SOIC D). p4, 6.1: VBUS -58 to 58 V (also VDIFF -45 to 45 V, not cited). p1: "Bus fault protection: +-58V" | by_name CANH -> CANH, CANL -> CANL | correct |

Pin 1 vs pin 2 swap is harmless: both are identical IO channels (p3).

## Ratings check (voltage on the net vs the pin's limits)

- Normal operation: the TCAN1044A drives CANH 2.75 to 4.5 V and CANL 0.5 to 2.25 V dominant, 2 to 3 V
  recessive (TCAN p6, VO(DOM), VO(REC), VCC 4.5-5.5 V). Its receiver works over common mode -12 to +12 V
  (TCAN p7, VCM). All of that is inside D1's VRWM / VIN of -24 to +24 V (CANESD p5, p6) with large margin,
  and leakage is at most 50 nA at +-24 V (CANESD p6, ILEAK). In use: within ratings.
- D1 has no DC absolute maximum voltage (CANESD p4). Above VBRF (25.5 V min) it conducts and can snap
  back to about 30 V (VHold, typical only); a steady source there would push DC current through a part rated
  only for 8/20 us pulses. So the bus's DC fault tolerance is set by D1 at +-24 V, not by the transceiver's
  +-58 V. The pinlog's notes say this correctly.
- The CAN side is galvanically isolated (ISO7763, circuit.py 398-407; the far side's +5V_F/GND_F come
  from the cable). The note "the board's own battery range reaches 60.3 V, above the TCAN1044A's 58 V" is
  true as numbers (circuit.py line 321/1278), but the battery can reach the CAN wires only through a
  miswired or damaged cable, not through the board. Suggest rewording to make that clear. Not a row error.

## Corrections

None needed to any row. Two optional wording improvements:
1. "Design target" row: add that CANESD p12 marks section 7 as application information, not specification.
2. Last note: say the 60.3 V battery reaches the bus only by a wiring fault, since the CAN side is isolated.

Not covered by this check: footprint pad numbering of FP["dbz"] against the DBZ package drawing, and the
layout.
