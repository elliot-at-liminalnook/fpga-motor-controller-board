# Second check 2 of 3: wrong orders, physics and engineering

Written 2026-12-23 against [REPORT](REPORT.md). Reading and hand sums only. Nothing was run, built or measured. The other SECOND files were not read.

**Result: the main repair holds, but two parts of it need correcting before anyone writes code.**

- As summarised, the number rule could never restart a stopped joint. It needs a rule for the first order after a stop.
- "The board should act first" does not close the gap before the brake grips. No board reaction is fast enough at a 20 ms permission. The cost is about 4 mm from rest, and tens of mm at top speed.
- The arithmetic is otherwise right. One figure is 2 mm high and changes nothing.

## Verdicts

| No. | Change | Verdict | Why, in one line |
|---|---|---|---|
| 1 | Drive renews the permission only for a number 1 to 10 ahead | **Uphold with correction** | The hole is real. Add: after a stop, the first order sets the number anew |
| 2 | Drive drops the whole old message with the maker's discard | **Uphold with correction** | The path exists. It exchanges "holds at an old angle" for "runs on, then falls", so the board must count numbers too |
| 3 | Board compares inside 16 bits; +2 old, −1 good, stop at 4 | **Uphold** | 131 s and "third old order" both check |
| 4 | Board refuses an order without a finite angle | **Uphold** | 1.5 rad/s passes without end, 0.6 m/s at the hand |
| 5 | Drop both gain scales and largest torque; fixed field list | **Uphold with correction** | Right for this one joint. Not proven for legs or soft joints |
| 6 | Range limit: choose the reaction, then the distance | **Uphold with correction** | Sums right. A third reaction, the drive brakes by itself, just fits in the room left |
| 7 | Lateness: warn only | **Uphold with correction** | Sums right. A delay that *grows* is not held to 18 ms by the permission |
| 8 | Do not count on orders alone to show drift | **Uphold** | Table II of the paper says so, for human-made orders only |
| 9 | Limit orders, check that a stop is possible | **Uphold**, no new change | Same work as 6. The 64 rad/s² is right |
| 10 | A 500 Hz smoother before every walking program | **Uphold with correction** | A 500 Hz *sender* is needed. That it must *smooth* is not shown, and smoothing adds delay |

## The joint in numbers

All from `joint/outside/data.py`. They are makers' numbers and our estimates mixed.

- Turning mass: 0.18 + 5.69e-4 × 15² = 0.308 kg·m².
- Falling, level arm, friction left out: 17.28 / 0.308 = 56.1 rad/s².
- Weakest hot brake: 4 × 0.9 × 15 = 54 N·m. Slowing a falling arm: (54 − 17.28) / 0.308 = 119 rad/s².
- Slowest grip: 31.9 ms.
- Fastest healthy move, 1 rad in 0.3 s: speed 1.875 / 0.3 = 6.25 rad/s; acceleration 5.77 / 0.09 = 64 rad/s².

## Details

### 1. The permission rule, and how a joint would never start again

**The hole is real.** In `Arm`, the time is set whether or not the number is new. The combined patch, `joint/image/combined/joint.patch`, has the same lines.

**The correction.** The report says stop messages always pass. It does not say what the next order is compared with.

- The drive leaves fault 67 only after a stop from the computer.
- If the planner keeps counting, one second of standstill moves the number on by 500.
- 500 is not in 1 to 10. The order is refused, its answer is dropped, and the joint stays off.
- The number comes back into the window for 10 orders in every 65,536. That is 20 ms in every 131 s.

[ours.md](ours.md) has the missing line: after a stop, the first accepted order sets the number. REPORT lost it. **The rule must be in the patch and in experiment 1.**

That line opens a small door: an old message still waiting in a queue would then be accepted first. So the sender must empty its queue before it restarts.

N = 10 is consistent: ten steps of 2 ms are the whole permission. A longer loss has ended the permission anyway.

### 2. Dropping the message: a trade, not a free gain

**The code path exists.** `discard_all_` is used today for a wrong device number (`moteus_controller.cc:849`). It ends the frame and sends no answer. Our permission stands first in the frame, so nothing before it slips through.

**The gap cannot be closed by the board.** The permission ends 20 ms after the last new order. The slowest brake needs 31.9 ms.

