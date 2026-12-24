# Attack review: noise, wear and grounds

Written 2026-12-23 by a reader who did not write the three pages. Reading and hand arithmetic only. Nothing was run, built or measured. Joint figures are simulation or estimates.

## Verdict

**The quoted numbers are mostly real.** Nearly every data sheet value I opened is on its page, with the right units. The weak points are what the pages conclude from them.

**Six things to fix before anyone builds from these pages:**

1. **The health wire is the first wire to fail from ground shift, and no page says so.** [Grounds](grounds.md) checks the reset and stop wires only. [Noise](noise.md) checks health, but against 0.19 to 0.25 V of shift. The grounds page's own worst case is 0.50 V. By hand, that uses up almost all of the x1's room (objection A).
2. **Taking the ground wire out of the CAN cable has a price that the grounds page does not state beside the advice.** By its own sums, it turns a hidden 4.8 V fault into one that can put 37.8 V on the bus and on processor pins (objection B).
3. **"No rule would report an open minus wire" is only half true.** Without a CAN ground, the health pulses should stop and close the brake. An earlier page had already worked this out (objection C).
4. **"Halving the c1's pulse rate shrinks the room" is wrong.** It used the x1's number for the c1. By hand the longest gap is about 0.092 ms, not 0.136 (objection D).
5. **"Only a clamp helps" against wire breakage is refuted by its own source.** In the same patent table, other alloys lasted 4 to 20 times longer (objection E).
6. **A worn reset lead is not the loss of the last stop.** The supply cut still follows (objection F).

## Terms

- **Ground shift:** the voltage between two points that are both called "ground".
- **Pull-up:** a resistor that holds a wire high until something pulls it low.
- **Schmitt input:** a logic input with two trip levels, one for rising and one for falling signals.
- **Injected current:** current pushed through a chip pin by a voltage outside the chip's own supply.

## The main objections, with arithmetic

### A. Ground shift hits the health wire first

- The drive sends health through 125 Ω in all, into 1 kΩ on our board (`studies/stopspec/circuits.py`). So 1000 ÷ 1125 = 0.89 of any ground shift appears at the receiver. The slow filter does not remove it, because the shift lasts far longer than the filter's 22 µs.
- When a joint brakes, its ground sits **below** the board's. That lowers the high level of every pulse.
- Heavy joint, x1: 0.50 V × 0.89 = 0.44 V lost. The noise page gives 0.46 V of room. **About 0.02 V is left.** With a 5 % high supply the room is 0.37 V, so the pulse fails by about 0.07 V.
- Arm branch, c1 at full rate: 0.29 V × 0.89 = 0.26 V lost, against 0.10 V of room. It fails.
- Arm branch, c1 at half rate: 0.46 − 0.26 = 0.20 V left. This is a good reason to halve the rate.
- Result of a failure: the brake closes on a healthy joint. That is safe, but it is a false stop.
- **Limits of this sum:** it takes a drive that gives only 3.0 V, the slowest corner of the receiver chip, and braking current as large as driving current. With 3.3 V from the drive, the x1 pulse is about 2.79 V and 0.27 V is left.
- **What it changes:** a differential health pair gains a stronger argument than motor noise. If the single wire stays, its levels need a new sum that includes ground shift.

### B. Leaving out the CAN ground wire is a trade, not a gain

