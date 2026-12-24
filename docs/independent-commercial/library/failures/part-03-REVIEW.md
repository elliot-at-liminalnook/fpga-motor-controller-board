# Review of part 03 (gear, shafts, hubs, screws): the main gap is real, and one "arm holds" is wrong

Written 2026-12-23. Code reading and hand arithmetic only. Nothing was run, built or measured. "Simulated" numbers are our own model.

## Verdict

1. **The top claim stands.** If the arm's clamp slips beyond the joint angle sensor, no rule in `boards.py` or `watcher.c` trips by hand. No case in `faults.py` plants it.
2. **The proposed start test would not find it either.** Part 03 does not say so.
3. **One claim is wrong.** A creeping clamp does not "hold, barely" once the watcher trips. The watcher resets the drive at once, and by hand the arm then falls, even from rest.
4. **One important range is missing, and it needs no new code:** a clamp that carries every job but slides in a brake stop.
5. **Three of the eight proposed faults need no new fault code.** Four runs are worth doing. The list is at the end.

Words: **slip limit** is the torque at which a clamp starts to slide. **Cross rule** is the watcher's "motor and joint angle disagree", limit 65 mrad. **Feed-forward** is torque the robot computer sends in advance to carry the weight. **Flange** is the joint force sensor.

## Corrections

### 1. Creeping clamp: the stop itself drops the arm

- Part 03 says that after the third slip "at rest the arm holds, barely".
- In `studies/watcher/watcher.c` the cross rule calls `stop(w, WT_NOW, WT_CROSS, i)`. `WT_NOW` means brake and reset in the same step. `boards.py`, function `think`, passes that reset on.
- The brake grips 24 to 32 ms later. Until then nothing holds the arm.
- By hand, from rest, gear friction left out: 17.28 ÷ (0.18 + 0.128) = 56 rad/s². After 28 ms that is 1.57 rad/s.
- The clamp has 18.2 - 17.28 = 0.9 N·m to spare. Stopping needs 0.5 × 0.18 × 1.57² ÷ 0.9 = 0.25 rad of slip.
- In part 03's own model 20 mrad of slip costs a tenth of the limit. So the limit drops below the load and **the arm falls**.
- With nominal gear friction the speed is 1.33 rad/s and the slip 0.18 rad. The answer is the same.
- **Meaning:** for a slipping clamp, "hold and slow down gently" is better than "reset now". Gently means under 0.9 ÷ 0.18 = 5 rad/s². The robot computer slows at 100 rad/s² today (`host.py`, `SLOW`).
- The catch: the same reading can come from a slipped motor sensor, where a quick reset is right. The board cannot tell them apart from angles alone.
- Confidence: high for the code, medium for the fall, because the creep law is invented.

### 2. The start test does not load the clamps

- [STOPBOARD](../../topics/STOPBOARD.md) lets the motor push against the closed brake. Motor and brake sit on the same side of the gear. That push never reaches the gear's output, the flange or the arm clamp.
- The next check is a small motion seen by both angle sensors. A slipped clamp beyond the sensor passes it.
- So row C is "nobody" while running **and** at the next start. The start test is also not played in the simulation (`PARTS.md`).
- **Fix on paper:** let the brake carry the free arm in one known pose, over a support a few millimetres below. Compare the flange with the expected weight.

### 3. A better alarm than the one proposed

- Part 03 compares feed-forward with motor torque. Gear friction blurs that by about 0.61 + 0.119 × 17.28 = 2.7 N·m.
- **Compare the expected weight with the flange instead.** It sits after the gear, so gear friction drops out. The flange is already in the parts list, and today it only advises.
- At rest it reads near zero for a full break before or after it.
- Both versions are blind when the arm hangs. With an 8 N·m limit the signal is gone where 17.28 × cos(angle) is under 8, so beyond about 62° from level.
- Both also react to a person or a table that carries the arm. This must be tested on healthy runs.

### 4. One loose joint stops its neighbours too

- After a reset, a joint that still moves for about 9 ms gets its supply branch cut (`walk.py`, `rules`; STOPBOARD, stop rule 4). The board then closes the brakes of the other joints on that branch.
- A falling arm passes the 0.15 rad/s test within about 3 ms.
- So once a load path break leads to a reset, it takes down 2 heavy joints or 4 arm joints, not one. Part 03's section on 24 joints leaves this out.

