# Attack on the "weakout" desk review

**Verdict.** The first review holds up. Nine of its ten numbered bugs stand and one (bug 4) has the wrong cause. None of them overturns the ranking: moteus with the voltage rule and Revision E's newest loop with monitor both catch the planted weak voltage. The first reader missed three things that matter:

1. The outside watcher reads the motor speed 6.7% too high. That uses up to 8.8 A of its 12 A limit while nothing is wrong, so the page is probably unfair to it.
2. The falling joint in this study does not use the motor of our virtual joint.
3. Believed faults were never run with the current check alone, so no sentence about what caught them has a control.

Method: reading, hand arithmetic, and text search in stored result files. **Nothing was run.** All numbers come from our simulation or from hand sums. No hardware exists. Date: 2026-12-23. Reviewed: [weakout.md](weakout.md) and `independent/commercial/studies/weakout/`.

## Terms

- **Share:** the planted voltage as a part of full voltage, 23.0 V.
- **Believed fault:** the program itself works out the wrong voltage, so its own records agree with the motor.
- **Back-EMF:** the voltage a turning magnet makes in the winding. Here 0.0533 V for each rad/s of motor speed.
- **Dead time:** the short pause when both transistors of a pair are off. It costs about 0.70 V here.

## The ten reported bugs

| # | Claim | Verdict | Confidence |
|---|---|---|---|
| 1 | Headline distance ignores travel along the path | **Upheld**, wording too strong | high |
| 2 | A third of "field weakening" machines never get there | **Upheld** | high |
| 3 | Voltage rule is not blind to a believed fault | **Upheld, and stronger than reported** | high |
| 4 | Half the fast moves are planned for the wrong gear | **Effect upheld, cause refuted** | high |
| 5 | Late lowering never tested on the arm | **Upheld** | high |
| 6 | Tuning run ends when the older check fires | **Upheld**, effect on a number unproven | high / medium |
| 7 | Outside watcher dies with the drive | **Upheld**, no published number moves | high |
| 8 | Credit study mixes typical and worst distance | **Upheld**, masked in the result | medium |
| 9 | Credited moteus rule is not the delivered patch | **Upheld** | high |
| 10 | Small ones | **Upheld** where checked | high |

### 1. Along-path distance: upheld

- **The seven machines are right.** Machine 31025 turned 27.354° against 12.700° in a healthy stop. 14.654° × 6.98 mm = 102 mm.
- **Seven is almost certainly the exact count, not a lower bound.** I read every reversed lowering row. The next largest is 0.78°, or 5 mm (machine 31028). The stored summary caps all forward faults at 4.5 mm.
- **At 12 to 50% the count is exactly 3 of 60** by the same reading: 32001, 32013 and 32025, all at −12%.
- **"Extra fall" is too strong.** In 28 ms the plan itself moves on. For machine 31025 the planned curve covers about 0.10 to 0.11 rad in that time, or 5.5 to 6.3° of the 14.65°. The joint then also stops from a higher planned speed. So much of the 102 mm is the ordered move going on, not the load dropping.
- **What to do:** print both distances side by side. Do not replace one with the other. The page's correction list already gives 26 and 102 mm, but the table does not.

### 2. Field weakening: upheld

- **Speed cap.** Motor M83 has 20 pole pairs, so 1,000 Hz is 314 rad/s. Base speed is 24.25 V / 0.0553 = 438 rad/s. That is 72%.
- **Count by motor, from the stored part files:** H 63, H-low 27, M83 0. The sum is the published 90.
- **Right figure:** 90 of 160 (56%). H alone is 63 of 80 (79%).
- **Worse than reported:** M83 stands for the ODrive M8325s (`bench/motors.json`), the motor of our virtual joint. So the one motor we care about has no field weakening result at all.
- **Also right:** motor mj5208 on n1 is capped at 898 of 1,142 rad/s. The current check still stopped it in the "limit" work. So on n1 the trouble starts at 79% of base speed or lower, not only "near top speed".

### 3. Believed faults: upheld and strengthened

- **Counts confirmed.** 103 noticed: 95 with no code, 6 with code 75 (voltage rule), 2 with code 68 (current check). In 57 the peak phase current stayed under 120 A.
- **The current check is ruled out in those 57.** It compares each phase with 120 A (`0004-current-check.patch`). The simulated gain error is about 0.3% (one standard deviation).
- **The speed-error limit is ruled out too.** The first reader left this open. The limit is 9 turns/s = 56.5 rad/s of the motor. The most the rotor can gain is (peak current × 0.08 + load) × time / 3.1e-4 kg·m². The worst row I found (machine 32008, +30%) gives (9.4 + 1.15) N·m × 1.63 ms / 3.1e-4 = 55 rad/s. That assumes peak current from the first instant, so the real gain is well below it.
- **So the voltage rule fired in all 57, not only in 6.** This is by elimination. No stored code proves it.
- **It is systematic.** At −30% it caught 20 of 20 holding machines. At −12% it caught 19 of 20 lifting machines.
- **Likely part of the cause (estimate, low confidence):** dead time gives 0.70 V. The drive's speed estimate also lags when the rotor jumps. The adapter sets that filter to 500 Hz, so its natural rate is 1,267 rad/s. At 25,000 to 35,000 rad/s² the lag peaks at 7 to 10 rad/s, or 0.4 to 0.55 V. Together 1.1 to 1.25 V of the 1.7 V limit. The rest is not explained.
- **What it means:** the rule partly works here by accident. If dead time were compensated, this catch could vanish.

