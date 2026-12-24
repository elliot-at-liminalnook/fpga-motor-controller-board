# Compared: price of an open drive, blind value against ours

**The values agree: one moteus x1 costs $175 on both sides.** The quantity prices match too. No total needs to move.

- **Keep $175.** Both sides read the same maker's shop, two days apart. This confirms our reading; it is not a second, separate source.
- **OPEN-HARDWARE.md never states this price.** Its only drive price is $84, which is for something else: our estimate for building a copied VESC6 board, 100 at a time.
- **Two wordings should change.** The often-quoted $197 for an x1 with fan holds only from ten x1 upward. And the x1 is not the cheapest open drive of its class; cheaper scooter-type boards exist.

These are list prices in US dollars, before shipping, tax and duty. Nothing was bought. The blind page is [drive-price](drive-price.md).

## Side by side

| Item | Blind, read 2026-12-23 | Ours, dated 2026-12-21 unless shown | Agree? |
|---|---|---|---|
| x1, one | $175 | $175 | Yes |
| x1, 10-99 each | $165 | $165 | Yes |
| x1, 100 or more each | $155 | $155 | Yes |
| x1 in May 2025 | $169 | $169, archived page of 2025-05-17 | Yes |
| x1 voltage | 10-54 V | 10-54 V | Yes |
| x1 phase current, bare / cooled / peak | 25 / 62 / 120 A | 25 / 62 / 120 A | Yes |
| n1, one | $149 in May 2025, today's unverified | $149, archived page of 2026-11-11 | Yes; ours is newer |
| r4.11, one | $59 in May 2025, today's unverified | **$94**, September 2026 | **No; ours is newer** |
| ODrive Pro and S1, one | $229 and $149, from search snapshots | $229 and $149 | Yes |
| Genuine TRAMPA VESC 6 | Not read | about $250, converted from £185 before tax | Only ours |
| Cheapest open drive over 40 V and 40 A sustained | $65-73, Flipsky 75100 | $74, Flipsky Mini FSESC6.7 PRO, search index only | Similar, different boards |
| Copied VESC6 board, 100 made | Not covered | $84 each, our estimate | Only ours |

Our values come from `independent/commercial/architecture/prices.csv`, `reve/reference/drives.csv`, `independent/commercial/studies/supply/history.json`, [SUPPLY](../../topics/SUPPLY.md) and [BUILDOPEN](../../topics/BUILDOPEN.md).

## Which is better supported

- **x1 price: equal.** Same shop, same figures. Confidence is high for the list price.
- **x1 stock: the blind page adds something, but settles nothing.** SUPPLY has no 2026 stock reading for the x1. The blind reader saw "486 in stock" and "Sold out" on the same page. Treat stock as unknown.
- **r4.11 and n1: ours is better.** We hold dated 2026 copies. The blind page used an 18-month-old table. Its "near $59" low end for a peak-rated robot drive should read **near $94**.
- **Low end of the market: the blind page is better.** It read the seller's own page. We saw our $74 board only in a search index. The 75100 collection page, reopened for this comparison, still shows $65 for the basic board and "from $73" for the aluminium one.
- **What counts as open: the blind page is clearer.** ODrive says the Pro and S1 source is not public. They are price references, not open drives.

## Why $84 and $175 do not conflict

| | $84 board | $175 x1 |
|---|---|---|
| What it is | Our cost model for a copied design | A finished product on sale |
| Quantity | 100 | 1 |
| Current claim | 70 A by its designer, unchecked | 62 A cooled, by its maker |
| Evidence | Estimate. The model missed four real prices by up to 2.5 times | Maker's price list |

At equal quantity the comparison is $84 against $155 for a bought x1, or $135 for our estimate of a copied x1.
The $84 also leaves out the setup work: about $15,500 for moteus boards in the same study.

## The $197 needs its quantity beside it

RECOMMENDATION and ARCHITECTURE give $197 for a heavy joint's x1 with a fan. By hand:

- Ten or more x1: $165 + $32 = **$197**.
- Fewer than ten: $175 + $32 = **$207**.

