# Battery report, second review 2 of 3: physics and engineering

Written 2026-12-23. Reading and hand arithmetic only. Nothing was built, run or measured. Project numbers are simulation or estimates.

**Most sums are right. Three conclusions drawn from them are not.**

1. **The 20 mΩ budget is right, but "two joints need 8 strings" does not follow.** It holds only if the robot must still give full power at 2.9 V per cell. Stopping hard moves at about 3.2 V per cell lets four strings pass.
2. **The battery current is not unknown.** Our robot runs already store it. The largest is 41.6 A for the whole robot, against the 358 A bound.
3. **The 15:1 clamp rerun is not needed first.** A stored run already covers more power than 15:1 returns, and it holds 42.3 V.

"String" means nine cells in series. Strings sit side by side to lower the resistance.

## Verdicts

| Finding | Change | Verdict | My evidence in short |
|---|---|---|---|
| 1 | Use about 20 mΩ (two heavy joints) and 5 mΩ (eight) in place of 35 and 8.7 | **Uphold with correction** | The sum repeats. The real choice is resistance *and* lowest charge level together |
| 1 | Two joints need 8 strings, 72 cells. Four strings fail | **Not upheld** as a buying rule | 8 strings leave 2 mΩ for all wiring, so they barely pass either. Four strings pass from about 3.13 V per cell |
| 1, 2, first card | Work out battery current over time before choosing battery parts | **Uphold with correction** | Peaks are already stored: 41.6 A drawn, 8.5 A returned. What is missing is heat over time and harder motions |
| 2 | Main fuse at the battery's plus terminal, before the contactor | **Uphold** | Without it, a short before the branch fuses has only the contactor |
| 2 | JJN-200 as the size to study | **Not upheld** | Sized for 358 A. The stored peak suggests looking at JJN-100 first |
| 3 | Buy the clamp resistor by joules, not watts | **Uphold** | 27 J in about 50 ms already exceeds the 17.4 J part |
| 3 | At least 154 J in one stop | **Uphold with correction** | 154 J is a 0.2 s event at 14:1. Ask for about 200 J in 0.2 s, and 30 J in 50 ms |
| 4 | 14% to spare at 15:1, not 23% | **Uphold with correction** | Right sum, but going over it costs little: 28% remains before the diodes conduct |
| 4 | Rerun the clamp at 15:1 and with 0.82 Ω | **Not upheld** as a priority | `supply.json` already has 1,593 W a branch at 1.0 Ω: 42.30 V. 15:1 returns about 1,465 W |
| 5 | Treat "battery refuses charge" as normal | **Uphold** | A gentle whole-robot stop sits right at the example's 8 A, 160 ms trip |
| 5 | Wire cell voltage, temperature and "charging blocked" to the stop logic | **Not upheld** for the stop logic | The clamp must take the whole stop anyway, so the signal changes no stop action. Send it to the robot computer |
| 6 | Keep both energy arrangements open. Test the clamp before each session | **Uphold**, no new work | The start test is already in `ARCHITECTURE.md:160`. A one-way switch must be a transistor, not a plain diode |
| 7 | Do not rely on a thermal cut-out for a stuck clamp | **Uphold with correction** | 7 s against 1.75 s repeats. The 29 J holds only if the branch switch opens; otherwise about 46 J |
| 8 | Write "sealed lead-acid, not lithium" | **Uphold** | I read the accident report. The burned battery was a lithium replacement for a sealed lead-acid one |
| 9 | On smoke, leave. Do not walk the robot to safety | **Uphold** | Costs nothing. I did not open the test papers again |
| 10 | Leave the moteus regeneration limit off, and correct our reason | **Uphold with correction** | Code read. 130 W is for a cold winding, about 168 W hot. No setting changes |

## Finding 1: the budget is a choice of charge level too

**The sum repeats.**

- Needed at the drives: 24.795 / 1.010 = 24.55 V. Resting empty pack: 9 × 2.9 = 26.1 V. Left: 1.55 V.
- Two joints at 956 W: 2 × 956 / 24.55 = 77.9 A. 1.55 / 77.9 = 19.9 mΩ. Eight joints: 311.5 A, 5.0 mΩ.
- The report kept the 14:1 watts. With the same formula (`studies/short/branch.py`, `draw`) at 15:1 and 56.7 A:
  - Torque: 0.083 × 56.7 / (1 + (56.7 / 258)²) = 4.49 N·m. Shaft: 4.49 × 180 rad/s = 808 W.
  - Winding: 1.5 × 0.024 × 1.3 × 56.7² = 150 W. Total: 958 / 0.95 = 1,009 W.
  - That gives 18.9 mΩ and 4.7 mΩ. **So "about 20 and 5" survives, within 6%.**

**But 26.1 V is our own rule, not physics.** It means "2.9 V per cell at rest". The cell is then almost empty. The resting voltage needed is 24.55 V plus current times resistance:

