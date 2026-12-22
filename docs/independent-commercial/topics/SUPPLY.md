# Buying is cheaper at low volume, but the chip inside moteus is now short

**Development cost decides this, not supply risk.** We estimate that designing, prototyping and supporting our own motor card for five years costs about $690,000 and 5,500 hours. Dealing with supply trouble on a bought drive costs about $14,000 to $26,000, including spares. Buying stays cheaper until roughly 500 to 1,250 robots, even against an imagined leaner card. Against the project's card as costed it stays cheaper at any volume.

**The shortage looks real, and it reaches our first choice.** Every moteus board we checked uses the STM32G474CEU6 processor. On 2026-12-21 the distributor DigiKey showed none in stock and a **52-week** lead time, and ST's own shop was out of stock. We do not know how many chips or finished boards mjbots holds.

**So:** buy spare drives with the first order, ask mjbots about its chip stock, and test a second drive built on different chips. Keep robot code separate from drive commands. Do not buy CubeMars actuators until someone qualified has checked US sanctions.

## How sure is this?

- Everything was read on 2026-12-21. We contacted no seller and bought nothing.
- Dates, prices and quotes come from makers, sellers, governments, archived shop pages or trade press. Each fact carries its label in [facts.csv](../../../independent/commercial/studies/supply/facts.csv).
- Every cost, chance and delay is an **estimate**. Ranges are in [params.csv](../../../independent/commercial/studies/supply/params.csv).
- "Unknown" means we did not find it.

## 1. Who you would depend on

| Maker | Size and age | If they stop, can you carry on? | Evidence of change | Warranty |
|---|---|---|---|---|
| mjbots moteus | One address made 98% of commits in 12 months. First r4 in 2019 | **Best.** Firmware and board files are open, Apache-2.0 | Bus commands compatible since 2019, says the maker | 1 year |
| VESC | 32 commit addresses in 12 months | Good for firmware (GPL). It holds 23 board folders, most named after a maker. Current boards are not in the old public hardware files | Project team left its main hardware partner in 2025 † | unknown |
| Tinymovr | One address made 97% of commits | Firmware is GPL and there is a hardware folder. We did not check that it builds | Shop renamed Motionlayer. X5 and R5.4 sold out on the day we looked | unknown |
| ODrive | Size unknown | Weak. Public firmware covers the old v3 only: one commit in 12 months | v3.6 marked not for new designs by March 2023 | 1 year |
| Novanta | About 3,000 people, founded 1968 | No open firmware or board files found | Its annual report warns that some key parts have one source | unknown |
| maxon | About 3,200 people † | No open files found | About 6 months to place a last order †. EPOS4 is not a plug-in replacement for EPOS2 | unknown |
| Dynamixel | Size not found | Protocol library is public. Servo firmware not found | EX, DX, RX and PRO series discontinued | 1 year † |
| RobStride | Founded November 2023 | No firmware source found | Weekly firmware and quarterly hardware changes, reported in 2025 | unknown |
| CubeMars | Brand since 2018 of Sanrui, listed in Shenzhen in 2026 | No firmware source found | See the sanctions section | unknown |
| Feetech | Founded 2011 | No firmware source found | Not found | unknown |
| Damiao | Not found | No firmware source found | Not found | unknown |

† Read through a search index, not the page itself.

**Small and open can be safer than large and closed.** moteus depends heavily on one person, but anyone may build its boards. A large maker is less likely to vanish, but can still end a product, and then you must redesign around another.

We found no reliable distributor count for any maker, and no published end date for any current drive.

**Open does not mean trouble-free.** In August 2026 mjbots reported that an n1 gate setting had probably damaged many boards in use. It published the cause and invited owners to ask about refunds or replacements.

## 2. What prices and stock did

We read 113 archived shop pages from 2016 to 2026. Prices are for one unit.

