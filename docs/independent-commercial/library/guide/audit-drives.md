# Audit: how much of our drive, motor, current, heat and supply work was already known?

*2026-12-23. Reading and hand arithmetic only. Nothing was run or measured. All project numbers are simulation, calculation or estimate.*

**Most of the design choices could have come from a spreadsheet, a datasheet and an afternoon of reading.** Of 24 main results below, 13 were already known, 9 were worth checking on our design, and 2 look new. The clearest case: two formulas and one motor page reproduce the heart of our 6,545-row package search to within one percentage point.

**The simulations earned their keep in two places.** They showed what the real vendor firmware does when something goes wrong, and they caught mistakes in our own hand sums. They were poor value where the answer hangs on a number nobody has measured.

**The common cheaper route is: do the sum, name the input that decides it, measure that input.** Four inputs decide most of this group: the motor's cooling (K/W), its torque at high current, the gear's stiffness, and the drive's slow current noise.

## How I judged

- **ALREADY KNOWN:** published work or a short sum gives the result, including a number close enough for the decision.
- **WORTH CHECKING:** the principle is known, but the number for our parts was not.
- **GENUINELY NEW:** I found no published equivalent. I made about 18 web searches and did not search paywalled papers, so read this as "not found", not "first ever".
- Sums marked *same inputs* use the study's own inputs. They show that a simulation was not needed. They do not show that the inputs are right.
- PACKAGE's sizing, GEARING, LEGRATIO's margins and SUPPLY are calculations, and mostly say so. Calling them "simulation" would be unfair to them.

## The verdicts

| # | Study | Main result in one line | Verdict | Decision it changed | Cheaper route |
|---|---|---|---|---|---|
| 1 | [EVIDENCE-MOTORS](../../EVIDENCE-MOTORS.md) | Some robot motors lose 21 to 25% of torque per amp near 50 to 58 A | ALREADY KNOWN | Counts against low gear ratios | This was the cheap route: it reads other people's data |
| 2 | [GEARING](../../topics/GEARING.md) | A small bought drive reaches almost every joint a perfect drive could; motor heat stops both first | ALREADY KNOWN | Removed the case for a custom power stage | Sum A, before looking at drives |
| 3 | [PACKAGE](../../topics/PACKAGE.md), sizing | 9 cells; 14:1 to 15:1 is the only bad-day window | ALREADY KNOWN (as a method) | Picked battery, motor and gear | Sum A in a spreadsheet, about 20 lines |
| 4 | PACKAGE, clamp | The clamp must be 1.0 Ω, not 1.5 Ω | ALREADY KNOWN | Changed the resistor | Sum B, one line |
| 5 | PACKAGE, one settings list | Settings chosen by separate studies contradicted each other | WORTH CHECKING | Produced one list | Put all limits in one ordered table first |
| 6 | [LEGRATIO](../../topics/LEGRATIO.md), ratio | Start at 15:1; low ratios fail on heat, high ones on voltage | ALREADY KNOWN | 14:1 became 15:1 | Sum A, using only gears that are on sale |
| 7 | LEGRATIO, landing | Hardest landing grows from 562 to 853 N from 8:1 to 15:1 | WORTH CHECKING | Kept 12:1 as an option | Trend from a paper; size needs a drop test |
| 8 | LEGRATIO, easing program | Easing torque inside the friction band can save heat, but it had a bug | WORTH CHECKING | Optional at 15:1 | Measure stall heat first; the gain may not be needed |
| 9 | [THERMAL](../../topics/THERMAL.md) | A fan-cooled x1 holds 30 A stalled; the margin at 8:1 is thin | WORTH CHECKING | Fan on the x1; more gearing | One x1, one fan, one locked motor |
| 10 | [RIPPLE](../../topics/RIPPLE.md) | Least total heat is at 11 to 50 kHz, and the minimum is shallow | ALREADY KNOWN | Removed "faster switching" as a reason for custom | Sum C |
| 11 | [FASTLOOP](../../topics/FASTLOOP.md) | A 60 kHz loop rarely matters at a geared joint | ALREADY KNOWN | Same | Sum D |
| 12 | [REGEN](../../topics/REGEN.md), voltage rise | Without a battery the supply passes 54 V in 0.4 to 2 ms | ALREADY KNOWN | Clamp and diodes | Sum B |
| 13 | REGEN, moteus after its own fault | It reports the fault, then keeps driving for 192 control periods | GENUINELY NEW to us | `servo.cooldown_cycles` 64 | Reading the firmware. The simulation only confirmed it |
| 14 | [SHORT](../../topics/SHORT.md), sense resistor | Bare 20 mΩ on a c1 fails 34 of 36 shorts | ALREADY KNOWN | Withdrew the resistor swap | Sum E |
| 15 | SHORT, phase pin | Small filters save the amplifier pins but not the phase pin | WORTH CHECKING | Revised board, with power diodes | List every pin limit before simulating |
| 16 | [CURRENTCHECK](../../topics/CURRENTCHECK.md), the idea | Trip when measured current is well above its limit | ALREADY KNOWN | A proposed patch | ODrive and VESC already ship it |
| 17 | CURRENTCHECK, the number | 2 times is quiet on x1; 1.5 times stops 99 of 200 healthy machines | WORTH CHECKING | Limit set at 2 | Log peak current on a real drive |
| 18 | [WEAKOUT](../../topics/WEAKOUT.md) | A voltage rule in moteus noticed 960 of 960 weak faults | WORTH CHECKING (method known, patch new) | Removed a reason for custom hardware | Start from the fault-diagnosis papers |
| 19 | [REVEINJOINT](../../topics/REVEINJOINT.md), monitor | The monitor alarms all the time at a real board's noise | ALREADY KNOWN | Weakened the case for Revision E | Sum F, two lines |
| 20 | [SHOWDOWN](../../topics/SHOWDOWN.md) | moteus ties on fingers only if its slow noise is a few mA higher at most | WORTH CHECKING | Left the finger drive open | Record a real c1 for an hour |
| 21 | [ROBOTPACK](../../topics/ROBOTPACK.md), false stop | The watcher took gear twist for a broken sensor; 24 of 24 crouches fell | ALREADY KNOWN | Twist rule | Sum G, one division |
| 22 | ROBOTPACK, whole robot | Supply, one-leg braking and heat with all 24 joints together | WORTH CHECKING | Stronger shoulder; shared brake wire when not stepping | None as good; this needs a whole-body model |
| 23 | [SHAKE](../../topics/SHAKE.md) and [SUPPLY](../../topics/SUPPLY.md) | Buy, unless design time is free | ALREADY KNOWN | Confirmed the main advice | Sum H, three lines |
| 24 | CURRENTCHECK and WEAKOUT, side effects | Field weakening and small motors near top speed trip these checks in healthy work | GENUINELY NEW | "Do not combine" warnings | None found |

