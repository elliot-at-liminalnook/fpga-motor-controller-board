# Second look: the fault list and the backup study

This page attacks [faults.md](faults.md). Read in full: `faults.py`, `backups.py`, `level1.py`, `more.cpp`, `play.py`, `scoring.py`, `layers.py`, `core.py`, `drives.py`, `image/level1.py`, `boards.py`, `supply.py`, `part.c`, `joint.hpp`, `twin.cpp`. Read in part: `plant.hpp`, `walk.py`, the tests.
Nothing was run. All numbers are our simulation's stored results or hand sums. Nothing was measured on hardware.

## Verdict

- **All eight reported bugs exist in the code.** None is refuted as a code fact.
- **Three of the consequences drawn from them are wrong or unproven** (bugs 1, 3 and 4 below).
- **One serious bug was missed.** Taking away the "supply cut" also takes away the main contactor. So the published "never" and "nothing replaces it" do not follow from the run.
- **One test has the same fault as the list.** It says it tests a stage that ignores "off", and plants value 0.

Words: a *deaf stage* is an output stage that ignores "off". *Duty* is the share of time a transistor is on. The *branch trip* is the overcurrent switch-off of the supply branch, 140 to 180 A. The *main contactor* is the relay that cuts the battery from every branch.

## The eight reported bugs

| # | Reported bug | Code fact | Consequence as reported |
|---|---|---|---|
| 1 | Deaf stage planted with value 0 | **Upheld** | Partly refuted: "22 times longer" and "worse" |
| 2 | "Stopped" with the motor still on | **Upheld** | Upheld. Current is a range, not 14 A |
| 3 | 27 A is only part of the current | **Upheld** | Upheld, about 77 A by hand |
| 4 | Longer fall with the reset lead not shown | **Upheld** | The explanation is refuted |
| 5 | Hot winding heated twice | **Upheld** | Upheld, no published result moves |
| 6 | Same lost orders on every machine | **Upheld** | Upheld, small |
| 7 | One turn off: only the order moves | **Upheld** | Upheld, no published result moves |
| 8 | Two cases are one run | **Upheld** | Upheld, and there are more such cases (N3) |

### 1. Deaf stage never planted: upheld, but the size is wrong

**The fact.** `F()` defaults to 0, `aim()` has no spread to draw from, and `more.cpp:13` sets `keep_on = v != 0`. The stored rows agree: with both boards gone, all 8 machines switch off after 0.15 to 0.38 ms.

**What I refute.** The report expects a push until the reset at 3.4 ms, 22 times longer. For most draws the branch trip should come first.

- Battery current, standing rotor, dead time left out: I = k v² E / (1 + 0.03 k v²), with k = 0.451 / R. Here v is the planted share, E the battery voltage, and 0.03 ohm the supply path.
- At R = 0.0295 ohm and 37.8 V: 140 A is reached at v = 0.52, and 180 A at v = 0.60.
- At 110 C (0.0351 ohm) and 28.8 V: v = 0.67 and 0.77.
- The list draws v from 0.5 to 1. So roughly half to nearly all draws trip.

**Stored evidence from the nearest real case.** "Program frozen at full voltage, own watchdog dead, reset lead broken" also holds a strong voltage that nothing in the drive ends. The branch tripped on **16 of 16** machines after 0.25 to 0.48 ms. The motor was off after **0.50 to 0.77 ms**. That case always uses v = 1, so weaker draws will be slower.

**So expect:** about 0.5 to 1 ms for strong draws, and about 3.5 ms only for draws below the trip. [play.md](play.md) expects 3.5 ms for all and needs the same correction.

**"Direction: worse" is unproven for the distance.** A stage stuck at fixed duties also brakes the arm (bug 4). In the backup study it shortened the fall from 87 to 29 mm.

**The plain relay may not look worse in the table either.** The branch trip belongs to the supply model and stays when the boards are removed. For weaker draws the closed brake holds the arm, and the scorer then says "stopped" (bug 2).

Confidence: high for the fact and the trip evidence, medium for the new times.

### 2. "Stopped" with the motor on: upheld

- `scoring.py:35` accepts a gripping brake while the transistors are on. The backup row without the cut shows it: `held` true, `push_ended_ms` null.
- I followed the planned stop with a deaf stage through `boards.py` and `walk.rules()`. After the stop wire opens, the drive answers "stopped", so no reset is asked for. The branch rule needs 20 A of unexplained current for 20 ms, far more than this fault draws. The watcher's report is ignored because the board opened the wire itself.
- A healthy planned stop gives the board the same readings, and the stored healthy stop shows no reset. That raises my confidence to high.
- **Correction:** 14.1 A assumes the motor alone carries the level arm. After a stop, brake and motor share the load, and the motor may also pull towards its last order. The current can lie anywhere from about 0 to the 30 A peak seen in the stored planned stop. At 30 A the heat is 1.5 x 0.0295 x 30² = 40 W, not 8.8 W.

