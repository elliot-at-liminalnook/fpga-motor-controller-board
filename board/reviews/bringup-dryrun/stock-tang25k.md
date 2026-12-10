# Parts check: the FPGA module and its socket (2026-12-10)

Read-only check. Nothing was run in the project, nothing was bought, and no
site was logged into. Several sellers' pages refused an automatic reader
(DigiKey, Mouser, Octopart, Hirose's own stock page, Newegg) or asked for a
"prove you are human" step (Walmart), which was not attempted. Where a number
below comes from a stock-aggregator site rather than the seller, it says so.

**What to take away:** the socket is easy to get. The module is the risk:
every reseller read today has dropped it, Sipeed's own shop could not be read,
and no other Sipeed module with the same socket was found.

## The parts, as the project names them

From `board/dual/BOM.md` and `board/dual/bom.py`:

| Line | Part | Per board | For 5 boards | For 100 boards |
|---|---|---:|---:|---:|
| The FPGA module | Sipeed Tang Primer 25K core board (Gowin GW5A-LV25MG121 on it) | 1 | 5 | 100 |
| The socket (J1, J2) | Hirose DF40C-60DS-0.4V(51) | 2 | 10 | 200 |

The module carries the mating plug, DF40C-60DP-0.4V(51) (Sipeed
specification v1.0, section 1.2, p4: `docs/datasheets/tang_primer_25k_spec_v1.0_en.pdf`).

## 1. The socket, DF40C-60DS-0.4V(51)

A **socket** here is the female half of a board-to-board connector; the
module's plug pushes into it.

**Lifecycle (from the maker):** Hirose's catalogue still lists it
(`docs/datasheets/hirose_df40.pdf`, p8, in the 1.5 mm table, offered in both
packagings). Hirose's product page refused the reader, so its current status
flag was **not read**. The earlier "not recommended for new designs" line in
`BOM.md` is still **unconfirmed**; nothing seen today repeats it.

**A loose end closed:** the datasheet log says what "(51)" means was not
read. It is the packaging: "(51): Embossed Packaging (5,000pcs per reel)",
and "(58)" is the same part on 1,000-piece reels (HRS p8).

**Stock seen today** (findchips.com, an aggregator, read 2026-12-10; not
checked on each seller's own page):

| Seller | Stock | Price range shown |
|---|---:|---|
| Newark | 4,950 | $0.7424 to $1.2607 |
| Newark (second listing) | 4,951 | $0.5708 to $1.0716 |
| Newark (third listing) | 0 | $0.7144 to $0.8825 |
| New Advantage Corporation | 10,000 | $1.41 to $1.55 |
| Avnet Americas | 0 | $0.80 to $0.9143 |
| Heilind Americas | 0 | $0.8889 to $0.9276 |

A web-search summary of ciiva.com (another aggregator, undated) gave about
7,867 at Mouser and 6,363 at DigiKey. Neither seller's page could be read.

**Price at 5 and at 100:** not read. The aggregator shows only a range per
seller, not the breaks. The range says roughly $0.57 to $1.26 a piece; the
BOM's $0.61 (LCSC, a search summary) sits inside it. For 200 pieces at the top
of Newark's range that is about $252; at the bottom about $114.

**Is an alternate needed?** No: Newark alone shows about 9,900, against 200
for a run of 100 boards. Two alternates exist all the same:

| Alternate | Stock seen | What changes on the board |
|---|---|---|
| **DF40C-60DS-0.4V(58)** | Bristol Electronics 775; Newark 0; TME 0 (findchips) | **Nothing.** Same part on a smaller reel (HRS p8). |
| **DF40C(2.0)-60DS-0.4V(51)**, 2.0 mm stacking height | TME 0; Heilind 0 (findchips) | The **stacking height** (the gap between the two boards once mated) goes from 1.5 to 2.0 mm, so the four module spacers in `layout.py` (`module_marks`, "1.5 mm spacers") must become 2.0 mm. The recommended pad pattern prints the same figures as the 1.5 mm part: 0.4 mm pitch, 0.2 mm pads, 3.78 mm over the pads' outer ends, 2.38 mm between their inner ends (HRS p9 against p8). The plastic body is a little wider: 2.94 ±0.2 mm against 2.88 ±0.2 mm, so the footprint's courtyard should be checked. Pinout: unchanged. The module's plug is the same part: Hirose's plug part number has no height field (HRS p6), so the height is set by the socket alone. That reading of the numbering is mine; no sentence in the catalogue says it outright. |

Taller sockets (DF40HC, 2.5 to 4.0 mm, HRS p10 and p11) print the same pad
figures, with the same caveats. Their stock was not looked up.

## 2. The module, Sipeed Tang Primer 25K

**Lifecycle (from the maker):** **not stated.** Sipeed's own page for the
module (wiki.sipeed.com, read today) has no discontinued or end-of-life note
and still links to Sipeed's AliExpress shop. The AliExpress listing sends an
automatic reader to a sign-in cookie page, so it was **not read**: no price,
no stock. Sipeed's Taobao shop (for China) was not tried.

**What resellers say (read today):**

| Seller | Status | Last price shown | What it was |
|---|---|---|---|
| DigiKey (SparkFun's kit, 24511) | "Part Status: Obsolete", "no longer manufactured" | none | module with the Dock base board |
| SparkFun | "retired from our catalog", out of stock | $36.95 | module with Dock |
| Core Electronics (Australia) | retired; "Replaced by: FPGA" (a category, not a part) | none | module with Dock |
| Little Bird (Australia) | "We no longer stock" it | none | module with Dock |
| Mindkits (New Zealand) | out of stock, "notify me" | NZ$123.78 inc GST | module with Dock |
| Walmart (marketplace) | not read: human check | $25.53 in the BOM, from a search summary | module alone |
| Newegg (marketplace) | not read: page refused | search summary: $82.99 to $152.98 | various bundles |

Note: DigiKey's "obsolete" is for SparkFun's kit, not for Sipeed's module.
It is a reseller's flag, not the maker's.

**Stock seen today:** **none** at any seller whose page could be read.
**Price at 5 and 100:** not found. The BOM's $25.53 remains a single
marketplace listing from a search summary; launch price was $19 (2024,
cnx-software.com, hackster.io).

**The chip on it**, for context: Gowin's GW5A datasheet DS1103-1.1.1E (dated
2026-12-07, `docs/datasheets/gowin_ds1103e.pdf`) still lists the MG121N
package for the GW5A-25 (Table 1-2, printed p3 of 87) and in its part naming
(Figure 4-2, p82 of 87). So the chip is still in Gowin's current datasheet.
Gowin's lifecycle page was not found. A search summary of LCSC (undated, the
page itself showed no stock or price) gave about 490 of
GW5A-LV25MG121NC1/I0 at about $44.55 each for 30 or more: more than the
whole module cost at launch.

### Alternates for the module

**Same socket, from Sipeed:** **none found.** The Tang Mega 60K's module is
35 × 45 mm and joins its base board through a board-to-board connector whose
type and pin count Sipeed's page does not give. No other Sipeed module was
found with two 60-pin DF40 plugs. Not every Sipeed product page was read.

**Other options, none decided:**

1. **Buy enough modules now** from Sipeed's AliExpress shop, if it still sells
   them. Someone has to look at the page by hand. This changes nothing on the
   board.
2. **Put the FPGA chip on the board itself** ("chip-down"). The chip is a
   6 × 6 mm ball-grid package with 0.5 mm ball pitch (DS1103 Table 1-2, p3).
   What would change: the two sockets and their footprint go; the board takes
   on everything the module now carries (its supplies, its 64 Mbit flash, its
   clock; module specification section 1, p3; module schematic
   `docs/datasheets/sipeed_tang_primer_25k/som_52300_schematic.pdf`); the
   pin map moves from Sipeed's J1/J2 pins to the chip's balls (Gowin UG985,
   `gowin_ug985e.pdf`), so the FPGA pin constraints change too; and 0.5 mm
   ball pitch usually needs finer board rules than the rest of this board.
   None of this was checked against the board's rules. The chip alone was
   summarised at about $44.55.
3. **A module from another maker with the same chip:** one search found none.

## What this check does not cover

- Seller pages that refused the reader (DigiKey, Mouser, Octopart, Hirose's
  stock and product pages, Newegg, Walmart, AliExpress). Their numbers here
  are from aggregators or search summaries, or are missing.
- Price breaks at 5 and 100 for either part: not found today.
- Sipeed's own word on the module's future. Only resellers were read.
- Whether the 2.0 mm socket's body fits the footprint's courtyard as drawn.
- Lead times, shipping, duty, minimum order quantities.

## Sources

- findchips.com/search/DF40C-60DS-0.4V(51), .../DF40C(2.0)-60DS-0.4V(51), .../DF40C-60DS-0.4V(58)
- ciiva.com/part/df40c-60ds-0-4v51-332701 (search summary only; page refused)
- wiki.sipeed.com/hardware/en/tang/tang-primer-25k/primer-25k.html; .../tang-mega-60k/mega-60k.html; wiki.sipeed.com/en/store.html
- digikey.co.uk/en/products/detail/sparkfun-electronics/24511/22257498
- sparkfun.com/sipeed-tang-primer-25k.html
- core-electronics.com.au/sipeed-tang-primer-25k.html
- littlebirdelectronics.com.au/products/sipeed-tang-primer-25k
- mindkits.co.nz/Sipeed-Tang-Primer-25K.aspx
- lcsc.com/product-detail/C597938.html and C45617374.html (no stock or price shown to the reader)
- Datasheets in `docs/datasheets/`: hirose_df40.pdf (p6, p8, p9, p10, p11), tang_primer_25k_spec_v1.0_en.pdf (p3, p4), gowin_ds1103e.pdf (p3, p82 of 87)
