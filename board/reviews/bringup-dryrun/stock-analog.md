# Stock and lifecycle check: the two-channel board's analog, supply and interface chips

Read on 2026-12-10, between about 20:00 and 21:00 UTC (LCSC's own clock said
Fri 11 Dec 04:40 GMT+8). Read-only: no sign-in, no cart, no cookie banner
answered, nothing in the project changed or run.

## What to take away

1. **All seven chips are "Active" at TI**, the maker. Nothing is NRND or
   obsolete. (Explained below.)
2. **Two are short at the easy sellers: the ADC (ADS7038IRTER) and the
   48 V-to-12 V converter (LM5164DDAR).** LCSC has 10 ADCs and no LM5164
   of its own. Both are available in thousands from sellers listed on
   LCSC's own pages, with 1 to 3 weeks of extra wait.
3. **The ADC's price has nearly doubled at LCSC since the BOM was priced.**
   `out/bom.csv` has $6.0387 each (read 2026-11-29). Today LCSC's own price
   is $11.5276 for one. For one board that is $46.11 for the four ADCs
   instead of $24.15: **$21.96 more** than `BOM.md` says.
4. **The other five are well stocked** (thousands at LCSC, more at other
   sellers). No alternate is needed for them.
5. **There is a drop-in ADC with the same pins:** ADS7038HIRTER, in the
   same TI datasheet, same package, same pin table. A cheaper near-drop-in,
   TLA2518IRTER, has the same pins but is rated only to 85 °C.

## Terms used here

- **Lifecycle status** is the maker's own label for whether a part is still
  made. TI uses **Active** (made and sold), **NRND** ("not recommended for
  new designs": still made, but expect it to end), and **Obsolete** (no
  longer made).
- **Authorized distributor**: a seller the maker supplies directly (DigiKey,
  Mouser, Farnell/Newark, Arrow, TME, LCSC for TI). The parts are known to
  be genuine.
- **Independent seller, or broker**: buys and resells. Stock may be real
  and cheaper, but the parts can be old, mishandled or fake. Several
  listings below name a maker other than TI ("HJKE", "Honest Han") for a TI
  part number. Those should not be bought.
- **LCSC "Other Suppliers"**: offers from third-party sellers shown on
  LCSC's own part page. LCSC ships them, after a stated wait ("lead time")
  for the part to reach LCSC.