### 3. 27 A is not the whole current: upheld

- `iq_a` is the torque part only, in the rotor's own frame (`twin.cpp`, `truth`). The duties freeze because `apply()` returns early.
- My sum agrees: 3.11 V minus at most 0.84 V of dead time, over 0.0295 ohm, is 77 A. Then the d current is sqrt(77² - 27²) = 72 A.
- **Missing in the report:** the vector stands still, so the heat is uneven. In the worst position one winding phase carries the full 77 A all the time: 77² x 0.0295 = 175 W, against 87 W for the average phase.
- "For ever" is also an extension. The run ends 0.45 s after the fault.

### 4. The hidden fall: upheld. The reason given is refuted

**The fact.** With the reset lead the hand moved 86.7 mm, without it 28.6 mm. The page does not show it.

**The reason is not that +0.15 "lifts".** The planted voltage turns with the rotor only while the program is on. The program gave up within about 0.4 ms. From then on the duties are frozen, and a frozen vector has no lifting or lowering sign for a turning rotor. It acts like a shorted winding, which brakes.

By hand, at 4.69 rad/s:
- Motor speed 70.4 rad/s. Motor voltage 0.0817 / 1.5 x 70.4 = 3.83 V a phase.
- Electrical speed 1407 rad/s, so the coil adds 1407 x 9.9 uH = 0.0139 ohm. Impedance squared: 0.0295² + 0.0139² = 0.00106 ohm².
- Braking power 1.5 x 3.83² x 0.0295 / 0.00106 = 610 W. That is 8.7 N.m at the motor and 130 N.m at the joint.
- Moving inertia 0.18 + 5.69e-4 x 225 = 0.308 kg m². Slowing down: (130 - 17) / 0.308 = 367 rad/s². Stop in 13 ms and about 12 mm.
- The braking fades at low speed, so the real figure is larger. The stored 28.6 mm fits.

**So the sign test in the report should change little.** I expect -0.15 to give a similar gap, because the sign acts only in the first 0.4 ms. The report's "-3.11 V drives the arm down below 3.8 rad/s" holds only while the voltage turns with the rotor.

**What this means for design:** letting go before the brake grips costs distance, whatever the voltage did. This is one nominal machine at one moment. Confidence: medium.

### 5 to 8, short

- **5, hot winding.** `data.hot()` puts the hot resistance into `r_ohm`, and the plant starts at 25 C. `heat_params()` multiplies again. 0.0477 against 0.0358 ohm for a 110 C machine is right.
- **6, lost orders.** `default_rng(79)` is fixed. Averaged over the whole range of loss shares I get 0.21 expected stops in 16, for ten lost orders in a row. The report has 0.14 for the actual draws. Both say "probably none".
- **7, one turn off.** `Drive.report()` is not shifted. The maker's default for `fault_position_error` is "not a number", which means off (`fw/bldc_servo_structs.h:574`). Our joint sets 0.5 turn, and that ends the fault in 1.3 to 2.3 ms.
- **8, twin cases.** A frozen program never writes "off". Value 1 would not change that.

## What the first reader missed

### N1. "Supply cut" taken away also removes the main contactor

- **Where:** `backups.py:14` uses `off=('cut',)`. `boards.py:143` then sets **both** `c.branch` and `c.contactor` back to on, at every step.
- **Why it matters:** the design has one more layer. `walk.rules()` drops the contactor when current still flows 1 ms after the cut, and it opens 12 ms later (`limits.json`, `contactor_ms`). [STOPBOARD](../../topics/STOPBOARD.md) rule 4 says the same.
- **Stored proof:** the row without the cut logs "branch switch did not open" at 13.5 ms. That line is the one that orders the contactor off. The order was overwritten.
- **By hand, with a branch switch that really sticks:** cut ordered at 12.5 ms, noticed at 13.5 ms, contactor open at 25.5 ms. The capacitors need about 17 ms more, as in the row with the cut (12.5 to 29.5 ms). Motor off after about **43 ms, not never**.
- **Would the board see it?** 262 W at 37.8 V is about 7 A from the battery. The rule needs 0.5 A.
- **Published result that moves:** [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), "**never**" and "nothing replaces it". The contactor does, at the price of stopping every joint.
- **Also affected:** the "supply cut" row of the layer table, which uses the same switch. It showed 0 changes, so its count stays.
- **What it should do:** use `supply / switch_stuck`, and a separate row without the contactor.
- **Confidence:** high for the code, medium for 43 ms.

