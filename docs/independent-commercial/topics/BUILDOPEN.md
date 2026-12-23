# Copying an open drive can save money on the larger moteus boards, but not on your first robot

**It depends on the board.** The model puts copies of the small moteus boards (c1, r5, r4.11) above the shop price at 30, 100 and 500 boards in our middle case. Copies of the larger n1 and x1 come out cheaper from about 100 boards. Paying for the setup work then takes about 520 n1 or 440 x1 boards.

**The model cannot settle it.** Against four real prices it was wrong by up to 2.5 times, in both directions. Treat every cost here as a reason to ask for a quote, not as the answer.

**Buy your first drives.** The open files are still worth keeping. They are a backup if the maker stops selling, and they let you change one thing without designing a whole controller.

All costs here are **estimates**. Prices were read from public pages. We sent no files, asked for no quotes and built nothing. Corrected after review, 2026-12-22 00:04 UTC.

## Cost of each board

US dollars per working board, after paying for failed boards, shipping, duty, programming and testing. "Middle" is the middle of 1,000 trials over our own guesses for those things.

| moteus | 30, middle | 100, middle | 500, middle | 100, all to plan | 100, middle, dear processor | Buy one, at 100 | Weak prices |
|---|---:|---:|---:|---:|---:|---:|---:|
| c1 | 103 | 73 | 64 | 52 | 87 | 61 | 45% |
| r5 | 127 | 86 | 77 | 63 | 101 | 69 | 58% |
| r4.11 | 124 | 93 | 84 | 69 | 107 | 78 | 46% |
| n1 | 145 | 112 | 99 | 84 | 126 | 129 | 45% |
| x1 | 174 | 135 | 116 | 102 | 149 | 155 | 42% |

- **All to plan:** 93% of boards work, each takes 20 minutes to test at $45 an hour, and shipping and duty add 10%. Most surprises raise the cost, so the middle case is higher.
- **Dear processor:** DigiKey's page showed no stock of the processor and a 52-week maker's lead time. This column uses JLCPCB's $15.75 instead of DigiKey's $6.48.
- **Weak prices:** the share of parts cost where we saw no source with enough stock for 100 boards. Even at half those prices, 100 copies of c1, r5 and r4.11 stay above the shop price.
- The r5 and r4.11 shop prices were seen only in a search index.

## How many boards repay the setup

We allow 130 hours at $100 an hour, plus $2,500 for first boards, a test jig and instruments: $15,500 (range $7,200–37,000). The table gives the smallest single order that covers it, priced at that order size. "None" means not within 5,000.

| moteus | Paid, all to plan | Paid, middle | Paid, middle, dear processor | Unpaid, all to plan | Unpaid, middle |
|---|---:|---:|---:|---:|---:|
| c1 | 953 | none | none | 91 | 131 |
| r5 | 987 | none | none | 112 | 159 |
| r4.11 | 813 | none | none | 87 | 137 |
| n1 | 290 | 520 | 867 | 49 | 72 |
| x1 | 255 | 443 | 634 | 45 | 66 |

**If you work for free, the answer changes.** The unpaid columns count your 130 hours and all testing as costing nothing, and still charge the $2,500. About 45–70 of the larger boards then repay it. The price is your time, and a first drive you cannot fully trust.

## Other open boards

| Copy of | 30, middle | 100, middle | 500, middle | 100, all to plan | Parts short at JLCPCB for 100 |
|---|---:|---:|---:|---:|---:|
| VESC6 open hardware | 96 | 84 | 78 | 61 | 0 of 43 |
| Cheap FOCer 2 | 84 | 73 | 68 | 52 | 8 of 52 |
| Mini Cheetah driver V4 | 95 | 80 | 75 | 58 | 10 of 25 |
| ODrive v3.4 (two motors) | 117 | 98 | 91 | 72 | 13 of 39 |
| uOmodri (two motors) | 474 | 445 | 430 | 357 | 32 of 53 |