## The proofs

### Sum A. Two limits set the gear window

*Rows 2, 3 and 6. Same inputs.*

**Inputs.** ODrive prints 0.083 N·m/A, 24 mΩ, 9.9 µH and 20 pole pairs for the M8325s ([maker's page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html)). The project adds a guessed cooling figure of 1.27 K/W, a gear friction of 9.65% plus 0.41 N·m, and a job: hold 17.28 N·m, 12 rad/s. Air is 40 °C and the winding limit 110 °C.

**Lowest ratio: heat at standstill.** Copper has 33% more resistance at 110 °C than at 25 °C.

- Allowed heat: 70 K ÷ 1.27 K/W = 55 W.
- A stalled motor can put twice the average heat in one phase. So 55 = 2 × 1.5 × (0.024 × 1.33) × I², which gives **I = 24 A**.
- Current needed: (17.28 × 1.0965 + 0.41) ÷ 0.083 = 233 A, divided by the ratio.
- 233 ÷ 24 = **9.7, so 10:1 is the lowest ratio.** GEARING and PACKAGE both say 10:1.
- Bad day (motor 10% weak, resistance up 30%, friction doubled): 287 ÷ 21.0 = **13.7, so 14:1.** Both studies say 14:1.

**Highest ratio: voltage at speed, at 15:1.**

- Empty battery: 9 cells × 2.9 V × 0.95 = 24.8 V. With 91% usable, one phase gets 24.8 × 0.91 ÷ √3 = 13.0 V.
- Motor speed is 12 × 15 = 180 rad/s, so it generates ⅔ × 0.083 × 180 = 10.0 V.
- About 45 A is needed to lift and accelerate. It costs 1.5 V in resistance and 1.6 V, at right angles, in inductance.
- Needed: √((10.0 + 1.5)² + 1.6²) = 11.6 V. Margin 13.0 ÷ 11.6 = **13%. PACKAGE's table says 13%.**
- The same sum at 16:1 gives **7%. The table says 7%.**

**What it means.** The search was the right calculation, but a spreadsheet was enough. The 6,545 rows add width, not certainty. Our own [heat library](../heat/similar.md) puts the cooling figure anywhere from 1.16 to 2.04 K/W. At 2.04 the stalled limit falls to 24 × √(1.27 ÷ 2.04) = 19 A, and the *expected* window then starts at 12.3:1. **One measured K/W is worth more than the whole table.**

**The stall factor is published.** Lenze's servo drive manual asks for a lower current at zero speed for some motors, because the loss in single phases doubles ([i950 manual, p. 268](https://www.manualslib.com/manual/1598415/Lenze-I950.html?page=268)). Heat goes with current squared, so the current falls to 1/√2, or 71%.

### Sum B. Braking energy

*Rows 4 and 12.*

**Voltage rise.** Energy in a capacitor is ½CV², so time to a limit is C(V₂² − V₁²) ÷ 2P. With REGEN's 470 µF, 250 W and 54 V:

| Full battery | By hand | REGEN's table |
|---|---:|---:|
| 33.6 V | 470 µF × (2,916 − 1,129) ÷ 500 W = 1,680 µs | 1,679 µs |
| 37.8 V | 470 µF × (2,916 − 1,429) ÷ 500 W = 1,398 µs | 1,397 µs |

The simulation returned the textbook formula to three digits.

**Clamp.** A resistor across voltage V burns V²/R. It must burn at least what comes back, so R is at most V²/P. PACKAGE gives this sum itself: 40.8² ÷ 1,353 W = 1.23 Ω. The first value, 1.5 Ω, was wrong because the *motor* had changed since it was sized, not because the physics was hard.

**The advice was already in the maker's manual.** The moteus guide says that a battery helps only below about 75 to 80% charge, that 8 cells is the sensible maximum for hard braking without such a battery, and that a cheap lab supply is the most dangerous source (`vendor/moteus/docs/guides/electrical-setup.md`, "Hardware design considerations"). ODrive's getting-started page gives the same power sum: motor voltage times motor current (`vendor/ODrive/docs/getting-started.rst:35`).

**What was not in any manual** is row 13. moteus keeps driving after it reports an over-voltage fault. That came from reading `bldc_servo_control.h`.

### Sum C. Switching rate

*Row 10. Same inputs.*

RIPPLE's own M8325s figures fit two simple terms. Motor heat is about 41 ÷ √f + 200 ÷ f², and drive heat about 0.5 × f, in watts with f in kHz. Check at 60 kHz: 5.3 + 0.1 = 5.4 W, against 5.3 W in the table. The sum of both is least near **15 kHz**. RIPPLE says 14 kHz.

**Published work shows the same shape.** Amirpour and others computed the best rate for an electric-car drive and found it between 10 and 50 kHz, depending on load and speed ([IEEE OJIES 6, 2025, abstract and section IV](https://research.chalmers.se/publication/546713/file/546713_Fulltext.pdf)). That is a far larger, high-voltage motor with different transistors. So the shape carries over and the matching numbers are partly luck.

**Still useful:** the small ironless motor, where a bought drive runs out. That case is worth checking for anyone who picks such a motor.

### Sum D. Loop speed at the joint

*Row 11.*

A joint pressed on a wall is a mass on a spring. Well above its own frequency it passes a disturbance on by only (own frequency ÷ disturbance frequency)². For the 9:1 joint: (24 ÷ 417)² = **0.33%**. FASTLOOP prints 0.3%, and gives this sum itself. The exception, a light gearless finger on a hard wall, follows from the same formula: 196 Hz is close to 417 Hz.

### Sum E. A dead short through a larger sense resistor

*Rows 14 and 15.*

- The c1's driver chip allows ±1 V on its sense pins, or ±3 V for 200 ns, and −5 V on the phase pin, or −7 V for 200 ns ([TI DRV8323, SLVSDJ3D](https://www.ti.com/lit/ds/symlink/drv8323.pdf), absolute maximum ratings).
- With 20 mΩ, 1 V is reached at **50 A**.
- The shortest overcurrent delay is typically 2 µs (same sheet, `OCP_DEG` = 00b).
- Current rises at V/L. To stay under 50 A for 2 µs at 24 V, the shorted wire needs 24 × 2 ÷ 50 = **0.96 µH**, or more with a slow chip.
- That is very roughly a metre of wire. **Any short near the board breaks the limit.** The study tried 0.05 to 2 µH and saw 34 of 36 fail.

**Fairness: a hand sum also misled us.** An earlier page did this sum with 1 µH, got 0.96 V and called it "just inside". It looked at one pin and one wire length. The simulation then found the *phase* pin at −7.1 V. TI's guide warns in general terms about negative spikes around the low-side transistor and sense resistor, and shows clamp diodes as a secondary cure ([SLVAF66](https://www.ti.com/lit/an/slvaf66/slvaf66.pdf), sections 4.3 and 4.4). It does not give this number. So row 15 was worth simulating.

### Sum F. A monitor that is tighter than the noise

*Row 19. Same inputs.*

Revision E's rule wants the three phase currents to add up to less than 0.29 A ([WEAKOUT](../../topics/WEAKOUT.md)). Independent noise in three readings adds as √3.

| Noise per reading | Noise of the sum | Limit is this many times the noise | What the study saw |
|---:|---:|---:|---|
| 0.04 A | 0.07 A | 4.2 | Usable, but not calm |
| 0.145 A | 0.25 A | 1.2 | Alarm in 96 of 98 healthy runs |
| 0.36 A (moteus maker's figure) | 0.62 A | 0.5 | Alarm in 98 of 98 |

**A limit at 1.2 times the noise is crossed constantly.** Nobody needs a joint model to see that. The sum ignores any filter in the rule. Other rules in the monitor may also have fired.

### Sum G. Gear twist

*Row 21.*

ROBOTPACK gives it in one line: 35 N·m ÷ 1,614 N·m/rad = **0.022 rad, above the 0.020 rad limit**. With a gear half as stiff, 0.043 rad. The largest reading in simulation was 0.051 rad. The false stop was certain before the first run.

**The cure is also known.** A published patent application compares motor-side and output-side encoders, removes a stored no-load error, and multiplies the remaining twist by the spring constant to get torque ([WO2018203492A1](https://patents.google.com/patent/WO2018203492A1/en)). Our rule runs the same relation the other way. *I am noting prior art, not giving legal advice on using it.*

**What the study added:** the catalogue stiffness is not good enough for soft gears (0.021 rad left over), and stiffness known within 10% is (0.013 rad). It also showed that a wider limit would hide a wrong gear ratio.

### Sum H. Buy or build

*Row 23. Same inputs.*

- **SHAKE.** Full custom needs about 3,900 extra hours and bought drives about 1,150. The gap is 2,750 hours. Paid time adds $135,000 to the cost gap, which is about $49 an hour. The whole gap is $288,000 − $145,000 = $143,000. **So design hours make up about 94% of it.** Faults, noise and prices share the other 6%.
- **SUPPLY.** Break-even is fixed cost ÷ saving per robot: about $458,000 ÷ $369 = **1,241 robots**. The study's 20,000 draws gave 1,242.

An engineering guide from a design-software maker gives the same advice without a model: buy for tens, hundreds or even a few thousand units ([Altium, "Volume"](https://resources.altium.com/p/build-or-buy-which-route-to-go-as-an-engineer)). That is opinion, not data.

**100,000 draws gave precise shares of guessed inputs.** The headline moved from 67% to 96%, 92% and 94% in one day, each time because a *rule* was corrected. The useful output was the list of guesses that matter, not the percentage.

## Where the simulation was fair value

**Current check, the number (row 17).** The idea is old. ODrive stops when current passes its limit plus a margin, 8 A by default (`vendor/ODrive/Firmware/MotorControl/motor.cpp:635-643`, `motor.hpp:29`). VESC has an absolute current fault (`vendor/bldc/motor/mc_interface.c:2004-2011`). The floor is also a hand sum: 120 A × 0.044 Ω = 5.3 V, or 23% of 23 V, so weaker faults can never trip it. What nobody could tell us was the false-stop count on moteus. Even so, 99 of 200 at 1.5 times and 1 of 200 at 2 times came from very harsh synthetic work. One logged day on a real drive would be better evidence.

**Weak wrong voltage (row 18).** Comparing the voltage a drive asked for with the voltage its motor model implies is a standard diagnosis method. One open paper does this and finds that a 20% error in resistance hardly matters to its indicator ([Energies 16, 5722, sections 2.2 and 3.2](https://www.mdpi.com/1996-1073/16/15/5722)). **That comfort does not carry over to us.** The paper looks for one open transistor in a turning motor. We look for a steady wrong voltage near standstill, where resistance is most of the signal, and our review did see false stops with hot motors. The new part is a working rule inside moteus, its cost of 1,624 bytes, and the finding that it is blind when the program believes its own wrong voltage.

**Finger noise (row 20).** Three parts were known:

- Noise shared by all three phases cancels on the torque axis. That is a property of the transform.
- A larger sense resistor gives a better low-current reading. TI says so directly ([INA296A data sheet, section 8.1.1](https://www.ti.com/document-viewer/INA296A/datasheet/GUID-24F8E278-0AC6-497D-922C-D793592A77AB)).
- Force feedback reduces the effect of friction and other motor errors, but a stiff contact limits its gain ([series elastic actuator review, section 2](https://arxiv.org/pdf/0912.3956)).

The scale is a hand sum too: 5.7 mN per mA, so one gram (9.8 mN) is 1.7 mA. A limit of "a few mA" was to be expected. The exact 6 to 8 mA was not. **But the real drive's noise is still unknown, so the study could not decide anything.** The measurement should have come first.

**Landing force (row 7).** The MIT Cheetah paper shows that rotor inertia seen at the joint grows with the ratio squared. It also shows that this inertia raises the mass that hits the ground, up to a ceiling where the whole body counts ([Wensing and others, 2017](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf), sections III-A, equations 8 and 9, and III-B). So force must rise with ratio, but more slowly than the ratio. Ours rises 1.52 times while the ratio rises 1.88 times. The paper chose 5.8:1. **It warns that too high a ratio can break a leg on contact (section II-B).** Our 15:1 is well above theirs, for heat reasons, and our own page says that its landing columns do not describe the 43.5 kg robot. This is the open risk in the group.

**Drive heat (row 9).** The trend is a sum: the pessimistic drive falls to 55 A where 60 A is needed, so the ratio must rise by about 60 ÷ 55, from 8:1 to 8.7:1. The study says 8.5:1. The absolute temperature needed a board model, or one bench test. The two cases differ by 1.42 times in heat, and only the bench can choose between them.

**Whole robot (row 22).** Some of it was predictable. Knee torque grows with the sine of half the knee angle. From 35 N·m in the deep crouch (0.7 rad), a half crouch (0.5 rad) needs 35 × 0.479 ÷ 0.644 = 26 N·m; the study says 25. That holding a pose heats motors more than moving is also well known. Three things were not predictable by hand: that locking one leg while the other moves fells the robot, that ankle stiffness decides repeated lifts, and that heavy legs return far less braking power than the sizing bound.

## What went wrong in how we worked

1. **We simulated before listing the inputs.** SHOWDOWN, SHAKE and WEAKOUT all end with "nobody has measured this".
2. **We sized one joint in several studies.** The ratio moved from 8:1 to 8.5:1, 12:1, 14:1 and then 15:1. Sum A with gears on sale gives 15:1 at once.
3. **We searched for parts last.** 14:1 was chosen first and then found to be not for sale.
4. **We used limits without comparing them with normal readings.** The twist limit and the noise limit both failed a one-line check.
5. **Fine decimals hid coarse inputs.** A 1% margin on a cooling figure that is uncertain by 1.7 times is not a margin. PACKAGE and LEGRATIO now say so.

## Rules for the guide

| # | Rule | Why it works | When it fails | Strength | Source | Check in under an hour |
|---|---|---|---|---|---|---|
| D1 | Size a holding joint for 71% of the motor's turning current | At standstill one phase can carry twice the average heat | Heat spreads between phases; the joint keeps moving | Medium to strong: one maker's manual plus exact arithmetic | [Lenze i950, p. 268](https://www.manualslib.com/manual/1598415/Lenze-I950.html?page=268) | Hold a load, compare the three phase temperatures |
| D2 | Find the gear window with two sums: heat sets the lowest ratio, empty-battery voltage the highest | Current falls and speed rises with the ratio | Landings, which punish high ratios | Strong as arithmetic, weak if K/W is guessed | Sum A | Spreadsheet |
| D3 | Do not trust a motor's K/W from its weight: be ready for 1.7 times | Mounting and shape matter as much as mass | A maker's figure with your mounting | Medium: four motors | [heat library, finding 6](../heat/similar.md) | Needs a few hours: constant current until warm |
| D4 | Doubling the ratio makes the rotor feel four times heavier | Reflected inertia grows with the ratio squared | Never, for a rigid gear | Strong | [Wensing 2017, III-B](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf) | Turn the unpowered joint by hand |
| D5 | Make the brake resistor smaller than V² ÷ P, with P from every joint on that branch | It must burn all returned power at its switch-on voltage | A battery that can take charge is always connected | Strong | Sum B; ODrive and moteus guides | One line |
| D6 | Before raising a sense resistor, check that short current × resistance stays below the pin limit, on every pin | Current rises at V/L until the trip delay ends | Resistor in the motor lead with a high-voltage amplifier | Strong | [DRV8323 sheet](https://www.ti.com/lit/ds/symlink/drv8323.pdf); Sum E | One line for each pin |
| D7 | Set a fault limit at least 6 times the noise of the quantity it watches, and above its largest healthy value | Limits near the noise fire all the time | Slow drift, which is not random | Our judgment for "6"; arithmetic otherwise | Sum F | Log one healthy minute |
| D8 | Subtract torque ÷ stiffness before comparing the encoders on both sides of a gear | A loaded gear twists by a fixed relation | Play, friction, wrong torque report | Medium: a patent application and our simulation | [WO2018203492A1](https://patents.google.com/patent/WO2018203492A1/en) | Lock the output, push, read both encoders |
| D9 | Below about 1,000 robots, buy the drive | Design hours swamp the saving per unit | Your time is free, or no bought drive fits | Medium: opinion plus our estimate | [Altium](https://resources.altium.com/p/build-or-buy-which-route-to-go-as-an-engineer); Sum H | Fixed cost ÷ saving |
| D10 | Start switching at 15 to 30 kHz; change it only if ripple heat is above 10% of rated heat | Ripple heat falls and switching heat rises with rate | Ironless motors below about 20 µH | Medium: published shape, our numbers | [Amirpour 2025](https://research.chalmers.se/publication/546713/file/546713_Fulltext.pdf); Sum C | Compare board and motor temperature at two rates |

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. What is the M8325s' real cooling figure?**
*Why:* it sets the lowest gear ratio. *Method:* bare motor, shaft free, constant current through the windings from a current-limited supply until the temperature settles. Read winding resistance and case temperature. *Expected:* 1.27 K/W; at 15 A through two phases in series, 15² × 0.048 Ω ≈ 11 W cold, so roughly 14 to 15 K of rise. *Would change our minds:* above 1.7 K/W, or below 1.0. *Load:* hardware. *Priority:* high.

**Card 2. How much of a c1's current noise is slow?**
*Why:* it decides whether fingers need another drive. *Method:* record the idle phase readings at gain 20, then 40, for an hour. Split the noise at 100 Hz. *Expected:* 14 to 48 mA in all at gain 40; the slow share is unknown. *Would change our minds:* slow noise below 6 mA settles it for the bought drive, above 27 mA against it. *Load:* hardware, no motion. *Priority:* high.

**Card 3. What does healthy work really draw?**
*Why:* it replaces a synthetic false-stop count. *Method:* log peak phase current on an x1 during the hardest normal moves. *Expected:* below 65 A with a 60 A limit. *Would change our minds:* any healthy peak above 100 A. *Load:* hardware. *Priority:* medium.

**Card 4. What does a 15:1 leg do to its gear in a landing of the full robot?**
*Why:* published leg designs use far lower ratios, and our landing model used 8 kg. *Method:* add half the 43.5 kg robot to the landing model and retune its leg control. *Expected:* more gear torque than the 111 N·m found at 8 kg. *Would change our minds:* a peak above the 240 N·m at which the 5:1 stage failed. *Load:* heavy. *Priority:* high, before buying leg gears.

## What this audit does not show

- That the inputs are right. Sums A, C, F and H reuse the studies' own inputs.
- That the simulations were free of errors. I read pages and some formulas; I reran nothing.
- A complete search of the literature. Two pages on brake-resistor sizing and dual encoders by one maker could not be opened, so nothing here rests on them.
- The stop, sensing and finger-force studies in detail. Sister audits in this folder cover them.