### 5. "Who notices", row by row

| Row | Part 03 says | Checked |
|---|---|---|
| A path breaks | Watcher, 22 / 55 ms | **Upheld.** By hand the first rule is "faster than ordered", not the cross rule |
| B slides under the load | Watcher, 47 / 255 ms | **Upheld** |
| C slips past the sensor | Nobody | **Upheld**, and the start test misses it too |
| D creeps | Third slip, then holds | Noticing upheld. **Holding refuted**, see 1 |
| E jam | 10 to 20 ms moving, nobody at rest | **Upheld by hand** |
| F play grows | Nobody up to 109 mrad | **Upheld**, if the sensors were matched at mid-play |
| G twisted shaft | After about two stops | **Plausible.** Depends on 20 mrad a stop, which is invented |
| H friction | Nobody | **Partly.** No rule stops. At 6 times the friction and slow speed, the flange advice should appear: gap 16 N·m against a limit of 11.5 |
| J motor ring | Watcher, about 22 ms | **Upheld by hand** |
| K brake hub | Only when the brake is needed | **Incomplete.** STOPBOARD's start test should find it, on paper |

### 6. "Not in the 97 faults", checked against `faults.py`

| Row | Correct? |
|---|---|
| C, D | **Yes, missing** |
| E | **Partly there.** "Brake never opened" also makes a joint that does not move: 9 stopped, 6 missed, 1 no effect. "Brake closes by itself" does not count, because the brake current gives it away in 0.3 ms |
| F | **Missing as a fault, but only a number.** Play is `backlash_rad` in `data.py` |
| G | **The reading is there.** "Joint angle sensor slipped", 0.03 to 0.4 rad, gives the board the same picture. It was noticed in 16 of 16. Only the weaker shaft is missing |
| H | **Partly there.** The healthy "cold" state already has 1.6 times the friction |
| I | **Yes, missing**, but B is close enough |
| J | **Yes**, only as the harsher A |

"Gear slips" is drawn from 4 to 14 N·m. The load is 17.28. **So near level the arm always falls, and the case says nothing about a clamp that is only a little too weak.**

### 7. Smaller points

- **Weakest brake:** 54 N·m, not 60. `data.py` takes off a tenth when hot: 4 × 0.9 × 15. Gear friction lifts that to about 62 at the output, so row J still ends in "held".
- **120 and 105 N·m** both appear for the strongest brake without a reason. 105 is the brake alone. With gear friction: (105 + 0.61) ÷ (1 - 0.119) = 120. Both are right.
- **402 mm³** is the figure for a round 12.7 mm bar, not a hexagon. The gear pages say so. Part 03 should too.
- **A jam also stops the rotor.** Part 03 counts only the arm. By hand the rotor side holds 0.5 × 0.128 × 6² = 2.3 J, against 3.2 J in the arm. That goes through the 8 mm shaft and its key, so a jam can turn into a break.
- **"Creep stays visible until somebody calibrates it away"** depends on one command. moteus offers "set output nearest", which picks a whole number of motor turns, and "set output exact", which forces the value (`vendor/moteus/docs/protocol/registers.md`, 0x130 and 0x131). STOPBOARD says only "set again". **Use nearest. Exact erases the creep at every start.**

### 8. Outside sources spot-checked

