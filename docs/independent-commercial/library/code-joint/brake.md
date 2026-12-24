# Code review: brake.py and data.py

Written 2026-12-23 by a desk reviewer. Reading and hand sums only. Nothing was run, built or measured.

Files read completely: `independent/commercial/joint/outside/brake.py` and `data.py`. Read in part: `studies/stopspec/circuits.py`, `joint/core.py`, `core.cpp`, `bench/plant.hpp`, `outside/boards.py`, `cases/`, `studies/benchday/`, `studies/holdarm/hold.py`. File paths below are relative to `independent/commercial/`.

## Verdict

**The normal stop is modelled correctly.** The coil held open, switched off, against the 68 V clamp: units, signs, gear side and step order are right. Our hand sums agree with two numbers in the tests, and with the published frozen-program distance within 4 %.

**We found no bug that overturns the main tables of VIRTUALJOINT.** The bugs sit in rarer sequences: a coil switched off before the brake has opened, a coil fed again, and a broken coil wire.

**The larger problem is the spread, not the time-stepping code.** The 24.3 to 31.9 ms range has a slow side and no fast side. The torque range has almost no weak side. The first can make a good brake fail the bench check. The second makes the simulated machines better than the maker promises.

| # | Suspected bug | Can it move a published number? | Confidence |
|---|---|---|---|
| 1 | No fast brakes in the range | Yes: low end of the prediction, and the bench-day mark | high |
| 2 | Few weak brakes, and weak is never tied to slow | Yes: the statistical distances, towards worse | high for the code, medium for the size |
| 3 | A brake switched off before it has opened lets go | Only with `squeezed=False` | high for the code, low for any published effect |
| 4 | A coil fed again opens or closes the brake in one step | Possibly HOLDARM | high for the code, low for the effect |
| 5 | The current reading is 0 when the minus switch sticks | No. It hides a check the board could have | high |
| 6 | A broken coil wire dies at the clamp's speed | Hardly | medium |
| 7 | One fault at a time | Not today | high |
| 8 | Bench day: the model has a coil circuit the page does not ask for | Not in simulation. It could spoil the real day | high for the gap, medium for the times |

## Words

- **Grip time:** from switching the coil off to 90 % of the braking torque.
- **Clamp:** a part that lets the coil voltage rise to a set limit, so the current dies fast.
- **Squeezed:** the model's shortcut in which the brake is open and its coil settled the moment it is fed.
- **Drop-out level:** the coil current at which the brake begins to let its plate go. The code assumes half the holding current.

## The normal stop, worked by hand

Inputs: mayr B.8981.EN p. 15 (8 V, 6.7 W) and p. 18 (15 / 20 ms on the DC side, 60 / 90 ms on the AC side).

1. Resistance = 8² / 6.7 = 9.55 Ω. Holding current = 8 / 9.55 = 0.838 A.
2. Time constant = 45 ms / ln(8.8 / 4.8) = 74.2 ms. Inductance = 0.709 H.
3. Voltage level that goes with 90 % torque = 8.8 × e^(−70 / 74.2) − 0.8 = 2.63 V, or 0.275 A.
4. Fall to the drop-out level against 68 V = 74.2 × ln(76 / 72) = 4.01 ms.
5. Fall to the 90 % level = 74.2 × ln(76 / 70.63) = 5.44 ms. Mean grip time = 25.4 ms.
6. For a 28 ms machine the slowness factor is 28 / 25.44 = 1.10. Torque starts at 1.10 × 19.01 = 20.9 ms and reaches 3.6 N·m at 28.0 ms.

**Program frozen at top speed, 4.7 rad/s downwards, nominal machine:**

- Inertia at the joint = 0.18 + 5.69e-4 × 15² = 0.308 kg·m². Friction = 0.61 + 0.119 × 17.28 = 2.66 N·m.
- Falling: (17.28 − 2.66) / 0.308 = 47.5 rad/s². Braking: (60 + 2.66 − 17.28) / 0.308 = 147 rad/s².
- The torque ramp acts like a step at about 24.6 ms, including 0.2 ms to notice.
- Until then: 4.7 × 0.0246 + ½ × 47.5 × 0.0246² = 0.130 rad. Speed = 5.87 rad/s.
- Stopping: 5.87² / (2 × 147) = 0.117 rad. Total 0.247 rad = **99 mm** at the hand.
- `joint/SPEC.md` prints **102.9 mm**. The gap of 4 % fits gear play and wind-up, which the hand sum leaves out.

