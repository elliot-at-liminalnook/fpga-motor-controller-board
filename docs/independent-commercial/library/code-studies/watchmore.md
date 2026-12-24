# Desk review of the extra stop rules (studies/watchmore)

**Verdict: the four stop rules are coded as the page describes them. I found no wrong sign, unit or gear side in `rules.c`.**
The weak spots are in the evidence around the rules:

- "No false stop in 975 hours" for the torque rule rests on a small model that came 2 % short of the limit. That model reads about 3.5 % lower than the full one.
- The headline "144 → 126 of 304" depends on which faults were picked. A known fault that no new rule can see was left out.
- The phase-current table uses the wrong electrical angle.

Reviewed 2026-12-23 by reading only. Nothing was compiled or run. All project numbers are **our simulation**. Hand sums below are marked as such.
Files: `independent/commercial/studies/watchmore/`, page [WATCHMORE](../../topics/WATCHMORE.md). Short paths below are in the study folder.

Words: *near* is how close a run came to a limit (1 = alarm). *Small model* is `quick.c`. *Full joint* is the simulation that executes the maker's control code. *Told torque* is what the drive reports, worked out from its current.

## Suspected bugs, most important first

### 1. The torque rule's "0 of 1000 machines" has no margin left

- **Where:** `quick.c:32`, `results/hours.json`, `results/agree.json`; the claim is in WATCHMORE, "In the small model".
- **What it does:** the largest healthy near was 0.978 of 60 N·m. On the same development runs the full joint's largest was 0.5256 and the small model's 0.5073.
- **Hand sum:** 0.5256 / 0.5073 = 1.036. Then 0.978 × 1.036 = 1.013, which is over the limit.
- **The page's reason is not a real cap.** It says today's board stops the arm before a push gets stronger. Today's limits are 0.10 rad off the path and 1.5 rad/s too fast (`joint/outside/boards.py`, `LIMITS`). The angle loop is 400 N·m/rad and 1.4 × √(400 × 0.308) = 15.5 N·m·s/rad (`joint/outside/data.py`, `heavy`). Together: 400 × 0.10 + 15.5 × 1.5 = 40 + 23 = 63 N·m, over 60.
- **The small model has only the 0.10 rad stop,** not the speed stop. The arm's speed error is not limited there at all.
- **It should:** treat the result as "at the limit", not "quiet", and correct for the known difference between the models.
- **Moves:** "0 of 1000, at most 0.3 %" for the torque rule, probably up. This rule switches the drive off at once, so a false stop drops the arm until the brake grips.
- **Confidence:** high for the arithmetic. Medium that alarms would appear, because the 3.6 % compares two maxima that may come from different runs.

### 2. The small model leaves out the motor's torque loss at high current

- **Where:** `quick.c:28`, `quick.py:17`. The page and the file's own "Left out" list do not mention it.
- **What it does:** motor torque is told torque × one constant. The full joint weakens the magnet flux by 1 / (1 + (i / 258 A)²) (`flux_half_a` in `data.py`, used in `bench/plant.hpp:126`).
- **Hand sum:** at 60 A the factor is 1 / (1 + 0.0541) = 0.949. Of 74.7 N·m told, 3.8 N·m do not exist. At 40 A it is 2.3 %, or 1.2 N·m of 49.8.
- **Why it matters:** the force rule sees missing torque as friction. Take a steady lift at 60 A with friction 2.4 times nominal (1.46 N·m + 28.5 % of the load), the highest that healthy machines have:

| | Sensor torque F | Told minus F | Room, 2.5 + 0.3 F | Result |
|---|---:|---:|---:|---|
| Without the loss | (74.7 − 1.46) / 1.285 = 57.0 | 17.7 | 19.6 | quiet |
| With the loss | (70.9 − 1.46) / 1.285 = 54.0 | 20.7 | 18.7 | 2.0 over, warns after 0.05 / 2.0 = 25 ms |
| With the loss, winding at −10 °C (magnets 2.2 % stronger) | 55.2 | 19.5 | 19.1 | 0.4 over, needs about 0.12 s |

- **It should:** use the same loss formula as the full joint.
- **Moves:** force-rule false warnings up, and "expect false warnings above 2.2 times nominal friction" down a little. Work seldom stays at 60 A for long, so the shift may be small. It may explain part of the 3.6 % in bug 1.
- **Confidence:** high that it is missing, low on the size of the effect.

### 3. The choice of faults shapes the headline, and one blind spot was left out

