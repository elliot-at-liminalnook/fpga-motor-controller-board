# Review of the four stop-board pages: the sources hold, but three headline conclusions go too far

*Written 2026-12-23. An attack on [watching](watching.md), [cutting](cutting.md), [relay](relay.md) and [against](against.md) by somebody who did not write them. Reading and hand sums only. Nothing was run, built or measured. Project numbers are simulation or estimates.*

## Verdict

**The quoted numbers are mostly right.** I opened the main data sheets and stored result files. Nearly every rating I checked is on the page named, with the right units. The weak spots are the conclusions drawn from them.

**Three things must change before anybody acts on these pages:**

1. **Do not build the four-filter fix in [cutting](cutting.md) as its table shows it.** Its filters go from each pin to ground. If they differ by a few per cent, a common voltage jump becomes a false signal between the sense pins. By hand that is 0.2 V with the values exactly as listed, and about 0.7 V with normal part tolerances. The trip level is 0.04 V and the pin limit is 0.3 V. TI's own figure also puts capacitors *between* the pins. The table leaves those out.
2. **"In 28 of 154 runs the motor never let go" is true of the test, not of a relay.** The simulated robot computer never sends a "stop" to the drive. It keeps sending position orders. In 14 of the 28 runs the drive is healthy enough to obey a "stop" on the bus. So the relay's real gap is about 14 runs, not 28, if the computer sends one.
3. **The pages give three different health timers: 0.22, 0.38 and 1 ms.** The shortest one, in [watching](watching.md), rests on a mistake that [relay](relay.md) found: the chip restarts on one edge direction only. Do not use 22.6 kΩ and 10 nF.

**What survives and matters most:** the one-edge timer finding, the missing programming of the angle chip, the start-up loop in the supply drawing, the precharge path that stays on in a short, and the shunt inductance missing from our model.

**The advice "timer and bought brake module first" is reasonable but not proven.** Two of its risks are not on its page. They are in the next section but one.

## Claims checked

"Upheld" means I found the number at the source and the arithmetic works. It does not mean that the part will behave so in our circuit.

### watching.md

| Finding | Verdict | Evidence |
|---|---|---|
| 1. MA600 sends no angle pulses as delivered | **Upheld** | MA600 Rev 1.0 table 29: setting 000 is marked default and has no PWM pin. PWM appears at 001, 010 and 111 |
| 2. The pulse-rate setting | **Upheld for the MA600.** Unverified for the MA600A | MA600 table 24: 0 is 250 Hz, 1 is 1 kHz, and 1 is the default. Nothing is used from the MA600A sheet, which is marked confidential |
| 4 to 6. Processor pin limits | **Upheld** for the injected-current limits | Table 53 of the STM32G474 sheet: −5 mA in general, 0 on PF10, PB8 and PC10, and 0 mA positive on TT_a pins. I read the stored copy, not the page numbers given |
| 9. A table with limits exists for the timer. Curve reads 1.11 and 0.985 | **Upheld** | SCES586E p. 7, and p. 9 figure 5-6, read by eye |
| 9. "Better: 22.6 kΩ and 10 nF", 223 µs | **Refuted as advice** | See "one edge" below. With ±10% the timer may act after 201 µs. The longest healthy wait between rising edges is up to 206 µs by hand |
| 28. "Any edge restarts it" | **Refuted** | SCES586E p. 3 and p. 13: A reacts to falling edges, B to rising ones |
| 14. The held brake gets 7.3 V | **Arithmetic upheld. "Wrong" is too strong** | 7.92 − 0.59 − 0.08 = 7.25 V. But mayr's own brake module promises its holding voltage only within ±20% (B.0181002.EN p. 3), or 6.4 to 9.6 V. So 7.3 V is not shown to be too low. Raising the pulse share is still cheap |
| 15. One opening and three held brakes "overload" the 24 V converter | **Corrected** | LM5013 p. 6 lists the output current as 3.0 A nominal and **3.5 A maximum**. The sum is 3.3 A. That is above nominal but inside the range. The 4.8 A peaks are the real concern, and shifting the pulses is the right cure |
| 18. An open D5 overloads Q5 | **Upheld**, with a condition missing | 45 V × 0.8 A × 3.3 ms = 0.12 J. The 40 mJ limit holds at 13.5 V, 8 mH and 150 °C (TPS1H200A-Q1 p. 4 note 4). Our case is a different pulse, so "three times" is a rough comparison |
| 29. The health receiver has almost no margin at the c1's rate | **Upheld** | SN74LVC1G17: 1.92 V at 3 V, 2.74 V at 4.5 V. Straight line at 3.3 V: 2.08 V. The straight line is an assumption |

