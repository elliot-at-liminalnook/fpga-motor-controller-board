# The drives look buyable now. The brake has no public price, and the arm motor we named is hard to find

> **Superseded in part.** Read [REPORT.md](REPORT.md) first. Withdrawn here: "other makers hide prices too" (finding 5), the Teknic brake as a yardstick (finding 6), and the quote for 24 brakes of size 80 (card A). Ask for sizes 40 to 90 in types 8981 and 8982.

**Most of the money is visible, but three parts can stop an order.** The mayr brake is sold by quote only. The be8108 arm motor is discontinued at one shop and out of stock at another. The 5:1 gear stage was out of stock in the maker's US and Canadian shops.

| | One heavy joint | 24 joints (8 heavy, 16 arm) |
|---|---:|---:|
| Parts with a price we could see, brake left out | about **$480** | about **$11,200 to $12,700** |
| Brake | no price found | no price found, 24 needed |
| Slowest known delivery | brake: unknown | brake: unknown; fuses 5 weeks and contactor 8 weeks if a shop runs out |

These sums leave out brakes, force sensors, wiring, stop boards, frame, computer, spares, tax and shipping. So they are **not** the price of a robot. Nothing was ordered, and no cart or account was used.

Read on 2026-12-23, Eastern time. Prices are before tax unless a row says otherwise. We kept currencies apart and did not convert them.

**Two kinds of evidence, never mixed below:**
- **Page:** a page-reading tool opened the seller's page today.
- **Index:** only a search engine's stored copy was seen. It may be weeks old. The mjbots shop and ODrive's US shop refused automated reading, so their prices are all "index".

## What it would change in our design

1. **Ask mayr for a quote now, for 1, 8 and 24 pieces, with delivery time.** It costs nothing and is the largest unknown. The owner must send it.
2. **Name a second brake.** Without one, a single supplier with no public price decides the date. Finding 6 gives a yardstick, not a replacement.
3. **Replace the be8108 as the default arm motor, or prove a source.** Our $100 is an estimate that no listing supports. The old asking prices we saw were near $180.
4. **Order the 3:1 and 5:1 gear stages when both are in stock, before anything else in the joint.** The maker's European shop had both today.
5. **Do not wait for the processor shortage to end before buying drives.** Finished boards were listed in the hundreds, although the chips are not available.
6. **Do not plan our own drive board around the same chips.** On the DigiKey page we read, the x1's gate driver is next expected in October 2027.
7. **Buying ten x1 instead of eight reaches a cheaper tier.** The two extra boards cost $250 together and can serve the shoulders, or be spares.

## The sums, by hand

**One heavy joint**

| Part | Price | Evidence |
|---|---:|---|
| moteus x1 | $175 | index |
| 12 V fan | $32 | index |
| M8325s motor | $149 | index (US); €149 on the European page |
| Gear kit $36, 3:1 stage $32, 5:1 stage $32 | $100 | page |
| MA600 angle sensor board | $24 | index |
| **Sum** | **$480** | 175 + 32 + 149 + 100 + 24 |

For a first bench joint add the force flange, $134.92, and a USB adapter, $39: 480 + 134.92 + 39 = **about $654**. The brake, special shaft, bench supply and tools come on top.

**24 joints**

| Part | Sum | Total |
|---|---|---:|
| 8 x1 | 8 × $175 | $1,400 |
| 16 n1, price for 10 or more | 16 × $139 | $2,224 |
| Fans | 8 × $32 + 16 × $29 | $720 |
| 8 M8325s | 8 × $149 | $1,192 |
| 16 arm motors | 16 × $100 (our estimate) to 16 × $180 (old asking price) | $1,600 to $2,880 |
| 24 gear kits | 24 × $100 | $2,400 |
| 24 sensor boards, price for 10 or more | 24 × $23 | $552 |
| 4 USB adapters | 4 × $39 | $156 |
| 1 contactor | $141.25 to $182.70 | $141 to $183 |
| 4 JJN-60 and 4 JJN-30 fuses | 4 × $65.32 + 4 × ($14 to $58) | $317 to $493 |
| 1 JJN-200, only a candidate main fuse | $143.38 | $143 |
| 36 cells (nine in series, **four in parallel is our assumption**) | 36 × $9.45 | $340 |
| **Sum** | | **$11,186 to $12,683** |

