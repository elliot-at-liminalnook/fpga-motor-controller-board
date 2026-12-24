# Review of the three bench-test pages: the sources hold up, but five conclusions must change before anyone plans a day around them

Written 2026-12-23 by a reviewer who did not write the pages. Paper review only. **Nothing was run or measured.** Sums marked "ours" are by hand.

## Verdict

**The quoted numbers are mostly honest.** Nearly every figure we could open is on the cited page, with the stated units. The weak part is what the pages build on those figures.

**Keep the main advice:** measure the brake, the motor winding and the gear early, on their own, before the stop boards are started.

**Change these five things first:**

1. **The brake travel table leaves out the braking itself.** It counts only the time before the brake grips. With a 4 N·m brake, the hand travels about as far again while stopping: about 159 mm, not 76 mm, in the 28 ms, 6 rad/s case.
2. **"None of the first six measurements needs a freely spinning motor" is wrong.** Three rows use a moteus with a motor attached. The maker's set-up needs that motor to turn freely first.
3. **Brake card B compares two different times.** The click of the plate comes near the start of torque. The 24 to 32 ms in our model runs to 90 % torque. A click at 30 ms would be a failure, not a pass.
4. **"15:1 fails its bad day by 10 %" adds one allowance on top of another.** The bad day already assumes 31.2 mΩ. The 32 mΩ reading is almost the same number.
5. **The safety page's largest braking power leaves out the quick strokes.** They reach 6.25 rad/s, not 3. With the heavier arm that the same page calls realistic, the power is about three times higher.

**One missing source:** a patent describes reading the moment a brake *closes* from its coil current. The methods page says it found no such procedure. It probably does not work with our fast clamp.

## Words

- **Grip time:** from switching the coil off until the brake has 90 % of its torque.
- **Plate landing:** the moment the moving plate touches. We expect it near the start of torque.
- **Bad day:** the project's pessimistic case: weaker motor, more resistance, twice the friction.
- **Regeneration:** a braking motor sending energy back to the supply.

## The five corrections, with the sums

### 1. The brake travel table (unknowns, finding 1 and card G)

The page says it assumes that the brake "grips all at once". That is disclosed. But a 4 N·m brake cannot stop the arm at once, and the page then draws conclusions in millimetres.

- Brake at the joint: 4 × 15 = 60 N·m. Gravity takes 17.28. The rest, 42.72 N·m, slows 0.308 kg·m² at 139 rad/s².
- Extra travel = speed² ÷ (2 × 139) × 0.4 m. Gear friction would help a little and is left out, as on the page.

| Delay | From rest: page | From rest: with braking | From 6 rad/s: page | From 6 rad/s: with braking |
|---:|---:|---:|---:|---:|
| 20 ms | 4 mm | 6 mm | 52 mm | 126 mm |
| 28 ms | 9 mm | 12 mm | 76 mm | 159 mm |
| 38 ms | 16 mm | 23 mm | 107 mm | 203 mm |
| 108 ms | 131 mm | 184 mm | 390 mm | 600 mm |

- **A slow relay costs more than the page says.** Ten extra milliseconds add 44 mm at 6 rad/s, not 31. A sister page, [relay](../stopboards/relay.md), gives 46 mm from older runs. That agrees with our sum and not with the page's.
- **The 25 mm limit is not total travel.** In [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), line 42, it counts only wrong motion *beyond a healthy stop*. The page sets whole travel beside that limit, which mixes two measures.
- **Card G's forecast survives.** Compared the right way, ten extra milliseconds add 44 mm at top speed, over the limit, and about 10 mm from rest, under it.
- **Brake torque is as important as brake time.** The page ranks only closing time first. The brake's holding torque belongs in the same row.
- **The arm's inertia changes everything.** With 0.83 kg·m² (safety page) the 6 rad/s, 28 ms case is about 239 mm. The unknowns page uses 0.308, the methods page 0.71 plus the rotor, the safety page both. The three pages need one stated arm.

### 2. Freely spinning motor (unknowns, headline and rows 2, 5)