### 4. Fast moves: the effect is real, the cause is not

- **The 8:1 numbers in `random_move` never do anything for this joint.** The test allows 0.8 × 0.08 × 60 × 8 = 30.72 N·m. The hardest possible move needs 17.27 + 0.20 × 60 + 3.1e-4 × 64 × 60 = 30.46 N·m. The test always passes, so no move is ever slowed.
- **The real limits** are the fixed ceilings of 60 rad/s² and 6.5 rad/s, the same for both gears.
- **Using the joint's own ratio alone would change nothing.** At 15:1 the test would be 33.5 against 57.6 N·m, and pass again.
- **Still true:** 15:1 machines work at 28 A, or 47% of the current limit, against 79% at 8:1. The fix is a higher acceleration ceiling at 15:1.

### 5 to 10, briefly

- **5.** `ts[k // 9 % 4]` with k up to 17 gives only 0.30 and 0.38 s. Six arm machines lower. On the heavy joint all four moments are used.
- **6.** The rig stops at the first fault of any kind, and only 74 and 75 count as "bad". The odd sign is real: c1 "needs" 0.4 V in field weakening but 1.2 V at the voltage limit (0.5 ms filter).
- **7.** `control()` returns before `outside()` when the program hangs. There is a second path: `outside()` uses the commands that the drive's own code took in, so a stuck main loop would deafen it too.
- **8.** 8.2 mm is the typical healthy arm stop of the early loop (worst 24.0). The worst healthy arm stop at 20 ms is 14.1 mm. "Host stops" at 24.64 mm hides the error.
- **9.** 33.68 mm is "both rules, hot" at −50%, and 34.15 mm is Revision E cold at −100%. Revision E hot reaches 134.3 mm in the same file. The hot/cold mismatch is the serious half: the credit favours neither side fairly.
- **10.** The counting of machine 33012, the empty `tune_hot.json` and the 0.92 duty cap are as described.

**Noise sum, checked.** `inspect.h` allows ±72 steps. √36 × 2.02 = 12.1 steps, so 5.9 standard deviations. At 60,000 pulses a second that is one false stop in about 1.7 hours. Upheld, for bell-shaped noise.

## New bugs

### N1. The outside watcher overestimates speed by 6.7%

- **Where:** `monitor.hpp`, `outside()`. It asks to run every 250 µs and gives its speed filter 250 µs.
- **What happens:** it is only called in the drive's control steps, 66.7 µs apart on x1. The first step at or after 250 µs is the fourth, at 266.7 µs. The filter divides a 266.7 µs movement by 250 µs. Speed reads 1.067 times too high.
- **Hand sum, 8:1:** 6.5 rad/s × 8 = 52 rad/s. The error is 3.47 rad/s. Times damping 13/64 = 0.203 N·m·s/rad, divided by 0.08 N·m/A, that is **8.8 A of false error**.
- **Hand sum, 15:1:** 6.5 rad/s, times 0.0578, divided by 0.08, is 4.7 A.
- **Evidence in stored healthy moves:** the largest error is 11.58 A at 8:1 and 7.04 A at 15:1. The limit is 12 A. The gear pattern fits this bug.
- **What would move:** the watcher's limit was chosen with this error inside it. Its "41 of 960 took more than 2 ms", 66 mm and 14 of 60 are probably pessimistic. "0 of 240" false stops was also closer than it looks: 0.4 A of room.
- **One clear victim of the high limit:** all ten 15:1 holding machines at +5% were noticed after 160 to 370 ms or never. The planted 1.15 V is close to the voltage that holds the load, so the error stays under 12 A.
- **Fix:** pass the real time step to the filter. Then choose the limit again on development machines, one for each gear.
- **Confidence:** high on the code, medium on the size of the improvement.

### N2. The falling joint is not our virtual joint

- **Where:** `watcher/sim.py`, motor `M`: 7 pole pairs, 39 mΩ, 16 µH, 0.08 N·m/A, 42 V.
- **Our virtual joint:** M8325s with 20 pole pairs, 24 mΩ and 9.9 µH (`bench/motors.json`), at 37.8 V.
- **Hand sum:** the 1.7 V limit equals 1.7 / 0.044 = 39 A on the simulated motor and 1.7 / 0.029 = 59 A on the M8325s, both with 5 mΩ of transistor. The current error that can hide is 1.5 times larger.
- **What would move:** notice times and the best hiding share. The ranking may hold, but it has not been shown for the motor we recommend. The bench false-stop runs do include M83. The fault runs do not.
- **Confidence:** high on the mismatch, low on its effect.

