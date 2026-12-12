# LM339LVPWR, dual board, "trip comparators 2" (second LM339LV of each channel), comparators 3 and 4

Source: docs/datasheets/lm339lv.pdf, SNOSDA4D. Nets from board/dual/circuit.py, dual Rev A.

| Pin | Name | Net (M<n>_) | Datasheet | Note |
|---|---|---|---|---|
| 8 | IN3- | OV_SENSE (VBUS x 3.3k / 85.7k, 1 nF) | p5 Table 4-1 (pin 8 IN3-); p6 5.3 input range -0.1 to 5.6 V; p12 5.11 common-mode GND to V+, VOS +-3 mV -40..125 C | over-voltage sense |
| 9 | IN3+ | OV_TRIP_REF (3.3 V x 23.7/33.7) | p5 Table 4-1 (pin 9 IN3+); p6 5.3; p12 5.11 | over-voltage level |
| 14 | OUT3 | OC_N (shared, open drain) | p5 Table 4-1 (pin 14 OUT3); p20 6.4.3 (IN- above IN+ -> output low) | trips when OV_SENSE > OV_TRIP_REF |
| 10 | IN4- | OC_LO_REF | p5 Table 4-1 and p12 | lower limit |
| 11 | IN4+ | OV_SENSE | p5 Table 4-1 and p12 | independent bus divider |
| 13 | OUT4 | OC_N | p5 Table 4-1 and p20 | trips below the lower limit |

Existing citations found wrong-table: circuit.py line ~1233 ("SNOSDA4D p8") and datasheet-log.md line 1697 ("SNOSDA4D p8"): p8 is section 5.7, TL3x1LV; LM339LV is p12, section 5.11. Figures identical (VOS +-3 mV; VCM GND..V+), so no circuit change.