| Heavy joints peaking on a bad day | Four strings, 36 + 10 mΩ | Eight strings, 18 + 10 mΩ |
|---|---|---|
| Two, 77.9 A | 24.55 + 3.58 = 28.1 V, **3.13 V a cell** | 24.55 + 2.18 = 26.7 V, 2.97 V a cell |
| Four, 155.8 A | 24.55 + 7.17 = 31.7 V, 3.52 V a cell | 24.55 + 4.36 = 28.9 V, 3.21 V a cell |
| Eight, 311.5 A | 38.9 V, **more than a full pack** | 33.3 V, 3.70 V a cell |

- The 10 mΩ for wire, plugs, fuse and contactor is my estimate. At 3.3 mΩ per metre of 10 AWG copper, 1 m out and 1 m back is already 6.6 mΩ.
- **By the report's own rule, 8 strings leave 19.9 − 18 = 1.9 mΩ for everything else.** So 8 strings is not a safe answer either.
- **What a higher stop level costs:** the maker's P42A discharge graph (0.84 A line, read by eye) passes 3.2 V near 3,900 of 4,200 mAh. That is roughly 7% of the charge. VESC's generic curve assumes 15% (`mc_interface.c`, comment on 0.85).
- Four strings with 7 to 15% of the charge unused cost far less than 36 more cells and 2.5 kg.
- **Limits:** the 16 mΩ is one typical value (10 A for 1 s, no temperature or charge level beside it). Cold, old or nearly empty cells have more.

**Does the two-joint peak happen in our robot?** Not in any stored whole-robot run. `ROBOTPACK.md` says the leg never reaches 12 rad/s in a normal move. The budget is a sizing bound, not an observed need.

**Correct design change:** state three things together: pack resistance, wiring resistance and the lowest resting voltage at which full power is allowed. Reduce speed or torque below it.

## The battery current is already stored

The report lists "battery current over time in real motions" as unknown. The robot runs store the smallest and largest battery current of each run, averaged over 1 ms (`battery_a`, `studies/robotpack/results/*.json`).

| Stored run | Largest drawn | Largest returned |
|---|---:|---:|
| Stand | 0.5 A | none |
| Crouch, 1 s each way | 8.4 A | 1.0 A |
| Fold and kick both legs, 0.35 s | 31.7 A | 8.0 A |
| Fold and kick both legs, 0.3 s (both leg branches lost power during this run) | **41.6 A** | none |
| Any stored file | **41.6 A** | **8.5 A** |

- The slow walk draws 118 W on average and up to 290 W (`STEPPING.md`). At 25 V that is 5 and 12 A.
- Power at the largest peak: 41.6 A × (37.8 − 41.6 × 0.03) V = 1,520 W. On a nearly empty pack at 24.55 V that is 62 A.
- **358 A is about six times that.** RMS (heating) current cannot exceed the peak, so these runs stay far under the card's 160 A limit.
- **What this does not cover:** running, stumbling, getting up, fingers, brakes and electronics. The runs used 14:1, a full pack and 30 mΩ. In the hardest run the leg branches lost power, which may have hidden a larger peak.
- **Correct next step:** read the stored peaks now. Then add RMS current to the stored outputs, and add one hard motion.

## Finding 2: the fuse position is right, the size is not

- 37.8 / 0.020 = 1,890 A. 1,230² × 0.01 = 15,100 A²s. 15,100 / 1,890² = 4.2 ms. Both repeat.
- The drawing in `STOPBOARD.md:34` has no fuse between battery and contactor. `SHORT.md:151` already lists the main fuse as open work. **The new part is the position.**
- The position does not depend on any pack choice, so it can go into the drawing now. The fuse itself is bought with the pack.
- **Size:** four strings and 10 mΩ give 37.8 / 0.046 = 822 A. From the report's readings, a JJN-200 then takes about 70 ms. A JJN-100 takes 3,844 / 822² = 5.7 ms.
- A JJN-100 carries the 62 A above, and Mersen's 1.25 rule asks for 78 A. It needs 2.4 times the melting energy of a JJN-60 branch fuse (3,844 against 1,600 A²s). That is a thin gap for opening only the nearest fuse.
- I did not re-read the Eaton curve. Neither size is ready to buy.

## Finding 3: name the joules and the time

I rebuilt both energies from motion. Inertia at the motor is 0.18 / n² + 5.43 × 10⁻⁴ kg·m², with n the gear ratio (`supply.py`, `catalog.py`).

| Heavy joint stopping from 12 rad/s | 14:1 | 15:1 |
|---|---:|---:|
| Motion energy | ½ × 1.461e-3 × 168² = 20.6 J | ½ × 1.343e-3 × 180² = 21.8 J |
| Stop time at 60 A (4.72 N·m) | 52 ms | 51 ms |
| Returned at 60 A | 13.7 J | 14.9 J, **9% more** |
| Stop time at 15 A (1.24 N·m) | 198 ms | 195 ms |
| Returned at 15 A | 18.8 J | 20.0 J, 6% more |

