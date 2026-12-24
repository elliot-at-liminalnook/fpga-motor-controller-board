# The watching board, part by part: the main chips fit, but the angle chip, the wire inputs and four unnamed parts need work before drawing

*Written 2026-12-23. Reading and hand arithmetic only. Nothing was built, simulated or measured for this page.*

## The answer

**Most chosen parts are inside their ratings.** The processor, bus chip, reset transistors, brake switches, gate driver and comparator can all do their job.

**Five things are wrong or missing in the present design:**

1. **The angle chip gives no angle pulses as delivered.** It must be programmed first.
2. **Wires that leave the board have no listed input protection.** Battery voltage on the angle wire would reach the processor, which watches all four joints.
3. **Four parts have no part number:** run latch U2, brake gate U7, power watcher U11, permit gate U12. For the two delays U3 and U4, the simulation and the parts list describe different circuits.
4. **The brake gets about 7.3 V while held, not 8 V.** The program's pulse share leaves out the diode.
5. **Two brake diodes matter more than our page says.** If D5 opens, Q5 is overloaded in the first pulse. If D6 opens, the coil's energy goes into Q6, which has no rating for it.

None of this argues against having a watching board. All five can be changed on paper.

## What it would change in our design

| Change | Finding | Cost |
|---|---|---|
| Program and read back every angle chip before fitting. Fix the exact type; the MA600A's settings are unverified | 1, 2 | a programming plug |
| Series resistor and clamp on each health, angle, reset-sense, 3.3 V-sense and button input | 4, 5 | about 3 small parts per wire (estimate) |
| Move the stop button loop from pin PC10 to another pin | 6 | none |
| Tie PA9 and PA10 to ground, and switch off the USB-C pull-downs in the program | 7 | two pins |
| Read each memory block once before the first write after a reset | 8 | a few lines |
| Name U2, U7, U11, U12. Start U2 only through its clock pin | 10, 11, 12 | none |
| Decide whether U3 and U4 are timer chips or resistor-capacitor delays | 10 | none |
| Recalculate the health filter for the c1 | 29 | none |
| Health timer: 10 nF and about 22.6 kΩ instead of 1 nF and 200 kΩ | 9 | none |
| Brake hold pulse share 36 %, not 33.3 % | 14 | none |
| Shift the four brake pulse trains against each other | 15 | none |
| Set Q5's current limit near 3.3 A with a resistor. Use its latch-off mode | 16, 17 | one resistor, one capacitor per joint |
| Two D5 diodes in parallel. A bigger D6, or two in series | 18, 19, 20 | two diodes per joint |
| Pull-down resistor on every order pin | 13 | about 25 resistors |

## Terms

- **One-shot, or retriggerable timer:** a chip whose output goes high after an edge and falls after a set time, unless a new edge comes.
- **Latch:** a chip that remembers one bit.
- **Absolute maximum:** the limit beyond which the maker expects possible damage.
- **Injected current:** current pushed into a pin from outside, above its supply or below ground.
- **Avalanche:** a transistor that is forced to conduct by too much voltage. It turns the energy into heat inside itself.
- **Undervoltage lockout:** a chip keeps its output off until its own supply is high enough.
- **Erratum:** a fault in the chip that the maker admits in writing.

## Verdict on each part

