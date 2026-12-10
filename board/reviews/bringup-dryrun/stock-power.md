# Parts availability: power parts and connectors (2026-12-10)

Read-only check. Nothing was bought, nothing was logged into, and no project file was changed.
The part numbers come from `board/dual/out/bom.csv` and `board/dual/bom.py` (ORDER, MANUAL).

## What to take away

1. **The SMBJ58A line in the BOM is priced from the wrong part.** `bom.py` sends it to LCSC C5364240
   (`docs/research/price-estimate/lcsc-prices.json`, read 2026-11-29, stock "?", no maker named).
   Today LCSC's own record for C5364240 is a **78L12 regulator by Guangdong Hottech**, not a TVS
   diode. The $0.0271 figure should not be trusted. The board's datasheet is Vishay's, so the
   natural order code is **Vishay SMBJ58A-E3/52**: 9,936 in stock at DigiKey.
2. **The fuse is the tightest part.** Bel Fuse 0ACH-K100-TE: 988 at DigiKey and 0 everywhere else
   that was read. Eaton's 1245HC100-RTR (11,806 at DigiKey) has the same body size and the same
   ratings *as DigiKey lists them*, but Eaton's datasheet could not be read, so its pads are not
   checked.
3. **The shunt is single-source with stock at one seller.** Bourns CSS2H-2512R-L500F: 1,319 at
   DigiKey, 0 at LCSC. That is enough for 100 boards (600 parts). No alternate here has been checked
   against a datasheet.
4. **The MOSFETs are fine.** Infineon lists IPB027N10N5 as "Active and preferred". There are about
   18,000 in stock across three sellers. Infineon's page also names the order code
   IPB027N10N5ATMA1, which the BOM says it had not found in any maker's document.
5. **The DF40 socket is active, and the "not recommended" note is about a different part.** On
   Hirose's page that note belongs to the *plug* DF40C-60DP-0.4V(61), not to the (51) socket. LCSC
   has only 2 sockets, but Hirose's stock page shows 6,587 at DigiKey and 8,866 at Mouser.
6. **There are no power connectors to buy.** The battery and motor leads solder to pads (J1 to J6,
   J15, J16: "nothing to buy" in bom.csv; `board/features.md` row 4).

## How this was read, and how far to trust it

- **LCSC:** LCSC's own product-detail API (`wmsc.lcsc.com/ftps/wm/product/detail?productCode=...`),
  which gives the stock figure, the price ladder and `productCycle`. Read today, so these are
  first-hand figures, not search summaries.
- **DigiKey:** product pages fetched from DigiKey's Brazil site (digikey.com.br). Prices are in USD
  and the stock is DigiKey's single global figure. A summary model read each page; the numbers were
  not checked by eye.
- **Findchips:** used for Avnet, Newark, TME and others. It gives price *ranges*, not price breaks.
  Its pages failed (HTTP 500) for several parts.
- **Not read:** Mouser, Arrow and element14 (the pages timed out), and Octopart (403). The only
  Mouser figure here comes from Hirose's own stock page.
- **"Price at 5":** DigiKey's cut-tape price breaks are at 1 and 10, so 5 parts cost the 1-off
  price each. At LCSC it is the first step of the ladder that covers 5.
- **Lifecycle:** read from the maker's page where it loaded (Infineon, Bel, Hirose, Bourns, Vishay).
  Otherwise from DigiKey's "Product status".

## 1. MOSFETs: IPB027N10N5ATMA1 (Q1 to Q12, 12 per board, 1,200 per 100 boards)

| Seller | Stock | At 5 (each) | At 100 (each) | Note |
|---|---:|---:|---:|---|
| LCSC C3289234 | 1,958 | $4.7705 | $3.2641 | productCycle "normal" |
| DigiKey | 2,372 | $6.30 | $3.0144 | Active; at most 2,000 per 30 days |
| Avnet Americas (findchips) | 14,000 | n/a | n/a | full reels only, $2.025 to $2.189 |
| Chip Stock (findchips) | 10,500 | n/a | n/a | broker; no price |

