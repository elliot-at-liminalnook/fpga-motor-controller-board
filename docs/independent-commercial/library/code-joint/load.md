# Desk review: what hangs on the joint, the compiler step, and the three-joint run

**Verdict.** The arithmetic in `load.py` is right: signs, gear side, time step and energy account all check out by hand. The load it is given is not a real arm, though. A weight that pulls 17.28 N·m cannot have only 0.18 kg·m² of inertia, unless about 17 kg sits within 10 cm of the joint. With a plausible arm, the hand travels roughly 20 to 35 % further after a frozen program at top speed. The three-joint run (`leg.py`) is useful for finding wiring mistakes. It holds one healthy joint copied twice, and its voltage margin of 1 V comes from an assumed diode value.

Read on 2026-12-23: `load.py`, `native.py` and `leg.py` completely, their callers in part. Files are in `independent/commercial/joint/` unless a longer path is given. **Nothing was run.** Every project number here is simulation or an estimate. "Hand" means our own arithmetic on this page.

Words used below:

- **Inertia (J):** how hard it is to change the speed of a turning part, in kg·m².
- **Rotor inertia at the joint:** the motor's own inertia times the gear ratio squared. Here 5.69e-4 × 15² = 0.128 kg·m².
- **Feedforward:** torque the robot computer sends along with an order because it expects to need it.
- **Clamp:** a resistor that burns braking energy when the supply voltage climbs.
- **Suppressor diode:** a part that starts to conduct above a set voltage and so limits it.

## Suspected bugs, most important first

### 1. The weight and the inertia do not belong to one object

- **Where:** `outside/data.py:21` and `:36` (values), used in `load.py:14`.
- **What it does:** takes gravity torque G = 17.28 N·m and link inertia J = 0.18 kg·m² as two free numbers. `load.py` does not check them against each other.
- **Where they come from:** an older drive study, not an arm. `revb/profiles.json`, profile H, has 0.08 N·m/A × gear 8 × efficiency 0.9 × 30 A = **17.28 N·m**. That is exactly the torque an old motor could hold for ever. The same profile has inertia 0.2, and `studies/gearing/catalog.py:127-128` takes 90 % of it. The match of the product is our arithmetic; no page says so.
- **What it should do:** use a pair that some real arm can have. For a mass m with its centre at distance l, G = m·g·l and J is at least m·l². So J is at least G·l/g.

| Arm that pulls 17.28 N·m | Mass | J of the link |
|---|---:|---:|
| Used now | 17.2 kg or more, centre at most 0.102 m out | 0.18 |
| Even rod, 0.4 m long | 8.8 kg | 2GL/3g = 0.47 |
| All weight in the hand at 0.4 m | 4.4 kg | GL/g = 0.70 |

**Sanity check.** Without friction the model's hand starts to fall at 0.4 × 17.28 / (0.18 + 0.128) = 22 m/s². That is 2.3 times free fall. The even rod with the same rotor gives 11.6 m/s².

**Hand example: program frozen at top speed, 4.69 rad/s downwards.** We take a brake of 60 N·m at the joint that grips fully at 28 ms, and friction of 0.61 N·m + 0.119 × gear torque. Gravity is taken as level throughout.

| Link J | Speed-up while nothing holds | Speed at 28 ms | Slowing by the brake | Hand moves |
|---|---:|---:|---:|---:|
| 0.18 | 51 rad/s² | 6.12 rad/s | 158 rad/s² | 60 + 47 = **108 mm** (simulation: 102) |
| 0.47 | 27 rad/s² | 5.45 rad/s | 84 rad/s² | 57 + 71 = **127 mm** |
| 0.70 | 19.5 rad/s² | 5.24 rad/s | 61 rad/s² | 56 + 90 = **146 mm** |

