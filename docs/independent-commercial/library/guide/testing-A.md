# Testing and commissioning rules, collector A: handbooks, reliability and test design

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Test the real configuration, in small energy steps, and trigger every fault path on purpose. Then count honestly: 60 clean stops only show that fewer than about 1 stop in 20 fails.**

Collected 23 December 2026. The sources cited under each rule were opened, except where a line says otherwise. Nothing here was run or measured by this project. "For our joint" marks hand arithmetic on simulated or estimated project values.

Terms used throughout:

- **Commissioning:** the ordered checks that take a new machine from first power to normal use.
- **Fault path:** the hardware and code that act only when something goes wrong.
- **MTBF:** mean time between failures, in hours.
- **95 % confidence:** if the machine were worse than the stated limit, a clean result like ours would appear less than 1 time in 20.
- **Regression test:** an old test repeated after a change, to show that nothing else broke.

| # | Rule | Strength |
|---|---|---|
| 1 | Trigger every fault path on purpose, on the real hardware | Strong |
| 2 | Prove one layer at a time, and start the power stage at low voltage with limited current | Strong |
| 3 | Zero failures in n tries proves only "fewer than 3/n" | Strong |
| 4 | Check the sign of every loop, sensor to motion, before closing it | Strong |
| 5 | Test it as you will use it, and write down every difference | Strong |
| 6 | Tighten the pass limit by the measurement error | Strong |
| 7 | Log command, measurement and supply together, from before the fault | Medium to strong |
| 8 | Repeat one reference test at the start, middle and end | Strong |
| 9 | Load a motor with a motor, ramp the torque, and fit the sensor to the load | Medium |
| 10 | Demand failure-free hours at the end, not just total hours | Medium |

## 1. Trigger every fault path on purpose

**Rule.** List every error the system can report. Cause each one at least once and check the final state, not just the message.