- **Reel suffix and G4.** The letters after the part name set packaging and
  finish. `R` is a large reel, `T` a small one. TI's `G4` parts have a
  nickel-palladium-gold lead finish instead of tin; same chip and package
  (each datasheet's Packaging Information table, cited below).

## Where the numbers come from, and what could not be read

| Source | Read? | How |
|---|---|---|
| LCSC, own stock and "Other Suppliers" | Yes | Each part's page, in a browser |
| TI part pages | Status yes; stock and price **no** | TI shows inventory only after sign-in. Every TI page read said "Out of stock" with an empty price table, so those figures are not used. |
| TI datasheets in `docs/datasheets/` | Yes | Packaging Information tables (status, package, finish) |
| Findchips (Supplyframe's search across sellers) | Yes | Gives TME, Mouser, Newark, Arrow, Verical, Maritex rows, and brokers. "Sponsored" rows were ignored. |
| DigiKey, Mouser, Farnell/Newark, Arrow, Octopart, TrustedParts | **No** | Each served a bot check or "access denied". Not bypassed. |
| TME's own page | Once (ADS7038), then a bot check | |

So **DigiKey's stock is not in this report**, and Mouser's appears only
where Findchips showed it. Findchips does not date its rows; they are what
it showed today.

## Quantities the board needs

From `board/dual/out/bom.csv` (made by `bom.py` from `circuit.py`; not
re-run).

| Part (as ordered) | Job on the board | Per board | For 100 boards |
|---|---|---:|---:|
| ADS7038IRTER | 8-input ADC, 12-bit | 4 | 400 |
| INA240A1PWR | current-sense amplifier | 6 | 600 |
| LM5164DDAR | bus (up to 60 V) to 12 V buck converter | 1 | 100 |
| TPS62933DRLR | buck converter | 1 | 100 |
| TLV62569PDDCR | buck converter, 5 V in | 1 | 100 |
| TCAN1044AVDRQ1 | CAN transceiver | 1 | 100 |
| AM26LV32EIPWR | four-channel differential receiver (encoders) | 2 | 200 |

"Price at 5" and "price at 100" below are the unit price when buying 5 or
100 pieces.

## Part by part

### 1. ADS7038IRTER (the ADCs): SHORT at authorized sellers

- **Lifecycle: Active.** TI part page; also `ads7038.pdf` p78, Packaging
  Information (dated 6-Jun-2026): ADS7038IRTER "Active, Production", WQFN
  (RTE) 16, 3000 reel, tin finish.
- **LCSC own stock: 10.** $11.5276 at 1+ (so at 5), $10.417 at 10+,
  $9.2138 at 100+, but only 10 to sell. LCSC C2871580.
- **LCSC Other Suppliers:** 11,800 at $8.0009 (1+), $6.4082 (100+), $4.9466
  (250+), $4.1192 (1,000+), 14 to 17 business days; 11,800 at $6.1627
  (1,000+ only), 9 to 11 days; 30,000 at $4.8682 (3,000+), 121 to 123 days.
- **TME** (authorized): 0, special order in multiples of 250.
- **Findchips:** no authorized seller listed with stock. Brokers: Unikey
  1,034 ($9.1310 at 1, $6.7320 at 10, $6.1236 at 25); Chipstock 8,569
  (quote only); Win Source 5,630 (its listed prices, $39 to $46, look wrong);
  Shengyu 12,498 under maker "Honest Han" (do not buy). A Vyrian row is for
  "XADS7038IRTER", a different code (TI's X prefix is not the production
  part; not checked further).
- **Since the BOM was priced:** LCSC had 0 on 2026-11-29 at $6.0387. The
  shelf price is now $11.5276. For 100 boards, 400 pieces from the 11,800
  offer at its 250+ price is $4.9466 each, $19.79 a board, below the
  BOM's $23.13. For one to ten boards it is dearer than the BOM says.

**Alternates (no change to the board unless stated):**

| Alternate | Stock seen | What changes | Evidence |
|---|---|---|---|
| **ADS7038HIRTER** | LCSC Other Suppliers 11,385 at $6.2621 (1,000+ only, 9 to 11 days) | Nothing on the board: same datasheet, same RTE package and pin table. It converts faster: up to 1500 kSPS instead of 1000 (p6, fCYCLE). The FPGA's timing should be checked against the H rows of p6. Reel is 5000, not 3000. | `ads7038.pdf` p1 (title "ADS7038, ADS7038H"), p2 Device Comparison, p3 pin table (one table for both), p6, p78 (Active) |
| ADS7038QRTERQ1 (the car-grade -Q1) | LCSC own 1,390 at $6.0306 (as shown in LCSC's alternatives list; ladder not read); Other Suppliers 3,500 at $4.4725 (100+) | Probably nothing, but **not verified**: its own datasheet has not been read. Comparison table lists it with the same description and CRC. | `ads7038.pdf` p2 only. Pinout unverified. |
| TLA2518IRTER | LCSC 2,869 at $3.8072 (figure from LCSC's alternatives list; ladder not read) | Same 16 pins (AIN0..7 on 15, 16, 1 to 6; AVDD 7, DECAP 8, GND 9, DVDD 10, CS 11, SDO 12, SCLK 13, SDI 14, pad to GND), same package. **But rated only to 85 °C ambient**, against the ADS7038's 125 °C. It has no data CRC and lists no analog watchdog. This design's FPGA uses neither (searched `fpga/` and `firmware-notes.md`). Register map not compared. | TLA2518 datasheet SBAS980B (June 2019, revised June 2020) p1 (features, 85 °C), p3 (pins), p4 (TA −40 to 85 °C), read online, **not saved in `docs/datasheets/` and not logged** (this task was read-only). ADS7038: `ads7038.pdf` p3 (pins), p4 (TA −40 to 125 °C). |

Recommendation for the owner to decide: ADS7038HIRTER is the only
alternate checked against its datasheet as a drop-in. The 85 °C limit
rules TLA2518 out unless the board's inside air is shown to stay under it.

### 2. INA240A1PWR (current amplifiers): fine

- **Lifecycle: Active.** TI part page; `ina240.pdf` p27 (addendum
  5-Dec-2026): "Active, Production", TSSOP (PW) 8, 2000 reel.
- **LCSC own: 10,751.** $3.1796 at 1+ (at 5), $2.7336 at 10+, $2.1985 at
  100+, $2.0746 at 500+ (600 pieces for 100 boards). LCSC C93965.
- **Mouser** (via Findchips): 0; $5.11 at 1, $3.85 at 10, $3.54 at 25.
- **TME:** 0; $2.14 at 100.
- **Brokers:** MacroQuest 9,800 ($1.20 at 1), Chipstock 22,230, ComSIT 2,408
  (Germany), Chip 1 Exchange 1,400.
- Was 6,408 at LCSC on 2026-11-29. No alternate needed.

### 3. LM5164DDAR (bus-to-12 V buck): SHORT at LCSC's own shelf

- **Lifecycle: Active.** TI part page; `lm5164.pdf` p34 (addendum
  11-Aug-2025): "Active, Production", SO PowerPAD (DDA) 8, 2500 reel.
- **LCSC own: 0** ("Out of Stock"). Reference price $7.536 at 1+, $5.787 at
  100+. LCSC C477928.
- **LCSC Other Suppliers:** 20,000 at $3.4617 (1+, so at 5), $3.3232 (20+;
  the tiers from 20 to 500 were hidden behind "More"), 11 to 13 business
  days; 15,000 at $3.9116 (1+), 7 to 9 days; 7,566 at $3.4212 (10+), 3 to 5
  days; 5,620 at $2.4894 (8+) to $2.3392 (400+), 31 to 33 days. Several
  more listed.
- **TME** (authorized): 0; $3.20 at 10, $2.84 at 25, $2.41 at 250.
- **Brokers:** Chipstock 63,500, MacroQuest 10,850 ($1.66 at 100), Ameya
  5,588, Vyrian 4,656, Bristol 2,500, Unikey 1,626 ($4.9690 at 1, $4.2329 at
  10), Win Source 500.
- Mouser and DigiKey were not readable and did not appear on Findchips.

**Alternates:**

| Alternate | Stock seen | What changes | Evidence |
|---|---|---|---|
| **LM5164DDARG4** | Not read | Nothing: same table row family, same DDA package and 2500 reel; nickel-palladium-gold finish only. | `lm5164.pdf` p34 |
| LM5164QDDARQ1 (LM5164-Q1, car grade) | LCSC own 0 ($15.6867 at 1, $12.8959 at 100); Other Suppliers 2,500 at $11.0144 (1+) and others up to $20 | LCSC lists it as SO-8. Pinout **not verified**: the -Q1 datasheet has not been read. Three to four times the price. | `lm5164.pdf` p35 names it as the automotive version, nothing more |
| LM5012 | Not read | TI's LM5164 page calls it "pin-for-pin" but **non-synchronous**: it needs a diode from the switch node to ground, which the board does not have. A board change; datasheet not read. | TI product page only |

Recommendation: buy LM5164DDAR itself from one of LCSC's Other Suppliers;
LM5164DDARG4 is the no-change fallback if a seller has it.

### 4. TPS62933DRLR: fine

- **Lifecycle: Active.** TI part page; `tps62933.pdf` p44 (addendum
  31-Oct-2025): "Active, Production", SOT-5X3 (DRL) 8, 4000 reel.
- **LCSC own: 19,062.** $0.4731 at 1+ (at 5), $0.361 at 10+, $0.2572 at
  100+. LCSC C3200405. Other Suppliers 60,000 ($0.2121 at 100+), 33,962,
  235,183.
- **Arrow and Verical** (authorized, via Findchips): 1,621 each; $0.7416 and
  $0.7411 at 250.
- **Brokers:** Unikey 35,750 ($0.4263 at 1), Chipstock 85,050.
- Was 33,615 at LCSC on 2026-11-29. No alternate needed.

### 5. TLV62569PDDCR: fine

- **Lifecycle: Active.** TI part page; `tlv62569.pdf` p16 (addendum
  15-Jul-2026): "Active, Production", SOT-23 (DDC) 6, 3000 reel.
- **LCSC own: 4,590.** Sold in fives: $0.1821 at 5+, $0.1438 at 50+ (so at
  100), $0.1274 at 150+. LCSC C398365. Other Suppliers 60,000, 231,022,
  11,519.
- **TME:** 0.
- **Brokers:** Win Source 119,280, Chipstock 932,590, Unikey 11,999 ($0.1706
  at 5), Chip 1 Exchange 5,241. A Unikey row of 7,000 names maker "HJKE":
  do not buy.
- Was 9,005 at LCSC on 2026-11-29. No alternate needed.

### 6. TCAN1044AVDRQ1 (the CAN transceiver): fine, thinner

- **Lifecycle: Active.** TI's TCAN1044A-Q1 page says "ACTIVE"; the "V"
  orderable code was not shown there (its part-details page gave 404).
  `tcan1044a-q1.pdf` p28 (addendum 8-Nov-2025): TCAN1044AVDRQ1 "Active,
  Production", SOIC (D) 8, 2500 reel.
- **LCSC own: 1,409.** $1.0225 at 1+ (at 5), $0.8273 at 10+, $0.6337 at
  100+. LCSC C3234993. Other Suppliers 5,000 (2,500+ only), 7,500 (2,500+),
  50, and 25,000 at 121 to 123 days.
- **Maritex** (authorized): 4.
- **Brokers:** Win Source 390,000, Chipstock 23,500, Ameya 3,000. A Unikey
  row of 65,350 names maker "HJKE": do not buy.
- Was 2,838 at LCSC on 2026-11-29: halved, but still 14 times what 100
  boards need.
- **Named alternate, not checked:** TI's TCAN1044A-Q1 page offers TCAN844-Q1
  as a "drop-in replacement". Its datasheet has not been read, so pins and
  the 3.3 V logic supply (the "V" feature) are unverified. The same
  datasheet's DDF and DRB packages would change the footprint.

### 7. AM26LV32EIPWR (the encoder receivers): fine

- **Lifecycle: Active.** TI part page; `am26lv32e.pdf` p14 (addendum
  9-Nov-2025): "Active, Production", TSSOP (PW) 16, 2000 reel.
- **LCSC own: 12,073.** $0.5863 at 1+ (at 5), $0.4873 at 10+, $0.3601 at
  100+. LCSC C404024. Other Suppliers 10,000, 39,002, 241.
- **TME** (authorized): 1,754; $1.62 at 5, $1.46 at 10, $1.38 at 25.
- **Newark** (authorized): 0; $2.31 at 1, $1.40 at 100.
- **Arrow and Verical:** 4 each.
- Was 1,142 at LCSC on 2026-11-29. No alternate needed.

## Summary table

| Part | TI status | LCSC own stock | Price at 5 | Price at 100 | Enough for 100 boards from one authorized shelf? |
|---|---|---:|---:|---:|---|
| ADS7038IRTER | Active | 10 | $11.5276 (LCSC) | $9.2138 (LCSC, only 10); $6.4082 (LCSC Other Suppliers) | **No** (needs 400) |
| INA240A1PWR | Active | 10,751 | $3.1796 | $2.1985 | Yes |
| LM5164DDAR | Active | 0 | $3.4617 (Other Suppliers) | $3.3232 at 20+ (Other Suppliers) | **No** at LCSC's shelf; yes through Other Suppliers |
| TPS62933DRLR | Active | 19,062 | $0.4731 | $0.2572 | Yes |
| TLV62569PDDCR | Active | 4,590 | $0.1821 | $0.1438 | Yes |
| TCAN1044AVDRQ1 | Active | 1,409 | $1.0225 | $0.6337 | Yes |
| AM26LV32EIPWR | Active | 12,073 | $0.5863 | $0.3601 | Yes |

## What this check does not cover

- DigiKey, Farnell/Newark and Arrow's own pages, and TI's own store stock
  and prices: none could be read. Mouser only through Findchips.
- Whether any "Other Suppliers" or broker stock is genuine, or still there
  tomorrow. Stock moves daily.
- Shipping, duty, minimum-order fees, and LCSC's extra wait for Other
  Suppliers stock.
- The TLA2518, ADS7038-Q1, LM5164-Q1, LM5012 and TCAN844-Q1 as full
  replacements: only what is cited above was read. The TLA2518 datasheet was
  read online and is not yet in `docs/datasheets/` or
  `board/datasheet-log.md`.
- Whether the FPGA's ADC timing suits the ADS7038H's faster conversion.
- `out/bom.csv` and `BOM.md` are **not updated**: this task was read-only.
  The ADS7038 price change (+$21.96 for one board) is not in the totals.
