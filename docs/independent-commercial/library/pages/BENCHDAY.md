# Corrections: BENCHDAY, FIRSTJOINT, STARTER, MEASURE, COMMISSIONING

**Proposal only: needs the owner's yes. Nothing applied.**

**The bench day should not be run as written. It lacks a series diode, a brake coil circuit, one common stop action and supply limits, and it pushes the brake harder than its maker allows.** No headline count falls, and nothing here argues for a custom drive.

*2026-12-23, third version, repaired after the [review](BENCHDAY-REVIEW.md). Reading and hand sums only. No test was run and nothing was measured. Project numbers are simulation or estimates. This approves no bench test.*

**How to use it**

- Most important first. Search for the old text, not the line number. Every old text was found in its page on 2026-12-23.
- "Stays" means that the old text is only a landmark.
- **Apply the edit cards first:** [1](../guide/apply/win-01.md), [5](../guide/apply/win-05.md), [6](../guide/apply/win-06.md), [8](../guide/apply/win-08.md), [11](../guide/apply/win-11.md), [13](../guide/apply/win-13.md), [14](../guide/apply/win-14.md), [15](../guide/apply/win-15.md) and [17](../guide/apply/win-17.md). They touch the same pages. The texts below fit beside them.
- **Never edit between `<!-- name -->` and `<!-- end name -->`.** `report.py` rewrites those tables, and a test compares them.
- `steps.py`, `marks.json`, `judge.py`, `player.py`, `fits.py`, `kit.py` and `record.py` of the bench kit are frozen (`score.py:54`). Changing one needs new hidden machines. Nothing below changes them.
- Copy the files first. This folder is untracked on the branch checked out today, so Git cannot undo an edit.

Pages are under `docs/independent-commercial/`, library sources under `library/`, code under `independent/commercial/`. `benchday/` means `studies/benchday/`. "3 of 3" counts reviewers.

## A. Before anything is powered

### 1. Diode, capacitor and a real clamp. `topics/BENCHDAY.md:47`

Old, start of the bullet:

```text
- **Connect the clamp before step 5.** A clamp is a resistor that burns returned energy, and a bench supply takes none back.
```

New:

```text
- **Before step 0, connect a clamp, and put a series diode in the plus lead at the supply. At the drive, behind the diode, fit a capacitor and a discharge resistor.** A clamp is a resistor that burns returned energy, and a bench supply takes none back. The stop board's clamp is not built, so this needs a separate one, set a few volts above 24 V. 28 V is our choice, not a maker's figure. Set `servo.max_voltage` near 32 V for these steps. **Put both back before using a higher supply voltage:** a 28 V clamp of 1 Ω on 37.8 V would burn about 1,430 W without pause.
```

- **Reason:** the page names no diode, and its clamp does not exist. MEASURE already asks for diode, capacitor and resistor. The kit asks for the clamp at step 0, not 5. Sum: 37.8² ÷ 1 = 1,429 W.
- **Source:** `library/bench/SECOND.md` 4 (3 of 3), 5 and 7 (2 of 3); `library/field/SECOND.md` 5 (3 of 3); `MEASURE.md:68`; `benchday/steps.py:14, 94`.

### 2. One stop action, and a supply limit for each step. `topics/BENCHDAY.md`, after the bullet of item 1

Stays: `- **Weigh the arm first.**` Insert above it:

```text
- **One stop action must open motor power and brake coil together,** and the coil's contact must leave the 68 V clamp across the coil. It does not catch a fall: in one study people needed 0.53 s on average to press a stop button, and up to about 1.4 s. **Give each step its own supply limit, a little above its need.** Too low is dangerous too: the supply sags and the arm can drop. By hand at 24 V, for the motor only: 3.9 A for the brake test. Quick strokes need 3.1 A with our light model arm, but 9.6 A with a weight at the hand. If the coil shares the supply, add 2.5 A while it opens.
```

