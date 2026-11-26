# Review of the datasheet log

Reviewed 2026-11-25: `board/datasheet-log.md` against
`board/channel/circuit.py` and TI's datasheets. Nothing else was
changed. The audit had an 18-minute limit; "What this review did not
cover" at the end says where it stopped.

## What to take away

1. What the log does say is mostly true: of 34 entries checked against
   the datasheets, none was unsupported. Four cite the wrong page.
2. The log is far from complete. It is a list of facts read, not a list
   of connections. 58 IC pins have a number from a datasheet but no
   entry saying what they are tied to, and 24 have no datasheet-checked
   entry at all (the whole ISO7760F, and the supply pins of the other
   two isolators).
3. Four entries are stale. The worst: the log still says the
   regulator's current-limit resistor is 100 kΩ. The circuit has 1.1 MΩ.
4. The log says the LM5008A datasheet was not read. `circuit.py` now
   cites it (SNVS583H, page 15) for that 1.1 MΩ. The log has no entry
   for it, and no row in its Documents table.
5. About 20 part values round the ICs trace to nothing in the log. Most
   are voltage ratings and decoupling capacitors, which are low risk,
   but the rule asks for them to be logged as design decisions.

## Summary

| Part | Pins with no datasheet-checked entry | Pins numbered, but connection not described | Entries sampled: right / wrong page / unsupported / could not check | Values with no source | Stale entries |
|---|---|---|---|---|---|
| DRV8353RS (49 with pad) | 0 | 18 (and 7 more only half covered) | 15 / 4 / 0 / 0 | 11 | 2 |
| CSD19532Q5B × 6 | 0 (see note on pins 6 to 8) | 0 | 5 / 0 / 0 / 1 | 1 | 0 |
| ADS7038 × 2 | 0 | 24 (12 each) | 3 / 0 / 0 / 0 | 2 | 1 |
| ISO7760F | 16 | n/a | n/a | 2 | 1 (shared) |
| ISO7761F, ISO7761 | 8 (4 each) | 24 (signal on each channel) | 4 / 0 / 0 / 1 | 4 | (same entry) |
| SN74LVC1G66 × 6 | 0 | 18 (A, B, C on each) | 1 / 0 / 0 / 0 | 6 | 0 |
| Total | 24 | 84 | 28 / 4 / 0 / 2 | about 26 | 4 |

How pins were counted. "No datasheet-checked entry": no entry gives the
pin's number from a datasheet page. "Connection not described": the
pin is in a blanket list ("pin numbers, all 48") but no entry says what
it is tied to, or why, with a page. A group entry ("INHx, INLx") with a
page counts as covered.

## 1. Completeness: pins with no entry

### DRV8353RS