| Product | Price over time | What it shows |
|---|---|---|
| moteus r4.11 | $104 (2022), $79 (2024), $59 (2025), **$94** (Sept 2026) | Up 59% between March and September 2026 |
| ODrive v3.6 | $119 (2019), $169 (Jan 2022), **$299** (Mar 2023) | Price rose 2.5 times as it was being retired |
| ODrive Pro, S1 | $229 and $149, unchanged since 2022 | Stable |
| Dynamixel XL330 | $19.90 (2021), $27.49 (2025) | Up 38% |
| Dynamixel XM430 | $239.90 (2018), $333.39 (2025) | Up 39% |
| CubeMars AK80-9 | $696 (2021), $480 (2025) | Down 31% |

**Stock:** all 33 moteus copies that showed stock said "in stock". Only five of them are from 2026, and those cover only the r4.11 and n1. We have no 2026 reading for the c1 or x1, and none at all for the new r5. Of 20 ODrive copies, 5 had some versions out. Gaps between readings would be missed. [All readings](../../../independent/commercial/studies/supply/history.json)

**End of life can be slow.** ODrive v3.6 was still partly on sale in November 2026, over three years after the warning.

## 3. Trade and sanctions

**CubeMars needs a compliance check before any US purchase.** On 15 January 2025 the US Treasury put Jiangxi Xintuo, "also known as T MOTOR", on its blocked list (the SDN list). It was still there on 2026-12-21. The parent company's prospectus says Xintuo is wholly owned, handled robot power sales, and began winding down that business from January 2025 (page 49). CubeMars is another brand of the same parent.

We did not find CubeMars itself on the list. Whether buying from it is allowed is a legal question we cannot answer.

**Tariffs move faster than designs.** The Congressional Research Service puts the average US tariff on Chinese goods at 39% in March 2025, 164% at its April peak, 34% in February 2026 and 36.5% in July 2026. An October 2026 order found that robotics imports threaten national security. It set no new duty, but asks for a progress report within 180 days.

A custom card is exposed too if its boards or parts come from China.

## 4. The chips inside

| Part | Used in | What we found on 2026-12-21 |
|---|---|---|
| STM32G474CEU6 processor | moteus c1, r4, n1, r5, x1 | DigiKey UK, Canada and Mexico: **0 in stock, 52 weeks**. ST's shop: out of stock |
| STM32G474VET6 processor | Revision C card study | DigiKey UK: 0 in stock, 52 weeks |
| DRV8353FS gate driver | moteus r4, n1 | DigiKey Canada: 827 in stock, 26 weeks |
| DRV8353S gate driver | moteus r5, x1, Revision C card study | DigiKey UK: 0 in stock, 26 weeks |
| Gowin FPGA module (Tang Primer 25K) | Earlier project boards | Retired by SparkFun and Core Electronics. The project's 10 December check found none at any seller it could read |

The c1 uses a third driver, the DRV8323, which we did not check. The three country sites are one distributor, so they count as one source. Its pages carry no date and refused our script, so we read them through a page-reading tool and stored no copy. [Readings and links](../../../independent/commercial/studies/supply/dist.csv). A search index showed other figures for the CEU6: 12 weeks at Future Electronics and 140 at Avnet for the reel version, both with no stock.

**The trade press agrees.** One October 2026 report puts ST processors at 52 weeks or more. It says TI's quoted 12–16 weeks are nearer six months, with some customers waiting a year and TI processors at 40 weeks or more.

**Would our own card escape?** A card built on the Revision C chips would share the problem. Revision E has no parts list yet, so it could avoid these chips. *Updated on 2026-12-22:* its newest simulations keep EPC2361 transistors and a TPS4811 branch driver, both still on hold. That is a real advantage of designing your own, but the new parts would need the same stock check. A drive buyer gets the same freedom only by switching drives.

**Our team is smaller than the vendors we worry about.** The project has one contributor and its first commit is dated 25 November 2026. If that person stops, nobody else knows the card.

## 5. Five-year cost

This assumes two 24-joint robots a year and engineering at $100 an hour. Drive prices are left out because the [architecture study](../ARCHITECTURE.md) covers them. We drew the inputs 20,000 times. "Middle" is the median, and 90% of draws fell in the range. The last column asks what happens if the chips inside are unavailable for a year.