### N2. A Revision E test for the deaf stage also plants value 0

- **Where:** `tests/test_reveinjoint.py:170`, `Fault('x', .19, 'drive', 'stage_ignores_off')`. Its drive class takes the fault from the same `Faults.inject`, so 0 again means "healthy".
- **Why it still passes, by reading:** two of its three variants never switch off by themselves. The board's reset ends the push there, deaf stage or not.
- **Result:** the test's name and text claim something it does not check.
- **Confidence:** high that 0 is planted. Medium for why it passes.

### N3. Seven "broken part" cases are the healthy planned stop, played again

These rows have the same distance moved on all 16 machines, to the last stored digit:
output stage ignores off, reset lead broken, watcher limits far too large, branch switch stuck closed, joint force sensor frozen, joint force sensor dead, health wire stuck healthy.

- That is 7 x 16 = 112 of the 464 "planned stop" runs, and of the 444 that "still worked".
- "Stop wire stuck at run" differs by less than 0.003 mm.
- The page says that several dead parts "stay silent until they are needed". It does not say that these runs carry no information about distance.
- **What it should do:** count them apart, as "part not needed in this stop".
- Only the first is a planting mistake. The others are planted, or act only on parts the stop does not use. **Confidence:** high.

### N4. A "crashed" drive goes on sending health pulses

- **Where:** `cases/level1.py:47` stops the transistors, not the program. `image/level1.py` then counts the program's pulses without asking whether the drive was reset.
- **Stored proof:** "drive crashes in motion" ends the output within 0.23 ms, but the health wire goes quiet after 0.25 to **8.9 ms**. A chip in reset is silent at once, and the timer needs 0.17 to 0.29 ms.
- **Direction:** the published row is too harsh. [drives.md](drives.md) found the same on its own. **Confidence:** high.

### N5. "Stuck near its end" tests only the top end

- `faults.py:55` draws 3500 to 4095 of 4096. A reading stuck near 0 is never planted, and only phase A is used.
- The rule should be symmetric, so I expect no change. The name promises more than is tested. **Confidence:** high for the code.

## Ranked list: worth fixing

| Rank | Fix | Why this place |
|---|---|---|
| 1 | Plant the deaf stage with value 1 in the list **and** in the Revision E test. Refuse value 0 (bug 1, N2) | One line each. Three fault rows and two layer faults are empty today |
| 2 | Do not remove the contactor with the supply cut. Correct "never" and "nothing replaces it" (N1) | A published safety claim is wrong for our own design |
| 3 | New outcome "held by the brake, motor still on" (bug 2) | Without it, fix 1 will still print "stopped" |
| 4 | Show the distance beside "motor lets go" (bug 4) | The fastest let-go fell three times further |
| 5 | Report the whole current (bug 3) | 27 A becomes about 77 A |
| 6 | Stop the program when the drive is reset or crashes (N4) | A published row is too harsh |
| 7 | Count the seven "not needed" cases apart (N3), drop the twin (bug 8) | The 444 of 464 looks stronger than it is |
| 8 | Seed lost orders by machine, shift the answer too, heat the winding once, add the low end (bugs 5, 6, 7, N5) | Right to fix, no published result should move |

## Experiment cards

**A. Real deaf stage.**
- Question: what ends the push, and when?
- Why: the first reader and I disagree, 3.4 ms against mostly under 1 ms.
- Method: value 1 in the list, the two affected cases, 16 machines, then the layer table.
- By hand: the branch trips on more than half of the strong draws, and the motor is off 0.5 to 1 ms after the fault. The rest end at the reset, about 3.5 ms.
- Would change our minds: few trips, or most pushes lasting to the reset.
- Load: heavy. Priority: high.

**B. A branch switch that sticks.**
- Question: does the main contactor end the push?
- Why: the page says nothing can.
- Method: the first backup row, with `switch_stuck` instead of `off=('cut',)`.
- By hand: motor off at about 43 ms.
- Would change our minds: motor still on after 100 ms.
- Load: light. Priority: high.

**C. Both signs.**
- Question: does the reset lead lengthen the fall for -0.15 too?
- Why: it decides between the two explanations in bug 4.
- Method: the "reset lead" rows with +0.15 and -0.15, lowering and raising.
- By hand: when lowering, both signs show a similar gap, near 87 against 29 mm.
- Would change our minds: no gap for -0.15.
- Load: light. Priority: medium.

## Not checked

- The maker's compiled firmware (level 0).
- Whether a real gate driver would switch off earlier than the model's 5 V as the supply collapses. That would shorten every "17 ms after the cut".
- The stored rows of every case. I opened those named here.
