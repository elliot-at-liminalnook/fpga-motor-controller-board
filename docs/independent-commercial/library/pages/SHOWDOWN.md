# Corrections: SHOWDOWN, SHAKE, FINGERS, SMOOTHFINGER, FORCESENSOR, TORQUECELL

2026-12-23. Written by reading only. Nothing was run or measured. All project numbers here are simulation or estimates.

## Answer first

- **The main advice stands: buy the open drive, and put a force sensor in the fingertip.** Nothing in the library reverses it.
- **One published result must be withdrawn.** SHOWDOWN says that damping inside the drive did not help Revision E. Revision E's code refused that command, and each refusal was scored as a failed trial.
- **One circuit value is outside its data sheet.** FORCESENSOR feeds the FSS005 button about 2.8 V. The sheet's supply range starts at 3.3 V.
- **SHOWDOWN's results with a 1 ms loop are weaker than those at 0.25 ms.** At 1 ms, many Revision E runs borrowed damping from the simulator. The main limit, at 0.25 ms, hardly depends on that.
- **SHAKE needs a rerun before its close results are quoted.** That covers the free-time lead, two rows of the push table, the finger limits and the reasons why other plans win. The answer with paid time has a wide margin.

## How to read the tables

- **WRONG NOW:** the sentence contradicts its source. **NEEDS RERUN:** only a new run can give the number. **WEAKER / STRONGER:** the evidence supports less, or more, than the sentence says. **STALE LINK:** the link goes to the wrong place.
- **Slow noise** is current-reading error that wanders. **Fast noise** is a new error at each reading. Both are mA RMS (a kind of average size) per motor phase.
- "Source" is what I opened myself. "Library" is the finding that led there. Code paths start at `independent/commercial/studies/`.
- Where a replacement gives no new number, that is deliberate. Do not fill it in by hand.

## SHOWDOWN.md

