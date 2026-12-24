# Code review: studies/benchday

**The bench day reviewed here is a proposal. It is not an approved procedure, also after the listed repairs.**

Written 2026-12-23 by a desk reviewer. Reading, `grep` in stored results and hand sums only. No code was run. Every project number here is simulation, not measurement.

- **Read completely:** the Python, C++ and shell files and `marks.json` of `independent/commercial/studies/benchday/`, except a few long lines of `report.py`. The stored result rows were searched, not read through.
- **Read in part:** `tests/test_benchday.py`, `joint/core.py`, `core.cpp`, `drives.py`, `host.py`, `image/level1.py`, `outside/data.py`, `brake.py`, `sensors.py`, `bench/plant.hpp`, and the maker's `bldc_servo_control.h`.
- **State reviewed:** the third round, 140 machines, `results/confirmation.json` of 17:12, and the [bench-day page](../../topics/BENCHDAY.md) of 17:13. Paths below are relative to `independent/commercial/`.

## Verdict

**The main results stand.** We found no wrong unit, no wrong gear side and no wrong sign in the fits that decide the verdict. Machines, rules and scoring are kept apart properly.

**Two things matter before real hardware.** The kit takes "where the arm rests" as "hanging straight down", which the simulation always makes true. And if the brake switch itself throws an error, the last stop order to the drive is not sent.

**One published explanation is mostly wrong.** Brake torque read 6 to 7 % high in round two. About 4 % of that is torque the motor loses at 52 A, not a weaker brake surviving a short push.

| # | Suspected bug | Moves a published number? | Confidence |
|---|---|---|---|
| 1 | Arm's rest position is taken as exactly hanging | No in simulation. On a bench up to about 6 % on the weighed-arm check | high for the gap, medium for the size |
| 2 | An error in the brake switch blocks the last stop order | No, hardware only | high |
| 3 | Brake torque ignores torque loss at high current | Yes, about 4 % on brake torque, and one explanation | high |
| 4 | One drive trip in the last step is not reported, and the rule counts wrongly | No trip occurred in round three | high |
| 5 | "Loose magnet named" is the default answer to any fault | Yes, the meaning of 10 of 10 | high |
| 6 | A gear with almost no play can never pass | None in this round | high |
| 7 | Slow brakes near 60 ms are read from the program's own step | Yes, two values | medium |
| 8 | Failed inductance fit uses the wrong shape for the delay | Would explain a failure the page calls unexplained | high for the shape, medium for the cause |

**Words.** *Play:* free movement before the gear teeth touch. *Flange:* the torque sensor between gear and arm. *Torque loss at high current:* the iron fills up with magnetism, so each extra ampere gives a little less torque.

## Suspected bugs

### 1. The arm's rest position is taken as exactly hanging

- **Where:** `kit.py:65` stores the median angle of step 0 as zero. `fits.py:80` then fits the flange with `sin(q)` and a constant, with no `cos(q)` term. `steps.py:49` uses the same zero for its gravity push.
- **Why the rehearsal cannot see it:** `rig.py:17` and `:72` start every machine at exactly -90 degrees.
- **On a bench:**
  - The brake is closed in step 0. It holds the arm wherever it was left.
  - Even with the brake open, gear friction of 0.61 N·m holds the arm up to asin(0.61 / 17.28) = 0.035 rad = 2 degrees off.
  - Step 0 accepts up to 2 N·m on the flange (`kit.py:96`). That is asin(2 / 17.28) = 0.116 rad = 6.6 degrees.
- **Hand example.** The true torque is G sin(q + d), where d is the offset. The missing part is G sin(d) cos(q).
  - Over the slow stroke, -0.35 to 1.2 rad, five evenly spaced points give cos(q) ≈ 0.93 - 0.42 sin(q).
  - So the fitted arm weight is G (cos d - 0.42 sin d).
  - d = 0.035: 1.5 % low. d = 0.116: 5.6 % low. d = -0.116: 4.2 % high.
- **What it does to the verdict:** the flange must weigh the arm within 6 %, range included. A good flange at 0.944 ± 0.021 gets "cannot tell", and the drive's torque moves with it.
- **What it should do:** fit a `cos(q)` term as well, or find zero from slow moves that approach the bottom from both sides. The fit already returns a constant, `flange_zero`. Comparing it with the flange reading of step 0 would be a cheap alarm.
- **Published numbers:** none move. "Flange against the weighed arm, middle error 0.8 %" is a best case.