| Choice | Middle cost | Range | Middle hours | Weeks to first drive | Average weeks blocked | Blocked by one 52-week shortage |
|---|---:|---:|---:|---:|---:|---:|
| Open drive, nothing prepared | $14,000 | $0–113,000 | 125 | 3 | 46 | 52 |
| **Open drive, 26 weeks of spares** | $20,000 | $4,000–117,000 | 122 | 3 | 5 | **26** |
| **Open drive, 52 weeks of spares** | $26,000 | $9,000–124,000 | 129 | 3 | 0 | **0** |
| Open drive, spares, common interface | $51,000 | $29,000–96,000 | 399 | 3 | 5 | 26 |
| Same, plus a second accepted drive | $84,000 | $60,000–118,000 | 703 | 3 | 0 | 0 |
| Closed drive, small maker | $14,000 | $0–127,000 | 129 | 3 | 46 | 52 |
| Closed drive, large maker | $8,000 | $0–99,000 | 68 | 3 | 42 | 52 |
| Chinese actuator with motor inside | $124,000 | $0–397,000 | 1,001 | 3 | 61 | 52 |
| Own card as planned | $687,000 | $432,000–1,041,000 | 5,494 | 91 | 103 | 52 |
| Own card, alternates laid out, spares | $643,000 | $411,000–970,000 | 5,177 | 91 | 0 | 0 |

- **Weeks blocked** counts new builds and repairs over five years, and overlapping gaps are added. Robots already running should keep running, because we know of no online service they need.
- **Weeks to first drive** assumes stock for the bought drive, and one full-time engineer for ours. It leaves out testing the bought drive.
- **The zeros are conditional.** A second drive or an alternate part helps only if it uses different chips that you can actually buy.
- **Shortages hit both routes alike.** If a buyer faces the same chance and length of shortage as our card, the unprepared buyer loses 55 weeks and our card 61, at likely inputs.

**On supply trouble alone the gap is small.** At likely inputs it costs $20,000 for an open drive, $23,000 for a closed one from a small maker and $28,000 for our own card. A Chinese actuator with the motor inside costs **more** than our card, $69,000, because losing it means redesigning the joint. The other $450,000 of our card is design, upkeep and prototypes.

**How often would a seller have to fail?** To cost as much as our card, 11 times in five years for a closed drive (7–25 across the draws) and about 13 for an open one. With our card at its cheapest and the move at its dearest, two would do.

**An open design saves less than it seems.** After the seller is gone, you maintain it. We allow 150 hours a year. Even at 300, moving to another drive caps the cost, so open and closed end up close. What open really gives is a second way to keep building.

### When would our own card pay?

The project's card as costed is about $2,500 dearer per robot than moteus, so it never pays on price. Only an imagined lean version saves money: likely $369 per robot, with a range from a $661 loss to a $1,236 saving. This compares robots without a separate stop for each joint. With those stops the [architecture study](../ARCHITECTURE.md) finds $427.

| Robots in five years for the lean card to pay | Likely saving | Best-case saving |
|---|---:|---:|
| Neither side holds spares | 1,242 | 371 |
| Both hold 26 weeks of spares | 1,178 | 352 |
| Only the drive buyer holds 26 weeks | 525 | 263 |

At the worst-case saving it never pays, whoever holds spares. In the architecture study, 39% of draws had not repaid by 5,000 robots. Spares matter here because their cost grows with volume.

### How likely is losing a seller?

**We do not know.** The model uses about 10% a year for a small maker, counting closure and dropped products. That is judgment. Among 11 product lines we could date, we saw one maker's warning and one legal block, and **both products were still on sale afterwards**. Four Dynamixel series were discontinued, but we found no dates for them. So no yearly rate can be worked out from our sample.

## 6. What to do