| Line | Sentence now (short) | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 216 | "moving it into the drive did not help Revision E" | It was never tested. The simulator asks for a command that Revision E's code does not accept. The refusals became failed trials. Example: tendon hold passed 45 of 45 "in helper" and 0 of 45 "in drive" | Library: [code review](../code-studies/showdown-REVIEW.md). Source: `showdown/loop.cpp:105` sends `BM_IMPEDANCE`; the adapter accepts only stop, current and torque; `showdown/show.py:97` stops only on errors -10, -11 and -14; `extra.json` | "We have not tested damping inside Revision E's drive. Its code refused that command, and we wrongly scored each refusal as a failed trial." | WRONG NOW |
| 210–213 | Columns "Revision E, in drive" and "both in drive" (+8.0, +7.9) | Same fault. 45 lost of 945 trials is 4.8 points and 7 of 405 is 1.7 points. That is the whole gap between the two Revision E columns. "In helper" is also a wrong label: the simulator worked out the damping at every drive period, with no helper delay | Same | Delete both columns. Rename "in helper" to "damping worked out by the simulator every drive period". Add: "The first-run column mixes two ways of damping, so do not read it as a drive difference." | WRONG NOW |
| 207 | "moteus's small lead is real in this simulation." | This test used settings chosen on moteus. But the lead does not rest on it alone. At 10 / 10 mA each drive had its own search, and moteus led by 3.1 to 4.4 points in all four rows. The cause is open: Revision E's readings are 33 µs too old in the cheap simulator, which hurts it | Library: same review, points 3 and 4. Source: `showdown/extra.py:30-31` (settings taken from moteus); page lines 191, 194, 197 and 200 | "moteus led by 3 to 4 points at 10 mA, also when each drive had its own settings. Part of that may come from our simulator, which gives Revision E readings that are 33 µs too old. The size needs a rerun." | NEEDS RERUN |
| 3 | "Our estimate for a moteus c1 starts at 14 mA per reading, and nobody knows how much of that is slow." | 14 to 48 mA covers all frequencies. It sits beside a limit for slow noise only. Noise that is even over all frequencies leaves √(300 ÷ 15,000) = 14% of its size below 300 Hz, or 2 to 7 mA. Flicker (noise that grows at low frequency) adds the rest of the 3 to 10 mA | Library: [blind comparison](../blind/c1-noise-COMPARE.md), line 65. Arithmetic redone | "Our estimate for a c1 at gain 40 is 14 to 48 mA per reading. Below 300 Hz that is about 3 to 10 mA, with a full range of 1 to 13 mA. Nobody has measured it." | WEAKER |
| 109 | "Unknown, and it may well be over the limit." | Below 300 Hz the limit is about 5 to 7 mA. The blind middle estimate, 3 mA, passes. Our own middle, 3.7 to 9.9 mA, passes or fails with the amount of flicker | Same page, lines 3, 47 and 68 | "Unknown. It could go either way: our estimate below 300 Hz, 3 to 10 mA, crosses the limit of about 5 to 7 mA." | WEAKER |
| 115 | "How much of it is slow, nobody knows." | True as a measurement, but we now have an estimate | Same | "We estimate 3 to 10 mA below 300 Hz. Nobody has measured it." | STRONGER |
| 3, 13 | "the tie ends at 6 to 8 mA"; "the noise limit above" | Slow and fast noise were never run together. A real drive has both | Library: [code study](../code-studies/showdown.md) and its review. Source: `showdown/extra.py`, where each noise setting is fast or slow | Add: "These limits are for slow noise alone. Fast and slow noise were never combined, so the real limit is probably lower." | NEEDS RERUN |
| 21 | "error … that wanders, here mostly below 100 Hz" | The noise is made by a one-pole filter at 100 Hz, which puts half of its power above 100 Hz. So 6 to 8 mA in total is 4.2 to 5.7 mA below 100 Hz and 5.3 to 7.1 mA below 300 Hz | Source: `showdown/loop.cpp:84`. By hand: × 0.71 and × 0.89 | "**Slow noise**: error in the current reading that wanders. We make it with a simple filter at 100 Hz, so half of its power lies below 100 Hz." | WEAKER |
| 25 | "a drive that delivers exactly the current asked for" | The modelled source has a torque error, a lag and one period of delay | Source: `showdown/loop.cpp`, the branch without a drive (`kterr`, `ibw`, `iq = ib`) | "**Perfect source**: a modelled drive with no current noise. It still has a small torque error, a short lag and one control period of delay." | WRONG NOW |
| 58 | "about five times more fast noise than slow noise" | 43 ÷ 8 = 5.4 on five objects. On the bare wall it is 40–47 ÷ 6 = 6.7 to 7.8 | The page's own table | "…about five to eight times more fast noise than slow noise." | WEAKER |
| 192, 193, 195, 196, 198, 199, 201, 202 | "21 / 23" under equal milliamps | These eight rows are not equal. Revision E had 1.8 mA more (4.7 × 4.88 = 22.9 against 2.1 × 10.07 = 21.1). That flatters moteus. In line 202 Revision E won in spite of it | Arithmetic redone; library: code study and its review, point 6 | Add below the table: "In the 21 / 23 rows Revision E had 8% more noise, so they are not an exact equal-noise test. They lean slightly towards moteus." | WEAKER |
| 14, 17, 54, 55, 58 | The results at 1 ms, and "Revision E rows execute this project's code" | One of the two force laws needs damping. For Revision E the simulator supplied it at every drive period, which its own code cannot do. At 3 mA of slow noise that law is used in 11 of Revision E's 30 settings at 1 ms, but in 2 of 30 at 0.25 ms | Source: `loop.cpp:99,105`; settings counted in `settings.json`. Library: code study review, point 2 and new bug A | Add to 17: "Where a force law needs damping, the simulator supplied Revision E's." Add to 58: "The 1 ms limits need a rerun, because Revision E may do worse there with damping it can really run." | NEEDS RERUN |
| 397 | "A refused set-up now stops the run, and a test plants one." | True for a refused set-up. A refused command still counts as a failed trial, and that spoiled lines 210 to 216 | Source: `loop.cpp:105` returns -12; `show.py:97` does not stop on it | Add: "A refused command did not stop the run, and it spoiled the test of damping inside Revision E's drive." | WEAKER |
| 337 | "Limits come from `PROTOCOL.md`" | Two of its rules are not scored: Squeeze must end by opening completely, and driven travel over 8 mm must be rejected | Source: `docs/rev-c/force/affordable/PROTOCOL.md` at `b4a9646`, lines 19 and 27; `show.py`, `score` and `SQ` | Add: "We did not score two of its rules: opening completely after Squeeze, and the 8 mm limit on driven travel." | WEAKER |
| 205, 7 | "Revision E averages 75 readings per update, and there that helped." | Not shown to be the cause. Seven of the nine settings behind that row use the force law whose damping the simulator supplied at every drive period | Source: `loop.cpp`, lines with `sm.put` and `a.native`; `settings.json` | "The exception is fast noise with a 1 ms loop on the bare wall. We do not know the cause. The simulator worked out Revision E's damping more often than a real helper could." | NEEDS RERUN |
| 5, 388 | "Late commands did not break the tie" | The -2 points is right. But most bare-wall cells sit at 0 or 100%, where a shrinking margin cannot show | Library: [test review](../tests/showdown-REVIEW.md). Source: the page's table, 95% and 100% cells | Add: "Most bare-wall jobs passed every time, so this test cannot show how much margin was lost." | WEAKER |
| 168 | "full image, 25 kHz" | The delays are from 25 kHz, but the control ran at 30 kHz | Source: `showdown/extra.py`: only the 20 kHz rows set the rate | Add: "The 25 kHz row uses 25 kHz delays with 30 kHz control." | WEAKER |
| 256, 260 | "2 mN pad … 0.25 ms" | At 0.25 ms the program uses 2 ÷ √0.25 = 4 mN per reading | Source: `showdown/show.py:77` | "…pad with 2 mN per 1 ms (4 mN per reading), gain 40, 0.25 ms…" | WRONG NOW |
| 362 | "The cheap one mostly overstates noise" | It compares an instant current with an average over one period. Slow noise was never checked against the full bench | Library: code study. Source: `showdown/bridge.py` uses only fast noise | "Force agrees within 4% for fast noise. The two programs measure current differently. Slow noise was not compared." | WEAKER |

