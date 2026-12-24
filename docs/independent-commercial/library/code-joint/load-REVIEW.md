# Second reading of load.md: which bugs hold

**Verdict.** Five of the seven reported bugs hold. Bug 2 (voltage margin) is only half right: the first reader missed that the maker's own program burns braking energy in the motor above 44.8 V. Bug 6 (solver guard) is right about the code and probably has no effect. The most useful repair is one line in the robot computer: send the slowing torque with a stop. Without it, healthy joints raise a false alarm, and our yardstick for every "beyond a healthy stop" number is too long.

Read on 2026-12-23: [load.md](load.md); `load.py`, `native.py`, `leg.py`, `core.py`, `core.cpp`, `host.py`, `outside/data.py`, `outside/supply.py`, `outside/boards.py`, `cases/scoring.py`, `cases/work.py` (all in `independent/commercial/joint/`); parts of `outside/part.c`, `bench/plant.hpp`, `studies/watcher/watcher.c` and the maker's `bldc_servo_control.h`. **Nothing was run.** All project numbers are simulation. "Hand" is arithmetic on this page.

Words: **feedforward** is torque sent along with an order. **Regeneration** is braking energy flowing back to the supply. **Flux braking** is the drive pushing extra current that makes heat but no torque, to burn that energy in the motor winding.

## Verdict per reported bug

| # | Claim | Verdict | Confidence |
|---|---|---|---|
| 1 | Weight and inertia fit no 0.4 m arm | **upheld**, one effect understated | high (geometry), medium (mm) |
| 2 | 1 V margin is set by an assumed diode | **unclear**: the diode matters, but it is not alone | medium |
| 3 | The two healthy joints are one joint copied | **upheld** | high |
| 4 | Healthy joints stopped by a false alarm | **upheld**, cause made precise | high (alarm), medium (cause) |
| 5 | Five of six "clamp dead" rows test nothing | **upheld** | high |
| 6 | Solver cure removed the emergency brake | **upheld as code reading**, effect unproven | high / low |
| 7 | A table is modelled as a short push | **upheld** | high (code), low (effect) |

### 1. Weight and inertia: upheld

- **The bound is right.** For any rigid link, J is at least G·l/g. With J = 0.18 kg·m² the centre of mass can be at most 0.18 × 9.81 / 17.28 = 0.102 m out, so the mass is at least 17.28 / (9.81 × 0.102) = 17.2 kg.
- **A counterweight does not rescue it.** It lowers G and raises J. Only an outside force can, such as a foot on the ground.
- **The source is right.** `studies/gearing/catalog.py`, `JOBS`, has `hold=17.28, jl=.18` for a job named "leg", with a comment that points to `revb/profiles.json`, profile H. That file calls itself synthetic. 0.08 × 8 × 0.9 × 30 = 17.28 N·m.
- **I repeated the table of three arms** and got the same 108, 127 and 146 mm.
- **Understated: the planned stop grows too.** Without feedforward the settled lag is J_total × 100 / 400. That is 77 mrad (31 mm) now and 0.598 × 100 / 400 = 150 mrad (60 mm) at J = 0.47. So "beyond a healthy stop" may even go down while "hand moves" goes up. Both columns need a new run.
- **Also new:** with J = 0.70 the planned stop itself asks for more than the drive has. Gear torque is 0.828 × 100 + 17.3 = 100 N·m. Less about 11 N·m of friction, over 15 × 0.0817 = 1.225 N·m/A, that is about 73 A against the 60 A limit.
- **How to vary it:** change `J_LINK`, not only the machine's `load`. The position damping (`data.py:31`) and the robot computer's feedforward use it too.

### 2. The 1 V margin: unclear

- **What holds.** The peak of 46.82 V lies 0.07 V above the assumed diode start of 46.75 V, so the diodes were conducting. (46.82 − 46.75) / 0.0207 Ω is about 3.2 A, or 150 W. One nominal value for a part that ranges from 44.4 to 49.1 V is too thin for a stated margin.
- **What was missed.** The maker's program starts flux braking 3 V below `servo.max_voltage` on this board (`bldc_servo_structs.h:658-661`, `bldc_servo_control.h:1472-1481`). Set to 47.8 V, it starts at **44.8 V**. The project already lists this as `drive_burns` in [STOPBOARD](../../topics/STOPBOARD.md) and [PACKAGE](../../topics/PACKAGE.md). `leg.py` executes this code.
- **How strong it is.** The order is (V − 44.8) / 0.025 A, capped at 60 A. The cap is reached at 46.3 V. Heat in one motor is then 1.5 × 0.0295 Ω × 60² = 159 W, so 318 W for two.
- **Against what.** One joint slowing from 4.69 rad/s returns at most about 34 A × 1.225 N·m/A × 4.69 rad/s − 1.5 × 0.0295 × 34² = 195 − 51 = 144 W. Two give 290 W, and less as they slow.
- **So** the motors alone could hold the branch near 46 to 46.5 V once their current has built up. The drive reads a voltage averaged over about 1 ms, so an overshoot is possible.
- **The first reader's forecast, "at 49.1 V it passes 47.8 V", is not shown.** My sum leans against it, but only narrowly.
- **A second row supports this.** First board, clamp dead, 0.75 s: the peak is 46.37 V, *below* the diode's start. The diodes did nothing there. Stored energy and motor burning set that number.
- **The page sentence** "only 1 V under the drive's own limit" is true for one nominal run. It should name both the diode and the motor burning.

