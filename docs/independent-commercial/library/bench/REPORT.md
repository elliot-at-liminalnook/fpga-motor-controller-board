# First bench tests: measure winding, gear and brake separately, push the brake with 3.2 N·m at most, and fit a series diode

2026-12-23, corrected after three second reviews ([SECOND](SECOND.md)) and a [citation audit](../audit/bench.md). **Hand sums only; nothing was run, bought or measured.** Project numbers are simulated or estimated.

**Nobody within reach of a powered joint or a hanging weight, at any step.** Buying needs the owner's written yes.

## Answer

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

1. Winding resistance, with supply and meter. The motor may twitch.
2. Brake alone: closing time, then slow holding torque.
3. Bare moteus c1 with three resistors: does the reset pin stop the output?
4. One stop action that cuts motor power **and** brake coil, tested without an arm.
5. Only then a drive with a freely turning motor, behind a fixed panel.

[MEASURE](../../MEASURE.md) line 15 already asks the owner for a limit on hand travel.

## What it changes in our design

- **Limit the routine brake test to 3.2 N·m delivered,** 2.9 from 60 to 80 °C. Rise slowly, hold 1 to 5 s. 4 N·m only as a rare acceptance test. Change the pass mark too.
- **One stop action opens motor power and coil.** The coil contact must leave the fast clamp working: 24 to 32 ms, otherwise 90 to 108.
- **Time a real brake before building the stop boards.**
- **Series diode in the bench supply lead.**
- **A 28 V clamp only while the supply is 24 V.** 28 V is our choice. Left in at 37.8 V, 1 Ω burns 37.8² ÷ 1 = 1,430 W without pause.
- **A supply current limit stated for each step.**
- **`servo.max_voltage` lowered for 24 V,** restored later.

## Findings

Confidence is in brackets. `steps.py`, `fits.py` and `hardware.py` are in `studies/benchday/`.

**1. The bench day raises the arm to 70 degrees.** [BENCHDAY](../../topics/BENCHDAY.md) says so since 17:13 on 2026-12-23. Raised, the arm holds 17.28 × (1 − 0.342) = 11.4 J. Falling, the hand reaches 2.1 to 3.4 m/s.
*Source:* `steps.py`. *Type:* code reading, estimate (high for the code). *Affects:* BENCHDAY, already corrected.

**2. The brake test exceeds the maker's limit.** The program asks for 4.3 N·m. mayr says: raise slowly, only to the lower torque limit. That is 4 N·m delivered, up to 60 °C, and 3.6 from 60 to 80 °C; hotter is lower still (p. 15). mayr's static-test leaflet asks that the brake's lowest torque be over 1.25 times the test torque: under 3.2 N·m, or 2.9 from 60 to 80 °C.
*Source:* `steps.py`, `grip`; mayr B.8981.EN pp. 15, 25; `docs/datasheets/library/brake_mayr_statictest_en.pdf`, p. 1. *Type:* maker's specification, code reading (high). *Affects:* `steps.py`, `fits.py`, `marks.json`, BENCHDAY.

**3. Cutting only the motor power drops the arm.** The brake coil has "its own switch"; nothing ties the two together. If the computer freezes, `hardware.py` leaves the coil on, so the brake stays open.
*Source:* `steps.py`, `look`; `hardware.py` 48, 56. *Type:* code reading (high). *Affects:* BENCHDAY, STOPBOARD.

**4. The switching circuit decides the brake's time.** Size 80 reaches 90 % torque in 20 ms with direct-current-side switching, 90 ms with alternating-current-side (means, cold brake). Our 24 to 32 ms are simulated, with a 68 V clamp.
*Source:* mayr p. 18; [STOPBOARD](../../topics/STOPBOARD.md). *Type:* maker's specification, our simulation (high for the means, medium for one brake). *Affects:* RECOMMENDATION step 5.

Hand travel, braking included: brake 60 N·m at the joint, load 17.28 N·m, 0.308 kg·m², no friction:

