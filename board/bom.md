# Part numbers for the passives and connectors (proposal)

Written 2026-11-25. A proposal for the owner to decide on. Nothing in
`circuit.py` was changed. The chips (gate driver, MOSFETs, converters,
isolators, switches) already have part numbers and are not covered.

## What to take away

- **The shunt is settled enough to draw a footprint.** Proposed:
  Bourns CSS2H-2512R-L500F, 0.5 mΩ, 1 %, rated 6 W. That is three
  times the 1.8 W of a 60 A peak. Its maker's land pattern is in
  section 1, with numbers. KiCad's generic 2512 footprint must not be
  used.
- **The board cannot be ordered from this list yet.** Three parts do
  not fit the footprint or rating `circuit.py` gives them (problem
  list below), and stock could not be read at all: DigiKey answered
  "403 Forbidden" to an automated request, and I did not go round it.
- **The six 2.2 µF bus capacitors are worth about 1 µF each at
  50 V.** Ceramic capacitors of this kind lose capacitance when a
  steady voltage is across them. The maker's curve shows about 55 %
  lost at 50 V.
- **Most alternates are names only.** Murata, TDK (thermistors) and
  Würth refused automated access. Where an alternate's datasheet was
  not read, the table says "unverified" and gives no figures.

Terms, once each. A **shunt** is a very small resistor whose voltage
tells us the current. **TCR** (temperature coefficient of resistance)
is how much a resistor's value drifts per degree, in parts per million
(ppm). **Kelvin sense** means measuring the shunt's voltage through
two extra connections that carry no current, so the solder joints'
own resistance is not measured. **Derating** is the maker's rule for
how much less power a part may take as it gets hotter. **X7R** and
**C0G** are kinds of ceramic: X7R packs more capacitance but changes
with voltage and temperature, C0G barely changes. **Ripple current**
is the alternating current a capacitor may carry without overheating.
A **land pattern** is the maker's suggested copper shape.

## Parts that are a problem

| # | Part in `circuit.py` | Problem | What to do |
|---|---|---|---|
| 1 | Shunt, `R_2512_6332Metric` | Footprint mismatch (already finding 1 of the footprint review). The proposed part and its alternate also want different copper from each other, so the alternate is not a drop-in. | Build a project footprint from section 1. Treat the alternate as needing its own footprint. Done on the board 2026-11-25 for the Bourns part: `channel/footprints.py`, decision 19. |
| 2 | Bulk capacitors, "100u 100V", `CP_Elec_10x12.5` | No 100 µF 100 V surface-mount electrolytic was found in a 10 mm can. The ones found in a search are 12.5 mm or 16 mm across, rated about 0.45 A of ripple. Search snippets only, no datasheet opened: **unverified**. | Choose the part first, then the footprint. 0.45 A of ripple is small beside a 30 A drive: the bulk capacitors need a calculation of their own (not done here). |
| 3 | CVM2, "10u 100V", 1210 | No part found. KEMET's part sheet for a 10 µF 100 V X7R in 1210 (C1210C106K1RACTU) came back empty; its 10 µF 1210 X7R is a 50 V part. Other makers could not be read. | The gate driver asks for "greater than or equal to 10 µF local capacitance" on VM (SLVSDY6A page 9). Decide whether the bus capacitors already nearby count, or pick a larger case. |
| 4 | CVGLS, "1u 16V" | Meets the datasheet's words (16 V) but with no margin: the VGLS rail itself may reach 16 V (SLVSDY6A page 12, VGLS 13 / 14.5 / 16 V at VM = 15 V). | Use the 25 V part proposed below. Same size, no footprint change. |
| 5 | 56 kΩ upper divider resistors and the 237 kΩ on-time resistor, 0603 | Vishay rates its 0603 for 75 V (doc 20035, page 2). At the 75 V bus ceiling the 56 kΩ sees 70.8 V and the 237 kΩ sees close to the full 75 V (my arithmetic). Fine at 50.4 V, no margin while braking. | Use 0805 or 1206 here, or two resistors in series. Owner's decision. |
| 6 | Pin headers | Through-hole parts on a board otherwise built by machine on one side: a second soldering step at the assembler. Samtec's plain TSW is marked "Lead-Free Solderable: No, Lead Wave Only"; the HTSW version is "Yes". | Use HTSW, or surface-mount headers. Ask the assembler what the extra step costs. |
| 7 | Wire pads for 60 A | No source found that says a bare solder pad for 2.5 mm² wire is good for 30 A all day. Hand-soldered wires are also not factory assembly. | See section 6. **Unverified.** |
| 8 | Inductor alternate, diode alternate, thermistor alternate, all ceramic alternates | Second-maker datasheets could not be read. | Listed by name only. Read before buying. |
| 9 | Stock and price, every part | Could not read (DigiKey 403; Mouser not tried in the time). | A person should check the two sites before ordering. |

