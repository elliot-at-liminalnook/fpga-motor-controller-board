# Sourcing risks for Rev A

**Hold procurement.** This is a spot check on December 12, 2026 of
indexed distributor listings, some months old. Quantities are historical
snapshots. There is no inventory reservation, quoted lead time or guarantee
of authorized stock at build time. The table covers selected at-risk items.
Use [the full BOM](BOM.md) for pricing and [external hardware](EXTERNAL.md)
for the brake and precharge parts.

## First decisions

1. Obtain confirmed stock of fourteen TDK B40910A0107M100 per assembly.
   An alternative must match the land pattern and vibration support. Recheck
   ESR, allowable ripple including interleaving, temperature, lifetime,
   surge and worst-case effective bus capacitance.
2. Qualify the six INA240A1PWR amplifiers and single TI SN74LVC1G02DBVR.
   The suffix, gain, package, switching behavior and manufacturer matter.
   A similar listing from a different maker cannot prove TI availability.
3. For 100 boards, six shunts per board require 600 before attrition.
   The two listings below cover 46 and 391 sets separately. Confirm
   actual cut-tape or re-reel availability or verify an alternative's power, drift, Kelvin geometry, pulse
   behavior and current calibration before changing the BOM.
4. Confirm all remaining lines, the module and both mating heights,
   assembly spares, handling and delivered cost before release. No
   substitute is pre-approved.

## Selected exact order codes

The quantity link identifies the listing. Age is the search index's reported
crawl age. Sets use a single listing and exclude attrition and order multiples.
Zero indicates the named listing had no stock in that snapshot.