- The maker warns that any attached motor must spin freely during calibration (`vendor/moteus/docs/guides/calibration.md`, "Important Safety Warning"). The safety page says the same in its finding 18. **So two of the three pages contradict each other.**
- The limited option needs a known Kv and still turns one full turn each way.
- Affected: row 2(b) 20 A heat, row 2(c) torque pulses, row 5 noise beside a motor lead. Card E itself says it needs an x1.
- Not affected: 2(a), and rows 1, 3, 4 and 6.
- **The price line hides this.** It names motor, gear, c1 and brake. The x1 is not in it. The maker's announcement gives $169.
- **Corrected sentence:** "Rows 1, 2(a), 3, 4 and 6 need no turning motor."

### 3. What the brake click means (unknowns, card B)

- mayr defines t11 as the time to 10 % torque and t1 as the time to 90 % (B.8981.EN p. 3). For size 80 with direct-current switching they are 15 and 20 ms (p. 18).
- Our 24.3 to 31.9 ms are to 90 % ([STOPBOARD](../../topics/STOPBOARD.md), "All limits and times").
- Card B itself expects the click near 15 ms. It then accepts a circuit "under about 30 ms" and compares with 38 ms. Those limits come from the 90 % scale.
- By mayr's own gap of 5 ms, a click at 30 ms means about 35 ms to 90 %. That is slower than the slowest brake we simulated.
- **Better mark:** a click under about 27 ms (31.9 minus 5), or measure torque. The methods page, finding 13, already explains the difference. The two pages were not lined up.
- **Also missing in card B:** the 24 V stage must last 140 ms for size 80 (p. 18). The manual lists a time that is too short *or too long* as misuse (p. 19).
- **Voltage:** the card says 58 V clamp. The chosen SMCJ58A starts to conduct at 64.4 to 71.2 V (STOPBOARD parts table). The other pages say 68 V. Use that.

### 4. The 32 mΩ reading and the bad day (unknowns, finding 3)

- The arithmetic is right: 32 × 1.3 = 41.6 mΩ gives 18.2 A allowed against 20.2 A needed.
- But the code's bad day is 1.3 times the data sheet (`studies/package/sweep.py`, `BAD`). That is 31.2 mΩ. If the 30 % is meant to cover a motor that differs from its label, 32 mΩ uses it up and little more: 21.0 × √(31.2 ÷ 32) = 20.7 A allowed. **It still passes by about 3 %.**
- PACKAGE does not say what the 30 % covers. That must be settled before the "fails" is repeated.
- **The reading itself is doubtful.** Inductance was 45 % high too. Copper temperature cannot do that. A systematic error of the drive or its cable could raise both. The [heat page](../heat/m8325s.md) found that ODrive's older open code divides the *commanded* voltage by current, so transistors and cable count.
- The post does not name the motor in the settings. The same user names the M8325s in other posts of the thread.
- **What stands:** card A is cheap, quick and worth doing first. The pass-mark problem at BENCHDAY line 62 is real: 32 + 3.1 = 35.1 mΩ passes a limit of 37.5.

### 5. Returned power on the bench (safety, energy sums, finding 7, card C)

- The page says at most 52 W, from gravity at 3 rad/s. The kit's quick strokes go 1.2 rad in 0.36 s (`studies/benchday/steps.py`, `fast`). Peak speed is 1.875 × 1.2 ÷ 0.36 = **6.25 rad/s**.
- Slowing the arm returns motion energy too. By hand the peak is about 57 W with 0.308 kg·m², and about **165 W** with 0.83.
- **The clamp still copes.** 28² ÷ 1 = 784 W.
- **The drive alone may not.** 165 W needs √(165 ÷ (1.5 × 0.0271)) = 64 A of heating current. Our limit is 60 A for everything. So "might pass without a clamp" fits only the light arm.
- The supply limit has the same gap. The page asks for 2.5 A from gravity and winding heat. Accelerating the quick strokes needs a similar power on top.
- **A missing risk:** lowering `servo.max_voltage` to 32 V also makes the drive let go sooner. From 24 V that takes only 0.0012 × (32² − 24²) = 0.54 J. If the clamp fails while the arm is up, the arm drops. The page should say so beside the proposal.

## Claims checked

"Upheld" means: the source says it, with those units and conditions. It does not mean the project's use of it is right.

### unknowns.md