## Suspected bugs

### 1. The range of grip times has no fast side

- **Where:** `joint/outside/data.py:40`, `grip_s=u(24.28e-3, 31.85e-3)`, from `studies/stopspec/circuits.py:163`.
- **What it does:** the slow end is multiplied by 1.2. The fast end is not multiplied by 0.8.
- **What it should do:** the maker calls ±20 % typical (B.8981.EN, 2023-11, p. 18). The docstring of `brake.py` also says "all +-20%". The fast end is 0.8 × 24.28 = **19.4 ms**.
- **Hand example:** a 5.5 N·m brake at 19.4 ms has a factor of 19.42 / 25.44 = 0.763. Torque starts at 14.5 ms. It reaches 2 N·m at 14.5 + 4.91 × (0.364 / 0.9) = **16.5 ms**. The bench-day mark is 18.6 to 30.2 ms (`studies/benchday/marks.json:16`). The kit would call this good brake too quick.
- **Published numbers that move:** the prediction "frozen: brake grips after 25 / 28 / 32 ms" in VIRTUALJOINT. Its low end should be near 20 ms. As it stands, a fast and healthy brake would count against the prediction.
- **Direction:** distances get better, not worse. At 5.9 rad/s, 4.9 ms is 11 mm at the hand. **The slow end is not proven either:** see [times](../brakes/times.md), which asks for a 45 ms stress case.
- **Confidence:** high. The missing factor is also noted in times.md. The effect on the bench mark is new here.

### 2. Weak brakes are rare, and weakness is never tied to slowness

- **Where:** `data.py:40`, `nm=4. * u(1., 1.75) * (.9 if c > 60 else 1.)`, drawn independently of `grip_s`.
- **What it does:** torque is spread evenly from 4 to 7 N·m. The average machine has 5.5 × (1 − 0.1 × 0.556) = 5.2 N·m. Below 4 N·m comes only 0.556 × 0.148 = 8 % of machines: about 1 of 16. None is below 3.6.
- **What it should do:** three things.
  - The maker calls 4 N·m a limit that is very likely but not guaranteed (p. 15, note 3). The average of real brakes is not published. An even spread is our guess, and a kind one.
  - The hot reductions are 10 / 20 / 30 % above 60 / 80 / 100 °C. The code stops at 10 %. The lowest should be 4 × 0.7 = 2.8 N·m if the brake is as hot as the winding. This part is already admitted in PARTS.md and VIRTUALJOINT.
  - Another maker's brake grips later when set to a lower torque (times.md, finding 5). Independent draws make "weak and slow" rarer than it may be. If each is the worst tenth, together they are 1 % of machines, and up to 10 % if fully tied.
- **Hand example:** stopping from 5.87 rad/s takes 0.117 rad with 4 N·m. With 5.2 N·m it is 5.87² / (2 × (78 + 2.66 − 17.28) / 0.308) = 0.084 rad. That is 13 mm less at the hand. With 2.8 N·m it is 0.194 rad, 31 mm more than with 4 N·m.
- **Published numbers that move:** the middle and worst distances over the 16 machines, towards worse. The project's own test says 29 mm for the hot brake, which agrees with our 31.
- **Confidence:** high for what the code does. Medium for the size, because the true spread is unknown.

### 3. A brake that has not opened yet lets go when it is switched off