### 2. An error in the brake switch blocks the last stop order

- **Where:** `hardware.py:55-57`. The `finally` line calls `self.coil(False)` first and sends the stop second.
- **What it does:** if `coil` raises an error, for example because a USB relay was unplugged, the stop is never sent. The recorded rows of that step are lost too, because `return` is not reached.
- **Hand example:** the relay fails while the arm is 60 degrees up. The first error is caught at line 54. The second, inside `finally`, is not. The drive then depends only on its own 20 ms permission time.
- **What it should do:** send the stop first, or guard each action on its own, and return the rows in every case.
- **Why the tests miss it:** they make the sensor function fail, not the coil function.
- **Published numbers:** none. This is about the first real day.

### 3. Brake torque ignores the motor's torque loss at high current

- **Where:** `fits.py:101` and `:109`. Torque is taken as torque per ampere times current.
- **What the model does:** `bench/plant.hpp:126` weakens the magnets' effect by 1 / (1 + (i / 258)²). The 258 A is an estimate (`joint/outside/data.py`).
- **Hand example,** the two wrong machines of round two:

| | 7015 | 7080 |
|---|---:|---:|
| Stated brake torque, N·m | 4.153 | 4.250 |
| Fitted torque per ampere, N·m/A | 0.07949 | 0.08197 |
| So the current was, A | 52.25 | 51.85 |
| Loss factor | 0.961 | 0.961 |
| True torque per ampere, N·m/A | 0.07909 | 0.08156 |
| True motor torque, N·m | 3.97 | 4.06 |
| Brake plus gear friction at the motor, N·m | 3.89 + 0.04 | 4.00 + 0.03 |

- **So the push exceeded what held it by about 1 %, not 6 to 7 %.** The comment at `fits.py:109` ("held for that long by a brake 6 to 7 % weaker") names the wrong cause.
- **Why it matters:** the page now covers this with a range of 8 %. That works for our guessed 258 A. A motor that loses 12 % at 52 A would have its brake stated about 12 % too strong, and the kit has no other instrument there: the flange does not carry the brake test.
- **What it should do:** correct for the loss where it is known. Otherwise state the current next to the torque, and say that torque at 52 A was not measured.
- **Published numbers:** "brake torque it held" would drop by about 4 %. The review table row "6 to 7 % too high" needs the new reason.
- **Still unexplained:** machine 8057 slipped at 2.91 N·m and was stated as 3.32. At 40 A the same sum gives 3.23 N·m. Its winding was at 29 °C, so a hot magnet is not the reason. The page counts this miss and does not explain it.

### 4. One drive trip in the last step is not reported

- **Where:** `judge.py:131`, `:144` and `:155-159`.
- **Two mistakes:**
  - The list of tripped readings is used for one rule and then thrown away. It is not in the verdict, the stored result or the printed words.
  - The rule says "two or more of the six readings". There are five recordings (`record.py:28`). A drive fault counts in only three of them: hold, plan and full. The other two are meant to end with the drive off.
- **Hand example:** a drive that trips every time the battery refuses energy gives one trip of three. If the peak voltage is in range, the kit prints "The advice to buy stands so far". `test_what_overturns_the_advice` fixes this answer for one trip in "hold".
- **What it should do:** store and print every trip, and never print "stands" beside one. State the rule as "of the three readings in which the drive should keep working".
- **Published numbers:** none move. We searched the 40 stored folders with readings: no drive fault after 0.06 s in hold, plan or full. The text of the rule (`marks.json`, page) should change.

### 5. "Loose magnet named" is the default answer to any fault

