# Second reading: attack on the review of the joint sensors and the limit tuning

Written 2026-12-23. It tests [sensors.md](sensors.md) against the code.
**No code was run.** Numbers are hand sums, or copied from saved results of our simulation. Nothing was measured on hardware.
Files without a folder are in `independent/commercial/joint/outside/`. `watcher.c` is `independent/commercial/studies/watcher/watcher.c`.

## Conclusion

**All seven reported points exist in the code. None is refuted outright. Three of them need corrected consequences.**

1. **Shared clock: upheld, and it reaches further than reported.** Lowering is not exempt: a fast sensor clock hurts lowering as a slow one hurts lifting. But the feared 1.84 rad/s needs two peaks at the same moment, and by hand they probably miss each other in `raise`.
2. **Worst corner not tuned: upheld, and worse than reported.** The first reader left pushes out of the sum. With a push, the softest gear with the most play uses 62 to 63 of the 65 mrad limit, before any ringing. A knock may go over it.
3. **Instant slip: upheld as a missing test.** Its harm was overstated: the arm itself does not go 20 mm wrong. Only the reading does.
4. **New: a dead joint force sensor is never noticed as dead.** The board goes on using its last reading.

Terms: a **tick** is one pass of the board's program, 1 ms. **Windup** is the twist of the gear under load. **Play** is free movement in the gear. **Cross** is the board's comparison of motor angle and joint angle. A **stamp** is the time noted with a reading.

## The seven reported bugs

| # | Reported bug | Verdict | What changes |
|---|---|---|---|
| 1 | Sensor and board share one clock | **Upheld**, consequence unclear | Lowering is affected too. False stops are possible, not shown |
| 2 | A slip is always an instant jump | **Upheld** as a missing case | Harm at the hand overstated |
| 3 | Tuning misses the worst corner | **Upheld**, stronger | Pushes matter more than fast moves. But fast jobs and pushes were played later with the limits on |
| 4 | Three leg joints share sensor seeds | **Upheld**, harmless today | Nothing |
| 5 | Freeze before the first sample does nothing | **Upheld**, no published effect | Nothing |
| 6 | First force sample is zero | **Upheld**, no published effect | Nothing |
| 7 | One fault at a time per sensor | **Upheld**, no published effect | Nothing |

### 1. One shared clock: upheld, consequence unclear