| Time to grip | From rest | From 6 rad/s |
|---:|---:|---:|
| 28 ms | 12 mm | 159 mm |
| 38 ms | 23 mm | 203 mm |
| 108 ms | 184 mm | 600 mm |

With the weight at the hand (0.83 kg·m²), 28 ms gives 5 and 239 mm. Our 25 mm limit counts travel beyond a healthy stop.

**5. Our simulated "plain relay" means a timer and the fast brake circuit, without relay delay.** Ten more milliseconds cost about 44 mm at 6 rad/s. A [timer with an electronic switch](../stopboards/relay.md) stays sound.
*Source:* `joint/cases/layers.py` 22, `joint/outside/boards.py`. *Type:* code reading, estimate (high for the code). *Affects:* VIRTUALJOINT 12, 194, 200; RECOMMENDATION 44.

**6. Check the winding without the drive.** One user's ODrive file holds 32.0 mΩ and 14.3 µH; the maker prints 24 mΩ and 9.9 µH. Post 8 names no motor, cable or temperature. The first post says the writer bought an M8325s kit; the file's 20 pole pairs and 0.0827 N·m/A fit it. 32 mΩ alone does not reject 15:1. moteus's own tool had an 18 % spread and 53 % worst error, one pair left out, no M8325s or x1 tested.
*Source:* [forum thread, posts 1 and 8](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8); [moteus author's test](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus). *Type:* user report; vendor measurement (medium that one real M8325s read 32 mΩ on its drive, high that checking pays). *Affects:* PACKAGE, LEGRATIO.

**7. Quick strokes return about 57 W with the light arm and 165 W with the heavy one.** The heavy arm is not chosen. Speed peaks at 1.875 × 1.2 rad ÷ 0.36 s = 6.25 rad/s. Lifting draws as much. At 24 V, coil excluded, the brake test draws 3.9 A and quick strokes 3.1 A (light) or 9.6 A (heavy). A 1 Ω clamp at 28 V burns 784 W, enough.
*Source:* `steps.py`, `fast`; `joint/outside/data.py`; [SECOND-2](SECOND-2.md). *Type:* estimate (medium; one reviewer's current sums). *Affects:* BENCHDAY.

**8. A 40.8 V clamp does not protect a 24 V bench supply; a series diode does.** One model withstands 40 V from outside. The moteus maker calls cheap lab supplies most dangerous.
*Source:* [EX354 manual](https://people.ece.ubc.ca/~eng-services/files/manuals/Man_PowerSupply_TTI-EX354Tv.pdf) pp. 2, 8, 9; moteus `electrical-setup.md`. *Type:* maker's specification and advice (high for that model). *Affects:* BENCHDAY, `steps.py`.

**9. Two good methods differed on torque per ampere by 3 % and 12 %.** Our kit states ±1.7 % and overturns the advice at 7 %. Both papers compare it with voltage per speed, not with a torque sensor's reading of a drive. So the gaps call for a second method, not a new limit. Swapping drives cannot expose a method error.
*Source:* [Lee 2019](https://par.nsf.gov/servlets/purl/10297861), [Urs 2022](https://arxiv.org/abs/2202.12365); BENCHDAY 107, 198. *Type:* measured, other motors (high for the gap, low on its cause). *Affects:* BENCHDAY.

**10. Lever and scale can judge the gear (optional).** At 17.28 N·m, raising and lowering should differ by 0.35 N·m at the input: 360 g on a 0.1 m lever. Let the weight hang free, with a stop just below.
*Source:* `data.py`; [REV ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings). *Type:* estimate (high for the method). *Affects:* LEGRATIO.

## Contradictions with our pages, checked again at 17:35

| File, line | It says | Found |
|---|---|---|
| BENCHDAY 35 | Brake torque "up to about 4 N.m" | The program orders 4.3 (`steps.py` 77) |
| BENCHDAY 47 | Clamp before step 5 | No diode. MEASURE 68 requires one |
| BENCHDAY 78 | Winding passes from 23.5 to 38 mΩ | A cold 32 mΩ motor gives 32 + 3.1 = 35.1 mΩ and passes |
| VIRTUALJOINT 12, 194, 200 | A plain relay did nearly as well | No relay delay simulated |

MEASURE has no brake test: a gap.

## Still unknown

- **How much the reset lead adds.** Without it, 0 of 66 simulated runs turned bad, but other parts acted first and two of three machines stood still. RECOMMENDATION 13 stands: with those parts broken, the motor let go after 3.8 ms with it, 30 ms without.
- The arm's real inertia.
- Brake scatter, warm closing time and price. How our supply takes returned energy.
- What PACKAGE's 30 % extra resistance covers. Decide before card A.

**One vote each, undecided:** a coil switch that opens by itself when the computer freezes (settle before raising an arm), a winding mark corrected to 25 °C, a separate coil supply, a 10 Ω resistor instead of a clamp.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

All are hardware.

| Question and why | Method | Expected by hand | Changes our minds | Priority |
|---|---|---|---|---|
| A. Winding 24 or 32 mΩ? Motor heat | 5 A through two leads, voltage at the motor, three pairs, temperature noted | 240 or 320 mV | Over 339 mV, or 261 if the 30 % comes on top | 1 |
| B. Brake time? Length of fall | No arm. Coil current and plate click; 10 cold, 10 warm | 24 to 32 ms to 90 % torque. Click about 19 to 27 ms, our estimate | Click over 27 ms | 1 |
| C. Gear friction? Motor current | Known weight hanging free, stop just below; slow pulls on the input | 360 g | Over 4 N·m at the joint | Optional |
| D. Does one action stop all? | Brake and contactor, no arm; repeat with computer frozen | Both off; same brake time as in B | Coil stays on once | 1 |
| E. Does reset end the output? | Bare c1, three 10 Ω resistors, 12 V, 0.5 A | 15 to 61 µs | Over 1,000 µs. A pass does not clear the x1 | 2 |

Card B: mayr gives 15 ms to 10 % torque and 20 ms to 90 %. No source gives the time of the click. Hold the 24 V stage 140 ms (p. 18). The coil kicks to 68 V: cover its terminals.

## Fallen or withdrawn

- **Fell in the second review:** softening RECOMMENDATION 13; new pass marks for winding and brake delay as first reported (newer marks exist); hand travel as a new question; card F as priority 1.
- **Withdrawn:** "none of the first six measurements needs a freely spinning motor" (calibration does); "15:1 fails its bad day by 10 %"; "about 3 K/W" (the project guesses 1.27); "at most 52 W returned"; 51 mm as a safety distance.
- **Withdrawn, dead time favouring the bought drive.** With all faults counted and limits fitted to each drive, Revision E stops 219 of 432. The x1 stops 147 if its dead time is 875 ns and 187 if it is 412 ns. Nobody has published which it is.
- **Withdrawn, "no procedure for closing time from coil current".** [US7047797](https://patents.google.com/patent/US7047797B2/en) has one, without times. It may fail with our fast clamp.

## Corrected after the citation audit

- All 13 audit rows (4, 11, 19, 22, 23, 24, 26, 27, 29, 31, 36, 42, 43) were checked at the source and accepted. None was rejected.
- **Row 4** is applied with SECOND's wording: 3.2 N·m routine, 4.0 rare.
- **Row 36:** the click estimate of 19 to 27 ms is SECOND's. It is not a maker's figure.
- **Rows 22, 23, 27:** table rows deleted, because BENCHDAY changed at 17:13. **Row 29:** row deleted, because it was no contradiction.
- **Card A:** the 275 mV mark is replaced by SECOND's two limits.
- **Confidential sources:** none found in this folder by a text search, nor in the text of the mayr, TAL220F, EX354, HX711, Rigol DP800A and Schneider files. Nothing had to be deleted.
- **Private details:** no home paths, private names, emails, signed links or quotes of 15 words were found.
- **Detailed pages:** [unknowns](unknowns.md), [methods](methods.md) and [safety](safety.md) now open with a list of what was overruled.