## SHAKE.md

| Line | Sentence now (short) | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 365–371 | Last two columns, "Plus everything measurable" | All yes/no inputs are pushed with the same random numbers, so they fail together. At full push the reset line and its fix both fail in 40% of draws. Separate numbers give 0.4 × 0.4 = 16%. The 0% row is not pushed. At 75 and 100% custom wins 94 to 100% even in the middle columns, so only the 25 and 50% rows are in real doubt | Library: [code review](../code-studies/shake-REVIEW.md), bug 1. Source: `shake/study.py:68`: `default_rng(9)` and `(10)` for each coin | Add: "In the last two columns, the 25% and 50% rows are withdrawn until a rerun. Our program made the yes/no inputs fail together." | NEEDS RERUN |
| 376 | "also at 50%, and more firmly" | "More firmly" rests on the 50% row. The takeover at 50% already shows in the middle columns, which do not have this fault (custom 45%, copy 26%) | Same | "**Add the measurable inputs:** full custom probably still takes over at 50%. How firmly is not known until the rerun." | NEEDS RERUN |
| 5 | "the bought drive leads by little … $89,200 … $90,900" | The model adds 28 mm of travel whenever the reset line fails, even if the paid fix works. The 28 mm (92 − 64) came from a different fault. This overcharges the bought drive by about $2,050. A second error favours it by about $870. With both corrected, the lead over copies is near $2,900 by hand. Two more errors (finger points, and a watcher left off for free) have no hand figure, and the second favours the bought drive | Library: same review, bugs 2, 4 and 5 and new bug A. Source: `shake/model.py:105,139,153-158` | Add: "Four known errors affect this lead. By hand, the two we could size make it about $2,900 over changed copies instead of $1,700. The $900 over a mixed plan moves too. A rerun is needed." | NEEDS RERUN |
| 200 | "83 to 85% of draws, the arm in 17 to 22%" | Same 28 mm error. It touches only the bought drive and the revised finger board, now 85% (leg) and 22% (arm). By hand they fall by 1.4 and 2.2 points, to about the changed copy's 83 and 20% | Same. Source: `results.json`, `beyond_allowance`. 0.164 × 0.087 and 0.164 × 0.137 | Add: "The bought drive's shares are about 1 point (leg) and 2 points (arm) too high, because of a 28 mm penalty charged even when the reset fix works." | NEEDS RERUN |
| 346, 434 | "$1,962", and the reset line as "the unknown most worth settling" | The value of this test includes the same wrong 28 mm | Same | Add: "This value includes the 28 mm error, so its rank needs a rerun. The test is still needed for safety." | NEEDS RERUN |
| 192, 419–423 | "Finger points lost, of 100: 19"; limits 11.5, 7, 8, 4.5 and 23.5 mA | The function returns a share of the perfect source's own score, 81.7. It is used as points out of 100. The loss of 19 is about 19 × 0.817 = 15.5 points | Source: `shake/model.py:82-86` | "Finger loss, % of a perfect source's score: 19 (7 to 50)." For the limits: "These are somewhat too strict, and need a rerun." | NEEDS RERUN |
| 36, 37, 57 | "Changed copy: … everywhere"; "Full custom: Revision E"; shares 6% and 21% | The shares count a mixed plan under its most custom part. Of 64 plans, 37 count as custom, 19 as changed copy, 7 as finger board and 1 as bought | Source: `shake/model.py:235`, `heaviest`. Count redone: 64 − 27, 27 − 8, 8 − 1 | "In the shares, a plan counts as full custom if at least one joint group uses Revision E, and as a changed copy if at least one uses that and none uses Revision E. The dollar figures are for one route on every joint." | WRONG NOW |
| 5 | "Revision E 21%" | Same | Same | "Plans with Revision E on at least one joint group win 21%." | WRONG NOW |
| 358 | "These changed no choice …: the current check, motor heat, … time to notice" | Moving those three changes no cost by a cent, so it tests nothing. The reasons differ. Motor heat has no cost attached. The other two do, but the weak wrong output always goes further, and only the worst fault counts. In the "only strong wrong outputs" rows the check does matter | Library: code study review, bugs 3 and 7. Source: `shake/model.py:101,126,184`; stored costs at both ends in `results.json`, `fragile`; page lines 52 to 66 | "This test says nothing about three inputs. Motor heat has no cost in the model. The current check and the time to notice are hidden, because a weak wrong output always goes further. Rotor inertia, gear friction, brake time and moteus shortages changed no choice." | WRONG NOW |
| 219, 232 | "each of the 55 inputs"; "92 of 110 moves" | Three of the inputs, so six of the moves, test nothing | Same | Add: "Six of these moves could not change anything." | WEAKER |
| 11, 209 | "If only Revision E's works … wins 53% of draws." | The moteus rule was scored with extra room for a hot motor. Revision E's monitor was not. With that room, Revision E's hand goes 134.3 mm too far, no better than 133.9 mm without the monitor | Library: [WEAKOUT test review](../tests/weakout-REVIEW.md). Source: `weakout/credit.py`; `weakout/results/leg_20ms.json` | "The 53% used monitor limits with no room for a hot motor. With that room the monitor did not help in our leg test, so this case needs a rerun." | NEEDS RERUN |
| 9 | "With the 15:1 gears … about 77 mm on both" | Needs a 20 ms brake. Our stop boards take 24 to 32 ms. A separate study with 32 ms reached 124 and 125 mm | Library: [USEIT](../../topics/USEIT.md), line 174. Source: `weakout/results/faults.json`, 15:1, -30% rows: 123.5 and 124.6 mm | "With 15:1 gears and a 20 ms brake the same fault moved the hand about 77 mm on both. With a 32 ms brake, the slow end for our stop boards, another set of machines reached about 124 mm." | WEAKER |
| 7 | "128 mm … on moteus and 134 mm on Revision E" | One machine sets both figures. Without it the order reverses: 123 and 120 mm | Library: [test review](../tests/showdown-REVIEW.md), lines 53 to 57 | Add: "One machine sets both numbers, so they do not rank the drives." | WEAKER |
| 428 | "√( slow² + (fast ÷ 9.7)² )" | It counts even noise twice, which reads 1.7 times too high. 9.7 is also disputed: SHOWDOWN implies about 5 | Source: [First joint](../../topics/FIRSTJOINT.md), lines 43, 96 and 97 | "Use the program in First joint, not this formula alone. It counts even noise once, and tries both 9.7 and 5. If they disagree, the answer is 'unclear'." | WRONG NOW |
| 430 | "The maker's drawing of some boards calls it ground. If it is ground, the reset lead does nothing." | The board files say reset. I read pin 2 as `NRST` in the c1 r1.2 file. The library finds the same in every board file it read | Library: [field revisions](../field/revisions.md). Source: `vendor/moteus/hw/c1/r1.2/moteus_c1.kicad_pcb:1087` | "The maker's board files connect pin 2 to reset, so the drawing that says ground is very likely wrong. Still check it with the meter, unpowered." | STRONGER |
| 228, 346 | "Reset line works"; "Reset line and its fix" | The input means the reset line **or its backup** | Source: `shake/params.csv`, row `reset_ok` | "Reset line or its backup works"; "Reset line, its backup and its fix" | WRONG NOW |
| 300, 302 | "Still kind to …" lists | Two assumptions are missing. Own boards' stop input always works in the model, while a bought drive's can fail. The watcher may also be left off at no cost | Library: code study. Source: `shake/model.py` | Add to 300: "Its stop input always works in the model." Add to 302: "The model may leave the watcher off at no charge." | WEAKER |
| 469 | "A second, separate program works out whole draws" | It shares the errors above, so it shows only that the arithmetic matches | Library: same review | "A second program repeats the arithmetic. It uses the same rules, so it cannot show that the rules are right." | WEAKER |

