# Prior art 12: does our reset wire stop a frozen x1 every time, and does it stay off?

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Answer: partly known. Keep the test, but change what it varies. Test each kind of freeze, plus two bad settings that a reset does not clear. The number of pulls matters less.**

- **Does it stop?** On paper, yes. ST and TI state each step but not the total time. Our hand sum is 15 µs. We found no published measurement of it.
- **Every time?** No chip maker promises that. NXP says in two notes that some of its own chips can reach states that only a power cut clears. A user of an ST chip reports the same and links it to a published ST fault. That fault is also listed for the x1's chip.
- **Does it stay off?** Only while the wire is held low. After release, the first streamed motion order can restart the motor in about 32 to 59 ms. The firmware lock must be repaired first.
- **So the supply cut must stay as a second layer.** That is a maker's advice for the general case, not only our caution.

*2026-12-23. Desk study, corrected the same day by a challenger. Nothing was run, built or measured here. Project numbers are hand sums or simulation.*

## The question

From [QUEUE](../QUEUE.md), hardware test 12:

> Does our reset wire stop a frozen x1 every time, and does it stay off?

Method there: bare board, no motor, current-limited supply, 3,000 pulls, gates recorded. Expected: off in about 15 µs. Without the lock repair, switching returns after 32 to 59 ms.

**Words.** *Reset pin (NRST):* pulling it low restarts the processor. *Gate driver:* the chip that switches the power transistors. *All-off line:* one processor pin (PC15 on the x1) that must be high before any transistor may switch. *Lock:* our rule that a restarted drive refuses motion until it gets a stop. *Latch-up:* a fault inside a chip that only removing its supply clears. *Backup domain* (ST also says RTC domain): a small part of the chip with its own reset, made to keep the time of day. The reset pin does not clear it.

## What is already known

### 1. The reset pin does not need the program or the main clock
- **Claim:** a valid low on the pin passes a filter and reaches the chip's reset logic. A frozen program is not in that path.
- **Clock:** ST lists the reset pin as a way out of Standby and Shutdown, modes in which the main clocks are off.
- **Value:** pulses up to 70 ns are ignored; 350 ns or longer are accepted.
- **Source:** ST [RM0440 Rev 9](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf), 7.1.2, pp. 270-271, and the Standby and Shutdown tables, pp. 250 and 252. ST [DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf), NRST table, p. 133.
- **Type:** maker's specification. **Confidence:** high for a healthy chip.
- **One exception:** a saved chip option can turn the pin into an ordinary pin. Then it resets nothing (p. 271). The factory setting is reset. Our copy of the maker's option script changes another bit only.
- **Affects:** [RESETSTOP](../../topics/RESETSTOP.md).

