# Second reading of `studies/wholeleg`

This page attacks the [first reading](wholeleg.md). Code reading, stored results and hand sums only, on 2026-12-23. Nothing was run. All project numbers are **our simulation** unless marked "by hand". No leg was built or measured.

## Verdict

**None of the seven bugs could be refuted. One is worse than reported, and one is only a matter of policy.**

- **The current fault (bug 3) is worse.** The first reader left out legs that he thought were cut early. In the "never cut" column nothing is cut. The count over 40 A is about **7 hips, 8 knees and 11 ankles of 12**, not 3, 6 and 6. The page says 0, 0, 0.
- **The stored results already hold a second witness.** Each row stores the highest phase current. The page never printed it for this fault.
- **"Stood" has a second flaw that the first reader missed.** A run may end at the turning point of a slow swing. There the drift score is zero by symmetry.
- **"Both stops are watched for 3 s after their cut" is wrong.** At least 6 runs ended 0.25 s after the cut.
- **The main knee advice survives.** Brake the knee, keep balancing, cut later. It rests on falls and on distances that these faults cannot explain away.

## The seven reported bugs

| # | Reported bug | Ruling | Page sentence that moves |
|---|---|---|---|
| 1 | Swing table counts healthy travel | **Upheld** | "up to 0.7 m too far" |
| 2 | Ungripped brake compared with a stop 50 ms too early | **Upheld**, size estimated | "281 / 580" |
| 3 | Only the torque-making current is counted | **Upheld, counts too low** | "None of these 12 legs passed 40 A", the heat column |
| 4 | "Stood" depends on when the run ends | **Upheld**, and there is more | Every stood / rocked pair |
| 5 | Leg with a stopped undisturbed run still counts | **Fact upheld, harm mostly refuted** | One row of the heavy table |
| 6 | Resistance in text and sum differ | **Upheld**, small | "24 mΩ" |
| 7 | Other leg lets go after a stop | **Upheld**, no effect today | None |

### 1. Swing table: upheld

- `study.py` makes the comparison stop at the moment of the fault (`setattr(r, 'stop_at', t0)`). `gap()` then measures against that short path.
- Leg 103, ankle gear slip: never noticed, 0.0 mm off the plan, scored 697 mm. Legs 107 (689 mm), 115 (348 mm) and 111 (72.5 mm) are the same case.
- I looked for an innocent reading: that "past a planned stop" means "past where it would be if we had stopped it". The column does mean that. But the text turns it into "travel up to 0.7 m too far", and that is false for a foot exactly on its plan.
- Confidence: high. The stored rows show it.

### 2. Ungripped brake: upheld

- The healthy stop is at `t0`. The faulty stop is at `t0 + 0.05 s` (`ASK` in `joint/cases/faults.py`).
- The rows confirm it: all 12 were first noticed at 50.0 to 50.4 ms.
- By hand for leg 115: 0.348 m left in 0.169 s is 2.1 m/s on average, so about 0.10 m in 50 ms. 580 mm becomes about 480 mm.
- Confidence: high for the fault, medium for the size. The foot's speed is not constant.

### 3. Current: upheld, and the count must go up

**The mechanism is right.** Once the program says "off", the deaf output stage returns early and keeps its last duties (`joint/cases/level1.py`, `SWAP`). The voltage stands still in space. With the rotor also still, only resistance limits the current.

**The exclusion is wrong.** With "never cut" the wait is infinite, and `Shared.think` returns before it reaches the clamp rule. All 14 rows that log "clamp on without cause" also say `cut: false`. Their faulty joint still carries current at the end. So these legs belong in the column.

**Lowest estimate, by hand.** Phase voltage = planted value × 0.95 / 1.732 × supply voltage. Take off 0.84 V for dead time (875 ns × 20 kHz × 37.8 V × 4/π). Divide by 0.0352 Ω, a winding at 110 °C with its leads. At 33 V, 40 A is reached at a planted value of 0.125.

| Joint | Legs with a planted value over 0.125 | Legs with a stored peak over 60 A | Published "over 40 A" |
|---|---:|---:|---:|
| Hip | 7 of 12 | 7 of 12 | 0 |
| Knee | 8 of 12 | 8 of 12 | 0 |
| Ankle | 11 of 12 | 11 of 12 | 0 |

The two columns name the same legs. The limit of 60 A is ours: the hardest unstopped healthy landing peaked at 49 A, a swing at 56 A. A peak is not a lasting current, so it supports the sum but does not replace it.

**A third witness fixes the size.** The board logs its clamp rule at more than 20 A of unexplained branch current for 20 ms (`clamp_extra_A`, `clamp_time_ms`). Power in = power to the motor, so the supply voltage cancels:

- phase current = 20 A / (1.5 × 0.5485 × planted value) = 24.3 A / planted value
- At 0.25 that is **97 A**.
- The rows switch exactly there. 0.2503 trips the rule, 0.2476 does not. No row breaks the pattern.