### cutting.md

| Finding | Verdict | Evidence |
|---|---|---|
| 1. The 60 V/µs limit was added in April 2026 | **Upheld** | SLUSEE5E p. 7 and change list p. 42. No condition or duration is printed |
| 2. TI draws filters on the sense pins, so our pages are wrong | **Upheld, with a limit** | P. 39, figure 9-18 and table 9-3. TI gives them for radio noise and false trips. It never says that they meet the 60 V/µs limit. The page says so in finding 2, but its opening line reads as a repair |
| 3. 1 µs on all four pins is enough | **Not safe as drawn** | The speed sums are right. The difference between the pins was not calculated. See below |
| 3. New trip resistor 2,217 Ω | **Upheld** | 41.83 mV ÷ 15.6 µA − 464 Ω = 2,217 Ω, equation 31, p. 38 |
| 4. Peak currents | **Upheld** as sums | I repeated all eight. For example 3024 − 2844 × e^(−0.04) = 292 A and 3024 − 2844 × e^(−0.325) = 969 A. They leave out TI's recommended capacitor between ISCP and CS−, which adds more delay |
| 5. The shunt's inductance is missing from our model | **Upheld** | 378 A/µs × 2 nH = 0.76 V for the Bourns CSS2H-2512. *Corrected:* our listed part is the CSS2H-3920, below 3 nH, so 1.13 V. Both are upper limits, not typical values |
| 6. A short leaves the precharge path on | **Upheld** | SLUSEE5E p. 23, note: the state of the precharge drive "is not changed" |
| 7. TPS4816-Q1 "answers three of our problems" | **Upheld, but it keeps a fourth** | Its sense pins allow only −0.3 to 0.4 V (SLUSFM0 p. 7). The page's own finding 5 calculates up to 1.13 V. TPS4813-Q1 allows −1 to 100 V and has no such problem |
| 8. TI's hot-short test at about 53 A | **Upheld** | SLUUCK8A p. 10, figure 5-9: 20 A and 1 µs per division, rise of about half a division. I could not confirm the claim that the board is set for 60 A |
| 9. Parts list and design disagree on the shunt | **Upheld** | `supervisor_bom.csv` line 4 says 0.5 mΩ. `topics/STOPBOARD.md` says 0.25 mΩ. 35 mV ÷ 0.5 mΩ = 70 A, below the 77 A peak |
| 10. Diode surge rating | **Upheld** | V10P10: 180 A for a 10 ms half wave. Heat sums right: 4.8 against 162 A²s |
| 12. The clamp resistor's normal pulse is outside the table | **Upheld** | Vishay 50013: for times under 2 s the maker asks to be consulted. 40.8² ÷ 1 Ω = 1,665 W |
| 14. The contactor coil pushes back with 55 V | **Upheld** | GV24 sheet, coil table, 24 V coil |
| 15. The board cannot start itself as drawn | **Upheld** | `topics/STOPBOARD.md` draws the 24 V supply after the contactor, and says to feed the board after the fuse |

### relay.md