- **Lifecycle:** **Active and preferred.** Infineon's product page, infineon.com/part/IPB027N10N5,
  read in a browser on 2026-12-10. The page's HTML contains "IPB027N10N5ATMA1" (and
  "AIPB027N10N5ATMA1"). This is the first maker's source for the ATMA1 suffix. The BOM says it had
  found none (BOM.md, "Hard to get"). The ATMA1 code was seen in the page's HTML, not in visible text
  or a document, so it should be confirmed in an Infineon ordering document before it goes in
  ORDER_SOURCE.
- **Watch out:** LCSC and its partners also list "IPB027N10N5ATMA1-HXY" and "-JSM" (findchips: 7,
  85, and 360,000 at Unikey). Those are **copies made by other makers**, not Infineon parts. One of
  them is listed as 80 A, 60 V, 5.8 mΩ.
- **Alternate:** none is needed for stock. If one is ever needed, `docs/research/mosfet-alternatives.md`
  already ranks D2PAK parts (LWT1H02H5, MDE10N026RH, CRSS028N10N), each with a stated catch. It
  also says none of them "has been compared with our footprint yet". So no pinout or pad claim is
  made here.

## 2. Shunts: Bourns CSS2H-2512R-L500F (R1 to R3, R50 to R52, 6 per board, 600 per 100)

| Seller | Stock | At 5 | At 100 | Note |
|---|---:|---:|---:|---|
| DigiKey | 1,319 | $1.82 | $0.8384 | Active; maker's lead time 8 weeks |
| LCSC C2073667 | **0** | $0.8725 | $0.8213 | productCycle "normal" |
| LCSC C1848841 (the -L500F**E** code) | 0 | $1.5268 | $1.4454 | the same part on a 7" reel |
| findchips | no listing | | | |

- **Lifecycle:** Bourns's series page (bourns.com, CSS2H-2512) still lists the series and shows no
  end-of-life notice. The datasheet in the project is "REV. 01/26". DigiKey: Active.
- **The same part with a different code:** the datasheet's "How to Order" box (`bourns_css2h-2512.pdf`
  p1) says the packaging letter "E = Mini 7˝ reel" and blank = 13" reel. So CSS2H-2512R-L500FE is the
  same resistor with the same footprint, but LCSC has none of it either.
