# Desk review: `predict.py` and `run.py`

Code reading and hand sums only, on 2026-12-23. Nothing was run. All numbers about the joint are simulation or estimates, never measurements.
Paths are inside `independent/commercial/joint/` unless a longer one is given. "Page" means `topics/VIRTUALJOINT.md`.

## Verdict

- **The arithmetic of the prediction is sound. Its pass mark is not.** By the prediction's own rule ("two or more outside means the model is wrong"), 7 of the 40 simulated machines that made the ranges would themselves be called wrong.
- **One line cannot match a real joint.** "Robot computer silent: 18.5 to 18.5 ms" has no width because the fault always strikes at the same tick of the computer's clock. A real reading falls anywhere from about 18.4 to 20.4 ms.
- **The healthy stop is probably too long by 10 to 17 mm.** The simulated computer slows the arm but does not tell the drive how much torque that takes. This moves every "beyond a planned stop" number.
- **"Behind the plan" is mostly the arm hanging in play and gear twist.** On the way down that is ahead of the plan, not behind it.
- **Four of the ten lines mainly repeat an input or a setting.** They test bought parts, not the joint model.
- We found no wrong unit and no wrong gear side in the two files.

Before ordering parts, write a second prediction under a new name with bugs 1 to 5 repaired. The locked file should stay as it is.

## Suspected bugs, most important first

### 1. The rule "two of ten outside means wrong" rejects good models

- **Where:** `predict.py:43`, text `wrong_if`.
- **What it does:** it treats the ten readings as separate tests and expects one miss in ten.
- **What is wrong, by hand:**
  - If the ten were independent and each had a 10 % chance of missing, two or more misses have a chance of 1 − 0.9¹⁰ − 10 × 0.1 × 0.9⁹ = 1 − 0.349 − 0.387 = **26 %**.
  - The ranges are also narrower than "90 %" for a new machine. With 40 machines, `np.percentile` puts the ends at ranks 2.95 and 38.05. A new machine lands between them with a chance of (38.05 − 2.95) ÷ 41 = **86 %** on average, not 90 %.
  - With 14.4 % misses, two or more have a chance of about 43 %, if independent.
  - They are not independent. We counted the stored rows. Seven machines have two or more readings outside: 104, 106, 108, 125, 136, 137 and 139. That is **17.5 %**, on the very machines that set the ranges, with perfect instruments.
  - Frozen distance and silent distance are nearly one number. Their difference is 34.2 mm on machine 100 and 34.0 mm on machine 139.
- **What it should do:** group the readings that share a cause, set the joint pass mark from simulated machines, and add the error of each instrument.
- **What moves:** no published number. The conclusion drawn from the bench would be wrong too often, towards "the model is wrong".
- **Confidence:** high. It is arithmetic on the stored file. [reality/faults.md](../reality/faults.md) had already said that the readings share causes. The counts are new.

### 2. Every fault strikes at the same clock tick

- **Where:** `predict.py:15` (`T = .75`) and line 21, with `host.py:6` and `host.py:31-33`.
- **What it does:** the computer sends orders every 2 ms, and 0.75 s is exactly tick 375. The silence begins just before that order, on every machine. The last order left at 0.748 s.
- **Hand example:** arrival 0.7483 s + 20 ms permission (`image/settings.py:9`) = 0.7683 s, so 18.3 ms after the fault. One control step and the 0.25 ms rows of the trace make it 18.5 ms.
- **If the silence begins just after an order instead,** the wait is 20.3 ms plus the same small steps.
- **What it should do:** draw the moment of each fault at random inside the 2 ms period, for each machine. `cases/play.py` already uses random moments for the big fault table.
- **What moves:**
  - `silent_off_ms` becomes about 18.4 to 20.4 ms. The published 18.5 to 18.5 is almost certain to fail on a good joint. That uses up the one miss that bug 1 allows.
  - With that miss certain, one more is enough to fail. 14 of the 40 stored machines have at least one other reading outside, which is **35 %**.
  - `silent_mm` rises by 0 to 3.8 mm, 1.9 mm on average (4.69 rad/s × 0.4 m × 2 ms = 3.75 mm).
  - `planned_stop_mm` rises by a similar 0 to 3.8 mm, because the stop message now meets its tick without waiting (bug 6 has one exception).
