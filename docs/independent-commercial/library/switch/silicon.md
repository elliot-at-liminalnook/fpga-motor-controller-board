# Chips that could give each joint its own supply switch

**Later corrections.** The TPS4800 is no longer the first choice: its latch needs a timer capacitor, which slows the trip (about 14 to 15 µs per nF, TI equation 8). F6 is wrong that the eFuses have no slew problem. The heavy joint peak is 41 to 43 A, not 38.6 A. Card 4 rests on a different fault (WHOLELEG 217). See [REPORT](REPORT.md) and [SECOND](SECOND.md).

**Real parts exist, and one newer family removes a printed limit that blocks our present switch.** If we build a switch per joint, start from the TI TPS4800-Q1 driver with two or more 100 V transistors in parallel. Its data sheet prints no speed limit on the supply pins. Our present driver, the TPS48111-Q1, prints 60 V/µs, and our own simulation breaks it. A missing limit is not proof of safety. Builders on the maker's forum report dead or misbehaving chips from both families (F13), so test before you trust either.

**The newer chip is slower, and that sets a rule for the wiring.** It opens within 4 µs of a short, against 1.6 µs. By hand, two transistors then need at least about 0.25 µH of wire between switch and short. With only 0.1 µH the current reaches about 1,250 A, above their pulse rating.

**A heavy joint does not need a 60 A supply switch.** 60 A is motor current. Our own sums give 38.6 A from the supply at the worst peak. The loss is about 0.7 W while moving normally and 7 W at that peak.

**Use one transistor direction, not two back to back.** The second direction blocks returned braking energy and doubles the transistor loss. The [regen page](regen.md) reaches the same answer by another route.

**Nothing here says that we should fit 24 of them.** The [failures page](failures.md) argues that "brake and reset, leave the neighbours on" needs no switch. This page only says what to use if a switch is wanted.

Written 2026-12-23. Nothing was built, simulated or measured for this page. Currents marked "by hand" are estimates.

## Words

- **High-side switch:** a transistor in the plus wire between battery and drive.
- **Controller (or driver):** the chip that measures the current and turns the transistor on and off.
- **Smart switch or eFuse:** controller and transistor in one package.
- **Hot-swap controller:** a chip made for plugging boards into a live supply. It limits the charging current.
- **Back to back:** two transistors in series facing opposite ways. One alone always conducts backwards through its built-in diode.
- **Absolute maximum:** the limit beyond which the maker says damage may occur.
- **Slew:** how fast a voltage changes, in V/µs.

## The parts side by side

Battery 37.8 V, clamp 42.3 V, drive limit 54 V. "Opens" is from crossing the trip level to the gate being pulled down.

| Part | Works to / absolute maximum | Opens after a short | Fits a heavy joint? |
|---|---|---|---|
| TI TPS48111-Q1 (our present choice) | 80 / 100 V | 1.16 µs typical, 1.6 max | Fast, but 60 V/µs printed limit on supply pins |
| TI TPS4800-Q1 | 95 / 100 V | 4 µs max | **First choice to test.** Short trip only, no slow overload trip |
| TI TPS4810-Q1 | 95 / 100 V | 4.3 µs max | Two separate drivers, for back to back |
| TI TPS4816-Q1 | 95 / 100 V | 3.9 µs typical, 5 max | Adds a fuse-like overload curve, precharge output and a current-direction pin |
| TI TPS1214-Q1 | 73 / 74 V | 3.9 µs typical, 5 max | Usable. Less voltage room, no gain over TPS4816 |
| TI TPS1211-Q1 | 40 / 45 V | 4 to 5 µs (TPS12110) | **No.** The clamp alone reaches 42.3 V |
| TI LM74930-Q1 (ideal diode plus switch) | 65 / 70 V | 3.5 µs typical, 5.5 max | No clear gain. Blocks returned energy unless told not to |
| ST VNF1048F | 60 / 70 V | 5 µs delay, plus up to 2.6 µs for the gate | Possible. Needs a processor link (SPI) |
| TI TPS1685 / TPS1689 (eFuse) | 80 / 90 V | 0.21 µs typical | Two in parallel carry 40 A. **Output may not rise 0.3 V above input,** a problem with braking motors |
| TI LM5069 (hot swap) | to 100 V absolute | 0.44 µs typical, 1.2 max, no load on the gate | Weak gate pull-down, 45 to 175 mA |
| TI TPS2490 (hot swap) | to 100 V absolute | 1.2 µs, with a small 2 nF gate | Used in the open mjbots board |
| Infineon BTH50030 / BTH50015 (smart switch) | unverified | unverified | Data sheet refused automated access |

