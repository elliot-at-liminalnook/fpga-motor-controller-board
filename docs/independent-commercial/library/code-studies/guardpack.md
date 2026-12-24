# Code review of `studies/guardpack`

Desk review, 2026-12-23. Nothing was run. The reviewer read the code, did the sums by hand, and counted saved result rows with text search.
Every project number here is simulation or an estimate. The page under review is [GUARDPACK.md](../../topics/GUARDPACK.md).

## Verdict

**The bench and its units hold up, but one of the four drive checks is switched off by its own limit on the heavy joint.**
The angle-jump check cannot see any slip of half an electrical turn or less there. The saved rows agree: it fired in 0 of 2,300 heavy-joint runs.

**So the headline blind spot is partly made by our code.** A sudden 46° slip is about twice the size a well-written jump check would need, even at rest. The page treats the miss as a limit of the winding check and does not mention this.

**The 53 mm for a frozen drive is not the worst moment.** By hand, a freeze about 40 ms later in the same move goes roughly 10 to 25 mm further.

No wrong gear side, sign error or unit error was found. The main buying advice does not change.

Terms: a **slip** is the angle sensor jumping to a wrong value and staying wrong. **Electrical degrees** are shaft degrees times 20 on the M8325s. **Dry** runs are those where checks should only take notes.

Paths below are under `independent/commercial/studies/`. "Rows" are the saved runs in `independent/commercial/build/guardpack/`.

## Suspected bugs

### 1. The jump limit grew past the largest possible slip

- **Where:** `guardpack/sim.py:59` (`check_speed=2.5 * vmax * N`), used in `guardpack/snap/guard/drivecheck.c:11`.
- **What it does:** a reading is "too far" only if it differs from the last good one by more than `(n + 1) x max_speed x dt + 0.02` rad. The room widens each step. Ten misses in a row are needed.
- **Hand example, heavy joint:** max_speed = 2.5 x 12 x 15 = 450 rad/s. dt = 1/20,000 s = 50 us. One step adds 0.0225 rad. The tenth step needs a gap above 10 x 0.0225 + 0.02 = **0.245 rad**, which is 281 electrical degrees.
- **Why that is blind:** the worst slip, 180 electrical degrees, is 3.14 / 20 = 0.157 rad. The room passes it at step 7, and the count returns to zero.
- **How it got there:** on GUARD's 8:1 joint with 7 pole pairs at 15,000 checks a second, the same sum is 10 x 130 x 66.7 us + 0.02 = 0.107 rad, or 43 electrical degrees. The check worked there. The new gear, speed and pole count disabled it, and nothing reported that.

| Joint in this study | Smallest slip ten steps can catch, joint at rest | 180° slip is | Rows, 180° slip, moteus |
|---|---:|---:|---|
| Heavy, M8325s | 0.245 rad (281°) | 0.157 rad | jump check 0 of 30 |
| Arm shoulder, M8325s | 0.114 rad (130°) | 0.157 rad | jump check 12 of 12 |
| Arm elbow, be8108 | 0.151 rad (182°) | 0.150 rad | jump check 0 of 12 |

- **What it should do:** keep its limit below the smallest slip that matters, and refuse a set-up where it cannot.
- **Results affected:** GUARDPACK's "four tests we add" is three working tests on the heavy joint. The 90° and 180° rows would be noticed in about 0.5 ms plus card time, not by the winding check after 2 ms.
- **Confidence:** high. Code, arithmetic and rows agree.

### 2. The jump check does not do what its own comment says

- **Where:** `drivecheck.c:10-12`.
- **What it does:** the comment says the last good angle is carried on at the last good speed. The code compares with the old angle and never adds the movement. The room must therefore cover full speed, which causes bug 1.
- **Second effect:** a slip smaller than the first step's room is taken as motion. For 46°, 0.04 rad is below 0.0425 rad. The speed estimate then jumps by 0.0628 x 0.04 rad / 50 us = 50 rad/s.
- **What it should do:** compare with `good + speed x elapsed time`, with room only for acceleration and noise.
- **Hand example of the gain:** the fastest gear untwisting allowed in `counting.py` is 1,224 rad/s² at the joint, so 18,360 rad/s² at the rotor. Over ten steps (0.5 ms) that moves the rotor 0.0023 rad. Lag in the 200 Hz speed estimate adds about 18,360 x 0.0008 s x 0.0005 s = 0.007 rad. A room of 0.02 to 0.025 rad covers both. A 46° slip is 0.040 rad.
- **Results affected:** the headline "24 of 263 below 2 rad/s", the slow-move result "0 of 96", and the holding rows for 46° and larger slips. All would move towards "caught". A 23° slip (0.02 rad) would stay hidden.
- **Limits of this claim:** it covers sudden slips only. A slip that creeps in, or was there at power-up, stays invisible at rest. The false-stop cost has not been counted.
- **Confidence:** high that code and comment differ. Medium on the size of the gain.

