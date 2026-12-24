# Review of the three own-boards pages

> **Corrected later.** Where this page differs from [REPORT](REPORT.md) and [SECOND](SECOND.md), those two are right.

*2026-12-23. An attack on [assembly](assembly.md), [testing](testing.md) and [trigger](trigger.md) by a reader who did not write them. Reading and hand sums only. Nothing was run, built or ordered. Project numbers are simulation or estimates.*

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Verdict

**The advice survives: buy the first drives, and test every board we make ourselves.** Most quoted numbers are on the cited pages, and nearly all the arithmetic is right. Six points need repair before anyone builds on them.

1. **trigger.md, finding 4 and T3, rest on a result our own page has withdrawn.** The [joint page](../../topics/REVEINJOINT.md) now says Revision E is no better than the repaired moteus. The old lead did not come back on new machines.
2. **testing.md, finding 13, has a simpler and stronger cure.** Add the three phase currents, which should make zero. No extra angles are needed. The maker's calibration already streams all three.
3. **testing.md, finding 8, leaves open a point that its own source answers.** A new processor obeys pin PB8 at reset. So a home-made moteus does need the boot-option step.
4. **trigger.md, T2, has the wrong shape.** The noise limit falls as fingertips become worth more. "$100,000 or more" with one fixed limit is wrong above $100,000.
5. **assembly.md treats failed boards as lost boards.** Both bad batches were at least partly repairable. The capacitor fault also has a fix that is already in the x1 and c1 files.
6. **The two test pages missed a warning in the maker's own change log.** Some units show a false step in one phase's current reading. The x1 is on the list.

**Terms.** *Yield:* share of boards that work. *First-pass yield:* the share that work before any repair. *Shunt:* the small resistor used to measure current. *Boot option:* a stored bit that decides which program the processor starts.

## Claims checked

"Upheld" means that we opened the source and found the claim there. Web pages were read through a condensing reader, so wording may differ.

