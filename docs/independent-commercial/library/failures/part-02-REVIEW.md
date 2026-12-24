# Review of part 02: motor angle sensor and its magnet

*2026-12-23. An attack on [part-02.md](part-02.md). Code reading and hand sums only. Nothing was run, built or measured. Paths start at `independent/commercial/`.*

## Verdict

**The main finding stands: the fault list has no motor angle that is wrong before the start, creeps, or changes round the turn.** Three things need repair before anybody simulates it.

1. **"Who notices" used the wrong limits.** Part 02 took the winding check from GUARDPACK. The virtual joint runs another rule, which wakes later. Its jump check is not in the joint at all.
2. **The recipe for fault 1 would test something else.** `before=True` moves the arm, and today's joint starts with a watcher that sleeps through the drop.
3. **A wrong motor angle can fool the brake test.** Part 02 missed this. It is the finding that matters most for the design.

## Words

- **δ:** the error of the motor angle in electrical degrees, 20 times the error at the shaft. Useful torque is multiplied by cos δ.
- **Voltage rule:** the drive compares the voltage it puts out with what current and speed explain. This is the joint's winding check.
- **Watcher:** the stop board's motion program, `studies/watcher/watcher.c`.
- **Hold stop:** the watcher closes the brake and leaves the drive pushing for now. **Hard stop:** brake and reset together.

## Checked and upheld

| Claim in part 02 | Checked against | Result |
|---|---|---|
| 7 of 97 faults touch this sensor, four alone, three combined | `joint/cases/faults.py` | Right |
| Numbers for frozen, slipped, one magnet pair, noisy | `joint/cases/results/level1-confirmation.md:23-26` | Right |
| Start error, creep, once-per-turn error, dropout, two joints: not in the list | `faults.py` | Right |
| Watcher limits 0.10 rad and 1.5 rad/s; motor against joint 65 mrad | `joint/outside/boards.py`, `LIMITS` | Right |
| 0.6° at most at 25 °C and 45 mT; 20 to 80 mT | MA600 Rev. 1.0, p. 7 | Right |
| Only memory, checksum and parity flags; none for a lost magnet | MA600, p. 34-35 | Right |

We did not reopen the recall, forum, patent and thesis pages.

## Corrections

### 1. The joint's drive has other checks than part 02 says

- **Claim:** the joint has no angle jump check, and its voltage rule is 1.7 V + 5 % of the motor's voltage + half of current × resistance. Part 02 used 1.5 V + 10 %.
- **Source:** `joint/image/settings.py`; `joint/image/build.py:12-13` (list of patches); `studies/weakout/results/limits.json`; `joint/image/patches/0007`.
- **Type, confidence:** code reading, high.
- **Affects:** part 02, "Words", the hand table and faults 1, 2 and 4.

By hand, with 0.83 V per rad/s of joint speed and 0.0271 Ω:
2 × sin(δ/2) × 0.83 × v = 1.7 + 0.0415 × v + 0.0136 × I.

| δ | Current I | Part 02: rule wakes above | Joint as built: wakes above |
|---:|---:|---:|---:|
| 30° | 16 A | 4.3 rad/s | **4.9 rad/s** |
| 45° | 20 A | 2.7 | **3.3** |
| 60° | 28 A | 2.0 | **2.6** |
| 72° | 46 A | 1.7 | **2.5** |
| 90° | 60 A (limit) | 1.4 | **2.2** |
| 180° | 14 to 60 A | 1.0 | **1.2 to 1.6** |

- **Consequence 1:** at 90° the watcher's 1.5 rad/s comes first, not the drive.
- **Consequence 2:** the "quick stroke above 3 rad/s" in part 02 would miss 45°. It needs about 3.5 rad/s.

### 2. The watcher can take a backwards motor for an outside push

- **Claim:** when the joint moves too fast, the watcher asks whether the drive *reports* a torque against the motion. If so it chooses a hold stop, not a hard stop.
- **Why it matters:** a drive with a wrong angle reports the torque it believes in. At 180° it says "I am lifting" while it pushes down.
- **Value:** the brake closes, but the push may go on until the stop wire opens 45 ms later.
- **By hand, worst case:** at the 60 A limit the push is 75 N·m, plus 17 of load, against a brake of at least 60 N·m. Between grip at 28 ms and 45 ms the push adds 32 / 0.308 × 0.017 = 1.8 rad/s and about 6 mm to the drop.
- **How likely in the joint:** low, because the voltage rule should act first at 180° (about 9 ms against 12 ms). It matters if that rule is off.
- **So part 02's "a weak brake would lose" is limited in time,** as long as the drive obeys its stop wire.
- **Source:** `studies/watcher/watcher.c`, line with `WT_FAST`; `boards.py`, `think()`; `studies/stopspec/walk.py`, `rules()`; `adapters/moteus/adapter.cc:217`.
- **Type, confidence:** code reading, high for the rule, medium for the outcome. **Affects:** STOPBOARD, part 02.