## FINGERS.md

| Line | Sentence now (short) | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 3, 39 | "passed 96% of our finger trials" | The simulated sensor has ±2 mN zero error and ±0.5% gain error, with no creep and no loading/unloading gap. The FSS005 sheet gives ±0.2% of 5 N = 10 mN repeatability, typical, at 10 V. The model also reads sideways force, which one button cannot do | Library: [sensing](../sensing/SECOND.md). Source: `fingers/model.py`; `fingers/finger.c:99`; FSS sheet, Table 1 | Add: "The simulated sensor is better than the button's data sheet, and it reads sideways force. Expect lower scores in light touch and slip." | WEAKER |
| 134 | "from 0.46 N to 0.06–0.25 N" | Pressing the same round plate, it was 0.46 N without feedback and 0.12 or 0.06 N with it. The 0.13–0.25 N cases had no run without feedback. Each is a mean over three axes | Library: [audit](../audit/sensing.md), C4 (paper's Table III; I did not reopen the paper) | "An Allegro hand cut its mean error per axis from 0.46 N to 0.06–0.12 N, pressing the same round plate, at 100 updates a second." | WEAKER |
| 69 | "1.8 to 4.7 codes across its three channels. For the x1 the maker only states 0.36 A" | Two channels sit near 2 codes. Only one channel, near zero current, reaches 4.2 to 4.7. The 0.36 A is worked out: 0.62 A ÷ √3 | Source: [QUIETFW](../../topics/QUIETFW.md); `vendor/moteus/fw/test/simulation_fixture.h:195-201` | "The maker's plot of one n1 shows about 2 codes on two channels, and 4.2 to 4.7 on the third near zero current. For the x1, the maker's test code implies about 0.36 A per phase, if the phases are independent." | WEAKER |
| 97 | "GL30, 8:1 cable: ±0.08 N" | This is our model. A published 8:1 finger, with another motor and gear, read about 0.06 N·m of sticking at low speed. Ours is 0.08 × 0.035 = 0.003 N·m at the joint. If both are joint torques, that is about 20 times more. The library is not sure that they are | Library: [fingers](../sensing/fingers.md), finding 3 (I did not reopen the paper) | Add: "Our estimate, about 0.003 N·m at the joint. One published 8:1 finger of another design read about 0.06 N·m. Measure ours." | WEAKER |
| 140 | "Set a low speed limit and a low torque limit" | The button may be damaged above 15 N. The project's 0.70 N·m peak job at 35 mm gives 20 N. A torque limit covers a slow push only; an impact also depends on speed | Source: FSS sheet, Table 1, note 10; `FINGERS.md:9,26`; 0.70 ÷ 0.035 = 20 N; 15 × 0.035 = 0.525 N·m. Library: [third reader](../sensing/SECOND-3.md), line 69 | "Keep joint torque well below 0.525 N·m, which presses the tip with 15 N, the button's overload limit. The project's 0.70 N·m peak job would press with 20 N, so it does not suit this button. The speed limit must cover impacts, and we have not tested one." | STRONGER |
| 142 | "Measure c1 current noise first." | All three library reviewers want the padded button tested on a bench. Two of the three put it before the c1 noise test. Its procedure is not yet approved for use | Library: [sensing](../sensing/SECOND.md), finding 1; [fingertip procedure](../procedures/fingertip.md), line 3 | "First test one padded FSS005 button with small weights and no motor, once that procedure is approved. Then measure c1 current noise." | WEAKER |

## SMOOTHFINGER.md

| Line | Sentence now (short) | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 98 | "the maker's plots of its larger n1 show 1.8 to 4.7" | Same as FINGERS:69 | Same | "…show about 2 codes on two channels, and 4.2 to 4.7 on the third near zero current." | WEAKER |
| 105 | "Staff said its noise is 10 to 100 times below the S1's" | The writer is only apparently staff | Library: [noise](../sensing/noise.md), lines 83 and 84, and its [review](../sensing/REVIEW.md) (I did not reopen the forum) | "A forum writer who appears to be ODrive staff said its noise is 10 to 100 times below the S1's, with no data." | WEAKER |

## FORCESENSOR.md

| Line | Sentence now (short) | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 33 | "910 Ω for the FSS005" | 3.3 V × 5,000 ÷ 5,910 = 2.79 V at the button. The sheet's supply range starts at 3.3 V, and its figures are given at 10 V. For the top end it contradicts itself: 12.5 V in Table 1, 6 V in Figure 1. The planned 5 V is inside both | Library: [audit](../audit/sensing.md), "One condition". Source: FSS sheet, Table 1; `forcesensor/model.py:27` | "200 Ω for the TAL221. Do not use this fix for the FSS005: it leaves 2.8 V, below the 3.3 V where its sheet starts. Use a converter that accepts a 5 V bridge, as in the fingertip test plan." | WRONG NOW |
| 127 | "so we use 2.8 V" | Same | Same | "…so we used 2.8 V. That fits the converter but is below the FSS005's 3.3 V minimum. The FSS005 circuit must change." | WRONG NOW |
| 24 | "Honeywell FSS005 button … 5 N" | The damage limit is missing | Source: FSS sheet, Table 1, note 10 | "Honeywell FSS005 button, 9.1 × 5.6 × 3.2 mm, 5 N range, 15 N overload limit, pressing force only" | STRONGER |
| 84 | "Hysteresis or repeatability … 1.0 gf" | The sheet gives repeatability, from one direction. It gives no hysteresis (the gap between loading and unloading). Sister buttons, scaled, suggest 5 to 30 mN | Source: FSS sheet, Table 1, note 9. Library: [fingertip procedure](../procedures/fingertip.md), line 7 | For the FSS005: "1.0 gf, repeatability only, typical. Hysteresis is not published." | WEAKER |
| 81–85 | FSS005 column | The sheet's values are typical, at 10 V. They are not limits, and do not cover 2.8 V | Same sheet | Add: "FSS005 figures are typical values at 10 V, not limits." | WEAKER |
| 90 | "One published pad reached 0.145 gf" | That is a calculated figure for a still sensor. The same paper gives up to 20 mN (2 gf) from the Earth's field when it turns | Library: [audit](../audit/sensing.md), row 57 | "One published pad has a calculated 0.145 gf when still, with up to 3.4% hysteresis. Turning it over can add up to 2 gf from the Earth's magnetic field." | WEAKER |

## TORQUECELL.md

| Line | Sentence now (short) | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 119 | "It takes 50 ms to settle" | Only at 80 readings a second. At 10 a second it is 400 ms | Source: `forcesensor/model.py:32-33`, citing the maker's sheet, p. 3. Library: [bench methods](../bench/methods.md), line 194 | "It takes 50 ms to settle at 80 readings a second, and 400 ms at 10." | WRONG NOW |
| 62 | "put 84 N·m on gear and flange" | The same source gives 105 N·m by hand with the strongest brake | Source: `joint/outside/PARTS.md:20`. Library: [reality review](../reality/SECOND-2.md), line 57, 102 N·m by its own sum | "…put 84 N·m on gear and flange in simulation, and 105 N·m by hand with the strongest brake." | WEAKER |
| 22 | "Probably no sensor … 0.006–0.008 N·m" | The page contradicts itself. Line 106 calls that drag "probably low", expects an error near 0.033 N·m, and then wants a load cell at the finger end. At 35 mm, 0.033 N·m is 0.9 N and 0.006–0.008 is 0.17–0.23 N. FINGERS' Fragile job allows 0.01 N | Source: `TORQUECELL.md:106`; `FINGERS.md:134`. Arithmetic | "Measure cable drag first. With our low guess of drag the error is 0.006–0.008 N·m and no joint sensor is needed for grip strength. With the drag of one real tendon finger it is nearer 0.03 N·m, and a load cell at the finger end is needed. Light touch needs a fingertip sensor in both cases." | WRONG NOW |

## Checked claims that still stand

**SHOWDOWN**
- The tie range of 1 to 7 mA matches the page's table (6–8 against 3, 11–13 against 10, 26–27 against 23).
- Slow noise harms fine force more than fast noise does.
- Late commands cost at most 2 points after a new search.
- One code is 10.07 mA on moteus at gain 40, and 4.88 mA on Revision E.
- Force agrees within 4% between the two simulators, for fast noise.
- 14 to 48 mA per reading at gain 40 matches QUIETFW.

**SHAKE**
- With paid time, the bought drive's lead is about $59,000 (204 − 145). The errors found are thousands of dollars.
- "The bought drive still leads" if both fixes work, or neither. The stored "neither" case is 58%.
- None of 200 fresh healthy heavy joints was stopped by the current check at 2 times, at 15 kHz. This does not cover field weakening, a jumping supply or 20 kHz. Near top speed it stopped 188 of 200 small arm motors, as the page says.
- The warning at line 7, that winning does not mean safe.

**FINGERS**
- The fingertip sensor matters more than the drive. Without one, no option passed more than 16%.
- $194 for the sensor parts: 2 × 82.07 + 3.35 + 17.81 + 8 = $193.30. It leaves out the $26 helper board.
- The two-servo gripper's 0.45 N floor.

**SMOOTHFINGER**
- 66.9 dB gives 0.65 code for the converter alone. A blind check got the same.
- 0.1 N·m at 35 mm is 291 gf.
- ±3.5 A at gain 20 with 20 mΩ: 1.4 V ÷ (20 × 0.02 Ω) = 3.5 A.

**FORCESENSOR**
- The converter's 1.5 V input limit, and 200 Ω for the TAL221.
- $111–130 per fingertip, for pressing force only.
- The lost-contact check, and the note that low-frequency noise is unpublished (line 144).

**TORQUECELL**
- 0.032 against 0.164 N·m RMS on a geared motor.
- 3.5–4.6% hysteresis for home-made gauges.
- The 120% and 150% overload figures match the sheet held for the small TAL220F.

**Links:** every relative file link in the six pages opens a file that exists. No stale link was found. Web links were not opened.

## Reruns needed

| Question | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| Do slow and fast noise add? | SHOWDOWN's 0.25 ms rows with both kinds at once | Slow limit below 6 to 8 mA | No change with 47 mA fast added | Heavy, 1 |
| Does moteus's small lead survive, and do the 1 ms limits? | Settings searched for each drive, readings of the right age, damping that Revision E can really run, any refused command stops the run | A lead below the present 3 to 4 points at 0.25 ms. Revision E somewhat worse at 1 ms | More than 5 points either way | Heavy, 2 |
| What is SHAKE's free-time lead? | Remove the 28 mm when the fix works, count runaways when both stops fail, scale finger points by 0.817, separate random numbers for each coin | About $2,900 over changed copies | Another plan cheapest on average | Light, 1 |
| Does Revision E's monitor still win 53%? | `weakout/credit.py` with the hot-motor limits | Falls towards 21% | Stays above 40% | Light, 2 |

## What I did not check

- I did not reopen the web papers or forum posts. Those rows say so.
- TORQUECELL:48, the 371–626 N landing forces, was compared with its source page only.
- I found no library file that reviews SMOOTHFINGER or TORQUECELL directly, so those two had the lightest check.

## Changed by the second reader

2026-12-23. I opened the code, stored results, data sheet and library pages behind the WRONG NOW and WEAKER rows. The papers and forum posts were not reopened, and nothing was run.

**Replacements that went too far, now softened**
- SHOWDOWN 207: the first version said the lead rested on settings chosen for moteus. moteus also led in four rows where each drive had its own search.
- SHAKE 365–371 and 376: only the 25 and 50% rows of the last two columns are in doubt. Full custom probably still takes over at 50%.
- SHAKE 358: the current check does have a cost in the model. A worse fault hides it.
- FINGERS 97: "20 times more friction" assumes that both figures are joint torques. The library is not sure.

**Replacements that were incomplete**
- SHOWDOWN 3, 109 and 115 now give one estimate, 3 to 10 mA below 300 Hz. The "14%" alone left out flicker.
- SHOWDOWN 192–202: all eight 21 / 23 rows are unequal, not four, by 8%, not 9%. The error leans towards moteus.
- SHAKE 5 and 200 now say which errors have a hand figure and how large the effect is.
- FINGERS 140 and 142: a torque limit does not cover an impact, and the button procedure is not yet approved.
- FORCESENSOR 33: the sheet gives two different maximum supplies. FORCESENSOR 90 keeps the 3.4% hysteresis.

**Rows added:** SHOWDOWN 14 to 58 (borrowed damping at 1 ms), 337 (two rules not scored, now read in the protocol) and 397 (refused commands); SHAKE 346 and 434 (value of the reset test).

**Classes changed:** SHOWDOWN 21 and FORCESENSOR 84 from WRONG NOW to WEAKER. TORQUECELL 22 from WEAKER to WRONG NOW, because line 106 of the same page contradicts it.

**Not changed:** the other WRONG NOW and WEAKER rows. Where I opened their local source, it agreed.