Numbered by the blanket entry (DRV pages 8 to 9, and the CSV matches
the datasheet's table), but no entry describes the connection:

- GHA 8, GHB 17, GHC 18 (to the high-side gates)
- SHA 9, SHB 16, SHC 19 (to the motor wires)
- GLA 10, GLB 15, GLC 20 (to the low-side gates)
- SPA 11, SPB 14, SPC 21 (to the top of each shunt)
- SOA 25, SOB 24, SOC 23 (amplifier outputs, to the filters)
- GND 1, AGND 27, PAD 49 (to ground)

Half covered: an entry touches the pin but does not give the
connection the circuit makes.

- VM 5, VDRAIN 6, VIN 43: their capacitors are logged. That all three
  are tied to the one VBUS net is not. The pin table (page 9) allows
  VM "either VDRAIN or separate gate driver supply": worth an entry.
- VREF 26: the log names CVREF's pins. It does not say VREF is tied to
  +3V3, nor that the pin table asks for 0.1 µF, 6.3 V there.
- SDI 30, SCLK 31: covered only by the "100 kΩ to ground" entry.
- DGND 41: appears only as the far end of the DVDD capacitor.
- SNA 12, SNB 13, SNC 22: logged as a design decision (tied straight to
  ground). Counted as covered. The pin table's own words ("low-side of
  the current shunt resistor", page 9) are not cited.

### CSD19532Q5B (six)

Pins are logged (FET page 1) and that was checked: 1 to 3 source,
4 gate, 5 to 8 drain. Two gaps:

- KiCad's symbol has one drain pin, number 5. Pins 6, 7 and 8 never
  appear in `circuit.py`. The log should say that the footprint joins
  5 to 8 as one pad, and where that is checked.
- No entry says which net each gate, drain and source goes to. For a
  MOSFET the pin name is the connection, so these are not counted.

### ADS7038 (two)

Numbered by the blanket entry (ADC page 3, CSV matches), connection not
described, on each converter:

- AIN0 15, AIN1 16, AIN2 1, AIN3 2, AIN4 3, AIN5 4, AIN6 5, AIN7 6
- SCLK 13, SDI 14
- GND 9, thermal pad 17 (the datasheet says "connect to GND", page 3;
  not logged)

On converter 2, AIN2 to AIN7 are tied to ground as spares. No entry,
and no "design decision" line, covers that. The 10 mA entry (ADC
page 4) is the reason for the 1 kΩ on converter 2's AIN0 and AIN1 but
does not name those pins.

### ISO7760F

No pin has a datasheet-checked entry. The log says so itself ("NOT
compared with the datasheet"). All 16: VCC1 1, INA 2, INB 3, INC 4,
IND 5, INE 6, INF 7, GND1 8, GND2 9, OUTF 10, OUTE 11, OUTD 12,
OUTC 13, OUTB 14, OUTA 15, VCC2 16 (numbers from KiCad's symbol). The
datasheet's drawing is figure 4-1 on ISO page 3. This review did not
compare it either.

### ISO7761F and ISO7761

- Signal pins 2 to 7 and 10 to 15 are logged from figure 4-2 (ISO
  page 4). Checked: it matches KiCad's symbol.
- Not logged on either part: VCC1 1, GND1 8, GND2 9, VCC2 16.
- No entry says which signal rides on which channel, for any of the
  three isolators. The reasoning is in `circuit.py`'s comments only.

### SN74LVC1G66 (six)

Pins are logged (SW page 3; checked, DBV package: A 1, B 2, GND 3, C 4,
VCC 5). Not logged: that C high closes the switch (stated in a
`circuit.py` comment with no page), the 3.3 V supply against the
part's range, and the switch's on-resistance, which sits in series
with every switched filter capacitor. Affects A 1, B 2, C 4 on each of
the six.

## 2. Correctness: 34 entries checked

Each cited page was printed with `pdftotext -f N -l N` and searched for
the fact.

### Wrong page (the fact is true)

| Entry | Log says | Datasheet |
|---|---|---|
| VGLS is an 11 V regulator output | DRV page 8 | Page 9: "11-V internal regulator output" |
| Regulator parts (CBST, CVCC, diode, inductor...) | DRV table 22, page 67 | Table 22 is on page 68. Page 67 ends with table 21 |
| Which two pins each capacitor sits across | DRV tables 21 and 22, page 67 | Table 21 is on 67, table 22 on 68 |
| Overcurrent: "all MOSFETs off, nFAULT low" | DRV page 38 | Page 38 gives the threshold only and says action follows "the device VDS fault mode". The MOSFETs-off, nFAULT-low words are in the fault-mode text elsewhere |

### Supported as written (28)

DRV: 9 to 100 V and gains (p1); ENABLE low is sleep (p53); threshold
0.06 to 2 V (p38); nFAULT and SDO open-drain (p9, p67 note 1); driver
capacitor values (pp8-9, table 21); C3 near VCC and RTN (p48); CVCP's
second pin is VM in table 21 (p67); equation 7 (p47); equation 8 and
400 ns (p49); equation 6 (p47); off-times at RCL = 100 kΩ (p17); 25 to
50 mV ripple (p47); nSCS wording (p9) and 10 ns (p18); 100 kΩ
pull-downs (p12, figure 37 on p39); 6x PWM table 1 (p30); layout words
(p78); land pattern numbers and "vias are optional" (p95); stencil,
69 % (p96).

FET: 100 V, 4.0 and 4.9 mΩ, 48 nC, 8.7 nC, 0.8 °C/W (pp1, 3); 150 °C
(p1); pins (p1); package D1, E1, b (p8); sections 7.2 and 7.3 are on
p9.

ADC: 2.35 to 5.5 V, supply is the reference, 1 µF on three pins (pp1,
3); CS active low and SDO hi-Z (p3); 10 mA (p4, section 6.1).

ISO: default states, table 7-2 and both notes (p29); ISO7761 without F
is default high, DW-16 (p28); figure 4-2 pins (p4); ISO7761DWR active
(p38).

SW: pins (p3).

The worked values were recomputed by hand: 3.31 V, 651 ns, 547 ns,
101 kHz, 93 mA, 70 mV, 59.3 V, ±165 A and ±82.5 A all agree.

### Could not check

- FET on-resistance against temperature (figure 8, p6): the figure is
  there. The values read from the curve are in an image.
- Isolator inputs "1.5 MΩ to the supply (plain) or to ground (F)":
  1.5 M and ~20 are on p29. Which rail each goes to is in the drawing.
- The land-pattern and stencil dimensions for the MOSFET (p9) are in a
  drawing. Only the section headings were confirmed.

## 3. Values that trace to nothing in the log

Not in "What was read", not in "Worked values", and not in "No
reference, design decision".

Gate driver and regulator:

- **RCL 1.1 MΩ.** Sourced in a `circuit.py` comment (LM5008A page 15,
  DRV equation 9 on page 49). The log has neither. See section 4.
- CVREF 100 nF: the pin table (p9) asks for 0.1 µF, 6.3 V. The log's
  capacitor entry leaves VREF out. The part has no voltage rating in
  `circuit.py`.
- CIN 2.2 µF 100 V: the datasheet gives a rating rule only ("VIN-rated",
  table 22). The value is ours and is not logged.
- COUT 22 µF 6.3 V: no source.
- Ripple resistor 1 Ω: used in the worked values, never stated as a
  choice.
- Inductor current rating 0.75 A: 330 µH is logged as a decision, the
  rating is not. (The switch limits at 0.51 A, DRV page 49; that would
  be the source.)
- Schottky diode 100 V 1 A: no source.
- Voltage ratings 100 V on CVM1, CVM2 and the charge-pump capacitor:
  the datasheet says "VM-rated" and "VDRAIN-rated". Choosing 100 V for
  a 50.4 V bus is a decision, not logged.
- Voltage ratings 16 V (CVCP, CVGLS, CBST, CVCC) and 6.3 V (CDVDD):
  these are the datasheet's (pp8-9, tables 21 and 22). The log gives
  the values and leaves the ratings out.

Power stage:

- Shunt rating "3 W 1 %": 0.5 mΩ is logged, the rating is not.

Sensing:

- 1 kΩ input protection on TEMP_MOTOR and FORCE: reasoned in a
  `circuit.py` comment, which calls it a design decision. Not in the
  log's list.
- 10 kΩ with each thermistor (two): these set a divider, not a
  pull-up. "10 kΩ pull-ups" in the log may be meant to cover them. It
  should say so.
- 100 nF decoupling on each of the six switches: no source.
- Converter 2's six spare inputs tied to ground: no entry.

Isolation:

- 100 nF on VCC1 and VCC2 of each isolator (six): no source. If the
  datasheet recommends a value, cite it.

Covered loosely by the design-decision list, and fine as they are:
filter values (1 kΩ, 1 nF, 15 nF, 100 nF), dividers (56 kΩ, 3.3 kΩ),
10 kΩ pull-ups and pull-downs, 4.7 kΩ on MISO, bulk capacitors,
330 µH. The list would be easier to check if it named each value.

## 4. Stale entries

1. **"100 kΩ for RCL (the datasheet's own test condition)"** under "No
   reference, design decision". `circuit.py` has 1.1 MΩ, with a
   derivation. The entry is wrong on the value and on the "no
   reference".
2. **"Not read: the LM5008A's own datasheet."** It has been read:
   `circuit.py` cites SNVS583H page 15, and page 15 does carry the RCL
   rule ("must be greater than the maximum normal off-time"). The
   Documents table needs a row for it, with revision and hash.
3. **"ISO7760 and ISO7761 pins: from KiCad's library symbols, NOT
   compared with the datasheet."** Seven rows up, another entry gives
   the ISO7761 pins from figure 4-2. The warning is now true only for
   the ISO7760F.
4. **"A shortfall found while writing this log"** (one capacitor shared
   by AVDD and DVDD). `circuit.py` now gives each converter three 1 µF
   capacitors. The section describes a circuit that no longer exists
   and sends the reader to STATUS.md to find out.

Behind the circuit, though not wrong:

- The worked value "Regulator frequency ... 101 kHz" has no caveat.
  `circuit.py` now says that holds only at heavy load, and that the
  board runs at about 37 kHz.
- The log never mentions that the three chip selects sit on the
  isolator without the F, nor the two 1 kΩ series resistors. It has
  the facts behind both changes (table 7-2; the 10 mA limit) but not
  the connections.
- Two pairs of entries say the same thing twice (isolator default,
  ISO pages 1 and 29; converter SDO, ADC page 3 twice).

## What this review did not cover

- Section 2 is a sample, 34 of about 40 rows. The MOSFET's and the
  driver's land-pattern numbers were not compared digit by digit with
  the drawings.
- ISO7760F's pins were not compared with figure 4-1. That is still
  open.
- The log's two footprint notes (via ring 0.5 mm; 25 heat vias of
  0.3 mm at 0.8 mm) were not checked against `layout.py`. The 0.5 mm
  ring does match `footprints.py`.
- Whether each value is a good choice. This review only asks whether
  it has a source.
- The reference board's log, which holds the SN74LVC1G66's hash.
- No check was run, and nothing in `board/channel` was run or changed.