- **Elbow notice (finding 1): upheld.** [Notice](https://universal-robots.com/articles/ur/safety/product-alert-safety-notice-for-cb3-ur10): serial range, date, causes and "thousands" of resets agree. It also covers OEM units made after 1 December 2016. Neither page says that an arm fell.
- **Surgical arm recall (finding 4): the 2023 record is upheld.** [Z-1262-2023](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-1262-2023%22&limit=1): 9 units, ball screw, friction data.
- **Brake screws (finding 3): upheld.** mayr B.8981.EN p. 16: item 11, size 80, M4, 2.6 N·m. Page 23 has the clamped length and the loosening warning.
- Not checked again: findings 2, 5, 6, 7 and the 2025 recall.

## Failures part 03 missed

| Missed | Why it matters | In the 97 faults? |
|---|---|---|
| **Clamp slides only in a brake stop,** limit about 29 to 60 N·m | All jobs look healthy. The first emergency stop runs long | **No** |
| **Gear grease reaches the brake.** The maker says the torque is lost if oil or grease touches the friction surfaces (B.8981.EN p. 13) | One leak can raise gear friction and weaken the brake. Friction then helps the brake pass its test | Each half alone, not the link |
| **Clamp slipped while the power was off** | The robot starts with a wrong picture of the arm. Same blind spot as C | Only for the sensor's own slip |
| **The arm hits its end stop** after a break, with up to 17.3 J | The model has no end stops, so the harm after a break is unknown | **No** |
| **One robot fall loosens several joints** | Every case has one joint | **No** |

**Hand sum for the first row.** Arm at 6 rad/s, slip limit 40 N·m. Slip = 0.5 × 0.18 × 6² ÷ (40 - 17.28) = 0.143 rad, so 57 mm further at the hand. The arm stops and stays. At the next start the two angles differ by 143 mrad, over the 65 limit, so the board should refuse. A limit of 30 N·m gives 0.255 rad, 102 mm.

## Final short list worth simulating

The harness has these jobs already. Loads are estimates. "Heavy" means the owner's queue for big runs.

**1. `hub_past_sensor`: the clamp beyond the joint sensor lets go.**
- Question: is it missed, and does the flange rule from correction 3 catch it?
- Method: 16 new machines, all jobs. Clamp broken, and clamp slipping at 4 to 14 N·m. Sensor and flange stay on the gear side. Replay healthy runs with the new rule.
- Expected: missed in 16 of 16 at rest today. With the rule, caught within about 0.1 s near level, blind when hanging. The arm falls either way.
- Changes our minds: noticed today in more than half the runs at rest, or the new rule stops healthy work.
- Load: heavy. Priority: 1.

**2. `gear_slip` with a limit of 18 to 60 N·m.** No new fault code, only another range.
- Question: how much longer is a stop when the clamp is a little weak?
- Method: the existing fault, planted 50 ms before an ordered stop, and together with "drive program frozen".
- Expected: 57 mm further at 40 N·m and 6 rad/s. Near 18 N·m the arm slides most of the way down.
- Changes our minds: less than 25 mm further at 30 N·m and full speed.
- Load: heavy. Priority: 1.

**3. `clamp_creeps`, with two answers.**
- Question: does "reset now" drop an arm that "hold and slow gently" would save?
- Method: part 03's creep law. Run the cross rule as it is, then with hold and at most 5 rad/s². Repeat the slipped motor sensor case with the second answer, because it may get worse there.
- Expected: today the arm falls in most runs. With the gentle stop many hold.
- Changes our minds: no difference between the two, or the motor sensor case gets clearly worse.
- Load: heavy. Priority: 2.

**4. One jam, not two.** [Part 01](part-01.md) already plans a jammed rotor. The arm sees the same thing.
- Question: does the board notice in motion, and what does the drive do while it pushes against the jam?
- Method: one fault, moving and at rest. Add the version that breaks free at 100 N·m.
- Expected: noticed after 10 to 20 ms moving. At rest nobody, until the plan has gone 0.1 rad.
- Changes our minds: any moving jam that is missed.
- Load: heavy. Priority: 2.

**Not worth a run now:**
- `motor_ring_loose`: the hand sum is enough, and it ends in "held".
- `shaft_twisted`: the board's view is already tested. Fit a better shaft.
- `gear_drags`: "missed" is nearly certain. Measure friction on the bench.
- `play_grown`: change one number later, once play has been measured.
- `teeth_skip`: no source for its numbers.

## Do on paper first

1. Put the joint sensor's magnet on the arm, past the last clamp. This turns C into B, which is noticed. **It does not hold the arm.**
2. Fix the second holder of [HOLDARM](../../topics/HOLDARM.md) to the arm by its own clamp. On a shared clamp, C and D defeat both holders.
3. Write "set output nearest" into STOPBOARD's restart steps.
4. Keep gear grease away from the brake: a seal or a drip edge in the drawing.

## Not known

- Whether a real clamp creeps the way the invented law says.
- How often any of this happens. Part 03 found no rate, and this review did not search again.
- The real position of sensor, flange and clamps. None of it is drawn.