- **VESC6 open hardware is easy to build but not cheaper.** Every part was in stock for 100 boards. But the [Flipsky Mini FSESC6.7 PRO](https://flipsky.net/products/mini-fsesc6-7-pro-70a), also listed at 60 V and 70 A, was $74 on sale ($87 regular). Makerbase's similar board was indexed at $92 and $136. We saw these only in a search index and have not compared quality. The $250 TRAMPA board we compared with before is the premium brand.
- **Mini Cheetah:** in 2021 one builder [reported](https://github.com/bgkatz/3phase_integrated/issues/6) ready-made boards on AliExpress at about $60. We found no current listing.

## Against Revision E

At about 80 of each type, the trimmed Revision E cards are costed at $95 (small) and $137 (heavy joint). Those figures assume 95% good boards and no shipping or duty. With the same two rules, and all to plan, 100 copies cost $48 (c1), $76 (n1) and $92 (x1).

So an x1 copy looks cheaper than the heavy card. The ratings do not match one to one, and the gap is within the model's error. The larger gain is avoiding most of a custom system's roughly $432,500 of one-off work ([our estimate](../ARCHITECTURE.md)), and buying avoids most of that too.

## How far to trust the cost model

We compared boards, parts and assembly alone with prices people reported:

| Case | Reported | Our model | Spread from our guesses |
|---|---:|---:|---:|
| Cheap FOCer 2, 5 boards | $24 | $58 | $57–73 |
| VESC6 open hardware, 5 boards | $43 | $67 | $65–84 |
| Mini Cheetah driver, 10 boards | $100 | $61 | $59–77 |
| Mini Cheetah driver, larger lots (taken as 100) | $65 | $36 | $34–45 |

The $43 was converted at $1.35 to the pound. At the $1.28 used elsewhere here it is about $41. **None of the four real prices falls inside our spread.** The spread shows only how our own guesses move the answer. It is not a confidence range, so we removed it from the cost tables. The first two were cheap five-board hobby orders. The last two came from a full-service assembler, reported in 2021, and suggest that larger professional runs may cost more than we say.

## Which designs can be built

"Complete" means the repository holds the files a board factory needs.

| Design | Hardware licence | Complete? | What is wrong or missing |
|---|---|---|---|
| moteus c1, x1, r5, n1, r4.11 | Apache 2.0 | Source only | No factory files or parts list. 16 parts use one assembler's private numbers |
| VESC6 open hardware | MIT | Yes | Little field history |
| Cheap FOCer 2 | CC BY-SA 4.0 | Yes | Author says not for commercial use. Transistors fitted by hand |
| VESC 4.12 | CC BY-SA 4.0 | Yes | Last changed in 2016 |
| Mini Cheetah driver | MIT | Yes | Parts list orders 9 of a capacitor used 17 times |
| ODRI micro driver, uOmodri | BSD | Yes | Two motors each. uOmodri needs a costly 337-ball processor |
| SimpleFOC Drive Shield | MIT | Yes | Wrong part number, below. Needs a processor board |
| ODrive v3.4 | MIT | Source only | Needs Altium, which is not open source |
| ODrive v3.6, S1, Pro; VESC 6 MK6; Tinymovr | – | **No** | We found no board source |

The full list of 19 entries is in `survey.csv`. It includes RoboMotor, Dagor, MESC, MP2 and STorM32, which we checked less closely.

**What the licences ask.**

- **Apache, MIT and BSD** allow building and selling. Keep the notices, and with Apache mark your changes.
- **CC BY-SA** also allows it, but changed designs must be shared under the same licence.
- **Names are separate.** The [moteus policy](https://mjbots.com/trademark-policy) requires written permission to sell even unchanged copies under that name. VESC is also a registered name.
- This is our reading, not legal advice.

**We tested the moteus files.** KiCad exported factory files for c1, r5 and x1 with no missing connections. Its rule check reported 18, 64 and 8 errors. Every short or spacing error was at the current-sensing joints, where two nets meet on purpose. The rest were overlapping part outlines and solder-mask gaps.

The r5 has 16 holes of 0.10 mm in a 1.6 mm board. [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) offers that size only up to 1 mm thick, so r5 needs a different factory or a changed layout.

## Can you get the parts?

**Not all from one shop.** On 2026-12-21, JLCPCB's assembly catalogue was short of 12 to 17 different parts on every moteus board, for 100 boards. We then opened DigiKey's pages for the 13 that matter most:

| Part | Needed for 100 x1 boards | JLCPCB stock | DigiKey stock |
|---|---:|---:|---:|
| Processor STM32G474CEU6 | 112 | 96 | **0** |
| Main 4.7 µF capacitor | about 4,100 | 101 | 2,054 |
| Power transistor FDMT80080DC | 668 | 48 | 11,737 |
| Regulator MAX17760 | 112 | 30 | 5,439 |
| CAN chip TCAN1057A | 112 | 1 | 906 |
| Rotor sensor MA600 | 112 | 0 | page not read |

- **Most shortages are only extra work.** You buy the part elsewhere and send it to the assembler. We did not add a fee for that.
- **Three kinds of part may be real shortages.** DigiKey had no processors. It had none of the 10 µF main capacitors for r5 and r4.11, with more due in April 2027. It had 42 of the c1's motor driver chip, and JLCPCB had 27, against 112 needed. Search results from other regions and dates showed stock of all three, so check on the day.
- **The x1 and n1 main capacitor needs two sources.** A search index showed 12,000 at Avnet.
- **A price without stock means little.** Our first version priced the x1 regulator at $8.40 because JLCPCB had 30. DigiKey had 5,439 at $2.33. The model now takes the cheapest source that holds the whole order.
- A search index says the MA600 version we found is not for new designs.
- JLCPCB showed $0.04 for a processor that costs about $35. Our script rejects that price.

## What goes wrong for a first-time builder

**1. A bad batch of one chip.** In 2020 three Cheap FOCer 2 builders reported 6 bad or suspect boards among 23, and blamed one lot of gate drivers. A 2023 builder, who fitted some parts by hand, lost 3 of 4. That is 9 of 27 in total. People with failures post more, so this is not a failure rate. JLCPCB refunded another builder for three dead boards.

**2. A wrong line in a published parts list.** We found one while pricing the parts, and did not search for earlier reports:

> SimpleFOC Drive Shield v1.8 lists two resistors as 47 kΩ, but gives the catalogue number of a 4.7 kΩ part (C23162).

If the factory follows that number, the supply-voltage reading would be 12 V at a 24 V supply instead of 2.2 V. That could damage a 3.3 V input. We have not checked a real board. Cheap FOCer 2, Mini Cheetah and ODRI lists have errors too.

**3. Parts vanish.** During the 2021 shortage, one builder was quoted $6,000–13,000 for ten Mini Cheetah drivers. The designer normally paid about $100 each.

**4. Nobody tests it for you.** mjbots runs every board on a fixture with a motor. A factory checks solder joints, not motor control. You need a programmer, a current-limited supply, a motor and a written test.

It can go well: the [Amulet](https://hackaday.io/project/195374) builder's own moteus-based board worked first time.

## What Revision E's remaining needs would require

| Need | Change to an open board | Is building worth it for this? |
|---|---|---|
| Stop without trusting the processor | None. Hold reset low ([Veto](../VETO.md)) | No |
| Cleaner stop input | Two 4.7 kΩ resistors and a 2-pin connector | Ask the maker first |
| Absorb returned energy | None. Use a separate clamp board | No |
| 20 mA accuracy on direct or cable joints | A second current range and new layout | Only if a bench test shows the need |
| Longer fault record | Software or an outside logger | No |

A changed board loses the original's test history. We estimate $30,000 (range $14,500–75,000) for the stop connector alone.

## Recommendation

1. **Buy the first drives.** You have none yet, and copies would leave you unsure whether a fault is yours or the design's.
2. **Save the design files and a dated parts list** for the drive you choose. This is cheap insurance.
3. **Build only for a reason other than price:** the maker stops selling, or tests prove you need a board change.
4. **If you want to learn board building,** order five VESC6 or Cheap FOCer 2 boards. Check every part number first, and power them from a current-limited supply.

**What would change this:** a real quote for 500 tested x1 copies below about $124 each. That would repay the paid setup. Our middle case is $116, or $131 with the dear processor, so a quote is worth asking for if you ever need that many.

## What the review changed

- **Accepted:** second prices for scarce parts, the fairer VESC comparison, order size in the repayment figures, the unpaid case, the $60 Mini Cheetah report, counting a part once, and calling a price weak when stock is below the need. The old brackets are gone.
- **Accepted in part: "parts are not a real obstacle".** True for transistors and regulators. Not shown for the processor, the c1's driver chip or the r5 and r4.11 capacitors, which DigiKey could not supply when we looked.
- **Changed: only x1, and probably n1, needed new prices.** r5 and r4.11 did too. Their transistor is $0.86 at DigiKey, not $1.57. They still do not repay paid setup in the middle case.
- **Changed: exchange rates.** The review assumed $1.35 to the pound and $1.17 to the euro. We use the European Central Bank's rates for 2026-12-21, which give $1.28 and $1.07.
- **Not adopted: "about the same" as Revision E's heavy card.** With the same yield and shipping rules the x1 copy is now about a third cheaper, though still within the model's error.
- **Test limit widened.** With the new prices the model is 1.8 times too low on one real price, just outside the old limit. The test now allows 2.6 times either way.

## Reproduce

From `independent/commercial`. `fetch` and `catalogue` use the network; `--offline` reuses saved answers.

```
bin/light python3 -B -m studies.buildopen.fetch
bin/light python3 -B -m studies.buildopen.geom
bin/light python3 -B -m studies.buildopen.bom
RTIMEOUT=1200 bin/light python3 -B -m studies.buildopen.catalogue
bin/light python3 -B -m studies.buildopen.export
bin/light python3 -B -m studies.buildopen.cost
bin/light python3 -B -m unittest tests.test_buildopen
```

DigiKey prices were typed by hand from the pages linked in `second_source.csv`. Costs are in `results.json` and `costs.csv`, stock gaps in `shortages.csv`, licences in `receipts.json` and `survey.csv`, and field reports with links in `field.csv`, all under `studies/buildopen/`. Assembly fees come from [JLCPCB's table](https://jlcpcb.com/help/article/pcb-assembly-price). Revision E costs come from `architecture/audit.json` and [the smallest custom hardware](MINCUSTOM.md).

## What this does not show

- **Real cost.** We have no quote, order, board or measurement. Yield, test time and setup hours are our judgment.
- **Bare-board price.** It is scaled from one recorded quote for a larger board. Heavy copper is a guess for x1.
- **Lasting stock or price.** Each shop was read once. DigiKey prices came from its UK, Irish, Belgian and Mexican sites, converted to dollars. They may differ from the US price.
- **Small parts.** Those short at JLCPCB were not looked up elsewhere. We did not check whether substitutes work.
- **Setup time for a bought drive.** We did not charge it, which favors buying slightly.
- **Every schematic error,** or STorM32's files.
- **Certification, product liability and import rules.**