| No. | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | 20 ms or 90 ms; delay 15 or 60 ms; mean, cold, nominal gap | **Upheld** | B.8981.EN p. 18 |
| 1 | "Worth more than the choice of brake" | **Upheld, narrow** | True within mayr's sizes 40 to 100 (15 to 30 ms). Other makers were not compared there |
| 1 | Travel table; ±2 ms is good enough | **Corrected** | See correction 1. ±2 ms is ±9 mm at 6 rad/s, not ±5 |
| 2 | The simulated "plain relay" had no contact delay | **Upheld** | `joint/cases/layers.py` switches off only the boards' rules; `boards.py` keeps the 0.17 to 0.29 ms timer; the brake keeps 24 to 32 ms. This contradiction with VIRTUALJOINT is real |
| 2 | mayr asks for a 3 mm contact gap | **Upheld** | p. 22, section 7.5 |
| 3 | Settings file with 32.0 mΩ, 14.3 µH, 0.0827 N·m/A | **Upheld** | Forum post 8, 2025-04-18. The page also gives the maker's 24 mΩ and 9.9 µH, phase to neutral |
| 3 | "Fails by 10 %" | **Corrected** | See correction 4 |
| 4 | 1.27 K/W and factor 2 are guesses | **Upheld** | `studies/gearing/catalog.py`, `rth_rule`; `sweep.py` runs both 1.414 and 2 as "disputed" |
| 5 | 0.147 falling to 0.125 N·m/A at 20 A; friction 0.37 N·m plus 8.8 % | **Upheld** | arXiv 2110.01562, section III-C. The falling constant is a fitted model term, not separate readings |
| 5 | Scale should show 2.68 kg at 50 A with "5 %" loss | **Corrected, small** | The code's curve gives 3.6 % at 50 A: 1 ÷ (1 + (50 ÷ 258)²). So 2.72 kg. The test can still tell the cases apart |
| 6 | Ruler and scale method; REV publishes only breaking loads | **Upheld** | REV load ratings: 240, 250 and 290 N·m, shock warning, nothing on efficiency or play |
| 7 | The reset lead changed 0 of 66; 30 ms instead of 3.8 ms | **Upheld, weaker than it sounds** | VIRTUALJOINT says not to rank the lower rows, because faults that need them are rare in the list. The 30 ms route is the supply cut, which needs a board nobody has built. RESETSTOP calls the cut a poor backup while lowering |
| 8 | The maker's fit points to 412 ns | **Upheld, weaker** | `fw/moteus_hw.cc` says 0.33 raised to 0.7 µV·s. The comment says the losses "were fitted together". So other losses may hide in the figure. GUARDPACK already prints both numbers |
| 8 | "This evidence leans towards the bought drive" | **Corrected** | 187 against 171 of 384 leaves out one fault, a current sensor 3 A off. With all nine kinds Revision E stops 219 of 432 and the x1 187 at 412 ns (GUARDPACK table) |
| 10 | 2,370 hours; 17 mV | **Upheld** | Sums repeated |
| 11 | At most 8 cells for sharp braking without a battery that can always charge | **Upheld** | `electrical-setup.md`, "Hardware design considerations". 77 V repeated by hand. It assumes no clamp and no losses, as stated |
| Card D | 0.08 A; three resistors in place of a motor | **Upheld** | 1.2 V ÷ 15 Ω. `d raw` syntax is in `docs/protocol/diagnostic.md` |
| Table | MEASURE has no brake test | **Upheld** | MEASURE's nine tests |

### methods.md