**What this means for the one-second wait.** Below the rule, the board sees nothing. By hand the largest unseen current is about 120 A (planted 0.20, full battery, cold winding). The motor's maker allows 80 A for 3 s (`joint/outside/data.py`). So "for one second either is short" is **not shown**. At 97 A and 0.030 Ω the winding takes 1.5 × 0.030 × 97² = 420 W. The page says 42 W at worst.

- Confidence: high that the page is wrong and for the counts. Medium for single currents.
- "This may be why these legs sink so little": **unclear**. Nothing stored tests it.

### 4. "Stood" or "rocked": upheld

- The sum is right: a swing of ±1° gives at most 1.27° of drift and is called "stood" 26 % of the time.
- The stored pairs are right: legs 132, 135 and 136 changed class with no cut in either run.
- **A sharper example.** Leg 101, ankle, cut after 1 s: a frozen program gives 0.491° and "stood". A strong wrong voltage gives 0.529° and "rocked". The two motions are nearly the same.
- **The knee result is not at risk.** For the frozen knee with today's cut, 8 of 10 standing legs drift more than 1°. With the later cut no leg passes 0.65°. The later cut is better on 9 of those 10 legs, and the other 2 legs fell only with today's cut.
- **Small gaps mean little.** That covers the ankle pairs and most hip pairs.
- See new bug A for the rest of this fault.

### 5. Spoiled leg: fact upheld, harm mostly refuted

- Leg 135 at the heaviest load was stopped without cause 691 ms into its undisturbed run, and it is still scored. `play.py` would mark it "spoiled". The code differs, as reported.
- But the class of a faulty run does not use the undisturbed run at all. The boards acted 0.2 ms after the planted fault, long before the false stop could happen.
- The page also reports this leg openly, as "1 of 6" fallen and among the 3 of 8 stopped.
- Dropping it changes 0/0/6 to 0/0/5 and 1/1/4 to 1/1/3. No conclusion changes. Write the rule down. Do not call it an error.

### 6. Resistance: upheld

By hand: 1.5 × 32.5² × 0.0264 Ω = 42 W, and 38 W with 24 mΩ. Fix it together with bug 3, because that sum has to go anyway.

### 7. Release after a stop: upheld, no effect

The release is a fixed event at 0.55 s. The four step-down legs were struck at 0.567, 0.743, 0.828 and 0.967 s. Leg 102 was hit in mid-air, since touchdown is planned at 0.614 s. That is a fair case.

## New bugs

### A. A slow swing can be stopped exactly where its score is zero

- **Where:** `rig.py`, `QUIET_S = 0.75` and `STILL = 0.05`, together with `study.py`, `drift()`.
- **What it does:** a run ends early after 0.75 s with every speed below 0.05 rad/s. The drift score then compares two windows centred 0.125 s and 0.625 s before the end. The middle of the quiet spell is 0.375 s before the end. **That is exactly halfway between the windows.** A swing that turns there has the same lean in both, so its drift is zero.
- **By hand**, for a locked leg (2.83 rad/s, period 2.2 s):
  - Up to ±1.01° the leg is never faster than 0.05 rad/s. The run ends at the first allowed moment, at any phase.
  - From about ±1.02° to ±1.16° it is slow enough only around a turning point. The run then ends within 0.14 s of the halfway case. The drift stays under 0.5°, so it is called "stood" whatever the phase.
  - By the page's own rule such swings can drift up to 1.5° and should be "rocked".
- **Their test misses it.** `test_a_rocking_leg_is_not_at_rest` checks only swings over 1.8°.
- **Direction:** too many "stood". It affects both ways of stopping.
- **Confidence:** high for the sum, low for how many legs are touched. The end time of a run is not stored.

### B. Some runs end 0.25 s after the cut

- **Where:** `study.py`, `child()`: the earliest end is `t0 + 0.25 s + wait`. The quiet spell may lie almost wholly **before** the cut, while the leg still balances. The first reader listed "equal watching" as right. It is not.
- **Proof from stored rows.** Six runs with the later cut still show knee current in their last quarter second, although the cut came at 1.003 s:

| Leg, ankle fault | Knee current before the cut, A | In the last 0.25 s, A | Share of the window with current, by hand |
|---|---:|---:|---:|
| 100, strong wrong voltage | 19.41 | 8.68 | 20 %, 50 ms |
| 101, frozen | 13.11 | 5.88 | 20 %, 50 ms |
| 105, frozen | 13.66 | 6.11 | 20 %, 50 ms |

  The other three are 101 strong wrong voltage, 105 strong wrong voltage and 105 slipped sensor. About 50 ms of current after the cut fits the charge left in the drives' capacitors. So the window began near 1.00 s and the run ended near 1.25 s.