- **Confidence:** high for the missing width, medium for the exact ends.

### 3. The planned stop asks for a hard slow-down without the torque for it

- **Where:** `host.py:40`. It sets `a = 0.` during the stop, although the speed order falls by 100 rad/s². Line 41 uses `a` for the torque that is sent ahead of the error (feedforward).
- **What it should do:** use `a = -d` while the arm is slowing and 0 afterwards. Normal moves do send their acceleration.
- **Missing torque:** (0.18 + 5.69e-4 × 15²) kg m² × 100 rad/s² = 0.308 × 100 = **30.8 N.m** at the joint. The position loop must build it from an error.
- **Hand example, median machine, brake grip 26 ms after the slow-down begins:**
  - Loop: 400 N.m/rad on 0.308 kg m² gives 36 rad/s, damping 0.7.
  - Extra angle at grip: 100 ÷ 36² × 0.28 = 0.0214 rad = **8.5 mm**.
  - Extra speed at grip: 1.25 rad/s, so 3.34 instead of 2.09 rad/s.
  - Extra brake distance at 212 rad/s²: (3.34² − 2.09²) ÷ 424 = 0.016 rad = **6.4 mm**.
  - Sum about **15 mm**. With the weakest brake it is about 17 mm. The second part is an upper value, because the drive still helps after the brake grips.
- **Cross-check:** a perfect stop by the same sums takes 44 mm. The file says 65 mm. The missing torque explains most of the gap.
- **Can the drive do it?** Holding and slowing together need 17.3 + 30.8 = 48 N.m, about 39 A at 1.225 N.m/A. The limit is 60 A.
- **What moves:** `planned_stop_mm` down by 10 to 17 mm. `frozen_beyond_mm` (32 mm) **up** by the same amount. The other "beyond a healthy stop" figures on the page also go up when the arm was moving fast. More machines would then pass the 25 mm mark in `cases/scoring.py:8`.
- **Confidence:** high that the term is missing, medium on the size. We found no text that says it was left out on purpose. A simple real computer might also leave it out. Then the page should say so.

### 4. "Behind the plan" has lost its sign, and mostly measures sag

- **Where:** `predict.py:23` (`abs(q['j0.q'] - q['j0.plan'])`) and the text in line 16.
- **What it does:** it takes the largest distance in either direction and calls it "behind".
- **Why that misleads:** the drive steers the motor angle, and it is told `q × 15` with no allowance for sag. The arm therefore hangs below the plan by half the play plus the twist. While lowering, below is *ahead*.
- **Hand example, nominal machine at rest:** play 0.010 ÷ 2 = 0.005 rad, twist 16.5 ÷ 1614 = 0.0102 rad. Together 0.0152 rad = **6.1 mm**. Friction can hide up to 2.57 ÷ 400 = 0.0064 rad = 2.6 mm of it. The published middle is 7.4 mm.
- **Soft gear, large play, end of the lowering:** 0.015 + 21.7 ÷ 807 = 0.042 rad = 16.8 mm. The worst stored machine has 18.6 mm.
- **On a bench:** if the joint sensor is set to zero with the arm hanging, this sag disappears from the reading.
- **What it should do:** store three signed numbers: sag at rest, largest lag, largest lead. Say how the sensor is zeroed.
- **What moves:** the reading could drop by about 6 mm from the zeroing alone, more than half the width of the published range (2.6 to 12.7 mm).
- **Confidence:** high for the lost sign, medium that sag dominates. No trace was opened.

### 5. The list of inputs is not complete, although it says it is

- **Where:** `predict.py:26-30`. The text says "Everything that decides the numbers".
- **Missing files that change numbers:**
  - `studies/stopspec/circuits.py`. `outside/brake.py` takes the brake's coil and times from it.
  - `bench/seeds.json` and `bench/bm.py`. They decide which 40 machines are drawn.
  - `openstack/twin/__init__.py`. It holds the dead time and losses of the drive board.
  - `predict.py` itself, left out in line 29. It holds the moment, the time windows and the percentiles.