- Gears are priced as the same 15:1 kit on every joint. The arm was sized at 14:1, for which we found no product.
- Eight fuses assume four branches with two heavy joints and four with four arm joints. Holders are left out.
- With ten x1 and fourteen n1 the drives and fans cost 10 × 165 + 14 × 139 + 10 × 32 + 14 × 29 = $4,322. With eight and sixteen they cost $4,344.

## Findings

**1. The three moteus drives were listed at the prices our pages use.**
- Value: x1 $175, $165 from 10, $155 from 100. n1 $149, $139, $129. c1 $69, $65, $61.
- Source: stored copies of the [x1](https://mjbots.com/products/moteus-x1), [n1](https://mjbots.com/products/moteus-n1) and [c1](https://mjbots.com/products/moteus-c1) shop pages. The live x1 page answered "too many requests" twice.
- Type: vendor claim, index only. Confidence: medium. All three agree with our saved list. The shop's home page still showed the x1's 2025 launch price of $169.
- Affects: `ARCHITECTURE.md`, `topics/PACKAGE.md`.

**2. The maker seems to hold enough boards for one robot.**
- Value: 220 x1, 137 n1 with 600 more expected on 2026-12-14, and 2,530 c1. One robot needs 8 to 10 x1 and 14 to 16 n1.
- Condition: the copies have no date. The n1 copy was probably made before 14 December. The same pages also carry a "Sold out" label. The search tool read that label as page furniture, because the n1 and c1 page data say "in stock".
- Source: as finding 1. The [shipping page](https://mjbots.com/policies/shipping-policy) opened, and its banner says most orders ship within one business day.
- Type: vendor claim. Confidence: medium to low for the counts, medium for "can be bought".
- Affects: `topics/SUPPLY.md`, `OPEN-HARDWARE.md`.

**3. The chips inside those boards are still not available.**

| Chip | In stock | Next | One piece |
|---|---:|---|---:|
| [STM32G474CEU6](https://www.digikey.co.uk/en/products/detail/stmicroelectronics/STM32G474CEU6/10326774), the drives' processor | 0 | 52 weeks | £7.71 |
| [DRV8353SRTAR](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV8353SRTAR/10448389), the x1's gate driver | 0 | 2,000 on 2027-10-28; factory 26 weeks | £4.06 |
| [TPS48111LQDGXRQ1](https://www.digikey.co.uk/en/products/detail/texas-instruments/TPS48111LQDGXRQ1/17748329), our branch switch driver | 3,680 | factory 26 weeks | £3.88 |

- Type: distributor's page, opened today. Confidence: high for this one shop. We did not read other distributors live.
- Meaning: buying boards avoids the wait only while mjbots has boards. A changed copy of the x1 cannot be built from this shop's stock now.
- Affects: `topics/SUPPLY.md`, `WHERE-CUSTOM.md`, `OPEN-HARDWARE.md` stage 4.

**4. The M8325s costs $149, but its US stock is unclear.**
- Value: €149 on the [European shop page](https://eu.odriverobotics.com/shop/motor-with-encoder-magnet-m8325s-100kv), which offers both the plain-wire and the LCC40 version. That page has a cart button and no stock line. In the index the US price is $149. One copy shows the LCC40 version sold out and another shows it in stock.
- Source: page for Europe, index for the [US shop](https://shop.odriverobotics.com/products/m8325s), which refused three attempts.
- Type: vendor claim. Confidence: high for the price, low for stock.
- Affects: `joint/outside/PARTS.md`, which names the LCC40 version.

**5. No public price or delivery time was found for the mayr brake.**
- Searched: the type number 8981, "ROBA-servostop" with size 80, price, shop and distributor. [mayr's product page](https://www.mayr.com/en/service/product-configurator/brakes/roba-servostop-lean~40644) for the sister Lean series shows sizes and torques and only a contact form. A [US distributor](https://hvhindustrial.com/sub-category/mayr-roba-servostop-brakes/61683) offers quotes only.
- Other makers hide prices too: a search for a 4 N·m Miki Pulley, Ogura or Kendrion brake found marketplace and surplus offers only.
- Type: absence, after three searches for mayr and two opened pages. Confidence: high that no easy public price exists.
- Affects: `joint/outside/PARTS.md` ("ask"), and every cost total with a brake in it.

**6. A yardstick: one US maker's small servo brake is $327.**
- Value: [Teknic MPC034-24-003-T](https://teknic.com/products/spring-applied-power-off-brakes/NEMA-34-brake/), $327 for 1 to 9, ships in 3 days for the first five. It holds 1.68 N·m and engages within 10 ms at most. Its [specification page](https://teknic.com/?p=100403) gives 2.5 lb, or 1.13 kg.
- By hand: 24 × $327 = $7,848. At the $60 likely value in our price list, 24 brakes are $1,440. The gap is **$6,408**, more than all drives and fans together.
- **It is not a match for the heavy joint.** At 15:1 it gives 1.68 × 15 = 25.2 N·m, only 1.46 times the 17.3 N·m load. It weighs about twice the 0.52 kg our pages give for the mayr. The page warns that stops from speed shorten its life.
- Type: maker's price and specification, page. Confidence: high for this brake. **It does not tell you mayr's price.**
- Affects: `architecture/prices.csv`, row `brake_motor` ($33 to $160).

**7. The 5:1 gear stage was out in two shops and available in a third.**

| Shop | Base kit | 3:1 | 5:1 | 4:1 |
|---|---|---|---|---|
| [US](https://www.revrobotics.com/rev-25-2109/) | $36, in stock | $32, **out** | $32, **out** | $32, in stock |
| [Canada](https://revrobotics.ca/rev-21-2103/) | not read | CAD 44.80, in stock | CAD 44.80, **out** | not read |
| [Europe](https://revrobotics.eu/rev-21-2103/) | not read | €32.03, in stock | €32.03, in stock | not read |

- Condition: "out" comes from the page's hidden data. The US pages still show a cart button, and the maker's overview page also marks both US stages out of stock. No restock date is given.
- With US stock alone you can build 16:1 from two 4:1 stages for the same $100. `topics/LEGRATIO.md` says 16:1 leaves no speed for fast legs, so this is a bench stopgap only.
- Type: vendor claim, pages. Confidence: medium to high.
- Affects: `joint/outside/PARTS.md`, `topics/LEGRATIO.md`.

**8. The be8108 arm motor has no healthy source that we could find.**
- Value: one large hobby shop lists both the 100 KV and 135 KV versions as discontinued. A UK shop asks £108.33 before tax and shows none in stock. Old or private listings ask about $179 to $180.
- Condition: we searched the mjbots shop by name and found the motor only in its blog, not as a product. KV is the speed a motor reaches per volt; check that the version matches our model.
- A same-size motor from another maker, the [MAD M8S C08](https://mad-motor.com/products/m8s-c08-ipe-brushless-drone-motor), was listed at $269. We did not check whether it fits.
- By hand: 16 × ($180 − $100) = $1,280 more than our estimate. At $269 it is 16 × $169 = $2,704 more.
- Type: index only; the hobby shop refused us. Confidence: medium that it is hard to buy, low for the prices.
- Affects: `topics/PACKAGE.md` line 52, `RECOMMENDATION.md`.

**9. The main contactor can be bought now, but watch one warning.**
- Value: Sensata GV241CAB, 24 V coil. [DigiKey UK](https://www.digikey.co.uk/en/products/detail/sensata-gigavac-clean-energy/GV241CAB/17868004): £140.46, 50 in stock, factory 8 weeks. [OnlineComponents](https://www.onlinecomponents.com/en/sensata-gigavac/gv241cab-57064364.html): $141.25, 25 in stock on 8 December. DigiKey's US price was $182.70 in the index.
- **Warning:** OnlineComponents calls the part discontinued, yet gives it a factory lead time of 8 weeks. DigiKey's page showed us no such note, and a search found no end-of-life notice from Sensata for this series. One RS shop showed 27 weeks in the index. Ask Sensata before designing around it.
- Type: distributors' pages. Confidence: high for price and stock, low on the warning.
- Affects: `topics/SHORT.md`, `topics/STOPBOARD.md`.

**10. Class T fuses are not cheap, and stock is patchy.**
- JJN-60: [Elliott](https://www.elliottelectric.com/P/Item/BUS/JJN60/) $65.32, 30 in stock. [DigiKey Ireland](https://www.digikey.ie/en/products/detail/eaton-bussmann-electrical-division/JJN-60/1645510) €67.46, one in stock, factory 5 weeks.
- JJN-200: [Elliott](https://www.elliottelectric.com/P/Item/BUS/JJN200/) $143.38, 272 in stock.
- JJN-100: [DigiKey UK](https://www.digikey.co.uk/en/products/detail/eaton-bussmann-electrical-division/JJN-100/4989097) £88.33 each from five. It is not kept in stock; factory 5 weeks.
- JJN-30: about $14 to $58 across nine shops, index only. A fourfold spread for one safety part is a reason to buy from an authorised seller.
- JJN-15: no price found. One shop no longer carries it.
- Type: distributors' pages unless marked. Confidence: high for the page rows.
- By hand: 4 × 65.32 + 143.38 = $405 for the large fuses alone. `mincustom/bom.csv` line 14 allows $20 for "terminals, fuse and small parts" on a card.

**11. Cells are cheap and in stock, but which cell is not decided.**
- Value: Molicel P42A, [Batteries in a Flash](https://www.batteriesinaflash.com/regular-rechargeable-batteries/molicel-inr-21700-p42a-3-6-volt-4200mah-lithium-ion-cell): $9.95 each, $9.45 from 30, in stock. Index prices elsewhere run from about $5.85 to $12.
- By hand: 36 × 9.45 = $340.20 for loose cells. A pack also needs a protection board, housing and welding by someone qualified. Those are not priced.
- The seller marks these cells for skilled users only. Our own advice is still not to buy this pack.
- Type: reseller's page. Confidence: high for this shop. The four in parallel is a guess.
- Affects: `library/battery/cells.md`.

**12. The force flange price holds, but its electronics nearly double it.**
- Value: [ATO-DYJN-103](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm): $134.92 for 2 to 200 N·m with a raw millivolt output. A built-in amplifier adds $109.85, so $244.77. Delivery "6-12 days"; stock is not stated.
- **Its title says flange to square drive.** The version with a flange on both ends, DYJN-101, is [$193.92](https://www.ato.com/reaction-torque-sensor-20-nm-to-10000-nm). Check which one the bench drawing needs.
- Type: vendor's page. Confidence: high.
- Affects: `joint/outside/PARTS.md`.

**13. The angle sensor board may be sold out.**
- Value: MA600 breakout, $24, $23 from 10. Its [stored page](https://mjbots.com/products/ma600-breakout) shows "sold out". The same label appears on drives that are in stock, so it proves little.
- Fans: $32 for the x1's 12 V fan and $29 for the 5 V fan.
- Type: index only. Confidence: medium for prices, low for stock.
- Affects: `COMMISSIONING.md`, `architecture/prices.csv`.

## Evidence against our current advice

- **"Buy open drives" survives.** Boards were listed, at the expected price, and most orders are said to ship within a day. The one sign against it is an unexplained "Sold out" label (finding 2).
- **"Nothing to design around the drive" does not follow.** The brake, arm motor and gear are the weak points, and no choice of drive cures them.
- **The heavy joint is cheaper than we allowed.** Our cost study takes $380 for a heavy motor with its gear. The parts we saw are 149 + 100 = $249. Over eight joints that is 8 × 131 = $1,048 less, if the kit survives.
- **The brake can take that back several times over** (finding 6).

## Contradictions with our pages

| File, line | It says | What we saw |
|---|---|---|
| `topics/PACKAGE.md` 52 | An arm joint's drive, fan and motor cost about $278, with an estimated motor price | That implies $100 for the be8108: 278 − 149 − 29. The listings we saw ask about $180 or have none (finding 8) |
| `ARCHITECTURE.md` 44 | x1 with fan is $197 | That uses the price for ten: 165 + 32. A robot with eight pays 175 + 32 = $207 |
| `topics/SUPPLY.md` 53 | No 2026 reading for the c1 or x1 | Undated counts now exist, one of them naming December 2026 (finding 2) |
| `topics/SUPPLY.md` 168 | Whether boards can be bought today is unknown | Probably yes. Still not a live reading |
| `OPEN-HARDWARE.md` 149 | Ask mjbots how many processors or boards it holds | Still right for chips. The shop pages list board counts |
| `topics/LEGRATIO.md` 221 | Order the kit with 3:1, 4:1 and 5:1 stages | Only the 4:1 was in stock in the US shop |
| `topics/SHORT.md` 180 | Fuse and contactor prices are missing | Findings 9 and 10 supply them, except the JJN-15 |
| `library/followup/steel-shaft-or-other-gear.md` finding 9 | 3:1 and 5:1 out of stock | Right for the US. The European shop had both |

## What remains unknown

- The mayr brake's price, delivery time and smallest order.
- Live stock at mjbots and ODrive's US shop.
- Whether a real be8108 of the right winding can be bought, and at what price.
- Whether REV's European shop ships to other regions.
- Whether the GV241CAB is being discontinued.
- JJN-15 price, and fuse holders for every size.
- Import duty. One US distributor says a tariff may apply to the contactor. We did not price it.
- Clamp resistors, backup diodes, the special shaft and the brake hub. We did not look for their prices.

## Experiment cards

None needs code. Cards A and B are messages that only the owner can send.

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| **A. What does the mayr 8981 size 80 cost, and when does it arrive?** | Largest unknown in the parts list | Ask mayr and one distributor for 1, 8 and 24 pieces, 24 V, with bore and delivery time | No basis. Our price list guesses $33 to $160 | Over $330 each, or over 12 weeks: study a second brake first | light, owner | 1 |
| **B. Can the arm motor be bought?** | 16 are needed | Ask a seller for 1 and 16 of the exact winding and a sample test sheet | $100 to $180 each | No seller within a month: choose another motor and size the arm again | light, owner | 1 |
| **C. Do the shops really have stock?** | Our counts are undated | A person opens the x1, n1, sensor and M8325s pages in a browser and notes date, count and label | x1 over 100, n1 over 100 | Under 20 of either: order drives before anything else | light | 1 |
| **D. Does 16:1 work on the bench until 5:1 returns?** | Avoids waiting | Run the existing joint model at 16:1 on a full and an empty battery | Top speed falls to 15/16, or 94% | A failed bench motion: wait or buy from another region | light | 3 |

## Sources

**Opened today, by a page-reading tool:**
- REV: US kit, 3:1, 4:1, 5:1, 9:1 and overview pages; Canadian and European 3:1 and 5:1 pages. Price, stock text, hidden stock data.
- DigiKey: UK pages for the STM32G474, DRV8353S, TPS48111, GV241CAB and JJN-100; Ireland for the JJN-60; [Canada for the GV241MAB](https://www.digikey.ca/en/products/detail/sensata-gigavac-clean-energy/GV241MAB/17867839) (CAD 291.51, 31 in stock, 8 weeks). Price, stock, lead time.
- OnlineComponents GV241CAB; Elliott JJN-60 and JJN-200, and its JJN-30 and JJN-15 pages, which say the parts are not carried.
- ODrive Europe M8325s; mjbots shipping policy; mjbots [r5 announcement](https://blog.mjbots.com/2026/11/09/moteus-r5/) (no price given).
- Copy of the maker's [x1 launch post](https://blog-575.pages.dev/2025/05/01/moteus-x1): $169 in May 2025.
- mayr Lean page; HVH brake page; Teknic product and specification pages; both ATO sensor pages; Batteries in a Flash P42A.
- A Dutch cell shop's page, not used because it showed a price for one foreign delivery region.

**Seen only in a search index:** all mjbots product pages, ODrive's US shop, DigiKey's US pages, JJN-30 shops, be8108 and MAD motor listings, other cell shops.

**Could not open:** mjbots x1 page and ODrive US shop (too many requests), StepperOnline, HobbyKing, eBay, BatteryMart, RS in the UK and US, Platt, Mouser, thepartsdirect, DigiKey US and Austria, Battery Junction, BatteryBro, 18650 Battery Store, dhm-online.

**Project files read:** `topics/ROBOTPACK.md`, `topics/STARTER.md`, `OPEN-HARDWARE.md`, `joint/outside/PARTS.md`, `architecture/prices.csv`, and the price lines of `ARCHITECTURE.md`, `topics/PACKAGE.md`, `topics/SUPPLY.md`, `topics/SHORT.md`, `topics/LEGRATIO.md`, `FLEET.md`. `BUY-OR-BUILD.md`, named in the task, does not exist.