| BOM line | Order code | Each board | Listed stock | Index age | Whole sets |
|---:|---|---:|---:|---|---:|
| 2 | IPB027N10N5ATMA1 | 16 | [4,087](https://www.digikey.com/en/products/detail/infineon-technologies/IPB027N10N5ATMA1/IPB027N10N5ATMA1CT-ND/5213949) | 3 months | 255 |
| 3 | CSS2H-2512R-L500F | 6 | [278](https://www.digikey.com/en/products/detail/bourns-inc/CSS2H-2512R-L500F/6023753) | 3 months | 46 |
| 3 | CSS2H-2512R-L500F | 6 | [2,348](https://www.newark.com/bourns/css2h-2512r-l500f/curr-sense-res-smd-500-ohm-6w/dp/34AK1558) | 2 weeks | 391 |
| 7 | B40910A0107M100 | 14 | [16](https://www.digikey.com/en/products/detail/tdk/B40910A0107M100/26860487) | 3 months | 1 |
| 7 | B40910A0107M100 | 14 | [0](https://www.mouser.com/en/ProductDetail/TDK/B40910A0107M100) | last month | 0 |
| 8 | DRV8353RSRGZR | 2 | [2,267](https://www.digikey.com/en/products/detail/texas-instruments/DRV8353RSRGZR/9692628) | 3 months | 1133 |
| 21 | INA240A1PWR | 6 | [0](https://www.mouser.com/en/ProductDetail/Texas-Instruments/INA240A1PWR) | 2 months | 0 |
| 30 | B57330V2103F260 | 2 | [30,076](https://www.digikey.com/en/products/detail/tdk/B57330V2103F260/4360615) | 2 months | 15038 |
| 31 | ADS7038IRTER | 4 | [1,776](https://www.digikey.com/en/products/detail/texas-instruments/ADS7038IRTER/11502258) | 2 months | 444 |
| 34 | RC0603FR-0718K7L | 2 | [2,389](https://www.newark.com/yageo/rc0603fr-0718k7l/chip-res-smd-18k7-1-100mw/dp/49AK1899) | 2 months | 1194 |
| 39 | SN74LVC1G74DCTR | 2 | [15,525](https://www.mouser.com/en/ProductDetail/Texas-Instruments/SN74LVC1G74DCTR) | 2 months | 7762 |
| 51 | M20-9990245 | 1 | [64,815](https://www.digikey.com/en/products/detail/harwin-inc/M20-9990245/3728225) | 3 months | 64815 |
| 52 | ESD2CAN24DBZRQ1 | 1 | [207,100](https://www.digikey.com/en/products/detail/texas-instruments/ESD2CAN24DBZRQ1/16982061) | 2 months | 207100 |
| 54 | RC0603FR-0747K5L | 2 | [10,848](https://www.newark.com/yageo/rc0603fr-0747k5l/res-47k5-1-0-1w-0603-thick-film/dp/82AH8167) | last month | 5424 |
| 59 | LM5164DDAR | 1 | [678](https://www.mouser.com/en/ProductDetail/Texas-Instruments/LM5164DDAR) | 2 months | 678 |
| 61 | SRR1208-680YL | 1 | [4,980](https://www.digikey.com/en/products/detail/bourns-inc/SRR1208-680YL/2352896) | 5 months | 4980 |
| 72 | SRP7028A-6R8M | 1 | [8,537](https://www.digikey.com/en/products/detail/bourns-inc/SRP7028A-6R8M/4876650) | 2 months | 8537 |
| 82 | M20-9990645 | 1 | [9,182](https://www.digikey.com/en/products/detail/harwin-inc/M20-9990645/3728233) | 3 months | 9182 |
| 83 | SN74LVC1G02DBVR | 1 | [0](https://www.mouser.com/en/ProductDetail/Texas-Instruments/SN74LVC1G02DBVR) | 2 months | 0 |
| 84 | BAS16LT1G | 1 | [947,161](https://www.digikey.com/en/products/detail/onsemi/BAS16LT1G/918302) | 3 weeks | 947161 |
| 95 | RT0603BRD0711KL | 4 | [4,780](https://www.newark.com/yageo/rt0603brd0711kl/chip-res-smd-11k-0-1-100mw/dp/59AK4428) | 2 weeks | 1195 |
| 119 | RC0603FR-0733KL | 1 | [107,740](https://www.newark.com/yageo/rc0603fr-0733kl/res-thick-film-33k-1-0-1w-0603/dp/98K7395) | last month | 107740 |
| 124 | RC0603FR-0722KL | 2 | [1,981](https://www.newark.com/yageo/rc0603fr-0722kl/res-22k-0-1w-75v-thick-film-0603/dp/51AM7194) | 2 weeks | 990 |
| 129 | SPC02SYAN | 1 | [1,089,822](https://www.digikey.com/en/products/detail/sullins-connector-solutions/SPC02SYAN/76375) | 2 months | 1089822 |

## Reels and single-board quantities

- The second Bourns listing shows cut tape and re-reel stock. The full
  reel showed backorder. Even the unchanged manufacturer code requires
  checking the assembler's feeder, leader and spare requirements.
- The TDK listing at DigiKey would leave only two spares after a single
  assembly. [Newark](https://www.newark.com/tdk/b40910a0107m100/hybrid-poly-cap-100uf-80v-smd/dp/92AM0443)
  showed delivery starting April 16, 2027 in a three-month-old snapshot.
  Confirm all fourteen capacitors before committing to this footprint.
- [TI's package list, p. 19](https://www.ti.com/lit/ds/symlink/sn74lvc1g02.pdf#page=19)
  identifies SN74LVC1G02DBVT as a 250-piece small reel in the same five-pin
  DBV package as the 3,000-piece DBVR. Ask about this suffix if DBVR is
  unavailable. Require TI traceability and assembler review before approval.
- [TI's INA240 ordering table, p. 27](https://www.ti.com/lit/ds/symlink/ina240.pdf#page=27)
  lists INA240A1PWRG4 alongside INA240A1PWR as active 8-pin PW options
  on 2,000-piece reels. Both carry the I240A1 marking. Ask TI to confirm
  interchangeability and supply. Exclude obsolete tube stock and other
  gains. No alternate suffix has been included in the cost estimate.