- **Why it works:** fault code runs rarely, so its bugs stay hidden. In 48 catastrophic failures of large server systems, 92 % came from wrong handling of an error the software had already noticed. For 58 %, simple tests of the error handling would have found the fault.
- **Second, independent source:** a spacecraft test checklist asks whether integrated tests show that fault management detects and isolates each expected fault. It also asks for this on the real hardware.
- **When it fails:** you only trigger the faults you thought of. Some faults destroy parts, and the same checklist warns to screen them first. The 92 % comes from server software, not from motor drives.
- **Strength:** strong for the principle. The percentages do not transfer to a robot.
- **Sources:** Yuan and others, OSDI 2014, introduction and Finding 10, page 8 of the PDF ([paper](https://www.eecg.utoronto.ca/~stumm/Papers/Yuan-OSDI-14.pdf)). Evidence: measured, 198 failures studied. Aerospace Corporation TOR-2009(8591)-15, section 2.1 and items 11.18 to 11.20 ([PDF](https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/TOR2009-8591-15.pdf)). Evidence: practice guide built from past failures.
- **Check in an hour:** make a table with one row per fault: cause, expected end state, last date tested. Every blank date is an untested path. This is paper work.
- **Affects:** [FAULTTREE](../../topics/FAULTTREE.md), [STOPBOARD](../../topics/STOPBOARD.md).

## 2. Prove one layer at a time, starting at low voltage

**Rule.** Go in this order: logic supply, program, switching signals on an oscilloscope, motor in open loop, current loop, speed or position loop. Give the power stage a low voltage and a current-limited supply first.

- **Why it works:** a failure must lie in the newest layer. Low voltage and limited current also reduce the energy available to destroy parts.
- **Numbers from one maker:** a 320 V inverter design is first run at 24 V, which is 7.5 % of its nominal voltage. A smaller design first proves its 3.3 V supply with the motor disconnected, then turns the motor from a current-limited 8 V supply.
- **When it fails:** a drive has a minimum input. The moteus table lists 10 V, so 12 V is a sensible first step for our 37.8 V joint (our judgement). Low voltage does not test heat, voltage spikes or top speed. A current limit does not stop the energy already in the capacitors.
- **Watch the shutdown too:** the maker warns that a processor halted at the wrong moment can leave transistors on. The inverter can then draw a damaging current.
- **Strength:** strong. Three separate designs agree, but all come from one maker.
- **Sources:** Texas Instruments TIDUF28, section 4.3.2 ([page](https://ti.com/document-viewer/lit/html/TIDUF28/GUID-C5CCFBFF-1FB9-4D64-AC45-D1ADE7FCEC8A.html)); TIDUCL0, section 8.1.3 ([page](https://ti.com/document-viewer/lit/html/TIDUCL0/procedure-for-board-bring-up-and-testing-t4673238-86)); SPRACO3, section 7.1.3 and its list of levels ([page](https://ti.com/document-viewer/lit/html/SPRACO3/inverter-functionality-verification-id-1aff4799-1aa1-4c29-ac31-c8dfaa14701e)). Evidence: maker's procedures. The 10 V figure is from the moteus README in our vendor copy.
- **Check in an hour:** write the layers in a column. Beside each, write the one reading that proves it. If two layers share a reading, split the step.
- **Affects:** [BENCHDAY](../../topics/BENCHDAY.md), [FIRSTJOINT](../../topics/FIRSTJOINT.md).

## 3. Zero failures in n tries proves only "fewer than 3/n"

**Rule.** After n tries with no failure, claim a failure rate below 3/n at 95 % confidence, and no better.

| Clean tries in a row | Failure rate is below (95 %) |
|---:|---:|
| 22 | 13 % |
| 59 | 5 % |
| 300 | 1 % |
| 3000 | 0.1 % |

- **Why it works:** if the true failure rate is p, the chance of n clean tries is (1 - p)^n. Setting that to 5 % gives n = ln(0.05) / ln(1 - p). For small p this is 3/p, because ln(0.05) = -3.0.
- **The same rule in hours:** a failure-free test must last 3.0 times the MTBF you want to claim at 95 %, or 2.3 times at 90 %.
- **For scale:** one robot running 100 hours without a failure shows an MTBF above 33 hours. If its 24 joints are alike, that is 2400 joint-hours, so above 800 hours per joint.
- **When it fails:** the tries must be independent and like real use. Sixty stops at one speed, one load and one temperature say nothing about the others. The hours version assumes a constant failure rate, so it hides early faults and wear.
- **Strength:** strong. It is exact arithmetic under its assumptions.
- **Sources:** NIST/SEMATECH e-Handbook, section 8.3.1.1, table for zero failures: 3.00 and 2.30 ([page](https://www.itl.nist.gov/div898/handbook/apr/section3/apr311.htm)). Success-run formula and the 59-sample example ([Quality Digest](https://www.qualitydigest.com/node/35963)). The table's other rows are our arithmetic.
- **Check in an hour:** find each "0 of N" on a page and write 3/N beside it.
- **Affects:** every page that quotes "0 of N", for example [ROBOTSTOP](../../topics/ROBOTSTOP.md), which already does this for 0 of 40.

## 4. Check the sign of every loop before closing it

**Rule.** For each loop, confirm that a positive command gives positive measured current, positive sensor movement and positive joint movement. Do it from end to end, and let a second person or a separate record confirm it.

- **Why it works:** with one sign wrong, the loop pushes away from its target instead of towards it. Each part can pass its own test while the chain is still reversed.
- **When it fails:** a sign check at rest does not find a wrong scale, a wrong gear ratio or a slipping coupling. Two wrong signs can cancel, so check each link as well as the whole.
- **Strength:** strong. NASA Goddard makes it a design rule, and an independent maker's procedure treats wrong winding and sensor order as the first suspect.
- **Sources:** GSFC-STD-1000 Rev I, rule 1.07, page 11 ([PDF](https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf)). TIDUCL0, section 8.1.3, step 7 (link in rule 2). Evidence: engineering standard and maker's procedure.
- **Check in an hour:** with the motor supply disconnected, the load removed and the brake not yet fitted, turn the output slowly by hand and read every angle sensor. All signs and ratios should match the drawing. Current sign needs a powered step under rule 2.
- **Affects:** [BENCHDAY](../../topics/BENCHDAY.md), whose first-move step already checks direction and gear ratio.

## 5. Test it as you will use it, and write down every difference

**Rule.** Use the final hardware, firmware, cables, supply, commands and timing. List each difference and say what it could hide.

- **Why it works:** a different setup can hide a fault. The checklist's authors trace its items to real failures or near misses that realistic tests could have prevented.
- **When it fails:** full realism is impossible, and too early it is dangerous. Goddard expects exceptions and asks teams to assess each one. Rule 2 comes first.
- **For our joint:** a bench supply is a real difference. A battery absorbs braking energy. ODrive's manual says some mains supplies shut down when any current flows back.
- **Strength:** strong as practice. Neither source measures how many faults it finds.
- **Sources:** GSFC-STD-1000 Rev I, rule 1.09, page 13 (link in rule 4). TOR-2009(8591)-15, sections 1.1 and 4 (link in rule 1). ODrive hardware configuration, power supply part ([page](https://docs.odriverobotics.com/v/latest/manual/hardware-config.html)).
- **Check in an hour:** make two columns, "test" and "robot", for supply, cable length, firmware version, load, temperature and command rate. Circle the mismatches.
- **Affects:** [REALITY](../../topics/REALITY.md), [REGEN](../../topics/REGEN.md).

## 6. Tighten the pass limit by the measurement error

**Rule.** Set the limit before the test. Pass only if the reading is inside it by at least your 95 % measurement error.

- **Why it works:** a reading exactly on the limit has a 50 % chance of being a wrong pass. Moving the limit in by the 95 % error cuts that risk to at most 2.5 %.
- **Example:** the limit is 50 ms and the timing error is ±4 ms. Accept 46 ms or less. These numbers only illustrate the sum.
- **When it fails:** you must know the error, including constant offsets that repeating does not show. If the error is a large part of the limit, good parts will fail. Buy a better instrument instead. The 2.5 % figure assumes bell-shaped errors and, for two-sided limits, a tolerance clearly wider than the error.
- **Strength:** strong. It is accepted laboratory practice.
- **Source:** UKAS LAB 48, edition 5, pages 7 and 8 ([PDF](https://ukas.com/wp-content/uploads/2023/05/LAB-48-Decision-rules-and-statements-of-conformity.pdf)). Evidence: accreditation body's guide.
- **Check in an hour:** for each pass limit, write the instrument error beside it. If no error is written, the limit is not ready.
- **Affects:** [BENCHDAY](../../topics/BENCHDAY.md) limits and the [brake timing procedure](../procedures/brake-time.md).

## 7. Log command, measurement and supply together, from before the fault

**Rule.** Record commanded and measured torque, speed, supply voltage and supply current on one clock. Keep a rolling record, so a fault saves what happened before it.

- **Why it works:** the cause comes before the trip. In the server study, 84 % of failures had all their triggering events in the logs.
- **Numbers to copy:** one industrial drive keeps about 700 samples around each fault, for the last five faults. A university motor lab suggests 100 Hz as a minimum, 500 Hz for torque-speed curves and 3 kHz for finding controller faults.
- **For our joint:** the brake closes in 24 to 32 ms. At 100 Hz that is about 3 samples, and at 3 kHz it is 72 to 96. So 100 Hz cannot time the brake.
- **When it fails:** the link may be too slow, or the log may stop with the supply. The same server study found a median of 824 messages per failure, so more data is not always clearer. A drive's own current reading cannot expose an error in that same sensor.
- **Strength:** medium to strong. The habit is widespread; the exact rates are one lab's advice.
- **Sources:** ABB ACS880 manual, data logger page ([page 493](https://www.manualslib.com/manual/1621406/Abb-Acs880.html?page=493)). MIT vehicle team, *Dynos for Dummies*, section 3.2.4, pages 13 and 14 ([PDF](https://evt.mit.edu/textbooks/Dynos_for_Dummies.pdf)). Yuan, Findings 7 and 8, page 6 (link in rule 1).
- **Check in an hour:** take one old log and try to answer "what changed first?" If you cannot, note the missing signal.
- **Affects:** [TELEMETRY](../../topics/TELEMETRY.md).

## 8. Repeat one reference test at the start, middle and end

**Rule.** Choose one standard test point. Run it 3 to 5 times, spread evenly through the session. Put the other tests in random order where you can.

- **Why it works:** if the reference moves, then heat, wear or the instrument changed, not your design. The spread of the repeats also shows your real noise.
- **Group what you cannot randomize:** compare designs within the same day, motor and supply. The handbook's advice is to block what you can and randomize the rest.
- **For heat tests:** wait until the temperature rise changes by 1 °C or less in 30 minutes. For a load sweep, start at the highest load and work down.
- **When it fails:** a large, slow motor can meet the 1 °C rule early. With a 2 hour time constant, about 3.5 °C of rise is still to come: 1 / (e^(0.5/2) - 1) = 3.5. Safety steps must never be randomized.
- **Strength:** strong. Two independent standards bodies support it.
- **Sources:** NIST/SEMATECH e-Handbook, section 5.3.3.7 ([center points](https://itl.nist.gov/div898/handbook/pri/section3/pri337.htm)) and 5.3.3.2 ([blocking](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm)). IEEE 112-2017, clauses 5.7.1 and 5.9.4.5 ([PDF](https://law.resource.org/pub/us/cfr/ibr/inc/ieee/ieee.112.2017.pdf)). IEEE 112 is written for induction motors.
- **Check in an hour:** measure winding resistance or no-load current three times across a session. Compare that drift with the effect you want to see.
- **Affects:** [motor heat procedure](../procedures/motor-heat.md), [RIPPLE](../../topics/RIPPLE.md).

## 9. Load a motor with a motor, and fit the sensor to the load

**Rule.** Couple two motors. Let one hold speed while the tested one makes torque. Ramp up, hold and ramp down over about 2 s each. Choose the smallest torque sensor that survives the peaks.

- **Why it works:** a speed-controlled load cannot run away while it can still match the torque. Ramps avoid shocks to the sensor. Sensor error is usually a share of full scale, so an oversized sensor wastes accuracy.
- **For our joint:** the 17.3 N·m load is 1.15 N·m at the motor (17.3 / 15, no losses). One drive author's oversized sensor was worse than 0.2 N·m. That would be 17 % of 1.15 N·m.
- **Standard to aim at:** IEEE 112 asks for torque error within 0.2 % of full scale. On a 50 N·m sensor that is 0.1 N·m, or 0.6 % of 17.3 N·m.
- **When it fails:** if the load motor trips, the tested motor can speed up suddenly, so it needs its own speed limit. The braking motor returns energy to its supply (see rule 5). Two motors do not copy the inertia or shocks of a real leg.
- **Strength:** medium. One lab's method, one drive author's experience and one standard for the sensor.
- **Sources:** *Dynos for Dummies*, sections 3.2.1 to 3.2.3, pages 11 to 13 (link in rule 7). moteus author, June 2025 ([post](https://blog-575.pages.dev/2025/06/03/improved-dynamometer)). IEEE 112-2017, clauses 4.1.2 and 4.3.1 (link in rule 8).
- **Check in an hour:** divide the sensor's stated error in N·m by the smallest torque you care about. Above 5 %, choose another range (the 5 % is our judgement).
- **Affects:** [TORQUECELL](../../topics/TORQUECELL.md), [BENCHDAY](../../topics/BENCHDAY.md).

## 10. Demand failure-free hours at the end, not just total hours

**Rule.** Set a number of final hours that must be free of failures. Any failure restarts the count. Include one long run without a restart.

- **Why it works:** early faults in parts and assembly show up first. Slow software faults, such as leaking memory, need time, and frequent restarts hide them.
- **Numbers from spacecraft:** 1000 powered hours in total, the last 350 failure-free. For software, 36 hours without interruption for the lowest mission class and 72 for the highest.
- **For a robot:** those hours are too many to copy. Use rule 3 to choose: 100 clean hours support only an MTBF above 33 hours.
- **Printed gears wear as well:** one open humanoid's actuator ran 60 hours, swinging 0.5 kg at 0.5 m. Backlash grew gradually. At 0.5 Hz that is about 108,000 cycles, with a peak near 2.5 N·m. Measure play before and after.
- **When it fails:** NIST says the early period typically lasts weeks to months, so a weekend cannot remove it. Long running also uses up life in brakes and gears.
- **Strength:** medium. The principle is widely used; the hours are one agency's judgement.
- **Sources:** GSFC-STD-1000 Rev I, rule 2.01, page 37, and rule 3.11, page 60 (link in rule 4). NIST/SEMATECH e-Handbook, section 8.1.2.4 ([page](https://www.itl.nist.gov/div898/handbook/apr/section1/apr124.htm)). Berkeley Humanoid Lite, section IV-C ([paper](https://arxiv.org/html/2504.17249v1)). Evidence for the last: measured, one actuator type.
- **Check in an hour:** no short test replaces this. In an hour you can add a run-hour counter and a "last failure" field to the log.
- **Affects:** [SCHEDULE](../../topics/SCHEDULE.md), [upkeep](../upkeep/).

## Good rules that missed the top ten

- **Change one thing at a time, and undo the fix to prove it.** If the fault does not return, you have not found the cause. This is useful daily, but we read it only in a [review of Agans' book *Debugging*](https://dwheeler.com/essays/debugging-agans.html), not in the book. Strength: medium. The undo step is our reading of his "verify the fix" rule.
- **Turn each failure into a small test.** In the server study, 77 % of failures could be reproduced by a unit test (Finding 9, page 7). Our project already works this way.
- **Repeat stop tests as the brake wears, and at more than one speed and load.** NIST authors say stopping time depends on speed and payload, and that brake wear degrades it ([paper, section IV](https://pmc.ncbi.nlm.nih.gov/articles/PMC5117641)). US press rules require a brake monitor to check each stroke in some hand-fed uses ([29 CFR 1910.217(b)(14)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217)). This is a strong candidate for the stopping chapter.

## Rules rejected, and why

| Rule | Why it was rejected |
|---|---|
| "Burn in for 48 hours" (or any fixed number) | No opened source supports one number for robots. NIST's early period is weeks to months. |
| "Three stops in a row means it works" | Three clean tries leave a failure rate of up to 63 % open: 1 - 0.05^(1/3) = 0.63. |
| "The instrument must be 4 times better than the limit" | We found the ratio discussed, but opened no source that derives it. Rule 6 works for any ratio. |
| "Measure stopping time 10 times and add 3 standard deviations" | Often linked to ISO 13855. We could not open that text, so it is unverified. |
| "Vary one factor at a time in experiments" | Good for finding a fault, poor for design: it misses factors that act together. This is our judgement; NIST's factorial designs exist for that case. |
| "Vibration and temperature cycling beat plain burn-in" | We found only a secondary statement and no direct comparison. The original report refused access. |
| "Most new test failures are flaky tests" (84 % at Google) | Read only second-hand. The original post did not load. It also concerns very large software test sets. |
| "Set the supply limit 30 % above expected current" | Seen only in a search summary of one vendor blog. |
| "Run the whole robot early to find real problems" | It conflicts with rule 2 at high energy. Rule 5 keeps the useful part. |

## Limits of this page

- Many numbers come from spacecraft, server software and factory motors. The reasoning transfers; the percentages and hours may not.
- We found no published failure rates for small robot drives after burn-in. This was a few general searches, not a full review.
- Web pages were read through a text extractor. The NASA, IEEE, UKAS, MIT, Aerospace and OSDI documents were read as extracted PDF text.
- Nothing here permits a person near a powered joint. Follow the [bench safety page](../bench/safety.md) first.