1. **Hold spares.** For the first robot, buy three extra drives of each type with the first order. If you build regularly, 26 weeks of demand is about 24 drives, or $2,900 at two robots a year. That does not cover today's 52-week quote. For a drive you cannot replace, hold 52 weeks: about 48 drives, or $5,800.
2. **Ask before you commit:** chips and finished boards in stock, last-order notice, spare-part years, change notices and country of origin.
3. **Buy one sample of a second drive, with different chips.** Another STM32G474 board does not protect you. Fully accept it only when customers depend on delivery.
4. **Keep the common interface thin.** It should cover torque, speed and position commands in joint units, limits, measured values with times, fault states and a stop. On supply risk alone it repays about 120 hours over five years with a closed drive and 96 with an open one. Any more needs another reason, such as easier testing.
5. **Write one acceptance test** and run it on every drive and firmware update: step response, limits, heat, lost messages and frozen sensor.
6. **Freeze firmware.** Save the exact source, tools, settings and board files for every robot.
7. **Prefer separate motor and drive** where weight allows. Then losing the drive does not mean redesigning the joint.

**First choice on supply grounds is still moteus, if mjbots can show stock.** It has open boards and a long record of compatible commands. The new r5 is not a drop-in for the r4. It has a different bolt pattern and a 34 V limit instead of 44 V in the maker's table (its r5 announcement says 42). Settle that before buying spares.

**For Revision E:** supply risk alone does not justify custom hardware. If a card is built anyway, check stock before choosing its processor, lay out alternates from the start, and do not use the Tang module.

## What the review changed

An independent reviewer raised 12 objections. We checked each against the sources. All 12 were valid, and we changed two of the proposed fixes.

- **Wrong speaker.** We credited "delivered normally" for the STM32G474 to ST staff. An unidentified forum visitor wrote it. A test now checks who said each forum quote.
- **Missing evidence.** We had left out the 52-week figure for ST processors.
- **Built-in zeros.** Spares looked like a full cure because we capped a bought drive's gap at 26 weeks. The cap is now 52.
- **Corrected later: the lean card's saving.** It was $651 a robot, with 704 robots to pay. The architecture study then corrected its prices, and this model had not been run again. The saving is now $369 and the count 1,242. A test now compares both with the architecture study.
- **Withdrawn claim.** We had said supply risk hardly changes when custom pays. That compared unequal stocking and did not scale spares with volume.
- **Fix changed: upkeep.** The reviewer added 300 hours a year after losing an open seller, about $26,500. An owner would move to another drive instead, so the added cost is about $8,000.
- **Fix changed: lead time.** The reviewer used a figure for all ST processors. We found one for the exact part.

## Reproduce

From `independent/commercial`:

```
bin/light python3 -B studies/supply/model.py
bin/light python3 -B -m unittest tests.test_supply
```

To download again: `studies/supply/fetch.py`, `studies/supply/repos.py --clone` and `studies/supply/history.py --fetch`. The last takes about 25 minutes because it waits between pages. Results are in [results.json](../../../independent/commercial/studies/supply/results.json), commit counts in [repos.json](../../../independent/commercial/studies/supply/repos.json), shared chips in [shared_parts.csv](../../../independent/commercial/studies/supply/shared_parts.csv) and product lines in [lines.csv](../../../independent/commercial/studies/supply/lines.csv). Project facts come from commit `e77d0b5`, robot prices from `architecture/model.json`.

## What this does not show

- **Whether moteus boards can be bought today.** We read no live mjbots stock page and do not know its chip stock.
- Stored proof of the DigiKey figures, volume quotes or legal advice.
- A second drive that suits every joint. The community [VESC 6 board](../OPEN-HARDWARE.md#parts-at-risk-and-a-second-source) uses different main chips. In our [task study](../TASKS.md) VESC failed fine finger force, so count it as a second source for arms and legs only.
- That a published board can be built. The $21,000 for having one made is an estimate.
- What a delayed robot costs. At several hundred robots, that could outweigh everything here.
- Linked failures in the cost ranges. The draws treat events as independent. Only the 52-week column tests one shared shortage.
- The supply risk of the small safety card that both routes need.
