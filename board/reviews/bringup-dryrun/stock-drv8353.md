# Parts availability: the gate driver, TI DRV8353RS

Read on 2026-12-10. This is a read-only check: nothing was bought, no account
was used, and nothing in the project was changed or run.

**What to take away.** The driver the board uses, DRV8353RSRGZR, is an
active part, but no seller that could be read had it in stock today. The
closest swap is the **DRV8350RSRGZR**. It uses the same package, the same
land pattern and the same pins for everything this board connects. Three
small changes come with it, one of them in the FPGA. The 40-pin "RTA"
parts (DRV8353SRTAR / SRTAT) are in stock, but they need a new footprint,
new pin numbers and fresh layout around both drivers.

Terms used below:

- **Order code.** The full part number you buy. In this family the ending
  gives the package and the reel size: `RGZR` = 48-pin VQFN, 2,500 on a
  reel; `RGZT` = the same chip, 250 on a reel; `RTAR` / `RTAT` = 40-pin
  WQFN, 2,000 / 250 on a reel (`drv8353.pdf`, Package Option Addendum,
  PDF pages 82 to 83).
- **Lifecycle.** The maker's status for a part. *Active* = in production.
  *NRND* = "not recommended for new designs". *Obsolete* = no longer made.
- **Land pattern / footprint.** The copper pads on the board that the
  chip is soldered to.

## 1. What the board uses (from the project files)

- `board/dual/circuit.py` line 183 places `DRV8353RSRGZR`, one per motor
  channel, on footprint `channel:QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L`
  (line 64). `board/dual/BOM.md` gives 2 per board (line 65).
- `board/dual/bom.py` line 373 prices it at LCSC. `BOM.md` line 65 records
  $5.7718 each with 0 in stock, and line 163 says "TI only. 0 at LCSC on
  2026-11-29. Other sellers not read."
- **The board uses neither of the extras that the "3" and the "R" in the
  name stand for** (`circuit.py` lines 174 to 182):
  - the buck regulator (the "R" part): FB, RT/SD and RCL go to GND, and SW
    and BST are left open. Only VCC gets a capacitor (CVCC, 470 nF);
  - the three current-sense amplifiers (the "3" part): SPx and SNx go to
    GND, and SOx are left open. VREF is tied to +3V3 and has a 100 nF
    capacitor (CVREF). The board measures current with its own INA240s.
- The FPGA sets the driver up over SPI. `fpga/dual/rtl/drv8353_cfg.v`
  lines 50 to 54 write registers 2 to 6 and read each one back. Register 6
  (CSA Control) is written as 0x2A3 to switch off the unused amplifiers'
  own trip (`fpga/dual/DRV8353.md` line 103).

Since the board uses neither extra, the cheaper and simpler members of the
family could do the job. Section 4 covers that.

## 2. Lifecycle, from TI