- **Where:** `runs.py:16-24`, `study.py` (`score`).
- **What it does:** the comment says scoring plays "every fault that is not about a broken stop part". It plays 19 kinds. The joint's list has more single faults, among them *orders drift away*, *one current sensor stuck near its end*, *wrong voltage that the program believes*, *drive is one motor turn off* and *drive answers nothing*.
- **Hand example, orders drift away:** the order runs off at 0.2 to 1 rad/s, and its position and speed agree with each other. At the first step the jump rule sees at most ½ × 1 rad/s × 2 ms = 0.001 rad. Its limit is 0.02 rad. The order's torque does not change and its number runs on. So all four rules are blind, by design.
- **Related:** the *wrong orders* that were scored are 0.05 to 0.3 rad, at least 2.5 times the jump limit. Any wrong step under 0.02 rad (8 mm at the hand) is invisible. The page explains this kind of thing for the torque rule, but not for the jump rule.
- **It should:** score every single fault, or say plainly which were left out and why.
- **Moves:** "144 → 126 of 304". Both numbers and the total change with the list, so they describe this list and not faults in general.
- **Confidence:** high on the omission and the blind spot. The new share is unknown.

### 4. The phase-current table uses the wrong electrical angle

- **Where:** `offline.py:33`, `phase_sum`.
- **What it does:** it computes the angle as 20 × rotor angle. The full joint adds a hidden start angle for each machine, anywhere in a full turn (`theta_e0_rad` in `data.py`, `elec()` in `bench/plant.hpp:89`). It also ignores any current along the magnet axis, which a dead sensor can cause.
- **Hand example:** a level arm at rest needs 17.28 / (15 × 0.083) = 13.9 A. If the dead phase sits at the top of its wave, the sum is off by 13.9 A and is found at once. A quarter wave away it is off by 0 A and is not found. The code can swap these two cases.
- **How often it matters at rest:** 13.9 × |sin| stays under 6 A for 28 % of angles, and under 8 A for 39 %. So "8 of 8" is not what to expect for an arm that stays still. In motion the angle sweeps through quickly (1 rad at the joint is 300 rad electrical).
- **It should:** add the machine's own start angle, or record the three true phase currents.
- **Moves:** every "found after" time and count for *dead* and *stuck*. The direction is unknown for each run. *Drifts* and *all three wrong* do not use the angle and stay.
- **Confidence:** high on the missing angle, medium on the size of the effect.

### 5. The faults were scored with every order on time

- **Where:** `runs.py:59` (`fault_piece` passes no `late`), against `runs.py:89` (healthy work does).
- **What it does:** the page says the repaired order rule "was scored again on fresh machines, with late messages in the healthy work". That is true, but the fault runs had none.
- **Hand example:** *one order repeated for ever* is found after two repeats, about 4 ms, and the table says 4.1 / 5.0 ms. If the second repeat is 8 ms late, it is about 12 ms.
- **Moves:** worst "noticed after" of the two order rules, up by as much as 8 ms in a few runs of 100. The middle value stays.
- **Confidence:** high, small effect.

### 6. The code counts messages, the page tells you to count plan steps

- **Where:** `fit.py:43-44`. The number goes up only when an order is sent.
- **What it does:** if the robot computer skips three cycles, the plan moves on 8 ms but the number moves on one step, 2 ms.
- **Hand example:** at 6.3 rad/s the plan moved 0.050 rad. The rule expects 6.3 × 0.002 = 0.013 rad. Difference 0.038 rad, over 0.02, so a healthy arm is let go.
- **It should:** number = plan time / 2 ms, as the page advises. The rule itself is right. The simulated computer is not what the page recommends, and a skipped cycle was never tried.
- **Moves:** no stored result, because the simulated computer never skips. It matters to anybody who copies the code.
- **Confidence:** high.

### 7. "Not a number" makes rules go quiet

- **Where:** `rules.c:31` and `rules.c:42`.
- **What it does:** every comparison with NaN ("not a number") is false. A torque answer of NaN never counts as far from the plan. An order with a NaN angle is not a jump, and the next order is not checked either, because it is compared with the NaN.
- **It should:** treat a NaN answer or order as bad, or say that NaN orders are not allowed.
- **Moves:** nothing stored.
- **Confidence:** high on the code. Whether real messages carry NaN was not checked here: unverified.

### 8. The agreement figure 0.99 says less than it seems

- **Where:** `numbers.py:100-104`, `rules.c:67`.
- **What it does:** the force rule's sum is cut off at twice its limit, so near cannot pass 2.0. At the tighter setting both models reach exactly 2.0. Runs at the cut-off, and runs where both show 0, raise the correlation without testing anything. The page's "0.99 at two tighter limits" does not say this.
- **Also:** every small-model run in this comparison uses the same noise seed (default 1). These are the development machines, not fresh ones.
- **It should:** report how many runs lie strictly between 0 and the cut-off, and the correlation of those alone.
- **Moves:** trust in the small model, possibly down.
- **Confidence:** high on the cut-off. How many runs are affected is not stored.