- **Where:** `brake.py:28-33`, only with `squeezed=False`.
- **What it does:** after switch-off the torque is always computed as a rise from zero. The code does not ask how far the brake had opened.
- **What it should do:** remember the last share of torque, and never fall below it while the coil is off.
- **Hand example:** feed the coil at 0 and switch it off at 30 ms.
  - The plate has not moved: opening begins at 0.8 × 70 = 56 ms. Torque is 4 N·m.
  - Coil current is 2.51 × (1 − e^(−30 / 74.2)) = 0.835 A. The fall to drop-out takes 3.99 ms.
  - The code now gives **0 N·m** until 1.10 × (3.99 + 15) = 20.9 ms, and 3.6 N·m only at 28 ms.
  - An arm at rest with its drive off falls ½ × 47.5 × 0.0209² = 0.010 rad = **4 mm** before torque returns. In reality the brake never let go.
- **Published numbers that move:** none that we know of. The virtual joint always uses the squeezed form. The bench-day study uses `squeezed=False`, but its steps normally keep the coil on far longer than 70 ms. A bench day that is aborted within 70 ms of opening would be shown too pessimistic.
- **Confidence:** high for the code.

### 4. Feeding the coil again moves the brake in one step

- **Where:** `brake.py:27-29`.
- **What it does:** two opposite errors.
  - *Squeezed:* a closed brake opens at once. Torque goes from 4 to 0 N·m in one 50 µs step. The maker's opening time is 70 ms.
  - *Not squeezed:* an open brake that lost its coil for 1 ms gets its opening clock restarted. Torque jumps from 0 to 4 N·m and stays there for 56 ms. In reality it would have stayed open.
- **What it should do:** keep one state for the plate, and start each movement from where the plate is.
- **Where it could matter:**
  - The stop board does not feed a coil again after a stop. A gap in the health pulses shorter than one 0.5 ms rule tick could do it, but no torque has built up by then.
  - `studies/holdarm/hold.py:179` builds its second brake squeezed. Its permission (`hold.py:122`) ends when the drive reports a fault or stays silent for 10 ms, and can come back. The second brake would then open at once, 70 ms too early, so the arm would be free sooner than in reality. We did not check whether any published HOLDARM run does this.
- **Confidence:** high for the code, low for any effect on results.

### 5. The coil current reads 0 when it is still flowing

- **Where:** `brake.py:43`, `pins()`.
- **What it does:** it reports the current only while the coil is ordered on.
- **What it should do:** with `minus_stuck_on`, the current circles through the minus switch, the resistor under it and diode D5. The resistor sees it all the way down.
- **Hand example:** 20 ms after switch-off the real reading would be (8.8 × e^(−20 / 74.2) − 0.8) / 9.55 = **0.62 A**. The code says 0.
- **Second layer:** `outside/boards.py` replaces the reading by a healthy 0.84 A whenever the coil is ordered off. So no rule could use it anyway.
- **Why it matters:** this fault is the worst in the top-speed table (258 / 324 mm). In a planned stop only 6 of 16 machines noticed it. A rule "current still above 0.4 A at 10 ms after switch-off" looks possible: healthy current against the clamp is gone after 74.2 × ln(76 / 68) = 8.3 ms. The model cannot test that rule today.
- **Published numbers that move:** none now.
- **Confidence:** high for the code. The diode path is from [STOPBOARD](../../topics/STOPBOARD.md), a paper design.

### 6. A broken coil wire behaves like a clamped coil

- **Where:** `brake.py:26, 31`, mode `coil_open`.
- **What it does:** the current falls against 68 V, so the brake grips after 28 ms.
- **What it should do:** a broken wire stops the current almost at once. By the model's own rule the grip then comes at 1.10 × 20 = **22 ms**. An arc at the break could make it slower. Unverified.
- **Published numbers that move:** "brake closes by itself", by about 6 ms of brake against motor. The distances there are 0.0 to 2.6 mm, so hardly.
- **Confidence:** medium.

### 7. The brake can have only one fault

- **Where:** `brake.py:39`, `self.mode`.
- **What it does:** a second fault replaces the first. Ending any fault ends all of them, except `weak`. A stuck switch that appears while the current is already falling changes nothing, because the times are fixed at switch-off (`brake.py:32`).
- **Published numbers that move:** none. No case in `cases/faults.py` puts two of these on one brake.
- **Confidence:** high.

### 8. The bench-day model assumes a coil circuit that the bench-day page does not ask for

