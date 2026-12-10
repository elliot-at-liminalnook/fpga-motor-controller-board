# AM26LV32EIPWR (U48, motor 1) -- check of "bank 5 back-drive" claim

| Item | Net / fact (circuit.py as now) | Source read |
|---|---|---|
| U48 VCC, G | +3V3 (board's TLV62569 rail) | circuit.py encoder_port(): rx = {"VCC": "+3V3", "G": "+3V3", ...} |
| U48 1Y/2Y/3Y | M1_ENC_A / M1_ENC_B / M1_ENC_Z | circuit.py encoder_port() loop |
| M1_ENC_A/B/Z at module | J2 7 / 11 / 9, balls F2 / A1 / F1, bank 5 | circuit.py constraint table (lines ~960-962) |
| Bank 5 supply | VCCIO5/VCCIO10 on module net VDD_3V3 | SOM schematic (som_52300_schematic.pdf) p2 |
| VDD_3V3 source | U1300 TMI7003C from VCC_5V | SOM p4 |
| Board VCCIO inputs | only VCCIO0/1, 2/3, 6/7 go to +3V3 | circuit.py lines 887-891; SPEC sec. 3 |
| U48 output high | VOH >= VCC - 0.1 V at 100 uA | RX p5 |
| U48 Ioff | +-100 uA, VCC = 0, VO 0 or 5.5 V | RX p5 |
| GW5A hot socket | IHS 150 uA max, only at VIN = VIL(max) | DS1103-1.1.1E p49, table 3-8 |
| GW5A abs max (25) | VCCIO -0.5..3.75 V; no I/O pin VIN row | DS1103-1.1.1E p45, table 3-3 |
| Gowin: sequencing | "no power-on and power-off sequence requirements for core voltage and pin voltage"; "Support hot socket" | UG304-1.3.8E p4-5, sec. 3.1 and 3.3 |
| TMI7003C timing | not on disk: UNVERIFIED | -- |
| 3.3 V on a pin of an unpowered bank | not quantified by Gowin above VIL(max): UNVERIFIED | DS1103 p49 |
