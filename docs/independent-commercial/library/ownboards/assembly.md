# Having open drive boards made: what small teams report

> **Corrected later.** Where this page differs from [REPORT](REPORT.md) and [SECOND](SECOND.md), those two are right.

*Written 2026-12-23. Reading only: no quote was requested, nothing was ordered, nothing was built. Project costs quoted here are estimates.*

**Ordering five or ten boards is easy. Getting all of them good is not, even when earlier boards worked.** The two best-documented bad batches lost 20% (8 of 40, the moteus maker's first production batch) and 42% (25 of 60, the second Cheap FOCer 2 group order). Neither loss is blamed mainly on the circuit. One was capacitors, most likely cracked when boards were separated. The other was mostly one bad lot of driver chips.

**Nobody has published a normal yield for these boards.** *Yield* is the share of boards that work. We found only counts from people with a problem, and a few "mine worked" notes. Do not read 20% or 42% as the usual rate.

**This supports buying the first drives.** It also applies to our stop boards, which we do plan to make.

| Question | Short answer | Confidence |
|---|---|---|
| Smallest order | 2 assembled boards at JLCPCB, 5 at PCBWay | High: their own pages |
| Thick copper | 2 oz (70 µm) on every layer of the x1 is within JLCPCB's listed range, with almost no margin | Medium |
| Pads under chips | The joint most often argued about, and invisible from outside | High |
| X-ray | Cheap: about $2 to $5 a board by the public fee table | Medium: pass limit unpublished |
| Parts out of stock | Forces substitutions, even on the maker | High |
| Refund | The written promise is small. Builders got anything from a coupon to all their money | High |
| Cost per good board | $24 to $100 before losses. In our model a bad lot adds about 60% to an x1 | Low |

## What it would change in our design

These are proposals, not decisions.

1. **Keep capacitors away from board edges and break-off tabs.** Use the flexible-ended type near edges and connectors. This applies to both stop boards.
2. **Name the capacitor series in the parts list, and forbid silent substitution.** The x1 file calls for a flexible-ended Murata GRJ part. An ordinary 4.7 µF 100 V part fits the same pads and loses that protection.
3. **Ask for X-ray on each chip with a hidden pad, and state the limit yourself.** TI's limit is 50% empty area.
4. **Order holes inside pads "filled and capped", in writing.** We count 424 such holes on x1 and 41 on c1.
5. **Record the lot code of every driver chip.** That is how the 2020 builders found their pattern.
6. **Draw the diode direction on the board itself,** and check it on the factory's preview.
7. **Do not order the full quantity first.** Make a few, test at full voltage, then order the rest.
8. **Avoid hidden pads on the stop boards where a leaded chip will do.** A leaded joint can be seen and repaired with an iron.

## Findings

### Yield and bad batches

**1. The moteus maker lost 20% of his first production batch.**
- **Value:** "a full 20%" of 40 boards. That is 8 boards by our arithmetic. Some failed at 24 V, more at 38 V, with sparks and smoke near the input capacitors.
- **Cause:** he judged it most likely that ceramic capacitors cracked during *depanelization*, which is separating boards from the shared sheet. Microscope photos and the assembler, MacroFab, helped him decide.
- **Repair:** he replaced every capacitor near the edge with a flexible-ended TDK part. He then tested all boards at slightly above maximum voltage.
- **Why it matters most:** about 100 earlier boards of his had not shown it. A good prototype run does not prove a production run.
- **Source:** [More MLCC learning, 2020-05-15](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/), a copy of the maker's blog.
- **Type:** measured count, with the maker's own diagnosis. **Confidence:** high for the count, medium for the cause.
- **Affects:** [BUILDOPEN](../../topics/BUILDOPEN.md), [STOPBOARD](../../topics/STOPBOARD.md). [Failures, part 6](../failures/part-06.md) already has the 20%, but BUILDOPEN does not.

**2. The second Cheap FOCer 2 group order lost 25 of 60 boards.**
- **Value:** 25 / 60 = 42% bad, assembled by JLCPCB, June 2020.
- **Cause:** the organiser moved the DRV8301 driver chip from a bad board to a good one, and the fault moved with it. Resoldering the ground pad on two bad boards did not help.
- **Source:** posts [786](https://forum.esk8.news/raw/13631/786) and [800](https://forum.esk8.news/raw/13631/800).
- **Type:** user report with a swap test on one chip. **Confidence:** high for the count, medium that one cause explains all 25.
- **Affects:** BUILDOPEN, "What goes wrong", and `field.csv`, which lack this report.

**3. The same chip lot turned up in many other orders.**

| Report | Bad | Ordered | Post |
|---|---:|---:|---|
| Builder A | 3 | 10 | [812](https://forum.esk8.news/raw/13631/812) |
| Builder B | 2 | 10 | [837](https://forum.esk8.news/raw/13631/837) |
| Builder C | 1 | 3 | [829](https://forum.esk8.news/raw/13631/829) |
| Builder D | 3 | 5 | [933](https://forum.esk8.news/raw/13631/933) |
| Builder E, meter test only | 7 | 10 | [1030](https://forum.esk8.news/raw/13631/1030) |

- **Do not add these up.** Some buyers may have received boards from the group order, and builder E hoped his seven were fine.
- **A quick test missed one.** One of builder E's three "good" boards burned a protection part at first power-up.
- **The root is not settled.** The designer could not say whether the lot was bad at the chip maker or was mishandled later ([831](https://forum.esk8.news/raw/13631/831)).
- **Type:** user reports. **Confidence:** high that the lot was a problem, low for any rate.
- **Affects:** `studies/buildopen/field.csv`.

**4. The board layout was blamed too, not only the chip.**
- **Claim:** the designer's own notes say a small hole in the driver's ground pad caused poor soldering. That could let the 5 V rail rise to 7 V or more and burn a protection part. He planned to remove the hole in version 1.0.
- **A separate builder** received ten boards from JLCPCB on which he saw no solder under that pad ([717](https://forum.esk8.news/raw/13631/717)).
- **Source:** [project README](https://github.com/shamansystems/Cheap-FOCer-2/blob/master/README.md).
- **Type:** designer's diagnosis. **Confidence:** medium. It conflicts with finding 2, and both may be true on different boards.
- **Lesson:** nobody in the pages we read mentions an X-ray. One would have helped to separate the two causes.

**5. A second assembler had its own bad batch.**
- **Claim:** boards from PCBWay all overheated at power-up because of one faulty diode type. Replacing the diode cured them.
- **Also:** the same builder paid JLCPCB about half of PCBWay's price, and half of his JLCPCB batch had bad drivers.
- **Source:** [post 862](https://forum.esk8.news/raw/13631/862). The batch sizes are not stated clearly.
- **Type:** user report. **Confidence:** medium.
- **Affects:** BUILDOPEN. Paying a dearer assembler did not remove the risk.

**6. Diodes were fitted backwards.**
- **Claim:** at least two builders reported a power diode reversed by the factory. The designer then planned a placement file made for that factory.
- **Source:** [thread, page 5 of the text view](https://forum.esk8.news/raw/13631?page=5).
- **Type:** user reports. **Confidence:** medium: we read a condensed version of a long page.
- **Affects:** the order checklist for any board of ours.

**7. It can also go well.**
- The VESC6 open hardware author reports months of daily e-bike use above 2 kW ([README](https://github.com/craigg96/VESC6_OPEN_HARDWARE)).
- One person hand-soldered the remaining parts on about 120 Cheap FOCer 2 boards and called them solid, tested up to 80 A ([post 1000](https://forum.esk8.news/raw/13631/1000)). This is the same organiser as in finding 2, so his total includes repaired or replaced boards for all we know.
- **Type:** user reports without a failure count. **Confidence:** medium that they worked, none for a rate.

### Pads, copper and X-ray

**8. TI gives a clear limit for empty space under a chip.**
- **Value:** at most 50% *voids* (gas bubbles in the solder) under the thermal pad in high-power use, checked by X-ray. Going below 25% brings little further cooling. Solder paste should cover about 50 to 70% of the pad.
- **Source:** [TI SLUA271C](https://www.ti.com/lit/pdf/slua271), section 4.4, page 11.
- **Type:** maker's guidance. **Confidence:** high: read in the PDF.
- **Limit:** it covers TI's leadless packages. We did not find the matching figure for the x1's power transistors.
- **Affects:** any order for x1, c1 or our boards.

**9. JLCPCB offers X-ray, but publishes no firm pass limit.**
- **Value:** its [guide](https://jlcpcb.com/help/article/x-ray-inspection-report-interpretation-guide) calls voids above 25% of the joint a concern. It says its system may not flag every part that needs X-ray, so name the parts in the order notes.
- **Fee:** $1.64 a part for 1–10 parts, $0.49 for 51–200, $0.16 for 1,001–3,000 ([price page](https://jlcpcb.com/help/article/pcb-assembly-price)).
- **By hand, x1 with 11 hidden-pad parts:**
  - 5 boards: 55 × $0.49 = $26.95, or $5.39 a board.
  - 100 boards: 1,100 × $0.16 = $176, or $1.76 a board.
- **Type:** maker's specification, our arithmetic. **Confidence:** high for the fee, medium for what a "pass" means.
- **Affects:** `studies/buildopen/cost.py`, which already charges this fee.

**10. The x1 needs 2 oz copper on all six layers.**
- **Value:** the layout file draws 0.07 mm on each layer. Its narrowest allowed track and gap are 0.1524 mm.
- **Against JLCPCB:** its minimum for 2 oz on multilayer boards is 0.15 mm track and gap. The margin is 0.1524 − 0.15 = 0.0024 mm.
- **Unknown:** the page lists no separate minimum for 2 oz *inner* layers. The default inner copper is 0.5 oz, so an order that forgets this setting gets a quarter of the copper.
- **Source:** `vendor/moteus/hw/x1/moteus_x1.kicad_pcb` (stackup), `moteus_x1.kicad_pro` lines 142 and 154; [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities).
- **Type:** code reading and maker's specification. **Confidence:** high for both numbers, medium that the factory accepts it.
- **Affects:** BUILDOPEN, [FORK](../../topics/FORK.md).

**11. Holes in pads need a paid finish, or solder drains into them.**
- **Claim:** JLCPCB's assembly terms warn of this and refuse responsibility for the results (section 5.6). Its filled-and-capped finish is the default from six layers up.
- **So:** x1 (six layers) gets it by default. c1, n1, r5 and r4.11 (four layers) must ask for it.
- **Source:** [assembly terms](https://jlcpcb.com/help/article/61-Terms-and-Conditions-of-JLCPCB-Assembly-Service), [capabilities](https://jlcpcb.com/capabilities/pcb-capabilities); hole counts from `studies/buildopen/geom.json`.
- **Type:** maker's specification. **Confidence:** high.

**12. On a thick-copper board, connector holes did not fill with solder.**
- **Claim:** on a 2 oz, 6-layer DRV8323 board, solder did not fill the connector holes, leaving bad contact to inner layers. The author blames missing *thermal reliefs*, the thin spokes that keep heat in a joint. He also reports a "high defect rate" on one small transistor.
- **Source:** [designer's page](https://oshwlab.com/andrewchen3128/bldc-driver-2-v4). No counts given.
- **Type:** user report. **Confidence:** medium.
- **Affects:** power connectors on x1 copies and on our supply-cutting board.

### Orders, parts and money

**13. Minimum runs are small.**

| Assembler | Smallest order | Notes |
|---|---|---|
| JLCPCB Economic | 2 (up to 50) | Parts on one side only, 2 to 6 layers |
| JLCPCB Standard | 2 | Two sides, 1 to 32 layers |
| PCBWay | 5 | Lists X-ray for hidden-pad chips and customer-written function tests |
| MacroFab | None, by its own statement | Seen only in a search index |

- Every moteus board has parts on both sides (`geom.json`), so the cheap JLCPCB tier is ruled out.
- **Source:** [JLCPCB](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), [PCBWay](https://www.pcbway.com/pcb_prototype/PCB_assembly_Capabilities.html).
- **Type:** maker's specification. **Confidence:** high, except MacroFab.
- PCBWay also claims a pass rate of at least 99.5%. That is a vendor claim about its process. It is not a yield for these boards.

**14. Shortages changed the moteus board itself.**
- **Claim:** version r4.8 (2021) swapped in parts the maker could buy. An encoder connector could not be obtained at all. Version r4.11 (2022) then gave the CAN chip two alternative footprints.
- **Cost of haste:** the maker says r4.8 was developed on a very short schedule. At 36 V and 40 kHz r4.11 reached 90% efficiency against 85% for r4.8.
- **Source:** [r4.8 posts](https://blog-575.pages.dev/tags/moteus_r48), [r4.11 post](https://blog-575.pages.dev/2022/05/11/moteus-r4-11/).
- **Type:** maker's report. **Confidence:** high.
- **Affects:** our boards. Two footprints for the scarcest chip is a cheap idea to copy.

**15. In a shortage the quote can rise by 6 to 13 times.**
- **Value:** $6,000 to over $13,000 for ten Mini Cheetah drivers in 2021. The designer's normal price was about $100 each for ten.
- **By hand:** $6,000 / 10 = $600 and $13,000 / 10 = $1,300 a board.
- **Also:** he prefers 2 oz copper and accepts 1 oz for light use.
- **Source:** [issue 6](https://github.com/bgkatz/3phase_integrated/issues/6). **Type:** user report. **Confidence:** high. Already in BUILDOPEN.

**16. Sending your own parts moves the risk to you.**
- **Fees at JLCPCB:** 2% of declared value on imported parts, at least $10 a shipment, not returned. A 13% tax deposit is returned after the boards ship. Loose parts cost $0.142 each.
- **Risk:** it does not test your parts, and is not responsible for faults they cause. You must send spares.
- **The trade:** a seller later bought drivers from DigiKey instead of JLCPCB, and listed [tested boards at $45](https://forum.esk8.news/t/us-can-cheap-focer-2-s/42548). That avoids an unknown lot, but leaves you nobody to claim from at the factory.
- **Source:** [consignment terms](https://jlcpcb.com/help/article/consignment-part-terms-conditions). **Type:** maker's specification. **Confidence:** high.

**17. The factory does not switch your board on.**
- **Claim:** JLCPCB's terms exclude a power-on test and any check that components work. Proven solder faults are compensated from the soldering fee, not the board's value. Complaints close after three months.
- **In practice:** one builder was offered $10, then $100 in credit, then got a full refund after he mentioned a payment dispute ([966](https://forum.esk8.news/raw/13631/966)). Others were offered only the chips or a coupon.
- **An optional function test exists, price not stated:** you write the procedure and the factory runs it ([page](https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities)).
- **Type:** maker's terms, user reports. **Confidence:** high.
- **Affects:** any purchase plan. Test every board soon after it arrives.

**18. Reported prices per assembled board, before losses.**

| Board | Price | Includes | Source |
|---|---:|---|---|
| Cheap FOCer 2, 5 boards | $24 | Boards and parts; heavy parts fitted by hand | README |
| Cheap FOCer 2, about 10 | about $20 | $200 for ten sets shipped | thread, page 5 |
| Cheap FOCer 2, PCBWay | $73.90 | Everything soldered, no shipping. A quote, not bought | [986](https://forum.esk8.news/raw/13631/986) |
| VESC6 open hardware, 5 boards | £32 to £40 | £160 to £200 for five | README |
| ODRI micro driver | about €50 | **Parts only**; assembly extra, six resistors and connectors by hand | [README](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/electronics/micro_driver_electronics/README.md) |
| Mini Cheetah driver, 10 | about $100 | PCBWay | issue 6 |

- **Type:** user and designer reports from 2020 to 2025. **Confidence:** medium. They are not today's prices.
- **Nobody reports cost per *good* board.** We found no team that divided its spend by its working boards.

**19. What a bad batch does to the x1's cost.** This uses our own model, so it is an estimate.
- BUILDOPEN gives $102 per good x1 at 100 boards, if 93% work. Per board *started*: $102 × 0.93 = $95.
- At 80% good: $95 / 0.80 = $119. At 58% good (35 of 60): $95 / 0.583 = $163.
- **Break-even yield** against the $155 shop price: $95 / $155 = 61%.
- For c1, $52 × 0.93 = $48 and $48 / $61 = 79%. So a first batch like the maker's leaves almost nothing.
- **Not counted:** the $15,500 of setup, repair time, or parts saved from bad boards.
- **Confidence:** low, because the model missed real prices by up to 2.5 times.

**20. Five good boards prove little.**
- If 10% of boards are bad, the chance that five are all good is 0.9⁵ = 59%.
- With a 42% bad lot it is 0.58⁵ = 7%. So five boards usually expose a disaster but not an ordinary problem.
- Showing fewer than 10% bad, with 95% confidence, takes 29 boards with no failure (0.9²⁹ = 4.7%).
- **Type:** arithmetic, assuming independent failures. A bad lot breaks that assumption. **Confidence:** high within it.

## Does this argue against our current advice?

**Mostly it supports it.** The advice is to buy drives first and copy only for a reason.

**Three points go the other way:**
- Small orders are cheap and quick to place, so *learning* on five boards costs little.
- X-ray and a customer-written function test are ordinary options now.
- The same risks apply to our own stop boards. A stop board with a cracked capacitor or a reversed diode is a safety problem, not just a lost board. Buying the drive does not remove that.

**Buying does not remove batch risk either.** The maker had it. A bought drive has at least been run on his test fixture.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `topics/BUILDOPEN.md`:125 | Three builders reported 6 bad of 23 in 2020 | True, but the same thread holds 25 of 60 and 3 of 5. The largest report is missing |
| `topics/BUILDOPEN.md`:125 | They blamed one lot of gate drivers | A chip swap supports that. The designer's README blames the pad's soldering |
| `topics/BUILDOPEN.md`:125 onward | The risks do not mention capacitors cracked in separation | The moteus maker lost 20% of 40 that way |
| `topics/BUILDOPEN.md`:135 | A factory checks solder joints, not motor control | Right by default. JLCPCB and PCBWay also offer a test you write. JLCPCB states no price |
| `topics/BUILDOPEN.md`:116 | No fee added for parts you send | The fee is public: 2%, at least $10, plus a 13% deposit |
| `studies/buildopen/cost.py`:12 | Lowest yield considered is 74% | One real batch had 58%. The low end leaves out a bad batch |

## What remains unknown

- The normal yield of any open drive board from any assembler.
- What the maker pays, his yield today, and whether he still uses MacroFab.
- Measured voids under a moteus driver or transistor. No X-ray picture of one was found.
- Whether JLCPCB accepts 2 oz inner layers at 0.1524 mm in practice.
- ODrive's production figures. A search index says a contract factory in Shenzhen uses optical inspection and a bed-of-nails tester. The pages refused us.
- Whether the r5's TDK capacitor is the flexible-ended type. Its order code resembles one that is. Unverified.
- How the searches were done: general web searches for each board name with yield, voids, X-ray, dead boards, assembler names and shortages, plus the full text pages 5, 7–12 of the Cheap FOCer 2 thread. Chat servers were not searched.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card 1. Is the batch good before we fit it?**
- **Why:** in both worst reports, faults showed at first power-up or at full voltage.
- **Method:** on every new board, with no motor: photograph it, note lot codes, check diode direction, and measure supply resistance. Then raise the voltage on a current-limited supply to the board's rated maximum and hold it while a thermal camera watches.
- **Expected by hand:** no spark, a steady idle current and no hot capacitor. At a 10% fault rate, about 1 of 10 boards fails.
- **Would change our minds:** two or more of ten fail. Stop the order and look for a shared lot or place on the panel.
- **Load:** hardware. **Priority:** high for the stop boards.

**Card 2. What does the hidden pad look like?**
- **Why:** no void figure exists for these boards.
- **Method:** ask for X-ray pictures of every hidden-pad chip on the first five boards. Measure the empty share of each pad.
- **Expected by hand:** cannot be calculated. The test is TI's limit of 50%.
- **Would change our minds:** any driver or transistor above 50%. Change the paste openings before reordering.
- **Load:** hardware; about $27 for five x1 boards by the public table. **Priority:** medium, only if boards are ordered.

**Card 3. How does the cost change with a bad batch?**
- **Why:** the model never goes below 74% good.
- **Method:** rerun the cost study with yield from 55 to 98%, and add the fee for parts we send.
- **Expected by hand:** x1 on plan reaches the $155 shop price at 61% good, c1 its $61 at 79%.
- **Would change our minds:** the middle case for x1 rises above $155 at 100 boards.
- **Load:** light. **Priority:** low, since the advice is already to buy.

**Card 4. Are the stop boards' capacitors out of harm's way?**
- **Why:** finding 1.
- **Method:** in the layout, list each ceramic capacitor on a supply rail, its distance to the nearest edge, tab, screw and connector, and its direction. Plant one bad part to prove the check works.
- **Expected by hand:** not possible yet, because no layout exists.
- **Would change our minds:** any large capacitor beside a break line.
- **Load:** light. **Priority:** high, before a layout is finished.

## Sources

**Opened.** Web pages were read through a tool that condenses them, so exact wording may differ. The TI note was read in full text.

| Source | What we read |
|---|---|
| Copy of the moteus maker's blog: [cracked capacitors](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/), [test fixture 2020](https://blog-575.pages.dev/2020/05/04/programming-and-testing-moteus-controllers/), [fixture 2022](https://blog-575.pages.dev/2022/07/25/updated-moteus-test-fixture/), [r4.5](https://blog-575.pages.dev/2020/11/06/moteus-r4-5/), [r4.8](https://blog-575.pages.dev/tags/moteus_r48), [r4.11](https://blog-575.pages.dev/2022/05/11/moteus-r4-11/) | First-batch failure, tests, shortages. r4.5 says it improves manufacturability but not how |
| [Cheap FOCer 2 thread](https://forum.esk8.news/raw/13631?page=9), pages 5, 7–12, and single posts linked above | Failure counts, swap test, refunds, prices |
| [Cheap FOCer 2](https://github.com/shamansystems/Cheap-FOCer-2/blob/master/README.md), [VESC6 open hardware](https://github.com/craigg96/VESC6_OPEN_HARDWARE), [ODRI micro driver](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/electronics/micro_driver_electronics/README.md) READMEs | Prices, pad fault, assemblers used |
| [Mini Cheetah issue 6](https://github.com/bgkatz/3phase_integrated/issues/6) | Quotes, normal price, copper advice |
| [2 oz DRV8323 board](https://oshwlab.com/andrewchen3128/bldc-driver-2-v4) | Connector and transistor faults |
| [Cheap FOCer 2 sale thread](https://forum.esk8.news/t/us-can-cheap-focer-2-s/42548) | Price of tested boards, other driver lot |
| JLCPCB: [prices](https://jlcpcb.com/help/article/pcb-assembly-price), [assembly limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), [board limits](https://jlcpcb.com/capabilities/pcb-capabilities), [X-ray guide](https://jlcpcb.com/help/article/x-ray-inspection-report-interpretation-guide), [tests](https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities), [terms](https://jlcpcb.com/help/article/61-Terms-and-Conditions-of-JLCPCB-Assembly-Service), [own parts](https://jlcpcb.com/help/article/consignment-part-terms-conditions) | Fees, minimums, liability |
| PCBWay: [assembly limits](https://www.pcbway.com/pcb_prototype/PCB_assembly_Capabilities.html), [questions](https://www.pcbway.com/assembly-faq.html) | Minimum of 5, spare parts needed |
| [TI SLUA271C](https://www.ti.com/lit/pdf/slua271) | Sections 3.4, 3.7 and 4.4 |
| moteus x1, c1 and r5 board files, in `independent/commercial/vendor/moteus/hw/` | Copper, track limits, capacitor part numbers |

**Seen only in a search index:** Murata's description of the GRJ series as flexible-ended, MacroFab's "no minimum", and ODrive's factory notes.

**Could not be opened:** ODrive Micro factory updates on Crowd Supply (refused), MacroFab capability pages (refused), Infineon forum thread on uneven assembly (refused), TDK and Murata capacitor guides (refused or no answer), the Amulet project's main page (dropped connection), and a paper on voids under leadless chips (empty text).

**Opened but not useful:** a [custom VESC build](https://forum.vesc-project.com/node/1723) whose costs contradict each other, a [custom ODrive thread](https://discourse.odriverobotics.com/t/custom-odrive-pcb/3921) with no boards built, and [MP2-ESC](https://github.com/badgineer/MP2-ESC), which gives no counts.