### 3. Fault 1 cannot be planted the way part 02 says

- **`before=True` is a trap.** `joint/cases/play.py` then shifts the *arm* by the fault's value. It was made for the joint sensor. For half a magnet pair the arm would start 0.157 rad, or 63 mm, off its plan.
- **Right way, no new code:** set `config.elec_offset_err_rad` of the machine. Each machine already draws a small one there, 0.05 rad (1 sigma).
- **The watcher sleeps for its first 0.15 s, but the simulated brake opens at 0.03 s.** So only the drive could notice a drop at the start. The table already shows this: "joint angle sensor slipped otherwise while off" was noticed at 151 ms on 16 of 16.
- **A real board is awake long before the brake opens** ([STOPBOARD](../../topics/STOPBOARD.md#power-up-and-restart)). Open the simulated brake at 0.2 s instead (`Job.release`), or the result is too bad.
- **Type, confidence:** code reading, high.

### 4. The drop at the start is longer than part 02 says

Same method as part 02: level arm, no friction, no torque after the drive lets go, weakest brake 60 N·m.

| Case | Part 02 | Corrected, brake 24 / 28 / 32 ms |
|---|---:|---:|
| δ = 180°, voltage rule at 1.3 rad/s after 9 ms | 30 mm | **31 / 37 / 44 mm** |
| δ = 90°, watcher awake, acts at 31 ms | 43 mm | **48 / 55 / 63 mm** |
| δ = 90°, watcher asleep, drive acts at 2.1 rad/s after 38 ms | not given | **61 / 68 / 77 mm** |

- **Sum for 180° and 28 ms:** speed 1.30 + 56 × 0.028 = 2.87 rad/s. Angle 0.005 + 0.036 + 0.022 + 2.87² / (2 × 139) = 0.093 rad.
- **Sum for 90° and 28 ms:** speed at 31 ms 1.74 rad/s, later 3.31. Angle 0.027 + 0.049 + 0.022 + 0.039 = 0.137 rad.
- **"60 % of machines drop" holds only for a level arm.** A hanging arm carries 17 % of the load and stays within 0.10 rad up to about 86°. Then 52 % fail. The job list mixes both.
- **Type, confidence:** estimate, medium. Friction would shorten all of them.

### 5. Two of the "missing" faults need less work, one needs more

| Fault | Part 02 | What the joint's code does |
|---|---|---|
| Error round the turn | Not checked | Works from the start: `encoder.ecc` is read by `studies/capstone/joint.hpp:16` |
| Frozen, then right again | "Our freeze is for ever" | The *list* is. The code can undo it: give the fault an `until` |
| Creep | Needs a new kind | Many small `enc_jump` steps with staggered times. They add up at level 1. Level 0 not checked |
| Creep over up to 10 s | Proposed | Does not fit. The jobs last about 1.3 s and we watch 0.45 s. Use 0.02 to 0.3 s, and a fixed error for anything slower |
| Random words | `drop_prob` in `bench/runner.cpp` | **Not passed on.** The joint's own sensor model has no such setting |

### 6. The push test (card A) proves less than it says

- Part 02 rests the arm on a support, yet counts 1.15 N·m of load against the push. A supported arm does not load the motor.
- Without that load only gear friction resists: about 0.6 N·m at the joint, or 0.04 N·m at the motor. Then 1.66 × cos δ > 0.04 passes **up to about 88°**, not 46°.
- So it is a test of direction only. It cannot clear an error between 45° and 88°.
- **Type, confidence:** estimate, medium. The friction is itself an estimate (`joint/outside/data.py`).

### 7. "Rank 1 has no other early witness" is too strong

- STOPBOARD's start test already ends with a small motion that both angle sensors must see.
- As modelled it asks only *whether* the joint moves (`studies/stopspec/walk.py`, `start_test`). At 180° it moves, the wrong way, and passes.
- **Cheap fix:** also check direction and size. Not built, not simulated.

## Failures part 02 missed

**A. A wrong motor angle makes a weak brake pass its test.**
- STOPBOARD's start test pushes with the drive until the brake has carried 17.3 N·m. The real push is smaller by cos δ.
- By hand: at 45° the brake sees only 12.2 N·m, at 60° only 8.7, at 90° nothing. It passes each time.
- Two layers fail from one cause: the motor is weak, and the brake behind it was never tested.
- **Rule:** prove the motor angle first, then test the brake. Nobody has simulated the pair.
- Type: hand sum on our own test list. Confidence: high for the logic. **Affects:** STOPBOARD start test, HOLDARM, `library/procedures/brake-torque.md`.

**B. A slip during a planned stop.** The list has "frozen" there, not "slipped". With the careful handover of [HOLDARM](../../topics/HOLDARM.md) a drive with a slipped sensor stayed on for up to 286 ms instead of 45. No arm fell with a good brake (0 of 21, our simulation).

**C. A replaced drive with half of its settings.**
- With *factory* settings it is caught: the health wire is off by default, so the board closes the brake again after 20 ms.
- With settings *copied from another joint*, everything looks healthy, and the motor table belongs to another motor. That is fault 1 at any angle.
- Our current check and permission are also off by default. A drive with the wires set but the checks forgotten has no voltage rule.
- Type: code reading (`studies/faultwire/patches`, `studies/weakout/ext_asked.h`). Confidence: medium.

**D. Two motor leads swapped at a repair.** The field then turns the wrong way, so the torque changes sign many times per motor turn. `bench/runner.cpp` can plant it (`lead_swap`); the joint cannot. A direction test at one angle can pass by luck, so test at several.

**E. The chip also drifts with heat.** At most 0.0045° per °C up to 85 °C and 0.02° above (MA600, p. 7). From 25 to 110 °C that is 0.27 + 0.50 = 0.77° at the shaft, or **15 electrical degrees**. Harmless alone (3 % of the torque), but it adds to every error above.

## Final list worth simulating

All in the virtual joint at level 1, 16 fresh machines each, brake opening at 0.2 s. **Load: heavy.**

| Order | Fault | How to plant it | Expected by hand | Would change our minds |
|---:|---|---|---|---|
| 1 | **Wrong from the start** | `elec_offset_err_rad`: 45°, 90°, 120°, 180° and any angle | 45°: nobody notices, 7 mm sag. 90°: 48 to 63 mm. 180°: 31 to 44 mm | Under 10 mm, or a brake that loses |
| 2 | **The same, voltage rule off** | As 1, with `ext_asked.error_V` = 0 | Hold stop; push goes on until 45 ms; further than row 1 | The watcher resets at once |
| 3 | **Creep** | Steps of `enc_jump`, 20° to 180° in 0.02 to 0.3 s, holding and moving | Holding: silent up to about 72°, then a drop near 45 mm | Noticed below 45° at rest |
| 4 | **Error round the turn** | `encoder.ecc` = [[1, A, phase]], A = 0.039 and 0.079 rad (2.25° and 4.5°) at the shaft | 2.25°: silent when slow. 4.5°: stopped within one motor turn, 24° at the joint | 4.5° finishes a slow stroke |
| 5 | **Gone and back** | `enc_freeze` with `until` 5, 20 and 50 ms | Slow: nobody, under 5 mm. Fast: stopped in about 1 ms | A jerk above a planned stop |
| 6 | **Slip during a planned stop** | `enc_jump`, stop ordered 15 ms earlier, old stop and handover | No fall with a good brake | Any fall |

**One small job comes before all six:** run the start test's brake push, 17.3 N·m ordered, with δ = 0°, 45° and 60° against a brake that holds only 10 N·m at the joint. By hand the real push is 17.3, 12.2 and 8.7 N·m. At 0° and 45° the brake slips and fails, as it should. **At 60° it passes, and it should not.** Load: light. Priority: 1.

**Leave out for now:**

- **Random words:** the hand sum already answers it, and it needs new code.
- **Error that grows with current, and the brake coil's field:** measure them first (card C of part 02). A simulation would only return our guess.
- **Two joints at once:** belongs in the robot model, not here.
- **Magnet gone:** no known reading to plant. Rows 3 and 5 cover its likely looks.

## What this review does not show

- Any run of these faults. Every distance is a hand sum without friction.
- How often any of them happens. Nobody we found has published it.
- Whether level 0, the compiled firmware, accepts the same recipes.
