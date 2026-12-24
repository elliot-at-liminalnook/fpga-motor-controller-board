# Review of "When each stop rule starts to work"

**The code reading holds: all nine findings survive in substance. Three numbers people will quote do not.**

1. **"0 mm with the board program" is wrong for a slipped joint sensor.** The drive can push its joint through the closed brake first. By hand about **20 to 25 mm**.
2. **"About 290 mm in a pause" is blamed on the wrong thing.** Hearing the later warnings would save only about 30 mm of it. The loss comes from ignoring "too fast" on purpose.
3. **"350 mm" belongs to a simulated brake that opens in no time.** With the maker's opening time, the same wrong order costs about **120 to 220 mm**.

Desk review of [start-blind](start-blind.md), 2026-12-23. Code reading and hand sums; nothing was run, built or measured. Paths are in `independent/commercial/`. Numbers are nominal, without friction, unless stated.

## Corrections

### 1. Sum D: the brake can slip in "ready"

- **What the page says:** wrong motor turn, 84 mm of error, "with the board program: 0 mm", because the drive is reset before the brake moves.
- **What it misses:** in "ready" the drive is awake and obeys position orders for 151 ms before "motor and joint disagree" can act. The page's own sum F allows motion there.
- **Sum.** Drive stiffness is 400 N·m/rad at the joint (`joint/outside/data.py:21`, `KP`).
  - Largest leftover error: 0.209 rad. Pull: 400 × 0.209 = 83.6 N·m. The ordered feed-forward torque carries the load, so this is the net pull on the brake.
  - Downward the motor needs 83.6 − 17.3 = 66.3 N·m. That is under its 74.7 N·m limit, so it can do it.
  - The brake holds 60 N·m. It slips when the error exceeds 60 ÷ 400 = **0.15 rad**. A warm brake (54 N·m) slips from 0.135 rad.
  - The joint would settle 0.209 − 0.15 = 0.059 rad further on. The 0.05 rad rule resets the drive just before that. With the last bit of motion: 0.050 to 0.056 rad = **20 to 23 mm**.
  - Upward, the 60 A limit leaves 74.7 − 17.3 = 57.4 N·m. A nominal brake holds that, a warm one does not.
- **Stronger brakes hide it.** The model draws brakes from 4 to 7 N·m, so most machines would show 0 mm.
- **Effect on experiment card A:** its "0 to 1 mm" and its "over 10 mm would change our minds" would both raise a false alarm. Expect 0 mm on most machines, and up to about 25 mm where the leftover error is over 0.135 rad.
- **Cure:** in "ready", limit the drive's torque below what the brake holds, or compare the turn *before* the first position order.
- **Type:** estimate from code. **Confidence:** high that 0 mm is not guaranteed, medium on the size.

### 2. Sum G and finding 6: the storage fault is real, but it is not what costs 290 mm

- **Confirmed:** after "too fast" is stored, a stronger warning keeps the old reason and is ignored. Seen in `studies/boardfirmware/fw/stopboard.c:99-104` with `decide.h` (`ours`), and in `watcher.c:16-23` with `boards.py:120`.
- **But repair only that, and sum G hardly changes:**
  - "Disagree" stays quiet, because both sensors agree in a true push.
  - "Over 10 rad/s": the joint has 9.54 rad/s when the brake grips at 31.9 ms. It then gains 104 rad/s², so it passes 10 rad/s at 36.3 ms. Add 5.5 ms of averaging and reading: 41.8 ms.
  - The stop wire ends the push at 45.6 ms anyway. Gain: under 4 ms.
  - Travel: 0.252 + 10.57² ÷ 278 = 0.65 rad = **about 260 mm** instead of 290.
- **The 66 mm needs "too fast" itself to count.** The page's second cure does that. The page should say that the first cure alone does not.
- **Where the storage fault does matter:** faults without a push, such as disagree, nonsense angle, silent drive or a reported fault during a pause. No travel has been worked out for these.
- **A half-repair already exists in the code.** `watcher.c:20` keeps the newer reason in `later`, but only when the new warning is *stronger* than the first. `joint/outside/part.c` does not pass it on, so `boards.py` never sees it. If "too fast" came first at full strength ("now"), nothing later is recorded at all. So the repair must store reasons separately, not only read `later`. The board program has no such field.
- **The second cure is already half there.** The watcher says "hold" when the drive resists the motion and "now" when it does not (`stopboard.c:127`). The board could ignore "too fast" only when it says "hold". How many false resets that brings back is unknown: 44 of 48 false stops in WATCHER began as a pause.
- **Confidence:** high on the logic, medium on 260 mm.

### 3. Sum A and the headline: the 350 mm is a model effect

- **The arithmetic is right** for a brake that is free at 30 ms. I get 0.88 rad.
- **No real brake does that.** `brake.py:7` says the coil is "taken as open and settled at once" in these jobs.
- **With the maker's 70 ms:** the brake first gives way to the 17.3 N·m load when 29% of its torque is left. In our straight-line model that is about 67 ms after the order, so 97 ms after power-up. The rules wake at 152 ms: 55 ms blind, not 122.
  - Then: 0.085 rad and 3.1 rad/s.
  - Brake grips after 31.9 ms: total 0.30 rad = 118 mm.
  - But the coil is still opening, so 64 ms is the honest worst case: total 0.55 rad = **about 220 mm**.
- **The other half of the headline is too kind.** "Falls to about 64 mm" is for a settled brake. A fault right after opening is the page's own sum C: **145 mm**.
- **Better headline:** "350 mm in the model, roughly 120 to 220 mm with a real brake; opened last, 145 mm in the first 0.6 s and 64 mm after that."
- **Confidence:** high on the cause, medium on the sizes.