Sources and pages are in the findings.

## What it would change in our design

1. **Swap the driver in the plan before drawing the branch board.** Compare TPS4800-Q1 and TPS4816-Q1 on the bench against the TPS48111-Q1. This applies to a leg switch too, not only to a switch per joint.
2. **Size a heavy joint's switch for about 40 A, not 60 A.** With a 0.5 mΩ sense resistor and a 40 mV setting, the TPS4800 trips between 62 and 98 A. That is 1.6 to 2.5 times the 38.6 A peak.
3. **Keep the diode path back to the supply.** One transistor direction only.
4. **Write a minimum wire inductance into the design,** or fit a third and fourth transistor. See the hand sum below.
5. **Do not use the overvoltage input of these chips to open the switch.** Braking raises the voltage, and the joint would lose its supply because it braked. This is our design judgement.
6. **Test the trip at every start.** TPS4800, 4810, 4813 and TPS1214 have a pin for exactly that (SCP_TEST). [STOPBOARD](../../topics/STOPBOARD.md) lists a shorted sense resistor as a fault found only at the next start.
7. **Start from the open mjbots schematic.** mjpower-ss has three 100 V transistors all drawn the same way round, a surge diode and an output diode. It is one 45 A board for a whole branch, so a per-joint version would be smaller.

## Hand sums

**Current when the switch opens.** Loop resistance 12.5 mΩ, the value in our `branch.py`. Full short current 37.8 V / 0.0125 Ω = 3,024 A. Trip at its highest, 98 A. After a delay t the current is 3,024 − 2,926 × e^(−t·R/L).

| Wire to the short | TPS48111, 1.6 µs | TPS4800, 4 µs | Allowed pulse: 2 / 4 of CSD19532Q5B |
|---|---:|---:|---:|
| 0.5 µH | 213 A | 376 A | 800 / 1,600 A |
| 0.1 µH | 628 A | **1,249 A** | 800 / 1,600 A |

- Example: 4 µs × 0.0125 Ω / 0.5 µH = 0.1. e^(−0.1) = 0.905. 3,024 − 2,926 × 0.905 = 376 A.
- For two transistors with 20% room (640 A), the sum gives 0.24 µH. Our pages reckon about 1 µH per metre of lead, so this is roughly 25 cm.
- Gate fall time is left out: 2 × 62 nC at 2 A is 0.06 µs.
- The real transistor also limits its own current. That lowers the peak and adds heat. We did not count it.

**Loss in one heavy joint's switch.** Two CSD19532Q5B in parallel: 4.9 mΩ / 2 = 2.45 mΩ cold, times 1.75 when hot (125 °C, read by eye) = 4.29 mΩ. Plus 0.5 mΩ sense = 4.79 mΩ.

| Supply current | One direction | Back to back |
|---|---:|---:|
| 12.2 A, both heavy joints moving, per joint | 0.71 W | 1.35 W |
| 38.6 A, worst peak | 7.1 W | 13.5 W |

**Price of the silicon for one joint.** From our own parts list: driver $4.50 (TPS48111 price, the TPS4800 price was not found), two transistors $3.32, sense resistor $1.97, input capacitor $2.15, output diode $0.60. Sum $12.54. For 12 leg joints $150, for 24 joints $301. Board, connectors, assembly and engineering hours come on top and will be the larger part.

**Charging empty drive capacitors.** 1.2 mF at 37.8 V holds 0.86 J, and the switch must absorb the same amount. At a steady 1 A it takes 45 ms and starts at 38 W. One CSD19532Q5B at 40 V allows roughly 2 A for 10 ms and well under 1 A for ever (by eye from its chart). That is too close. Use a precharge path, or close all joint switches before the main precharge starts (card 3).