- **Published results that would move:** in [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), "Program frozen: hand moves" (81 / 98 / 114 mm) and the top-speed table go **up**. The planned stop goes up too, so "beyond a healthy stop" may move less. We did not work that out.
- **Slow cases move the other way.** A joint that only holds its load falls more slowly with more inertia. Hand: in the first 28 ms from rest it drops 8.0 mm at J = 0.18 and 4.2 mm at 0.47.
- **Healthy work changes too.** "Fast up" peaks at 64 rad/s². With J = 0.70 it needs about 64 A, above the 60 A limit. With 0.47 it needs about 50 A.
- **Random machines do not cover this.** `data.py:39` scales G and J by the same factor, 3 % (one standard deviation). The ratio J/G never changes.
- **The project has already doubted the value:** [ROBOTPACK](../../topics/ROBOTPACK.md), "The supply holds while the clamps work", estimates 1.2 to 1.5 kg·m² at a hip.
- **Confidence:** high that the pair is not a 0.4 m arm (geometry). Medium for the millimetres (hand model, 6 % above the simulation in the one case we can compare).
- **An honest way out:** a leg joint can carry the robot's weight through the foot. Then G is not the weight of the link and the pair is allowed. In that case the page should say so, and "the arm falls" is the wrong picture.

### 2. The 1 V margin on three joints is set by an assumed diode, not by the energy

- **Where:** `leg.py:22` uses nominal machines. `outside/supply.py:26` gives them suppressor diodes that start at 46.75 V.
- **What it does:** with a dead clamp and a battery that takes nothing back, the peak is 46.82 V (`results/leg.json`, fault at 0.75 s). That is 0.07 V above the diode's start. The page reports "only 1 V under the drive's own limit" of 47.8 V.
- **What it should do:** use the diode's whole range. The project's own table gives 44.4 to 49.1 V (`data.py:41`, STOPBOARD `diode_conducts`).
- **Hand example.** The branch holds 4 × 1.2 mF = 4.8 mF. Going from 46.8 to 47.8 V takes ½ × 0.0048 × (47.8² − 46.8²) = **0.23 J**. At the peak the diodes took about 0.067 V / 0.0207 Ω = 3.2 A, or 150 W. So 1.5 ms more of that power would cross the drive's limit if the diodes started at 49.1 V.
- **Which result moves:** the 46.8 V goes **up**, possibly past 47.8 V. Then the healthy drives would switch themselves off during their stop.
- **Confidence:** high that the diode sets the number. Medium that the limit would be crossed, because the file does not store the energy taken by the diodes.
- **Smaller point:** `peak_v` is the voltage of the branch. While braking, each drive's own capacitor sits slightly higher, by current × 0.01 Ω. The drive's limit acts on that one.

### 3. The two "healthy joints" are one joint, copied

- **Where:** `leg.py:22`, `[data.heavy() for _ in range(3)]`.
- **What it does:** every machine gets drive seed 1, angle-sensor seed 1 and force-sensor seed 2 (`data.py:36`). So all three joints share the same sensor errors and the same noise at every instant. They also share friction, play, load and motion.
- **Evidence:** in all 18 rows of `leg.json`, joints 0 and 2 log the same events at the same times. The `max()` over both in `leg.py:26` therefore compares a number with its twin.
- **What it should do:** give each joint its own seeds at least, and its own hidden differences for any claim about "healthy joints".
- **Which result moves:** "Healthy joints beyond", 14 and 10 mm. The worse of two different joints is normally further, so expect it to go **up**. The peak voltage may go **down**, because identical joints brake at exactly the same moment.
- **Confidence:** high for the shared seeds (code reading). Low for the size. The page does say "nominal machines"; it does not say that the noise is shared.

### 4. Healthy joints are stopped by a false alarm, and the run does not say so