- **Hand example:** change the maker's 20 ms grip time in `circuits.py`. The brake then ramps differently, and `check` still says "inputs the same". The time to 90 % would stay, because `grip_s` sets it. The distances would move.
- **What it should do:** list these files, and the versions of Python, NumPy and the compiler.
- **What moves:** nothing today. Three machines were replayed with the same digits. A later change could go unseen.
- **Confidence:** high. The stored list was read.

### 6. The stop message is compared without a tolerance

- **Where:** `host.py:27`: `t >= stop_t + TOLD_S`. The same file allows 1e-9 s in line 31.
- **What it does:** in the prediction, both sides are 0.752 s and that moment is also an order tick. If rounding puts the sum a hair above the clock, the message is heard one step later and waits a full 2 ms for the next tick.
- **What it should do:** use the same tolerance as line 31.
- **Hand example:** 2 ms × 4.69 rad/s × 0.4 m = **3.75 mm** in `planned_stop_mm`, decided by the last binary digit.
- **What moves:** `planned_stop_mm` and `frozen_beyond_mm`, in opposite directions. Random moments (bug 2) make it harmless.
- **Confidence:** high that the tolerance is missing, low on whether it bites today. That needs one print.

### 7. `run smoke` and `run all` can end with "good" when something is wrong

- **Where:** `run.py:20-23, 46, 53` and `predict.py:65`.
- **What it does:**
  - `smoke` prints the stop, the false stops and the energy that does not add up. It judges none of them. Its exit code depends only on the checksum.
  - A missing prediction file also counts as good (`run.py:53`).
  - `check` finds changed inputs, prints them, and still ends with "good". So `all` can say "all parts ran" over a prediction whose inputs have changed. `all` never calls `replay`.
- **Hand example:** a build in which the brake never closes prints a long distance and still exits with 0.
- **What it should do:** fail if the frozen joint is not held, a healthy job is stopped, or an energy account exceeds the limits in `SPEC.md` ("Energy"). Report changed inputs with a separate exit code.
- **What moves:** no published number. Other tests may catch such a build. We did not review them.
- **Confidence:** high.

### 8. A bad run could enter the ranges without a mark

- **Where:** `predict.py:22-23`.
- **What it does:** `score()` also returns `held` (did the arm stay stopped) and `by` (who acted). `machine()` drops both, and never looks at the energy account. False stops are checked in two runs only (`free` and `full`). The `hold` run, and the time before the fault in the others, are not checked.
- **Hand example:** a brake that slips slowly until the job ends would give a finite distance at 1.15 s. It would be averaged in as a stop.
- **What it should do:** store `held`, `by`, the worst energy account and `stopped_t` of all five runs, and refuse to write a prediction if one is bad.
- **What moves:** probably nothing today. All 40 stored machines have grip times from 24.75 to 31.75 ms and distances that fit the hand sum below.
- **Confidence:** high for the gap, low that it hid anything.

### 9. `run all NAME` ignores the name

- **Where:** `run.py:54`: `sys.argv[3:4]`.
- **What it does:** `run all --stream selection` works. `run all selection` silently runs `confirmation`, for two hours or more.
- **What it should do:** refuse words it does not know.
- **What moves:** nothing, if the documented form was used. **Confidence:** high.

## Hidden assumptions

- **Four lines mostly give back what was put in:**

| Line | Input or setting | Range of the input | Published |
|---|---|---|---|
| Highest voltage | clamp level, drawn 40.4 to 41.2 V (`outside/data.py:41`) | 40.44 to 41.16 V | 40.42 to 41.12 V |
| Brake grips after | `grip_s`, drawn 24.28 to 31.85 ms, + 0.2 ms | 24.9 to 31.7 ms | 25.0 to 31.75 ms |
| Brake coil off after | health timer, drawn 0.17 to 0.29 ms, less up to one 0.05 ms step | about 0.13 to 0.28 ms | 0.15 to 0.25 ms |
| Silent, lets go after | 20 ms permission | one value | 18.5 ms |

  If they match on the bench, that says the parts are as specified. It says little about friction, inertia or the motor.
