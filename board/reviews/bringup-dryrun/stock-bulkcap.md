# Bulk capacitors: can we buy them? (checked 2026-12-10)

**What to take away.** The part on the board, Panasonic EEHZS1K101UP
(80 V, 100 µF), is a real catalogue part, but no seller lists it today.
TDK makes an 80 V part, the B40910A0117M000 (110 µF), that sits on the
same pads. DigiKey UK showed 1,450 of them in stock today. It carries
more ripple current at 100 kHz, but it tolerates less over-voltage
(92 V against 100 V), and its ripple rating at our 40 kHz has not been
read. Changing part is the owner's decision; nothing in the project was
changed.

Terms used once:
- **Ripple current**: the alternating current the bridge pulls in and
  out of the capacitors on every PWM cycle. It heats them; each part has
  a rated limit in A rms (the steady heating value).
- **Lifecycle**: the maker's status for the part. "Active" means it is
  made and can be ordered. "NRND" means "not recommended for new
  designs". "Obsolete" means it is no longer made.
- **Cut tape / reel**: small quantities are cut from a reel, at a higher
  price. Whole reels (250 to 400 parts here) are cheaper each.
- **Lead time**: how long the maker takes to make more once stock runs
  out.

What the board needs (from the project, not re-derived here): 12 cans
(6 for each channel, `board/dual/circuit.py` line 147, `BULK_CAPS`). A
rating of at least 72.4 V (`board/dual/BOM.md`, "Hard to get"). About
2.47 A rms in each can with both motors at 30 A
(`sim/09_bus_capacitors/DUAL.md` line 59). Most of that ripple is at
40 kHz (same file, line 76).

## 1. The part drawn: Panasonic EEHZS1K101UP

| Question | Answer, 2026-12-10 | Source |
|---|---|---|
| Ratings | 80 V, 100 µF, 10.0 × 16.5 mm (size code G16). Ripple 3,500 mA rms at 100 kHz and 125 °C (2,400 mA at 135 °C). ESR 15 mΩ. The row is marked "NEW" | `docs/datasheets/panasonic_zsu.pdf` p2 (characteristics list); catalogue `panasonic_hybrid_catalog_2026.5.pdf` PDF p44 |
| Ripple at our frequency | × 0.85 from 20 to 50 kHz, which gives 2.98 A | `panasonic_zsu.pdf` p2; catalogue PDF p44 |
| Surge voltage | 1.25 × rated voltage = 100 V, from 15 to 35 °C only | `panasonic_zsu.pdf` p1 |
| Lifecycle (maker) | **The global product page exists**: industrial.panasonic.com/ww/products/pt/hybrid-aluminum/models/EEHZS1K101UP. It gives the same ratings, packs of 250, and no status label, and it does not say NRND or discontinued. Panasonic's global line-up page gives ZSU as 25 to 80 V. **Panasonic North America's and Europe's series pages still give ZSU as 25 to 63 V**, and they list no 80 V part. Read this as a new part that has not yet reached regional sales. That reading is inferred; no page says it | Panasonic pages fetched today |
| DigiKey (US and UK) | **No results** for EEH-ZS1K101UP, EEHZS1K101, EEHZS1K101UP or EEH-ZS1K101UV. DigiKey offers "3 substitute parts", but the page did not show them | digikey.com, digikey.co.uk searches, today |
| Findchips (shows many sellers at once) | "No results were found for EEHZS1K101UP" | findchips.com, today |
| Mouser, Farnell, Newark | Did not answer (timed out) | — |
| Octopart, TME, RS | Refused automated reading (403) | — |
| LCSC | The page loads its results by script; nothing could be read | — |
| Panasonic's own stock-search tool | Loads its results by script; nothing could be read | na.industrial.panasonic.com/stock-search |
| Price at 5 / at 100 | **None found.** `bom.py` still carries a $3.00 placeholder | — |