- **Where:** scoring in `leg.py:26-27`. Cause in `host.py:40-41`.
- **What it does:** when joint 1 freezes, the robot computer slows the other two at 100 rad/s². It sends feedforward for gravity only, because line 40 sets the acceleration to 0. The joints lag. The stop board then reports "joint moves faster than ordered" at 20, 25 and 28 ms and brakes two joints that have no fault.
- **Seen in:** every "first version" and "branch never cut" row. In the "corrected" rows the branch cut at 13 ms comes first and hides it.
- **Hand example.** Slowing needs 0.308 × 100 = 30.8 N·m on top of gravity. The position gain is 400 N·m/rad, so a settled lag would be 30.8 / 400 = 77 mrad = 31 mm at the hand. The orders lose 1.5 rad/s, the board's speed margin (`outside/boards.py:26`), in 15 ms. The drive has the torque: about (30.8 + 17.3 − 5 friction) / 15 / 0.082 = 35 A of its 60 A.
- **What it should do:** send the slowing torque as feedforward. `leg.py` should also list false stops of healthy joints as an outcome of their own.
- **Which result moves:** without the branch cut, healthy joints end 14.2 mm beyond the planned stop. With the cut it is 10.5 mm. That makes the cut look kinder, and it is partly this artefact. The 14.2 mm would go **down**.
- **A wider effect:** the planned stop uses the same orders and is the yardstick for "beyond a healthy stop" everywhere. An ideal slow-down from 4.69 rad/s takes 4.69² / 200 = 0.110 rad = 44 mm, plus a few mm of delay. The simulated planned stop is 63 mm. A longer yardstick makes every "beyond" number look **smaller**. The brake also acts in that stop, so we cannot say by how much.
- **Confidence:** high for the false alarm (stored log). Medium for the cause.

### 5. Five of the six rows with only a dead clamp test nothing

- **Where:** `leg.py:16` and `:19`.
- **What it does:** at 0.65 and 0.85 s the branch never passes 38.8 V. The clamp switches on at 40.8 V, so a dead one makes no difference. Those rows equal the rows without the fault, digit for digit. The same holds for the corrected board at 0.75 s.
- **What it should do:** mark such a row "clamp never needed". `cases/scoring.py` already has the idea: "hidden, not handled".
- **Which result moves:** none. The reading does. The corrected board's "38.7 V with a dead clamp" shows that the battery took the energy, not that a dead clamp is harmless.
- **Confidence:** high (stored rows).

### 6. The cure for the motor solver also removed its emergency brake

- **Where:** `native.py:10-11`, a change made to our copy of `bench/plant.hpp`.
- **What it does:** the original stops with an error after more than six tries without progress. Now, after more than three, the diode rests for 0.1 µs and the counter returns to zero. The rest is only honoured in the last line of `settle()`. Two other branches choose conducting diodes without looking at it: no current in any phase, and the branch with transistor capacitance (`settle_cap`).
- **What it should do:** keep a second counter that still stops with an error, say after 1000 rests in one exchange step.
- **Hand example.** If the same crossing returns in one of those branches with a step under 1e-13 s, 50 µs would need over 5e8 rounds. The run hangs without a message.
- **Which result moves:** none that we know. The runs finished.
- **Confidence:** high that the guard is gone, low that it ever matters.
- **The cure itself is harmless.** The solver step can be 3 µs, so the diode may rest that long, not 0.1 µs. At 6.3 rad/s of joint speed the motor's own voltage is about 5.2 V and changes by about 0.03 V in 3 µs. Through 15 µH that is about 3 mA of missing current.

### 7. A table is modelled as a short push

- **Where:** `load.py:14` knows only an outside torque, `push`. `cases/work.py:18` uses it for "lower onto a table": 12 N·m for 0.1 s.
- **What it does:** the push does not depend on where the arm is. The arm can sink through the table, and the table lets go after 0.1 s.
- **What it should do:** push back only below the table's height, with a stiffness.
- **Hand example.** At 0.85 s the plan moves at 1.06 rad/s. A table of 50 kN/m (our assumption) at 0.4 m is 8000 N·m/rad. The peak from the link alone is 1.06 × √(8000 × 0.18) = **40 N·m**, not 12. With 10 kN/m it is 18 N·m.
- **Which result moves:** false stops in healthy work (1 of 28 machines) could go **up**.
- **Confidence:** high for the missing contact, low for the effect.

## Hidden assumptions