- **Where:** `studies/benchday/hidden.py:24` uses this brake model. `studies/benchday/hardware.py:8` only says the owner brings a relay for the coil. The [bench-day page](../../topics/BENCHDAY.md), line 49, asks for "a switch for the brake coil".
- **What it does:** the model gives 24 V for 0.14 s, then 8 V, and a 68 V clamp at switch-off.
- **What it should do:** either the page asks for exactly that circuit, or the model plays the simple relay. We found the clamp named only in a hint inside `marks.json:16`.
- **Hand example, mean grip time for the same healthy brake:**

| Coil circuit | Extra fall of the current | Grip time |
|---|---|---:|
| 8 V, 68 V clamp (the model) | 74.2 × ln(76 / 70.6) = 5.4 ms | 25 ms |
| 24 V held, 68 V clamp | 74.2 × ln(92 / 70.6) = 19.6 ms | 40 ms |
| 8 V, plain diode | 70 ms, from the maker's table | 90 ms |
| 24 V held, plain diode | 74.2 × ln(24.8 / 3.43) = 147 ms | **167 ms** |

- **Published numbers that move:** none in simulation. On the real day a good brake on a simple relay would be called slow. That errs to the safe side, but it wastes the day.
- **Confidence:** high that the page is silent, medium for the times.

### Small things

- **Stuck minus switch, range:** the docstring says 90 to 108 ms. Drawn machines give 90 × 0.954 = 86 to 90 × 1.252 = 113 ms. The slowness factor also carries the spread of the drop-out level, which should not touch the diode case. About 5 %.
- **The maker's 15 and 20 ms already contain the current's fall against up to 1200 V.** The code adds the whole fall again: 0.3 ms too much. Harmless.
- **Docstring, "torque rising with speed":** the maker's table goes the other way. Page 16 takes off 15 % above 2500 rpm. That is 17 rad/s at the joint. Our falls reach about 6, so nothing moves.
- **Stale line:** the bench-day page still shows a brake mark of 12 to 33 ms. `marks.json` now says 18.6 to 30.2.
- **`leg.py`** uses three nominal machines with the same seeds. The three joints then have identical sensor noise. No statistic is claimed there.

## Hidden assumptions

1. **The 15 ms of dead time is the same with a slow current as with a fast one.** The code needs this to get 74 ms from the maker's two pairs of times. If the slow case had no dead time at all, the time constant would be 60 / 0.606 = 99 ms, and the clamp would add 6.8 ms instead of 5.4. So up to 1.4 ms × 1.1 more. Small, and on the bad side.
2. **The coil is cold.** At 110 °C copper has about 35 % more resistance. Holding current falls from 0.84 to 0.62 A. The brake then grips about 2 ms sooner, and it is held open with less in reserve. The maker's statement for a hot coil was not looked up: unverified.
3. **Every machine drops out at half the holding current.** The circuit study tries 0.3 to 0.7. In the drawn machines this hides inside `grip_s`. It matters only for a plus switch stuck at 24 V: 53 ms in the code against 38 to 81 ms in the study.
4. **The clamp is always 68 V.** Its data sheet gives 64.4 to 71.2 V (STOPBOARD.md). That is ±0.3 ms.
5. **A stop comes at least 0.5 s after the brake opened.** In the first 0.6 s the coil still carries more current. By the project's own circuit study a stop then takes 33 to 64 ms. In the virtual joint, moves start at 0.55 s, so this is mostly true. Faults placed at the very start are too kind.
6. **The same friction at rest and turning,** no play in the brake's hub, no wear.
7. **The load.** 17.28 N·m with 0.18 kg·m² (`data.py:21`) fits only a compact mass of 17 kg or more, about 0.10 m from the joint. A 4.4 kg weight at the 0.4 m hand has 0.70 kg·m². This is the largest doubt in `data.py`, and [rank](../guesses/rank.md) already covers it. Our own sum gives the same: about 145 mm instead of 99.

## What is right, and how we checked