| Board acts on | Brake told | Slowest grip | Nobody holds the arm for |
|---|---:|---:|---:|
| Second old number (change 3) | 4 ms | 36 ms | 16 ms |
| Five missing answers | 10 ms | 42 ms | 22 ms |

**From rest it is small.**
- 16 ms: 56.1 × 0.016² / 2 = 0.0072 rad, then 0.90² / 238 = 0.0034 rad. Together 0.011 rad, **4 mm**.
- 22 ms: 0.0136 + 1.23² / 238 = 0.020 rad, **8 mm**.

**At 6.25 rad/s downwards it is not small.**
- The drive follows its last speed for 20 ms: 0.125 rad.
- It then falls for 16 ms: 0.100 + 0.007 = 0.107 rad, and reaches 7.15 rad/s.
- The brake stops it in 7.15² / 238 = 0.214 rad.
- Sum 0.446 rad, **179 mm**. With 22 ms instead of 16: 0.511 rad, 204 mm. So counting numbers saves about 25 mm.
- A planned stop from there takes about 115 mm. That is the locked 65 mm at 4.69 rad/s, scaled with speed squared. So the extra is roughly 60 mm.

**Compare with today.** When the drive still obeys the repeated order, it pulls the arm back to the old angle. With the board's number rule alone, the hand went 4.6 mm (middle) and 5.5 mm (worst) beyond a healthy stop (topics/WATCHMORE.md, three runs compared). "Robot computer silent" is close to what a drive that drops orders would do: 14 / 62 mm at random moments and 82 / 99 mm at top speed (topics/VIRTUALJOINT.md).

**So the drop has two clear uses:** when the board is dead, and when two senders take turns. For a plain repeat with a healthy board it is probably worse. This is a hand comparison of different runs, so confidence is medium.

**What I would change**
- Build the board's number rule together with the drive's rule, never the drive's rule alone.
- Correct "the board should act first" to "the board should act on the second old number, and the gap remains".
- Do not lengthen the permission just for this. 40 ms would save about 23 mm here (156 instead of 179 mm), but a silent computer would run on 20 ms longer: 6.25 × 0.020 × 0.4 = 50 mm.

### 3. The count

- 65,536 / 500 = 131 s. The rule in `rules.c` never takes over an "old" number, so after the wrap every order is old. It alarms on the second.
- Two old in a row: 2 + 2 = 4, stop. Same speed as the simulated rule, which noticed after 4.1 to 5.0 ms.
- Two senders in turn: 2, 1, 3, 2, 4. Third old order, about 10 ms after the first.
- Random old orders push the count up only if more than one in three is old (3p − 1 > 0). One in a hundred is far away.

### 4. An order without an angle

- `hear` marks the computer as alive before it checks the angle. `watch` then compares only the joint's speed, limit 1.5 rad/s, once the last order is over 100 ms old.
- 1.5 × 0.4 = 0.6 m/s. The 100 ms silence rule never acts, because the orders keep coming.
- The 1.5 rad/s rule looks only at motion *away* from the last known target. Motion back towards it is limited only by the 10 rad/s rule.
- **How likely:** the maker's tools send no permission, so only our own sender can do this. A refusal in our sending program is the cheapest first fence.

### 5. Fields and bytes

- Bytes today: permission 7, mode 3, six numbers 27, time limit 6, questions 9. Sum 52. Correct.
- Without three numbers: 40. With echo 7, question 3, checksum 5: 55. Correct.
- Missing fields mean 1, 1 and "use the configured limit" (`registers.md`, 0x023 to 0x025). Correct.
- **Bus time, not in the report:** frames come only in fixed sizes, here 48 and 64. So 52 is sent as 64 already, and 40 goes as 48. With all additions, 55 goes as 64 again. The gain is room, not bus time.
- **The correction:** the gain scales are how a computer makes a joint soft from one order to the next. The published walking program sends gains with every order. Our joint sends constants, so it loses nothing. Write the rule as "the list belongs to the joint", not as a ban.
- The planned stop does not need these fields. The simulated computer slows the arm with angle, speed and extra torque only (`joint/host.py`).

### 6. Range limit