| Place | Part | Rating against need | Start-up | Worst single failure | Verdict |
|---|---|---|---|---|---|
| Processor | STM32G474VE | 4.0 V limit on some pins we wire off the board | Pins float in reset | Dead: board lets go of everything at once | Keep. Fix 4 to 8 |
| Alive timer U1, health timer U5 | SN74LVC1G123 | Fits | Output starts low without a glitch | Timing capacitor shorted or resistor open: stuck at "alive" | Keep |
| Delays U3, U4 | listed as SN74LVC1G123, simulated as RC | Not decided | Not decided | Stuck high: no reset by this path | Decide |
| Run latch U2 | none named | – | A plain latch chip promises no start state | Start input stuck can beat every stop | Name it |
| Health receiver U6 | SN74LVC1G17 | Threshold margin nearly gone at the c1's rate | Fits | Input over 6.5 V | Keep. Add a clamp |
| Reset pull Q1 to Q4 | BSS138 | 50 V, 0.22 A. Fits | Q1 held on by the drive | Gate limit is 20 V | Keep |
| Brake plus switch Q5 | TPS1H200A-Q1 | 2.5 A rating against a 2.5 A coil: no margin when cold | Off below 3 V | Stuck on: slow brake | Keep. Set its limits |
| Brake minus switch Q6 | DMN10H120SE | 100 V, 3.6 A. Fits with D6 | Follows U8 | No avalanche rating if D6 is gone | Keep, or choose a rated part |
| Driver U8 | UCC27517 | Fits | Output held low until about 4.2 V | Q6 weakly driven if 12 V sags | Keep |
| D5 | ES1D | 1 A average against about 0.5 A | – | Open: destroys Q5 | Double it |
| D6 | SMCJ58A | Fits while holding. Marginal while opening | – | Open: hidden | Larger part |
| Clamp comparator U10 | TLV3202 | Fits | Nothing promised under 2.7 V | Stuck low: hidden until start test | Keep |
| Bus chips | TCAN1042HGV | 70 V on the bus pins. Fits | Silent if its pins float | Dead: joints pause | Keep |
| Angle chip | MA600 | Fits once programmed | About 0.25 ms (typical) | Magnet lost: no flag on the pulse wire | Change type or program |

## Findings

Each row of evidence below is a maker's specification unless marked otherwise. "Hand" means our own arithmetic.

### Angle chip