**The datasheet.** It is not missing. Panasonic's link on the product
page is
`https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/ast-ind-156941.pdf`.
I fetched it today and its SHA-256 (43a8f1bd88e62eac…) matches
`docs/datasheets/panasonic_zsu.pdf` byte for byte. So nothing was
downloaded into the project and the log was not edited. The datasheet
log says "where they were fetched from was not recorded"
(`board/datasheet-log.md`, "The bulk capacitors: Panasonic's two
files"). That URL can now be added there. `board/channel/footprints.py`
line 246 already names ast-ind-156941.

**The same-footprint Panasonic sister is no help.** EEHZS1K820P
(ZS series, 80 V, 82 µF, G16, 3,500 mA, 15 mΩ; catalogue PDF p42) is
also marked "NEW". DigiKey and Findchips have no results for it either.

## 2. Alternates

### A. TDK B40910A0117M000: the one to look at first

| | EEHZS1K101UP (drawn) | **TDK B40910A0117M000** | Source for TDK |
|---|---|---|---|
| Voltage | 80 V | 80 V | B40910 p9, "VR = 80 V DC" |
| Capacitance | 100 µF | **110 µF** | p9 |
| Size | 10 × 16.5 | 10 × 16.5 (standard design) | p9, p4 |
| ESR at 100 kHz, 20 °C | 15 mΩ | 16 mΩ | p9 |
| Ripple at 100 kHz, 125 °C | 3.5 A | **4.1 A** | p9 |
| Ripple at 40 kHz | 2.98 A (× 0.85) | **NOT READ.** The B40910 sheet has no frequency table. It refers to TDK's separate "General technical information" chapter, which was not read | p11, p13 |
| Surge voltage | 1.25 × VR = 100 V (15 to 35 °C) | **1.15 × VR = 92 V** | p3 |
| Life | 4,000 h at 125 °C | over 4,000 h at 125 °C at rated ripple | p3 |
| Operating range | −55 to 135 °C | −55 to +150 °C | p3 |
| Vibration | UV variant (vibration-proof) | standard 5 g; the "M100" version 30 g | p3 |
| Land pattern | 2.0 × 4.1 mm pads, 4.6 mm apart (catalogue printed p17) | **the same: 2.0, 4.1, 4.6**, base 10.3 ± 0.2 | p4 drawing "Layout recommendation", rendered and read |
| Reel | 250 | 250 (10 × 16.5) | p10 |

TDK datasheet: "Hybrid Polymer Aluminum Electrolytic Capacitors, high
ripple current – up to 150 °C, B40910", dated June 2026 (6/26), 18
pages, SHA-256 2ee03e3a4265686a…. TDK's own server refused the download
(403), so this copy is Farnell's (farnell.com/datasheets/4809955.pdf).
It is kept in
`/tmp/claude-1000/s/375823816851/scratchpad/bulkcap/4809955.pdf`, **not
in `docs/datasheets/`**, because this task was read-only beyond the
Panasonic sheet. If the owner takes this part, copy it in and log it.

**Stock and price, DigiKey UK, read today** (cut tape, GBP, excluding
VAT; status "Active"; maker's lead time 28 weeks):

| Part | In stock | at 1 to 9 (so at 5) | at 100 | Note |
|---|---:|---:|---:|---|
| **B40910A0117M000** (110 µF, 10 × 16.5) | **1,450** | £2.52 | £1.2345 | 12 per board is £14.81 at 100 |
| B40910A0137M000 (130 µF, 10 × 16.5, same ratings) | 0 | £2.68 | £1.3199 | 250 expected 19-Mar-2027 |
| B40910A0107M000 (100 µF, 10 × 12.5, 22 mΩ, 3.2 A) | 0 | £2.19 | £1.0538 | 400 expected 19-Mar-2027 |
| B40910A0826M000 (82 µF, 10 × 12.5) | 0 | £2.04 | £0.9735 | 400 expected 19-Mar-2027 |
| B40910A0117M100 (vibration version) | 0 | — | — | reel of 1,500 only, £0.98327 |

The search showed the 1,450 only for B40910A0117M000, and the US DigiKey
site refused reading after a few pages. element14 China does not list
the 80 V B40910 parts. Mouser did not answer. **One seller with stock is
thin.** 1,450 is enough for 120 boards at 12 each, but nothing else was
seen.

**What would change on the board if the owner takes it**
1. **Footprint: nothing.** The pads, gap and base plate match the
   footprint `channel:Panasonic_G16_CP_Elec_10x16.5` (TDK p4 against
   Panasonic catalogue printed p17). Its name would then be misleading
   and it should be renamed. The polarity: TDK marks the minus pole on
   the case (p2). Check the silkscreen against that before ordering.
2. **Pinout:** two terminals, + and −. Same as now.
3. **Surge: worse.** 92 V against Panasonic's 100 V. `circuit.py`
   (around line 1168) already says the SMBJ58A surge diode holds
   93.6 V at 6.4 A, "over the bulk capacitors' 80 V". With TDK even
   the surge rating does not cover it. Lessons 04 and 12, which lean on
   the 1.25 × figure, would need redoing.
4. **Ripple:** better at 100 kHz (4.1 against 3.5 A). If TDK's factor
   at 40 kHz were also 0.85 (**an assumption, not read**), each can
   would allow 3.49 A. The 35 A "held in both motors" limit
   (`decisions.md` 41 k) would then rise to about 42 A. Until TDK's
   frequency table is read, lesson 09 cannot use this.
5. **Capacitance: 12 × 110 = 1.32 mF** against 1.2 mF. `circuit.py`'s
   hot-plug sum (`bus_F`, line 1204) and lesson 09/12's figures change
   a little. TDK's limit on plug-in rush current was not read. Panasonic
   gives 100 A (catalogue printed p4).
6. **BOM:** the price changes from a $3 guess to a read figure
   (`bom.py` line 363, and the `ORDER_SOURCE` line 390).

### B. Panasonic EEHZC1K470P (ZC, 80 V, 47 µF, 10 × 10.2): has stock, too weak

- Ratings: 1,360 mA at 100 kHz, 125 °C. ESR 36 mΩ, size code G.
  Catalogue PDF p25 (80 V row). Factor 0.85 at 40 to 50 kHz (PDF p26),
  so 1.16 A per can.
- Land pattern for G is the same 4.6 / 4.1 / 2.0 as G16 (catalogue
  printed p17, PDF p19). It fits the same pads, and it is 6 mm lower.
- Stock: element14 China showed 4,031, with 9,000 more incoming, today.
  CNY 14.870 at 1+ (so at 5) and CNY 7.520 at 100+, excluding tax. The
  maker's lead time is given as 61 weeks. A search summary (not read
  today) gave LCSC C178648 with 130 to 3,262; treat that as unverified.
- Lifecycle: listed in Panasonic's current EU and global line-up ("ZC
  ... 25 to 80 V"). No NRND label was seen.
- **Why it does not do:** with the same 12 cans the board allows only
  about 14 A held in both motors (30 × 1.16 / 2.47). Keeping 30 A needs
  about 26 cans. Capacitance falls to 0.56 mF with 12. A fallback only.

### C. Not looked at, or ruled out
- Panasonic 63 V parts (EEHZS1J…): ruled out. 63 V is under 72.4 V.
- TDK's B40930/B40940/B40950 80 V types appear in TDK's portfolio
  brochure (Oct 2025, p9: B40950 80 V 130 µF 10 × 16 at 2.5 A). The
  brochure says "for comparison only", and the ratings are lower than
  B40910. Not pursued.
- Chemi-Con, Nichicon, Rubycon, Sun Electronic, Elna hybrid parts: not
  read. No datasheet was opened, so nothing is claimed for them.
- Through-hole hybrids (TDK axial B40650 80 V 250 µF 14 × 25 mm,
  brochure p11): a different footprint and a different mechanical
  design. Not pursued.

## What this check does not cover

- Stock was read only where a page could be read without logging in:
  DigiKey (US, then UK), Findchips, element14 China, Panasonic's and
  TDK's pages. Mouser, Farnell, Newark, Octopart, TME, RS and LCSC could
  not be read today. "No seller found" means "none of these".
- Prices are cut tape, before tax and shipping, in the seller's own
  currency. None was converted.
- No TDK ripple-frequency factor, rush-current limit or temperature
  derating was read. The TDK alternate is **not checked** for lesson 09
  or 12 until those are read.
- Nothing was run or changed in the project.

## Sources read today
- Panasonic global product page EEHZS1K101UP; line-up page
  industrial.panasonic.com/ww/products/pt/hybrid-aluminum/lineup
- Panasonic NA ZS(U) series page (series/142647); Panasonic EU hybrid
  page (industry.panasonic.eu/products/components/capacitors/hybrid-capacitors)
- DigiKey US/UK searches named above; findchips.com/search/EEHZS1K101UP,
  /EEHZS1K820P, /B40910A0137M000
- element14 China: EEHZC1K470P (dp/2806015); search B40910A0117M000
- TDK B40910 datasheet 6/26 (Farnell copy 4809955.pdf); TDK brochure
  "TDK Hybrid Polymer Capacitors" Oct 2025 (tdk-electronics.tdk.com)