The example robot has 24 joints: 8 finger, 8 arm and 8 heavy. With n1 or r4.11 on the arms it needs only eight x1, so the single price applies.

- Difference on eight drives: 8 x $10 = $80. With our 10% spares and 10% shipping: $80 x 1.1 x 1.1 = **$97**.
- **The $19,153 robot total does not change.** The cost program picks the price from the number of drives, so it already charges $175 for eight (`architecture/model.py`, `drive_price`).
- With x1 on the arms as well, there are 16 and $165 is right.
- Nine x1 cost $1,575 and ten cost $1,650. A spare or two brings the lower price within reach.

**Against Revision E the order stays the same.** Its $269 heavy drive is priced for 24 motors, where $197 is the matching x1 figure: a gap of $72. For a set of eight, MINCUSTOM gives $274 against $207: a gap of $67.

**The $32 fan does not buy 62 A.** Our own table says the 62 A figure needs stronger cooling than that fan. The blind page does not price cooling at all.

## Should our value change?

| Value | Change? | What it would move |
|---|---|---|
| x1 at $175 / $165 / $155 | No | Nothing |
| First joint, about $1,490 | No. It budgets an n1 at $149, confirmed in November 2026 | Nothing |
| Robot total, $19,153 | No | Nothing |
| $197 for x1 with fan | Add "at ten or more; $207 below that" | $97 on eight drives, only for a reader adding up by hand |
| $84 in OPEN-HARDWARE | Keep, but add the bought prices | Makes clear that a finished board can cost less than our copy |
| Advice to use moteus | No | See below |

**The cheaper boards do not change the advice.** Price was not the reason for it.

- In our simulation, VESC's own firmware failed to hold back a leg after a lost bus in 4 of 4 trials ([OPEN-HARDWARE](../../OPEN-HARDWARE.md)).
- One user reported a Flipsky 75100 that burned while holding a load ([EVIDENCE-DRIVES](../../EVIDENCE-DRIVES.md)). One report gives no failure rate.
- The aluminium 75100 measures 103 x 58 x 24 mm, against 56 x 56 x 10 mm for the x1.
- By hand, eight 75100 boards at $73 save 8 x ($175 - $73) = $816 before cooling, sensors and adapters. That is about 4% of the $19,153 robot.

## Suggested edits

1. **RECOMMENDATION and ARCHITECTURE:** write "$197 for a bought x1 with a fan, at ten or more; $207 below that".
2. **OPEN-HARDWARE, second-source section:** beside $84, add "a bought x1 is $155 at that quantity, and finished VESC-type boards start near $65-75".
3. **SUPPLY:** add that the x1 rose from $169 in May 2025 to $175 in December 2026, 3.6%, and that its stock text contradicts itself.
4. **Blind page:** replace the r4.11 figure of $59 with $94, September 2026.

## Findings

**F1. The x1 price is confirmed at $175 / $165 / $155.** Evidence: maker's specification, the [shop page](https://mjbots.com/products/moteus-x1) as read by both sides. Confidence: high, though it is one source. Affects: `architecture/prices.csv`, no change.

**F2. The $197 heavy-joint figure assumes ten or more x1.** Evidence: code reading and hand sum. Confidence: high. Affects: RECOMMENDATION.md, ARCHITECTURE.md.

**F3. The x1 is not the cheapest open-firmware drive in its class.** VESC-type boards are listed from $65. Evidence: vendor claim, [Flipsky collection page](https://flipsky.net/collections/v75-series), 2026-12-23. Confidence: medium; one seller, and the $65 board's ratings come from its name. Affects: OPEN-HARDWARE.md, BUILDOPEN.md.

**F4. The blind page's r4.11 price is out of date.** $59 in 2025, $94 in September 2026. Evidence: archived shop pages listed in SUPPLY. Confidence: high. Affects: drive-price.md.

## Not checked

- The x1 and Flipsky Mini FSESC6.7 PRO pages answered "too many requests" twice today. For those two, this page relies on the earlier readings.
- No delivered price, duty or live stock was read. The blind page's experiment card, comparing carts on one day, is still the right next step: light load, medium priority.
- No program was run. All sums are by hand.