- **For the change, the evidence is better than the page says.** The ODrive guide covers a drive whose CAN ground is tied to its own ground, as on a moteus. There it recommends connecting CAN high and low only ([CAN guide](https://docs.odriverobotics.com/v/latest/guides/can-guide.html), "Remove CAN isolation"). The page lists that guide on the other side.
- TI's "third ground wire" advice answers a question about **isolated** nodes ([SLLA486C](https://ti.com/lit/pdf/slla486), section 7). It says little about our non-isolated drives.
- **Against the change:** the page's own finding 5 says what happens when a minus wire opens and no other ground exists. The bus is pulled toward battery voltage.
- With the CAN ground fitted, its sum D gives a 4.8 V shift, and messages pass. Without it, sum E lets the drive's ground rise toward 37.8 V and pushes 0.37 A through a pin rated for 5 mA.
- Our stop board study assumes that battery voltage on a signal pin destroys the drive **while it pushes**. So this change may swap an overheating plug for a drive that cannot be stopped through its own pins.
- **What it changes:** do not adopt change 1 alone. Pair it with a check that sees the open minus first, and with a limit on pin current.

### C. The open minus wire is caught in one case and missed in the other

- [Part 10](../failures/part-10.md), test 6, already splits this fault in two. The grounds page does not cite it.
- **No CAN ground:** the drive's ground rises. At 12 W that is 3.2 V across the 10 Ω. The health signal then never looks low, its pulses end, and the brake closes.
- The grounds page assumes 5 W, which gives 1.3 V. By hand the x1's low level becomes 0.13 + 1.3 × 0.89 = 1.3 V. The chip's falling trip level at 3.3 V lies between about 1.01 and 1.35 V (my interpolation from the data sheet's 3.0 and 4.5 V rows). So at 5 W some chips would notice and others would not.
- **CAN ground fitted:** missed, as both pages say.
- **A check that nobody proposed:** a drive with this fault reports a **lower** supply voltage than the board measures. By hand the gap is 8 A × 0.124 Ω = 1.0 V at 300 W and 4.8 V at the peak. Our `supply_gap` rule looks only for a drive that reports **more**. The missing half costs software only. Its limit must sit above the normal cable drop.

### D. The c1's longest gap was taken from the wrong drive

- 0.103 ms is the x1's worst case, as [FAULTWIRE](../../topics/FAULTWIRE.md) says under its false-alarm table.
- The c1's worst healthy gap is 0.0587 ms (`studies/faultwire/results/nuisance.json`, both patches, busy bus with field weakening).
- Changing level every second step adds one step of 0.0333 ms: 0.0587 + 0.0333 = **0.092 ms**.
- That is below the x1's gap, which the board must accept anyway. The timer may act from 0.17 ms.
- **What it changes:** the proposal gets better. The stated cost disappears. An emulator run should confirm it, because two slow steps could fall in one gap.

### E. Wire alloy matters as much as the clamp

- The 21 and 20 bends are correct, for 28 AWG silver-plated **copper**.
- The same table gives 74 and 99 bends for the alloy it calls 135, and 413 and 400 for CS95 and HS95. With wrapped tape layers it reaches 293 to 3,747 ([US 7,700,872](https://patents.google.com/patent/US7700872B2/en), Examples table, read through a page converter).
- So "more strands did not help" is right, and "only a clamp does" is wrong.
- **What it changes:** ask for high-strength copper alloy wire at the plugs, as well as the clamp. The patent's owner made these tests, so treat them as a vendor's figures.

### F. The worn reset lead

- The sums are right. I repeated them: 10.7 kΩ and 42.6 kΩ at a 25 kΩ pull-up, 17.1 and 27.6 kΩ at 40 kΩ, nothing hidden above 47 kΩ.
- "Cannot reset" is too strong. The data sheet guarantees a reset below 0.3 × supply. Above that a reset may still happen. The right words are "no longer guaranteed".
- Card A calls this lead the last stop that does not need the drive's program. It is not. Our rules cut the supply branch if the joint still moves, or pulses go on, after a reset order (`studies/stopspec/walk.py`, rules after a reset).
- By [STOPBOARD](../../topics/STOPBOARD.md) that cut comes 4 to 9 ms after the reset order. So this is a **weaker** stop, not a lost one. The start test, which resets each drive for real, should find it at the next start.
- **What it changes:** storing the start value is still cheap and worth doing. Its priority is medium, not high.

## Claims checked

### noise.md

| Finding | Verdict | Evidence |
|---|---|---|
| 1. 5 V common mode at 100 m, 0.3 V in the better cable | **Upheld** | Slides 5, 20 and 25 give 565 V, 5.5 kV/µs, about 5 V, about 300 mV and about 50 mV. The communication pair has its own shield inside an outer shield |
| 2. 0.06 V on 3 m with 50 ns edges, ringing for microseconds | **Upheld** | Slide 17 states about 140 mV peak to peak, so about 0.07 V each way, lasting about 3 µs. That slide had scope probes attached |
| 3. RS-485 beside a 90 m motor cable | **Upheld** | Slides 10 to 12. The slide notes that this waveform was recorded years earlier |
| 4. Bonding the motor body cured the noise | **Upheld** | Vertiq tutorial, by page converter. The ±2.5 V is the slow level on the frame, not the size of the spikes |
| 5. Small capacitors often fix hall noise | **Corrected** | See "Missing evidence". There is a report where capacitors did almost nothing |
| 7. 10 to 50 pF per foot | **Upheld** | TI article. 10 ÷ 0.3048 = 33 and 50 ÷ 0.3048 = 164 pF per metre. The 151 limit is right too, because filtered noise scales with voltage |
| 8. A burst adds pulses and does not make silence | **Upheld, incomplete** | The Microchip page gives only 5 kHz. The standard also allows 100 kHz, as other summaries say. The conclusion stays the same |
| 10. Little room for ground shift | **Corrected** | Room is right. The shift is understated: 0.19 to 0.25 V is wire only, and grounds.md has 0.44 to 0.50 V with contacts and heat. See A |
| 11. RS-422 chip on the health pin | **Upheld** | x1 schematic, `configuration.md:586`, SLLS665M p. 7, 8 and 22. The 120 Ω sits across the driver pair |
| 11. A cut pair gives a steady level | **Corrected** | That rule belongs to the receiving chip, which is **ours** and not chosen. It holds only while noise between the wires stays under about 140 mV peak to peak. Finding 12 expects 1.6 V. The filter does the work, not the chip |
| 12. The filter is still needed | **Upheld** | Arithmetic repeated: 1.1 nC, 27 mA, 1.6 V, 6 mV |
| 13. "The pin may read high from 2.31 V" | **Corrected** | 0.7 × supply is where a high is **guaranteed**. Above 0.3 × supply, or 0.99 V, the reading is undefined (DS12288, Table 54). The spike needs less than half the size stated, so the worry is stronger |
| 14. Reset lead is sturdy against noise | **Upheld** | 37 nC on 0.1 µF is 0.37 V. By DS12288 Table 58, "no reset" is guaranteed only above 2.31 V, and 2.93 V clears that |
| 15. Edge times of 42 to 120 ns | **Upheld as an estimate** | 36 nC typical (onsemi sheet), 300 and 850 mA (`drv8323.h`). Turn-off currents differ, so it covers turn-on only |
| 16. ISO1211 levels | **Upheld** | Voltage limits and Table 8-1 are as stated |
| 17. Twist and distance | **Upheld** | Section IV. The paper gives trends for its own bench only |
| Change 2. Gap grows to 0.136 ms | **Refuted** | See D |

### wear.md

| Finding | Verdict | Evidence |
|---|---|---|
| 1. Hidden worn reset lead | **Sums upheld, meaning corrected** | See F |
| 2. The stop wire trips at 0.14 ms | **Corrected** | 0.14 ms is the **latest** moment. Two readings one step apart can trip it after about 0.067 ms on an x1, 0.050 on an n1 and 0.033 on a c1. So card B's "no effect at 0.05 ms" holds for the x1 only |
| 3. The low-force CAN contact resists vibration less | **Upheld** | JST PH sheet p. 2, note 2, and `pinouts.md:42`. The maker lists the contact. It does not argue for it |
| 4. Only the GH plug claims a latch | **Upheld** | GH, PH and ZH sheets. The ZH sheet lists only a lock between contact and housing |
| 5. Tin wears out in minutes | **Upheld for that rig, one-sided for us** | Paper's Table 1 and abstract. The paper also reports work that found very good contact below 5 µm, and later failure with more contact force. The page omits both |
| 5. Card C: "1 to 7 min at 20 Hz" | **Corrected** | At 20 Hz the paper's times are 140 and 440 s, so 2 to 7 min |
| 5. About 150 Ω of contact stops the health wire | **Corrected** | That uses the 1.92 V level at a 3.0 V supply. At 3.3 V the level is 2.08 V: 1125 × 2.18 ÷ 2.08 − 1125 = **54 Ω**. Ground shift lowers it further |
| 6. Power plug behind lost messages | **Upheld** | The Open Ant, section 10.2 |
| 7. XT30 life of 100 against 1,000 | **Upheld** | Importer's manual, 1.2, and `electrical-setup.md`. Different part versions, so it is not a strict contradiction |
| 8. Robot cable life | **Upheld** | igus sheet: 5, 7.5 and 10 million, bend radius 8 and 10 diameters, thinnest core 0.25 mm². The NASA crimp and bend values are also right |
| 10. Flicker of 0.6 to 1.3 ms | **Upheld** | Eight values match the paper's text. It is a high-speed Amphenol connector, half pulled out on purpose |
| 11. "Moving cables do fail in the field" | **Overstated** | The maker says the forearm was its top failure point and that it removed the cables. It never says the cables failed. The robot owner says the cause was not isolated, and refitting the plug cured it |
| 12. About 20 bends | **Number upheld, lesson refuted** | See E |
| 13. Share of open failures | **Could not check** | The page already marks it low |

### grounds.md

| Finding | Verdict | Evidence |
|---|---|---|
| Sum A, 0.44 to 0.50 V | **Upheld as an estimate** | Arithmetic repeated. The contact limit of 1.2 mΩ is on both Amass sheets. Length and contact count are guesses |
| Sum D, 4.8 V and 15 W per contact | **Upheld, one gap closed** | The page calls JST PH ratings unverified. The sheet is in our library and gives 2 A and 10 mΩ when new. So 38.5 A is about 19 times the rating |
| Sum E, nobody is told | **Corrected** | See C |
| Sum F, stop wire at "exactly the limit" | **Refuted** | It puts all 0.50 V across the resistor. A pin conducts below ground only at about 0.6 to 0.7 V, and sum E itself uses 0.7 V. At 0.50 V the current is near zero |
| Change 4, 1 kΩ at the drive | **Corrected** | The 100 Ω is soldered on the maker's board (x1 AUX1 sheet). A resistor must go in the wire instead. It does nothing for normal shift. It helps in sum E: 37.1 V ÷ 1.1 kΩ = 34 mA instead of 370, which is still over 5 mA |
| 1, 2, 3. Chip limits | **Upheld** | ±12 V and ±58 V, ±12 V and ±14 V, ±30 V and ±70 V are on the sheets. The c1 names the same TCAN1057A part as the x1 |
| 4. TI's test for isolation | **Upheld** | SLLA486C, section 1 |
| 5. Ground loss puts battery voltage on the bus | **Upheld** | AN6590 pp. 2, 3 and 7. The 12 s test had almost no load. A moteus empties its capacitors much sooner |
| 7. TI and ODrive prefer a ground wire | **Refuted for our case** | See B |
| 8. VESC report | **Upheld** | Posts and dates match. The cause is not proved, as the page says |
| 9. A developer agreed with leaving CAN grounds open | **Corrected** | In thread 9043 the open-ground advice came from another member. The next reply, from the person asked for a second view, says to join all logic grounds and tie them to battery minus at one point (page converter) |
| 9. Lost drives, thread 7959 | **Upheld, incomplete** | The user later blamed the non-isolated adapter and its separate supply |
| 10. Melted USB plug | **Upheld** | Thread 10795. The ground lead was a helper's diagnosis, not a measurement |
| 11. Hidden poor ground in cars | **Upheld** | The paper treats the lost module as unpowered, behind a very high resistance. That explains the clash with finding 5 better than voltage does |
| 12. Frame apart from battery | **Upheld** | 2026 checklist, R611 |
| 13. Isolator delay | **Partly checked** | 210 ns for the TCAN1057A is right. I did not open the ISO1042 sheet |

## Are the claimed contradictions with our pages real?

| Claim | Real? |
|---|---|
| GUARDPACK 3 ms against STOPBOARD 0.23 ms | **Yes.** The two pages describe different boards. `walk.py` closes the brake and has no rule that opens it again. The 2,000 pauses rest on an invented burst rate, and noise.md finding 8 argues that such bursts would not silence the wire. Do not quote the number alone |
| STOPBOARD: an open minus means no power | **Yes.** `walk.py:165` does this. Only the case with a CAN ground wire stays hidden |
| STOPBOARD: a broken reset lead is seen while running | **Yes, for a worn lead.** The page claims it only for a broken one |
| STOPBOARD: coupling limit of 183 pF per metre | **Yes.** 151 at 45.8 V is right by proportion |
| FAULTWIRE: a receiver that checks the rate | **Yes, as a matter of emphasis.** The same line also asks for a pull-down |
| STOPBOARD: a broken bus wire is noticed at once | **Possible, not shown.** TI's table is for general cases, and no data covers 5 Mbit/s |

## Where the three pages disagree with each other

- **Ground shift:** noise.md uses 0.19 to 0.25 V, grounds.md up to 0.50 V. Use 0.50.
- **Health trip level:** wear.md uses 1.92 V, noise.md 2.08 V at a 3.3 V supply. Use 2.08.
- **JST PH ratings:** wear.md read the sheet, grounds.md says it could not be opened. Use wear.md.
- **Bonding the motor body:** noise.md puts it in the wiring rules. Grounds.md wants the frame kept off battery minus except through 10 kΩ. **A builder cannot do both.** Vertiq's bond worked because it was a short, direct path. 10 kΩ would not carry motor noise. A capacitor beside the resistor is the usual compromise, but we have no source or sum for it here. This needs a decision.

## Missing evidence

- **A closer match to our case than any forum thread cited.** A user ran unshielded hall wires for about 2.5 feet in the same cable as the motor leads. Every switching pulse showed. Added capacitors did little, and a filter near 1 kHz was still not enough for calibration ([thread 10495](https://discourse.odriverobotics.com/t/sensor-noise-issue-with-cots-hoverboard-motor/10495)). No volts are given. It weakens "small capacitors often fix them", and it is a warning for a single health wire inside the motor cable.
- **The moteus manual itself asks for filter capacitors on hall wires.** It suggests 1 nF per wire on most of its drives (`docs/guides/hall-effects.md`). It is the drive maker's own sign that bare logic wires near its motors need filtering.
- **Vibration thresholds.** An Auburn thesis found that fretting starts only above a certain movement, whatever the frequency ([abstract](https://etd.auburn.edu/handle/10415/43?show=full)). It supports the clamp. I read only the abstract, which gives no value.
- **Still nothing published on volts beside a low-voltage robot joint's motor leads.** One more search found none. The noise page's main statement stands.

## What I did not check

- The graphs that noise.md read by eye, and the ODrive threads 1047, 7747, 7134 and 5606.
- The Pololu page, the ABB harness hours, igus test 3698, the two school-robotics guides and the TI bus failure table.
- The Roboteq, Duet3D and pi3hat pages, the mjbots adapter page, the FTC guide and the ISO1042 sheet.
- Which way current flows in a real braking joint. Objection A copies the grounds page's assumption.
- Pages read through a converter (VESC, ODrive, Vertiq, patent, connector paper, repair note) may have lost details.
- IEC 61000-4-4, ISO 11898-2 and ISO 21780 themselves.

## Experiment card

**Does the health wire survive ground shift?**

- *Why:* objection A. No page has tested it.
- *Method:* add a steady voltage between the drive's ground and the board's ground in the healthy-pulse circuit of `studies/stopspec/circuits.py`. Sweep −1 to +1.5 V for the 33.3 and 66.7 µs pulses, at supplies of 3.0, 3.3 and 3.47 V.
- *By hand:* with a 3.0 V drive and a 3.3 V receiver, the x1 fails near −0.46 ÷ 0.89 = −0.52 V. The c1 at full rate fails near −0.10 ÷ 0.89 = −0.11 V.
- *Would change our minds:* pulses still counted at −0.8 V in the worst corner.
- *Load:* light. *Priority:* **high**, before the stop board is drawn.