- **Alternate seen in stock: EVER OHMS SR251260F0M50MZ**, LCSC C5119469, 3,813 in stock, $0.6229 at 5,
  $0.3701 at 100. LCSC's listing says 2512, 0.5 mΩ, 6 W, ±1 %, ±115 ppm/°C. **Its datasheet was not
  read** (LCSC's PDF link returned no text). Its pad shape, terminal size and what temperature the
  6 W is rated at are all **unverified**. The board's shunt check depends on the last of these: the
  CSS2H's 6 W is at a 70 °C terminal and falls to 0 at 170 °C (CSS2H p3, used in BOM.md "Near
  misses"). The footprint `Shunt_Bourns_CSS2H-2512_Kelvin` is drawn for Bourns's pads. A change would
  need the Ever Ohms drawing compared with it.
- **Not a substitute: Vishay WSL2512.** It does come in 0.5 mΩ, but it is rated 1.0 W
  (`docs/datasheets/rescued-2026-12-10/wsl.pdf` p1, table: WSL2512, 1.0 W, 0.0005 to 0.5 Ω). The shunt
  dissipates 2.888 W at 76 A (BOM.md). LCSC also offers Vishay WSLF2512L5000FEB (C2090285), with 0 in
  stock. Its datasheet was not read.

## 3. Surge diode: SMBJ58A (D4, 1 per board)

| Maker and code | Seller | Stock | At 5 | At 100 | Note |
|---|---|---:|---:|---:|---|
| **Vishay SMBJ58A-E3/52** | DigiKey | 9,936 | $0.60 | $0.2342 | Active; lead time 16 weeks |
| Vishay SMBJ58A-E3/5B | DigiKey | 3,200 | reel only | reel only | full reel of 3,200 at $0.1246 |
| Littelfuse SMBJ58A | LCSC C157526 | 8,645 | $0.1531 | $0.1262 | productCycle "normal" |
| Littelfuse SMBJ58A | DigiKey | **0** | $0.50 | $0.1959 | 2,167 due 16 Mar 2027; lead time 35 weeks |
| XCH SMBJ58A | LCSC C5342937 | 2,880 | (sold in tens) | $0.0352 | small maker |
| (the BOM's) LCSC C5364240 | LCSC | 990 | | | **now a 78L12 regulator (Guangdong Hottech)** |

- **Lifecycle:** Vishay's product page (vishay.com/en/product/88392) lists the SMBJ5.0A to SMBJ188A
  series with no end-of-life notice. DigiKey: Active for every maker.
- **What the BOM should name:** Vishay SMBJ58A-E3/52. Vishay's ordering table (`vishay_smbj.pdf` p3)
  gives package code 52 as a 7" reel of 750, and 5B as a 13" reel of 3,200. Vishay's datasheet is
  the one `datasheet-log.md` cites for D4 (TVS p3).
- **What changes with another maker:** the footprint should not change. Every listing is DO-214AA
  (SMB), and the board uses `Diode_SMD:D_SMB`. Vishay's pad layout is on `vishay_smbj.pdf` p5. The
  figures from Vishay's table (`vishay_smbj.pdf` p2: VWM 58 V, VBR 64.4 to 71.2 V, 93.6 V clamp at
  6.4 A) **apply to Vishay's part only**. The Littelfuse and XCH datasheets were not read.
  DigiKey's summary gives Littelfuse's figure as 6.5 A.

## 4. Battery fuse: Bel Fuse 0ACH-K100-TE (F1, 1 per board)

| Seller | Stock | At 5 | At 100 | Note |
|---|---:|---:|---:|---|
| DigiKey | **988** | $11.13 | $6.5151 | Active; lead time 12 weeks; $4.957 a reel of 1,000 |
| LCSC C3165223 | 0 | $8.9493 | $8.9493 | marked pre-sale (`isPreSale` true) |
| Newark, Avnet, Sager, TME (findchips) | 0 each | | | |

- **Lifecycle:** **Active.** Bel Fuse's part page for 0ACH-K100-TE says so. The same page links
  "PCN Notice no. F260006" (a product change notice), whose contents were not read. **Read it before
  ordering:** it may change the part.
- **Alternate A: Eaton 1245HC100-RTR.** DigiKey has 11,806, $13.75 at 5 and $8.0444 at 100, Active.
  DigiKey lists it as 125 V AC / 72 V DC, 1 kA DC, body 12.30 × 4.50 × 4.50 mm, "Square End Block".
  The 0ACH is 72 V DC with 1000 A DC breaking (`belfuse_0ach.pdf` p1) and a 4.5 × 4.5 × 12.3 mm body
  (p1). So the two look like twins, but **Eaton's datasheet could not be read** (HTTP 403 from
  eaton.com, a timeout from Farnell's copy). Its pad drawing, cold resistance and I²t are
  unverified. If its pads match Bel's 13.8 mm overall with 4.7 × 5.8 mm pads (`belfuse_0ach.pdf` p3,
  `footprints.py` FUSE_*), nothing on the board would change. Until that is checked, it is a
  candidate, not a drop-in.
- **Alternate B: Schurter UHP 100 A, order number 3-139-132** (100 in tape) or **3-139-133** (500 on
  a reel). Datasheet `typ_UHP.pdf` from schurter.com, 3 pages, file dated 2026-07-21. It was read
  from a copy outside the project (SHA-256 starts 98243c786710b105); it is not yet in
  `docs/datasheets`.
  - It breaks more current: 80 V DC, and "2000 A @ 80 VDC, 3000 A @ 63 VDC" (p3, note 1). The 0ACH
    breaks 1000 A, and the audit of 2026-12-10 says a 0.05 Ω pack shorts at 1008 A, which is over
    that. This fuse would close that open item.
  - **Cost on the board:** a new footprint. The body is 11.4 × 10.2 × 6.77 mm with J-leads (p2),
    against the 0ACH's 12.3 × 4.5 mm. The pad drawing is on p2; text extraction gave only loose
    numbers (11.4, 3.70, 7.20, 4.30 mm), so the drawing must be read by eye.
  - **It runs hotter:** 0.74 mΩ cold, typical (p3), against 0.29 mΩ (`belfuse_0ach.pdf` p2). By hand,
    at 95 A: 0.74 mΩ × 95² = 6.7 W, against 2.6 W for the 0ACH. Schurter's ratings were measured on
    22 mm of track with 210 µm copper (about 6 oz, p3).
  - **Supply:** DigiKey Active, but "not kept in stock", lead time 15 weeks, $3.095 each at 1,000.
    The price at 5 and at 100 was not read.