### N3. No control row for believed faults

- **Where:** `joint.py`, `BELIEF`. It leaves out "moteus, check at 2" and the outside watcher.
- **Why it matters:** the page says the drives' own current limits did the work. Only the missing row could show that. The outside watcher is the page's suggested answer to believed faults, and it was never run on one.
- **Load:** 2 ways × 60 machines × 4 shares = 480 joint runs.
- **Confidence:** high.

### N4. The healthy bench never lets the rotor speed up

- **Where:** `rig.cpp` and `stops.py`: inertia 1e6 kg·m², so speed is constant.
- **Why it matters:** the voltage rule trusts the speed estimate, which lags when the rotor jumps. Real rotors jump when they cross gear play or lose their load.
- **Hand sum:** 60 A on a free rotor is 4.8 / 3.1e-4 = 15,500 rad/s². With the 500 Hz filter the lag peaks at 4.5 rad/s = 0.24 V. With the 100 Hz filter of the "factory" work it is up to about 1.1 V.
- **Room left:** healthy runs already needed 1.2 V of the 1.7 V. So 1.2 + 0.24 = 1.44 V passes, and 1.2 + 1.1 = 2.3 V would not. Both add worst cases that may not meet.
- **What would move:** "0 of 240" on the bench says nothing about this. The fast moves do let the rotor turn freely, but at no more than 60 rad/s² of joint.
- **Confidence:** high on the gap, low on whether it causes a false stop.

### N5. Three loop speeds that are one

- **Where:** `stops.py` draws a current loop of 500, 1,100 or 2,000 Hz. The adapter caps it at control rate / 30, which is 500 Hz on x1.
- **Effect:** all x1 machines ran at 500 Hz, apart from the 100 Hz "factory" work. The sample is less varied than the code suggests. The cap follows the maker's tool, according to the adapter's comments.
- **Confidence:** high.

### N6. Results without their program

- `forms.json` and `whatif.json` name `run_forms.sh`, and `leg_20ms.json` names no command. Neither `run_forms.sh` nor `forms.py` is in the folder, and `error_ohm` appears in no code there. `credit.py` rests on `leg_20ms.json`, so the "both credited" percentages cannot be rebuilt.
- **Confidence:** high.

### N7. The rules are off in one working mode

- `ISR_ExtAsked` leaves out the maker's "stay within bounds" mode, which does run the current loop. Both rules reset silently there. Our simulation does not use that mode. Add it to the list, or say so in the patch notes.
- **Confidence:** high on the code.

**Suspected and cleared:** I checked whether moteus's harmless "limit" codes could be counted as noticed faults. They cannot. The adapter passes a code only in fault mode.

## Final list, worth fixing in this order

1. **N1** outside watcher speed. Small fix, and it may change advice.
2. **N3 with bug 3.** Add the two missing rows, record which rule fired, and correct the page's "blind" and its cause.
3. **N2.** Repeat the main fault table with the M8325s at 37.8 V before using it for the virtual joint.
4. **Bug 1.** Put along-path distance in the main table: 7 of 60 for moteus, 0 of 60 for Revision E's newest loop.
5. **Bug 2.** Print 90 of 160, and say M83 was not tested in field weakening.
6. **N4 and bug 4.** Healthy work with a free rotor and gear play, and harder moves at 15:1.
7. **Bug 9 and N6.** Credit both sides in the same state, from a program that is in the folder.
8. **Bugs 5, 6, 7, 8, 10, N5, N7.** Tidy when the code is next opened.

Items 1, 4, 5 and 8 need little or no computing. Items 2, 3 and 6 need joint or bench runs.

## Experiment card

- **Question:** how good is the outside watcher once its speed is right?
- **Why it matters:** it is the only proposed answer to a believed fault that does not rely on the drive's program.
- **Method:** use the real time step. Choose a limit for each gear on development machines. Freeze it. Rerun the main faults, the believed faults and the 240 healthy moves.
- **Expected by hand:** healthy peaks fall by up to 8.8 A at 8:1 and 4.7 A at 15:1 during fast moves. A limit of 6 to 8 A may become possible.
- **Would change our minds:** healthy peaks stay above 10 A. Then the error comes from somewhere else.
- **Load:** heavy, over 1,000 joint runs. **Priority:** high.

## Not covered

- The motor, bridge and gear physics, Revision E's control code, and the shared supervisor were used as given.
- The first review's claims about monitor units and random-number overlap were not rechecked, apart from the RETURN limit.
- No bug here was confirmed by a run.