- **Where:** `judge.py:92` and `player.py:46`.
- **What it does:** any slow, fast, close or grip step that ends early gets the same three suspects: loose magnet, slipping coupling, other form. The player keeps only the word "fault". The drive's fault number is in the recording and is not used.
- **Proof in the stored rows:** all 10 loose-magnet machines of round three show exactly one sign, "step slow ended: fault" or "step fast ended: fault". Couplings 8063 and 8135 were also named only through the default list ("apart").
- **A fault does not point at the magnet:** four weak-magnet machines (8011, 8016, 8076, 8082) also ended the quick strokes with "fault". There a second sign named the right part.
- **The same default was wrong twice:** weak brakes 8045 and 8057 got these three names.
- **Swapped leads are similar:** any early end of the first move names them first. All five ended with "behind".
- **What it means:** any unknown drive fault would be called "loose magnet" first. The table's 5 of 5 and 5 of 5 prove that the day stops, not that the kit knows why.
- **Hand count:** of the 64 large faults "named", 5 magnets and 2 couplings rest on the default list. So 57 of 65 were named by a sign that points at them.
- **What it should do:** put the fault number into the reason, and score "named by its own sign" apart from "in the default list".

### 6. A gear with almost no play can never pass

- **Where:** `kit.py:19` with `marks.json`, play from 0 to 0.032 rad.
- **What it does:** the whole range must be inside. The range is never narrower than ± 0.0015 rad (`fits.py:19`).
- **Hand example:** a very good gear with 1.0 mrad gives -0.5 to 2.5 mrad. The lower end is below 0, so the mark is "cannot tell", for ever. The advice then says "repeat the step".
- **What it should do:** use no lower limit for a quantity where less is better.
- **Published numbers:** none. The healthy machines start at 2 mrad, and none of the 30 failed here.

### 7. Slow brakes near 60 ms are read from the program's own step

- **Where:** `steps.py:85` orders speed zero 60 ms after the coil goes off. `fits.py:120` takes the first moment at which the worked-out brake torque passes 2 N·m.
- **What seems to happen:** the motor's push flips from +1.2 to -1.2 N·m at 60 ms. Current shows this at once, speed about 1.8 ms later. In between, the sum "push minus acceleration" dips by up to 2.4 N·m. A brake that reaches 2 N·m in that gap is seen only when the dip ends.
- **Evidence:** two different brakes gave the same reading.

| Machine | True, ms | Read, ms |
|---|---:|---:|
| 8061 | 60.3 | 62.65 |
| 8107 | 59.4 | 62.68 |
| 8068 | 51.0 | 51.13 |

- **What it should do:** ignore crossings within about 5 ms of a step in the order, or keep the order steady while watching.
- **Published numbers:** the two brake delays outside their range. Both were far over the 30.2 ms mark, so no verdict changes.
- **Confidence:** medium. The equal readings are strong evidence, but we did not replay the recordings.

### 8. The failed inductance fit uses the wrong shape for the delay

- **Where:** `inductance.py:19`, the column `-w * |w|`.
- **What it should be:** the voltage is applied a little later than it was worked out, and the rotor turns by (speed x delay) meanwhile. This mixes the magnets' voltage, which also grows with speed, into the reading. The product is speed squared. It has the **same** sign in both directions.
- **What the code has:** speed times its own size. That **changes** sign with direction, so it cannot take up the delay. The rest lands in "speed x current", which is where inductance is read.
- **Hand size,** at 1000 electrical rad/s and 10 A, with an assumed delay of 1.5 periods of 20 kHz = 75 µs:
  - Inductance: 1000 x 9.9 µH x 10 A = 0.10 V.
  - Delay: 75 µs x 0.00277 V·s x 1000² = 0.21 V.
  - So the forgotten part is twice as large as the wanted one.
- **It fits the failure:** all 18 machines read 1.6 to 2.4 times too high, never too low.
- **Also missing:** a term that grows with plain speed, for an angle set-up error. The simulated error has a spread of 0.05 rad. At this speed that is 0.05 x 0.00277 x 1000 = 0.14 V.
- **Published statement that could change:** "we did not find out why".
- **Confidence:** high that the column has the wrong symmetry, medium that this is the whole cause. We found no delay correction in the maker's voltage step (`bldc_servo_control.h:912`), but did not trace the whole path.

## Hidden assumptions

- **The drive's voltmeter is taken as true.**
  - Torque per ampere comes from power divided by speed and current. If the drive reads 10 % too much voltage, torque per ampere also reads 10 % high.
  - Example: healthy magnets of 0.080 read 0.088, above the mark of 0.0865. The kit then blames the magnets.
  - A multimeter reading typed in at step 0 would settle it. This kind of fault was never planted. The real accuracy of the drive's voltage reading is unverified.