- **No end stops.** The angle has no limit (`load.py:15`). The page says so for falls.
- **No friction in the load's own bearing.** `drag` is 0 in every machine (`data.py:36`; no other value was found in the joint folder). All friction sits in the gear. This makes ringing last longer.
- **A stiff arm.** Hand distance is angle × 0.4 m. A bending arm adds to it.
- **Three joints do not push on each other,** and each has its own gravity. The page and the code both say this.
- **All three joints start and fail in the worst common rhythm.** That is cautious for voltage and says nothing typical.
- **The neighbour on the branch only holds still** (12 W) in all rows of `leg.py`.
- **One yardstick for both boards.** The planned stop in `leg.py:26` is always played with the corrected board, also for the "first version" rows.
- **The compiled library is named after its sources only** (`native.py:22`). A new compiler version or new flags would go on using the old library.

## What is right, and how it was checked

| Item | Check by hand | Result |
|---|---|---|
| Sign of gravity | Torque −G cos q, stored energy +G sin q. The slope of the second is minus the first | right |
| Starting twist of the gear | `core.py:40` passes +G cos q. The rotor is placed ahead by half the play plus torque / stiffness | right |
| Gear side | `load.py` is joint side throughout. The ratio appears only in the drive and in the robot computer | right |
| Energy of motion | ½J(v1² − v0²) = J·a·d exactly, with d the mean speed × h | closes exactly |
| Energy of gravity | Error per step G·(v·h)³/24 = 17.28 × (4.7 × 50e-6)³ / 24 = 9e-12 J, so about 2e-7 J in 23,000 steps | agrees with SPEC's "under 0.00001 J" |
| Order of update | The drive gets the link's angle and expected mean speed, returns the mean torque, and the link uses it in the same step. No step of delay | right |
| Speed guess after a sudden 20 N·m push | Off by ½ × 50e-6 × 111 = 0.003 rad/s for one step | negligible |
| Step size | Link on the gear spring: √(1614 / 0.18) = 95 rad/s. Times 50 µs = 0.005 | far inside stability |
| Which joint is faulted | `leg.py:26` strikes joint 1 and scores it as joint 1. Supply faults ignore the joint number | right |
| Calls into the compiled library | Argument lists in `native.py:35-36` against `core.cpp` | all eleven `jc_` functions match |
| Changed vendor text | `native.py:20` stops if a replaced passage is not found exactly once | right |
| Secret knowledge | Nothing in these three files hands the true state to a board or drive. Sensors sit in between | right |

## Test proposals, described only

All are simulations. "Light" means a few runs.

| For | Question and method | Expected by hand | Would change our mind | Load | Priority |
|---|---|---|---|---|---|
| 1 | Play "frozen at 0.75 s" and the planned stop with J = 0.18, 0.47 and 0.70, same G. Also refuse any load with J below G·l/g for a stated l | 108, 127, 146 mm, each about 6 % too high | Less than 10 % between the first and the last | light | 1 |
| 2 | Repeat "clamp dead, battery refuses" with diodes at 44.4, 46.75 and 49.1 V. Store the diode energy and each drive's own voltage | Peak follows the diode. At 49.1 V it passes 47.8 V | Peak stays below 47.8 V at 49.1 V | light | 1 |
| 3 | Give three joints different seeds, then 16 sets of different machines. Assert that joints 0 and 2 differ | Healthy joints spread by some mm, worst above 10 mm | Spread under 1 mm | light, then heavy | 2 |
| 4 | Send −J·a as feedforward while slowing. Assert that no healthy joint is stopped by the watcher when the branch is not cut | No alarm. Planned stop shorter than 63 mm | Alarm still comes at 20 to 28 ms | light | 1 |
| 5 | Assert that a "clamp dead" row reaches 40.8 V in the run with a working clamp, else label it | Only the first version at 0.75 s passes | - | light | 3 |
| 6 | Plant a crossing that never settles in the no-current branch. The solver must stop with an error in bounded time | Error after the second counter | It already ends by itself | light | 3 |
| 7 | Put a one-sided spring at the table's angle, 10 and 50 kN/m. Count false stops | Peaks of about 18 and 40 N·m | No more stops than with the 12 N·m push | light, then heavy | 2 |

## What this review does not cover

- The motor, bridge, gear and board programs were read only where these three files touch them. The rest of the joint folder needs its own review.
- No suspected bug was reproduced by running code.
- Whether the estimated gear friction, play and stiffness are right cannot be learned from reading.