### 3. The old limit's catches at rest come from a false speed, and the table hides that they are at rest

- **Where:** `drivecheck.c:12`, then the "old / new" table built in `guardpack/tables.py` (`cell`).
- **What it does:** the 50 rad/s false speed looks like 50 x 20 x 0.00277 = 2.8 V of missing magnet voltage. After the 150 Hz filter about 0.9 V is left. The old room at rest is about 0.54 V (0.415 V plus 0.3 x 0.029 ohm x 14 A). The new room is over 1.5 V.
- **Check against rows:** the old limit caught 5 of 6 holding slips of 46°, all at 2.0 to 2.2 ms. `hand.py` says it needs 0.8 rad/s of real speed, so the winding mismatch cannot explain them.
- **Also hidden:** the moteus column "of 6" is the six holding runs and nothing else. The old limit stops all 24 healthy moving runs, so only holding ones qualify. The page does not say so.
- **Results affected:** the row "slips 46°: 5 / 0". The count is right. The reading "the old winding check sees slips at rest" is not.
- **Confidence:** high on the six holding runs. Medium-high on the cause.

### 4. The frozen-drive distance is measured past the end of the path, at two chosen moments

- **Where:** the score is `guard/study.py:162`. The moments are `WHEN` in `guardpack/sim.py` (0.28 and 0.36 s, plus up to 8 ms).
- **What it does:** for the heavy joint, only travel beyond the end of the planned path counts. A runaway along the path scores 0.
- **Example from the rows:** in all six freezes at 0.28 s while lowering, the score is 0 mm. The hand still went 36 to 56 mm further than in a planned pause.
- **Same thing at 0.36 s:** the published 53 mm is one run whose hand went **116 mm** further than a planned pause. On the arm, a frozen shoulder scores 35 mm and went 141 mm further.
- **The code already computes this** (`extra_mm`), and `tables.py` stores it. The page leaves it out. It is a fair measure only when the stop comes at once, as it does for a freeze.
- **The worst moment was not tried.** Hand estimate, 20 ms brake, slowing at 79 rad/s² (fitted to one saved run):

| Freeze at | Speed, rad/s | Travel to standstill, mm | Path left, mm | Past the end, mm |
|---:|---:|---:|---:|---:|
| 0.366 s (tested) | 6.1 | 200 | 160 | 40 |
| 0.39 s | 5.4 | 168 | 105 | 63 |
| 0.40 s | 4.9 | 150 | 84 | 66 |
| 0.42 s | 3.8 | 107 | 50 | 57 |

- **Results affected:** 53 mm, and probably the 71 to 106 mm for slower brakes. Both would rise. RECOMMENDATION.md and PACKAGE.md quote them.
- **Confidence:** high on what the score leaves out. Medium on "10 to 25 mm more", since the estimate uses one fitted slowing rate.

### 5. Dry runs are not dry after the drive's own fault

- **Where:** `guardpack/snap/guard/joint.hpp`, the `own_shorts` line after `api->step`. `guardpack/prepare.py` guards our checks with `!dry` but not this line.
- **What it does:** when the maker's program faults, our added code shorts the windings for 60 ms and pulls the fault wire. All note-taking inside the drive stops at that moment. `study.py` says nothing outside the drive's own program acts.
- **Example from the rows:** Revision E, 180° slip while lowering. Its own fault came at 0.19 ms, the switches went off at 60.24 ms, and every one of our checks is blank. That blank means "not asked", not "missed".
- **Linked problem:** `all_new` in `tables.py:35` includes the fault wire. So "every new check together" can also count the maker's own fault as ours.
- **What it should do:** let the drive do what it does as sold, and keep the note-takers running or mark them as cut off.
- **Results affected:** "who notices what". One such claim was already corrected on the page (the 18 elbow runs). No other published row was found to be wrong because of this.
- **Confidence:** high on the behaviour. Low that another published number moves.

### 6. Lift and sideways moves share one "random" moment

- **Where:** `guardpack/study.py:21` seeds with the length of the motion's name. `again.py` (`score`) does the same.
- **What it does:** "lift" and "move" both have four letters. On the heavy joint they also share the time 0.34 s, so they get the same offset.
- **Example from the rows:** in `score`, machine 0 is hit at 2.06 rad/s in the lift and 2.01 in the sideways move. Machine 3: 2.94 and 2.93. Eight machines times five moving motions is 40 runs, but only 32 separate moments. Holds use one fixed moment.
- **Results affected:** no average shifts in a known direction. The runs are less independent than the count suggests.
- **Confidence:** high. Small effect.

### 7. The false-stop count runs the checks at other settings