## Findings

**F1. Our driver's speed limit is new.**
- Value: 60 V/µs on pins VS, CS+, CS− and ISCP. Added in revision E, April 2026.
- Source: TI SLUSEE5E, p. 7 and revision history p. 42, [TPS4811-Q1](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf). Evidence: maker's specification.
- Confidence: high, both pages read. Affects: `topics/SHORT.md`, `ARCHITECTURE.md`.
- Older copies of the data sheet do not warn about it. TI does not say why it was added.

**F2. The newer family prints no such limit.**
- Value: pins VS, CS+, CS− allow −65 to +100 V. CS+ to CS− allows −1 to +100 V on TPS4800 and TPS4810, against ±0.3 V on TPS4811.
- Source: TI SLUSEZ1B p. 5 (March 2026), [TPS4800-Q1](https://www.ti.com/lit/ds/symlink/tps4800-q1.pdf). TI SLUSEW1C p. 6 (June 2026), [TPS4810-Q1](https://www.ti.com/lit/ds/symlink/tps4810-q1.pdf). Evidence: maker's specification.
- Confidence: high for what is printed, **low that the chips are immune**. The TPS4810 sheet was revised two months after TI added the limit to the TPS4811, and still has none. That is a hint, not a promise.
- The wide sense-pin rating also removes the problem of 0.6 V on pins that allow 0.3 V. The TPS4816 does not share it: −0.3 to 0.4 V (TI SLUSFM0 p. 7).
- Affects: `topics/SHORT.md`, `topics/STOPBOARD.md`.

**F3. The TPS4800 opens within 4 µs, the TPS48111 within 1.6 µs.**
- Conditions: 47 nF gate load, no timer capacitor. TPS4800 sinks 2 A, TPS4811 sinks 4 A.
- Source: SLUSEZ1B p. 7. SLUSEE5E pp. 8, 10. Evidence: maker's specification. Confidence: high.
- TI shows a measured short on TPS4800 with a 15 A trip (Figure 8-9, p. 26). It does not print the wire inductance.
- Affects: the wire rule above.

**F4. TI draws the TPS4800 in front of a motor bridge at 48 V.**
- Source: SLUSEZ1B Figure 7-8, p. 17. Its worked example is 20 A with a 60 A trip, sensing the transistor's own voltage (pp. 22–23). Evidence: maker's specification. Confidence: high that it is intended, low that it was tested with a braking motor.
- Sensing the transistor saves the sense resistor. Its resistance grows about 1.75 times when hot, so the trip point falls as it warms. We would keep the resistor.
- The TPS4800 has only the short trip. A slow overload must be caught by our processor or by a fuse.

**F5. The TPS4816-Q1 can tell which way the current flows.**
- Value: current reading ±2% at 30 mV, a direction pin, a fuse-like overload curve, a precharge driver. Trip 3.9 µs typical, 5 µs max. Gate sink 2 A.
- Source: [TPS4816-Q1](https://www.ti.com/lit/ds/symlink/tps4816-q1.pdf) pp. 1, 4, 11. Evidence: maker's specification. Confidence: high.
- Why it helps: our rule drops the contactor only if current flows *out of the battery* after a cut (`STOPBOARD.md`, stop rule 4). This chip reports that directly.

**F6. The integrated eFuses are by far the fastest, but dislike motors.**
- Value: 0.214 µs typical on a hard short, 3.5 mΩ typical and 6.1 mΩ max hot, 20 A each. TI's example runs parallel parts at 80 A and charges 1 mF.
- Against: output absolute maximum is input + 0.3 V.
- Source: TI SLVSHA1D pp. 6, 8, 9, 11, 39, [TPS1685](https://www.ti.com/lit/ds/symlink/tps1685.pdf). TI SLVSHO1B pp. 6, 8, 12, [TPS1689](https://www.ti.com/lit/ds/symlink/tps1689.pdf). Evidence: maker's specification. Confidence: high.
- By hand, returned current is harmless while the part is on: 23.5 A through two parts is under 0.1 V. When it is off, or when the shared cable is shorted, the drive's capacitors push the output a diode drop above the input. That is over 0.3 V. A Schottky diode across the part would not clearly stay below 0.3 V either.
- *Corrected:* the slew question is open here too. The TPS1685 allows 500 V/µs at most (p. 6) and recommends 100 when plugging in (p. 7). The TPS1689 recommends 100 (p. 7). Our simulated jumps are 196 V/µs or more.

**F7. A 45 V part is not enough.**
- Value: TPS1211-Q1 works to 40 V, absolute maximum 45 V.
- Source: TI SLUSEQ9E p. 5, [TPS1211-Q1](https://www.ti.com/lit/ds/symlink/tps1211-q1.pdf). Evidence: maker's specification. Confidence: high.
- It is pin-compatible with the TPS4811, so it is easy to buy by mistake.

**F8. Classic hot-swap chips pull the gate down gently.**
- Value: LM5069 breaker answers in 0.44 µs typical, 1.2 µs max, but with **no load on the gate**. Its pull-down is 45 / 110 / 175 mA.
- By hand: two CSD19532Q5B hold up to 124 nC. At 45 mA that adds 2.8 µs, at 110 mA 1.1 µs.
- Source: TI SNVS452G pp. 5–6, [LM5069](https://www.ti.com/lit/ds/symlink/lm5069.pdf). TPS2490: 1.2 µs with 2 nF, sinks 75 to 250 mA, SLVS503F pp. 6–7, [TPS2490](https://www.ti.com/lit/ds/symlink/tps2490.pdf). Evidence: maker's specification, sum by hand. Confidence: high for values, medium for the sum.
- In a mild overload they hold the transistor half on for a while. It must survive that heat.
- The LM5069 output pin allows only −1 V for 1 ms (p. 4), so it needs an output diode.

**F9. An open board with this layout already exists.**
- Value: mjpower-ss, 10 to 54 V, 45 A steady, 90 A peak, charges up to 4,000 µF. Breaker at 100 A. $84 at launch in 2024.
- Parts read in its schematic: TPS2490, three PSMN3R7-100BSEJ, one WSLF2512L5000 sense resistor, SMC5K51A surge diode, V10P15 output diode. All three transistors are drawn in the same direction, side by side, which fits a one-direction switch. We did not trace every wire.
- By hand: 50 mV trip / 100 A = 0.5 mΩ, which matches the resistor's part number.
- Source: [README](https://github.com/mjbots/power_dist), [schematic](https://github.com/mjbots/power_dist/blob/main/hw/mjpower-ss/mjpower_ss.kicad_sch), [launch post](https://blog.mjbots.com/2024/09/19/mjpower-ss/). Licence Apache 2.0. Evidence: vendor claim and design-file reading. Confidence: medium. No short-circuit measurement was found.
- The launch post says the then-current power_dist lot was derated to 44 V. It does not say why.

**F10. The controller chip itself rarely fails, on paper.**
- Value: 9 failures per 10⁹ hours for the part, 3 for the die. Of die failures, 10% are "gate stuck high" and 45% "gate stuck low".
- By hand: 3 × 45% = 1.35 false openings per 10⁹ hours. For 24 switches, 32 per 10⁹ hours.
- Source: TI SFFS638, tables 2-1 and 3-1, [TPS4800-Q1 safety note](https://www.ti.com/lit/pdf/sffs638). Evidence: estimate by the maker, not a field count. It assumes zero failures from electrical overstress and leaves out the transistors.
- Confidence: low for a robot. False trips from noise and real current peaks will matter far more, and nobody can calculate those from this.

**F11. The other two controllers bring no advantage here.**
- LM74930-Q1: 65 V, opens in 5.5 µs max. It blocks returned current unless its MODE pin is set. OUT may be only 16.5 V above VS. TI SNOSDF6 pp. 1, 4, 5, 8, [LM74930-Q1](https://www.ti.com/lit/ds/symlink/lm74930-q1.pdf).
- VNF1048F: 60 V, 70 V absolute. Hard-short delay 5 µs, gate off within 2.6 µs at 80 nF. Trip levels set over SPI. ST DS13084 Rev 8 pp. 1, 4, 7, 10, [VNF1048F](https://www.st.com/resource/en/datasheet/vnf1048f.pdf).
- Evidence: maker's specification. Confidence: high.

**F12. One transistor direction does not stop a healthy joint from feeding a shorted cable.**
- If the shared cable itself is shorted, every drive's capacitors empty into it through the switches. Only back-to-back switches or the main fuse act there, and back-to-back blocks braking energy.
- A short **inside one drive** is different. Its own switch opens and its neighbours' motors no longer feed it. Our present branch switch cannot do that.
- Evidence: circuit reasoning, estimate. Confidence: medium. Affects: `topics/LATEST.md` line 111.

**F13. Builders report dead chips, with both families.**
- One user reports that a TPS4811-Q1 burned out in a short-circuit test on the bench with an inductive load. A TI reply suggests a diode at the ground pin and calls the TPS4810-Q1 more resilient to negative voltage. [Thread 1541268](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1541268/tps4811-q1-short-circuit-protection-caused-device-failure).
- Another reports a damaged gate supply in a TPS4811-Q1 after 16 minutes of overload. [Thread 1548307](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1548307/tps4811-q1-charge-pump-damage-with-2-2k-gs-resistor).
- **Against our first choice:** a customer's TPS4800-Q1 kept reporting faults in a reliability test, the current oscillated, and another chip burned. [Thread 1519242](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1519242/tps4800-q1-tps4800-q1-abnormal-fault-flt-oscillation).
- Evidence: user reports. **Confidence: low.** The forum refused us, so we saw only search excerpts, not the full threads, circuits, causes or outcomes.
- What it means: the danger may be negative voltage from the load wire as much as fast slew. An output diode close to the switch matters, and a data sheet alone cannot clear any of these chips.
- Affects: `topics/SHORT.md`, `ARCHITECTURE.md`. A person should read these three threads before the branch board is drawn.

## Contradictions with our pages

| Page and line | It says | What we found |
|---|---|---|
| `topics/SHORT.md` 119; `ARCHITECTURE.md` 90; `topics/STOPBOARD.md` 322 | The branch switch uses a TPS48111-Q1 | Still allowed as a choice, but a sister chip without the printed limit exists. The pages should name it as the next thing to test |
| `topics/SHORT.md` 120 | The sense pins allow only 0.3 V, so arm and finger branches trip at 117 A or more | True for the TPS4811. The TPS4800 allows −1 to +100 V there, so a larger resistor and a lower trip become possible |
| `topics/LATEST.md` 111 | "The branch switch cannot help" when a neighbour feeds a shorted drive | Right for a shared switch. A switch at each drive does help |
| `topics/ROBOTSTOP.md` 128 | A switch per joint is neither designed nor priced | About $12.54 of silicon per heavy joint, by our own price list. Still not designed |
| `topics/WHOLELEG.md` 217 | A trip per drive "might" save the neighbours | Supported on paper. Trip of 62 to 98 A within 4 µs. Not simulated |

The task named 60 A peak per joint. Our `branch.json` gives 38.6 A from the supply for one heavy joint and 5.8 A for an arm joint.

## What remains unknown

- **Whether the TPS4800 survives its own opening.** No limit is printed and no test at our slew was found. One forum thread reports trouble with this chip too (F13).
- **Prices** of TPS4800, TPS4816, TPS1685 and the Infineon parts. TI's pages show none without a login, and the distributor pages refused or did not answer.
- **Infineon BTH50030 and BTH50015.** A search result gave 3 mΩ and at least 22.5 A at 85 °C for the BTH50030. We did not read the data sheet, so treat it as unverified. These single-chip switches could save the most board space.
- **Analog Devices LTC4368 and LTC7001.** The maker's site did not answer. A search result says the LTC4368 works to 60 V and is built for back-to-back transistors. Unverified.
- **False trips.** The heavy joint's peak is a calculation. A real landing may draw more.
- **How a tripped switch behaves with a moving motor behind it.** No published measurement was found in the sources opened.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**Card 1. Does the TPS4800 driver survive opening a short?**
- Why: it decides the branch board and any per-joint switch.
- Method: current-limited charge into a capacitor bank, one switch, a shorting transistor behind 0.25 and 0.5 µH. No motor. Record the slew at VS and CS+, then repeat 100 times and recheck the trip level. Run the TPS48111 next to it.
- Expected by hand: about 376 A at 0.5 µH.
- Would change our minds: any drift of the trip level, a dead chip, or a gate that oscillates (F13).
- Load: hardware. Needs the owner's approval. Priority: high, if a switch is built at all.

**Card 2. Rerun our branch-switch simulation with a 4 µs delay.**
- Why: our wire rule is a hand sum.
- Method: `studies/short/branch.py` with delay 4 µs, 2 to 4 transistors, 0.1 to 1 µH, trip 98 A, and 5 nH in the input capacitor.
- Expected by hand: 376 A at 0.5 µH, up to 1,249 A at 0.1 µH, lower where the transistor limits itself.
- Would change our minds: over 800 A at 0.25 µH with two transistors.
- Load: light. Priority: high.

**Card 3. Can all joint switches be closed before the main precharge?**
- Why: it would remove a precharge circuit from every joint.
- Method: simulate a slow rise of the shared supply with TPS4800 switches ordered on from the start.
- Expected by hand: the chip works from 3.5 V. Its gate supply needs 0.47 µF × 10.8 V / 345 µA = 15 ms to charge.
- Would change our minds: a gate only half on while real current flows.
- Load: light. Priority: medium. A joint that tripped then stays off until the next full start.

**Card 4. Add a trip per drive to the whole-leg model.**
- Why: `WHOLELEG.md` line 217: one frozen knee drive with a dead watchdog and reset lead opened the branch trip, and 4 of 12 legs fell.
- Method: the same 12 legs, with an 80 A trip in each drive's lead.
- Expected: the neighbours stay powered and falls drop towards the 0 of 10 seen when only the knee stops.
- Would change our minds: no fewer falls.
- Load: heavy. Priority: high. It tells us whether the switch is worth building.

**Card 5. How often would an 80 A trip fire by mistake?**
- Method: record the supply current of one real joint during hard landings.
- Expected: at most 38.6 A by our sum.
- Would change our minds: peaks above 60 A.
- Load: hardware. Priority: medium.

## Sources opened

All read on 2026-12-23. "Tables" means we read the limits, timing and named pages, not every page.

- TI TPS4811-Q1, SLUSEE5E: limits, timing, EMI and protection advice, revision history.
- TI TPS4800-Q1, SLUSEZ1B: limits, timing, short-circuit section, worked example, revision history.
- TI TPS4810-Q1, SLUSEW1C: limits, timing, revision history.
- TI TPS4816-Q1 (SLUSFM0) and TPS4813-Q1 (SLUSF07): first page, limits, timing.
- TI TPS1214-Q1, SLUSFA1A, and TPS1211-Q1, SLUSEQ9E: first page, limits, timing.
- TI TPS1685, SLVSHA1D, and TPS1689, SLVSHO1B: limits, trip tables, parallel use.
- TI LM5069, SNVS452G, and TPS2490, SLVS503F: limits, gate and timing tables.
- TI LM74930-Q1, SNOSDF6: limits and timing. LM74910-Q1 and LM5066I: skimmed only, not used.
- TI CSD19532Q5B, SLPS414B pp. 1, 3, 6: ratings and charts. 100 V, 4.9 mΩ max, 400 A pulse, 274 mJ.
- TI SFFS638: failure-rate tables for the TPS4800-Q1.
- ST VNF1048F, DS13084 Rev 8: limits and trip tables.
- mjbots power_dist repository: README, reference, error list, mjpower-ss schematic. mjbots launch post.
- Our own pages and `studies/short/branch.py`, `branch.json`, `architecture/supervisor_bom.csv`.

**Could not open:** Infineon BTH50030, BTH50015 and 2ED4820 (the site answers with a robot check). Analog Devices LTC4368, LTC7001, LTC7003, LTC4380, ADM1272, LTC4282 (no answer). Digi-Key and Farnell price pages (refused or no answer). TI forum threads in F13 (refused; only search excerpts seen). Web search was available only part of the time, because the shared budget was used up.
