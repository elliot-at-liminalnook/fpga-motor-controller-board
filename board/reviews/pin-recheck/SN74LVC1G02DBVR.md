# Re-check: board/dual/pinlog/SN74LVC1G02DBVR.md (2026-12-10)

Read-only. Datasheets read with pdftotext from docs/datasheets. Nets read from board/dual/circuit.py
(lines 366, 390, 837, 1118-1119, 1249, 1265) and cross-checked against board/dual/out/dual.xml (exported 14:56;
circuit.py saved 15:03, so the netlist is slightly older but agrees on every net below). Reference designators
checked against board/dual/out/bom.csv.

Datasheets and revisions found locally:
- sn74lvc1g02.pdf = SCES213Y (Aug 2026), matches the log.
- sn74lvc1g08.pdf = SCES217AA (Aug 2026), matches the log.
- tlv62569.pdf = SLVSDG1C (Oct 2017), matches the log.
- sn74lvc2g08.pdf = SCES198N (Dec 2015) and iso7763.pdf = SLLSER1H (Jan 2024), used for row 4 and the ratings check.

## Rows checked: 4. Rows wrong: 0.

| # | Row | Pin / name / function | Cited page | Net in circuit.py | Verdict |
|---|---|---|---|---|---|
| 1 | U55 SN74LVC1G02 pin 4 Y | SCES213Y p3 pin table: DBV pin 4 = Y, Output. Correct. | p13, 8.2.1.2: "Slow input transitions can cause oscillations..." is there. Correct. | Y -> RUN_NOR (l.1119); R159 10k RUN_NOR-RUN (l.1265); netlist RUN_NOR = U55.4, R159.1. Correct. | OK |
| 2 | U44 SN74LVC1G08 pin 2 B | SCES217AA p3: DBV pin 2 = B, Input. Correct. | p5, 5.3: dt/dv max 10 ns/V at VCC 3.3 V +-0.3 V; VIL 0.8 V max, VIH 2 V min (3 to 3.6 V), both on p5. p6, 5.5: Ci 4 pF typ at 3.3 V. All correct. | B -> RUN (l.390); netlist RUN = R159.2, U44.2, U53.5. Correct. | OK |
| 3 | U53 TLV62569P pin 5 PG | SLVSDG1C p3: DDC (SOT23-6) pin 5 = PG, open-drain output. Correct. | p4: ISINK_PG max 1 mA (6.3); VPG,OL max 0.4 V at ISINK 1 mA (6.5, VIN = 5 V). No pin capacitance listed anywhere seen. Correct. | PG -> RUN (l.837). Correct. | OK |
| 4 | U44 SN74LVC1G08 pin 4 Y | SCES217AA p3: DBV pin 4 = Y, Output. Correct. U21/U42 are SN74LVC2G08DCTR (bom.csv); SCES198N p3: DCT pin 6 = 2B, Input. Correct. | none cited ("-") | Y -> SYS_OK (l.390); 2B -> SYS_OK on both channels' enable gates (l.366); R158 1k SYS_OK - SYS_OK_R (l.1249). Netlist SYS_OK = R158.1, U21.6, U42.6, U44.4. Correct. | OK, but no page cited |

Arithmetic in the log re-done (RUN swinging 0 to 3.3 V through 10 kohm): RC = 40 ns with 4 pF; steepest
40 ns / 3.3 V = 12.1 ns/V; 0.8 -> 2.0 V rising 40 ns x ln(2.5/1.3) / 1.2 V = 21.8 ns/V; 2.0 -> 0.8 V falling
40 ns x ln(2.0/0.8) / 1.2 V = 30.5 ns/V. Hand figures 27.2/38.2 (5 pF), 54.5/76.4 (10 pF), 9.0/12.6 (3.3k, 5 pF)
also reproduce. The finding (over the 10 ns/V limit) stands.

## Gaps (not wrong, worth tidying)

- Row 4 has no datasheet reference. Suggested: "SCES217AA p3 (U44 pin 4 Y); SCES198N p3 (SN74LVC2G08 DCT pin 6 = 2B)".
- Row 3 cites p4 for the PG limits but the pin number comes from p3. Suggested: "SLVSDG1C p3 (DDC pin 5 PG, open drain; pull-up no higher than 5.5 V), p4 ...".
- Row 1 cites only the caution text. SCES213Y also gives the number itself: p5, 5.3, dt/dv max 10 ns/V at 3.3 V +-0.3 V. Also worth noting: 8.2.1.2 says the limit is in "the Electrical Characteristics table", but in this datasheet dt/dv is in the Recommended Operating Conditions (p5).
- The log has rows for U55 pin 4 only. U55 pins 1 A (STOP_ISO), 2 B (FAR_LOST), 3 GND, 5 VCC (+3V3) are not in this file. They are right per SCES213Y p3 and the netlist (A=U55.1 on U45.14 OUTB, B=U55.2 on U45.13 OUTC, GND=U55.3, VCC=U55.5 on +3V3), and are listed in circuit.py l.1110, but this log file does not cover them.

## Ratings check (voltage on each net vs the pin's absolute maximum)

- U55 inputs A, B: driven by ISO7763 OUTB/OUTC, whose side 2 supply Vcc2 is +3V3 (netlist U45.16). ISO7763 outputs
  are limited to VCCX + 0.5 V (SLLSER1H p6, 5.1). SN74LVC1G02 VI abs max -0.5 to 6.5 V (SCES213Y p4, 5.1);
  recommended VI 0 to 5.5 V (p4, 5.3). At most about 3.6 V: within.
- U55 VCC on +3V3: abs max 6.5 V, operating 1.65 to 5.5 V (p4). Within.
- U55 Y on RUN_NOR: nothing on RUN_NOR or RUN is above +3V3 (U44 input, open-drain PG, R159). Output abs max
  -0.5 to VCC + 0.5 V (p4). Within. Output current when PG holds RUN low and Y is high: 3.6 V / 10 kohm = 0.36 mA,
  far under IO +-50 mA abs max (p4) and IOH 24 mA (p4/p5). Within.
- U44 B on RUN: at most +3V3; SN74LVC1G08 VI abs max 6.5 V (SCES217AA p4), recommended 0 to 5.5 V (p5). Within.
- U53 PG on RUN: at most +3V3; TLV62569 PG abs max 6 V and pull-up must not exceed 5.5 V (SLVSDG1C p3); sink
  0.36 mA vs 1 mA max (p4). Within.
- One limit is NOT met, and the log already says so: the input transition rate on RUN into U44 (10 ns/V max,
  SCES217AA p5) is exceeded by the 10 kohm RC. That is a timing/recommended-condition breach, not an
  absolute-maximum voltage breach.

## Not covered by this re-check

- The track capacitance on RUN (no layout read). PG's own capacitance (not given by TI).
- The netlist in board/dual/out is 7 minutes older than circuit.py; nets were checked in both and agree, but no
  fresh export was made (read-only).
