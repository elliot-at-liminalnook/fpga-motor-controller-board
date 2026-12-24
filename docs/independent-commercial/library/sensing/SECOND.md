# Count of the second reviews, sensing: six changes stand, and most are small

*Reading only, 2026-12-23. Three reviewers, two votes needed. Project numbers are simulation or estimates.*

**Test one padded force button on a bench before the c1 noise test.** It decides whether gentle fingers are worth pursuing. It does not choose between drives.

## Changes that stand

| Final wording (finding) | Votes | Evidence | File |
|---|---|---|---|
| **1. Bench-test one padded FSS005 first**, still and moving. Weigh the pad and read zero at several tilts (1, 2) | 3 of 3, corrected. Tilt: 2. Before the c1: 2 | Sheet: ±10 mN repeatability, typical, at 10 V. Turning over an assumed 1–2 g pad shifts it 20–39 mN. $111–130 against $298 | `RECOMMENDATION.md` step 2; `topics/FINGERS.md:142` |
| **2. State both prices; buy one button.** $111–130 senses pressing only. $193–230 is the simulated two-button tip, whose sideways sensing is unproven (6) | 3 of 3, corrected | 2 × 82.07 + 3.35 + 17.81 + 8 = $193 | `RECOMMENDATION.md:70`; `topics/QUIETHW.md:214` |
| **3. Keep the button below 15 N with a torque limit and a speed limit.** It reads only to 5 N (5) | 3 of 3. Speed limit: 2 | Sheet, Table 1, note 10. 0.70 N·m ÷ 0.035 m = 20 N. Impact estimates: 8–25 N | `topics/FORCESENSOR.md`; `topics/FINGERS.md:140` |
| **4. Ask whether one-gram steps are needed.** Dropping them does not loosen the default 5.4 mA noise limit (3) | 2 of 3 | Their own limit is 2.7 mA | `topics/FIRSTJOINT.md:22` |
| **5. For a later hand: near a straight finger, trust the fingertip sensor, not motor effort** (8) | 2 of 3 | Measured elsewhere: 12.3 N for 3.1 N wanted, at 15° | `topics/FINGERS.md` |
| **6. Do not count the firm grip as proven against slip** (9) | 2 of 3 | Code gives 1.82 times the bare grip; at most 1.69 is needed | `studies/fingers/` |

**Upheld, but already our advice:** measure a c1 (3), do not rely on motor current for gentle force (4), use fingertip feedback (7).

**Text fix, two votes:** `topics/FORCESENSOR.md:84` should say "repeatability" for the button. Its sheet gives no hysteresis (the gap between up and down readings).

## Changes that fell

- **"The digital FMA is too slow" (10): one vote.** Our model already carries a 1 ms sensor lag. Accuracy is the real doubt.
- **Card C as a priority 1 heavy run: no two votes.** One reviewer would wait for card A's measured errors.
- **"Fast noise counts 7.1 times less": no vote.** One reviewer says it loosens a safeguard.
- **"Sensor errors may be larger than the drive difference": no two votes.** One reviewer's sum found them about equal.

## Clashes settled at the source

- **Does dropping one-gram steps change the drive decision?** Not alone. `noise.py` judges the job mix by default. The staircase job also loses about 5 points near 6 mA (`topics/SHOWDOWN.md`).
- **Does 10 mN of error end the plan?** No. "Fragile" fell from 100% to 79% with fixed zero errors up to 10 mN (`topics/FINGERS.md:125`). Slow wander was not simulated.
- **Will a mechanical stop protect the button?** Doubtful. The sheet gives 26 µm of travel and ±100 µm of ball height.

## Undecided: one vote or none

| Point | What I checked | What would settle it |
|---|---|---|
| **Our circuit feeds the button 2.8 V; its sheet starts at 3.3 V** | True: `topics/FORCESENSOR.md:127` and Table 1. The sheet disagrees with itself on the maximum: 12.5 V or 6 V | Card A at 2.8 V, then at 3.3–6 V |
| **A noisy moving button could defeat the lost-contact check** | The code does restart its 2 ms count after one high reading. The size is a guess | Card A: log time below the threshold, moving and untouched |
| **Starting limits of 0.35 N·m and 0.2 m/s** | Hand sums only | Impact test on a dummy load |
| **x1 noise is derived, not published; magnetic pad and gearless-finger corrections** | Not reopened | Reopen the sources |

**The voltage row matters most.**