| Finding | Verdict | Evidence |
|---|---|---|
| 1. The simulated "relay" was an ideal timer with our full brake drive | **Upheld** | `cases/layers.py`: only the board's program and alive timer are taken away. `outside/boards.py` keeps the health timer and an ordered-stop input |
| 2. mayr sells almost our brake drive | **Upheld for the ratings.** Two limits are missing | See "the bought module" below |
| 3. The timer restarts on one edge direction, so 0.17 ms is too short | **Upheld**, and it is the best finding of the four pages | SCES586E p. 13, table 7-1. Our patch flips the pin once per control step (`first.patch`, line 564), so rising edges come every second step |
| 3. "The margin is nothing" | **Upheld only for our guessed low end** | 0.17 ms comes from our own ±25% allowance. The typical curve gives 0.22 ms, just above the 0.206 ms worst case. Changing the value is still right |
| 4. Relay contacts need 10 to 50 ms | **Upheld** for Omron G7S-E, 50 ms at most. Pilz not checked | The newer Pilz file in our library is a catalogue extract for other types |
| 5 and 6. mayr asks for 3 mm contact gap and names contacts in series | **Upheld** | B.8981.EN p. 22, section 7.5. It says "should" |
| 7. One enable wire gives a planned stop: brake, then "stop" after 45 ms | **Corrected** | It is a blind delay. If the brake does not grip, the arm falls. Our board did exactly that on 16 of 16 machines (`topics/STOPBOARD.md`, planned stop). [against](against.md) finding 10 knows this. This page does not mention it |
| Release-time table | **Upheld as a rough guide** | (125 − 70) ÷ 12 ms = 4.6 mm per ms. It is drawn from delays of 12 and 32 ms, so 57 to 69 ms is a guess beyond the data |
| Cost: 220 and 180 hours | **Upheld** as subtraction | 445 − 29 − 32 − 24 − 20 − 120 = 220. The new parts of candidate A have no hours of their own |

### against.md

| Finding | Verdict | Evidence |
|---|---|---|
| 1. 28 runs count as "stopped" though the motor never let go | **Count upheld, meaning corrected** | I counted the stored rows. See below |
| 2. The drive can drag a weak brake | **Upheld**, medium | mayr p. 15: 4 N·m, "very likely" reached but not guaranteed. 60 A × 0.082 = 4.9 N·m. The sister page on the [motor](../heat/m8325s.md) expects about 5% less torque near 60 A: 4.7 N·m, still above 4 |
| 3. Jumps under 0.209 rad pass the drive | **Upheld** as a sum | π ÷ 15 = 0.209 |
| 6. About 180 A in a frozen, braked motor | **Upheld as a sum, uncertain as a value** | It uses the maker's resistance. A user's drive read about a third more ([motor page](../heat/m8325s.md)). That gives about 150 A |
| 7. The timer has 0.067 ms of room | **Refuted: it has less** | The sum uses the wait between any two changes. The chip sees only every second one |
| 7. Waiting 1 ms costs 2 mm | **Corrected** | The sum counts speed only. With the rate in [relay](relay.md), 0.77 ms × 4.6 = 3.5 mm. Still small |
| 9. Test the brake at 1.3 times the load | **Upheld** | DGUV FBHM-005 table 2. mayr's own test leaflet uses a factor of 1 to 1.3 and points to DGUV |
| Hours: 276 for the small board | **Upheld** as subtraction | 445 − 29 − 20 − 120 = 276 |

## The four main objections in detail

### A. Filters to ground can create the fault they should prevent

**Point:** three separate filters never match exactly, and the chip measures the small difference between them.

- The proposal: CS− with 10 Ω and 100 nF, or 1.000 µs. ISCP with 2.2 kΩ and 470 pF, or 1.034 µs. CS+ with 100 Ω and 10 nF, or 1.000 µs.
- When both sides jump by the same voltage ΔV, two filters that differ by a share d disagree by at most ΔV × d ÷ e, about one filter time later. (e is 2.718.)
- **Listed values:** 16.2 V × 0.034 ÷ 2.718 = **0.20 V** between ISCP and CS−. The trip level is 0.040 V.
- **With 5% capacitors and 1% resistors,** two filters can differ by about 12%: 16.2 × 0.12 ÷ 2.718 = **0.72 V** between CS+ and CS−. The limit is ±0.3 V.
- **For the 0 to 54 V case** the same 12% gives 2.4 V.
- It takes about 4 to 6 filter times to fall below 0.04 V. Until then the trip can come falsely, or late. So "2.6 µs" is not a safe upper time.
- **Against my own objection:** the 16.2 V jump happens after the switch has begun to open, so a wrong trip then does little. The limit between the pins still counts. The chip also allows 100 mA between these pins for 1 ms, and the resistors keep the current far below that. TI does not say whether this excuses the voltage.
- **What to simulate instead:** add TI's capacitors between CS+ and CS− and between ISCP and CS− (p. 39), much larger than the ones to ground. They hold the pins together but slow the trip.
- *Type:* estimate, exact only for one resistor and one capacitor per pin. *Confidence:* high for the direction, medium for the size.