## Hidden assumptions

- **Wire resistance.** The volts rule allows 2.5 V. The model has 10 mΩ between the board's reading and the drive, 0.8 V at the branch's 77 A peak. Take off 0.4 V for a 1 % divider error and about 0.3 V for noise and steps. Then 1.8 V are left: 1.8 / 77 = 23 mΩ in all before healthy work trips it. A long harness or a worn connector could reach that. The rule needs a limit that grows with current.
- **One torque answer is enough** to switch the drive off (`torque_n` = 1). One bad but valid answer drops the arm.
- **The number restarts at zero** when the robot computer restarts. Every order is then "old", and the second one stops the joint. A real design needs a restart rule.
- **The last message wins.** The board keeps only the newest order of each millisecond (`boards.py:60`). After a late message up to three can arrive in one. The drive obeys the ones the rules never saw.
- **Answers are timed by the board's tick,** not by the drive. An error of 1 ms in the 10 ms window is 10 % of the rotor's torque: 1.3 N·m at 100 rad/s². The acceleration room (0.12 × 100 = 12 N·m) covers it.
- **False stops are counted only until today's board acts.** Its readings are cut 2 ms before its stop. So "0 of 28" means "0 before the existing rules".
- **One moment for each machine.** All 19 faults hit a machine at the same moment. 304 runs are 16 independent moments, not 304. The page says this.

## Right, and checked by hand

- **Signs of the force balance** (`rules.c:64-66`): motor − sensor − rotor inertia × acceleration = friction. It is positive when lifting and negative when lowering. The half room is on the correct side.
- **Gear side:** told torque × 15, motor speed / 15, order torque × 15. All three match how `fit.py` fills them.
- **Rotor inertia at the joint:** 5.69e-4 × 225 = 0.128 kg·m².
- **Angle-loop units:** N·m per turn, divided by 2π, times 225. This gives back 400 N·m/rad.
- **Gear damping** in `quick.py` matches the full joint's formula. The 0.1 kg·m² in it looks like a leftover, but it is the same in both.
- **Force sensor errors** use the same draws in the same order as `sensors.py`.
- **Small-model time step:** 0.125 ms against a stiffest swing of about 190 rad/s gives 0.024. Stable.
- **Small-model noise:** a sum of six uniform numbers × 1.414 has a spread of 1.
- **Statistics:** 0 of 28 gives at most 10 %, 0 of 1000 at most 0.3 %. Both are one-sided 95 % limits.
- **Late orders:** 0.1213 h × 3600 × 500 × 1 % = 2183 expected, 2175 counted.
- **Development and scoring machines** have separate number ranges and random streams.
- **Bad outcomes are not hidden in the table.** Of the 608 stored outcomes none is "error", "spoiled" or "not stopped", and "past the plan" covers all runs.
- **What the rules may know:** only readings, orders and answers. The exact neighbour current goes only to the dropped power rule.
- **The cut-wire repair** in `fit.py` now repeats what `joint/core.py:71` does itself (`lead_on`). It is harmless, but the page's "mistake in the joint" may be out of date.

## Test proposals (described, not coded)

| For bug | Test | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|
| 1 | Full joint, 28 machines: pushes that rise until today's board stops. Store the largest near of the torque rule before that stop | up to about 63 / 60 = 1.05 | never over 0.9: the page's reason holds after all | heavy | high |
| 2 | Small model: hold a load at 60 A, compare real with told torque. Then repeat the hours and the friction table | 5.1 % less torque | friction threshold and near both move by under 2 % | light, then heavy | high |
| 3 | Play every single fault of the joint's list with the four rules, *orders drift away* first | no new rule fires on the drift | a rule fires before 0.1 rad | heavy | high |
| 4 | Arm at rest with one dead sensor, 12 start angles 30° apart. Compare `phase_sum` with the true phase currents | at 6 A about 3 or 4 of 12 not found | all 12 found, because the fault itself makes the arm move | light | medium |
| 5 | Score the two order faults again with the late-order setting | worst time up by at most 8 ms | a run is missed altogether | heavy | low |
| 6 | Healthy fast move in which the computer skips three cycles, numbered by message and then by plan step | alarm with the first, quiet with the second | both quiet | light | medium |
| 7 | One NaN torque answer, and one NaN order followed by a wrong one | no alarm today | - | light | low |
| 8 | List near for each of the 111 runs in both models. Correlation without the 0 and 2.0 values | under 0.99 | still over 0.95 with 30 or more runs left | light | medium |

## What this review does not cover

I read the callers (`joint/cases/play.py`, `scoring.py`, `work.py`, `core.py`, `boards.py`) only where this study uses them. The maker's control code and the motor model were not reviewed. No stored result was recomputed.
