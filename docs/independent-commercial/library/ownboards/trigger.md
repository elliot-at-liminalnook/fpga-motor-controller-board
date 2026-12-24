# When to stop buying and make our own drive board

> **Corrected later.** Where this page differs from [REPORT](REPORT.md) and [SECOND](SECOND.md), those two are right.

**Keep buying today. No trigger below has fired, because none has been measured.** Two results could soon lead to a changed open board: a reset stop that cannot be made to work, or a finger drive too noisy for work worth about $100,000 to you. No simulation so far shows a need for Revision E's power stage.

*2026-12-23. Reading and hand sums only. Nothing was built, run, ordered or measured. Project numbers are simulation or estimates.*

**Words.** *Changed copy:* our own board, edited from the maker's open files. *Revision E:* our own full design, on paper. *Small fix:* a change that needs no new drive board. *Reset stop:* pulling the drive's reset pin low from outside. *Gates:* the control pins of the power transistors; gates off means no torque.

## The triggers

A trigger fires only if **all four** hold (the first, second and fourth follow [SCHEDULE](../../topics/SCHEDULE.md), "Start custom work only if"):

1. The limit is passed.
2. The small fix is tried and also fails.
3. It repeats on a second board, and for a joint fault on an arm-size joint.
4. No drive on sale meets that one number.

**A failed safety test still stops use of that drive at once.** The four conditions decide only whether to design a board.

| # | Measure | Fires at | Small fix first | If it still fails | Expected now |
|---|---|---|---|---|---|
| **T1** | Reset stop on a frozen x1: time from switch closing to all gates off | Any pull that misses or takes **over 1 ms**. Over 100 µs: find out why, but do not design a board | 47 Ω switch; a filtered transistor at the drive; then test whether the supply cut alone is enough | **x1 copy** with the stop circuit | 15 µs, worst 61–73 µs |
| **T2** | c1 slow current noise at gain 40, on two recordings | **Over 11.5 mA per phase** for mixed finger work, **8 mA** for one-gram steps, and gentle fingertips worth **$100,000 or more** | Faster motor winding; then a quiet bought finger drive | **c1 copy** with resistors in the motor leads | 3 to 11 mA |
| **T3** | Bad runs with wrong current readings, moteus with a sum check and second sensors | **Over 10 of 40**, while Revision E has **under 5 of 40** and few false stops | A small sensor board beside the moteus | Revision E's **monitor and sensors**, not first its power stage | About 2 of 40 |
| **T4** | Processor cycles until the new voltage is written, all needed checks on | **Over 5,100** at 15 kHz | Do the checks after the write; run at 15 kHz | Another processor: other bought drive, then Revision E. **A copy does not help** | 4,344 to 4,415 |
| **T5** | Wait for 11 bought x1 from any seller | **Over 57 weeks**, and the board's chips can be bought | Spares; a second drive with other chips | x1 copy | Listed as in stock |
| **T6** | Written quote for tested boards | **$95 or less each at 500**, for the x1 copy with a stop input | None | x1 copy | $116, our model |

- **T1 and T2 are the only ones to test soon.** Both use one bought board and no motor.
- **T6 cannot fire for one robot.** See finding 6.
- **Heat is not on the list.** A copy keeps the same transistors, and Revision E has no continuous rating (finding 7).
- **T4's 5,100 is our choice:** 5,667 cycles minus 10%. T1's 1 ms is the limit already in [MEASURE](../../MEASURE.md).

**Two answers from the owner count as triggers too:**

- **What an hour of design is worth.** If it is worth about **$13 or more to you**, instead of costing you, a copy or Revision E draws level on average ([SHAKE](../../topics/SHAKE.md), line 336). Then designing is a fair choice with no failed test.
- **How sure you are that you will need custom.** Starting Revision E now saves time only above **90%**. Our model says 20 to 25%.

## Which board cures which problem