### 2. Reset lets go of the pins, and the driver's own resistors do the rest
- **Claim:** under reset the pins let go; they do not pull low. The driver chip then pulls its inputs low. All-off low turns both transistors of a phase off, whatever the PWM input says.
- **Second path:** the enable line falls too. A sleeping driver turns all transistors off, but TI allows up to 1 ms for that.
- **Value:** about 100 kΩ per input, typical, no limits given. Driver delay 200 ns, typical only.
- **Source:** DS12288 3.11.5, p. 25. TI [DRV8353, SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf), p. 12, Table 2 on p. 30, and 8.4.1.1.
- **Type:** maker's specification. **Confidence:** high for the direction, medium for the time.
- **Exceptions:** PB4, PA13 and PA15 have pull-ups under reset. A user saw PB4 of an STM32G474 high for about 27 ms ([thread](https://community.st.com/stm32-mcus-products-25/stm32g474-pin-pb4-stays-high-for-27ms-approx-after-reset-and-before-making-it-low-as-gpio-164683)). The x1 does not use these for its driver ([comparison](../blind/stm32-reset-COMPARE.md)). PA2, PC14 and PC15 have a rarer exception, below.
- **A warning from the field:** one user's motor ran while reset was held, with 2.33 V on the PWM pin of an STM32F103 ([thread](https://community.st.com/stm32-mcus-products-25/stm32-series-pwm-out-logic-level-at-reset-and-pause-state-123011)). The best answer named an undefined pin and advised an outside resistor. User report, driver circuit unknown.

### 3. A reset normally clears a freeze caused by noise
- **Claim:** ST stresses the chip with sparks and fast voltage bursts until the program fails. It then says a reset lets normal operation resume.
- **Source:** DS12288, functional EMS section and Table 49, p. 125. Conditions: 3.3 V, 25 °C, 170 MHz.
- **Type:** maker's measurement on ST's own small test program. **Confidence:** medium. It gives no count, and our board and wiring differ.

### 4. Makers say that some freezes need a power cut
- **General statement:** NXP sorts disturbances into classes. Class C needs an outside reset. Class D needs the power cycled. It names latch-up and upset reset circuits as causes of class D.
- **Its remedy:** a separate small circuit that watches the processor and cuts its supply. The off time can be set from 16 to 2,000 ms, and is 1,000 ms by default.
- **Source:** NXP (Freescale) [AN4563](https://www.nxp.com.cn/docs/en/application-note/AN4563.pdf), Rev 0, Table 1, p. 2, and its parameter table.
- **A named family:** for the MC56F8300, NXP says strong radio noise can very rarely cause a state that the reset pin does not clear. A power cycle does. Source: [AN4439](https://www.nxp.com/docs/en/application-note/AN4439.pdf), Rev 0, section 1, p. 1.
- **Type:** maker's application notes. **Confidence:** high that such states exist in some chips. Low on how often, and neither note is about ST's chip.
- **Affects:** [RECOMMENDATION](../../RECOMMENDATION.md): this supports keeping the supply cut.

### 5. User reports: weak alone, but one points at a known fault

| Chip | Report | What it is worth |
|---|---|---|
| STM32L412 | About 0.2% of units stopped at power-on. Neither the watchdog nor the reset pin helped; a power cycle did ([thread](https://community.st.com/stm32-mcus-products-25/0-2-of-stm32l412rb-stops-or-operates-abnormally-when-powered-on-from-the-power-off-state-152903)) | **The best of the set.** The poster and an expert user blame the backup-domain fault below. ST did not confirm it, and the repair was untested |
| STM32L562, 2022 | Rare lock-up. Grounding the pin did nothing; a power cycle worked ([thread](https://community.st.com/stm32-mcus-products-25/stm32l5-lockup-pulling-nrst-to-gnd-does-not-reset-18023)) | No cause found. A reply suspects a stuck outside chip that stops the program at each start |
| STM32L562, 2021 | Reset did not clear it. The poster traced it to wrong debug settings ([thread](https://community.st.com/t5/stm32-mcus-products/stm32l562ceu6p-locks-up-and-requires-power-cycle-nrst-not/m-p/197617)) | Plausible cause. Debug settings survive the reset pin on our chip too (RM0440 47.16.3, p. 2108) |
| STM32G474, **our chip** | The reset button left the board at about 2 mA; a second press restarted it ([thread](https://community.st.com/stm32-mcus-products-25/two-resets-required-for-stm32g474-141451)) | No cause found. The poster suspects chip options |
| STM32F103 | About 20% of boards stop after some days; only a power cycle helps ([thread](https://community.st.com/stm32-mcus-products-25/chip-stops-working-and-does-not-return-to-work-even-with-the-use-of-nrst-reset-48586)) | No cause found. The program uses a sleep mode |
| STM32L433 | Does not run after the pin is released ([thread](https://community.st.com/stm32-mcus-products-25/stm32l433rct-freezing-lock-up-problem-160793)) | **Not evidence for this.** The poster says a power cycle did not help either |

- **What this shows:** "the program did not run again" is not "the outputs stayed on". Nobody reports whether the pins let go *while the pin was low*. That is the gap our test should fill.
- **Type:** user reports, read through an automatic summary. **Confidence:** low that any of them applies to the x1.

### 6. Staying off: the rule is old, and the stock drive does not meet it alone
- **Claim:** releasing an emergency stop must not restart the machine. It may only permit a restart.
- **Source:** EU [Directive 2006/42/EC](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32006L0042), Annex I, 1.2.4.3. [Regulation 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230), Annex III, 1.2.4.3, keeps the rule and replaces the directive from 20 January 2027 ([EU-OSHA](https://osha.europa.eu/en/legislation/directive/regulation-20231230eu-machinery)). Both were read through an automatic summary. We do not claim that either applies to this project.
- **Type:** law. **Confidence:** high for the principle.
- **Our code reading:** a pin reset leaves our lock open, because the lock looks only at the watchdog flags. The repair is to close it on every start ([lock-after-reset](../followup/lock-after-reset.md), upheld by its [review](../followup/lock-after-reset-REVIEW.md)).
- **Affects:** `joint.patch`, [STOPBOARD](../../topics/STOPBOARD.md).

### 7. How much clean pulls can prove
- **Claim:** with no miss in n tries, the 95% upper limit on the miss rate is 1 − 0.05^(1/n), or about 3/n from n = 100 up.
- **Source:** University of Washington, [confidence bounds slides](https://faculty.washington.edu/fscholz/DATAFILES/ConfBoundsSlides.pdf), "The Rule of Three".
- **Type:** textbook formula. **Confidence:** high, *if every try is an independent sample of real freezes*.
- **That condition fails here.** Many pulls on one healthy board with one kind of freeze repeat nearly the same event. They say nothing about another board, another freeze or a latch-up.

## Hand sum for the x1

**From switch closing to gates empty, typical**

| Step | Sum | Time |
|---|---|---:|
| 0.1 µF drains through 100 Ω to 0.3 of 3.3 V | 100 Ω × 0.1 µF × ln(1 ÷ 0.3) | 12.0 µs |
| Reset filter | upper value, 350 ns | 0.35 µs |
| All-off line falls to 0.8 V: three 100 kΩ in parallel, 30 pF estimated | 33.3 kΩ × 30 pF × ln(3.3 ÷ 0.8) | 1.4 µs |
| Driver | typical | 0.2 µs |
| Gate empties | 195 nC ÷ 0.2 A | 1.0 µs |
| **Total** | | **15 µs** |

- **80% of this is our own wire and capacitor.** A slow reading points first to the switch or lead, not to the chip.
- **The filter time is an inference.** ST gives pulse widths, not a delay.
- **Slow end:** 61 µs in our simulation, with the most leakage. There is no firm limit, because TI gives no maximum for the 100 kΩ.
- **Leakage check:** 33.3 kΩ × (3 × 5 µA + 0.15 µA) = 0.50 V. This is under the 0.8 V that the driver must read as low. With 158 kΩ resistors it would just reach 0.8 V.

**From release to first switching, lock open**

| Part | Shortest | Longest |
|---|---:|---:|
| Pin rises | 0.9 ms | 8.0 ms |
| Program starts and answers (our emulator) | 15 ms | 27 ms |
| Next order arrives | 0 ms | 2 ms |
| Driver chip wakes | 3 ms | 5 ms |
| Current zero measured, 256 steps at 20 or 15 kHz | 12.8 ms | 17.1 ms |
| **Total** | **31.7 ms** | **59.1 ms** |

The parts come from [lock-after-reset](../followup/lock-after-reset.md), sum C. The addition was checked again; the parts were not.

**What different counts prove, if none misses**

| Clean pulls | Miss rate below, 95% sure |
|---:|---:|
| 10 | 26% |
| 30 | 9.5% |
| 60 | 4.9% |
| 300 | 1.0% |
| 3,000 | 0.1% |

**Ten pulls per freeze prove little.** They find a freeze that always beats the reset, not one that beats it one time in ten.

## The new thing to check: three driver pins can be taken over by a part that reset does not clear

- **Which pins:** on the x1, PC14 is enable, PC15 is all-off and PA2 is the third PWM input. PC14 and PC15 also serve the chip's 32 kHz crystal. PA2 can also put out a slow clock of about 32 kHz (ST calls it LSCO).
- **Why reset does not help:** the bits that switch these on sit in the backup domain. ST says that no internal or external reset affects them.
- **How they could switch on by themselves:** ST lists a fault for this chip. The supply falls to somewhere between 100 and 700 mV and rises again. If it hits a window a few mV wide, the backup domain keeps random values. ST itself names the PA2 clock output as a possible result.
- **It has probably been seen.** Users of an STM32L451 report about 32 kHz on PA2 on a few boards after a brown-out, and it survives a reset. An STM32F412 user found odd register values on 2 of 20 boards ([thread](https://community.st.com/t5/stm32-mcus-products/constant-square-wave-on-usart2-tx-pa2-after-a-power-cycle-brown/m-p/700972)). The cause is not confirmed, and both are other chips.
- **Our own supply cut could trigger it.** The x1 feeds the backup domain from its 3.3 V rail. A short cut may leave that rail part-way down.
- **Source:** RM0440 9.3.13, p. 353, and `RCC_BDCR`, 7.4.27, p. 325; DS12288 pin table, p. 59 (PA2); ST [ES0430 Rev 10](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf), 2.2.5, p. 9. Pins and supply: `vendor/moteus/hw/x1/moteus_x1.kicad_pcb`, `fw/moteus_hw.h`, `fw/moteus_hw.cc:398-399`.
- **Type:** maker's specification for each part; **joining them is our inference.** **Confidence:** high that the pins are shared. Low that it ever happens on an x1.

**What it would do, by hand**

| Bad setting | While reset is held |
|---|---|
| Clock on PA2 only | All-off still falls, so the gates still empty. The reset stop works |
| Crystal pins taken only | All-off and enable are no longer ours. If both read high, the three low transistors turn on and brake the motor |
| Both | If all-off and enable read high, phase C switches against the other two. **The motor is energised during reset.** Only the supply cut helps |

- **Where all-off settles is unknown.** ST does not say what these pins do with no crystal fitted. The driver's pull-downs may well hold them low.
- **It would often show at start-up.** With the crystal pins taken, the program cannot control enable, so the drive should fail to start.
- **Cheap cure:** clear the backup domain at each power-on, before the driver is used. Follow ES0430's exact order. A plain domain reset is not enough: ST says the PA2 clock bits are not cleared by it, so they must be written to zero as well.
- We found no such lines in `fw/`; the mbed library was not searched.
- **Other cure:** leave the 3.3 V rail below 100 mV for more than 200 ms before power returns.
- **Affects:** the start-up part of our patch, the supply-cut board's shortest off time, and RESETSTOP's open question about the 32 kHz clock.

## What an experiment would still add

1. **The real time on a real x1.** We found no published figure.
2. **Whether the pins let go in each kind of freeze**, and with the bad settings above. This is the main gain.
3. **Whether the repaired lock holds** against a streaming host.
4. **It cannot add** a rate for rare chip faults, latch-up, a failed driver or a shorted transistor. The supply cut and brake must cover those, whatever this test says.

## Recommendation: change the mix

**Experiment card**
- **Question:** does holding the reset pin low empty all six gates for every kind of freeze, and do they stay empty after release?
- **Why it matters:** the plan to buy drives rests on this wire.
- **Method:** bare x1, no motor, current-limited supply, as in the queue. Never pull during a settings save.
  - **A. Five conditions, 30 pulls each:** program running; endless loop with interrupts off; endless loop inside the motor interrupt; halted by the debug probe; processor put into Stop mode, which stops its clocks. The x1 has no crystal to short, so this is the practical way to stop the clock.
  - **B. Two planted bad settings, 30 pulls each:** the program switches on the PA2 clock; then the PA2 clock and the crystal pins together. Record PA2, PC14 and PC15 as well as the gates. This tests the fault without waiting for it.
  - **C. 300 pulls or more** in the endless loop, at random moments.
  - **D. Release test, 20 times,** with motion orders streaming every 2 ms and the repaired lock. Then 5 times without the repair, to prove that the test can fail.
  - **A second board** for parts A and B, if one is there.
- **Total:** 150 + 60 + 300 + 25 = 535 pulls. If a script does the pulling, going on to 3,000 costs little: at an assumed 1 s each, 50 minutes. It is a bonus, not the proof.
- **Remove the supply after part B and after using the probe.** Both leave settings that a reset does not clear, and would spoil later parts.
- **Leave out the crash handler.** The maker's own code already switches the driver off there (`MoteusEnsureOff`, `fw/moteus_hw.cc`), so a pull would prove nothing.
- **The debug probe uses the same plug as the reset wire.** Make sure that the probe is not the one pulling or holding the pin.
- **Count a pull only if at least one gate was high just before it.** In Stop mode the outputs may stand still.
- **Expected by hand:** 15 µs typical, up to about 61 µs. Part B: gates empty with the PA2 clock alone; unknown with both. Part D: no switching with the lock; switching after 32 to 59 ms without it.
- **Would change our minds:** any gate still high after 1 ms, in any condition; or any switching with the repaired lock before a stop arrives. A time between 61 µs and 1 ms does not fail, but must be explained.
- **Load:** hardware, no motor. **Priority:** high. Do the lock repair and the emulator's reset-flag fix first; both are desk work.

**Why not drop it:** no source covers the whole chain on this board, and makers admit that reset has limits.

## The decision it can change

| Result | Then |
|---|---|
| All conditions pass | The reset wire stays the first stop in [RECOMMENDATION](../../RECOMMENDATION.md). The supply cut stays as second layer |
| Only part B fails | Add the start-up cure to the patch, and a shortest off time to the supply-cut board |
| One kind of freeze fails | Cut the supply when the watcher still sees motion after a reset. First try a resistor from all-off to ground |
| Several fail, and a simple fix fails too | A changed copy of the board, or a drive with a proper stop input |
| Lock fails | No streaming host may talk to a released drive. Repair the firmware before any motor is fitted |

**A proper stop input exists as a product feature, but it does not solve "stays off".** TI's [MCF8329HS-Q1](https://www.ti.com/document-viewer/lit/html/SLLSFZ8/GUID-0DC2237B-9A89-45A4-B1A2-CE2C7BB4E087) has a pin that switches the gate driver off past its digital logic. When that pin is released, the motor start sequence runs again. It is an example of the idea, not a part for this joint.

## A rule for the guide

**Test a stop wire against every kind of freeze you can cause, 30 times each, and keep a supply cut for the kinds you cannot.**
- **Why it works:** repeats of one event do not sample other causes. Thirty clean pulls put the miss rate for that freeze below 10%.
- **When it fails:** for faults that come only with heat, age or sparks.
- **Strength:** strong for the supply cut as second layer (NXP's two notes, ST's fault list). Medium for the test plan: the statistics are textbook, the list of freezes is our choice.
- **Check in under an hour:** list your freezes and mark the ones your test has really produced. Then search the chip's fault list for settings that survive a reset.

## What this page does not show

- **That any real x1 stops.** Nothing was measured.
- **That no measurement exists.** Seven general web searches found none, two of them on moteus. The maker's chat and issue list were not searched directly.
- **That the backup-domain fault has ever hit an x1.** We found no report of it.
- **The full text of ISO 13849-1 and ISO 14118.** They are sold, and we did not read them.

## Changed after challenge

1. **"Shrink to about 360" is withdrawn.** Ten pulls per freeze only show a miss rate below 26%, which the page did not say. It is now 30 per condition. Pulls are cheap once a script makes them, so the saving was not a good reason.
2. **Maker's evidence added** that a reset pin does not clear everything: NXP AN4563 and AN4439. The page had only user reports.
3. **The user table was corrected.** The STM32L433 case does not count, because a power cycle did not help there either. Three cases were added, one on the x1's own chip. "None has a confirmed cause" hid that two posters name a likely one.
4. **The shared-pin finding grew.** PA2, a PWM input, is affected too, so "reset still releases the PWM pins" was not always true. With both bad settings the motor could be energised, not only braked.
5. **The cure was made exact.** Resetting the backup domain alone leaves the PA2 clock bits set.
6. **The stopped-clock doubt was reduced.** ST lists the reset pin as a way out of modes with the clocks off. The test now uses Stop mode, because the x1 has no crystal.
7. **The law was updated:** the new EU regulation replaces the directive in January 2027 and keeps the rule.
8. **Confirmed unchanged:** the 15 µs sum, the 0.50 V leakage check, the 32 to 59 ms addition, the 3/n formula and the need for the lock repair.