- **Where:** `guardpack/counting.py` (`CHANGES`) leaves two values of `guardpack/snap/duty.cpp` alone.
- **Jump check rate:** 15 kHz in the count, 20 kHz in the fault runs. Ten steps then allow 0.145 rad on the shoulder instead of 0.114. For steady fast turning the slower rate is the stricter one (488 against 588 rad/s at the first step). So the error can go either way.
- **Order time-out:** 20 ms in the count, 50 ms in `sim.py` (`timeout_s`, `coast_s`). Host pauses longer than 20 ms are therefore handled differently.
- **Results affected:** "0 stops from the jump check" and the card's law rule. Direction unknown. The three counted pauses came from wire noise and do not depend on this.
- **Confidence:** high on the mismatch, low on its effect.

## Hidden assumptions

- **Slips are instant steps.** That makes bug 2 matter. Real sensor slips may creep.
- **To-and-fro faults last 2.5 ms each way** (50 readings). The winding check needs 2 ms in a row, so the fault is just long enough to be seen. A 1 ms flicker was not tried.
- **Current faults always hit the first phase.**
- **Slip direction follows machine number,** odd one way and even the other, in the main tables. The speed runs use both.
- **The brake goes from nothing to full torque in one step** at the stated time.
- **The card assumes the brake grips after 30 ms.** With the 32 ms brake it would remove torque 2 ms early for a drive that still works. The frozen-drive table is unaffected, because that drive is already off.
- **Motor warmth and motor load are drawn separately** in the false-stop count. A hard-working joint is not hotter in the model.
- **`hand.py` leaves out the transistors' 5 milliohm.** By hand the resistance limit is then 6.1 times instead of 6.0. This is harmless.
- **Energy balance is computed but not read.** `arm.cpp` reports three energy errors per run. Neither guardpack nor its test file looks at them.

## Right, and checked

- **Winding room.** Code: 1.5 V + 0.1 x speed voltage + 0.25 x 1.2 x R x I. `hand.py` has the same formula.
- **46° slip limit.** (1.5 + 0.1) V / 0.00277 / (0.779 - 0.1) / 300 = 2.8 rad/s at the joint. This matches the page.
- **Maker's limits at 15:1.** 14 x 15 / 14 = 15 turns/s. 0.5 x 15 / 14 turns / 15 = 0.22 rad at the joint. Both match.
- **One bad reading.** 15 turns/s is 94.2 rad/s, and 94.2 / 115.5 = 0.82 rad. This matches.
- **Dead-time volts.** 875 ns x 20 kHz x 37.8 V = 0.66 V. This matches.
- **Wire noise.** 2,400 joint-hours x exp(-2 / 0.3) = 3.1 stops. 3 stops x 500 / 800 h x 4/3 = 2.5 per branch. Both match.
- **Gear side.** Gains are divided by 15², friction and brake torque are referred to the right side, and rotor inertia is carried on the motor side.
- **Faults land after set-up,** so the controller cannot calibrate them away.
- **Early alarms are not counted as catches,** and no saved acting run stopped before its fault.
- **Limits and scores use separate machines** (16 to set, 8 to score).
- **Independent streams.** Sensor noise, supply noise and machine spreads use different random streams.
- **No hidden knowledge found.** The checks use only the angle word, current codes, supply code and last duty. The dead-time loss they subtract carries a 0.15 V error.

## Test proposals, not coded

| For bug | Test | Expected by hand | Load |
|---|---|---|---|
| 1 | For every joint in `KINDS`, work out the smallest catchable jump and compare with half an electrical turn | Fails today for heavy (0.245 > 0.157) and elbow (0.151 > 0.150) | light |
| 1 | Feed the check alone a standing 0.157 rad step on a still motor, heavy settings | Today: no fault. Fixed: fault at step 10 | light |
| 2 | Same with 0.04 rad, after adding the predicted movement and a 0.025 rad room. Repeat at 0, 2 and 12 rad/s | Fault within 0.5 ms at every speed | light |
| 2 | Count hours again with the repaired check, `gear_lag=1` | 0 new stops. Any stop from ordinary motion would change our minds | heavy |
| 3 | Holding joint, 46° slip, old limit, with the speed estimate held at its true value | No note. If it still fires at 2 ms, the cause given above is wrong | light |
| 4 | Freeze a lowering drive every 10 ms from 0.22 to 0.50 s, brakes of 20 and 32 ms. Report both distances | Peak near 0.40 s, above 53 mm at 20 ms. A peak at 0.36 s would refute the claim | light |
| 5 | Dry run, Revision E, 180° slip | Windings never shorted by our code, and the note-takers still write a time | light |
| 6 | Compare the fault moments of all motions on one machine | All differ. Today lift and move are equal | light |
| 7 | Read the check rate and time-out from one shared place, and fail if the two programs differ | Fails today: 15 against 20 kHz, 20 against 50 ms | light |

**Do first:** the tests for bugs 1 and 2. They are cheap, and they decide whether the page's main weakness is physics or a limit we set.