| Problem | Changed copy | Revision E |
|---|---|---|
| Reset stop fails | Yes, on paper | Its cutoff is not built |
| Driver chip failed or transistor shorted | **No** | **No.** Both need the brake and supply cut |
| Noisy finger current | Yes, in simulation | Yes, in simulation, at more hours |
| Wrong current readings | No | Yes, but its monitor stopped 7 of 14 healthy machines |
| Too little computing time | **No**, same processor | Not shown. Its busy case already misses its deadline |
| Processor shortage | **No**, same processor | Partly, see finding 5 |
| Extra hours to a tested arm | about 900 | about 2,500 |

**Rule of choice:** if the fault sits in a connector, a resistor or a stop input, make a copy. If it sits in the processor or needs an independent second chip, first try a board beside a bought drive, then Revision E.

## What this would change in our design

1. **Use two limits for the reset stop.** 100 µs means "not as we modelled". 1 ms or a miss means "not good enough".
2. **Pull reset 3,000 times, not 100.** A script can do it on a bare board in under an hour.
3. **Say that the c1 noise test alone does not decide the finger copy.** The motor winding comes first.
4. **Correct the $124 quote** in BUILDOPEN. It is for an unchanged copy, which gives us nothing new.
5. **Recheck Revision E's parts.** Two of its key chips showed no stock today.

## Findings

### 1. The 100 µs limit marks a surprise, not a need

- **Claim:** a stop ten times slower would still be good enough.
- **Value, by hand:** 100 µs adds 0.025 rad/s to a falling heavy joint. At 0.4 m that is 0.010 m/s, or 0.3 mm in a 32 ms brake time. At 1 ms it is 0.25 rad/s, 0.10 m/s and 3.2 mm. Our usual travel limit is 25 mm.
- **It also fits the order of events:** the supply cut waits at least 3 ms after reset.
- **Source:** [RESETSTOP](../../topics/RESETSTOP.md), top and "Settle it on a bench first"; [blind check](../blind/stm32-reset-COMPARE.md) for 73 µs. The driver chip's input table gives the pull-down as 100 kΩ typical with no limits, and 5 µA of leakage ([TI DRV8353](https://www.ti.com/lit/ds/symlink/drv8353.pdf), logic-level inputs table; local copy opened).
- **Type:** our simulation, estimate, maker's specification. **Confidence:** medium. The speed figure is for our heavy joint and ignores speeding up while the brake closes.
- **Affects:** `topics/RESETSTOP.md`, `library/debates/drive-bought-or-copy-VERDICT.md`.

### 2. One hundred clean pulls prove too little

- **Claim:** 0 misses in 100 still allows a 3% miss rate. 0 in 3,000 allows 0.1%.
- **Value:** upper limit at 95% confidence = 3 ÷ n. So 3 ÷ 100 = 3%, and 3 ÷ 3,000 = 0.1%.
- **Time:** the drive answers 24 to 27 ms after its program starts, plus 1 to 8 ms for the pin. At one pull a second, 3,000 pulls take 50 minutes.
- **Source:** [Eypasch, BMJ 1995](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668), rule for n above 30; RESETSTOP, rule 1.
- **Limit:** this covers one board on one day. Two good boards still allow 1 − √0.05 = 78% bad ones. So test every board once at fitting.
- **Type:** published method, estimate. **Confidence:** high for the sum. That 0.1% is enough is our choice.
- **Affects:** `MEASURE.md:115`, which plans 20 pulls.

### 3. The c1 noise limit is a money limit, and cheaper cures come first