- **The coil time comes in steps of 0.05 ms,** the simulation's own step. The real timer has no steps. A good reading of 0.14 or 0.27 ms would count as a miss.
- **The holding current is for one way of arriving.** The brake opens under a resting arm, so friction helps the motor. After a lift the same joint could need about 15.6 A. [guesses/mechanics.md](../guesses/mechanics.md), finding 14, has the sum. We agree with it.
- **"Can be read on a bench" is too generous** (`predict.py:7`). Hand positions come from the simulation's exact angle. The planned sensor answers 1 ms late, which is 1.9 mm at top speed. A voltmeter is too slow for a voltage peak. "Brake grips" means 90 % of its torque, which none of the four listed instruments shows directly.
- **The peak voltage includes a second drive** that takes up to 300 W and returns up to 200 W (`outside/data.py:41`, `outside/supply.py:21`). The first bench has one joint.
- **The winding is anywhere from 20 to 110 °C** (`outside/data.py:39`). A first bench run is near room temperature, so the current range is wider on the hot side than that day needs.
- **All stops are at one angle, one speed and one direction:** level, 4.69 rad/s, downwards.
- **The prediction is not in Git.** The whole `joint/` folder is untracked, so nothing outside this computer shows its date. The page already asks for a commit before ordering.

## Right, and checked by hand

- **Top speed is at 0.75 s.** 1.875 × 1 rad ÷ 0.4 s = 4.69 rad/s, at the middle of a move that starts at 0.55 s.
- **Holding current.** Load 17.28 × cos 0.3 = 16.5 N.m. One ampere gives 15 × 0.0817 = 1.225 N.m at 50 °C. Without friction that is 13.5 A, with full help from friction 11.4 A. The middle is 11.7 A.
- **Frozen distance, nominal machine.** Free fall for 28 ms: 0.133 + 0.020 rad. Braking at about 154 rad/s² from about 5.6 rad/s: 0.10 rad. Sum 0.253 rad = 101 mm. `SPEC.md` has 102.9 mm.
- **Silent minus frozen.** 18.3 ms more at 4.69 rad/s is 34.3 mm. The rows show 34.0 and 34.2 mm.
- **Gear side.** Friction and stiffness are at the joint, the brake is on the motor shaft (× 15), rotor inertia is × 15². The code agrees with this.
- **Fair comparison.** Fault run and planned stop use a fresh copy of the same machine with the same random seeds.
- **What the computer knows.** It plans with nominal load and inertia, not the machine's own (`host.py:38, 41`).
- **Seeds.** The angle and force sensors get different seeds. In this prediction we found no random stream shared by two parts that should be independent.
- **The file is never overwritten,** and it is not written if a listed input changes during the run (`predict.py:37, 40`).

## Test for each bug (described, not coded)

| Bug | Test | Expected | Load |
|---|---|---|---|
| 1 | Draw 200 new machines. Count how many have two or more readings outside the locked ranges | Well above 10 %. Under 5 % would change our mind | heavy |
| 2 | Same machine, silence at 0.7500, 0.7505, 0.7510 and 0.7515 s | Switch-off time changes by up to 2 ms. A constant 18.5 ms would change our mind | light |
| 3 | Same machine, planned stop with and without the slow-down torque | 10 to 17 mm shorter with it. Under 3 mm would change our mind | light |
| 4 | Store the signed distance at rest, while lowering and at the end. Then set play to 0 and stiffness × 100 | Below the plan at rest by 3 to 9 mm. Almost gone with the stiff gear | light |
| 5 | Change one number in a copy of `circuits.py`, then in the seeds file | `check` must name each file. Today it names neither | light |
| 6 | Order the stop at 100 different whole steps, print when the computer hears it | Always 2.00 ms later. Any 2.05 ms proves the bug | light |
| 7 | Plant a brake that never closes and run `smoke`. Then remove the prediction file | Both must fail. Today both pass | light |
| 8 | Plant a brake with a tenth of its torque in one machine and call `make` in a scratch folder | It must refuse. Today it would write | heavy |
| 9 | `run all selection` | An error message at once | light |

## What this review does not cover

The motor and bridge solver, the maker's control code, the stop board's rules and the supply were read only where a question led there. No recorded trace was opened. The sums for bugs 3 and 4 treat the joint as one stiff mass, so they give the size and direction, not the last millimetre.