### B. What the 28 runs really show

**Point:** the missing part in half of them is an order from the robot computer, not a part on a board.

I counted the relay rows with no motor-off time in `layers-moving-selection.json`. Each of the four faults has eight rows. One machine is left out because its healthy run was stopped, so seven count: 4 × 7 = 28.

| Fault | Runs | Would a "stop" on the bus end the push? |
|---|---:|---|
| Health wire stuck "healthy", planned stop | 7 | Yes. The drive and its bus work |
| Joint angle sensor slipped, planned stop | 7 | Yes. The drive is healthy |
| Output stage ignores "off", planned stop | 7 | Probably not. The fault is defined so that only reset and supply cut act (`cases/faults.py`, line 16) |
| Program frozen, own watchdog dead | 7 | No. Nobody is listening |

- `joint/host.py` only ever sends position orders. After a stop it holds a position. `core.py` gives the planned stop to the board alone.
- The maker's control code, run in our emulator, lets go 7 to 13 ms after a "stop" (`topics/FAULTWIRE.md`).
- **So "29 of 154 turned bad" becomes about 15,** by hand: 1 + 14. Nobody has run it.
- The last fault needs two broken things. The third needs one, and it is a real case for a reset transistor.
- **The conclusion of [against](against.md) gets weaker, not empty.** A stop wire on the board helps when the robot computer is dead too. A reset transistor helps in 14 runs. The page should say that the test left the computer's order out.
- The page's note that the stop wire ended "output stage ignores off" is also doubtful. By the fault's definition a reset is more likely. I did not trace it either.

### C. One edge, three timers

**Point:** settle one value, for all pages, before drawing.

| Page | Value | Survives 0.206 ms between rising edges? |
|---|---:|---|
| Our design now | 0.17–0.29 ms | Not at the low end |
| [watching](watching.md) | 0.20–0.25 ms | **Not at the low end** |
| [relay](relay.md) | 0.34–0.42 ms | Yes |
| [against](against.md) | about 1 ms | Yes, and forgives several missed steps |

- By hand, each skipped step delays the next rising edge by one step, 0.067 ms. One skip gives 0.206 + 0.067 = 0.27 ms, two give 0.34 ms. **So 0.38 ms forgives one skipped step, but two reach its low end.** About 0.5 to 1 ms forgives more.
- The cost of 1 ms is about 3.5 mm of hand travel in the worst case.
- **My suggestion:** start from 0.5 ms or more, and let the experiment card on edge times decide.

### D. The bought module: two limits that its page leaves out

**Point:** ask mayr two more questions before buying.

- **Holding voltage is only promised within ±20%** (B.0181002.EN p. 3). At the 8 V setting that is 6.4 to 9.6 V. The brake asks for 8 V. mayr sells both, so it may be fine, but neither sheet says so.
- **The next setting, 12 V, costs time and heat.** By hand the coil then takes 12² ÷ 9.55 = 15 W instead of 6.7. Its current dies in 74 ms × ln((12 + 70) ÷ 70) = 11.7 ms instead of 8.0. So it is not a free cure.
- **The coil powers in the manual are given for at most one switching a minute** (p. 5). A bench that tests many stops in a row needs the maker's formula on the same page.
- Together with the missing input threshold and switch-off delay, that makes four open questions for one e-mail.

## Do the pages contradict each other?

| Topic | Pages | Which is better supported |
|---|---|---|
| Does any edge restart the timer? | watching: yes. relay: one direction | relay |
| Room before a false stop | against: 0.067 ms. relay: about none | relay |
| Can a relay build do a planned stop? | relay: yes, with a wire and a bus "stop". against: the motor keeps pushing | Both, in part. The simulation left the bus "stop" out. The blind delay stays a fault |
| Health time to use | 0.22, 0.38 and 1 ms | The longer ones |
| Is the 7.3 V hold wrong? | watching: yes. The module on relay's page allows 6.4 V | Open. Ask mayr or measure |

## Are the claimed contradictions with our pages real?

