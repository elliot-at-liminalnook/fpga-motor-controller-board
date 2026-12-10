# Re-check of board/dual/pinlog/SN74LVC1G66.md (2026-12-10, read-only)

Datasheet: docs/datasheets/sn74lvc1g66.pdf. SHA-256 starts fd95264bb45c277a, which matches the pin log and
board/datasheet-log.md line 933. Rev. SCES323R, "REVISED SEPTEMBER 2025" (p1 header). I read pages 1, 3-7, 15 and 17
with pdftotext. Nets were read from board/dual/circuit.py: lines 226 and 233 (current filter switch), 257 (phase filter
switch), 241 and 259 (decoupling), 298-299 (pull-downs). CHANNELS = (1, 2) (line 32), so there are 2 x 3 x 2 = 12 parts.
The pin log's "12 parts" is correct.

## Pin rows: 5 checked, 0 wrong

| Pin | Name | Datasheet (DBV) | Nets in circuit.py (current / phase) | Result |
|---|---|---|---|---|
| 1 | A | p3 fig 4-1: pin 1 = A. p4 Pin Functions: I/O, "Bidirectional signal to be switched" | M<n>_CURR_x / M<n>_SENS_x (233, 257) | correct |
| 2 | B | p3 fig 4-1: pin 2 = B. p4: I/O, the same description | M<n>_CF_x (15 nF to GND, 234) / M<n>_PF_x (100 nF to GND, 256) | correct |
| 3 | GND | p3 fig 4-1: pin 3. p4: "Ground pin" | GND / GND | correct |
| 4 | C | p3 fig 4-1: pin 4. p4: "Controls the switch (L = OFF, H = ON)". p6 sec 5.3: VIH VCC x 0.7 and VIL VCC x 0.3 at VCC 3-3.6 V. p7: II +-1 uA at 5.5 V | M<n>_CURR_FILTER / M<n>_PHASE_FILTER, both on converter 1 AIN5/AIN6 (lines 290-291), with 10k to GND (299) | correct |
| 5 | VCC | p3 fig 4-1: pin 5. p4: "Power pin". p6 sec 5.3: 1.65 to 5.5 V | +3V3 / +3V3 | correct |

The part is consistent end to end. The value is SN74LVC1G66DBVR. The footprint is channel:TI_DBV0005A_SOT-23-5, with
pads 1-5 at (-1.3,-0.95), (-1.3,0), (-1.3,0.95), (1.3,0.95), (1.3,-0.95), which is the fig 4-1 order. KiCad's
74xGxx:74LVC1G66 symbol has pin 1 bidir, pin 2 bidir, pin 4 input, pin 3 GND and pin 5 VCC. So pin numbers taken from
the DBV figure are the right ones to use.

## Other claims in the pin log

- **Bypass capacitor, p17 sec 8.3: correct.** The text says "For devices with a single supply, a 0.1uF bypass capacitor
  is recommended". The pin log is also right that datasheet-log.md lines 715-720 are out of date: they say the rest of
  the datasheet was not searched.
- **C high closes the switch: correct.** Table 7-1 on p15 (L OFF, H ON) agrees.
- **IS(off) leakage, p7: correct.** It is +-1 uA at 5.5 V, and +-0.1 uA at 25 C.
- **Pin 1 voltage rating, p5 sec 5.1: correct.** VI/O is -0.5 V to VCC + 0.5 V. Note 4 limits it to 5.5 V. Note 3 lets
  only the negative rating be exceeded, and only if the clamp current is kept within its limit. IIOK is +-50 mA.
- **The datasheet-log.md line references are correct.** Line 933 is the control-level fact (p6/p7). Line 1696 is the p5
  rating, "rewired". Lines 689-720 are the channel-board table, whose phase switch has pin 1 = PF_x and pin 2 = GND.
- **Unused-input rule, p6 note 1: correct.**

### Wrong locators (the facts are right; only the pointers are stale)

1. Table header "Current filter switch (circuit.py 226-230)" should read 226, 233. The part() call is on line 233.
2. Table header "Phase filter switch (circuit.py 254-256)" should read 257.
3. "100 nF ... (circuit.py 225/233-ish 'decoupling', 257)" should read lines 241 and 259.
4. "10k pull-downs ... (circuit.py 284-285)" should read lines 298-299.
5. "Keep resistors ... 100k (current), 1M (phase): ... decisions 41 g, 42 f" is only half right. 41 g (decisions.md
   line 1337) and 42 f (line 1402) cover the phase filter's resistor, which was 100k and became 1M. The current filter's
   100k is decisions.md section 36, row f (line 921).

## Ratings: every pin is within its absolute maximum in normal running

| Pin | Highest / lowest voltage on the net | Limit | Result |
|---|---|---|---|
| 5 VCC | +3V3 | Absolute maximum 6 V for DBV (p5). Recommended 1.65-5.5 V (p6) | OK |
| 4 C | Driven by an ADS7038 push-pull output from AVDD (= +3V3_ADC, about 3.3 V), or held at 0 V by the 10k | VI -0.5 to 6 V for DBV (p5). Recommended 0-5.5 V (p6). "Inputs Accept Voltages to 5.5V" (p1), so a C pin driven while VCC is still off is also fine | OK |
| 1 A, current | INA240 OUT on VS = +3V3, through 1k. The output swings to no more than VS - 0.05 V typical and VS - 0.2 V worst case, and to GND + 1 mV (INA240 SBOS662C p5) | 0..VCC recommended (p6). -0.5 to VCC + 0.5 absolute (p5) | OK. The same rail feeds both parts, so it stays within the recommended range |
| 2 B, current | CF_x: 15 nF to GND, 100k to CURR_x. It has no source of its own, so it stays within pin 1's range | as pin 1 | OK |
| 1 A, phase | SENS_x = MOT_x x 3.3 / 85.7. With a 60 V battery (features.md line 185) it is 2.31 V | Leaves the recommended 0..VCC range above MOT = 85.7 V. Reaches the absolute VCC + 0.5 = 3.8 V at MOT = 98.7 V (VCC = 3.3 V) | OK in normal running. The bus surge diode is an SMBJ58A (circuit.py 1200). It holds 93.6 V at 6.4 A (vishay_smbj.pdf p2, row SMBJ58A), which gives 3.60 V on SENS: inside the absolute maximum, above the recommended range, during a surge only. Negative side: a -1 V swing on MOT gives -0.04 V on SENS. Reaching -0.5 V needs MOT below -13 V |
| 2 B, phase | PF_x: 100 nF to GND, 1M to SENS_x. It stays within pin 1's range, as the 41 g rewiring intended | as pin 1 | OK |

### What this check does not cover

- **The board with +3V3 off.** With +3V3 at 0 V, the absolute maximum on SENS_x is 0.5 V. A motor being turned by hand,
  or a bus that is live before the 3.3 V rail comes up, would exceed it once MOT is above about 13 V. The diode current
  through 82.4k is small: about 1 mA at 85 V, against the +-50 mA IIOK (p5). But p5 states the positive rating as a
  voltage, with no clamp-current exception. Whether +3V3 is always up whenever VBUS is above about 13 V depends on the
  supply chain (VBUS -> 12 V -> 5 V -> 3.3 V), and I did not check it.
- **Tolerance on the +3V3 rail.** A low rail lowers VCC + 0.5. The 98.7 V figure assumes exactly 3.3 V.
- **The INA240's own absolute-maximum output row.** I read only its swing specification.
- **What on-resistance and leakage do to the filters.** I did not re-check this.