### 3. One joint copied: upheld

- `data.heavy()` without `unit` always returns seed 1, angle seed 1 and force seed 2 (`data.py:36`). `sensors.py` builds its noise from that seed alone.
- In all 18 stored rows, joints 0 and 2 have the same events at the same times.
- The 14 and 10 mm in [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) therefore describe one joint, not the worse of two.

### 4. False alarm on healthy joints: upheld, with a better cause

- **Seen in the log:** "joint moves faster than ordered" on joints 0 and 2 at 20, 25 and 28 ms, in every run where the cut does not brake them first.
- **The first reader's cause is not enough.** Lag alone stays under the limit. With stiffness 400 N·m/rad, inertia 0.308 kg·m² and damping 15.5 N·m·s/rad, the speed error after a sudden 100 rad/s² peaks near **1.27 rad/s**. The limit is 1.5.
- **The missing part is the age of the board's speed.** `watcher.c:37` takes the speed over 5 ms, so it is 2.5 ms old on average. The angle sensor adds 1 ms or more. The order is compared at once. At 100 rad/s², 4 ms of age looks like **0.4 rad/s** of extra speed.
- **Sum at 21 ms after the orders begin to slow:** about 1.06 real + 0.40 apparent = 1.46 rad/s. The orders start at 4 ms, so the limit is crossed at about 25 ms. The log says 25.0 ms.
- **The cure follows.** In `host.py:40` the last value, the acceleration, is 0. Send −copysign(100, v0) while the joint still slows, and 0 after that. About 0.4 rad/s of apparent error remains, well under 1.5. The current needed is (30.8 + 17.3 − 6.3) / 1.225 = 34 A.
- **The yardstick, now with a number.** With feedforward a planned stop takes about 4.69 × 2.3 ms + 4.69² / 200 = 0.121 rad = 48 mm. The brake grips at 28 ms and can save at most the last 9 mm. So 40 to 48 mm, against 63 mm in the simulation.
- **Result that would move:** the frozen joint's "39 mm beyond a planned stop" becomes roughly **54 to 62 mm**. The joint does not travel further. The yardstick gets shorter. Every "beyond" number in top-speed cases shifts the same way, and so does the count over 25 mm.

### 5. Rows that test nothing: upheld

- Same peak and distances with and without the dead clamp: 38.7711 V (first board, 0.65 s), 38.6422 V (first, 0.85 s), and all three corrected pairs. The clamp switches on at 40.8 V.
- **This reaches the page.** Its column "Highest voltage with a dead clamp" shows 38.7 V for the corrected board. The branch switch's own diode led the energy back to the battery (37.8 + 0.8 V and a little more). A dead clamp was never needed there, so it was not tested.

### 6. Solver guard: upheld as code reading

- The counter that ended the run after seven tries is gone, and the new rest time is read only in the last line of `settle()`.
- **Slightly worse than reported.** The branch that ignores it, `settle_cap()`, is not a side path. `capacitive()` is true whenever a transistor is on and the model has transistor capacitance, and every drive model here has some.
- **But no hang is shown.** The known failure came with all transistors off, where the rest does work. All stored runs finished.
- A second counter that stops with an error costs one line. Priority low.

### 7. Table as a push: upheld

- `load.py` has no contact, only a torque that ignores the angle. My sums agree: 1.06 × √(8000 × 0.18) = 40 N·m and 1.06 × √(1600 × 0.18) = 18 N·m.
- **Also missing: the lasting push.** At contact the plan still has 0.041 rad to go. Against a stiff table the drive would go on pressing with 400 × 0.041 = 17 N·m, or 41 N at the hand. The modelled table lets go after 0.1 s.

## What the first reader missed

### A. Flux braking is absent from the supply account

- **Where:** see bug 2. It matters for every row above 44.8 V, including the 46.4 V and 46.8 V that the page prints.
- **Also a risk for the test suite's explanation.** The comment in `test_braking_neighbours_do_not_drop_the_main_contactor` says "only the suppressor diodes are left". In that case the diodes never started (46.37 V).
- **Confidence:** high that the code is there and set to 44.8 V. Medium for its share, because the stored rows hold neither the diode energy nor the extra motor current.