| No. | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | U8: 0.141 and 0.137. RI50: 0.105 and 0.094 | **Upheld** | Lee section IV-B; Urs section 5.2. For the U8, the voltage constant also came through the drive's own voltage and resistance |
| 2, 5 | Kv error 7 / 10 / 40 %. Resistance 2 / 18 / 53 %, leaving out one pair | **Upheld** | Maker's blog, 2025-04-24, new firmware. The 55 % for the pair left out: could not check |
| 3 | 8.27 ÷ Kv; peak and RMS mix-up | **Upheld** | Sums repeated; ODrive footnotes 1 and 2 |
| 4 | 95 % of errors under 0.39 N·m | **Upheld** | arXiv 2110.01562, III-C |
| 6 | Friction figures 16 times apart | **Upheld, wide** | The low value has a 95 % range of 0.06 to 0.26. So the ratio is somewhere from 10 to 43 |
| 7 | iCub knee: about 1 N·m modelled, 2 measured; 1.27 and 1.95 in the better model | **Upheld** | arXiv 1906.05070, results and table. Another gear type, as the page says |
| 8 | Inertia 67 % apart; 1 %, 2.5 % and 4 to 5 % methods | **Upheld** | Urs section 5.3; Sziki. The rotor-in method is given as 4.3 to 5.3 % |
| 9 | Humanoid Lite "may have" used commanded torque | **Corrected, stronger** | Its section IV-B ramps the torque *command*. The load cells are described in another test |
| 9, 10 | 243 and 202 N·m/rad; 10 and 46 mrad; 7.0 ± 1.3 arcminutes; 56 to 82 mrad | **Upheld** | COMPAct Table II and Fig. 8; arXiv 2410.16591; arXiv 2202.12395 section 4.5 |
| 11 | Short time constant fitted from one picture a minute | **Upheld** | Lee section II-C: 1/60 Hz. A fair objection, and it is the page's own |
| 12 | "The project's estimate of about 3 K/W" | **Refuted** | The project uses 1.27 K/W for this motor (`catalog.py`). 1.2 W gives about 1.5 K, not 4. **The conclusion gets stronger:** a 5 A supply cannot heat this motor usefully |
| 13 | Three meanings of brake time | **Upheld** | mayr p. 3; patent US10016895 |
| 13 | No procedure found for closing | **Refuted, small effect** | US7047797 gives one. It probably fails with our fast clamp, see below |
| 13 | Two readings say little; ten give ±0.7 ms at 1 ms scatter | **Upheld** | t-values 12.7 and 2.26 are right |
| 14 | ABB 2 ms typical, 5 ms at most | **Upheld** | Manual p. 207, through a page reader |
| Table | The kit pushes the brake to 4.3 N·m, over mayr's limit | **Upheld, important** | `steps.py`, `grip`: 4.3 with a cap of 4.5. mayr p. 25: slowly, and only to the lower tolerance limit. That is 4 N·m, or 3.6 above 60 °C (p. 15). Slipping it means the linings need treatment. Fix this before any real brake is tested |
| Table | 33 ms to 2 N·m is looser than its source | **Upheld** | Same mix of end points as correction 3 |

### safety.md

| No. | Claim | Verdict | Evidence |
|---|---|---|---|
| Sums | Drop energies, speeds, fall times, bus voltages, stall torque | **Upheld** | Repeated by hand. 0.5 A at 24 V does hold about 21 N·m |
| Sums | Largest return 52 W | **Refuted** | See correction 5 |
| 1 | The maker calls a cheap lab supply the most dangerous source | **Upheld, but half the advice** | The same list says to power from a battery and not a supply, with the battery below 75 to 80 % charge. The page rejects batteries and does not say the maker disagrees |
| 2, 5 | 40 V from outside, 3 A reverse, sources only, output capacitor | **Upheld** | EX354 manual, specification and protection sections. One model only |
| 3 | Rigol warns against loads that push current back | **Upheld** | Page 5. Our reading says it can also damage the device |
| 4 | A diode protects the supply, not the bus | **Upheld** | Magna-Power, who sell the option |
| 7 | Code for both ways of burning energy | **Upheld** | `bldc_servo_control.h` 1434 on. x1 uses the 3 V margin. The conclusion is corrected above |
| 9 | Under-voltage fault only below 4.0 V | **Upheld** | Same file, line 1790 on |
| 10 | 0.53 s mean; 1.42 s; 0.25 s at 0.45 m/s and 0.40 s at 0.15 m/s | **Upheld** | Etherton 1987. The summary's "0.3 to 0.5 s" leaves out the slow tail, 1.42 s. Use that for distances |
| 11, 12 | Stop button is a back-up; gap table | **Upheld** | WorkSafe NZ, September 2026, printed pp. 34, 40, 41, 47; OSHA Table O-10 |
| 13 | 1.6 m/s; 51 mm for 32 ms | **Corrected** | Constant is right. OSHA (h)(9)(v) adds sensor time, control time, brake wear and reach-in depth. 51 mm covers none of these, so it is not a distance to use |
| 14 | People are hurt inside the robot's space; 250 mm/s | **Upheld** | OSHA manual, V.4 and VI.4.4 |
| 15 | 14.9, 33.9 and 79 J | **Could not check** | Publisher and archive both refused us |
| 16 | Stop-button contact: 0.5 A at 24 V endurance, 0.55 A at 125 V | **Upheld** | Schneider ZBE102 datasheet |
| Table | BENCHDAY never mentions a series diode | **Upheld** | No hit for "diode" in the file. MEASURE safety step 4 has it |
| Table | One switch must cut motor power and brake coil | **Upheld** | `steps.py` gives the coil "its own switch" and never says that one action does both |
| Table | 17.28 N·m with 0.18 kg·m² needs the weight near 0.10 m | **Upheld** | 0.18 × 9.81 ÷ 17.28 = 0.10 m. Any real shape needs its balance point at or inside that. **This reaches beyond the bench:** the virtual joint uses the same pair |