- **Gear side.** The brake acts on the motor shaft (`core.cpp`, `bench/plant.hpp:220`). 4 N·m × 15 = 60 N·m at the joint. The brake rotor's 25.6e-6 kg·m² is counted once.
- **Signs with a stuck plus switch.** The clamp sits from the minus wire to ground, so 68 − 24 = 44 V work against the current. By hand: 74.2 × ln(68 / 46.6) = 28.0 ms, plus 20, times 1.10 = 52.8 ms.
- **Step order.** The coil line is set before the brake, and the brake before the motor. Torque is taken at the middle of the step. The current uses the exact exponential, so the step size does not matter.
- **The first moment.** Before the coil is ever fed, the brake gives full torque.
- **Two test numbers by hand.** Time to 2 N·m: 20.1 ms for 7 N·m at 24.28 ms, and 28.8 ms for 3.6 N·m at 31.85 ms. `tests/test_benchday.py` states the same.
- **A weak brake is not scored as gripping.** `scoring.py` asks for 90 % of the healthy torque, or for the motor to be off and the shaft still. That is strict.
- **Nothing is leaked.** The board gets the current from the step before, and never the torque or the fault. The reading has no noise, which is a small gift.
- **Winding numbers (`hot`).** At 110 °C: 0.024 × 1.334 = 0.0320 Ω and 0.083 × 0.945 = 0.0785 N·m/A. `r_err` and `kt_err` are "believed divided by true, minus 1", and `studies/capstone/joint.hpp:45-52` uses them that way.
- **Gains.** 400 / 15² = 1.78 N·m/rad at the motor. Damping 1.4 × √(k × J) is 0.7 of critical. The factor 2π for the maker's per-turn units is right.
- **Random numbers.** Each machine has its own stream. The angle and force sensors use neighbouring seeds with different tags, so they do not share noise.

## Test proposals

Described only. All are light, except where noted. Do not edit the locked prediction. Make a second one with the corrected range.

| Bug | Test | Expected by hand |
|---|---|---|
| 1 | Draw 1000 machines and look at the lowest `grip_s` | Under 20 ms after a fix, 24.3 now |
| 1 | Give the bench-day judge a 5.5 N·m brake with 19.4 ms | PASS after a fix. Now 16.5 ms against a mark of 18.6 |
| 2 | Replay the frozen program at top speed with 2.8, 4 and 5.2 N·m | About +31, 0 and −13 mm against 4 N·m |
| 2 | Draw torque and grip time tied together, then replay the 16 machines | Worst distances grow, middle ones hardly |
| 3 | `squeezed=False`, coil on for 30 ms, then off | Torque never leaves 4 N·m |
| 4 | Not squeezed: open and settled, coil off for 1 ms, then on | Torque stays 0 |
| 4 | Squeezed: closed for 100 ms, then on | Either 70 ms to open, or an error that says the shortcut does not cover this |
| 4 | Count how often the second brake's coil is fed again in HOLDARM runs | 0 means no published number is touched |
| 5 | `minus_stuck_on`, coil off, read `pins()` at 20 ms | 0.62 A |
| 6 | `coil_open` on a held brake | Grip at 22 ms, current 0 at the next step |
| 7 | Inject `minus_stuck_on`, then `no_grip`, then end `no_grip` | The stuck switch is still there |
| 8 | Play the bench day with 24 V held and a plain diode | Grip about 167 ms, verdict "slow brake" |

**Do first:** write the coil circuit into the bench-day page (bug 8) and correct its mark (bug 1). Both can reject a good brake on the first real day. Then count the HOLDARM re-openings (bug 4).

## Limits of this review

- We ran nothing. Bugs 3 to 8 come from reading the code.
- We did not read the whole plant solver, the drive code or every caller.
- Mechanical sums use a stiff gear without play.
- No brake was measured by anyone in this project. Whether real brakes follow this model is unknown.

**Sources:** mayr B.8981.EN, issue 2023-11, pp. 15, 16 and 18, local copy `docs/datasheets/revc/mayr-8981.pdf`, and issue 2022-11, `docs/datasheets/rev-e/mayr8981.pdf`. Project code and pages as named.