### B. The hardest case for the supply is never played

- **Where:** `leg.py:26`. The planned stop is run without supply faults, and its peak voltage is thrown away.
- **Why it matters:** when one joint is frozen, only two joints return energy. In a planned stop all three do, at the same instant. By hand that is up to 3 × 144 = 430 W instead of 290 W.
- **Result that would move:** the highest branch voltage with a dead clamp and a battery that takes nothing back goes **up**. At 47.8 V the drives switch off and only the brakes are left.
- **Confidence:** high that it is not covered, medium for the direction.

### C. "Three joints" has the supply capacitance of four

- **Where:** `leg.py:22` keeps the default neighbour. `supply.py:26-28` gives it 1.2 mF and its own set of diodes.
- **Effect:** the branch has 4.8 mF, not 3.6 mF. From 37.8 to 46.75 V it swallows ½ × 0.0048 × (46.75² − 37.8²) = 1.82 J. Three drives alone would swallow 1.36 J.
- **Result that would move:** peaks with a dead clamp come sooner and slightly higher when no fourth drive hangs on the branch.
- **Confidence:** high for the code, low for the size. A fourth drive is a fair choice, but the page should say so.

### D. The energy error in `load.py` was taken from the smaller term

- The first reader's 9e-12 J a step is right for the curve of the cosine. A larger term comes from line 14, which takes the middle angle from the old speed only.
- **Hand:** the middle is off by a·h²/8 = 158 × (50e-6)² / 8 = 4.9e-8 rad. Times G·sin q (at most about 5.2 N·m here) and 2.35e-4 rad of travel, that is 6e-11 J a step, about seven times more.
- Over 23,000 steps this is at most 1.4e-6 J, still under the 0.00001 J that `SPEC.md` states. **No result moves.**

### Looked for and not found

- Signs, gear side and order of update in `load.py`: right.
- `work`, `lost` and `pushed` use the same travel as the motion, so the account closes.
- Pushes on one joint replace each other instead of adding. No job has two at once.
- The faulted joint is scored as the faulted joint.
- `native.py` compiles again when a source changes. It does not when only a compiler flag changes, as the first reader says.

## Ranked list of what is worth fixing

| Rank | Fix | Why | Load |
|---:|---|---|---|
| 1 | Send the slowing torque in `host.py:40`, then play faults and planned stops again | Real false alarm. It also shortens the yardstick under every "beyond" number | one line, then heavy |
| 2 | Pick a weight and inertia that belong together, or say that the joint is a loaded leg | Changes distances, currents and the planned stop | light, then heavy |
| 3 | Play a planned stop with clamp dead and battery refusing. Use diodes at 44.4, 46.75 and 49.1 V. Store diode energy, extra motor current and each drive's own voltage | The 1 V margin rests on one nominal run of an easier case | light |
| 4 | Different seeds and machines per joint in `leg.py` | "Healthy joints" is one joint today | light |
| 5 | Mark "clamp never needed", and correct the 38.7 V column on the page | The reader is told something that was not tested | text |
| 6 | One-sided spring for the table | Contact and lasting push are both missing | light, then heavy |
| 7 | Say that a fourth drive's capacitor is on the branch | Honest label | text |
| 8 | Second counter in the solver cure | Insurance only | light |

**Do 1 and 2 before any large rerun,** because both change the same tables. `test_joint_all.py` compares the page's leg table with `leg.json`, so page and rows must change together.

## Experiment cards

| Question | Method | Expected by hand | Would change our mind | Load | Priority |
|---|---|---|---|---|---|
| Does slowing torque remove the false alarm? | "Corrected, branch never cut" at 0.65, 0.75, 0.85 s with the new line, and the planned stop alone | No alarm. Planned stop 40 to 48 mm | Alarm stays, or planned stop still over 58 mm | light | 1 |
| What sets the peak voltage? | Three diode values, each with flux braking as set and switched off (margin set negative) | With both limits: 46 to 47.5 V. Without flux braking the peak follows the diode | Same peak with flux braking off | light | 1 |
| Is a planned stop of three joints worse? | Clamp dead, battery refuses, planned stop at 0.75 s | Higher than 46.8 V | Lower than 46.8 V | light | 1 |

## What this review does not cover

- No bug was reproduced by running code. The hand model of the position loop is linear and leaves out gear play and twist.
- The current that flux braking really reaches was not checked against a stored trace. The maker's program also limits how fast current may change, which I did not follow through.
- Whether a real x1 burns energy this way was not checked beyond its source code.