### trigger.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| 4 | Revision E had 20 bad runs against 66 of 640 | **Refuted as current evidence** | REVEINJOINT, first section and totals table, now covers 630 new runs per drive. At the 25 mm limit: moteus 91 bad, Revision E's best design 82. Run by run: 23 better, 24 worse, 583 tied. The page warns against using the bad-run column alone |
| 4 | Current sensors: 0 against 26 of 40 | **Corrected** | The new table, "Bad runs by kind of fault", gives moteus 13 of 35, Revision E's best design 5 of 35, and its monitor without a cutoff 2 of 35. The direction holds and the gap is smaller |
| 4 | The separate cutoff helped in 15 runs and hurt in 13 | **Corrected** | That was the first set. The new set gives 11 better, 15 worse. The conclusion gets stronger |
| 4 | The monitor stopped 7 of 14 healthy machines | **Corrected** | The page now says 9 of 14 were disturbed, at quiet readings. At 0.145 A of noise it raised an alarm in 96 of 98 healthy runs |
| T3 | Fires if moteus is over 10 of 40 while Revision E is under 5 of 40 | **Needs restating** | Scaled by hand: moteus 13 ÷ 35 × 40 = 14.9. Revision E's best design 5 ÷ 35 × 40 = 5.7, so it misses its own limit. Without the cutoff, 2 ÷ 35 × 40 = 2.3. Moteus **with second sensors** is still untested, so T3 has not fired |
| T2, 3 | 11.5 mA (mixed work) and 8 mA (one-gram steps), at fingertips worth "$100,000 or more" | **Corrected** | [SHAKE](../../topics/SHAKE.md), step 1 table: those are the limits at exactly $100,000. At $200,000 they are 7 and 4.5 mA. The limit must be read from the table |
| 3 | "The trigger probably stays quiet" | **Half right** | Our range is 3.3 to 11.2 mA. That is under 11.5 mA, but it crosses the 8 mA limit for one-gram steps. For those, paper gives no "probably" |
| T1, T2 | "Both use one bought board and no motor" | **Corrected** | T1 needs an x1 and T2 needs a c1. The page's own third condition adds a second board of each if a limit is passed |
| 1 | 100 µs adds 0.3 mm, 1 ms adds 3.2 mm | **Upheld** | 0.025 rad/s × 0.4 m × 0.032 s = 0.32 mm. Ten times that is 3.2 mm. It covers a heavy joint only, and ignores speeding up while the brake closes, as the page says |
| 1 | Driver pull-down is 100 kΩ typical, without limits | **Upheld, with a detail** | DRV8353 sheet, logic-level inputs table. The same table gives at most 70 µA at 5 V. By hand, that implies at least 5 ÷ 70 µA = 71 kΩ. The upper end is what is missing, and that end slows the stop |
| 2 | 0 misses in 3,000 allows 0.1% | **Arithmetic upheld, meaning too strong** | The rule assumes independent trials. 3,000 pulls on one board in one state mostly repeat one trial. They cannot show a fault tied to a state that was never tried |
| 4 | "1 of 14" still allows about 30% | **Upheld** | Check at 29.7%: 0.703¹⁴ + 14 × 0.297 × 0.703¹³ = 0.007 + 0.043 = 0.05 |
| 5 | DigiKey UK shows none of the processor, x1 driver, EPC2361 or ICE40UP5K | **Upheld today** | We reopened all four pages. Stock, dates and lead times match |
| 5 | "So a copy is blocked by the same chips" | **Too strong** | One distributor. A search index showed 6,605 processors at Farnell and 4,367 at DigiKey Canada, undated. Say "blocked at this shop today" |
| 5 | Wait up to 57 weeks before a copy wins | **Plausible, not shown** | 13 × 4.35 = 57 is right. But [SCHEDULE](../../topics/SCHEDULE.md) says deliveries run beside your own work. A wait may cost less than its length, so the true limit may be longer |
| 6, T6 | $95 or less at 500 boards | **Arithmetic upheld, input weak** | 155 − 30,000 ÷ 500 = $95. But $155 is the shop's price **from 100**. No price for 500 was read. If the maker discounts further, the limit drops by the same amount |
| 9 | A first moteus-based copy worked first time | **Upheld, not new** | [Project page](https://hackaday.io/project/195374-m-u-l-e-t-motion-controller). BUILDOPEN already cites this same project, so count it once |
| 9 | n1 gate setting harmed boards at 36 V or more | **Upheld** | [Maker's post](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) and the change log, 1.1.2. The c1's arrival in the firmware caused it. It is an n1 fault, not an x1 one |
| T4 | 4,344 to 4,415 cycles against 5,667 | **Upheld** | [Patch review](../patches/REVIEW.md), lines 97 to 100. The write is still an estimate |

### testing.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Answer | No open drive has a test with fixture files, script **and** limits | **Upheld as worded, but it hides near misses** | See "Missing evidence", points 3 and 4 |
| 13 | Calibration can hide a 10% sensor error as 1.7% | **Upheld** | `moteus_tool.py`, `find_current`, uses `d pwm 0`. `fw/foc.h` gives x = (2a − b − c) ÷ 3. The y part changes the total only in second order |
| 13 | The fix is three readings at three angles | **Corrected: a better check exists** | See the next section |
| 8 | "Unverified": the state of a new chip | **Answered** | The page's own [RM0440 copy](https://docs.dirba.io/rm0440-stm32g4/03-embedded-flash-memory-flash-for-category-3-devices/) gives ST's production value, 0xFFEFF8AA. By hand, the top byte FF makes bit 26 a 1. The copy says 1 means "taken from PB8". The maker's script comment agrees. One ST forum reply says the opposite, so confirm in ST's own file |
| 8, card 3 | c1: "no prediction" | **Answered on paper** | In `hw/c1/moteus_c1.kicad_sch` the net from PB8 ends at a sheet pin with no wire. The c1's AUX1 sheet has no matching label. So PB8 appears to float on c1. Read as text, not in KiCad |
| 9 | Two blank copies make the tool stop with "not addressable" | **Upheld only for automatic discovery** | `find_targets` returns at once if a target is typed on the command line. Then nothing stops, and both boards may obey. Discovery also needs two separate replies. Identical replies sent at the same instant could merge into one on a CAN bus. That last step is our inference |
| 12 | Zero check allows 16.1 A on x1 and 4.0 A on c1 | **Upheld** | `fw/bldc_servo.cc`, `ISR_DoCalibrating`. 3.3 ÷ (4096 × 0.0005 × 20) = 0.0806 A, × 200 = 16.1 A |
| 3 | 20% of 40, some at 24 V, more at 38 V | **Upheld** | [Maker's post](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/). It says the first 40 he programmed, not that the whole order was 40 |
| 4 | About 2% failed for current noise, effect of new firmware not reported | **Upheld** | [Maker's post](https://blog-575.pages.dev/2023/07/24/stm32g4-adc-performance-part-2/) |
| 5 | Most cracked capacitors pass the usual voltage test | **Upheld, but one half is missing** | NASA paper, abstract and section IV. The same paper says a **higher** test voltage would have caught all the mechanically cracked parts in one case, at 475 V on loose parts. Not usable on a finished drive |
| Step 6, unknowns | Supply capacitor rating unknown | **Answered for x1 and c1** | The parts list and catalogue in `studies/buildopen/` give 4.7 µF, 100 V for both. A 45 V step is under half of that. The r5's main part is listed at 50 V, so 45 V is close there. Other parts on the rail still need checking |
| Contradiction 1 | 93% is not a first-batch figure | **Half right** | 80% was a first-pass figure with ordinary capacitors. The model's 93% is for finished boards of today's design |
| 6 | Analog Devices: 14 minutes, no number limits | **Upheld** | [Page](https://analogdevicesinc.github.io/system-level/solutions/reference-designs/adrd3161-01z/production-testing/). Its scripts come on a prepared card and are not shown |
| 14 | 11.7% and 38% | **Upheld** | e^(−2.996 ÷ 24) = 0.883. 0.98²⁴ = 0.616 |
| 15 | 6 of 100 boards worked | **Upheld** | [Builder's log](https://hackaday.io/project/167173-custom-bldc-motor-board-using-fpga/log/174196-the-bad-batch) |
| Fixture sum | A fixture pays above about 126 boards | **Arithmetic upheld, weak basis** | 40 h ÷ 19 min = 126. The 40 h is a guess, as the page says |

### assembly.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Headline | The two best-documented bad batches lost 20% and 42% | **Contradicted by testing.md, finding 15** | 94 of 100 FPGA motor boards failed in one order. PCBWay placed the FPGA (the main logic chip) wrongly, partly because of the designer's own solder-mask setting. It is as well documented, and worse |
| 1 | The maker "lost" 20% | **Corrected** | They failed the first test. He then replaced the edge capacitors and retested. The post gives no final count |
| 2 | 25 of 60, blamed on the driver chip | **Upheld as failures, not as losses** | [Post 800](https://forum.esk8.news/raw/13631/800) confirms 25 of 60. The swap proves one chip bad. The same post orders 20 new chips for repair |
| 19 | $119 at 80% good and $163 at 58% | **Upper estimate** | $95 ÷ 0.80 and $95 ÷ 0.583 are right, but they scrap every failed board. Repair costs labour and one chip instead |
| 19 | "A first batch like the maker's leaves almost nothing" on c1 | **Weak comparison** | That fault came from ordinary edge capacitors. The c1 and x1 files now name Murata's GRJ part. GRJ as flexible-ended was seen only in a search index, by the author and not confirmed by us |
| 8 | TI: at most 50% voids, little gain below 25%, paste 50 to 70% | **Upheld** | SLUA271C, section 4.4, page 11, read in full text |
| 9 | JLCPCB fee and arithmetic; 25% is only "a concern" | **Upheld** | [Price page](https://jlcpcb.com/help/article/pcb-assembly-price), [guide](https://jlcpcb.com/help/article/x-ray-inspection-report-interpretation-guide). The tables do not say if the tier counts per order |
| 10 | x1 needs 2 oz on six layers, with 0.0024 mm margin | **Upheld** | Layout file: six copper layers at 0.07 mm. Project file: 0.1524 mm. [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities): 0.15 mm for 2 oz multilayer, no separate inner figure |
| 11 | Filled holes are the default from six layers | **Upheld** | Same page. No default is stated for four layers |
| 13 | Minimums of 2 and 5 | **Upheld** | JLCPCB and PCBWay capability pages |
| 14 | r4.11 90% against r4.8 85% at 36 V, 40 kHz | **Upheld, incomplete** | [Maker's table](https://blog-575.pages.dev/2022/05/11/moteus-r4-11/). It is for a nearly still motor. r4.11 idles higher in all six cases |
| 16, 17 | Own-part fees, no power-on test, three months | **Upheld** | JLCPCB terms. The power-on wording is "for all boards", and an optional function test is offered, price not stated |
| 20 | 59%, 7%, 29 boards | **Upheld** | 0.9⁵, 0.58⁵ and 0.9²⁹ |
| Unknowns | Is the r5's TDK capacitor flexible-ended? | **Probably yes** | A search result says several sellers list CGA5L1X7R1H106K160AE as soft termination. We opened none of them. TDK's own sheet was not opened |

## The better current check

**One bad sensor shows up in the sum of the three phase currents.** In a healthy three-wire motor they add to zero.

By hand, let one sensor read high by a fraction e, with a steady current I at angle zero:

- Phase A wrong: the sum is e × I. For e = 10% that is **10% of I**.
- Phase B or C wrong: the sum is e × I ÷ 2, or **5% of I**.

So one angle gives at least the 5% signal that testing.md needs three angles for. Over a full turn the peak is 10% for any phase.

**The data already exists.**

- The drive reports `cur1_A`, `cur2_A` and `cur3_A` in its normal status (`fw/bldc_servo_structs.h:270`).
- The calibration sweep prints all three as it turns (`fw/board_debug.cc:362`).
- `moteus_tool --cal-write-raw FILE` saves the sweep, and `utils/plot_cal_phase_currents.py` plots it.
- We found no line in the tool that checks the sum or compares the phases. That gap is real.

**It also avoids a false alarm.** Uneven motor windings can make three angles differ. They do not change the sum.

**Still hidden:** an error shared by all three sensors, and two errors that cancel. Step 8, the outside meter, stays necessary.

*Type: code reading and hand sums. Confidence: high for the arithmetic, medium for use on a real board. Not run.*

## Missing evidence

1. **A known per-unit current fault.** The maker's change log, top "Unreleased" entry in the pinned copy, says some units show a step in one phase's reading at zero current. It names the x1, n1, r5 and r4.8 onward, not the c1. The driver chip's repeated self-calibration caused it. A bought and factory-tested board can have it. Our incoming check should switch the drive on and off several times and compare the three zeros each time.
2. **X-ray has been used on a bad batch.** In the 94-of-100 case it found the shifted chips. The factory rebuilt the lot for about $600 after months of discussion. This is the best evidence for assembly.md's X-ray advice, and that page lacks it.
3. **ODrive's early test rig was published in part.** The log that testing.md cites for its motor idea ([44133](https://hackaday.io/project/11583/log/44133)) links a contact-pin board and a motor fixture. It gives no limits. The board link is now dead (404).
4. **TinyG comes closest to a full open test.** Its page gives the program, the command and provisional current limits. We found no fixture files on it or on its [jig page](https://github.com/synthetos/TinyG/wiki/Test-Jigs). A [stepper driver test](https://evertiq.com/design/25834) claims open design files, but we did not find them.
5. **The 25% and 50% void limits conflict in the trade too.** Trade blogs say 25% for the pad, while TI prefers 50%. We could not open the standard itself. Agree one number with the factory in writing.

## Do the pages contradict each other?

- **Worst batch:** assembly.md says 42%, testing.md reports 94%.
- **Lost or failed:** assembly.md scraps boards that testing.md says were given new capacitors.
- **Capacitor rating:** testing.md calls it unknown. assembly.md says 100 V.
- **Blame for 80%:** both use one blog post. It counts once.
- No contradiction on the main advice.

## Are the claimed contradictions with our pages real?

| Claim | Real? |
|---|---|
| BUILDOPEN omits the 25 of 60 and the cracked capacitors | Yes |
| BUILDOPEN's fixture sentence covers more than its source | Yes. Only the n1 page describes a motor |
| EVIDENCE-DRIVES implies the firmware cured the 2% | Yes. "Before that firmware" suggests it |
| RECOMMENDATION jumps from a failed reset to a new drive | Yes. The smaller fix comes first in the later verdicts |
| MEASURE's 20 pulls are too few | Partly. They are 10 running and 10 halted, chosen as a first look |
| BUILDOPEN's $124 is wrong with a stop input | It is right for an unchanged copy, as trigger.md says |

## Changes we suggest

1. Rewrite trigger.md finding 4 and T3 from the current joint page.
2. Replace T2's fixed limits with the SHAKE table.
3. Replace the three-angle check with the sum check. Keep the outside meter.
4. In a copied moteus, make the boot option a required step. Read it back.
5. In the T1 test, vary the state as well as the count: running, halted, different voltages, short and slow pulses. RESETSTOP already asks for short pulses.
6. Use "failed first test" instead of "lost" in assembly.md, and add the 94-of-100 case.

## Experiment card

| | |
|---|---|
| Question | Does the phase-current sum expose one bad sensor in the maker's own sweep? |
| Why | It would replace three extra readings and work on every bought drive |
| Method | In the emulator, scale one phase by 1.10, run the normal calibration with `--cal-write-raw`, and add the three currents line by line |
| Expected by hand | The sum swings by 10% of the phase current. A healthy board stays near zero plus noise |
| Would change our minds | A swing under 5%, or a healthy swing above 3% |
| Load, priority | Light, high |

## What we did not check

- MEASURE, FIRSTJOINT, SCHEDULE and SHAKE beyond the lines named here.
- trigger.md findings 7 and 8 beyond the heat table and the cycle counts.
- Forum posts 717, 812, 829, 837 and 933, the long thread pages, and the sale thread. We opened 786, 800, 831, 862, 966, 1000 and 1030, and they support what is claimed.
- The price table in assembly.md finding 18, except the Cheap FOCer 2 line, which matches.
- Bitcraze, Exclave, the thick-copper board page and the Mini Cheetah issue.
- ODrive's test code and the one-time-memory code. We read only the moteus code.
- Stock of the STM32H743 and LMG1205.
- Hole counts in pads. They match `geom.json`, which we did not recount.
- ST's own RM0440, Murata's and TDK's own capacitor sheets, and the soldering standards.
- Refused or unreachable: ODrive's factory tour, a stock comparison site, and LCSC's processor page.
- **Files saved for this review,** outside Git in `docs/datasheets/library/`: TI's SLUA271C, the NASA paper and the Vishay-hosted paper. The last two are technical papers, not maker's data sheets, so saving them went slightly past our download rule.