## Contrary evidence the pages missed

- **Closing time from coil current.** Patent [US7047797](https://patents.google.com/patent/US7047797B2/en) switches the coil off and looks for a current peak that "indicates the time of contact between the elements". It uses a clip-on ammeter or a resistor. It gives no milliseconds and no accuracy, and it does not describe the path the current takes after switch-off. **With our fast clamp it will probably not work.** The [brake page](../brakes/times.md) estimates 0.71 H. Then 0.84 A against 68 V is gone in about 0.71 × 0.84 ÷ 68 = 9 ms, before the plate lands near 15 ms. With a plain diode the mark should be visible. So card B still needs its microphone or contact sensor.
- **The maker prefers a battery to a supply** for returned energy (see safety finding 1). Keeping lithium off the first bench is still sensible, but for fire, not because the maker agrees.
- **A user's geared test argues weakly against a large torque loss.** The [heat page](../heat/m8325s.md), finding 6, notes 82 N·m at about 40 A through 25:1. By hand that is 82 ÷ (25 × 40) = 0.082 N·m/A before gear loss. It is one report with few conditions. The unknowns page should cite it beside the U8-like case.

## Where the pages disagree with each other

| Subject | Page A | Page B | Use |
|---|---|---|---|
| Free motor | unknowns: not needed for the first six | safety: required for set-up | safety |
| Brake clamp voltage | unknowns: 58 V | methods: 68 V | 68 V |
| End of brake time | unknowns: click, judged by 90 % limits | methods: three separate marks | methods |
| Moving mass at the joint | unknowns: 0.308 | methods: about 0.85; safety: both | Weigh the arm. Until then, show both |
| Cooling | unknowns: 1.27 K/W | methods: 3 K/W | 1.27, still a guess |
| Repeats of the brake test | unknowns: 20 per circuit | methods: 10 cold, 10 warm | 20, half of them warm |
| Top priority | unknowns: brake, winding, gear | safety: one button for everything | Both. The button test comes before any arm is raised |

## An order that survives this review

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

1. The owner states a travel limit in millimetres. It costs nothing.
2. Winding resistance with a supply and a meter. No drive, no turning.
3. Gear with lever, weights and ruler. No electricity.
4. Brake alone: click, coil current and slow holding torque, never above 4 N·m. Cold and warm.
5. Bare c1 with three resistors: the reset pin.
6. One button that cuts motor power and brake coil, tested with no arm.
7. Only then a drive with a motor that turns freely, behind a fixed panel.

Nobody within reach of a powered joint or a hanging weight at any step. Buying needs the owner's written yes.

## What we did not check

- **Shop prices.** The pages say they saw search results only. We did not confirm any.
- **Nesler's, Lee's and Urs's raw data.** We read the text, not the data.
- **Gealy, Katz's thesis, the HX711 and current-sensor data sheets, the TAL220 data sheet.** Not opened, or opened without finding the figure. Katz's 2019 post does support the 5 K, 10 A and 0.5 V per volt figures.
- **The Rigol DP800A protection times and OSHA 1910.333.**
- **The transistor's diode voltage.** The 0.8 V behind "412 ns" is still an estimate. The shared search allowance ran out before we could look.
- **Published play or efficiency for the REV kit, and a price for the brake.** Same reason. "Not found" on those points rests on the original pages' searches.
- **The code of the kit beyond the lines named here.** Our power sums for the quick strokes are by hand. The simulation can settle them.