**My sums agree.** At 70 % of the move the speed is 4.41 rad/s and 0.163 rad is left.

| Point of the move | Speed, rad/s | Room left | Drive off, then brake: short by | Drive follows until grip: short by |
|---:|---:|---:|---:|---:|
| 60 % | 5.76 | 0.317 | 0.134 | 0.006 |
| 68 % | 4.74 | 0.191 | 0.168 | 0.055 |
| 70 % | 4.41 | 0.163 | 0.167 | 0.059 |
| 75 % | 3.52 | 0.104 | 0.155 | 0.061 |

So 0.17 and 0.06 rad are the true worst points, not lucky ones.

**The cross-check is 2 mm off.** At 4.7 rad/s I get 0.150 + 0.029 + 0.177 = 0.355 rad, 142 mm, not 144. The conclusion stands: the sum is pessimistic against 81 to 114 mm.

**A third reaction is missing.** The drive is healthy when only the order is wrong, so it can brake by itself.
- Ideal, at the project's 100 rad/s²: 4.41² / 200 = 0.097 rad. It fits in 0.163.
- Scaled from the simulated planned stop (65 mm at 4.69 rad/s): 0.144 rad. It still fits, by 0.02 rad.
- Torque needed: 0.308 × 100 + 17.3 = 48 N·m, or 48 / (15 × 0.083) = 39 A. The configured limit is 60 A.
- moteus has such a fence for the target (`servopos`). It can be one motor turn off, 24° at the joint, so the board's box stays as the outer fence.

**Simplest build:** put the board's limit 0.17 rad (67 mm at the hand) outside the working range. That costs reach, not parts. Card 3 tests exactly this.

### 7. Lateness

- 20 − 2 = 18 ms; 6.25 × 0.018 × 0.4 = 45 mm. Correct.
- Echo: 14 − 3 = 11 ms, 27 mm. Correct.
- **Missing in REPORT:** if the delay grows by 1 ms per order, each gap is 3 ms and the permission never ends. The delay is then bounded only by the queue. ours.md has it as way 4.
- The error is along the path, so an arm that only follows a plan arrives late, not elsewhere. For a robot that balances, the same delay can matter much more. Warn-only is right for the arm and undecided for legs.

### 8. Drift

I opened the paper's text. Table II gives 0.0389° for a step in the orders, 0.29 mm at the tip, and "none" for a ramp. The authors explain it with the few hertz of a human hand. A planner's path is known in advance, so our case could be better. It cannot be assumed.

### 9. Limits in industry

Our 64 rad/s² against Franka's 10 is correct arithmetic. I did not open the Franka or Universal Robots pages again. It supports 6 and asks for nothing extra.

### 10. The walking program

- Read again through a page converter: speed field zero, one send per loop, a sleep of the control period after the calculation.
- With a 20 ms period the gap is 20 ms plus the calculation. That is longer than our permission, so the drive would go off at every step.
- **Needed:** something that sends at 500 Hz. It must stop when the walking program's own step number stands still, or it hides a hang.
- **Not shown:** that it must smooth. Repeating the last target adds no delay. A straight line between targets adds up to one period, 20 ms.
- A step of 0.10 rad or more would trip our "off its path" rule. How large real steps are is unknown.
- "Every walking plan" rests on one program. Say "this one, and any that sends slower than the permission".

## Order of work I would choose

1. Number rule in drive and board together, with the restart rule. Test repeat, wrap **and restart**.
2. Finite check in our sender and in the board.
3. Replay for the range limit, with "drive brakes by itself" as a third reaction.

**Experiment card, new.** *Does a drive that drops old orders move the arm further than one that obeys them?*
- Why: it decides whether change 2 helps when the board is healthy.
- Method: one order repeated, 16 machines, random moment and top speed downwards. Four cases: board number rule on or off, drive rule on or off.
- By hand, top speed: drive rule and board about 60 mm beyond a planned stop. Board alone: far less, 5 mm at random moments.
- Changes our minds: less than 10 mm difference.
- Load: heavy. Priority: 1, together with card 1.

## What this check does not cover

- No code was run. All distances are hand sums with friction, gear play and spring left out.
- Loads other than a level arm, and joints in a leg.
- The OPC, Franka and Universal Robots pages.