**The code is as described.** `sensors.py:20-26` samples at exactly k x 1 ms. `boards.py:69-70` runs the watcher on the same grid. `watcher.c:37` divides five steps by a fixed 5 ms.
The maker allows 0.975 to 1.025 kHz (MPS MA600 Rev. 1.0, p. 7, "Absolute Output (PWM)"; maker's specification). I opened the page.

**The size is 18 %, not 20 %, at the slowest clock.**
- Window with one repeat: 4 real steps x 1.0256 ms = 4.10 ms of travel, divided by 5 ms = 0.82 of the true speed.
- With a tiny clock error it is 4 / 5 = 0.80. So 20 % is the upper bound.

**A fast clock makes the opposite error, and the first reader missed what that does.**
- Now and then one reading is skipped. The window then holds 6 steps x 0.9756 ms = 5.85 ms of travel, divided by 5 ms = 1.17.
- The rule counts an error only if the joint is off its order and moving further off (`watcher.c:42`).
- Under gravity the joint usually hangs below its order. Nominal, level: 17.28 / 1614 = 10.7 mrad of windup + 5 mrad of play = 15.7 mrad below.
- Lifting and reading too slow: further below. It counts.
- Lowering and reading too fast: further below. It counts too.

| Move | Peak speed | Clock that hurts | Error | Largest healthy reading of this rule in tuning | Sum if both peaks meet | Limit |
|---|---:|---|---:|---:|---:|---:|
| `raise` | 4.69 rad/s | slow | 0.84 to 0.94 | 0.90 | 1.74 to 1.84 | 1.5 |
| `lower` | 4.69 rad/s | fast | 0.80 to 0.94 | 0.61 | 1.41 to 1.55 | 1.5 |
| `fast up` | 6.25 rad/s | slow | 1.12 to 1.25 | not saved | unknown | 1.5 |
| `fast down` | 6.25 rad/s | fast | 1.07 to 1.25 | not saved | unknown | 1.5 |

The healthy readings are the largest `fast` value of each job in the four `results/healthy-*.json` files.

**Do the peaks meet? Probably not in `raise`.**
- The planned curve has its largest acceleration at 21 % of the move. The speed there is 0.83 / 0.4 s = 2.08 rad/s, not 4.69.
- If the 0.90 falls there, the sum is 0.90 + 0.2 x 2.08 = 1.31 rad/s. That is under the limit.
- The saved files do not say when the 0.90 occurred. So the false stop is a fair suspicion, not a result.
- The rule is already tight without this effect. The one false stop in the healthy table is this rule, in `person lifts` (`cases/results/level1-confirmation.md`).

**A cheaper part-cure exists.** The board can tell the watcher "no valid reading" on a tick whose stamp is not new (`boards.py:114`, input `alive`).
- `watcher.c:34-37` then carries on at the last speed and leaves its speed estimate alone. One missed reading is far from the five that mean "sensor bad".
- Cost: that tick also resets the "two in a row" count (`watcher.c:57`), so a real fault may be seen a tick or two later.
- It does not cure the skipped reading of a fast clock. Dividing by stamps cures both, but needs a new input to `watcher.c`.

Confidence: high on the missing effect and its size. Low on false stops in `raise`. Medium in the fast moves.

### 2. Slip as an instant jump: upheld as a missing case

**The evidence is right.** All 16 rows give "joint too fast". Five slips are 0.056 to 0.080 rad. The other eleven are 0.118 rad or more. The step-by-step sum for 3.402 ms is also right.

**Three corrections.**
- **The arm is not 20 mm wrong.** The robot computer uses this sensor once, at power-up, to find the motor's turn (`joint/host.py`, `orders`). After that the motor angle steers. A slip of 0.05 rad makes the reading wrong by 0.05 x 400 = 20 mm. The hand stays where it was.
- **Even the next power-up survives a small slip.** The wrong turn is picked only beyond half a motor turn: 3.14 / 15 = 0.209 rad at the joint, less windup and play.
- **"No rule acts" holds at rest, not always in motion.** The creep adds 1 rad/s. On top of a healthy 0.6 to 0.9 rad/s that can pass 1.5.

**What a missed slow slip really costs:** the cross check loses up to 0.05 of its 0.065 rad on one side. A later fault is seen late, or a later healthy move is stopped.

Confidence: high on the code. How fast real magnets slip: unverified, no source looked for.

### 3. The worst corner: upheld, and stronger with pushes

**The tuning gap is real.** `tune.py:13` plays two jobs without pushes. A gear within 10 points of the softest and play above 25 mrad come together in about 0.1 x 5/28 = 1.8 % of machines. Twenty machines hold such a one with a chance of about 30 %.

**One point in the model's favour, which the first reader left out here.** The confirmation run played `fast up`, `hard work`, pushes and knocks on 28 machines with the 0.065 limit on. No false stop came from cross. That bounds the rate at 10 % of machines a job. It does not test the corner.

**The first reader's sum adds peaks that do not meet.** For `fast up` at its largest acceleration (21 % of the move):
- Angle -0.433 rad, so gravity is 17.28 x cos 0.433 = 15.7 N.m. Acceleration adds 0.18 x 64.2 = 11.5 N.m. Together 27.2 N.m.
- Windup 27.2 / 807 = 33.7 mrad. Half the play 15. Reading 1 ms old at 2.77 rad/s: 2.8. Sensor 2. **Sum 53.5 mrad**, not 59.

**But pushes were left out, and they take almost everything.** Corner machine, 807 N.m/rad and 30 mrad of play:

| Job | Gear torque by hand | Windup | + play, age, sensor | Cross | Left of 65 mrad |
|---|---:|---:|---:|---:|---:|
| `fast up` | 27.2 N.m | 33.7 | 19.8 | 53.5 | 11.5 |
| `hard work`: 7.1 N.m of push at that moment | 34.3 N.m | 42.5 | 19.8 | 62.3 | 2.7 |
| `person pushes down`: 20 N.m at 0.2 rad | 36.9 N.m | 45.8 | 17 | 62.8 | 2.2 |

- These sums have no ringing and no spread of the load. The load varies by 3 % (one sigma, `data.py:39`). That alone is about 1 mrad.
- With readings up to 2 ms old (bug 1), `hard work` gains 2.8 mrad and reaches 65.1.

**A knock may pass the limit.** `knock while lifting` is 15 N.m for 30 ms. Treat the motor as held.
- The soft joint swings at square root of (807 / 0.18) = 67 rad/s. The swing after the knock is 2 x sin(67 x 0.030 / 2) = 1.69 times the still value: 25 N.m.
- (17 + 25) / 807 = 52 mrad, + 15 of play + 2 of sensor = 69 mrad, over 65.
- With the nominal gear: about (17 + 30) / 1614 = 29 mrad, + 5 + 2 = 36. No trouble.
- The motor gives way a little and friction damps the swing, so the true value may be lower.

**What would move:** the limits table in `PARTS.md` and the healthy table's 0 of 28 for these jobs. `PARTS.md` already warns that nobody pushed. It does not say that the gear's own spread can use up the cross limit.

Confidence: high on the gap. Medium on 62 to 63 mrad. Low to medium on the knock.

### 4 to 7. Upheld, no effect on published results found

- **4, same seeds in the leg.** `data.heavy()` gives every joint `angle_seed=1, force_seed=2`. `joint/leg.py:22` calls it three times.
- **5, freeze at time zero.** `core.py` plays faults before it samples. `held` is None and is never stored while frozen, so the live value passes for ever.
- **6, first force sample.** The gear torque starts at 0 (`parts.py:25`). The first sample is taken before the first step. 17.28 x cos 0.5 = 15.2 N.m is right. The board looks only once it is armed: release at 30 ms plus 20 ms.
- **7, one fault slot.** `sensors.py:32` holds one kind and one value.

## New: what the first reader missed

### A. A dead force sensor is used as if alive

- **Where:** `sensors.py:24-27` keeps the last reading in the queue when the pulses end. `boards.py:152-155` reads `f[1]` and never looks at its stamp `f[0]`.
- **What it does:** the board compares a stale force with live motor torque. It can only ever say "force sensor and motor torque disagree". It never says that the sensor is dead.
- **What it should do:** refuse a reading older than 3.5 ms, as `boards.py:109` does for the angle, and advise "force signal missing".
- **Hand example:** the sensor dies at 17 N.m and the arm holds still. The motor torque stays near 17. The gap stays under 1.5 + 0.3 x 17 = 6.6 N.m, so nobody is told.
- **Published row:** "joint force sensor dead: nobody noticed, 16 of 16". Part of that is this missing line, not a limit of the design.
- **Harm today:** none to a stop, because force only advises. It matters as soon as force gets a rule. VIRTUALJOINT.md names the force sensor as the one that sees bad current readings.
- **Confidence:** high, by reading.

### B. The angle sensor has no drift with heat

- The 0.06 degree of `sensors.py:36` is the maker's figure after calibration **at 25 °C** (p. 7).
- The same page gives a drift of 0.0045 degree per °C at most, -40 to 85 °C.
- **Hand sum:** 60 °C x 0.0045 = 0.27 degree = 4.7 mrad. That is more than twice the 2 mrad used in the corner sum.
- It adds straight to cross. `hard work` in the corner goes from 62 to 67 mrad.
- **Confidence:** high on the figure (maker's specification). Low on 60 °C at the joint: our choice.

### C. A pulse that is cut off is still delivered

- **Where:** `sensors.py:24-26`. A sample already queued comes out even if the sensor died half way through its pulse.
- **What it should do:** drop a pulse whose end falls after the fault.
- **Effect:** "joint angle sensor dead" is noticed up to 1 ms too late in our tables (3.1 / 3.9 ms). The error is on the safe side.
- **Confidence:** medium. The data sheet pages read do not say how a dying chip ends its pulse.

### D. Two small ones

- **One random stream is used twice.** The first reader says the seeds always differ by one. That is true for the angle wrapper only. The force wrapper gets `m['seed'] + 1` with label 78 (`cases/play.py:76, 119`). The angle sensor's error shape uses the same pair (`sensors.py:36`, `data.py:40`). No fault case adds force noise, so nothing published moves.
- **The tuning run also switches off the filter for impossible readings.** That filter scales with the `over` limit (`watcher.c:34`), and `tune.py:14` sets it to 1e9. Healthy readings never reach the filter's 30 mrad jump: 6.25 rad/s x 1 ms = 6 mrad. Harmless.

## Suspicions I dropped

- **The chip's own filter adds delay.** No: at the default setting the filter's time constant is 40 us and the delay at steady speed is cancelled (Table 12, p. 28).
- **12 bits and 0.015 degree are inconsistent.** No: both stand on p. 7.
- **Play should count in full.** No: `openstack/twin/joint.hpp`, `mech()`, centres it, so half is right.
- **`boards.py:111` suffers from repeated readings.** No: it stores only new stamps and divides by them.

## Bugs worth fixing, in order

| Rank | Fix | Why | Size of the change |
|---:|---|---|---|
| 1 | Play the corner machine in every healthy job, pushes and knocks included. Set cross from that (bug 3) | By hand 62 to 69 of 65 mrad. It can stop healthy work | Small in `tune.py`, then one heavy run |
| 2 | Give each sensor its own period and phase. Make the watcher use stamps (bug 1) | An 18 to 20 % speed error in both directions of motion | Small in `sensors.py`. `watcher.c` needs one more input |
| 3 | Check the age of the force reading (new A) | A dead sensor is trusted | One line |
| 4 | Add a slow slip to the fault list (bug 2) | 16 of 16 rests on the jump alone | Small |
| 5 | Add heat drift to the angle sensor (new B) | Up to 4.7 of 65 mrad | Small |
| 6 | Hold the first value when frozen at the start. Allow several faults on one sensor (5, 7) | Traps for future cases | Small |
| 7 | Separate seeds in the leg run, first force sample, cut pulse, shared stream (4, 6, C, D) | Tidiness. No published number moves, or only to the safe side | Small |

Fix 1 and 2 before anyone quotes "0 of 28 false stops" as a property of the design.

## Experiment cards

| Question | Method | Expected by hand | Would change our mind | Load | Priority |
|---|---|---|---|---|---|
| Does the corner machine trip cross? It decides whether 0.065 rad can stay | 807 N.m/rad, 30 mrad play, limits wide. Jobs `fast up`, `hard work`, `person pushes down`, `knock while lifting` | 54, 62, 63 and up to 69 mrad | All under 55: my sums are too harsh | light | 1 |
| When does the "faster than ordered" peak occur? It decides whether bug 1 causes false stops | Log time and value of that reading in `raise` and `fast up` | Near 21 % of the move, at 2.1 and 2.8 rad/s | Near half way: false stops become likely | light | 1 |
| Does a fast clock hurt lowering? | Period 0.9756 ms, `lower` and `fast down`, limits wide | Reading rises by up to 0.8 and 1.1 rad/s, about 25 times a second | No rise: the direction rule blocks it | light | 1 |
| Is a dead force sensor reported once its age is checked? | Kill it at 17 N.m, arm still | Today silence. After the fix, advice within about 4 ms | Advice today | light | 2 |

## Not covered

- The motor's own angle sensor and the drive model.
- Whether an MA600 pulse shows the angle at its start or its end: unverified.
- The knock sum treats the motor as held. The drive's own give was not worked out.