**Yes for nearly all I checked:** "restarts on every edge", "a filter protects only the supply pin", the 0.5 mΩ shunt, the 24 V feed in two places, "plain relay", the 17.3 N·m brake test, and the angle chip that needs programming.

**Two should be softened:**

- "3 A for sure is not enough": 3.3 A is inside the converter's printed maximum.
- "The relay turned 1 of 154 bad" is correct by our rule. The stricter count needs the robot computer's "stop" order added first.

## Contrary evidence the pages missed

- **Two more driver chips.** TPS4800-Q1 and TPS4810-Q1 print no speed limit and allow −1 to 100 V between the sense pins. The TPS4810 sheet was revised in June 2026, after the limit appeared on TPS4811, and still has none. This comes from the sister page on [switch chips](../switch/silicon.md). I did not open those two sheets.
- **Speed may not be what kills the chip.** The same page reports a forum reply that points to negative voltage and a diode in the ground pin. My search returned only the user's own suggestion of that diode, and no answer from TI. The forum refused me too. Treat the cause as unknown.
- **A ready-made open board may replace the branch board.** The mjbots page gives 10–54 V, 45 A steady and 90 A peak for its mjpower-ss. [cutting](cutting.md) mentions it late, in finding 17. It belongs near the top, because it could save the whole design. No short-circuit measurement is known.
- **Passing the brake's start test does not prove a stop.** The sister page on [brake torque](../brakes/torque.md) calculates that a brake which only just passes at 1.3 times the load would let the hand travel about 0.43 m.

## Experiment cards to add or change

**1. Filters with real tolerances** (replaces card A of cutting).
- *Why:* it decides whether the branch switch can be repaired with small parts.
- *Method:* the same short, with each filter 6% high or low in the worst direction, once as listed and once with capacitors between the pins.
- *By hand:* as listed, 0.2 V nominal and 0.7 V worst between the pins.
- *Would change our minds:* under 0.3 V in every corner without capacitors between the pins.
- *Load:* light. *Priority:* 1.

**2. The relay with a robot computer that sends "stop"** (add to card 2 of against).
- *Why:* the present count leaves out an order that costs nothing.
- *Method:* 45 ms after an ordered stop, send "stop" on the bus. Repeat the 22 faults.
- *By hand:* never-off runs fall from 28 to about 14.
- *Would change our minds:* more than 20 left.
- *Load:* heavy. *Priority:* 1.

**3. Waits between rising edges, with one and two steps skipped** (extends card 1 of relay).
- *By hand:* 206 µs at most without a skip, 273 µs with one, 340 µs with two.
- *Would change our minds:* anything over 0.5 ms.
- *Load:* light if the times are stored. *Priority:* 1.

Card 1 of [against](against.md), counting the stored runs again, is already answered by its own finding 1.

## What I did not check

- **watching:** findings 3, 7, 8, 10 to 13, 16, 17 and 19 to 28, except the one-edge point in 28. I saw that the memory erratum exists, but did not read its text closely.
- **cutting:** findings 11, 13, 16 and 17 beyond the mjbots ratings, the coil's 1.6 A, and whether TI has a newer TPS4816 sheet.
- **relay:** findings 8 to 10, the current Pilz sheet, and the TE pages on coil suppression.
- **against:** findings 4, 5, 8 and 10 to 12, the ABB note, and the claim that wrong orders are caught at 0.02 rad.
- **Page numbers** in the processor sheets. I read stored copies by text search.
- **The web:** one search worked, then the shared quota ran out. "I found no contrary evidence" therefore means little here.

## Sources opened

TI SLUSEE5E (pp. 7–10, 23, 37–39, 42), SLUSFM0, SLUSF07, SLUUCK8A p. 10, SCES586E (pp. 3, 7, 9, 12, 13), SN74LVC1G17, SLVSEE0E, SNVSCB3 p. 6, SLPS414B p. 1. mayr B.8981.EN (pp. 15, 18, 22), B.0181002.EN (all) and the static brake test leaflet. MPS MA600 Rev 1.0. ST's STM32G474 sheet. Vishay V10P10 and 50013. Bourns CSS2H-2512. Sensata GV24. Omron G7S-E, TE SR4. DGUV FBHM-005. [mjbots power_dist](https://github.com/mjbots/power_dist), through a page reader. Project code and stored results as named above.