## 1. Current shunts (R, three per channel)

Needed: 0.5 mΩ, 1 %. Power is current squared times resistance:
60 A peak gives 1.8 W, 30 A all day gives 0.45 W.

| | Proposed | Alternate | Considered, not suitable |
|---|---|---|---|
| Part | Bourns CSS2H-2512R-L500F | Vishay WSLP2512L5000FEA | Vishay WSK2512 (four-terminal) |
| Value, tolerance | 0.5 mΩ, F = ±1 % | 0.5 mΩ, F = ±1 % | 0.5 mΩ, 1 % |
| Power at 70 °C | 6 W (at the terminal's temperature) | 3 W | 1 W: below the 1.8 W peak |
| Margin on 1.8 W | 3.3 times | 1.7 times | none |
| TCR | ±100 ppm/°C | ±400 ppm/°C for 0.5 to 0.99 mΩ | ±350 ppm/°C |
| Derating | Full power to 70 °C terminal temperature. The curve also marks 130 °C; the line between was not read off the picture: **unverified** | Full power to 70 °C ambient, falling to zero at 170 °C (graph axis) | not read |
| Pulse | Short-time overload test at 5 times rated power (duration not in the text: unverified). The pulse chart has curves for 0.3, 1 and 2 mΩ, none for 0.5 mΩ | Maker points to an online calculator; no figure in the datasheet | same |
| Terminals | Two. Maker draws two sense traces leaving the inner edges of the pads | Two. Maker draws "typical sensing traces" the same way | Four (true Kelvin) |
| Temperature range | −55 to +170 °C | −65 to +170 °C | −65 to +170 °C |
| Grade | AEC-Q200 (car industry test standard) | AEC-Q200 | AEC-Q200 |
| Source | Bourns "CSS2H-2512 Series", REV. 01/26, pages 1 to 3. https://www.bourns.com/docs/product-datasheets/css2h-2512.pdf | Vishay doc 30122, rev. 23-Nov-2026, pages 1 to 3. https://www.vishay.com/docs/30122/wslp.pdf | Vishay doc 30108, rev. 11-Dec-2023, pages 1 to 2. https://www.vishay.com/docs/30108/wsk2512.pdf |

Why Bourns first: twice the power rating and a quarter of the drift.
What the drift means: over a 100 °C rise, ±100 ppm/°C is ±1 % of
reading; ±400 ppm/°C is ±4 %.

**Land pattern, Bourns CSS2H-2512R-L500F** (datasheet page 2,
"Recommended Pad Layout", read from the drawing):

- two solder pads, each 1.80 mm long (along the part) by 3.40 mm wide;
- 3.40 mm of bare board between the two pads;
- so the copper spans 7.00 mm end to end, pad centres 5.20 mm apart;
- two thin sense traces leave the inner edge of each pad, at mid
  width, and run out side by side. Their width and spacing are not
  dimensioned in the drawing.
- Part body: 6.35 ± 0.15 by 3.05 ± 0.20 mm; the resistive middle is
  3.00 mm long; height 1.21 mm maximum for the L500.
- The maker's own measuring points ("Recommended Measurements") are
  5.36 mm apart along the part.

**Land pattern, Vishay WSLP2512, 0.5 to 0.99 mΩ** (doc 30122 page 2):
pads a = 3.05 mm long, b = 3.68 mm wide, gap l = 1.27 mm. The part's
metal ends are each 2.72 ± 0.254 mm long. The footprint review took
the letters from the column order; the drawing's labels in the text
agree (l is between the pads, b is across).

The two patterns differ: 3.40 mm gap against 1.27 mm. One footprint
does not serve both.

If true four-terminal sensing is wanted later: Bourns
CSS4J-4026R-L500F is 0.5 mΩ, 10 W at 70 °C, ±100 ppm/°C, four
terminals, about 10 mm long (Bourns CSS4J-4026 datasheet, page 1).
Its pad drawing was not fully read. It costs board area.

## 2. Bus and bulk capacitors

**Changed on the board since this was written (2026-11-25, late):** the
two "100u 100V" electrolytics are gone. The board now carries five
Panasonic EEHZS1K101UV hybrid capacitors (100 µF, 80 V), following
[lesson 09](../sim/09_bus_capacitors/README.md), which recommends six.
Their figures come from Panasonic's catalogue as read for that lesson
and were not re-read by a reviewer; the footprint is unverified; and
80 V against the 75 V braking ceiling awaits the owner
(`decisions.md`, entry 23). Problem 2 in the list above and the row
below describe the old parts.

| Position | Proposed | Facts read | Alternate |
|---|---|---|---|
| 2.2 µF 100 V X7R, 1210 (six at the half-bridges, one at the regulator input) | KEMET C1210C225K1RACTU | 2.2 µF, 10 %, 100 V, X7R, 1210. **At 50 V about 55 % of the capacitance is lost, leaving about 1.0 µF each** (read by eye from the maker's curve, give or take 5 points; at 30 V about 25 % lost, at 100 V about 77 %). Ripple: the "Current" curve peaks above 10 A near 1 MHz; no single rated figure given. | Murata GRM32 or TDK C3225 family, 2.2 µF 100 V X7R: **could not read** (Murata returned an error page). Unverified. |
| 100 µF 100 V electrolytic (two) | **None proposed.** See problem 2. | Candidates seen in search results only: Chemi-Con EMVY101ARA101MKE0S (12.5 mm can, 450 mA, 5000 h at 105 °C), Nichicon UUG2A101MNL1MS (12.5 × 16 mm, 440 mA, 2000 h at 85 °C). **Unverified**: no datasheet opened. | Panasonic EEE-FK2A101AM (16 mm can), unverified. |
| 10 µF 100 V, 1210 (CVM2) | **None proposed.** See problem 3. | | |

Source for the 2.2 µF part: KEMET (YAGEO group) part sheet for
C1210C225K1RACTU, generated 11/25/2026, page 1 (ratings) and page 2
(curves "Capacitance Change vs. DC Voltage Bias" and "Current"). It
was fetched from KEMET's part search earlier today; the exact address
was not recorded.

What it means: the seven bus ceramics together hold about 7 µF at
50 V, not 15 µF. Any simulation that used 2.2 µF each should be
rerun with 1.0 µF.

## 3. Gate-driver, charge-pump and regulator capacitors

What the DRV8353RS datasheet asks is from TI SLVSDY6A, pin table for
the 48-pin DRV8353R, pages 8 to 9. All proposed parts are KEMET
"SMD Comm X7R" unless marked; each figure is from that part's KEMET
sheet generated 11/25/2026, page 1.

| Position (`circuit.py` value) | Datasheet asks | Proposed | Rating against the ask |
|---|---|---|---|
| CVCP, VCP to VBUS (1u 16V) | X5R or X7R, 1 µF, 16 V | C0603C105K3RACTU, 1 µF 25 V X7R 0603 | 25 V against 16 V asked. The rail is at most 12 V above VDRAIN (page 12). |
| CVGLS (1u 16V) | X5R or X7R, 1 µF, 16 V | C0603C105K3RACTU | 25 V. The rail may reach 16 V (page 12): a 16 V part has no margin. |
| CSW, CPH to CPL (47n 100V) | X5R or X7R, 47 nF, "VDRAIN-rated" | C0805C473K1RACTU, 47 nF 100 V X7R 0805 | 100 V against a 50.4 V bus, 75 V ceiling. |
| CVM1 (100n 100V) | X5R or X7R, 0.1 µF, "VM-rated" | C0805C104K1RACTU, 0.1 µF 100 V X7R 0805 | 100 V against VM 75 V recommended maximum (page 11). |
| CVM2 (10u 100V) | "≥ 10 µF local capacitance" | none: problem 3 | |
| CDVDD (1u 6.3V) | X5R or X7R, 1 µF, 6.3 V | C0603C105K3RACTU (25 V) rather than the 6.3 V C0603C105K9RACTU | DVDD is a 5 V rail (page 9). A 25 V part loses less capacitance at 5 V. One fewer line on the order. |
| CVREF (100n) | X5R or X7R, 0.1 µF, 6.3 V | C0603C104K5RACTU, 0.1 µF 50 V X7R 0603 | 50 V against 6.3 V. |
| CIN, VIN (2.2u 100V) | X5R or X7R, "VM-rated" | C1210C225K1RACTU (section 2) | 100 V; VIN is rated to 95 V recommended (page 11). |
| CBST (10n 16V) | X5R or X7R, 0.01 µF, 16 V | C0603C103K5RACTU, 10 nF 50 V X7R 0603 | 50 V against 16 V. |
| CVCC (470n 16V) | X5R or X7R, 0.47 µF, 16 V | C0603C474K4RACTU, 0.47 µF 16 V X7R 0603 | 16 V as asked. VCC is a 7 V rail (page 9), so about half the rating. |
| COUT (22u 6.3V) | value from the regulator design, table 22 page 67 | C1210C226K8RACTU, 22 µF 10 V X7R 1210 | 10 V on a 3.3 V rail. |

Capacitance left under bias for these small parts: **could not
read** in the time. Each KEMET sheet has the curve on page 2 as a
picture; only the 2.2 µF one was opened.

Alternates for every row: Murata GRM, TDK C series or Samsung CL
parts of the same value, voltage, X7R and case. **Unverified**: no
second maker's sheet was read (Murata refused).

## 4. Small ceramics around the sensing and logic

| Position | Proposed | Note |
|---|---|---|
| 100 nF decoupling and filters (3.3 V nets, many) | KEMET C0603C104K5RACTU, 0.1 µF 50 V X7R | same part as CVREF |
| 1 µF on the converters (AVDD, DVDD, DECAP, six) | KEMET C0603C105K3RACTU, 1 µF 25 V X7R | same part as CVCP |
| 1 nF current filter (three) | KEMET C0603C102J5GACTU | Part number says C0G, 50 V, 5 %; the sheet was fetched but not opened: **unverified**. C0G is suggested because this capacitor sets a filter's speed. |
| 15 nF current filter (three) | KEMET C0603C153K5RACTU (X7R, 50 V) or C0603C153J3GACTU (C0G, 25 V) | Both sheets fetched, not opened: **unverified**. The 50 V C0G version (…J5GACTU) came back empty: not found. |

## 4b. Current amplifiers (added 2026-11-27)

| Position | Proposed | Note |
|---|---|---|
| Current amplifier, one per phase (three) | TI INA240A1PWR, gain 20, TSSOP-8, reel of 2000 | Part number and "Active" status from the package table at the end of SBOS662C (read 2026-11-27). Stock and price not checked. Footprint drawn from TI's page 37 (`channel/footprints.py`). |
| Its supply capacitor (three) | the 100 nF above | SBOS662C page 23 asks for 0.1 µF |

## 4c. The USB block (added 2026-11-28)

Part numbers as written in `channel/circuit.py`. Where each was read is
in `datasheet-log.md`, "The USB block". Stock and price were not checked
for any of them.

| Position | Proposed | Note |
|---|---|---|
| USB-C socket | GCT USB4105-GF-A (gold flash, tape and reel) | Its four shell tabs go through the board (0.95 mm stake), like the pin headers: a second soldering step, and four slots in the planes |
| USB bridge | FTDI FT232HQ (48-pin QFN) | Datasheet read from a distributor's copy. FTDI gives no land pattern |
| Protection diodes | TI TPD4E1U06DBVR | |
| 3.3 V regulator from the cable | TI TLV73333PDBVR | The same family as the 1.2 V regulator |
| Supply switch-over | TI TPS2116DRLR | 0.5 mm pitch, 1.2 x 2.1 mm: the smallest package on the board |
| The bridge's oscillator | ECS ECS-2520MV-120-DN-TR, 12 MHz, 20 ppm | The FPGA's is the 50 ppm "BN" grade: two different reels of one part |
| Lock-out inverter | TI SN74LVC1G14DBVR | The same part as the logic-lost delay's |
| Ferrite beads (three) | none chosen: "600 ohm at 100 MHz, 0.5 A", 0603 | FTDI's figure gives only that description. **No part, no datasheet** |
| Resistors (5.1 k, 12 k 1 %, 18 k, 47 k, 2.2 k, and more 1 k and 10 k) and capacitors (10 nF, and more 100 nF, 1 uF, 4.7 uF) | as the others of their kind | Only the 12 kohm needs 1 % |

## 5. Regulator inductor and diode, thermistor, resistors

| Position | Proposed | Facts read | Source | Alternate |
|---|---|---|---|---|
| LSW, 330 µH 0.5 A | Bourns SRN8040TA-331M (matches the footprint in `circuit.py`) | 330 µH ±20 %. Heating current 0.70 A (40 °C rise). Saturation current 0.75 A (inductance down 30 %). Winding resistance column reads 850 (milliohm, unit not re-read: unverified). | Bourns SRN8040TA, REV. 10/25, page 1. https://www.bourns.com/docs/product-datasheets/srn8040ta.pdf | No second maker read. Bourns SRR1260-331K (330 µH ±10 %, 1.15 A heating, 1.10 A saturation, REV. 03/26) is the same maker and a larger, different footprint. |
| DSW, 100 V 1 A Schottky, SMA | onsemi MBRA1H100T3G | 100 V. 1.0 A average. Surge 50 A. Forward drop at most 0.76 V at 1 A, 25 °C. Junction to 175 °C. AEC-Q101 version: NRVBA1H100T3G. | onsemi MBRA1H100/D, Rev. 4, October 2019, pages 1 to 2. https://www.onsemi.com/pdf/datasheet/mbra1h100-d.pdf | Diodes Inc. B1100-13-F or Vishay SS1H10: **could not read** (the files fetched were a different part's sheet and an error page). Unverified. |
| TH, 10 kΩ NTC, 0603 | Vishay NTCS0603E3103*LT (the * is the tolerance letter; 1 % is offered) | 10 kΩ at 25 °C. B value 3435 K ±1 % (B says how steeply resistance falls with heat). −55 to +150 °C. 125 mW maximum. AEC-Q200. The MT and HT endings are other curves (3610 K, 3960 K): the firmware's table must match the one bought. | Vishay doc 29056, rev. 29-Sep-2026, page 1. https://www.vishay.com/docs/29056/ntcs0603e3t.pdf | TDK NTCG or Murata NCP18XH103: **could not read** (both sites refused). Unverified. |
| All 0603 resistors | Vishay CRCW0603 e3 family, 1 % | 0.10 W at 70 °C. 75 V maximum. 1 % parts are ±100 ppm/K from 10 Ω up; the 1 Ω value is ±200 ppm/K. | Vishay doc 20035, rev. 14-Apr-2026, pages 1 to 2. https://www.vishay.com/docs/20035/dcrcwe3.pdf | Yageo RC0603FR-07 or Panasonic ERJ-3EKF: unverified, not read. |

The Vishay part number for each value was not built from the
ordering table (not read in the time): order by family, value and 1 %.

**Which resistors need 1 % or better, and why.** Buying every value
at 1 % costs almost nothing and avoids mix-ups, so that is the
proposal. The positions where it matters:

- 56 kΩ / 3.3 kΩ dividers (three phases and the bus): their ratio is
  the voltage reading's scale. Two 1 % parts give up to 2 % error.
  0.1 % parts here would be worth it if voltage accuracy matters
  (design decision, no reference).
- 3.24 kΩ / 10 kΩ feedback: sets the 3.3 V rail, which is also the
  converters' reference, so every reading scales with it.
- 237 kΩ: sets the regulator's on-time.
- 10 kΩ pull-ups on the two thermistors: half of each temperature
  divider.
- Current-sense gain: set inside the gate driver, not by outside
  resistors. The outside part that sets it is the shunt (1 %, plus
  its TCR, section 1).

Not critical (5 % would do): pull-ups and pull-downs (10 kΩ,
4.7 kΩ), the 1 kΩ filter and protection resistors, 100 kΩ RCL, the
1 Ω ripple resistor.

## 6. Connectors and wire pads

| Position | Proposed | Facts read | Alternate |
|---|---|---|---|
| 2×10, 1×2, 1×3 headers, 2.54 mm | Samtec HTSW series (2×10: HTSW-110-…-D; 1×2 and 1×3: HTSW-102/103-…-S). Pin length and plating codes not chosen. | Phosphor bronze pins; gold or tin over nickel; 4.3 to 6.3 A per pin depending on the socket it mates with; −55 to +125 °C with gold. HTSW is lead-free solderable, plain TSW is "Lead Wave Only". Samtec TSW/HTSW catalogue page. https://suddendocs.samtec.com/catalog_english/tsw_th.pdf | Würth WR-PHD 613 series: **could not read** (site returned an error). Unverified. |
| Five wire pads, `SolderWire-2.5sqmm` | No part: it is bare copper. | See below. | Board connector, see below. |

**Is a solder pad for 2.5 mm² wire adequate for 60 A peak, 30 A
continuous? Unverified.** I found no source to cite for the wire or
for the joint. What was read, as a comparison: Amass rates its XT60W
connector at 35 A with 12 AWG wire and a temperature rise up to 85 K
(XT60W-M specification, version 2025V0), and its three-pin MR60PW at
35 A maximum (MR60PW specification, version 2022V2). 12 AWG is a
thicker wire than 2.5 mm² (about 3.3 mm², from the gauge's
definition, not from a cited source). So a maker who sells 30 A-class
connectors pairs them with thicker wire than this pad is drawn for.
Suggestion: size the pads for 4 mm² or 10 AWG wire, or fit a board
connector, and get the wire's rating from its maker's datasheet once
a wire is chosen. The Amass documents were fetched earlier today; the
addresses were not recorded, and Amass parts were not checked at
DigiKey or Mouser.

## Stock, read 2026-11-25

A snapshot, and a poor one. DigiKey's product page returned
"HTTP 403 Forbidden" to an automated request. A web search's summary
of DigiKey pages for CSS2H-2512R-L500F disagreed with itself (the US
page shown both as "out of stock" and as "512 in stock"; 9,369 on the
Canadian page; a 17-week maker lead time on the UK page; $1.78 for
one). None of that is reliable. **Stock for every part in this file:
could not read.**

## What this does not cover

- Stock, price and lead time for any part.
- Whether MacroFab or any other assembler places these parts without
  special handling. All proposed surface-mount parts are in standard
  cases (0603, 0805, 1210, 2512, SMA, an 8 mm inductor); that is
  judgment, not a statement from an assembler.
- The bulk capacitors' ripple current: how much the drive puts into
  them was not calculated, and no part was chosen.
- Capacitance under bias for any ceramic except the 2.2 µF 100 V.
- Any second maker's datasheet for capacitors, the inductor, the
  diode, the thermistor or the headers.
- The Bourns shunt's derating line between 70 °C and its upper end,
  and its pulse rating at 0.5 mΩ.
- Wire current ratings.
- No footprint was made, `circuit.py` was not changed, and none of
  these parts has an entry in `datasheet-log.md` yet.
- Datasheets were read as text extracted from the PDFs, plus two
  pages viewed as pictures (the Bourns shunt's page 2, the KEMET
  2.2 µF curves). Figures that exist only in other pictures were not
  read. The copies were fetched on 2026-11-25; for Bourns, Vishay,
  onsemi and Samtec the address given was checked to answer with a
  PDF, but I did not compare it byte for byte with the copy read.

## 4d. The full-feature blocks (2026-11-29)

The chips, semiconductors, inductors and connectors added on 2026-11-29 (decisions.md, 33), counted from circuit.py.
Resistors and capacitors are not listed: their values are in circuit.py and they are generic 0402, 0603, 0805 and 1210
parts. **Stock, price and supplier part numbers were not read for any of them** (row G of features.md still open): a
person with a browser should check before ordering. Each maker's datasheet is in datasheet-log.md, "The full-feature blocks".

| Part (value in circuit.py) | How many | Footprint |
|---|---|---|
| 0456050.DRSDE 50A 80VDC | 1 | Littelfuse_456SDE_NANO2 |
| 120R@100MHz | 1 | L_0603_1608Metric |
| 24AA025E48T-E/OT | 1 | Microchip_OT_SOT-23-6 |
| 600R 0.5A | 1 | L_0603_1608Metric |
| ADS1220IPWR | 1 | TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm |
| AM26LV31EIPWR | 1 | TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm |
| AM26LV32EIPWR | 2 | TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm |
| BRAKE R + | 1 | SolderWire-2.5sqmm_1x01_D2.4mm_OD3.6mm |
| BRAKE R - | 1 | SolderWire-2.5sqmm_1x01_D2.4mm_OD3.6mm |
| IPB020N10N5LF | 1 | Infineon_PG-TO263-3_D2PAK (the battery switch, since 2026-11-30; a CSD19536KTT until then, decisions.md 34) |
| IPB027N10N5 | 3 | Infineon_PG-TO263-3_D2PAK (the reverse-battery MOSFET and the brake resistor's two, since 2026-11-30; CSD19536KTTs until then; the bridge's six are not counted in this table) |
| CSD19538Q3A | 1 | TI_DNH0008A_SON-8_3.3x3.3mm_P0.65mm |
| CSS2H-2512R-L500F 0.5m 1% | 1 | Shunt_Bourns_CSS2H-2512_Kelvin |
| ENCODER 1 | 1 | JST_GH_BM10B-GHS-TBT_1x10-1MP_P1.25mm_Vertica |
| ENCODER 2 | 1 | JST_GH_BM10B-GHS-TBT_1x10-1MP_P1.25mm_Vertica |
| ESD2CAN24DBZRQ1 | 1 | TI_DBZ0003A_SOT-23-3 |
| FORCE | 1 | JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertica |
| HALL | 1 | JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertica |
| HOLDING BRAKE | 1 | JST_XH_S3B-XH-SM4-TB_1x03-1MP_P2.50mm_Horizon |
| ICM-42688-P | 1 | LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y |
| LFE5U-45F-6BG256C | 1 | Lattice_caBGA-256_14x14mm_P0.8mm_Pad0.36mm_NS |
| LIMITS | 1 | JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertica |
| LM339LVPWR | 2 | TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm |
| LM5164DDAR | 1 | Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm |
| MBRA1H100T3G 100V 1A | 1 | onsemi_403D_SMA |
| POWER BUTTON | 1 | JST_XH_S3B-XH-SM4-TB_1x03-1MP_P2.50mm_Horizon |
| SMBJ58A | 1 | D_SMB |
| SN74LVC1G08DBVR | 2 | TI_DBV0005A_SOT-23-5 |
| SN74LVC1G14DBVR | 4 | TI_DBV0005A_SOT-23-5 |
| SN74LVC1G32DBVR | 1 | TI_DBV0005A_SOT-23-5 |
| SN74LVC1G74DCTR | 1 | TI_DCT0008A_SSOP-8_3x3mm_P0.65mm |
| SRN8040TA-680M 68u 1.65A | 1 | L_Bourns_SRN8040TA |
| SRP4020TA-2R2M 2.2u 4A | 2 | L_Bourns_SRP4020TA_4.45x4.06mm |
| SRP7028A-6R8M 6.8u 4.5A | 1 | L_Bourns_SRP7028A_7.3x6.6mm |
| TIP | 1 | JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertica |
| TLV62569PDDCR | 2 | TI_DDC0006A_SOT-23-6_Thin |
| TLV73325PDBVR | 1 | TI_DBV0005A_SOT-23-5 |
| TPD4E1U06DBVR | 2 | TI_DBV0006A_SOT-23-6 |
| TPS2116DRLR | 2 | TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm |
| TPS2553DBVR | 1 | TI_DBV0006A_SOT-23-6 |
| TPS48111LQDGXRQ1 | 1 | TI_DGX0019A_VSSOP-19_3x5.1mm_P0.5mm |
| TPS62933DRLR | 1 | TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm |
| UCC27524DR | 1 | TI_D0008A_SOIC-8_3.9x4.9mm_P1.27mm |
| made: cut for single-ended | 6 | SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm |

## 4e. The audit fixes (2026-12-06)

**What to take away:** 57 parts more (520, were 463), nearly all of kinds already on the board. Two part numbers are
new. Prices and stock were not read for any of them.

| Part | How many | What for | Source |
|---|---|---|---|
| Nexperia BAS16 (SOT23 switching diode) | 1 | The hold gate reaches the "on" line through it (audit 1.1) | "BAS16 series" data sheet, Rev. 6 |
| Nexperia BZX84-C15 (15 V Zener, SOT23) | 1 | Clamps the reverse-battery MOSFET's gate (audit 1.2) | "BZX84 series" data sheet, Rev. 7 |
| Nexperia BZX84-C5V1 (5.1 V Zener, SOT23) | 1 | Clamps the stop line (audit 1.7) | the same |
| Littelfuse SMBJ5.0A | 1 | Surge diode on the logic side's 5 V (audit 1.7) | the SMBJ series data sheet already used |
| TI SN74LVC2G08DCTR | 3 more (5) | The trip gates on the six switch commands (audit 1.5) | SCES198N |
| TI SN74LVC1G14DBVR | 3 more (9) | The Hall lines' inverters (audit 1.3) | SCES218AA |
| JST BM05B-GHS-TBT | 2 | The CAN connectors, in place of two 5-pin headers (audit 1.7) | JST's GH data sheet |
| 41.2 kΩ 1 % 0603 | 8 | The voltage dividers' upper resistors, two in series each, in place of four 56 kΩ (audit 1.6). Problem 5 above is settled by this for the dividers | Vishay doc 20035 |
| 12.1 kΩ 1 %, 2.2 Ω, 4.7 kΩ, 10 kΩ, 300 kΩ, 560 kΩ 0603; 100 nF | a few | The over-voltage trip's level, the converters' reference filter, the stop line, a pull-up, the button's dividers | as the other 0603 parts |
| Test points, alignment marks, mounting holes | 23, 3, 6 | Nothing to buy: copper and holes | |

Not covered: an assembler's own list of the parts it stocks; whether 1 % is tight enough for the over-voltage trip
(blocks.py 7a works it out for 1 %).