- **Claim:** a revised finger board pays only above 11.5 mA (mixed work) or 8 mA (one-gram steps), at fingertips worth $100,000. At $50,000 it never pays.
- **Formula:** √(slow² + (fast ÷ 9.7)²), slow meaning below 300 Hz.
- **Expected, by hand:** low √(3² + (14 ÷ 9.7)²) = 3.3 mA. High √(10² + (48 ÷ 9.7)²) = 11.2 mA. The extreme case, 13 mA slow, gives 13.9 mA. **So the trigger probably stays quiet, but paper cannot settle it.**
- **Cheaper cure:** a motor with about half the torque per ampere covers up to about 10 mA at no extra cost if the motor is not bought. Untested. Above that, an ODrive Micro is the next purchase to try. Its firmware is closed.
- **Source:** [SHAKE](../../topics/SHAKE.md), step 1; [c1 noise comparison](../blind/c1-noise-COMPARE.md); [quiet drive option](../followup/quiet-drive-option.md).
- **Type:** our simulation and estimate. **Confidence:** low on the limit, since the dollar value is the owner's. Medium on the order of cures.
- **If your design time is free,** the value falls to roughly $25,000 ([WHERE-CUSTOM](../../WHERE-CUSTOM.md)). No noise limit was worked out for that case.
- **Affects:** `RECOMMENDATION.md:14`, `topics/FORK.md:222`.

### 4. Wrong current readings are Revision E's best case, and its power stage is not the reason

- **Claim:** Revision E had fewer bad runs, 20 against 66 of 640. For current sensors it was 0 against 26 of 40.
- **But:** a cutoff that needs its own circuit helped in 15 runs and hurt in 13. The gain came from the monitor and its readings.
- **But:** that monitor stopped 7 of 14 healthy machines, and both drives were scored with quiet readings (0.04 A). Its own stage is estimated at 0.104 A.
- **False stops need more runs.** "At most 1 of 14", the limit in our earlier verdict, still allows a true rate near 30% (exact limit, 95%). Ask for **0 of 60**, which allows 3 ÷ 60 = 5%.
- **Source:** [REVEINJOINT](../../topics/REVEINJOINT.md); [final verdict](../debates/drive-bought-or-reve-FINAL.md); [electronics report](../evboard/REPORT.md).
- **Type:** our simulation. **Confidence:** medium for the direction, low for the counts (8 machines).
- **Affects:** `library/debates/drive-bought-or-reve-FINAL.md`.

### 5. A chip shortage does not favour our own board

- **Claim:** waiting for bought boards beats a copy unless the wait is longer than the copy takes.
- **Value:** a tested arm takes 46 months with a copy and 33 with moteus. 13 months × 4.35 = **57 weeks**. For the first moving joint, 10 − 3 = 7 months, about 30 weeks. For Revision E, 70 − 33 = 37 months, about 161 weeks.
- **Stock read today, DigiKey's UK site only:**