### 4. A slip of one whole motor turn is not cured

- Opening the brake last does nothing for it. Motor and joint angle seem to agree.
- **Stored result:** nobody noticed on 16 of 16 machines, up to 170 mm past the plan (`joint/cases/results/level1-confirmation.md:91`).
- The page mentions this only inside experiment card A. It belongs beside the headline, because it is the start fault that stays.
- **Confidence:** high.

## Verdict per finding

| # | Claim | Verdict | My evidence |
|---:|---|---|---|
| 1 | Modelled board blind 121 to 123 ms | **Holds**, for the model only | `watcher.c:84` arms at tick 151 (150 ms), so rules act from 151 ms. Rules that need two ticks act at 152 ms. Release at 30 ms: `host.py:15`. See correction 3 |
| 2 | Only "at start" rows are touched | **Holds** | `play.py:13, 147`: draws begin at 0.2 s. Only four cases carry `at=`: `faults.py:66, 93, 94` (two) |
| 3 | Board program opens the brake last | **Holds** | `decide.h`: needs `open_ask && warm && angle`. `stopboard.c:207` sets `warm` after 150 ticks, `:211` wipes the watcher on every entry to "ready". "Last" does not mean "no motion before": correction 1 |
| 4 | Opens without a position order | **Holds** | Neither `ref_ok` nor an answer is asked for. Pulses do run in current, zero-velocity and stay-within-bounds mode (`joint.patch:1132-1134`) |
| 5 | A "hold" word does not forbid opening | **Holds** | "Ready" acts on `K_NOW` and `K_GRIP` only. One step later "opening" sees the word and becomes a pause |
| 6 | One ignored warning hides later ones | **Holds; 290 mm wrongly blamed** | Correction 2 |
| 7 | Brake needs 70 ms, slips from 56 ms | **Partly** | Below |
| 8 | 33 to 64 ms to grip while opening | **Holds** | `studies/stopspec/circuits.json`: 32.78 and 64.24 ms, against 24.28 and 31.85 ms |
| 9 | The 0.15 s has no written reason | **Holds, with a lead** | Below |

**Finding 4, details.** The fall speed with 1.5 N·m of friction is 9.8 rad/s, not 9.9: √(2 × (17.28 − 1.5 × 1.571) ÷ 0.308). The conclusion stands for an arm that starts level. An arm that starts higher passes 10 rad/s, but only near the bottom, too late to help. A simpler extra check exists: the board already reads the drive's mode (`rep_mode`) and could refuse to open unless it is 10, position.

**Finding 7, details.** I opened the maker's sheet (mayr B.8981.EN, p. 18, size 80).
- 70 ms is the time until only **10% of the torque is left**. It is a mean value for a cold brake with nominal air gap. "Typical" tolerance is ±20%, and a worn brake takes twice as long.
- The maker gives **no time at which slipping begins**. The 56 ms is our model's choice for where the torque starts to drop (`brake.py:29`), not a maker's figure.
- A fast brake on a pushing drive could slip earlier than 56 ms. The advice "do not lean on it" is right. Card D measures the correct thing.

**Finding 9, details.** The same 0.15 s stands in older arm simulations as the time before their checks begin (`studies/capstone/arm.cpp:82`, `studies/guard/arm.cpp:95`, `studies/watcher/arm.cpp:90`). It looks inherited from a simulator's settling time. No text says so. Confidence: medium.

## The other sums

| Sum | Redone | Verdict |
|---|---|---|
| B, all rules awake | 0.029 + 0.086 + 0.047 = 0.162 rad, 65 mm | Holds |
| C, first 0.6 s | 0.029 + 0.231 + 0.105 = 0.365 rad, 146 mm | Holds |
| D, modelled board | 84 mm + overshoot + stop, about 104 mm; stored 90 mm | Holds. The "0 mm" does not |
| E, full push 122 ms | 2.2 rad | Holds for the model. Real brake: shorter push, not redone |
| F, push in "ready" | 0.099 rad, 40 mm; warm 0.117 rad, 47 mm | Holds |
| G, push in a pause | 0.152 + 0.140 + 0.432 = 0.72 rad, 290 mm | Sum holds, cause does not |
| H, reset ignored | 6 mm until the cut | Holds, but it is not a total: fall and grip after the cut are missing |

**The right order of start** is sound. Two additions: a torque limit in "ready" (correction 1), and a stored turn count or a mark on the joint against the whole-turn slip (correction 4).

## Experiment card: wrong turn against a closed brake

- **Question:** does the joint slip through its closed brake in "ready" when the turn is wrong?
- **Why:** it decides between 0 and about 25 mm, and whether "ready" needs a torque limit.
- **Method:** board program in the virtual joint. Sensor slipped while off so that 0.12, 0.15, 0.18 and 0.20 rad are left over, both directions. Brake 60 N·m, then 54.
- **Expected by hand:** nominal brake: nothing at 0.12 rad; downward slip above 0.15 rad; reset at 0.05 rad of motion.
- **Would change our minds:** no motion at 0.20 rad downward with a 60 N·m brake.
- **Load:** light. **Priority:** 1, together with the page's card A.

## What this review does not show

- Gear play, gear spring and friction are left out of my sums too.
- The drive's own checks were not worked through. They may act first.
- I read the parts of the files named here, not every line. The page's claims about `search.c` and `prove.py` were only looked over.
- No web search was made: every claim rests on project code or on the mayr sheet.