- **With today's cut it happens too.** Of the planned stops, frozen programs and strong wrong voltages, 11 runs without a fall ended before 0.95 s. They have no reading for 0.5 to 0.95 s. That is less than half a swing.
- **What it can hide:** a leg that starts to rock after it is locked, and a slightly smaller distance to the edge. By hand the missed movement is at most about 10 to 13 mm.
- **What it cannot hide:** a fall. The early end also demands that the leg cannot tip, with 10 mm to spare.
- **Knee result safe:** the later cut leads by 23 mm or more on 11 of 12 legs. Leg 102 leads by 7 mm only. No knee run shows the 0.25 s ending.
- **Page sentence that moves:** "Runs last 3 s after the cut, less if the leg comes to rest". Say how much less.
- **Confidence:** high.

### C. At full weight a healthy knee is already over the motor's still-air current

- The first reader estimated 63 A by hand. The stored undisturbed runs show it directly, and the page does not mention it.

| Load above the hip | Healthy knee current at the end, A | Motor's still-air limit, A | Drive's setting, A |
|---|---|---:|---:|
| 29.6 kg, 7 legs | 39 to 49 | 40 | 60 |
| 36.7 kg, 5 legs not stopped | 50 to 60 | 40 | 60 |

- Leg 134 stood at 59.9 A, at the drive's limit. No balance program can add torque there.
- So "Better ones might do better" leaves out a cause. This joint is too weak, or too hot, for one-leg crouching with the whole robot.
- **Evidence:** `load.json`, "undisturbed", `amps_end`. **Confidence:** high. How long the motor could bear it is unverified.

### D. Small ones

- **`peak_a` remembers the past.** It is the highest current since the start of the run (`i_peak`, never reset). In a fault row it can be the landing from before the fault. The page does not print it for faults. Reset it at `t0` before using it.
- **The swing plan has a floor.** A healthy planned stop is itself 0.4 to 29 mm "off the plan". So the worst "33 mm" after a drive fault (leg 115) is mostly the stop, not the fault. On legs 103 and 107 it is mostly the fault.
- **"Never cut" breaks its own description.** The text of `Shared` says a stuck clamp "still cuts at once". With an infinite wait it does not. This is harmless, but it misled the first reader.
- **Unclear: swings are watched for 0.5 s only.** A foot with a slipping gear or an open brake may still be moving then. Its worst distance could be larger than stored. The rows do not hold the final speed.

## Checked again and right

- All 16 falls after drive, sensor or message faults end past the heel. I counted the rows.
- Healthy energy books close to 2.6 parts in a million.
- Current limits by the exact method: 0 of 12 gives 1 − 0.05^(1/12) = 22 %.
- Tipping speed over the heel, by hand: 0.080 / 0.277 = 0.29 m/s.
- Knee torque, by hand: 29.6 × 9.81 × 0.212 = 62 N·m, and 76 N·m at 36.7 kg.

## Bugs worth fixing, in order

1. **Whole current (3).** Store d and q current. Replace the current table and its text. Until then, withdraw "None of these 12 legs passed 40 A", "up to 33 A" and "for one second either is short". It touches the safety argument for the wait.
2. **Swing score (1 and 2).** Compare with a planned stop at the first action. Withdraw "up to 0.7 m too far" now. No run is needed for that.
3. **End of run and class (4, A, B).** Watch every leg for one full swing (2.5 s) after its last brake closes. Score the largest minus the smallest lean. Store the end time.
4. **Full-weight current (C).** Add one row to the heavy table. The data exist.
5. **Peak current since the fault (D).** One line of code. It would have exposed bug 3.
6. **Resistance (6).** Wording.
7. **Rule for a false stop in the undisturbed run (5)** and **release after a stop (7).** Write the rules down.

## Experiment cards

**A. Whole current during the wait.**
*Question:* what lasting current flows while the board waits one second? *Why:* it decides whether the wait is safe for motor and drive. *Method:* store d and q current and winding loss, then repeat the "never cut" and "cut later" runs. *By hand:* 24.3 A / planted value where the clamp rule just trips, 97 A at 0.25, never above about 120 A unseen. *Would change our minds:* no leg above 80 A. *Load:* heavy. *Priority:* high.

**B. Longer watch after locking.**
*Question:* do the classes hold when every leg is watched for 2.5 s after its last brake closes? *Why:* the hip and ankle rows may be noise. *Method:* switch off the early end and score the largest minus the smallest lean. *By hand:* the knee keeps its order, some hip and ankle "stood" become "rocked". *Would change our minds:* knee legs rocking as much with the later cut. *Load:* heavy. *Priority:* medium.

**C. A made-up swing.**
*Question:* does the present rule call a ±1.1° swing "stood"? *Method:* feed `drift()` and the early end a pure sine with a period of 2.2 s at 20 phases. *By hand:* "stood" at all phases. *Would change our minds:* any "rocked". *Load:* light. *Priority:* high, because it is the small test case for bug A.