**1. The MA600 has no pulse output as delivered.**
- **Value:** the interface setting INTF_SEL is 000 from the factory. The six output pins then carry motor-commutation and incremental signals. The pulse signal needs 001, 010 or 111.
- **Source:** [MPS MA600 Rev 1.0](https://www.monolithicpower.com/en/products/ma600.html), p. 25 table 10 (register 14 is 0) and p. 36 table 29.
- **Confidence:** high, two tables agree.
- **Affects:** STOPBOARD.md line 71, and the first-joint build steps. Neither says that the chip must be programmed. The pulse wire cannot do it: it needs the chip's serial plug.

**2. The pulse rate must be 1 kHz, so read the rate setting back too.**
- **Value:** on the MA600, setting PWMF = 1 means 1 kHz, and 0 means 250 Hz. It leaves the factory with 1.
- **Source:** MA600 Rev 1.0 p. 7, p. 25 and p. 34 table 24.
- **Why it matters:** our program accepts only periods of 0.94 to 1.06 ms (`stopboard.c`, near line 184, code reading). At 250 Hz it would see no angle at all. That is safe, but the brake would never open.
- **Confidence:** high for the MA600.
- **MA600A, the successor:** rate and factory setting **unverified**. We found no sheet that we may use. Do not swap the types without reading the setting back.
- **Note:** a search result showing the maker's own page marks the MA600 as not recommended for new designs and offers the MA600A. The page itself did not load for us. **Confidence:** medium.

**3. The pulse wire cannot say "magnet gone".**
- **Value:** the error band in the pulse reports three faults: stored settings damaged, memory access, and parity. We found no field-strength flag in the MA600 sheet.
- **Source:** MA600 Rev 1.0 p. 24 (register 26) and p. 34. Searched the sheet for "field", "MGL", "MGH" and "weak".
- **Good news:** the error mode is on by default. A chip with damaged settings sends a count of about 12, and our program rejects everything under 15 (code reading).
- **Confidence:** medium. A search of the text can miss a figure.
- **Affects:** STOPBOARD.md "angle chip frozen". A lost magnet is a more likely form of that fault than a chip that repeats one value. That ranking is our judgment.

### Wires and processor pins

**4. Battery voltage on a signal wire goes through to chips that stand 4.0 to 6.5 V.**

| Input | Chip limit | Source |
|---|---:|---|
| Health receiver U6 | 6.5 V | [TI SN74LVC1G17](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf) Rev Y p. 4 |
| Processor pins of type TT_a: PA1, PA3, PA4, PA5, PC5, PE7 and others | 4.0 V | [ST DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474ve.pdf) p. 82 table 14 |
| Processor pins of type FT | supply + 4.0 V | same |

- **Hand:** the health wire at 37.8 V feeds U6 through 10 kΩ. U6 has no listed clamp to its supply, only one for voltages below ground. So the resistor limits the current to under (37.8 − 6.5) V / 10 kΩ = 3.1 mA, but does not hold the pin under 6.5 V.
- **The angle wire is worse.** Our wire table shows it going straight to a timer input. The parts list has no resistor there.
- **Consequence:** one shorted angle wire may kill the processor, not only one angle. Our break-by-break walk counts it as one lost angle.
- **Confidence:** high for the limits. Medium for the consequence, because the circuit is not drawn.
- **Affects:** STOPBOARD.md lines 71, 94 and 220.

**5. Some sense pins allow no current from above.**
- **Value:** 0 mA of positive injected current on TT_a pins.
- **Source:** DS12288 Rev 6 p. 127 table 53.
- **When it happens:** the drive's 3.3 V can be present while the board has no power. The "drive 3.3 V" and "reset lead" senses then push into an unpowered processor.
- **Fix:** a large series resistor and a clamp, or a divider that keeps the pin under the board's supply.
- **Confidence:** high for the limit, medium for the case.

**6. The stop button loop uses one of the three most sensitive pins.**
- **Value:** PF10, PB8 and PC10 tolerate 0 mA of negative injected current. Every other listed pin tolerates 5 mA.
- **Source:** DS12288 Rev 6 p. 127 table 53. Our choice of PC10: [`pins.csv`](../../../../independent/commercial/studies/boardfirmware/pins.csv).
- **Why it matters:** the button wire is long and leaves the board. Noise that pulls it below ground can upset the chip.
- **Confidence:** high. The fix is free: the 100-pin part has spare pins.

**7. Two processor pins can wake with a 5.1 kΩ pull-down.**
- **Value:** PB4 gets it if PA10 is high, PB6 if PA9 is high. This is meant for USB-C.
- **Source:** DS12288 Rev 6 p. 72 note 6. RM0440 Rev 9 p. 255 recommends switching it off in all cases. Page 2063 asks for PA9 and PA10 to be grounded when it is not used.
- **Our case:** PB4 is the transmit pin of bus 3. PA9 and PA10 are not in our pin list, and the program never sets the bit UCPD1_DBDIS (code reading).
- **Hand:** 5.1 kΩ against the pin's own pull-up of about 40 kΩ gives 3.3 × 5.1 / 45.1 = 0.37 V. The bus chip reads that as "drive the bus". Its own timeout ends this after 1.2 to 3.8 ms (TI TCAN1042HGV, SLLSES7D, p. 12).
- **Confidence:** high for the mechanism. Low for how often a floating PA10 reads high.

**8. A maker's erratum fits our start-up code.**
- **Value:** after a system reset, the first access to a memory block can fail if it is a write. The write is then lost.
- **Source:** [ST ES0430 Rev 10](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) p. 10, section 2.2.6. The maker calls it rare. The cure is one dummy read per block.
- **Our case:** `Reset_Handler` in `board_g474.c` writes its variables without reading first (code reading). One word could keep its old value.
- **Also:** section 2.7.11 (p. 17) says converters that run at the same time can disturb each other. Our program starts three together.
- **Confidence:** high that the sheet says so. Low that it would matter here, because most state is written again.

### Timers, latch and receivers

**9. The timer chip is better specified than our page says.**
- **Value:** 100 to 110 µs at 10 kΩ and 10 nF, and 1.0 to 1.1 ms at 10 kΩ and 100 nF, from −40 to 125 °C.
- **Source:** [TI SN74LVC1G123, SCES586E](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) p. 7, section 5.9.
- **A catch:** the maker's own typical curve (p. 9, fig. 5-6) reads about 0.985 for 10 nF at 3.3 V. That is just under the printed "minimum". So trust the upper limit more than the lower one.
- **Our setting:** we use 1 nF and a factor of 1.15. The curve reads about 1.11 at 3.3 V. That gives 200 kΩ × 1 nF × 1.11 = 222 µs, not 230 µs.
- **Better:** 22.6 kΩ × 10 nF × 0.985 = 223 µs. With a 5 % capacitor and 1 % resistor, about ±10 % looks enough. We allowed ±25 %.
- **Advice from the maker:** use one of the tested capacitor values ([TI SLVA720A](https://www.ti.com/lit/an/slva720a/slva720a.pdf) p. 4).
- **Confidence:** medium, because of the catch and because our resistor is not a tested value.

**10. For U3 and U4 the parts list and the simulation are two different circuits.**
- **Value:** the list says SN74LVC1G123. The simulation has a diode, 100 kΩ and about 0.45 µF, read by a Schmitt gate.
- **Source:** STOPBOARD.md line 312 against `circuits.py`, section 4 (code reading).
- **Why it matters:** the 34 to 56 ms and 3.2 to 5.3 ms in our limits belong to the second circuit only.
- **They also fail differently.** A one-shot must catch an edge. If it misses the edge, there is no delay and the drive is reset before the brake grips. The RC delay has no edge to miss, but it needs a capacitor that stays charged.
- **Confidence:** high.

**11. The run latch must never be started through its preset pin.**
- **Value:** on the SN74LVC1G74, preset low and clear low together give output high.
- **Source:** [TI SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) Rev G p. 10 table 8-1. An older parts list of ours (`mincustom/bom.csv`) names this chip. STOPBOARD.md names none.
- **Why it matters:** a start wire stuck low would then hold "run" against the stop button.
- **Do this:** start by a clock edge with data high. Let the alive timer, button and power watcher pull clear low.
- **Start-up:** we found no promise about the output state after power-up. The timer chip does promise a clean low start (SCES586E p. 12). So let U1 hold U2 cleared.
- **Confidence:** high for the table, medium for "no promise" (text search).

**12. Nobody has chosen the power watcher U11.**
- **A candidate we already hold a sheet for:** [TI TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf). It runs from 1.8 to 18 V, with thresholds within 1 %.
- **Use only output A for "power good".** At low supply, output A is pulled low, but output B lets go (p. 6 note 3 and p. 12). With a pull-up resistor, B would then say "good".
- **It needs up to 450 µs** after power-up before its answer counts (p. 6).
- **It should watch 12 V as well as 3.3 V.** Q6's resistance is specified only from 6 V of gate voltage (Diodes DMN10H120SE p. 2). U8 starts already at about 4.2 V (TI UCC27517 p. 6). Between them Q6 may run hot.
- **Confidence:** high for the ratings, medium for the fit.

**13. In reset, every order pin floats.**
- **Value:** pins are floating inputs during and after reset, unless noted (DS12288 Rev 6 p. 56). Reset lasts 250 µs typical, 400 µs at most, after power returns (p. 85).
- **Our case:** the program's comment relies on outside pull-downs. The parts list has none. We count 16 + 5 order pins and 4 brake pulse pins.
- **Already safe:** Q5's input has its own pull-down (TI TPS1H200A-Q1 p. 6). U8's output stays low with a floating input (UCC27517 p. 4).
- **Not safe by itself:** the gates of Q3 and Q4, the start pin of U2 and the inputs of any plain logic gate.
- **Confidence:** high.

**29. The health receiver has almost no margin at the c1's rate.** We checked its threshold only at 3.0 V. At 3.3 V the upper threshold is about 1.92 + (0.3 / 1.5) × (2.74 − 1.92) = 2.08 V, and 2.17 V at 3.465 V (SN74LVC1G17 p. 6, straight line between table rows).
- The pulse at the c1's rate reaches 2.18 V, or 2.12 V with a 10 % larger capacitor (our simulation).
- So the margin is 0.04 V at 3.3 V, and gone at 5 % high supply. That worst case also assumes a drive that gives only 3.0 V.
- At half that rate the pulse reaches 2.54 V, which is enough.
- **Fix:** a smaller capacitor for the c1. That costs noise margin, so it must be recalculated.
- **Confidence:** medium.

### Brake switch and coil

**14. The held brake gets about 7.3 V.**
- **Our case:** the program uses 1667 of 5000 counts, or 33.3 % (`board_g474.c` line 114).
- **Hand:** 0.333 × (24 − 0.77 A × 0.3 Ω) − 0.667 × 0.88 V − 0.77 A × 0.1 Ω = 7.92 − 0.59 − 0.08 = **7.3 V**. The 0.88 V is D5 (Vishay ES1D p. 2).
- **Limit:** mayr asks for 8 V (B.8981.EN p. 15) and names a ±10 % tolerance on coil voltage (p. 20). That is 7.2 V at least.
- **More spread:** Q5's on and off delays may each be 20 to 90 µs (TPS1H200A-Q1 p. 7). A 70 µs difference in a 5 ms period is 1.4 %, or about ±0.35 V.
- **Fix:** (8 + 0.88 + 0.08) / (24 − 0.23 + 0.88) = 0.363, so about 1820 counts.
- **Confidence:** medium. Whether the brake would really creep shut at 7 V is unknown.

**15. One opening brake and three held ones overload the 24 V converter.**
- **Hand:** 60.6 W / 24 V = 2.5 A for the opening coil. Each held coil takes 0.77 A for a third of the time, or 0.26 A on average. Sum: 2.5 + 3 × 0.26 = **3.3 A**.
- **Limit:** the LM5013 is listed for 3.0 A nominal and 3.5 A at most ([TI SNVSCB3](https://www.ti.com/lit/ds/symlink/lm5013.pdf) p. 6).
- **Peak:** the program starts the pulse timers one line apart, so all pulses rise together. The peak is 2.5 + 3 × 0.77 = 4.8 A for 1.7 ms. The converter's own peak limit is 3.7 to 5 A (p. 7).
- **Fix in the program:** shift the pulses by a third of a period. The peak falls to about 3.3 A, apart from short overlaps. Two brakes share one timer, so one of them needs the opposite pulse mode. The average stays, so the converter is still above its nominal current.
- **Confidence:** medium. Mayr's 60.6 W is at one coil temperature. A cold coil takes more.

**16. Q5 has no current margin with this coil.**
- **Value:** 2.5 A nominal (TPS1H200A-Q1 p. 4) against 2.5 A for the coil.
- **Cold, by hand:** copper loses about 0.39 % of its resistance per °C (textbook value). At 0 °C instead of 20 °C the coil takes about 2.7 A.
- **For how long:** 140 ms per opening. Heat is not the problem: 2.7² × 0.4 Ω = 2.9 W at most.
- **Its built-in limit is loose:** 3.5 to 6 A (p. 5). Our rule says that over 5 A only the battery can be the source. A shorted coil can break that rule.
- **Fix:** a resistor sets the limit. 0.8 V × 2500 / 3.3 A = 606 Ω, within 10 to 15 % (p. 6).
- **Confidence:** high for the ratings.

**17. Q5 can switch itself on again.**
- **Value:** after a current limit it holds, latches off, or retries every second. One pin decides (p. 12 to 13).
- **Our page does not say which.** In retry mode the brake coil would get 40 ms of current each second.
- **Heat protection always recovers by itself** (p. 16). So the program must notice missing brake current and drop the order.
- **Its fault pin is not in our pin list.** It would report a broken coil wire and a shorted one.
- **Confidence:** high.

**18. If D5 opens, Q5 is overloaded within one pulse.**
- **Hand:** with D5 gone, Q5's own clamp carries the coil current. It holds at least 45 V (p. 5). The energy in one 3.3 ms gap is about 45 V × 0.8 A × 3.3 ms = 0.12 J.
- **Limit:** 40 mJ for a single pulse (p. 4). So this is about three times the rating, 200 times a second.
- **Result:** Q5 may fail shorted. That is our "stuck on" case, with a brake that needs up to 81 ms.
- **Affects:** STOPBOARD.md line 129, which says "kept".
- **Confidence:** medium. The overload is clear. How Q5 then fails is a guess.

**19. An open D6 is not harmless at the next stop.**
- **Hand:** the held coil stores ½ × L × I². With 0.42 to 1.35 H and 0.84 A that is 0.15 to 0.48 J. The coil size is our estimate from mayr's times.
- **Where it goes:** into Q6, by avalanche above 100 V. The sheet gives no avalanche energy (DMN10H120SE, text of all pages searched).
- **Result:** the stop itself is quick, even quicker. But it may destroy Q6, and nobody has noticed the open D6.
- **Affects:** STOPBOARD.md lines 128 and 157.
- **Confidence:** medium.
- **A cheap check:** the time from "off" to zero current differs between 70 V and over 100 V. The board already measures that current, but under Q6, where it vanishes at once. A sense point on the plus side would be needed.

**20. D6 is marginal when a stop comes while the brake is opening.**
- **Hand:** 2.5 A × 72 V = 181 W at the start, falling to zero in 13 to 41 ms.
- **Heat:** the maker's typical heating curve reads about 0.85 °C/W at 13 ms and 1.5 °C/W at 41 ms (Vishay SMCJ p. 4 fig. 5, read by eye). For a falling pulse the peak rise is about 0.47 of the full product. That gives **72 to 128 °C**.
- **Limit:** 150 °C (p. 1). Starting at 25 °C it ends at 97 to 153 °C. Starting at 60 °C it ends at 132 to 188 °C.
- **Holding only:** 60 W for 5 to 15 ms, a rise of about 14 to 25 °C. No problem.
- **Fix:** two 30 V parts in series share the heat, or one part of a larger size.
- **Confidence:** low to medium. The curve is typical, read by eye, and the coil size is an estimate.

**21. Battery voltage on the brake plus wire lifts the whole 24 V rail.**
- **Value:** Q5 then conducts backwards through its own diode, rated 2 A for under a minute (TPS1H200A-Q1 p. 6 and p. 19).
- **Hand:** the rail rises to about 37.8 − 0.7 = 37 V. All four brakes, the button loop and the converter's output parts see it.
- **Q5 itself is close to its limit:** 40 V operating, 42 V absolute (p. 4). Our branch can reach 42.3 V with a working clamp.
- **Not in our walk,** which treats this as one joint's trouble.
- **Fix:** 24 V rail parts rated for at least 50 V, and an alarm on the rail reading that is already planned.
- **Confidence:** medium.

**22. Wear makes the brake open later than our timing.**
- **Value:** the opening time doubles by the end of the lining's life, and switching times vary by ±20 % (mayr p. 18).
- **Hand:** 70 ms becomes 140 ms, which equals our whole 24 V time. Mayr asks for at least twice the opening time.
- **Result:** a worn brake may not open fully before the voltage drops. The drive then pushes against it.
- **Confidence:** high for the maker's numbers.

### Parts that pass

**23. The reset pull is sound.** The BSS138 has 50 V and ±20 V gate limits, and a threshold of 0.8 to 1.5 V at 1 mA (onsemi Rev 7 p. 2). It must sink only about 0.13 mA after the first moment.
- Its resistance is not specified at 3.3 V of gate voltage, only at 4.5 V and 10 V. The threshold row covers our small current.
- Battery voltage on the drive's 3.3 V lead exceeds the 20 V gate limit of Q1. Add a gate clamp. **Confidence:** high.

**24. The gate driver has the right habits.** Its output stays low without supply and with a floating input. It reads 2.4 V as high, so 3.3 V logic drives it (UCC27517 p. 4 and 6). **Confidence:** high.

**25. The clamp comparator is accurate enough.** Its offset is 6 mV at most over temperature (TI TLV3202 p. 6). With a 2.5 V reference that is 6 mV × 40.8 / 2.5 = 0.1 V on the supply.
- Its own hysteresis is only 1.2 mV, or 0.02 V. The 1 V we want needs an outside resistor. **Confidence:** high.

**26. The bus chip fails quietly.** Floating pins put it in standby (TCAN1042HGV, SLLSES7D, p. 20). A stuck transmit line is dropped after 1.2 to 3.8 ms (p. 12). It does not stop a program that sends too many proper messages. **Confidence:** high.

**27. The processor's own watchdog is looser than our figure.** Its clock runs at 29.5 to 34 kHz (DS12288 p. 122). By hand, 164 counts take 4.8 to 5.6 ms, not exactly 5.12 ms. The alive timer is faster anyway. **Confidence:** high.

**28. The alive timer cannot see a processor that toggles too fast.** Any edge restarts it. A window watchdog could see this, but TI's TPS3430 needs at least 9.35 ms for its shortest upper limit that we found (p. 6). That is too slow for our 3 ms. **Keep U1.** Let the trick question cover the rest. **Confidence:** medium, one chip checked.

### Which file each finding touches, and what kind of evidence it is

| Findings | Project file | Evidence |
|---|---|---|
| 1, 2, 3 | topics/STOPBOARD.md, studies/boardfirmware/fw/stopboard.c, joint/outside/PARTS.md | maker's specification, code reading |
| 4, 5, 6 | topics/STOPBOARD.md wire table, studies/stopspec/walk.py, boardfirmware/pins.csv | maker's specification, estimate for the consequence |
| 7, 8, 27 | boardfirmware/fw/board_g474.c, pins.csv, topics/BOARDFIRMWARE.md | maker's specification, code reading |
| 9, 10, 29 | studies/stopspec/circuits.py, limits.json, parts.py | maker's specification, our simulation |
| 11, 12, 13, 28 | topics/STOPBOARD.md parts table | maker's specification |
| 14, 15 | boardfirmware/fw/board_g474.c, topics/STOPBOARD.md | code reading, hand estimate |
| 16 to 22 | topics/STOPBOARD.md, studies/stopspec/walk.py | maker's specification, hand estimate |
| 23 to 26 | topics/STOPBOARD.md parts table | maker's specification |

## Evidence against this board

- **Part count.** The checks above add about 40 small parts to the logic board (estimate: 25 pull-downs, the rest clamps and diodes). Each is one more thing to solder wrongly.
- **Shared parts.** One processor, one 24 V rail and one latch serve four joints. Findings 4, 15 and 21 each turn one joint's fault into four.
- **A plain relay has none of these pin problems.** That comparison belongs to the neighbouring page.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| STOPBOARD.md 71, 328 | MA600 gives 1 kHz pulses | Only after programming (MA600 p. 25, 36) |
| STOPBOARD.md 312, 331 | Timer length only as a typical curve | A table with limits exists (SCES586E p. 7), with a small conflict inside the sheet |
| STOPBOARD.md 280 | Factor 1.15 | About 1.11 at 3.3 V (p. 9 fig. 5-6) |
| STOPBOARD.md 312 | U3 and U4 are SN74LVC1G123 | Our own simulation used an RC delay |
| STOPBOARD.md 70 | Held at an average of 8 V | About 7.3 V by hand |
| STOPBOARD.md 198 | 3 A "for sure" is enough for one coil at a time | 3.3 A with three others held |
| STOPBOARD.md 129 | D5 open: stop kept | Q5 gets about three times its pulse rating |
| STOPBOARD.md 157 | Open D6 is harmless alone | The next stop puts 0.15 to 0.48 J into an unrated Q6 |
| STOPBOARD.md 220 | Pulse needs 1.92 V. 10 kΩ protects the chip | 2.08 V at 3.3 V. 10 kΩ does not protect against a lasting battery short |
| BOARDFIRMWARE.md, time table | Own watchdog 5.12 ms | 4.8 to 5.6 ms |
| STOPBOARD.md 327 | Source is the sheet of the TCAN1042HGV-Q1 (car version) | The stored file is SLLSES7D, the sheet of the plain TCAN1042HGV. Same family, but name the part we mean |

## What remains unknown

- Whether a 4 N·m mayr brake stays fully open at 7 V, hot and worn.
- The coil's inductance. Findings 18 to 20 depend on it.
- How Q5 and Q6 fail when overloaded: open or shorted.
- What the angle chip puts on its pulse pin with a weak or missing magnet.
- Whether PA10 really floats high on a finished board.
- Everything about the MA600A. We found no sheet that we may use.
- The chips for U2, U7, U11 and U12. A sheet for SN74AHCT1G08 is stored, but no page names its place.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**A. What does the angle chip send without a magnet?**
- Why: decides whether a lost magnet looks like a joint at rest.
- Method: programmed chip on a bench supply, no motor. Record the pulse while the magnet is moved away.
- Expected: a noisy or fixed angle with no error mark.
- Would change our minds: the pulse stops or marks an error.
- Load: hardware. Priority: high.

**B. Hold voltage of the brake.**
- Why: findings 14 and 22.
- Method: brake alone on a bench, no load. Open at 24 V, then lower the voltage until it closes. Repeat warm.
- Expected: it lets go well under 7 V.
- Would change our minds: it lets go above 6.5 V.
- Load: hardware. Priority: high.

**C. Coil inductance.**
- Why: sets D6, Q5 and Q6.
- Method: apply 8 V to the coil and record the current rise. The time to 63 % times the resistance is the inductance.
- Expected: 44 to 141 ms, so 0.42 to 1.35 H.
- Would change our minds: over 141 ms.
- Load: hardware. Priority: high.

**D. Walk the breaks again with new cases.**
- Why: findings 4, 18, 19 and 21 are chains of two failures from one cause.
- Method: add to the break walk: angle wire at battery kills the processor, D5 open turns into Q5 shorted, D6 open turns into Q6 shorted at the next stop, plus wire at battery lifts the 24 V rail.
- Expected: no stop is lost, but more turn "weaker", and four joints stop instead of one.
- Would change our minds: any new "lost".
- Load: light. Priority: high.

**E. Real delay circuit.**
- Why: finding 10.
- Method: simulate both versions of U3 and U4, with a missed edge and a short supply dip.
- Expected: the RC version keeps its delay through a dip. The one-shot does not.
- Would change our minds: the RC version resets early after a dip.
- Load: light. Priority: medium.

**F. Health filter at 3.3 V.**
- Why: the margin at the c1's rate.
- Method: rerun the existing pulse and noise circuits with thresholds at 3.135, 3.3 and 3.465 V, for 1.0, 1.5 and 2.2 nF.
- Expected: 1.5 nF passes both tests at an assumed 50 pF per metre.
- Would change our minds: no value passes both.
- Load: light. Priority: medium.

## Sources opened

| Source | What we read |
|---|---|
| TI SN74LVC1G123, SCES586E | p. 1 to 16: ratings, timing, curves, function table |
| TI SLVA720A | whole text: how the timer works, tested values |
| TI SN74LVC1G17 Rev Y | p. 4 to 6: limits and thresholds |
| TI SN74LVC1G74 Rev G | p. 10 and 11, and a text search |
| TI TPS3700 Rev G | p. 6 and 12 |
| TI TPS3430 Rev A | p. 6 |
| TI TPS1H200A-Q1, SLVSEE0E | p. 3 to 7 and 11 to 22 |
| TI UCC27517, SLUSAY4D | p. 4 to 7, and a search for lockout and floating inputs |
| TI TLV3202 Rev C | p. 4 to 6 |
| TI TCAN1042HGV, SLLSES7D | p. 1, 6 to 12 and 20, in extracts |
| TI LM5013, SNVSCB3 | p. 1 to 7, in extracts |
| onsemi BSS138 Rev 7 | p. 1 to 3 |
| Diodes DMN10H120SE | p. 1 and 2, and a text search |
| Vishay SMCJ (Jan 2024) and ES1 (Apr 2020) | ratings and curves |
| mayr B.8981.EN | p. 15 and 18 to 22 |
| ST DS12288 Rev 6 | p. 56 to 63, 72, 82 to 85, 122, 127, 128, 133 |
| ST RM0440 Rev 9 | p. 255 and 2063, plus searches |
| ST ES0430 Rev 10 | summary tables, sections 2.2.6 and 2.7.11 |
| MPS MA600 Rev 1.0 | p. 5 to 7, 24 to 26, 34 to 36 |
| Our own code | `circuits.py`, `parts.py`, `signals.csv`, parts of `walk.py`, `board_g474.c`, parts of `stopboard.c`, `pins.csv` |

**Could not open:** the maker's product pages for MA600 and MA600A. They answered with an error. Their status comes from a search result.

**Set aside:** the only MA600A sheet we hold is marked confidential. Nothing on this page comes from it.

**Not checked here:** the branch switch, its driver and fuse, and the relay idea. Other pages cover them.
