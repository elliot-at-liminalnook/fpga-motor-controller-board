# SN74LVC1G66 on the dual board (board/dual/circuit.py as read 2026-12-10), 12 parts

Datasheet: docs/datasheets/sn74lvc1g66.pdf, SCES323R (rev. R, Sept 2025), SHA-256 first 16 fd95264bb45c277a
(matches board/datasheet-log.md line 933). Page numbers are the printed ones (= PDF pages).

Per channel n (nets M<n>_...), per phase x in A, B, C: one "current filter switch x" and one "phase filter switch x".

| Pin | Name | Current filter switch (circuit.py 226-230) | Phase filter switch (circuit.py 254-256) | Datasheet says | Where |
|---|---|---|---|---|---|
| 1 | A | M<n>_CURR_x | M<n>_SENS_x | Bidirectional signal to be switched | SCES323R p3 fig 4-1 (DBV), p4 Pin Functions |
| 2 | B | M<n>_CF_x (15 nF to GND) | M<n>_PF_x (100 nF to GND) | Bidirectional signal to be switched | p3 fig 4-1, p4 |
| 3 | GND | GND | GND | Ground pin | p3, p4 |
| 4 | C | M<n>_CURR_FILTER (ADS7038 conv. 1 AIN5; 10k to GND) | M<n>_PHASE_FILTER (conv. 1 AIN6; 10k to GND) | Controls the switch (L = OFF, H = ON); VIH 0.7 x VCC, VIL 0.3 x VCC at 3-3.6 V; II +-1 uA (5.5 V) | p4; p6 sec 5.3; p7 |
| 5 | VCC | +3V3 | +3V3 | Power pin; 1.65 to 5.5 V | p4; p6 sec 5.3 |

Other connections:
- 100 nF +3V3 to GND per switch (circuit.py 225/233-ish "decoupling", 257): p17 sec 8.3 "a 0.1uF bypass
  capacitor is recommended" for single-supply devices. The channel-board log (lines 715-718) logs this as
  "no reference, design decision" and says pages 15-17 were not searched: that is now known to be out of date.
- Keep resistors across each switch: 100k (current), 1M (phase): design decisions (circuit.py, decisions 41 g, 42 f);
  open-switch leakage IS(off) +-1 uA over temperature at 5.5 V (p7) bounds the 1M's offset.
- Phase switch pins stay inside 0..VCC after the rewiring; rating -0.5 V to VCC+0.5 V (p5 sec 5.1), already logged at
  datasheet-log.md line 1696.
- 10k pull-downs on CURR_FILTER / PHASE_FILTER: no reference, design decision (circuit.py 284-285); holds C low
  (switch OFF, p4) while the ADS7038 channels are inputs at power-up. Unused-input rule p6 note 1.

Gap in board/datasheet-log.md: the only pin-by-pin SN74LVC1G66 table (lines 689-720) is the channel board's
(board/channel/circuit.py 269, 283: phase switch pin 1 = PF_x, pin 2 = GND; controls from ISO7761F outputs),
which is correct for that board but not for the dual board. The dual board's changes are logged only as two
one-line facts (line 933: control levels p6/p7; line 1696: p5 rating, "rewired").