| Order code | TI status | Source |
|---|---|---|
| DRV8353RSRGZR, DRV8353RSRGZT | **Active** | ti.com/product/DRV8353R today (the page's status mark is "ACTIVE"). The Package Option Addendum dated 6-Feb-2026 inside `docs/datasheets/drv8353.pdf` (PDF p83) also lists both as "Active", "Production" |
| DRV8350RSRGZR, DRV8350RSRGZT | **Active** | ti.com/product/DRV8350R/part-details/DRV8350RSRGZR today ("ACTIVE"); addendum PDF p82 |
| DRV8353SRTAR, DRV8353SRTAT | **Active** | ti.com/product/DRV8353 today ("ACTIVE", per a page summary); addendum PDF p83 |
| DRV8353RHRGZR | Active | addendum PDF p82 to 83 |

No part in the family is NRND or obsolete. TI's part pages show a
"CUSTOM" label next to each order code. That is a button for TI's
custom-quantity reels, not a lifecycle status (read from the page's own
markup).

## 3. Stock and price seen today (2026-12-10)

Prices are USD per chip. "At 5" means the price break that 5 pieces fall
in. Five boards need 10 chips, which at LCSC falls in the 10+ break (also
given).

| Seller | Order code | In stock | At 5 | At 10 | At 100 | How read |
|---|---|---:|---:|---:|---:|---|
| TI | DRV8353RSRGZR | not shown ("Not available" in the buy box) | 3.877 (1 to 99) | 3.877 | 3.161 (100 to 249) | TI part page, read in a browser |
| TI | DRV8353RSRGZT | not shown ("Not available") | 5.963 | 5.963 | 4.862 | same page |
| LCSC (C506246) | DRV8353RSRGZR | **0** | 9.0744 (1+) | 8.3092 | 7.453 | LCSC product data (`wmsc.lcsc.com` product detail) |
| LCSC (C2150650) | DRV8353RSRGZT | **0** | 8.3981 | 7.5145 | 6.4047 | same |
| LCSC (C2868224) | DRV8353RHRGZR | 55 | 12.9491 | 11.2174 | 9.2756 | same |
| LCSC (C2150748) | **DRV8350RSRGZR** | **1** | 4.951 | 4.8352 | 4.6797 | same |
| LCSC (C2859805) | DRV8350RSRGZT | 0 | 7.4297 | 6.3897 | 5.2244 | same |
| LCSC (C2150480) | DRV8353SRTAT | **199** | 3.8807 (1+) | 3.3265 | 2.9973 (30+; next break is 250) | same |
| LCSC (C1518717) | DRV8353FSRTAR | 789 | 7.2733 | 6.5091 | 5.5464 | same. A different "F" part: see section 5 |
| DigiKey | DRV8353RSRGZR | **not read** | | | | the site's bot check blocked every request |
| Mouser | DRV8353RSRGZR | **not read** | | | | "Access Denied" bot check |
| Arrow, Findchips, Octopart | | **not read** | | | | timed out, or returned an error or a block |

Notes on the table:

- **DigiKey and Mouser were not read.** Both put up a "verify you are not
  a bot" page. Getting past that is not allowed, so I stopped there. A web
  search summary said DigiKey US had DRV8353RSRGZR out of stock, on
  backorder, with an 18-week maker lead time. That is second-hand and was
  not seen on DigiKey's own page, so treat it as **unverified**. The owner
  can check both pages in a normal browser in a minute.
- **TI's own stock count was not read.** The part page printed "Not
  available" where the buy box goes. When I asked TI's stock service
  directly, it answered with a bot check, so I stopped. TI's prices above
  are list prices from the same page.
- **LCSC's price has gone up since the BOM.** `BOM.md` has $5.7718; today
  the 1+ price is $9.0744 and the 100+ price is $7.453. With 0 in stock,
  LCSC's figure may only be a placeholder.
- Search snippets for other sites (electronicsdatasheets.com, JLCPCB)
  gave other numbers, such as "595 at LCSC" and "7 at JLCPCB" for the
  DRV8350RSRGZR. Those were not confirmed on the sellers' pages and are
  left out of the table.

**In short:** no seller that could be read has DRV8353RSRGZR in stock
today. The only stock of a 48-pin family member found was the hardware
variant (DRV8353RHRGZR, 55 at LCSC), which does not suit this board (see
5). TI's own store is the cheapest list price, but its stock is unknown.

## 4. Alternate 1 (recommended to consider): DRV8350RSRGZR, same footprint

**What it is.** The same family and the same datasheet (`drv8353.pdf`,
SLVSDY6A). It keeps the buck regulator and the SPI port. It has no
current-sense amplifiers (Device Comparison Table, p3). This board uses
none of the amplifiers, so nothing is lost.

**Footprint: no change.** Both 48-pin parts are "VQFN (RGZ) 48" in the
addendum (PDF p82 to 83). The datasheet has only one RGZ0048L drawing
(PDF p94 to 96), and it serves both parts. The board's footprint was
drawn from that drawing (`board/datasheet-log.md` line 51).

**Pins: the same for everything the board uses.** Compare the DRV8353RS
pin table (p8 to 9) with the DRV8350RS pin table (p5 to 6). Power, charge
pump, gate outputs, SHx, SPI, ENABLE, nFAULT, INHx/INLx and the buck pins
all have the same numbers. Only pins 11 to 14 and 21 to 26 differ:

| Pin | DRV8353RS (p8 to 9) | DRV8350RS (p5) | Board net today | Change needed |
|---|---|---|---|---|
| 11, 14, 21 | SPA, SPB, SPC: low-side source sense and amplifier input | SLA, SLB, SLC: "Low-side source sense input" | GND | None. On the 8350 the low-side overcurrent check measures SHx to SLx; on the 8353 it measures SHx to SPx (p38). Both are tied to GND, so it measures the same thing |
| 12, 13, 22 | SNA, SNB, SNC | NC: "can be left floating or connected to system ground" | GND | None (GND is allowed) |
| 23, 24, 25 | SOC, SOB, SOA | NC | open | None |
| 26 | VREF | NC | **+3V3**, with CVREF 100 nF | **Change.** The datasheet only allows "floating or connected to system ground" (p5), not 3.3 V. Leave it open or tie it to GND, and remove CVREF |

(Pin 12 on the DRV8350RS is NC and pin 13 is NC. The 8353's SNB is pin 13,
so it is covered.)

**FPGA: one change.** In the register map (Table 9, p56), registers 0 to 5
are the same on both parts, but on the DRV8350S/RS **address 6 is
"Reserved"**. The same page says: "Do not modify reserved registers... 
Writing to these registers may have unintended effects." So
`drv8353_cfg.v` must stop writing and reading back register 6: 9 words
instead of 11, and W6 is dropped. As it stands, the read-back of register
6 would probably fail and hold the bridge off. That part is a guess; the
datasheet does not say what a reserved register reads back.

**Other cost.** One capacitor fewer per channel (CVREF). The 2 × 2.5 mA
that VREF draws from 3.3 V comes off the supply budget (`circuit.py` line
760 counts it, citing p15). The pin log (`board/channel/pins/DRV8353RS.csv`)
and the datasheet reference log would need a DRV8350RS entry. Layout:
nothing moves.

**Stock: thin.** 1 at LCSC today. TI's price and stock did not load. It
helps only if DigiKey, Mouser or TI have it, and none of those could be
read.

## 5. Other options, and why they are weaker

**DRV8353SRTAR / DRV8353SRTAT (the 40-pin "RTA" parts).** These have
stock: 199 of the SRTAT at LCSC, $3.33 at 10. Same SPI and registers as
today, amplifiers included, no buck regulator (p3). What changes:

- **Package:** WQFN-40, 6 × 6 mm, instead of VQFN-48, 7 × 7 mm (p1, Device
  Information). A new footprint has to be drawn from drawing RTA0040B
  (PDF p98 to 100) and logged, as the RGZ one was.
- **Every pin number changes.** For example (p6 to 7): CPL 1, CPH 2, VM 3,
  VDRAIN 4, VCP 5, GHA 6, SHA 7, GLA 8, nFAULT 26, SDO 27, SDI 28, SCLK 29,
  nSCS 30, ENABLE 31, INHA 32, DVDD 38, GND 39, VGLS 40. The board's
  `by_name` mapping in `circuit.py` would carry over, because it uses pin
  names, but the symbol and the pin CSV would need redoing.
- **The pins with no RTA equivalent go away:** VIN, VCC, SW, BST, FB, RT/SD,
  RCL and DGND. Remove CVCC (470 nF) and the GND ties on FB, RT/SD and
  RCL. `bom.py`'s BUCK_VCC limit (line 137) no longer applies.
- **Layout:** both driver areas would have to be placed and routed again,
  with the layout still in progress. This is the main cost.
- Moisture rating is better (MSL 1 against MSL 2, addendum p83). Thermal
  figures differ: `drv8353.pdf` section 7.4 (p11) gives a column for each
  package. The heat checks would need to be run again.

**DRV8353RHRGZR (hardware variant), 55 at LCSC.** It fits the same
footprint, but pins 29 to 32 become MODE, IDRIVE, VDS and GAIN instead of
SPI (p8). Gate current, dead time and the overcurrent trip would then be
set by resistors, not by the FPGA. That undoes the design in
`drv8353_cfg.v`, which was chosen because the reset gate current must not
be used with this MOSFET (its header, lines 5 to 7). It is also the
dearest part in the table. **Not recommended.**

**DRV8353FSRTAR, 789 at LCSC.** It is not in `drv8353.pdf`, which only
covers DRV8350, DRV8350R, DRV8353 and DRV8353R. What the "F" means, its
pins and its ratings are **not verified**: its own datasheet would have to
be downloaded and read first. It is in the same WQFN-40 size as the RTA
parts, so it would carry at least the RTA costs above.

**Outside the family.** Not searched in this check. DRV8323 search hits
appeared, but that is a different part with a lower voltage. Its rating
was not read, so it is not suggested here.

## 6. What this check does not cover

- The real stock and prices at DigiKey, Mouser, Arrow and TI. These were
  blocked or not shown; only TI's list prices were read.
- Lead times. None were read first-hand.
- Whether a reserved register 6 on the DRV8350RS reads back as 0 or as
  what was written. The datasheet does not say.
- Electrical differences between DRV8350RS and DRV8353RS beyond the pin
  and register tables, such as supply current. The Electrical
  Characteristics tables (p12 to 17) were not compared line by line.
- Brokers and the grey market. Not looked at, and not advised for a
  safety-relevant part.

## Suggested next steps (owner decides)

1. Check DigiKey and Mouser by hand for DRV8353RSRGZR, DRV8353RSRGZT and
   DRV8350RSRGZR.
2. If DRV8353RS stays short and DRV8350RS can be had: change VREF to open
   or GND, remove CVREF, drop register 6 from `drv8353_cfg.v` (and its
   test bench), and add the DRV8350RS rows to the pin and datasheet logs.
   This is a small change and the layout stays as it is.
3. Keep the RTA parts as a fallback only. They cost a new footprint and a
   re-layout of both driver areas.