- **"Drive misreads its current" is really "power divided by speed is off".** A voltage error and a current error give the same drive number. Only torque per ampere tells them apart.
- **The relay's own drop-out time counts as brake delay.** `hardware.py:48` marks the coil as off when the order is given. The comment at `fits.py:17` says to check with the coil's voltage. The page does not.
- **The weighing error never exceeds its stated range.** `rig.py:93` cuts the scatter off at exactly the ± 1.5 % that is stated.
- **Hidden and expected parts come from the same guesses.** The page says so. It means that "29 of 30 healthy passed" tests the method, not the marks.
- **The five last readings share their random numbers.** Each starts the same simulated joint again with the same seeds (`rig.py:105`). They are not five independent looks at noise.
- **Exchange step.** The hanging steps run at 0.1 ms, twice the joint's usual step (`rig.py:17`). The file says so and names the cost, 0.15 mm in 103.

## What is right, and how we checked

- **Torque per ampere.** 1.5 x pole pairs x flux, with electrical speed = pole pairs x motor speed. Power balance by hand agrees (`fits.py:70`).
- **Rotor inertia side.** The fit runs at the joint and divides by ratio squared, 225 (`fits.py:78`). Correct.
- **Brake torque during closing.** Push minus flange/ratio minus inertia minus friction/ratio. Every term is at the motor (`fits.py:120`).
- **The smoothed supply value.** The maker's filter uses 2 / rate, which is 0.5 s. `FILT_S` is 0.5 s. The voltage register does give the raw value (`moteus_controller.cc:982`).
- **A planted current error** leaves torque per ampere alone and shows fully in the drive number: 8036 has 1.114 planted and 1.132 ± 0.037 read.
- **Swing-back speed.** 11.0 J into 0.18 + 0.128 kg·m² is 8.5 rad/s, 3.4 m/s at the hand. If the coupling breaks, the rotor no longer helps: 11.1 rad/s, 4.4 m/s. The page gives only the first.
- **Planted faults.** Coupling, extra spring, extra friction and swapped leads act on the right side with the right sign.
- **Blindness.** The kit's process gets a number only. A checksum test compares rules and machines with the frozen list. The brake truth for scoring is written after the last step.
- **Error limits.** 0 of 5 allows 1 - 0.05^(1/5) = 45 %. Correct, one-sided.
- **Honest scoring.** Drives that ignore silence are now counted among lifted arms, and slight faults have their own table.

## Test proposals

| Bug | Test, described only | Expected by hand | Load |
|---|---|---|---|
| 1 | Made-up strokes with the arm's zero shifted by 0.035 and 0.116 rad | Today 1.5 % and 5.6 % low. With a cosine term under 0.3 % | light |
| 1 | Hidden healthy machines that start up to 6 degrees off | Today some "cannot tell" on flange or drive | heavy |
| 2 | Made-up drive with a coil function that raises an error, first once, then always | Last message is a stop, and rows come back | light |
| 3 | Made-up brake test at 52 A with 4 % torque loss | Stated value within 1 % after correction, 4 % high today | light |
| 3 | Read recording 8057 again: where does the shaft start to move? | Slip near 36 A if the brake value is right | light |
| 4 | Verdict with one trip in "full" and all parts passed | The trip is printed, and "stands" is not | light |
| 5 | A step that ends with an unrelated fault number | The number is shown, and "loose magnet" is not first | light |
| 6 | Play of 0.001 ± 0.0015 rad | PASS | light |
| 7 | Made-up closing with the brake at 55, 58, 60, 62 and 65 ms | Each read within 1.5 ms. Today 59 to 62 bunch near 62.7 | light |
| 8 | Refit the 18 stored machines with speed squared and plain speed as columns | Between 9 and 12 µH if the delay is the cause. Still near 20 would refute this review | light |

## Order of work

1. Bug 2, before anyone connects a drive. It is a change of one line and one test.
2. Bug 1, before the first weighed arm.
3. Bugs 4 and 5, because they decide what a reader believes.
4. Bug 3, with the page's explanation.
5. Bugs 6, 7 and 8.

Any rule change after the third round needs new machines before new blind results are claimed.
