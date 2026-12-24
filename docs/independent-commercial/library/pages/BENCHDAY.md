# Corrections: BENCHDAY, FIRSTJOINT, STARTER, MEASURE, COMMISSIONING

**No headline count falls, and nothing here argues for a custom drive. But seven things should change before anyone powers a joint:**

1. BENCHDAY's 84 N·m is not the most a brake stop can put on the coupling, and it did not come from a planned stop.
2. BENCHDAY names no series diode and no brake coil circuit. Without the right coil circuit a good brake fails the day.
3. BENCHDAY names no stop action that opens motor power and brake coil together, and no current limit for the supply.
4. With the gear kit as sold, BENCHDAY's stiffness check will probably end in "cannot tell". It will probably not name a fault.
5. FIRSTJOINT's heat test stops itself on a bare n1. It needs a fan.
6. FIRSTJOINT has no firmware step and no light cover for the n1.
7. "Sealed 12 V battery" must say lead-acid, on three pages and in two programs.

Written 2026-12-23 by a desk reader, corrected the same day by a second reader ([what changed](#changed-by-the-second-reader)). The five pages were not edited. Nothing was run or measured. These corrections do not approve any bench test. Project numbers are simulation or estimates.

**How to read the tables.** *Checked* names what was opened for this page. *Library only* means the original source was not reopened. "n of 3" is the count of second reviewers in that area's `SECOND.md`. Code paths start at `independent/commercial/`; `benchday/` means `studies/benchday/`. Library paths start at `library/`.

**Classes.** WRONG NOW: the sentence is false or unsafe as written. NEEDS RERUN: the number waits for a simulation. WEAKER: true only with a limit. STRONGER: the evidence is better, or the danger larger, than the page says. STALE LINK: a dead link. None was found.

## BENCHDAY

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 5 | 64 of 65 large faults "were named among at most three suspects" | The five loose magnets were named only by a default list, given after any early stop. So 5 of the 64 do not show that the kit knows the cause. For the ten bad drives, "right" means that the advice was overturned | `library/code-studies/benchday.md` 5, upheld in its review. Checked: `benchday/judge.py`, `suspects`; the note under BENCHDAY's table | **Large faults, far outside the pass marks: 64 of 65 stopped the day with the right part among at most three suspects,** or, for a bad drive, with the advice overturned. For the five loose magnets that list is the kit's default answer to any drive fault. | WEAKER |
| 6 | "A planned stop can load the coupling with 84." | The 84 comes from a brake stop with a frozen drive program, at top speed, with a nominal brake. The strongest allowed brake gives 105 by hand | Checked: `joint/outside/PARTS.md` line 20; `tests/test_joint_outside.py`, `test_force_on_the_flange`. `library/guesses/SECOND.md` 7, 3 of 3 | A brake stop at full speed loads the coupling with 84 in simulation with a nominal brake, and with 105 or more by hand with the strongest one. | WRONG NOW |
| 7 | "So prove the coupling to 84 N·m by other means" | 84 is too low (line 6). The kit's own aluminium shaft may bend for good from about 100 N·m by hand, so a proof load can damage it. The flange is rated for 100, safe to 120, last limit 150 | `library/gears/SECOND.md` 1, 3 of 3; `library/guesses/SECOND.md` 7. Checked: `joint/outside/sensors.py` line 6 | **So 84 N·m is not enough. Prove the coupling to more than the largest brake stop you expect, by other means, before the arm is ever lifted.** 105 N·m is the least that covers the strongest brake, and hand sums for the peak reach 160. We have not chosen the proof load. Fit the strong steel output shaft first, and leave the 100 N·m flange out of the proof. Measure play before and after. Then start with slow brake stops and watch the flange's peak. | WRONG NOW |
| 12 | "the meter reads close to 0 V" | With the series diode of line 47, the drive side stays charged while the supply's display can show 0 V | `library/field/SECOND-3.md`, "Bench diode"; one reviewer, follows from the circuit. That the meter must be wired beforehand is the second reader's addition: otherwise somebody reaches in to read it | Before a hand goes in: arm hanging, supply off, and a meter **wired beforehand to the drive's own supply terminals** reads close to 0 V. | WEAKER |
| 35 (from `steps.py`) | "brake torque, up to about 4 N.m" | The program orders 4.3 N·m, because warm magnets give about 5 % less. With cold magnets the brake then gets the full 4.3. The maker allows a slow push up to the lower torque limit, 4 N·m | Checked: `benchday/steps.py`, `grip`. Maker's page 25: library only, `library/brakes/SECOND.md` and `library/bench/SECOND-1.md` 2 | brake torque; the push is ordered up to 4.3 N.m. Do this once per brake, not daily | WEAKER |
| 43 | "up to 3.4 m/s at the hand" | True while the rotor still turns with the arm. If the coupling breaks, 11 J goes into the arm alone: √(2 × 11 ÷ 0.18) = 11.1 rad/s | `library/code-studies/benchday.md`, "What is right"; sum redone | By hand that is 11 J, or up to 3.4 m/s at the hand, and 4.4 m/s if the coupling has broken. | STRONGER |
| 47 | "Connect the clamp before step 5." | Three gaps. No diode is named, though MEASURE line 68 asks for one. The kit means the clamp of the stop board, which is not built. No clamp voltage is given for a 24 V supply | `library/bench/SECOND.md` 4 (3 of 3) and 5 (2 of 3); `library/field/SECOND.md` 5 (3 of 3). Checked: `steps.py`, `CLAMP`; `data.py` sets the clamp at 40.8 V | **Before step 5, connect a clamp and put a series diode in the supply's plus lead, with a discharge resistor on the drive side.** The stop board's clamp is not built, so this needs a separate one, set a few volts above 24 V. 28 V is our choice, not a maker's figure. Set `servo.max_voltage` near 32 V for these steps. **Put both back before using a higher supply voltage:** a 28 V clamp of 1 Ω on 37.8 V would burn about 1,430 W without pause. | WRONG NOW |
| 47, new line after it | (nothing on stopping by hand, or on a supply limit) | The coil has its own switch. Cutting motor power alone leaves the brake open and the arm falls. `steps.py` asks only for "a fuse". A supply that is too small sags, and that too can drop the arm | `library/bench/SECOND.md` 2 and 6, both 3 of 3 (the ampere figures: one reviewer). Checked: `steps.py`, `look`; `hardware.py` 48 and 56 | **One stop action must open motor power and brake coil together,** and the coil's contact must leave the 68 V clamp across the coil. It does not catch a fall: a person needs about half a second. **Give each step its own supply limit, just above its need.** By hand at 24 V: 3.9 A for the brake test, 3.1 A for quick strokes, plus 2.5 A while the coil opens. | WRONG NOW |
| 47, new line after it | (nothing on the brake coil) | The kit assumes a coil fed with 24 V for 0.14 s, then 8 V, with a 68 V clamp across the switch. By hand the same good brake grips after 25 ms so, 40 ms if held at 24 V, and about 167 ms with 24 V and a plain diode. Those are times to 90 % of the torque. The mark is for 2 N·m, which comes earlier, but the last two still fail: torque only begins after 18 + 15 = 33 ms or later | `library/code-joint/brake.md` 8 and its review. Checked: `joint/outside/brake.py`, `torque`; mark in `marks.json`; mayr B.8981.EN (2023) p. 15 for 24 V and 8 V, p. 18 for 15 ms. Sum: 74.2 ms × ln(92 ÷ 72) = 18 ms | **The brake coil needs its own circuit, which is not the supply clamp:** 24 V to open, 8 V to hold, and a 68 V clamp at switch-off. On a plain relay and diode a good brake is far too slow for the mark. | WRONG NOW |
| 49 | "closes the brake, lets the motor damp for 60 ms and switches it off" | Rehearsed only. The real link leaves the drive's own ramp limit active, and the rehearsal switches it off. And if the brake switch itself raises an error, the stop order is never sent | `library/code-studies/benchday-REVIEW.md` 2 and N1. Checked: `hardware.py` (`accel_limit=math.nan`, and `finally`), `adapters/moteus/adapter.cc` 176 | Past one, the program closes the brake, lets the motor damp for 60 ms and switches it off. **On a real drive this is not ready:** the damping would start more softly than rehearsed, and an error in your brake switch function would block the stop order. Then only the drive's own 20 ms silence limit is left, and the brake may still be open. Repair both first. | WRONG NOW |
| 59 | "Saved after every step, also after one that breaks down" | If the brake switch raises an error, that step's rows are lost. A new session in the same folder overwrites the old day | `library/code-studies/benchday-REVIEW.md` 2, N3. Checked: `hardware.py` 55–57, `kit.py`, `save` | Saved after every step, also after most breakdowns. Use a new folder for every session: an old one is overwritten | WEAKER |
| 65 | "with the time each reading was taken" | True but not enough. Both sensors must use the same clock as the drive link. The wrong sentence is in the program: its note says "any clock", but the fits compare the times | `library/code-studies/benchday-REVIEW.md` N2. Checked: `fits.py`, `smooth`; `hardware.py` line 9 | one that reads the two sensors **with the time each reading was taken, on the same clock as the drive link**. | WEAKER |
| 69 | "and we did not find out why" | A likely cause is found. The delay term in the fit changes sign with direction, and a real delay does not. By hand the forgotten part is about twice the wanted one | `library/code-studies/benchday.md` 8, upheld. Checked: `inductance.py`, column `-w * np.abs(w)` | on 18 of 18 machines. The likely cause is a wrong term for the drive's delay; a new fit has not been tried. | STRONGER |
| 90 (from `marks.json`) | Brake delay passes at 18.6 to 30.2 ms, "24.3 to 31.9 ms to 90 %" | The maker calls ±20 % typical. Our range carries that only on the slow side. A good strong brake can reach 2 N·m after 16.5 ms. It would end the day in step 5, and the kit would suspect a "slow brake" | `library/code-joint/brake.md` 1, upheld and enlarged. Checked: mayr B.8981.EN (2023) p. 18; `joint/outside/data.py`, `grip_s`; `kit.py`, `gate`; `judge.py`, `suspects` | Add under the table: **The lower brake mark is too tight. A good quick brake may read about 16.5 ms. The kit then stops the day and wrongly suspects a slow brake. Do not go past that stop: redraw the mark first.** | NEEDS RERUN |
| 94 | "a good real one may fail" | It can be said more sharply. With its aluminium shaft the kit's joint is about 640 to 700 N·m/rad by hand. With our 15 % error that straddles the lower mark of 650: 640 reads as 544 to 736. A range that straddles a mark is "cannot tell", not a fail. Motor drag can also push fixed friction over 1.05, and that is a fail | `library/gears/SECOND.md` 2, 5 (3 of 3); `library/reality/SECOND.md` 2 (3 of 3): 0.61 + 0.8 = 1.4 N·m. Checked: `marks.json`; `kit.py`, `mark` | Nobody has published friction, play or stiffness of this gear, and a good real one may fail. **With the kit's own aluminium shaft, expect "cannot tell" on stiffness:** a low hand estimate for the joint is 640 to 700 N·m/rad. Spin the bare motor first and subtract its drag from the friction. | STRONGER |
| 98 | "More limits, for supply jumps ... are in marks.json" | The supply mark has little room. It allows 0.40 V of sag, and a healthy joint already showed 0.27 V at 0.04 Ω. By hand an ordinary 2 to 3 m cable can be enough to fail. The diode of line 47 makes it worse: its voltage drop grows with current, and the kit reads the voltage behind it | `library/code-studies/benchday-REVIEW.md` N6. Checked: `marks.json`, `sag_v`; `judge.py`, `numbers`. The 0.269 V was not reopened. The diode's part is the second reader's reasoning; its size is unverified until a diode is chosen | Add: **Keep the supply lead short and thick. About 0.06 Ω in the whole path could make a healthy joint look like a noisy supply. The series diode uses up part of the same 0.40 V, so this mark must be set again with the diode fitted.** | WEAKER |
| 106 (from `marks.json`) | "Two or more of the six readings end in a drive error" | The kit makes five recordings. A drive fault counts in only three. One trip is not reported at all | `library/code-studies/benchday.md` 4, upheld. Checked: `record.py`, `what=`; `judge.py`, `readings` and `advice` | Two or more of the five recordings break down, or end in a drive error where the drive should keep working (three of the five), although every part passed. *A single trip is not printed today: look for it by hand.* | WRONG NOW |
| 107 (from `marks.json`) | "Swap in a second drive of the same type first: one bad board is not a bad design" | A second drive cannot show an error of the motor or of our method: it would read the same. The mark is 7 %. Published motors show gaps of 3 % and 12 % between two ways of measuring torque per ampere. Those gaps compare torque with generated voltage, so they do not carry over directly | `library/bench/SECOND.md` 10, 3 of 3; `library/bench/SECOND-1.md` 9. Checked: `marks.json`, `overturn`; `judge.py`, `advice` | ADVICE IN DOUBT until explained: torque from this drive cannot be trusted yet. Swap in a second drive of the same type on the same motor. **If it reads the same, suspect the motor or our method, and measure torque per ampere a second way** before you call the advice overturned | WEAKER |
| 111 | "A bad brake, gear ... Change that part." | For play and stiffness a miss may be our guess, not a bad gear | `library/gears/SECOND.md` 5, 3 of 3 | Change that part. **If only play or stiffness missed its mark, first enter the measured value and predict again:** the marks are our guesses. | WEAKER |
| 113 | "fewer than 1 in 1,000 blame the wrong one" | That covers scale and torque errors only. A drive that reads its supply voltage 10 % high makes good magnets look too strong | `library/code-studies/benchday.md`, "Hidden assumptions". Checked: `fits.py`, `magnets` | Add: It does not cover a drive that misreads its supply voltage. Compare the drive's voltage with a multimeter in step 0. | WEAKER |
| 141 | Loose magnet: 5 of 5 "right suspect named" | Same as line 5 | As line 5 | Add under the table: The five loose magnets rest on the kit's default list, not on a sign of their own. | WEAKER |
| 226 | Holding current 10.84 to 12.94 A | Friction lets the same healthy joint rest anywhere from 11.4 A (lowered) to 15.6 A (lifted), by hand | `library/guesses/SECOND.md` 11 and `library/reality/SECOND.md` 1, both 3 of 3. Checked: `joint/predict.py` line 16 | Add under the table: **Read the holding current twice, once after lifting and once after lowering.** By hand a healthy joint gives up to 15.6 A and down to 11.4 A. The first lies outside the locked range, and that is no fault. The average gives the load. | NEEDS RERUN |
| 228 | Planned stop 57.8 to 71.05 mm | The simulated robot computer slows the arm without asking for the torque that takes. The healthy stop is about 8 to 23 mm too long by hand | `library/code-joint/FIXLIST.md` F3 and its review. Checked: `joint/host.py` line 40, the last value is 0 | Add under the table: **The planned-stop range is probably 8 to 23 mm too long and waits for a new run.** Keep the locked file, and lock a new one beside it. | NEEDS RERUN |
| 229 | Drive lets go after 18.5 to 18.5 ms | The fault always struck at the same tick. By hand a good drive falls anywhere from about 18.3 to 20.4 ms, and the kit accepts only 0.6 ms beyond the range. Spread evenly, about two good drives in three would miss: (20.4 − 19.1) ÷ 2.1 = 0.62 | `library/code-joint/predict.md` and its review. Checked: locked file; `marks.json`, `instrument` | Add under the table: **A good drive can miss the 18.5 ms line.** By hand it lets go after 18.3 to 20.4 ms, depending on when the silence begins. | NEEDS RERUN |
| 235 | "Two or more: an estimate or the simulation is wrong." | The same line then says it is no proof. The kit prints WRONG at two | `library/reality/SECOND.md` 6, 2 of 3. Checked: `judge.py`, `verdict` | **Two or more:** a reason to look for a wrong estimate, not proof of one. It happened on 2 of 29 healthy joints, although the kit prints "WRONG" then. | WRONG NOW |
| 254 | "the brake held at least this much" was 6 to 7 % too high; "Stated with 8 %" | About 4 of those points are torque the motor loses at 52 A. The 8 % covers it only if our guessed loss is right | `library/code-studies/benchday.md` 3, upheld; sum redone: 1 ÷ (1 + (52 ÷ 258)²) = 0.961. Checked: `data.py`, `flux_half_a` is an estimate | Stated with 8 %. About 4 of the 6 to 7 % is torque the motor loses at 52 A, so a motor that loses more would need a wider range. | WEAKER |
| 274 | "A planned stop can put 84 N·m on it" | As lines 6 and 7 | As lines 6 and 7 | A brake stop at full speed can put 84 N·m on it in simulation and 105 or more by hand, and the hanging steps reach 55 at most. We have not worked out a safe way to load it that far. | WRONG NOW |
| 26, new line under the heading | (nothing on service or on the brake's screws) | Two library changes name this page and are missing. Loosening motor, gear or brake frees a raised arm. The brake's maker says liquid thread locker can get onto the friction parts | `library/standards/SECOND.md` 4 and 6, both 3 of 3. Checked: mayr B.8981.EN (2023) p. 23 | Add before the first step: **Before you loosen motor, gear or brake, the arm hangs, rests, or is held by a stand or pin.** Fix the brake's rotor with coated screws, never with liquid thread locker. | WEAKER |
| 279 | "Three of the ten locked numbers." | Four. The kit reads six of the ten: the missing ones are coil off, brake grips, hand moves, and further than the planned stop | Checked: `first-heavy-joint.json`, keys; `judge.py`, `readings`; VIRTUALJOINT table | **Four of the ten locked numbers.** They need a frozen drive program, and no ordinary message can freeze it. | WRONG NOW |

## FIRSTJOINT

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 7 | "on a small sealed 12 V battery with a fuse" | A sealed 12 V battery can be lithium | `library/battery/SECOND.md` 8, 3 of 3 | in another place, with other wires, on a small sealed **lead-acid** 12 V battery with a fuse, never a lithium one. | WRONG NOW |
| 11 | "nobody knows how much of it is slow" | Two paper estimates now bracket it. They share the same borrowed amplifiers, so they count almost as one | `library/blind/c1-noise-COMPARE.md`; `library/sensing/noise.md` | Our estimate is 14 to 48 mA per reading at gain 40. **Below 300 Hz that is about 3 to 10 mA, with a full range of 1 to 13 mA.** Nobody has measured it. | STRONGER |
| 26, 165 | "the meter reads close to 0 V" | As BENCHDAY line 12. Step 8 fits the diode | `library/field/SECOND-3.md` | a meter wired beforehand to the drive's own supply terminals reads close to 0 V. | WEAKER |
| 188 | "Use a small sealed 12 V battery. Never a bare lithium pack." | As line 7 | As line 7 | **Use a small sealed lead-acid 12 V battery. Never lithium, bare or boxed.** | WRONG NOW |
| 201 | Step 8: diode, capacitor, resistor, settings | No firmware step. Older n1 firmware sets a wrong gate-drive current. The n1 also fails in sunlight, and no cover is named. The r1.3 matters only once our stop wires are fitted, but the board will be kept | `library/field/SECOND.md` 1, 3, 6, 8 (3 of 3); `library/open/SECOND.md` 2 (3 of 3). Checked: maker's `docs/guides/mechanical-setup.md` 28–30. Versions: library only | 8. Ask for an n1 r1.3. Load firmware 1.2.1 or newer and write down its git hash. Cover the board against light without blocking its air. Fit guard, diode, capacitor, discharge resistor. Set `servo.timeout_mode` 0 and a low current limit | WRONG NOW |
| 203 | "Torque ends about 0.1 s later" | True for orders sent with a timeout. An order typed as `d pos` has none unless the `t` option is given | `library/procedures/motor-heat.md`. Checked: `vendor/moteus/fw/board_debug.cc` 712–713 | Torque ends about 0.1 s later. A typed `d pos` order needs `t0.1`, or it never ends | WEAKER |
| 208 | "Hold 10 A until the heat levels off", stop at drive board 50 °C | By hand a bare n1 at 24 V and 10 A makes 1.049 + 1.03 + 1.1 = 3.2 W. At 11.7 K/W that is 37 K, so 62 °C in a 25 °C room. The step stops itself first. At 12 V it still reaches 53 °C. With the maker's 5 V fan it is 38 °C | Our sum from the maker's table, checked: `vendor/moteus/docs/mpat.html` 3019–3045. 20 kHz is the n1's default (`bldc_servo_structs.h` 505–511). The maker's own bare rating at 24 V is 9 A (library only). Method: `library/heat/drive.md` 1. Medium confidence | Add before "Hold 10 A": **Fit the n1's 5 V fan first.** By hand a bare board passes 50 °C at 10 A before the winding levels off. | WRONG NOW |
| 243 | "sealed 12 V battery, 5 A fuse at plus" | The program accepts this exact sentence only. Page and program must change together | `library/battery/SECOND.md` 8. Checked: `studies/firstjoint/record.py` 21; `noise.py` 4, 244, 259 | `'no motor, terminals insulated, sealed lead-acid 12 V battery, 5 A fuse at plus'`, **only together with `record.py` line 21** | WRONG NOW |

## STARTER

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 303 | "a small sealed 12 V battery with a fuse, never on a bare lithium pack" | As FIRSTJOINT line 7 | `library/battery/SECOND.md` 8 names the other pages, not this one | It runs on a small sealed lead-acid 12 V battery with a fuse, never on lithium | WRONG NOW |
| 317 | "The order we suggest is c1 first." | Two of three reviewers would test one padded force button before the c1. It costs $111–130 against $298 and shows whether gentle fingers are worth pursuing | `library/sensing/SECOND.md` 1. Prices: library only. This is a proposal; the owner decides | **For gentle fingers, test one padded force button first, then the c1.** Both are cheap and nothing turns. With the c1 you practise wiring, first power-up and recording. | WEAKER |
| 325 | "the meter reads close to 0 V" | As BENCHDAY line 12 | `library/field/SECOND-3.md` | a meter wired beforehand to the drive's own supply terminals reads close to 0 V. | WEAKER |

## MEASURE

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 5, 63 | "the meter reads close to 0 V" | As BENCHDAY line 12. Rule 4 fits the diode | `library/field/SECOND-3.md` | a meter wired beforehand to the drive's own supply terminals reads close to 0 V. | WEAKER |
| 7 | "Start with test 4, noise, on a moteus c1." | As STARTER line 317 | `library/sensing/SECOND.md` 1, 2 of 3 | **Start with test 4, noise, on a moteus c1.** If gentle fingers are the reason, test one padded force button before it. | WEAKER |
| 69 | "`servo.max_regen_power_W` near 0 for a supply that cannot absorb energy" | It is the maker's advice, but it works by heating the winding, and it is unproven. By hand it may still return about 24 W at 0 | `library/field/SECOND.md` 4; `library/followup/regen-limit-REVIEW.md`. Checked: maker's `electrical-setup.md`, "Regen power limiting" | and `servo.max_regen_power_W` near 0 for a supply that cannot absorb energy. That heats the winding instead, and nobody has shown that it stops all returned energy. **Keep the diode and capacitor of rule 4.** | WEAKER |
| 72 | "Never use raw or direct-current mode with a motor attached." | The list is too short. Zero-velocity, PWM and voltage modes also ignore silence, and so does a position order without a timeout | `library/patches/SECOND.md` 6, 2 of 3. Checked: `bldc_servo_control.h` 1805–1807; `board_debug.cc` 712–713; `bldc_servo_control.h` 280–281 and `bldc_servo_structs.h` 644 | **Never use a mode that ignores silence with a motor attached:** raw or PWM, voltage, direct current, zero velocity, or a position order whose timeout is switched off ("not a number"). A message that leaves the timeout out gets the drive's own 0.1 s. A typed `d pos` order has none unless you add `t0.1`. | WEAKER |
| 75 | "on a small sealed battery with a fuse" | As FIRSTJOINT line 7 | `library/battery/SECOND.md` 8, 3 of 3 | The one exception is the second c1 recording, with no motor, on a small sealed lead-acid battery with a fuse | WRONG NOW |
| 117 | Freeze test: "Clamp the motor so that it cannot turn ..." | Nothing says on which drive to try the reset wire first | `library/bench/SECOND.md` 11, 3 of 3 | Add: **Try the reset wire on a bare c1 first.** If it fails there, that counts. If it passes, repeat it on the drive you will use: an x1 has another driver chip. | WEAKER |
| 127 | "small sealed 12 V battery ... never on a bare lithium pack" | As FIRSTJOINT line 7 | `library/battery/SECOND.md` 8, 3 of 3 | on a **small sealed lead-acid 12 V battery with a 5 A fuse at its plus terminal**, never on lithium. | WRONG NOW |
| 152 | Heat: "3 runs of about 45 minutes" | Long enough for what this test limits, the drive board: 11.7 K/W × 10.3 J/K = 120 s for a bare n1. Also enough for a small bare winding (749 s: 97 % of the final rise). Not enough for the winding of a heavy motor: about 1,214 s by hand for the M8325s, so 89 %. In a joint it is slower | `library/heat/drive.md`; `library/procedures/motor-heat.md`; `library/bench/methods.md` 12. Checked: `mpat.html`, n1 row. Sum redone: 1 − e^(−2,700 ÷ 1,214) = 0.89 | 3 runs of about 45 minutes. *In the trap column add:* **For a heavy motor or a finished joint this does not show the winding's final temperature.** Go on until four time constants have passed, about 80 minutes for a bare M8325s | WEAKER |
| 163 | "Cut-off switch, 5 A fuse, ..." | No direct-current rating is asked for. One common stop-button contact carries 10 A but is rated 0.55 A at 125 V for inductive direct current | `library/bench/safety.md` 16. Datasheet: library only | Cut-off switch **rated to break your supply's direct current**, 5 A fuse, ready-made power lead, insulation | WEAKER |

## COMMISSIONING

| Line | Sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 13 | "the meter reads close to 0 V" | As BENCHDAY line 12 | `library/field/SECOND-3.md` | a meter wired beforehand to the drive's own supply terminals reads close to 0 V. | WEAKER |
| 106 | "Use an output encoder, a homing move, or a rest position" | Each finds the turn. None shows that the output encoder itself has slipped | `library/angle/SECOND.md` 8, 2 of 3 | Add: **An output encoder does not show its own slip.** Compare it with the angle saved at the last stop. The 11 of 12 was counted on these small gears only. At 15:1 one motor turn is 24 degrees, and nobody has tried it. | WEAKER |
| 123 | "Its torque-constant routine asks for a motor that can 'spin freely'" | The warning stands at the start of the whole calibration | Checked: `moteus_tool.py` 1529, in `do_checked_calibrate`; `docs/guides/calibration.md` | Its **whole calibration** asks for a motor that can "spin freely" (`moteus_tool.py:1529`). | WRONG NOW |
| 129 | "Put the joint at its zero mark, then tell the drive which motor turn it is on." | One reading takes in play and twist to one side. Halfway between both sides leaves about 42 mrad of healthy difference by hand, against 78 | `library/angle/SECOND.md` 3 and 9, 2 of 3 | Put the joint at its zero mark, load it gently both ways, and use the **middle** of the two readings. Then tell the drive which motor turn it is on. Store the result and repeat it after any repair. | WEAKER |
| 129, new step after it | (no read-back of settings) | A reset to default settings switches our protections off without a fault. A loose lead can look almost healthy | `library/patches/SECOND.md` 3 (3 of 3); `library/field/SECOND.md` 11 (2 of 3). Code not reopened here | **Read back every setting at each start, limits and guards included,** and compare it with the saved list. Correct the winding resistance for temperature before you compare it. | WEAKER |

## Changes in programs that must go with the pages

This page changes no code. A corrected page would disagree with these until they change too:

- `studies/firstjoint/record.py` line 21 and `noise.py` lines 4, 244 and 259: the battery wording.
- `benchday/marks.json` and `report.py`: BENCHDAY's tables between comment marks are generated. Lines 90, 106 and 107 must be changed in `marks.json` and line 35 in `steps.py`, or the next build brings the old text back.
- `benchday/report.py`, `STOP_NM`: prints "a planned stop can put 84 N.m".
- `benchday/steps.py`: names no diode, no coil circuit, no common stop action and no supply limit.
- `benchday/hardware.py` line 9 and `player.py`, `next`: allow "any clock" for the sensors.
- `benchday/judge.py`: a brake that is too quick is suspected as a "slow brake".

**A changed rule or mark needs new hidden machines** before new blind results are claimed.

## Checked claims that still stand

**BENCHDAY**
- 8, 128–129, 158: 29 of 30 healthy joints passed, 1 "cannot tell". The code review found no wrong unit or sign in the fits. The stored counts were not recounted here.
- 9, 152, 163: the advice was overturned on all 10 bad drives and on none of 125 good ones.
- 10, 54–63: the kit has never met hardware, and step 9 is refused (`hardware.py`, `reading`).
- 26–41: order, angles and needs of the steps match `steps.py`.
- 47: 1.9 J lifts two 1.2 mF capacitors from 24 to 46 V: ½ × 0.0024 × (46² − 24²) = 1.85 J.
- 49: 8 ms without a fresh number, 0.1 s for a frozen flange (`player.py`, `LOST`, `SAME`).
- 78–90: the table matches `marks.json` digit for digit. The older-mark complaints in the library are settled.
- 89, 96: 10, 20 and 30 % off above 60, 80 and 100 °C (mayr B.8981.EN, 2023, p. 15). 3.6 ÷ 0.7 = 5.1 N·m.
- 166: none missed in five still allows 45 %.
- 217, 219: explained by the creeping brake and by the switching pause, as the page says.
- 273: the small errors are a best case.

**FIRSTJOINT**
- 13–22: the forecast table and the 2.8 mA against 2.7 mA for one-gram steps. Dropping one-gram steps does not loosen the 5.4 mA limit.
- 51–55: 5.4 and 8.0 mA are SHOWDOWN's 6 and 9 mA times 0.89.
- 57: the power diode, 5 of 36 cases, and the $50,000 and $100,000 lines match SHORT and SHAKE.
- 78–81: 1 in 71, 1 in 76 and 11 % match `rates.json`.
- 97: 9.7 or 5 times. A proposal of 7.1 got no vote.
- 103: this gear is not a product, and its stiffness is borrowed from a cable stage (`bench/joints.json`).
- 117: 14.9 µs plus 17.9 µs for the winding current gives 33 µs.
- 191: the maker's warning on live batteries and the XT90-S.
- 204: the meter check of pin 2 and the helper.
- 257: no step measures rotor inertia.

**STARTER**
- 142: the maker lists 54 V for the n1.
- 231: a brake holds only through the gear.
- 245: 7 N·m at the joint, for that 16 kg robot only.
- 281–283: verdict limits, and one-gram steps out of reach.
- 344: 38 of 40 robots fell in the fast crouch (RECOVER).

**MEASURE**
- 68: the diode, capacitor and discharge resistor. BENCHDAY should follow this line.
- 73: the default timeout mode damps with up to 5 N·m (`bldc_servo_structs.h` 644–653).
- 77, 85: 13 A, 11 N, 0.83 J and 0.36 J, sums redone. Gear and drive losses are left out.
- 101: 15 ms, and the 7–11 ms of the blind check.
- 112, 114: pin 2, and 15 or 61 µs. A blind repeat got 15.5 µs.
- 131: about 5 to 6.5 mA on the torque axis (SHOWDOWN 144).
- 133: 0.36 A per phase in the maker's code.
- 152: the n1 board starts to cut current at 75 − 25 = 50 °C.
- 244: the seven code references that were opened are still at the lines given.

**COMMISSIONING**
- 5, 74, 157: the end-stop push finds slips. No library finding speaks against it.
- 9, 75: a wrong gear ratio cannot be seen from the motor side.
- 53: "approved" has no margin.
- 131: 10 % on stiffness needs a known weight and the output sensor.
- 156: $433 is not the price of a first joint.

**Links.** Every relative file link on the five pages leads to a file that exists. The section anchors that were looked up also exist. Web links were not tested.

## Not corrections

- **BENCHDAY's push to 4 N·m.** Two library areas disagree. [Bench](../bench/SECOND.md) wants at most 3.2 N·m as a routine; [brakes](../brakes/SECOND.md) rejects that for this one-time measurement. Both allow a rare push to 4.
- **COMMISSIONING 65,** the c1 falling from 20 A to 14–16 A within a second. The firmware's estimate of transistor temperature is a possible cause. Nobody has traced it.
- **MEASURE has no brake test.** That is a gap, not a wrong sentence. Three of three reviewers would time a real brake before any stop board is built.
- **MEASURE 93, "no pause over 20 ms".** The line is right. The same hour could also count orders that come more than 10 ms late. That is an undecided idea in [orders](../orders/SECOND.md).
- **A brake coil that stays on when the computer freezes.** `hardware.py` switches the coil only while its loop runs. One reviewer asks for a switch that opens by itself, and [bench](../bench/SECOND.md) lists it as undecided. **Decide it before any arm is raised.**

## Changed by the second reader

Every WRONG NOW and WEAKER row was compared with its page line and its library source. Code was opened where the row leans on code. Nothing was run.

**Corrected because the first version went too far**
- **BENCHDAY 94 and headline 4:** the soft shaft gives "cannot tell" on stiffness, not a fail. By the kit's own rule a value fails only when its whole range is outside.
- **MEASURE 152:** 45 minutes is ample for the drive board, which is what the test limits. Only a heavy motor's winding needs longer.
- **BENCHDAY 65:** from WRONG NOW to WEAKER. The page is true but incomplete; the wrong sentence is in the program.
- **BENCHDAY 226:** 11.4 A is inside the locked range and 15.6 A is not. "Fits only one way of arriving" said more than that.
- **COMMISSIONING 106:** the 11 of 12 is untested at 15:1, not shown to be wrong there.
- **MEASURE 72:** a message that leaves the timeout out still gets the drive's 0.1 s.
- **MEASURE 93:** moved to "Not corrections".

**Corrected because it was unclear or could mislead**
- **BENCHDAY 7:** 105 N·m looked like a proof load. It is only the lowest figure that covers the strongest brake. No proof load has been chosen.
- **BENCHDAY 12 and the same line on four pages:** the meter must be wired beforehand, or somebody reaches in to read it.
- **BENCHDAY 90:** the kit stops the day on a quick brake. The old text could be read as leave to go on.
- **BENCHDAY 98:** the new series diode uses up part of the 0.40 V supply mark. The two corrections clash until that mark is set again.
- **BENCHDAY 47:** the clamp now has a value for 24 V and a warning to change it back. The coil times now say what they are times to.
- **BENCHDAY 5, 35, 49, 229 and FIRSTJOINT 201, 208:** small limits and sources added.

**Added, missed by the first reader**
- **BENCHDAY 47:** one stop action for motor power and coil, and a supply limit for each step.
- **BENCHDAY 107:** a second drive cannot expose an error of the motor or of our method.
- **BENCHDAY 26:** support the arm before loosening anything, and no liquid thread locker at the brake.
- **MEASURE 117:** try the reset wire on a bare c1 first.
- Three more places in the programs that must change with the pages.

**Not rechecked:** the list of claims that still stand, except BENCHDAY's 1.9 J, the ten bad drives and MEASURE's 50 °C. Prices, firmware versions and the stop-button datasheet are still library only.