- Eight joints at 15 A return 8 × 18.8 = 150 J. The arms add a few joules. **That confirms the stored 154 J at 14:1.** At 15:1 expect about 164 J.
- **154 J arrives over about 0.2 s, not 40 ms.** So comparing it with Vishay's 17.4 J "under 100 ms" mixes two time scales. The RHA050 is still ruled out, because 27 J in about 50 ms is inside that table.
- **154 J is not the ceiling.** The stored hard landing puts 48.9 J into each of four clamps, 196 J in all. I cannot say how much of that one low clamp would take. Its share in a full stop is 57 of 107 J, which would be about 104 J here.
- TE's pulse graph at 1 Ω reads about 350 to 400 J for the HSC100 and about 140 J for the HSA50, by my eye. That agrees with the report.
- **A second check supports the HSC100.** TE's overload graph covers 100 ms to 60 s and allows 25 times rated power at 1 s: 2,500 W. Our 0.2 s stop peaks near 1,800 W.

**Specify:** 1.0 Ω, 30 J in 50 ms and 200 J in 0.2 s, starting hot. The HSC100 stays the first candidate.

## Finding 4: the margin is thinner, but the rerun can wait

- 850 − 146 = 704 W per heavy joint. 2 × 704 + 57 = 1,465 W. 40.8² / 1.0 = 1,665 W. 1,665 / 1,465 = 1.14. Worst parts: 40.4² / 1.05 = 1,554 W, 6% to spare. All repeat.
- **Nothing breaks at 0%.** Above it, the voltage settles at √(watts × ohms), so 10% more power gives 5% more voltage.
- The diodes start at 44.4 V. With a resistor 5% high that takes 44.4² / 1.05 = 1,877 W, **28% above 1,465 W**.
- **The case is already stored.** "Arms at 12 rad/s" returns 1,592.6 W a branch. The 1.0 Ω result is 42.303 V with 32.3 J in one resistor (`studies/package/supply.json`).
- That run mixes the watts differently between legs and arms, so it is not identical to 15:1. It is still a fair cover, because the clamp sees branch watts.
- 0.82 Ω has a cost: a stuck clamp burns 37.8² / 0.82 = 1,743 W instead of 1,429 W.
- **Keep 1.0 Ω. Change the margin in the text. Do the rerun when 15:1 is next run for another reason.**

## Finding 5: a real state, but not a stop-logic input

- At 15:1 a quarter-current stop returns about 1,776 W at first and falls to zero in 195 ms. 8 A at 39 V is 312 W. The current stays above that for (1 − 312 / 1,776) × 195 = 161 ms. **TI's example trips after 160 ms.** So a gentle stop is right at the limit. A longer one passes it.
- Our stored motions return at most 8.5 A, for moments. Ordinary moves would probably not trip it.
- Our clamp is already sized with the battery gone (`supply.py` opens the battery at the worst moment). So knowing "charging blocked" changes no stop action.
- More wires into the stop board add ways to fail and to stop falsely.
- **Correct design change:** the robot computer reads the battery data, logs it and lowers speed. The stop board assumes at all times that the battery refuses charge.

## Findings 6 and 7: two details to add

- **One-way switch.** A plain diode dropping about 0.5 V (my assumption) would take a third of the 1.55 V in finding 1. A transistor of 1 mΩ loses 77.9 × 0.001 = 0.08 V.
- **Stuck clamp.** 37.8² = 1,429 W. 1,429 W × 0.020 s = 28.6 J. 2,500 / 1,429 = 1.75 s. Case: 95 K × 104 J/K / 1,429 W = 6.9 s. All repeat.
- If the branch switch is also stuck, the contactor adds up to 12 ms: 1,429 × 0.032 = 46 J. The HSC100 takes that easily.
- **The detection is weakest on an empty battery.** The clamp then draws 24.8 / 1.05 = 23.6 A, against the 20 A limit in `STOPBOARD.md`. That leaves 3.6 A for errors in the drives' reported current. Nobody has studied that error. This deserves a light card.

## Finding 8: read at the source

- The accident report says the aircraft first had a 12 V sealed lead-acid battery. A 60.7 Wh lithium iron phosphate battery replaced it. Switching the master switch off did not stop the smoke. No cause was found.
- Our two pages ask for a "small sealed 12 V battery". A shop could sell either kind. The change is two words and removes the ambiguity.
- Keep the 5 A fuse at the plus terminal. Lead-acid also gives a large short current.

## Finding 10: right, with a hot winding

- `bldc_servo_structs.h:663-669` says the braking current is not modified. The code in `bldc_servo_control.h:1434-1467` adds only the heating current.
- Wanted current for our heavy joint: √(about 790 / (1.5 × 0.024)) = 148 A. The 60 A limit caps it, as the library's cells page reads the code. I did not trace that limit.
- Heat: 1.5 × 60² × 0.024 = 130 W cold, and × 1.3 = 168 W hot. Either way it is at most a quarter of 647 W.
- Leave it off. Only the reason on `PACKAGE.md:139` changes.

## Not checked

- Fire test times and re-ignition times (finding 9), Eaton's fuse curve, and Mersen's guide. I used the library's readings.
- Whether TE's pulse graph applies to a hot resistor. TE does not say.
- Real battery resistance with age, cold and low charge. No source here gives it for our case.
- No web search was made for this review.