| Part | Used in | In stock | Next | Maker's lead time |
|---|---|---:|---|---:|
| [STM32G474CEU6](https://www.digikey.co.uk/en/products/detail/stmicroelectronics/STM32G474CEU6/10326774) | every moteus we checked, and any copy | 0 | no date | 52 weeks |
| [DRV8353SRTAR](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV8353SRTAR/10448389) | x1 and its copy | 0 | 2,000 on 2027-10-28 | 26 weeks |
| [STM32H743ZIT6](https://www.digikey.co.uk/en/products/detail/stmicroelectronics/STM32H743ZIT6/7809238) | Revision E | 8,230 | – | 52 weeks |
| [EPC2361](https://www.digikey.co.uk/en/products/detail/epc/EPC2361/26772295) | Revision E power stage | **0** | 3,000 on 2027-03-03 | 16 weeks |
| [ICE40UP5K-SG48I](https://www.digikey.co.uk/en/products/detail/lattice-semiconductor-corporation/ICE40UP5K-SG48I/9563352) | Revision E monitor | **0** | 1,931 on 2027-01-04 | 40 weeks |
| [LMG1205YFXR](https://www.digikey.co.uk/en/products/detail/texas-instruments/LMG1205YFXR/7173738) | Revision E gate driver | 2,324 | – | 26 weeks |

- **So a copy is blocked by the same chips as the bought board.** A shop may still hold finished boards: stored pages list 220 x1, undated ([prices](../cost/prices.md)).
- **Type:** distributor listing, estimate for the months. **Confidence:** high that the pages said this today, low as a picture of the whole market. One distributor is one source.
- **Affects:** `topics/SUPPLY.md`, `docs/rev-e/SOURCING.md:14-15`.

### 6. Price cannot justify a copy for one robot

- **Break-even price** = shop price − setup cost ÷ number of boards.

| Boards | Unchanged copy, setup $15,500 | Copy with a stop input, $30,000 | Only cash counted, $2,500 |
|---:|---:|---:|---:|
| 24 | 165 − 646 = below zero | below zero | 165 − 104 = $61 |
| 100 | 155 − 155 = **$0** | below zero | 155 − 25 = $130 |
| 500 | 155 − 31 = **$124** | 155 − 60 = **$95** | 155 − 5 = $150 |

- Our middle cost for an x1 copy is $174 at 30 boards, $135 at 100 and $116 at 500. So the copy with a stop input needs about 30,000 ÷ (155 − 116) = **770 boards**.
- The shop price would have to reach about $174 + 30,000 ÷ 24 = **$1,424** before 24 copies paid.
- **Revision E never wins on price as costed:** $269 for a heavy drive against $197 for an x1 with its fan.
- **Source:** [BUILDOPEN](../../topics/BUILDOPEN.md), all tables; [price check](../blind/drive-price-COMPARE.md).
- **Type:** estimate. **Confidence:** high for "not one robot", low for each cost. The model missed real prices by up to 2.5 times.
- **Affects:** `topics/BUILDOPEN.md:158`.

### 7. Heat points to a bigger bought drive, not to our board

- **Claim:** the x1 with its fan holds about 28 to 36 A at a standstill in 40 °C air. A deep crouch needs about 32 A and a one-leg stand about 35 A.
- **Why it is no trigger:** a copy keeps the same transistors. Revision E's gate V3 still says it has no continuous or repeated peak rating.
- **Next step if a real x1 falls short:** more cooling, a lighter load or a larger drive. The ODrive Pro is listed at 70 A with a fan, but its firmware is closed.
- **Source:** [drive heat](../followup/drive-heat-again.md); [Revision E gates](../../../rev-e/VERIFICATION.md), V3; [our drive table](../../../rev-e/COMMERCIAL.md).
- **Type:** estimate, maker's claim. **Confidence:** medium.
- **Affects:** `RECOMMENDATION.md`, no change of advice.

### 8. Our own checks nearly fill the processor, and a copy has the same one

- **Claim:** at 20 kHz a healthy step with all rules takes 4,561 to 4,566 cycles against a deadline of 4,250. At 15 kHz the deadline is 170,000,000 ÷ 15,000 ÷ 2 = 5,667.
- **Estimated voltage write:** 4,554 − 210 = 4,344 to 4,554 − 139 = 4,415 cycles. At 15 kHz about 1,250 remain.
- **Revision E is not a proven escape.** Its processor misses its own deadline in the busy case, by 87 to 1,958 clocks across three designs tried. It runs a faster 60 kHz loop, so this is not a like-for-like race.
- **Source:** [patches](../patches/SECOND.md); [patch reviews](../patches/REVIEW.md); [Revision E schedule](../../../rev-e/SCHEDULING.md), first table.
- **Type:** maker's code in an emulator, hand estimate. **Confidence:** medium. The write has never been logged.
- **Affects:** `topics/PACKAGE.md`, `topics/WEAKOUT.md`.

### 9. Evidence against our advice to buy

- **Waiting has a price.** If custom proves necessary, starting with moteus costs about 6 months. If not, it saves about 55. Break-even: 55 ÷ (55 + 6) = **90%**. *Estimate, [SCHEDULE](../../topics/SCHEDULE.md).*
- **A first copy can work.** One builder's moteus-based board "worked on the first try", on its [project page](https://hackaday.io/project/195374-m-u-l-e-t-motion-controller). It ran a changed fork of the firmware, and its 100 A and 1,500 W are marked "to be further tested". *User report; one success, and successes get published more.*
- **Bought boards can carry design faults.** The maker reported that n1 firmware before 1.1 drove the transistors too hard, mostly a problem at 36 V or more with poor motor-wire joints ([maker's post](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/)). Our full battery is 37.8 V. It was cured in firmware, with refunds or replacements for damaged boards. A copy made earlier would have carried the same fault, without that offer. *Vendor statement; high confidence.*
- **We set no failure-count trigger.** No failure rate has been published for any of these boards that we found, so a number would be invented.

## Contradictions with our pages

| File and line | It says | The evidence says |
|---|---|---|
| `topics/RESETSTOP.md:166`, `MEASURE.md:114` | Pass within 100 µs; pass within 1 ms | Two limits for one test. Use both, as in finding 1 |
| `MEASURE.md:115` | 20 pulls | 0 of 20 allows up to 14% misses. Use 3,000 on a bare board |
| `topics/BUILDOPEN.md:158` | A quote below $124 would repay the setup | True for an unchanged copy. With a stop input it is about $95 |
| `RECOMMENDATION.md:13` | If reset fails, you need a drive with a proper stop input | Not yet. Try the small fix and the supply cut first, as the [verdicts](../debates/drive-bought-or-reve-FINAL.md) say |
| `library/debates/drive-bought-or-copy-FINAL.md:42` | Let the noise test decide the finger copy | It decides only together with the fingertip's value, and after the motor winding |
| `topics/FORK.md:220` | A copy is justified if debug pin 2 is not reset | A wire to the board's own reset capacitor may be the smaller fix. Not checked on the layout |
| `docs/rev-e/SOURCING.md:14-15` | EPC2361 32,196 and ICE40UP5K 1,266, from indexed DigiKey pages | DigiKey's UK page showed 0 of each today. Different site and date, so recheck both |
| `WHERE-CUSTOM.md:16` | A firmware rule cannot see a dead current sensor | Already found by our judges: a sum check should, by hand formula |

## What remains unknown

- **Every trigger's real value.** No board has been tested.
- **How far a joint may move after a fault.** The owner has not said. It matters: weak wrong voltages turned the joint up to 86 mm further along its path on moteus and 8 mm on Revision E (one reviewer's small sample). An allowance between those two would favour Revision E.
- **What gentle fingertips are worth to the owner.** T2 has no meaning without it.
- **How likely a need must be before starting a copy now.** SCHEDULE gives 90% for Revision E only.
- **Whether a script can freeze and reset a drive 3,000 times** without wear or damaged settings.
- **Live moteus stock.** The shop refused our reading twice today.
- **Other people's triggers.** One web search for build reports of moteus-based boards found no published rule for when to stop buying. That is a thin search, not proof.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card 1. Does reset stop a frozen x1 every time? (T1)**
- **Why:** it is the only near-term reason for an x1 copy.
- **Method:** bare board, no motor, current-limited supply, power off to check pin 2 with a meter. Freeze the program, pull reset, record all gates. 100 pulls by hand on a scope, then 3,000 by script with a timer that flags anything over 100 µs. Repeat on a second board.
- **Expected by hand:** 14.9 µs with a 100 Ω switch, 0 misses.
- **Changes our minds:** one miss or one stop over 1 ms that survives the small fix, on both boards.
- **Load, priority:** hardware, high. Someone with debug-probe experience should be present.

**Card 2. Is the c1 quiet enough? (T2)**
- **Why:** it is the only near-term reason for a c1 copy.
- **Method:** [First joint, part A](../../topics/FIRSTJOINT.md#checklist-for-a-beginner-in-order), no motor, gain 20 then 40, two recordings in different places.
- **Expected by hand:** 3.3 to 11.2 mA at gain 40.
- **Changes our minds:** over 11.5 mA twice, with fingertips worth $100,000 or more, and a faster winding that does not cure it.
- **Load, priority:** hardware, $298 and 12 h, high if gentle fingers matter.

**Card 3. What does each layer add on wrong current readings? (T3)**
- **Why:** it is Revision E's strongest case.
- **Method:** 40 faults on fresh machines at each board's own noise: moteus; with a 6 A and an 8 A sum check; with second sensors; and Revision E with a repaired monitor at 0.104 A. Add 60 healthy machines for each.
- **Expected by hand:** 26, then 8 to 12, then about 2 bad runs of 40.
- **Changes our minds:** moteus with second sensors above 10, Revision E under 5 with 0 of 60 false stops.
- **Load, priority:** heavy, high.

**Card 4. When is the new voltage written? (T4)**
- **Why:** it shows whether the open processor has room for our checks.
- **Method:** log the write in the emulator, rules on and off, at 15 and 20 kHz. Later, repeat with a timer pin on a bare board.
- **Expected by hand:** 4,344 to 4,415 cycles with rules on.
- **Changes our minds:** over 5,100 at 15 kHz with the checks already moved after the write.
- **Load, priority:** light, medium.

**Card 5. At what chance of need should a copy start now?**
- **Why:** our 90% figure covers Revision E, not a copy.
- **Method:** run the schedule model with the need forced on and off, for the copy.
- **Expected by hand:** below 90%. A copy costs 13 extra months when it was not needed, against 37 for Revision E.
- **Changes our minds:** a break-even below our 20 to 25% estimate.
- **Load, priority:** light, medium.

## Sources

**Project pages opened, in whole or in the parts named:** BUILDOPEN, FORK, OPEN-HARDWARE, WHERE-CUSTOM and two of the three drive-or-copy verdicts (first and final). RECOMMENDATION, MEASURE, RESETSTOP, QUIETHW, SUPPLY, SCHEDULE and `studies/schedule/params.csv` (most of each). SHAKE step 1 and search results; FIRSTJOINT verdict rules; REVEINJOINT, CURRENTCHECK, WEAKOUT and VIRTUALJOINT (first parts). The final and second drive-or-Revision-E verdicts. Library pages on patches, field, open drives, electronics, prices, heat, quiet drives and blind checks. Revision E's handover, VERIFICATION, SCHEDULING, SOURCING and COMMERCIAL (parts).

**Outside sources opened today:**

| Source | What was read |
|---|---|
| Six DigiKey UK product pages, linked in finding 5 | Stock, next delivery, lead time. Read through a page-reading tool |
| DigiKey UK, [STM32F405RGT6](https://www.digikey.co.uk/en/products/detail/stmicroelectronics/STM32F405RGT6/2754208) | 37,900 in stock, 52 weeks. The processor of the open VESC 6 board, our second source |
| DigiKey Mexico, STM32G474CEU6 | 0 in stock, 52 weeks. Same distributor, so not a second source |
| [BMJ 1995 article](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668) | The 3 ÷ n rule and its limit |
| TI DRV8353 data sheet, local copy | Logic input table |
| [moteus releases](https://github.com/mjbots/moteus/releases), first page | 1.1.2 restored the n1 gate setting; 1.2.1 is the newest |
| [Maker's n1 post](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) | Cause, conditions and remedy |
| [Maker's ratings post](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/) | x1 25 and 62 A at 24 V; no air temperature given |
| [Moteus-based board, project page](https://hackaday.io/project/195374-m-u-l-e-t-motion-controller) | First-try report, firmware fork, untested ratings |
| [Open VESC 6 board](https://github.com/craigg96/VESC6_OPEN_HARDWARE) | MIT licence, bench and e-bike use claimed |

**Could not open:** the maker's x1 and c1 shop pages (too many requests), DigiKey's US pages (refused), and a robot paper on arXiv that arrived as unreadable data. The c1's driver chip page led to a different part, so its stock is unverified.
