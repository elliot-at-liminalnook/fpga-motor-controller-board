# Re-check: board/dual/pinlog/TCAN1044AVDRQ1.md (U46)

Read-only. Nothing was run except pdftotext and a read of the netlist board/dual/out/dual.xml
(dated 14:56, before circuit.py's 15:03 save; its nets for U46, J7, J8 and D3 agree with circuit.py now).

Sources opened:
- docs/datasheets/tcan1044a-q1.pdf: TI SLLSFJ3D, Aug 2023, revised Oct 2024 (42 pages). The pinlog's revision is right.
- docs/datasheets/vishay_smbj.pdf: Vishay doc. 88392, revision 09-Jan-2024.
- docs/datasheets/jst_gh.pdf, p1.

## Rows checked: 7

| # | Row | Datasheet says | circuit.py / netlist | Verdict |
|---|---|---|---|---|
| 1 | pin 3 VCC, 4.5/5/5.5 V, p4 6.4 | p3 table 5-1: pin 3 VCC, "5V supply voltage". p4 6.4: VCC 4.5 min, 5 nom, 5.5 max | circuit.py 507 by_name VCC -> +5V_F; netlist U46 pin 3 VCC_3 on +5V_F | correct |
| 2 | pin 5 VIO, 1.7 to 5.5 V, p4 6.4 | p3: pin 5 is NC on parts without VIO, VIO on the 'V' suffix (this part is TCAN1044AV). p4 6.4: VIO 1.7 min, 5.5 max | 507 VIO -> +5V_F; netlist U46 pin 5 VIO_5 on +5V_F | correct |
| 3 | ICC dominant, p5 6.6 | p5 6.6: 45 typ / 70 max mA (RL 60 ohm); 49 / 80 mA (RL 50 ohm); 130 mA max dominant with bus fault (CANH = CANL = +-25 V, RL open) | +5V_F | correct (the 130 mA condition is a +-25 V bus fault with no load; worth saying beside the figure) |
| 4 | ICC recessive, p5 6.6 | p5 6.6: 4.5 typ / 7.5 max mA (STB 0 V, TXD high, RL 50 ohm) | +5V_F | correct |
| 5 | UVCC, p5 6.6 | p5 6.6: rising 4.2 typ / 4.4 max V; falling 3.5 min / 4 typ / 4.25 max V; hysteresis 200 mV typ | +5V_F | correct |
| 6 | SMBJ5.0A leakage, vishay p2 | p2 row SMBJ5.0A: VWM 5.0 V, ID 800 uA at VWM (note 3 doubles it only for bidirectional types; this part is one-directional) | circuit.py 1130 D pin 1 (K) +5V_F, pin 2 (A) GND_F; netlist D3 K_1 on +5V_F, A_2 on GND_F | correct |
| 7 | J7, J8 pin 1, "circuit.py 511-512" | (no IC datasheet row; JST GH p1 gives 1.0 A, 50 V for the contact) | J7 and J8 pin 1 on +5V_F (netlist; circuit.py 521-523) | net correct; line citation imprecise (see below) |

The paragraph under the table was also spot-checked: bringup_check.py 85 (CAN_REC_MA = 4.5, 7.5 from p5) and
509-511 (I_FAR_MOST = 8.6 + 7.5 + 5/2.7k + 0.8 + 5/10k = 19.25 mA, so 19.3; limit = 2 x, rounded up = 40 mA) and
BRINGUP.md 107, 129, 243 say what the pinlog reports. The dominant current is indeed in no sum.

## Rows wrong: 0 in substance; 1 citation to correct

- Row 7: "circuit.py 511-512" points to the comment that says the two connectors are wired pin to pin. The
  connectors themselves, with pin 1 -> +5V_F, are created at circuit.py 521-523 (the by_number dict is on 523).
  Correction: cite "circuit.py 511 (comment), 521-523 (part)". Also, "no current stated" should read "no
  current required of the cable is stated": the connector's own rating is stated, 1.0 A at AWG #26 and 50 V
  (jst_gh.pdf p1), and circuit.py 512 already quotes it.

## Ratings: is each pin used within its absolute maximum?

Absolute maximum (SLLSFJ3D p4, 6.1): VCC -0.3 to 6 V; VIO -0.3 to 6 V; logic inputs -0.3 to 6 V; RXD -0.3 to 6 V,
+-8 mA; CANH/CANL -58 to 58 V; CANH - CANL +-45 V.

- VCC (pin 3) and VIO (pin 5) on +5V_F, normal use: the cable's 5 V, 5.5 V at most (circuit.py 469). Within the
  6 V limit and within the 4.5 to 5.5 V recommended range. NOTE: the 4.5 V minimum is the chip's, and no file
  sets it as a requirement on the cable's 5 V at J7/J8 (the pinlog's own finding; still true).
- 24 V on the stop wire, cable 5 V present: rail held at 5.5 V by the bleed resistor (circuit.py 469-472). Within 6 V.
- 24 V on the stop wire, cable 5 V absent: 5.2 V at most on +5V_F (circuit.py 474-475). Within 6 V.
- SURGE ON THE CABLE 5 V: NOT WITHIN RATING. The SMBJ5.0A breaks down at 6.40 V minimum and clamps at 9.2 V at
  65.2 A (vishay_smbj.pdf p2, row SMBJ5.0A); both are above the 6 V limit of VCC and VIO (p4). circuit.py 548-549
  says this for the isolator only ("ISO p6"); the same is true of U46 and should name "CAN p4" too.
- Cable 5 V and ground swapped: not survived; circuit.py 550-553 already says so, citing CAN p4 -0.3 V.
- STB (pin 8) on GND_F: 0 V, within -0.3 to 6 V. TXD (pin 1) and RXD (pin 4) on CAN_TX_F / CAN_RX_F, driven by
  and into the ISO7763 on the same +5V_F: within 6 V while the rail is. Not part of this pinlog's rows.
- CANH/CANL (pins 7, 6): +-58 V limit; the bus wires are protected by ESD2CAN24 (24 V working, per circuit.py 517).
  Not part of this pinlog's rows; not re-read here.

## Not covered by this check

- TXD, RXD, STB, GND, CANH, CANL have no rows in this pinlog; only their nets were read from the netlist.
- The ESD2CAN24 and ISO7763 datasheets were not opened.
- The netlist read is the last one written (14:56); circuit.py was saved at 15:03. The by_name/by_number lines
  were read in circuit.py itself and agree.
