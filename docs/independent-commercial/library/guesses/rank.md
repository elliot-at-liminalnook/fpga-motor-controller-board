# Which ten inputs deserve a measurement first

**Settle the arm before buying anything, then measure the brake, then the gear.** Three guesses carry most of the distances on our pages. One of them, how the arm's weight is spread, does not describe an arm with a load in its hand. Correcting it costs nothing and lengthens our main stop by about half.

- **The example arm is not a real arm.** 17.28 N·m with 0.18 kg·m² needs at least 17 kg, centred at most 10 cm from the joint. A load held 0.4 m out has about four times that inertia. By hand, a frozen program then lets the hand go about 145 mm, not 98.
- **Six studies lean on one brake estimate.** The range 24.3 to 31.9 ms comes from one calculation about one coil. Its "maker's ±20 %" is not in the maker's sheet as we read it.
- **The gear's stiffness belongs to another machine.** 1614 N·m/rad was calculated for a cable-driven leg.
- **Several of our agreements prove nothing about hardware,** because both sides read the same guess. The table [below](#agreements-that-prove-nothing) lists eight.
- **Two choices should survive all of this:** the bought drive against Revision E, because both got the same joint, and something that closes the brake. The distances will not.

Written 2026-12-23. Paper work only: nothing was run, bought or measured. Project numbers are **our simulation or estimates** unless a line says otherwise. Hand sums are ours.

## Words

- **Inertia:** how hard it is to speed something up or stop it turning, in kg·m². Weight far from the joint counts much more than weight close to it.
- **Reflected inertia:** the motor's rotor as felt at the joint, its own inertia times the gear ratio squared.
- **Play:** free movement before the gear teeth touch. **Stiffness:** torque needed to twist the gear by one radian.
- **Grip time:** from switching the brake's coil off until 90 % of its rated torque.
- **Headline:** a bold claim at the top of one of the six pages traced here.

## The ten, in order

Ranked by three things: how many headlines rest on it, how far the true value could be off, and how cheap the answer is. This is a judgement, not a calculation.

| | Input | Used now | Why it is weak | Headlines it can move | Cost of an answer |
|---:|---|---|---|---|---|
| 1 | **Arm: weight and inertia together** | 17.28 N·m, 0.18 kg·m², ±3 % | Both derived from a motor's ability, not from an arm | Every distance in VIRTUALJOINT; time to notice a fall in HOLDARM; the locked prediction | A drawing, then a scale |
| 2 | **Brake: grip time and torque of the real unit, cold and hot** | 24.3 to 31.9 ms, 4 to 7 N·m | Coil inductance guessed; maker gives means for a cold brake | All six pages | Bench, no arm |
| 3 | **Gear stiffness and play** | 807 to 2,421 N·m/rad, 2 to 30 mrad | Stiffness borrowed from a cable leg | False stops, the 0.065 rad rule, sinking onto a second gear | Bench, unpowered |
| 4 | **Reset to torque off, on a real x1** | 15 to 61 µs, then a supply cut 9 ms after the reset | Calculated; never tried on a board | ROBOTSTOP: 22 of 76 falls against 2 of 76 | Bench, clamped motor |
| 5 | **Gear friction, both directions, cold and warm** | 0.61 N·m + 11.9 % of load, ±50 % | One other gear, one stage; second stage guessed | WATCHMORE's force warning; HOLDARM's handover | Same set-up as 3 |
| 6 | **How hard and how fast people push** | up to 20 N·m, our choice | No source | "Healthy work was stopped on 1 of 28" and 4 of 28 | Force gauge on a fixed bar, no robot |
| 7 | **How late orders arrive** | 1 in 100, 2 to 8 ms, our choice | No source | WATCHMORE's order rules; the 20 ms permission | Computer and bus, no motor |
| 8 | **Current noise of an x1, and hot winding resistance** | 0.04 A for both drives | Maker's simulator offers 0.36 A for one reading, off by default | REVEINJOINT: is its monitor usable at all? | Drive on the bench |
| 9 | **Rotor inertia of the M8325s** | 5.33e-4 kg·m², 4.4 to 7.6e-4 | Not published. Three values in use differ 5 times | LANDCATCH; shock on the gear. Hardly the arm's stop | Same day as 5 |
| 10 | **Floor under a foot, and the landing block's force curve** | 20 kN/m per sole corner; curve scaled from another size | Both guessed | ROBOTSTOP "everything brakes"; LANDCATCH forces | A question to the maker, then weights |

**An eleventh input matters more than most of these and no bench can give it: how often each fault really happens.** All six pages count kinds of fault. "771 of 992" would change if the common faults were the bad ones.

## How much each guess moves the main result

One case by hand: the drive's program freezes at 4.7 rad/s downwards with the arm level. The hand is 0.4 m out.

Three steps: the arm falls freely until the brake starts (75 % of the grip time), then with half the brake's torque, then with all of it. Friction is 2.66 N·m and always slows the arm.

Nominal: inertia 0.18 + 5.69e-4 × 15² = 0.308 kg·m². Brake 4 × 15 = 60 N·m at the joint. Grip 28 ms.

1. Free: (17.28 − 2.66) / 0.308 = 47.5 rad/s² for 21 ms. Turns 0.109 rad, reaches 5.70 rad/s.
2. Half torque: slows at 49.9 rad/s² for 7 ms. Turns 0.039 rad, down to 5.35 rad/s.
3. Full torque: slows at 147 rad/s². Turns 5.35² / (2 × 147) = 0.097 rad.

Sum 0.245 rad × 0.4 m = **98 mm**. The simulation gives 102.9 mm for its nominal machine (joint/SPEC.md) and 98 mm in the middle of the locked prediction. So the sum is good enough to compare guesses.

| Changed input | Hand moves, mm | Against 98 |
|---|---:|---:|
| Arm as a 4.4 kg load at 0.4 m: 0.705 kg·m² | 145 | **+47** |
| Arm as an even 8.8 kg rod, 0.4 m long: 0.47 kg·m² | 123 | +25 |
| Brake hot, 30 % weaker: 42 N·m | 129 | +31 |
| Brake 75 % stronger: 105 N·m | 74 | −24 |
| Grip 31.9 ms / 24.3 ms | 109 / 88 | +11 / −10 |
| Friction 2.4 times / half | 89 / 102 | −9 / +4 |
| Rotor inertia 7.6e-4 / 4.4e-4 | 102 / 96 | +4 / −2 |
| Rotor inertia 1.0e-4, the lowest value seen | 92 | −6 |

**What to take away: for this stop, the arm's inertia and the brake's torque matter most. Rotor inertia and friction hardly matter.** They earn their places in the list through other pages. Combinations were not worked out.

## Findings

**1. The example arm's two numbers cannot come from an ordinary arm.**
- *Value:* weight moment = 17.28 / 9.807 = 1.762 kg·m. For any body, inertia is at least (weight moment)² / mass. So mass ≥ 1.762² / 0.18 = **17.2 kg**, with its centre at most 0.18 / 1.762 = **0.10 m** from the joint. All of 1.762 kg·m at the hand would be 4.4 kg and 0.705 kg·m².
- *Source:* `joint/outside/data.py` lines 15 and 21. The origin of 17.28 is in `studies/faults/joints.py` line 9: 30 A × 0.08 × 8 × 0.9, Revision C's motor and gear. Revision C's table gives 20 N·m for its acceleration (`docs/rev-c/ACTUATOR.md`, the "Heavy" row) at 100 rad/s², so 0.2 kg·m², and puts 90 % of it at the output (`docs/rev-c/MOTION.md` line 27): 0.18.
- *Type:* code reading and mechanics. *Confidence:* high for the limit; medium for the origin of 0.18, which we put together from two pages.
- *Affects:* VIRTUALJOINT, HOLDARM, WATCHMORE, REVEINJOINT, BENCHDAY, the locked prediction.

**2. With a real load in the hand, some "healthy" work asks more than the drive may give.**
- *Value:* "hard work" is 1 rad in 0.3 s against 10 N·m. Peak acceleration 5.77 / 0.3² = 64 rad/s². At 0.308 kg·m²: 64 × 0.308 + 17.3 + 10 = 47 N·m, or 38 A. That is the figure in our own file. At 0.833 kg·m² (0.705 + 0.128): 81 N·m, or **65 A against a 60 A limit**.
- *Source:* `joint/cases/work.py` line 16; torque per ampere at the joint 0.083 × 15 = 1.245 N·m/A.
- *Type:* estimate. *Confidence:* high for the sum. Whether anybody wants that move with that load is open.
- *Affects:* the healthy-work lists. This counts against the motor and gear we recommend, not for a custom drive: Revision E has the same 60 A limit there.

**3. The brake's grip time is one calculation, copied into every study.**
- *Value:* 24.28 to 31.85 ms. The lower end is 20 + 4.28 ms. The upper end is 1.2 × (20 + 6.54) ms. The added part comes from a coil inductance worked out from the maker's four switching times.
- *Source:* `studies/stopspec/circuits.py` lines 57 to 68, 163; `circuits.json`. Typed again in `joint/outside/data.py` 40, `landcatch/model.py` 59, `holdarm/parts.py` 16, `robotstop/__init__.py` 18.
- *Type:* our simulation on maker's numbers. *Confidence:* high that it is one source.
- *Affects:* all six pages.

**4. The maker does not state ±20 % on brake times in the text we read.**
- *Value:* size 80: t11 = 15 ms, t1 = 20 ms with fast switching, 60 and 90 ms with a diode. The sheet calls them **mean values for a nominal air gap on a cold brake**. We found no tolerance for them.
- *Source:* mayr B.8981.EN, 15/11/2022, p. 18; the same times in the catalogue P.898000. Searched the extracted text of both for "±" and "%". Text drawn inside pictures would be missed.
- *Type:* maker's specification. *Confidence:* medium-high.
- *Affects:* `joint/outside/brake.py` line 5 and `holdarm/parts.py` line 16, which both credit the maker. Hot, worn or wider-gapped brakes are outside the 24 to 32 ms, in a direction we do not know.

**5. The brake torque is not guaranteed either.**
- *Value:* 4 N·m, up to +75 %; 10, 20 and 30 % less above 60, 80 and 100 °C. The maker says the rating is "very likely to be reached" but not guaranteed, and names run-in, wear and dirt among the reasons.
- *Source:* mayr B.8981.EN p. 15, notes 1 to 3.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* our machines never go below 3.6 N·m (`data.py` line 40).

**6. 1614 N·m/rad is a calculated value for a cable drive.**
- *Value:* 1614 N·m/rad, "calculated" by its authors from the cable's elasticity and the pulleys, at a drive ratio of 5:1. Not measured, not a gear.
- *Source:* Hwangbo and others, Capler-Leg, [arXiv 1806.10632](https://arxiv.org/abs/1806.10632), section III (the 1614) and section IV (the ratio). Our borrowing is stated in `bench/joints.json` line 7. It is **not** stated in PARTS.md or `data.py` line 14, which only say "estimate".
- *Type:* published calculation. *Confidence:* high.
- *Affects:* all six pages, and a text search finds the same gear numbers in about 30 study folders. We did not open each one.

**7. Measured planetary gears lie on both sides of our lower end.**

| Gear | Stiffness, N·m/rad | How | Source |
|---|---:|---|---|
| Printed, single stage | 243 | measured | [arXiv 2510.07197](https://arxiv.org/abs/2510.07197), Table II |
| Printed, compound | 202 | measured | same |
| Printed, compound, 14:1 | 822 ± 10 | measured at ±20 N·m, motor-side encoder | [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), results section |
| Printed, compound with a second load path, 14:1 | 1,394 ± 167 | same | same |
| REV MAXPlanetary | **not published** | - | [maker's load page](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) gives static strength only |

- *Type:* measured by others. *Confidence:* high for the values; low as a guide to a metal gear.
- *Affects:* our range of 807 to 2,421. Our own estimate for the kit's output shaft alone is 3,100, so the whole gear cannot be stiffer than that.

**8. A soft gear would make the stop board stop healthy arms.**
- *Value:* the board acts when motor and joint angle differ by 0.065 rad. Lowering 1 rad in 0.4 s puts about 0.18 × 36 + 17.3 = 24 N·m on the gear. At 807 N·m/rad that is 29 mrad, plus half of 30 mrad play: 44 mrad. Our simulation's largest was 42. The limit is reached at 24 / 0.050 = **480 N·m/rad**.
- With the arm of finding 1 the torque is 43 N·m. Then **807 N·m/rad already gives 68 mrad**, and a machine inside our own range is stopped.
- *Source:* `joint/outside/PARTS.md`, table of limits; hand sum.
- *Type:* estimate. *Confidence:* medium: it adds worst play to worst softness.
- *Affects:* the board's limit, chosen on machines drawn from the borrowed stiffness.

**9. Our friction is one actuator's, with a guessed second stage.**
- *Value:* 0.37 N·m plus 8.8 % of the nominal motor torque through the gear, one AK80-9, one 9:1 stage, up to 25 N·m, after a 2 Hz filter. We multiply the fixed part by 1.5 and add 2 % for a second stage.
- *Source:* Nesler and others, [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), sections III-B and III-C; `studies/legratio/parts.py` lines 6 and 10.
- *Type:* measured by others, then our estimate. *Confidence:* high.
- *Evidence against using it:* our own [reality check](../../topics/REALITY.md) found borrowed friction as good as fitted friction on 0 of 36 joint records.
- *Affects:* WATCHMORE's warning, which starts to be false at 2.2 times nominal, and HOLDARM's rule for "load too small to test the brake".

**10. Three rotor inertias are in use for one motor.**
- *Value:* 5.33e-4 kg·m² (ours, 0.30 × mass × radius²), 3.2e-4 (Revision E's landing model) and 1.0e-4 in a community calculator. A factor of 5.3.
- *Source:* `data.py` line 11; `reve/lab/landing.py` line 41; a public spreadsheet, **seen only in a search result**. The [maker's motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) lists none, and also no heat resistance and no torque loss at high current.
- *Type:* estimates. *Confidence:* high that it is unpublished; the 1.0e-4 is unverified.
- *Affects:* LANDCATCH most. There the rotor feels like 5.43e-4 × (12 / 0.14)² = 4.0 kg beside an 8 kg body, or 0.8 kg at the lowest value.

**11. The biggest number in ROBOTSTOP rests on a cut, and the cut on missing evidence.**
- *Value:* 22 of 76 robots fell when the whole leg lost its supply, 2 of 76 when only the bad joint did. The branch is cut because the board cannot tell a falling joint from a pushed one after a reset.
- *Source:* [ROBOTSTOP](../../topics/ROBOTSTOP.md), opening; [STOPBOARD](../../topics/STOPBOARD.md) line 110; reset times in [RESETSTOP](../../topics/RESETSTOP.md).
- *Type:* our simulation. *Confidence:* high that this is the chain.
- *Affects:* if a real reset is shown to end torque, and the board can read that it did, most cuts are not needed. A planned stop, which cuts nothing, felled 1 of 36.

**12. Whether Revision E's monitor is usable depends on a noise figure the page sets low.**
- *Value:* the page used 0.04 A and tried 0.09 A. The maker's own simulator can add about 0.36 A to one x1 reading, from captures it describes but does not publish. This is off by default and switched on in one test. The study's newer notes add 0.145 A for the sister board n1, and say the monitor stops healthy machines at either.
- *Source:* `vendor/moteus/fw/test/simulation_fixture.h` lines 194 to 201; `studies/reveinjoint/CONDITIONS.md`, "Current noise".
- *Type:* vendor claim. *Confidence:* medium: it describes moteus, not Revision E's own stage.
- *Affects:* REVEINJOINT's "caught more" headline, in the direction **against** Revision E.

**13. Pushes, late messages and the floor have no source at all.**
- *Value:* pushes to 20 N·m (50 N at the hand); one order in 100 late by 2 to 8 ms; 20 kN/m under each sole corner.
- *Source:* `joint/cases/work.py` line 3 and `watchmore/fit.py` line 56, both marked "our choice"; `robotstop/hand.py` line 7, marked "a guess".
- *Type:* our choice. *Confidence:* high.
- *Affects:* every false-stop rate. Late orders have already changed a result once: the first jump rule would have stopped 20 of 28 healthy machines. The floor decides whether a fully braked robot stands.

## Which headlines rest on what

| Page | Headline | Rests on | Would it survive? |
|---|---|---|---|
| VIRTUALJOINT | 771 of 992 stopped, 699 within 25 mm | 1, 2, 3, fault list | "Stopped" probably. "Within 25 mm" no: it moves with the arm and brake |
| VIRTUALJOINT | A plain relay does nearly as well as both boards | Fault list, health wire | Yes for the kind of result. Seven machines |
| VIRTUALJOINT | 1 of 28 healthy machines stopped | 3, 5, 6 | Unknown. All three are guesses |
| HOLDARM | A second gear with its own brake drops the hand least | 1, 2, 3 | **Yes**, see below. Its lead shrinks |
| LANDCATCH | A 46 mm block does nearly all the catching | 10, 9, the unbuilt sprung foot | Yes for "no hits": wide ranges were tried. No for the forces |
| REVEINJOINT | With equal help, Revision E's loop is not better | Both drives share 1, 2, 3, 5 | Probably: a shared error hits both. It is a tie on 8 machines |
| REVEINJOINT | Its monitor catches more | 8, winding temperature | **Doubtful** at the maker's noise figure |
| WATCHMORE | Four rules, no false stop | 1, 5, 6, 7 | Unknown until 6 and 7 are recorded |
| ROBOTSTOP | Cut only the bad joint | 4, robot model | Likely. The need for a cut at all is open |
| ROBOTSTOP | Do not brake everything while stepping | 10, robot model | Likely: one-legged standing fails even on our floor |

**We tried to break HOLDARM's choice with the heavier arm, and it held.** Coupling broken from rest, by hand, constant gravity:

| | 0.18 kg·m² | 0.705 kg·m² |
|---|---:|---:|
| Board notices (1.5 rad/s too fast, plus 4.5 ms) | 20 ms | **66 ms** |
| Second gear, 60 N·m, 28 ms | 53 mm (simulated middle 51) | 56 mm |
| Brake on the joint, 41 N·m, 112 ms | 450 mm (simulated middle 406) | 225 mm |

The second gear still wins, by 4 times and not 8. But **the board needs three times longer to notice a slow, heavy fall.** Its speed rule was set on an arm that drops unusually fast.

## Agreements that prove nothing

Each pair looks like a check. Both sides read the same guess, so agreement tests our programs, not the world.

| What agrees | The shared guess | Does the page say so? |
|---|---|---|
| Fast and slow versions of the joint, 52 of 52 outcomes | Motor, gear, friction, load | Yes, VIRTUALJOINT line 248 |
| Small and full model in WATCHMORE, correlation 0.99 | `quick.py` takes its machine from the same `data.heavy()` | **No**, line 117 |
| BENCHDAY's judge finds hidden faults | Pass marks are centred on the same 1614, friction and rotor guess that the hidden machines are drawn from | Partly |
| REVEINJOINT and VIRTUALJOINT give like distances | The same joint, on purpose | Yes. Right for a contest, useless as a second opinion |
| ROBOTSTOP's stop times fit the joint | Copied from it | Yes, line 261 |
| LANDCATCH sees Revision E's cliff between 10 and 30 ms | Leg weight, lever, travel, floor and foot taken from Revision E's own model | Partly, line 305. The rotor and the program do differ |
| HOLDARM's second gear behaves like the first | The same REV guess, used twice; the brake factor is also applied to other makers' brakes | Partly |
| Locked prediction replayed, every digit the same | Everything | Yes, in effect |

**Checks that are worth something:** the energy accounts, the hand sums and the maker's executed code. They test arithmetic and program logic. Only somebody else's hardware recording tests the guesses, and [REALITY](../../topics/REALITY.md) is our one attempt. It had no planetary gear.

## What it changes in our design

1. **Choose a real arm now.** Write down link masses, hand load and distances. Give each study both numbers from that one drawing. Run the light case and the 0.7 kg·m² case side by side.
2. **Do not hang 4.4 kg at 0.4 m on the bench and compare with the locked prediction.** That is a different joint. Either build a compact 17 kg weight, or lock a second prediction for the real arm before ordering.
3. **Order the brake first.** It is the only part in all six headlines, and it can be tested without arm or drive.
4. **Leave the 0.065 rad and 1.5 rad/s limits open** until the gear and arm are known. Store them as settings of each joint.
5. **Widen BENCHDAY's stiffness mark or call it "not as assumed".** A good gear at 3,000 or 600 N·m/rad would be reported as wrong.
6. **Try to earn the right not to cut.** A checked "torque is really off" reading may be worth more than 24 switches.
7. **Keep the bought drive.** Nothing here favours a custom one. The shared guesses are in the mechanics, and both drives get the same mechanics.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| `joint/outside/PARTS.md` 26, `data.py` 14 | Stiffness is an estimate, 1614 N·m/rad | Calculated for a cable leg, ratio 5:1 (finding 6) |
| `joint/outside/brake.py` 5, `holdarm/parts.py` 16 | Brake times "all +-20%", "the maker's +-20 %" | Mean values, cold, nominal gap; no tolerance found (finding 4) |
| `data.py` 15 | Job: 17.28 N·m, 0.18 kg·m², hand at 0.4 m | Possible only for 17 kg close to the joint (finding 1) |
| [ROBOTPACK](../../topics/ROBOTPACK.md) 167 | 0.18 was assumed at a leg joint; 1.2 to 1.5 estimated at the hip | The joint pages still use 0.18. The correction never reached them |
| [REVEINJOINT](../../topics/REVEINJOINT.md) 188 | 0.09 A is about the most the maker's plots show for sister boards | The study's own newer CONDITIONS.md: 0.145 A for n1, 0.36 A for x1 |
| [BENCHDAY](../../topics/BENCHDAY.md) 66 | 700 to 2,700 N·m/rad passes | `marks.json` now says 650 to 2,900. Either way it is centred on the cable leg |
| [WATCHMORE](../../topics/WATCHMORE.md) 117 | The small model came as close to the limits as the full one | True, and expected: same machines, same friction law |

HOLDARM's result tables were empty when we read the page (16:21 version), so its figures here come from `results/compare.json`. REVEINJOINT was being scored again. Its counts may have changed.

## What remains unknown

- **The real REV gear:** no friction, play, stiffness or efficiency found on the maker's page.
- **How brake time changes** with heat, wear and gap. Two searches found the mechanisms and no milliseconds.
- **The M8325s rotor.** One search and the maker's page and forum gave no measured value.
- **How often each fault happens.**
- **How the guesses combine.** Our table changes one at a time. Hot brake and heavy arm together would be worse than either.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**No card needs a person near a powered joint.** Follow the safety rules in [MEASURE](../../MEASURE.md) and [BENCHDAY](../../topics/BENCHDAY.md).

**Card 1. The same faults with a real arm**
- *Question:* which headlines change at 0.47 and 0.705 kg·m²?
- *Why:* largest single effect found, no hardware needed.
- *Method:* change the load's inertia only, keep 17.28 N·m. Replay the top-speed faults, the healthy list and HOLDARM's comparison on fresh machines.
- *Expected by hand:* frozen program 98 → 123 and 145 mm; "hard work" at the current limit; falls noticed after about 66 ms.
- *Would change our minds:* less than 10 mm difference.
- *Load:* heavy. *Priority:* 1.

**Card 2. The brake alone**
- *Question:* grip time and torque of one real size 80, with our clamp circuit?
- *Method:* brake on a fixture, coil current and torque recorded together. 30 closings each: cold, at 60, 80 and 100 °C, and after run-in. Repeat with a plain diode.
- *Expected:* 24 to 32 ms to 3.6 N·m; 90 to 108 ms with the diode; 4 to 7 N·m cold.
- *Would change our minds:* any closing over 35 ms, or under 2.8 N·m. That is the maker's hot figure, 4 × 0.7.
- *Load:* hardware. *Priority:* 2.

**Card 3. Gear stiffness, play and friction in one sitting**
- *Question:* what are the REV 15:1 kit's real values?
- *Method:* input shaft clamped, known weights on a lever, both directions, angle read after the gear. Then slow turning under load for friction, cold and after warming.
- *Expected:* at 17.3 N·m: 10.7 mrad of twist at 1614 N·m/rad, 71 mrad at 243. Friction 2.7 N·m.
- *Would change our minds:* under 480 N·m/rad, play over 30 mrad, or friction over 5.8 N·m (2.2 times nominal).
- *Load:* hardware, no motor power for the first half. *Priority:* 3.

**Card 4. Does reset really end torque?**
- *Question:* phase current gone how long after the reset line falls, and can the stop board see it?
- *Method:* MEASURE's freeze test, clamped motor, low current. Add the reading the stop board would use.
- *Expected:* 15 µs typical, 61 µs worst by calculation, plus the current's decay.
- *Would change our minds:* one pull in 20 where current remains after 1 ms.
- *Load:* hardware. *Priority:* 4.

**Card 5. Order timing without a motor**
- *Question:* how often is an order more than 2, 8 and 20 ms late?
- *Method:* the robot computer sends 500 orders a second for 8 hours under full load. A second adapter stamps the arrivals.
- *Expected:* 14.4 million orders. Our guess predicts 144,000 late ones.
- *Would change our minds:* any gap over 20 ms, or a late share above 1 %.
- *Load:* computer and two bus adapters. *Priority:* 5, and cheap enough to do first.

**Card 6. How people push**
- *Question:* force and rise time when people lean on, bump and lift an arm?
- *Method:* a force gauge on a bar bolted to a bench. **No robot.** Several people, natural pushes, 1000 readings a second.
- *Expected:* our list assumes at most 50 N, rising over 0.15 s.
- *Would change our minds:* ordinary pushes above 50 N. In simulation 50 N already moves the arm by up to its 0.10 rad limit.
- *Load:* light hardware. *Priority:* 6.

**Card 7. Ask the makers**
- *Question:* rotor inertia (ODrive), the TR76-46 force curve (ACE), a tolerance for switching times (mayr), friction and stiffness (REV)?
- *Why:* free. ACE offers its curves on request (LANDCATCH). The owner sends any message, not us.
- *Would change our minds:* a rotor outside 4.4 to 7.6e-4 kg·m², or a block outside half to 1.25 times our curve.
- *Load:* light. *Priority:* 1, beside card 1.

## Sources

**Opened on the web, 2026-12-23**
- [arXiv 1806.10632](https://arxiv.org/abs/1806.10632), Capler-Leg: stiffness and ratio passages of the text.
- [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), BiPathCPG: abstract and the stiffness and play measurements.
- [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings): whole page, through a summarising reader, and our saved copy.
- [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) and a [forum thread on this motor](https://discourse.odriverobotics.com/t/m8325s-specifications/11435): through a summarising reader.

**Opened from saved copies**
- mayr B.8981.EN (15/11/2022): text of pp. 15 and 18, and a search of the rest. mayr catalogue P.898000: switching-time table.
- [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), AK80-9: section III.
- [arXiv 2510.07197](https://arxiv.org/abs/2510.07197), COMPAct: the stiffness passages only.
- moteus `simulation_fixture.h`: the noise comment.

**Project files read**
- Whole: the six topic pages, `joint/SPEC.md`, PARTS.md, `data.py`, `brake.py`, `sensors.py`, `legratio/parts.py`.
- In part: `circuits.py`, `landcatch/model.py`, `holdarm/parts.py`, `holdarm/compare.py`, `robotstop`, `watchmore/quick.py`, `watchmore/fit.py`, CONDITIONS.md, BENCHDAY, MEASURE, REALITY, STOPBOARD, RESETSTOP, ROBOTPACK, Revision C's ACTUATOR and MOTION.

**Not opened**
- The community spreadsheet with 1.0e-4 kg·m²: the download was refused.
- mayr's note on static brake tests, which the sheet refers to: not looked for.
- One search for identified arm inertias found papers on two industrial arms. We did not open them, so finding 1 rests on mechanics alone.
