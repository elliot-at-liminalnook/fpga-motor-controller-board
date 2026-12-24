# Blind repeat: price of open-firmware motor drives above 40 V and 40 A

Prices were read on 2026-12-23. No project page was opened. Nothing was bought or measured.

## Answer

**Best value: $175 for one moteus x1.** It is rated 10-54 V, 25 A bare, 62 A with thermal management and 120 A peak.
It is the only robot-joint drive found whose published firmware, voltage and *cooled* current all pass the test.

**Likely range: about $65 to $310 for one drive.** The low end is a large scooter-type board, not a joint-sized one.

| Part of the answer | Confidence | Why |
|---|---|---|
| x1 at $175 | High | Read on the maker's shop page today |
| x1 in stock | Low | The page shows both "486 in stock" and "Sold out" |
| $65-310 range | Medium | Both ends come from one seller; most other shops could not be read |
| The current ratings | Medium | Makers' figures, with cooling described loosely or not at all |

Prices leave out shipping, tax, import duty, adapters and heat sinks.

## What counts

- **Open firmware** means the source code of the program on the drive is public under an open licence.
- **Above 40 V** means the maximum supply voltage.
- **Above 40 A** is ambiguous. *Continuous* current can be held; *peak* current lasts only a short time.
- This page counts a drive only if a sustained rating passes 40 A, with cooling allowed. Peak-only drives are listed apart.

## Drives that pass

| Drive | One-unit price | Voltage | Sustained current | Peak | Firmware evidence |
|---|---|---|---|---|---|
| moteus x1 | $175.00 | 10-54 V | 62 A cooled (25 A bare) | 120 A | Apache 2.0 [2] |
| Flipsky 75100, aluminium board | from $73 (regular $86) | 14-84 V | 100 A, cooling not stated | 250 A | GPLv3 tree has `hw_75_100` files [5][6] |
| Flipsky 75100 single, basic | $65 | 75 V, from its name | 100 A, from its name | not read | same |

Sources: x1 price and ratings [1]; Flipsky prices [3]; ratings of the aluminium 75100 [4].

- The x1 costs $165 each for 10-99 and $155 each for 100 or more [1].
- By hand, 24 drives cost 24 x $165 = **$3,960**. At the single price they cost 24 x $175 = $4,200.
- The same Flipsky page runs up to $309 for a waterproof model named 84 V / 450 A [3]. This sets the top of the range.
- Its 13 single-motor boards have a middle price of $146. That describes one shop, not the market.
- For the larger Flipsky boards, voltage and current come from product names. No datasheet was read.
- Flipsky shows "$" without a currency code. US dollars are assumed.

## Drives that pass on peak current only

| Drive | One-unit price | Voltage | Cooled current | Peak |
|---|---|---|---|---|
| moteus n1 | $149 in May 2025; today's price unverified | 10-54 V | 26 A [2] or 18 A [7] | 100 A |
| moteus r4 | $59 in May 2025; today's price unverified | 44 V maximum | 32 A [2] or 22 A [7] | 100 A |

If "rated 40 A" is meant as peak, the low end for a robot drive may be near $59. That rests on an 18-month-old price.
The x1 was $169 in the same May 2025 table [7]. Its rise to $175 is $6 / $169 = 3.6%.

## Drives left out

- **ODrive Pro and S1:** the maker says their source is "currently not publicly available" [8].
  They pass on current: Pro 58 V and 80 A with active cooling [9]; S1 50.5 V and 40 A on a heat spreader [10], which only equals the limit.
  Search snapshots showed $229 and $149. The live shop refused access, so both prices are unverified.
- **ODrive v3.x:** its firmware is public, but the maker marks it NRND, meaning not recommended for new designs [8].
- **moteus c1:** its peak is 20 A [2].
- **CFOCer (VESC-based):** $128, 50.4 V, 35 A continuous, 70 A peak. It is currently unavailable [11].

## Limits of this check

- **Open source is not the same as a safe update.** The public tree has files for 75100 boards. That does not prove a given board ships with that code.
  The Flipsky sheet lists firmware 5.02 and says the phase filter must be off for 5.03 or newer [4].
- **Currents are not directly comparable.** The pages read do not say whether amps are RMS or the top of the sine wave. The two differ by a factor of 1.41.
- **The x1's own figures vary.** Peak power is 1.3 kW at 36 V on the shop page [1] and 1 kW at 36 V in the repository [2]. Cooled current is 62 A [1][2] or 60 A [7].
- **Size differs greatly.** The x1 weighs 23.7 g [1]. The aluminium 75100 measures 103 x 58 x 24 mm [4].
- **Not read:** Trampa (connection timed out); live moteus n1 and r4, ODrive, Spintend and One Stop Board Shop pages (HTTP 429, too many requests); Newegg and Solarbotics (HTTP 403).
  Genuine Trampa VESC and MakerX prices are therefore missing.
- Web pages were read through a text-extraction tool, not at a checkout. "From" prices depend on the option chosen.

## Findings

**F1. One moteus x1 costs $175.00.** Evidence: maker's shop page [1]. Confidence: high for price, low for stock. Affects: any page that prices the drives; not opened, as this is a blind check.

**F2. Open-firmware drives of this voltage and current start near $65.** Evidence: vendor claim [3]; ratings from the product name. Confidence: medium, one seller. Affects: the same pages, if they call the x1 the cheapest option.

**F3. ODrive Pro and S1 are not open-firmware drives.** Evidence: maker's repository page [8]. Confidence: high. Affects: any page that lists them as open.

## Experiment card

- **Question:** What does one drive cost delivered, and does stock exist?
- **Why it matters:** Shipping and duty could change the ranking of cheap boards.
- **Method:** A person reads the live cart totals for x1, n1, r4, a 75100 and a genuine VESC on one day. No purchase.
- **Expected by hand:** x1 at $175 plus shipping and tax.
- **Would change our minds:** x1 out of stock, or a joint-sized open drive with a sustained rating above 40 A under $120.
- **Load:** light. **Priority:** medium.

## Sources opened, 2026-12-23

1. mjbots, moteus x1 shop page: https://mjbots.com/products/moteus-x1
2. moteus repository, version table and licence: https://github.com/mjbots/moteus
3. Flipsky, V75 series shop page: https://flipsky.net/collections/v75-series
4. Flipsky, 75100 aluminium-board manual, Specifications: https://cdn.shopify.com/s/files/1/0011/4039/1996/files/75100_2575b2ea-bcb4-430d-b647-c02fb141ea0e.pdf
5. VESC firmware repository, licence: https://github.com/vedderb/bldc
6. VESC firmware, Flipsky board files: https://github.com/vedderb/bldc/tree/master/hwconf/flipsky
7. moteus x1 release post, 1 May 2025, comparison table (24 V supply): https://blog-575.pages.dev/2025/05/01/moteus-x1 (host not confirmed as the maker's main address)
8. ODrive v3 firmware repository: https://github.com/odriverobotics/ODrive
9. ODrive Pro datasheet: https://docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html
10. ODrive S1 datasheet: https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html
11. CFOCer listing: https://www.tindie.com/products/vertile/cfocer-bldc-foc-controller-based-on-vesc-v6/