- **Reason:** cutting motor power alone leaves the brake open, and a raised arm falls. The kit asks only for "a fuse".
- **Source:** `library/bench/SECOND.md` 2 and 6 (3 of 3; the ampere figures are one reviewer's); `library/bench/SOURCES.md:26` for the reaction time, second-hand; `benchday/steps.py:94`.
- **Changed from the review:** it said that the coil has its own supply. The bench count lists that as undecided. Card 1 assumes it.

### 3. The brake coil's own circuit. `topics/BENCHDAY.md`, directly below item 2

```text
- **The brake coil needs its own circuit, which is not the supply clamp:** 24 V for 200 ms to open, then 8 V to hold, and a 68 V clamp at switch-off. On a plain relay and diode a good brake is far too slow for the mark.
```

- **Reason:** by hand the same good brake reaches 90 % of its torque after 25 ms with this circuit, and after about 167 ms with 24 V and a plain diode. The mark ends at 30.2 ms to 2 N·m. The kit was rehearsed with an opening push of 0.14 s.
- **Source:** `library/followup/brake-low-supply-COUNT.md:14` (200 ms, 3 of 3); `library/code-joint/brake.md` 8; mayr B.8981.EN p. 15 and 18, read by the earlier readers.

### 4. The brake test pushes too hard. `topics/BENCHDAY.md:44`

Stays: `- **So the brake is tested first.**` Insert below that whole bullet:

```text
- **Do not run step 4 as programmed.** It orders up to 4.3 N·m. With cold magnets the brake gets all of it, and its maker allows a slow push only up to 4. Order 4.0 at most, once per brake, with the brake cool. The pass mark of 3.6 must change too: with weak, warm magnets an order of 4.0 gives only about 3.5.
```

- **Reason:** the program's own comment says "4.3 because warm magnets make 5 % less". Sum: 4.0 × 0.95 × 0.92 = 3.5. As a routine test the limit is 3.2.
- **Source:** `benchday/steps.py:77`; [CONFLICTS](../CONFLICTS.md) 9; `library/bench/SECOND.md` 1 (3 of 3; 4.0 allowed by 2).

### 5. The kit's own stop is not ready for a real drive. `topics/BENCHDAY.md:49`

Old:

```text
Past one, the program closes the brake, lets the motor damp for 60 ms and switches it off.
```

New:

```text
Past one, the program closes the brake, lets the motor damp for 60 ms and switches it off. **On a real drive this is not ready:** the damping would start more softly than rehearsed, and an error in your brake switch function would block the stop order. Then only the drive's own 20 ms silence limit is left, and the brake may still be open. Repair both first.
```

- **Reason:** the rehearsal switches the drive's ramp limit off, and the real link does not. In the last lines of `play`, the brake call comes before the stop order, so an error there skips the order.
- **Source:** code read: `benchday/hardware.py:40, 48, 56`; `adapters/moteus/adapter.cc:176`; `library/code-studies/benchday-REVIEW.md` N1 and 2.

### 6. The meter must be wired beforehand. Nine places, seven pages

Old, the same words everywhere:

```text
and the meter reads close to 0 V
```

New:

```text
and a meter wired beforehand to the drive's own supply terminals reads close to 0 V
```

- **Where:** `topics/BENCHDAY.md:12`; `topics/FIRSTJOINT.md:26` and `165`; `topics/STARTER.md:325`; `MEASURE.md:5` and `63`; `COMMISSIONING.md:13`; `OPEN-PATH.md:9`; `OPEN-HARDWARE.md:9`.
- **Reason:** behind a series diode the drive stays charged while the supply's display can show 0 V. A meter that is not yet wired makes somebody reach in.
- **Source:** `library/field/SECOND-3.md`, "Bench diode" (one reviewer; it follows from the circuit). Card 1 uses the same words.

### 7. The first joint's heat test needs a fan. `topics/FIRSTJOINT.md:208`

Old:

```text
Hold 10 A until the heat levels off.
```

New:

```text
**Fit the n1's 5 V fan first.** By hand, at 24 V in a 25 °C room, a bare board passes 50 °C at 10 A before the winding levels off. Hold 10 A until the heat levels off.
```

- **Reason:** the step stops at a board temperature of 50 °C, so without a fan it stops itself. Sum: (1.049 + 1.03 + 1.1) W × 11.7 K/W = 37 K, so 62 °C. With the fan, 4.1 K/W and about 38 °C. The page names no fan, so its price is missing.
- **Source:** the maker's heat table, `vendor/moteus/docs/mpat.html:3019-3045`; method in `library/heat/drive.md`. Medium confidence: a model, not a measurement.

### 8. Board version, firmware and light cover. `topics/FIRSTJOINT.md:200` and `201`

Old, step 7:

```text
write down the exact motor and gear.
```

New:

```text
write down the exact motor and gear, and ask for an n1 r1.3.
```

Old, step 8 (keep these words, cards 11 and 17 search for them):

```text
| 8. Fit guard, diode, capacitor, discharge resistor.
```

New:

```text
| 8. Fit guard, diode, capacitor, discharge resistor. Load firmware 1.2.1 or newer on the n1 and write down its git hash. Have a light cover ready that leaves the board's air free. It goes on with the board.
```

- **Reason:** n1 firmware before 1.1.2 set a wrong gate-drive current. The n1's voltage regulator fails in sunlight. On an r1.2 our later stop wire can fail, and the board will be kept.
- **Source:** `library/field/SECOND.md` 1, 3, 6, 8 (3 of 3); maker's `docs/guides/mechanical-setup.md:28-30`, read again. The versions are library only.

## B. Wrong results or a missed fault

### 9. A good quick brake is called slow. `topics/BENCHDAY.md:93`

Stays: `- **A value passes only if its whole range is inside.**` Insert above it:

```text
- **The lower brake mark is too tight.** By hand a good quick brake may read about 16.5 ms, and the mark starts at 18.6. The kit then stops the day and wrongly suspects a slow brake. Do not go past that stop: redraw the mark first.
```

- **Reason:** the mark carries the maker's typical ±20 % only on the slow side. With the kit's own 1.3 ms error the reading ends at 17.8, still outside.
- **Source:** `library/code-joint/brake.md:60` and its review; `benchday/marks.json:16`. A new mark needs a new run.

### 10. Orders that never end. `MEASURE.md:72` and `topics/FIRSTJOINT.md:203`

Old, MEASURE:

```text
**Never use raw or direct-current mode with a motor attached.**
```

New:

```text
**Never use a mode that ignores silence with a motor attached:** raw or PWM, voltage, direct current, zero velocity, or a position order whose timeout is switched off ("not a number"). A message that leaves the timeout out gets the drive's own 0.1 s. A typed `d pos` order has none unless you add `t0.1`.
```

Old, FIRSTJOINT step 10, second cell (cards 13 and 17 change the first cell):

```text
| Torque ends about 0.1 s later |
```

New:

```text
| Torque ends about 0.1 s later. A typed `d pos` order needs `t0.1`, or it never ends |
```

- **Reason:** the drive checks its timeout in two modes only, and typed orders start with none.
- **Source:** maker's code, read again: `fw/bldc_servo_control.h:1805-1807` and `280-281`; `fw/board_debug.cc:712-713`; `fw/bldc_servo_structs.h:384, 644`. `library/patches/SECOND.md` 6 (2 of 3).

### 11. Stiffness and friction of the gear. `topics/BENCHDAY.md:94`

Old:

```text
Nobody has published friction, play or stiffness of this gear, and a good real one may fail.
```

New:

```text
Nobody has published friction, play or stiffness of this gear, and a good real one may fail. **With the kit's own aluminium shaft, expect "cannot tell" on stiffness:** a low hand estimate for the joint is 640 to 700 N·m/rad, and our 15 % error straddles the mark of 650. With 65 mm of steel it is about 1,060 to 1,120, which should pass if the gear is as stiff as we guess. Spin the bare motor first and subtract its drag from the friction.
```

- **Reason:** 640 reads as 544 to 736, which is "cannot tell", not a fail. 1,060 × 0.85 = 901, above 650. Motor drag can add 0.8 N·m to a friction of 0.61, and the mark ends at 1.05.
- **Source:** `library/gears/SECOND.md` 2 (3 of 3); `library/reality/SECOND.md` 2 (3 of 3); `benchday/marks.json:8-9`. Card 8 forbids brake stops with the aluminium shaft, so steel is the normal case.

### 12. A second drive cannot settle everything. `topics/BENCHDAY.md`, after `<!-- end overturn -->`

Stays: `**A bad brake, gear, magnet, flange or supply does not.**` Insert above it, with an empty line after:

```text
- **Second row of the table:** the kit makes five recordings, which give the six readings. A breakdown counts in all five, a drive error in only three. A single trip is not printed: look for it by hand.
- **Third row:** a second drive of the same type cannot show an error of the motor or of our method. If it reads the same, treat the advice as in doubt, not overturned, until torque per ampere is measured a second way.
```

- **Source:** `benchday/record.py:28`; `library/code-studies/benchday.md` 4, upheld; `library/bench/SECOND.md` 10 (3 of 3).

### 13. A drive that misreads its supply. `topics/BENCHDAY.md:113`

Old:

```text
That assumes the errors we gave the instruments.
```

New:

```text
That assumes the errors we gave the instruments. It does not cover a drive that misreads its supply voltage. In step 0, compare the drive's voltage with the meter that was wired to its supply terminals beforehand. Read it from outside the arm's reach.
```

- **Reason:** a supply reading 10 % high makes good magnets look too strong.
- **Source:** `library/code-studies/benchday.md`, "Hidden assumptions". Where to read the meter is one reader's reasoning.

### 14. A failed gear mark may be our guess. `topics/BENCHDAY.md:111`

Old:

```text
Change that part. A custom drive
```

New:

```text
Change that part. **If only play or stiffness missed its mark, first enter the measured value and predict again:** the marks are our guesses. A custom drive
```

- **Source:** `library/gears/SECOND.md` 5 (3 of 3).

### 15. Three locked ranges that a healthy joint can miss. `topics/BENCHDAY.md:234`

Stays: `- **This is no test of the prediction.**` Insert above it:

```text
- **Read the holding current twice, once after lifting and once after lowering.** By hand a healthy joint gives up to 15.6 A and down to 11.4 A. The first lies outside the locked range, and that is no fault. The average gives the load.
- **The planned-stop range is probably 8 to 23 mm too long, for the light arm it was made with, and waits for a new run.** Keep the locked file, and lock a new one beside it.
- **A good drive can miss the 18.5 ms line.** By hand it lets go about 18.3 to 20.4 ms after the silence begins, depending on the moment.
```

- **Reason:** friction holds the arm wherever it stops. The simulated computer slows the arm without sending the torque for it. The simulated silence always began at the same tick.
- **Source:** `library/reality/SECOND.md` 1 (3 of 3); `library/code-joint/FIXLIST-REVIEW.md:86`; `library/code-joint/predict.md:9, 37-38`. Card 5 adds the figures for a real arm.

### 16. Two readings outside prove nothing. `topics/BENCHDAY.md:235`

Old:

```text
**Two or more:** an estimate or the simulation is wrong. That happened on 2 of 29, so it is no proof either.
```

New:

```text
**Two or more:** a reason to look for a wrong estimate, not proof of one. It happened on 2 of 29 healthy joints, although the kit prints "WRONG" then.
```

- **Source:** `library/reality/SECOND.md` 6 (2 of 3); `benchday/judge.py`, `verdict`.

### 17. Read every setting back. `COMMISSIONING.md:121`

Stays: `Limits run in our command player on the host, not in the drive.` Card 15 adds to the same line. Insert as a new paragraph after that line:

```text
**Read back every setting at each start, limits and guards included,** and compare it with the saved list. A reset to default settings switches our protections off without a fault. Correct the winding resistance for temperature before you compare it.
```

- **Source:** `library/patches/SECOND.md` 3 (3 of 3); `library/field/SECOND.md` 11 (2 of 3).

### 18. Reset wire on a bare board first. `MEASURE.md:117`

Stays: `- **Steps:** Clamp the motor so that it cannot turn` Insert above it:

```text
- **Try the reset wire on a bare c1 first.** Without a motor no current flows, so this shows only whether the outputs stop switching. If it fails there, that counts. If it passes, repeat the test on the drive you will use: an x1 has another driver chip. The part with a halted program still needs the experienced helper.
```

- **Source:** `library/bench/SECOND.md` 11 (3 of 3); `library/bench/SECOND-3.md`, answer 5. "Only whether the outputs stop" is reasoning.

### 19. Slower than 100 µs is a warning. `MEASURE.md:114`

Old:

```text
- **Limit:** current gone within 1 ms of pulling the processor's reset pin.
```

New:

```text
- **Limit:** current gone within 1 ms of pulling the processor's reset pin. **Over 100 µs: find out why before going on.**
```

- **Source:** CONFLICTS 37. `topics/RESETSTOP.md:166` already asks for 100 µs.

### 20. The regeneration setting protects little. `MEASURE.md:69`

Old:

```text
and `servo.max_regen_power_W` near 0 for a supply that cannot absorb energy.
```

New:

```text
and `servo.max_regen_power_W` near 0 for a supply that cannot absorb energy. Near 0 may help when an arm is lowered slowly, by heating the winding instead. It is unproven and does not protect a hard stop. **Keep the diode and capacitor of step 4,** and size the clamp as if this setting did nothing. Check with a meter, not with `power_W`.
```

- **Source:** `library/followup/regen-limit-COUNT.md` (3 of 3); maker's `docs/guides/electrical-setup.md:96`.

## C. Clearer or more exact

### 21. What "named" means. `topics/BENCHDAY.md:5` and `155`

Old:

```text
among at most three suspects. One unusual gear passed
```

New:

```text
among at most three suspects, or, for a bad drive, by overturning the advice. For the five loose magnets that list is only the kit's default answer to a drive fault. One unusual gear passed
```

Stays: `<!-- end kinds -->` Insert below it, with empty lines around:

```text
The five loose magnets rest on the kit's default list, not on a sign of their own.
```

- **Reason:** the words "64 of 65 were named" must stay, because `tests/test_benchday.py:350` looks for them.
- **Source:** `library/code-studies/benchday.md` 5; `library/code-studies/benchday-REVIEW.md:58-60`.

### 22. A broken coupling makes the arm faster. `topics/BENCHDAY.md:43`

Old:

```text
or up to 3.4 m/s at the hand.
```

New:

```text
or up to 3.4 m/s at the hand, and 4.4 m/s if the coupling has broken.
```

- **Source:** √(2 × 11 J ÷ 0.18 kg·m²) = 11.1 rad/s, × 0.4 m = 4.4 m/s. For the light model arm.

### 23. Recordings can be lost. `topics/BENCHDAY.md:59`

Old:

```text
| Recordings | Saved after every step, also after one that breaks down |
```

New:

```text
| Recordings | Saved after every step, also after most breakdowns. An error in your brake switch function loses that step. Use a new folder for every session: an old one is overwritten |
```

- **Source:** `benchday/hardware.py:55-57`; `library/code-studies/benchday-REVIEW.md` N3 and 2.

### 24. One clock for all sensors. `topics/BENCHDAY.md:65` and `benchday/hardware.py:9`

Old, page:

```text
**with the time each reading was taken**
```

New:

```text
**with the time each reading was taken, on the same clock as the drive link**
```

Old, program comment:

```text
The times may come from any clock, but each must be the time that reading was TAKEN
```

New:

```text
The times must come from the clock of the drive link, and each must be the time that reading was TAKEN
```

- **Reason:** the fits place the sensor readings on the drive's time axis. `hardware.py` is not in the frozen list.
- **Source:** `benchday/fits.py:28-32`; `library/code-studies/benchday-REVIEW.md` N2.

### 25. Keep the supply lead short. `topics/BENCHDAY.md:98`

Stays: `More limits, for supply jumps, slipping and poor fits, are in` Add at the end of that line:

```text
 **Keep the supply lead short and thick.** By hand about 0.06 Ω in the whole path could make a healthy joint look like a noisy supply. The series diode uses up part of the same 0.40 V, so this mark must be set again with the diode fitted.
```

- **Source:** 0.04 Ω × 0.40 ÷ 0.269 = 0.06 Ω; `library/code-studies/benchday-REVIEW.md` N6; `benchday/marks.json:23-24`. The diode's part is reasoning, and its size is unverified.

### 26. Why the inductance fit failed. `topics/BENCHDAY.md:69`

Old:

```text
on 18 of 18 machines, and we did not find out why.
```

New:

```text
on 18 of 18 machines. The likely cause is a wrong term for the drive's delay; a new fit has not been tried.
```

- **Source:** `library/code-studies/benchday.md` 8, upheld. High confidence in the wrong term, medium that it is the whole cause.

### 27. Where the 6 to 7 % came from. `topics/BENCHDAY.md:254`

Old:

```text
was 6 to 7 % too high on two joints | Stated with 8 % |
```

New:

```text
was 6 to 7 % too high on two joints | Stated with 8 %. About 4 of the 6 to 7 % is torque the motor loses at 52 A, so a motor that loses more would need a wider range |
```

- **Source:** 1 ÷ (1 + (52 ÷ 258)²) = 0.961; `library/code-studies/benchday.md` 3. The 258 A is our estimate.

### 28. Four numbers, not three. `topics/BENCHDAY.md:279`

Old:

```text
- **Three of the ten locked numbers.**
```

New:

```text
- **Four of the ten locked numbers.**
```

- **Source:** the kit reads six of the ten (`benchday/judge.py`, `readings`). The other four all start with "frozen".

### 29. What the c1's noise estimate says. `topics/FIRSTJOINT.md:11`

Old:

```text
is 14 to 48 mA per reading, and nobody knows how much of it is slow.
```

New:

```text
is 14 to 48 mA per reading at gain 40. **Below 300 Hz that is about 3 to 10 mA, with a full range of 1 to 13 mA.** Nobody has measured it.
```

- **Source:** `library/blind/c1-noise-COMPARE.md:65`; `library/sensing/noise.md`. Both estimates borrow the same amplifiers, so they count almost as one.

### 30. The force button, for gentle fingers only. `topics/STARTER.md:317` and `MEASURE.md:7`

Old, STARTER:

```text
and you practise wiring, first power-up and recording.
```

New:

```text
and you practise wiring, first power-up and recording. **If gentle fingers are your reason, two of our three reviewers would test one padded force button before the c1,** about $111–130 in parts. We have no approved instructions for that test yet.
```

Old, MEASURE:

```text
**Start with test 4, noise, on a moteus c1.**
```

New:

```text
**Start with test 4, noise, on a moteus c1.** If gentle fingers are your reason, two of our three reviewers would test one padded force button before it.
```

- **Source:** `library/sensing/SECOND.md` 1 (3 of 3 for the test, 2 of 3 for "before the c1"). Prices are library only.

### 31. A heavy motor needs longer than 45 minutes. `MEASURE.md:152`

Old:

```text
| Stopping early. Motor windings can be hotter |
```

New:

```text
| Stopping early. Motor windings can be hotter. **For a heavy motor or a finished joint, 45 minutes do not show the winding's final temperature.** Go on until four time constants have passed, about 80 minutes for a bare M8325s |
```

- **Source:** 1 − e^(−2,700 ÷ 1,214) = 0.89; `library/procedures/motor-heat.md:294, 431`. For the drive board itself, 45 minutes are ample.

### 32. A switch that can break the supply. `MEASURE.md:163`

Old:

```text
| Cut-off switch, 5 A fuse,
```

New:

```text
| Cut-off switch rated to break your supply's direct current, 5 A fuse,
```

- **Source:** `library/bench/safety.md` 16. The switch maker's sheet was not reopened.

### 33. The warning covers the whole calibration. `COMMISSIONING.md:123`

Old:

```text
Its torque-constant routine asks for a motor that can "spin freely"
```

New:

```text
Its whole calibration asks for a motor that can "spin freely"
```

- **Source:** maker's `docs/guides/calibration.md:24` and `lib/python/moteus/moteus_tool.py:1529`, read again.

## Dropped, or left to another proposal

- **BENCHDAY 6, 7, 274 (84 or 105 N·m on the coupling):** card 8. 105 is only where the strongest brake slips; the peak reaches about 165 by hand.
- **BENCHDAY 26 (support the arm, no thread locker):** cards 1 and 11.
- **BENCHDAY 35, 106, 107 as table edits:** the tables come from frozen files. Items 4 and 12 say it outside them.
- **FIRSTJOINT 7, 188, 243; STARTER 303; MEASURE 75, 127 ("lead-acid"):** card 6, together with `record.py` and `noise.py`.
- **COMMISSIONING 106 and 129 (slipped output encoder, middle of two readings):** card 14, edits O and P.
- **COMMISSIONING, read-back as a leg step:** moved to item 17, because it is done at every start.
- **`report.py`, the printed 84 N·m:** card 8, edit B7.
- **`topics/ROBOTPACK.md:11`, the meter line:** it runs from a battery, so check it separately.
- **COMMISSIONING 65, the c1 falling from 20 A:** nobody has traced the cause.
- **MEASURE 93, "no pause over 20 ms":** the line is right.

## Program repairs still open

These need code and a small failing test first, so no text is proposed.

- `benchday/hardware.py`: send the stop order even if the brake switch raises an error, and switch off the drive's ramp limit as rehearsed.
- **A brake coil that stays on when the computer freezes.** One reviewer asks for a switch that opens by itself. Decide it before any arm is raised.
- `steps.py`, `marks.json` and `judge.py`: the 4.3 N·m push, the marks of 3.6 N·m and 18.6 ms, the missing diode, coil circuit and limits. Change them in one batch, with new hidden machines.

## What this page does not cover

- No test was run. After applying, run `test_benchday.py`, `test_first_steps.py`, `test_firstjoint.py`, `test_starter.py`, `test_measurement.py`, `test_commission.py` and `test_documents.py`.
- The makers' brake and switch sheets, prices, firmware versions and stored simulation rows were not reopened for this version.
- The [bench procedures](../procedures/README.md) are not approved for use, and nothing here changes that.