## 5. Connectors

| Part | Board use | Seller | Stock | At 5 | At 100 | Lifecycle |
|---|---|---|---:|---:|---:|---|
| JST BM05B-GHS-TBT | J7, J8 (CAN), 2 per board | LCSC C189891 | 50,710 | $0.2919 | $0.2352 | "normal" |
| | | DigiKey | 26,926 | $0.40 | $0.2858 | Active |
| | | Win Source, Chip Stock, TME (findchips) | 58,875 / 95,736 / 4,965 | | | |
| JST BM10B-GHS-TBT | J10, J11 (encoders), 2 per board | LCSC C495732 | 10,760 | $0.3556 | $0.2852 | "normal" |
| | | DigiKey | 23,936 | $0.57 | $0.4134 | Active |
| Hirose DF40C-60DS-0.4V(51) | J12, J13 (module sockets), 2 per board | LCSC C597938 | **2** | $0.8107 | $0.4980 | "normal" |
| | | DigiKey | 6,577 | $1.65 | $1.1922 | Active; lead time 16 weeks |
| | | Hirose's stock page: Mouser 8,866; Farnell, Future and Newark 5,000 each; TME and Avnet 0 | | | | |
| | | New Advantage (findchips) | 10,000 | | | $1.41 to $1.55 |

- **DF40 status:** Hirose's page for this socket (hirose.com/en/product/p/CL0684-4004-6-51, last
  updated 2026-10-01) has **no** discontinued or "not recommended" flag on the socket. The
  "Not recommended for new design" text on that page belongs to a mating plug listed there,
  **DF40C-60DP-0.4V(61)**. The module carries the (51) plug (`datasheet-log.md`, SOM p5). So the
  BOM's "not confirmed" note can be settled as "active", provided the owner agrees this reading is
  enough.
- **DF40 alternate:** none is needed. The socket is set by the module (Sipeed's spec, section 1.2),
  so there is no free choice anyway.
- **JST GH:** plenty of stock and no alternate needed. JST's own site was not read for lifecycle.
- **Not checked:** the 2.54 mm pin headers (J9, J14) and the Sullins SPC02SYAN shorting link. The BOM
  names no maker for the headers, and the link's price is a placeholder.
- **No power connectors:** the motor and battery leads solder to pads. The XT90
  (`amass_xt90pw-m.pdf`) is off the board: its maker rates it at 45 A (features.md row 4).

## What the owner might change in the BOM (proposals only; nothing done)

1. Name the surge diode in `circuit.py` and `bom.py` as Vishay SMBJ58A-E3/52, and drop LCSC C5364240.
2. Read Bel's PCN F260006, and Eaton's 1245HC datasheet when it can be fetched. If Eaton's pads match
   Bel's, record it as a second source for F1.
3. Consider the Schurter UHP only as part of the decision on the open battery short-circuit item.
   It costs a new footprint and about 2.5 times the fuse heat.
4. Store Infineon's ATMA1 code once an Infineon ordering document confirms it.

## What this does not cover

- Mouser, Arrow, element14, RS and TME's own pages. Stock moves daily, and every figure is from one
  reading on 2026-12-10.
- Datasheets for Ever Ohms SR2512, Vishay WSLF2512, Littelfuse and XCH SMBJ58A, and Eaton 1245HC.
  None was read, so nothing here says those parts fit the pads or meet the ratings.
- The pin headers and the shorting link.
- Whether DigiKey's Brazil site shows the same stock and prices as digikey.com.
