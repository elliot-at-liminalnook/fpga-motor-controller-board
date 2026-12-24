# Attack on the review of brake.py and data.py

Written 2026-12-23. Reading and hand sums only. Nothing was run, built or measured. All distances and times are simulation or estimates.
It checks [brake.md](brake.md). Code paths are relative to `independent/commercial/`.

## Verdict

**Seven of the eight bugs stand. Bug 8 stands in part.** None overturns the main tables of VIRTUALJOINT.

- **Bug 1 is worse than reported for the bench day.** The kit will not pass a healthy brake that is only 5 to 12 % quicker than the average one. The maker's typical spread is ±20 %.
- **Bug 4 touches no HOLDARM fault that we could find.** It drops down the list.
- **Bug 5 is right, but its proposed waiting time is not.** The stuck switch shows after about 1 ms, not 10.
- **One new bug.** Real brake opening together with the stop board gives a false stop about 64 ms after release.
- **The first reader's stopping sum left out two effects.** They nearly cancel, so his conclusion survives.

## Words

- **Grip time:** from coil off to 90 % of the braking torque.
- **Coil clamp:** the part that lets the coil voltage rise to about 68 V at switch-off, so the current dies fast.
- **Squeezed:** the model's shortcut in which the brake is open and its coil settled at once.
- **Slowness factor:** a machine's grip time divided by 25.44 ms, the middle case.

## Constants redone by hand

All agree with the first reader. Maker's inputs were read again in mayr B.8981.EN (2023-11), pp. 15, 16 and 18.

| Quantity | Sum | Result |
|---|---|---:|
| Coil | 64 / 6.7 ; 8 / 9.55 | 9.55 Ω ; 0.838 A |
| Time constant | 45 ms / ln(8.8 / 4.8) | 74.2 ms |
| Level at 90 % torque | 8.8 × e^(−70/74.2) − 0.8 | 2.63 V |
| Middle grip time | 20 + 74.2 × ln(76 / 70.63) | 25.44 ms |
| Low end, drop-out at 30 % | 20 + 44.5 × ln(76 / 69.02) | 24.28 ms |
| High end, drop-out at 70 % | 1.2 × (20 + 141.3 × ln(76 / 72.56)) | 31.85 ms |

The last two rows prove bug 1: only the high end carries the maker's 20 %.

## Bug by bug

| # | Claim | Verdict | Confidence |
|---|---|---|---|
| 1 | No fast brakes in the range | **Upheld, larger** | high |
| 2 | Few weak brakes, never tied to slow | **Upheld** as a modelling gap | high for the code, medium for the size |
| 3 | A brake switched off before it opened lets go | **Upheld** | high |
| 4 | Feeding the coil again moves the brake in one step | **Upheld in the code, no published effect found** | high / medium |
| 5 | Current reads 0 with the minus switch stuck | **Upheld, remedy corrected** | high |
| 6 | Broken coil wire dies at clamp speed | **Upheld, tiny** | high for the code, medium for real life |
| 7 | One fault at a time | **Upheld, no effect today** | high |
| 8 | Bench-day page does not state the coil circuit | **Partly upheld** | high |

### 1. No fast side: upheld, and the bench mark is tighter than it looks

- `studies/stopspec/circuits.py:163` multiplies only the slow end by 1.2. `data.py:40` copies that range.
- The kit calls a brake PASS only if the reading **minus its error** is above 18.6 ms (`studies/benchday/kit.py:19`, `marks.json`).
- The error is at least √(1.2² + (0.03 × 19.9)²) = 1.34 ms (`fits.py:19, 122`). So the reading must be at least about **19.9 ms**.
- Time to 2 N·m in the middle case = 19.01 + 6.43 × (2 / torque) / 0.9.

| Brake torque | Time to 2 N·m, middle case | Quickest grip time that can pass | Below the middle case by |
|---:|---:|---:|---:|
| 4 N·m | 22.6 ms | 22.5 ms | 12 % |
| 5.5 N·m | 21.6 ms | 23.5 ms | 8 % |
| 7 N·m | 21.1 ms | 24.1 ms | 5 % |

- Between "PASS" and "OUTSIDE" the kit says "CANNOT TELL". It does not lift the arm then either (`judge.py:124`).
- The locked prediction for grip is 25.0 to 31.75 ms. One reading of six may fall outside, so one fast brake alone does not break the prediction.
- Fast brakes shorten the distances. The error is on the safe side for people and on the bad side for the test.

### 2. Weak brakes: upheld

- Mean torque 5.5 × (1 − 0.0556) = 5.19 N·m. Share below 4 N·m = 0.556 × 0.111 / 0.75 = 8.2 %. Lowest 3.6 N·m. All as he says.
- The maker prints a lower limit and +75 %, and no distribution. So an even spread is not wrong, only unsupported.
- His 31 mm for a 2.8 N·m brake becomes **28.6 mm** with the friction corrected (see below). The project's own test expects 29 ± 1 mm (`tests/test_joint_outside.py:229`).
- "Weak and slow go together" rests on another maker's brake. For this one it is **unverified**.

### 3. Switched off before it opened: upheld

- Off after 30 ms: current 2.513 × (1 − e^(−0.404)) = 0.835 A. Fall to drop-out 3.99 ms. Torque starts again at 1.10 × 18.99 = 20.9 ms.
- By the model's own rule the plate first moves at 56 ms. So torque should never have left 4 N·m.
- The squeezed form has the same flaw in another dress. The board closes the brake if the drive dies in its first 20 ms (`boards.py:89-92`). A real brake has not opened by then, but the model lets the arm fall. That is too pessimistic. Table faults start at 0.2 s or later (`cases/play.py:13`), so they are not touched.

### 4. Feeding again: right in the code, no victim found

- Both jumps are in `brake.py:27-29` as described.
- HOLDARM's second brake could reopen only if the permission returns while the board has not stopped.
- `close2` is set to True at every stop and never set back (`studies/holdarm/hold.py:32, 42-43`).
- The faults listed in `studies/holdarm/study.py` have no end time, apart from a neighbour's load.
- A gap shorter than about 19 ms does nothing, because no torque has built up yet (1.10 × 19.01 = 20.9 ms nominal, 0.954 × 19.01 = 18.1 ms for the quickest machine).
- **Limit:** we did not trace every drive restart. The count he proposes is still the proof.

### 5. Reading with a stuck minus switch: upheld, with a better remedy

- `pins()` returns 0 as soon as the coil is ordered off. With the minus switch stuck, the current goes through that switch, its resistor and diode D5. It would read (8.8 × e^(−20/74.2) − 0.8) / 9.55 = 0.62 A at 20 ms.
- He proposes to wait 10 ms, because a healthy current takes 8.3 ms to die. **That wait is not needed.** The healthy current leaves through D6, which goes round the resistor (`walk.py:211`). A healthy reading is 0 at once.
- At 1 ms the stuck case reads (8.8 × e^(−1/74.2) − 0.8) / 9.55 = **0.83 A**.
- So a rule "over 0.4 A one millisecond after the order" looks possible. In a planned stop the drive could then hold the arm longer. With a frozen drive it only tells, it does not help.
- The board also swaps the reading for 0.84 A while the coil is off (`boards.py:137`). Both lines must change.
- **Limit:** paper circuit. Filter time and switching noise are unknown.

### 6. Broken wire: upheld, not worth much

- Model 28.0 ms, own rule 1.10 × 20 = 22.0 ms. The board sees "no current" at once in both cases. The published worst distances for this group of faults are a few millimetres (VIRTUALJOINT.md, line 56).

### 7. One fault at a time: upheld

- `self.mode` holds one word. The pair list in `cases/faults.py`, `layers.py` and `backups.py` never puts two of these faults on one brake.
- `weak` is separate and does combine.

### 8. Bench-day coil circuit: partly upheld

- **Refuted detail:** he says the coil clamp is named only in `marks.json`. The page itself gives "a 68 V clamp" as the reason for its brake mark (BENCHDAY.md, line 72).
- **Upheld:** no step asks for that clamp, and nothing mentions the 24 V then 8 V feed. The checklist says only "brake coil plugged into its own switch" (`steps.py:94`).
- **A trap he missed:** the page and the checklist do ask for "the clamp". They mean the **braking resistor on the supply**, another part. A builder may tick that box and think the coil is covered.
- His four times are right: 25, 40, 90 and 167 ms. The coil-off part of a closing lasts 140 ms (`steps.py:85`), so the 167 ms brake would be reported as "had not gripped", not timed.
- Line 72 is also stale: it says 12 to 33 ms, `marks.json` says 18.6 to 30.2.

## New: what the first reader missed

### A. Real opening plus the stop board gives a false stop

- **Where:** `joint/outside/__init__.py`, `build()`, with `boards.py:44-47, 137`.
- **What it does:** the board ignores the coil current for the first 600 ms only if it is told `squeezed=False`. `build()` gives that word to the brake and never to the board.
- **What it should do:** pass one setting to both.
- **By hand:** at 24 V the current passes the board's 1.45 A limit after 74.2 × ln(2.513 / (2.513 − 1.45)) = **64 ms**. The rule in `walk.py:107` then says "brake current too high" and closes the brake, before it is fully open at 70 ms.
- **Published numbers that move:** none. The virtual joint is squeezed. The bench day removes the word before it uses the stop board (`studies/benchday/rig.py:98`), and its own steps have no stop board.
- **Why it matters:** `PARTS.md` offers `squeezed=False` as the way to get real opening times. Anyone who follows it gets a false stop and may blame the design.
- **Way round today:** put `squeezed=False` in the machine's `board` entry as well.
- **Confidence:** high for the code. Not run.

### B. Two gaps in the first reader's stopping sum

- **Friction.** `bench/plant.hpp:220` takes friction from the torque in the gear, not from the weight of the arm. While the brake works, the gear carries 17.28 + 0.18 × 158 = 45.8 N·m.
  - Slowing = (60 + 0.61 + 0.119 × 17.28 − 17.28) / (0.308 − 0.119 × 0.18) = **158 rad/s²**, not 147.
  - Falling = 14.61 / 0.2866 = 51 rad/s², not 47.5.
- **The frozen drive still pushes.** Its outputs keep the last value until the reset, about 3 to 4 ms. The arm falls freely only after that.
- **New sum:** 4.7 × 0.0246 + ½ × 51 × 0.0209² = 0.127 rad. Speed 5.77 rad/s. Stop 5.77² / (2 × 158) = 0.105 rad. Total 0.232 rad = 93 mm.
- **Gear twist:** (45.8 − 17.28) / 1614 = 17.7 mrad = 7 mm more. That makes **100 mm** against the printed 102.9. Ringing of the gear can explain the rest.
- So the normal stop still checks out. His 99 mm was close partly by luck.

### C. Opening does not depend on the coil

- `brake.py:28-29` opens the brake by the clock alone. A supply that gives 8 V instead of 24 V would still open it in 70 ms.
- No fault in the list plays "24 V missing", so a brake that never opens for that reason cannot be shown. `does_not_open` gives the same torque but a healthy current.
- **Published numbers that move:** none. **Confidence:** high for the code.

### D. The squeezed start is slightly kind to early faults

- Faults may start 0.17 s after release. In reality the coil would then still carry 0.838 + 1.294 × e^(−30/74.2) = 1.70 A.
- The grip would come 1.10 × (74.2 × ln(84.2 / 70.63) − 5.44) = **8 ms later**.
- At 0.37 s after release the excess is 0.06 A and costs about 0.6 ms.
- We did not count how many table faults start that early. He names the assumption, but not its size.

## Ranked: what is worth fixing

| Rank | Fix | Why now | Work |
|---|---|---|---|
| 1 | Bug 8: write the coil circuit into the bench-day page. Name the coil clamp apart from the braking resistor. Correct line 72 | A good brake on a plain relay fails the first real day | text only |
| 2 | Bug 1: give the range its fast end (19.4 ms) and lower the bench mark | Healthy quick brakes cannot pass. Keep the locked prediction and add a second one | one number, new marks, light runs |
| 3 | New A: tell the board about real opening | One line. It blocks every honest start-up study | small, one test |
| 4 | Bug 5: let the current reading live after switch-off, then try the 1 ms rule | The only item that may improve the board itself | small code, light runs |
| 5 | Bug 2: draw weaker and hotter brakes, once with slowness tied to it | Distances are too kind. Size unknown until a brake is measured | new draws |
| 6 | Bugs 3 and 4 with C: one state for the plate that follows the current | One rewrite cures all three. No published number waits for it | medium |
| 7 | Bugs 6 and 7 | Leave them, and say so in the docstring | none |

## Experiment cards

**1. Does the stop board survive real opening?**
- Why: new bug A.
- Method: one nominal joint, brake `squeezed=False`, board unchanged, no fault, 0.7 s. Repeat with the board told.
- By hand: false stop 64 ms after release, then none.
- Would change our minds: no stop in the first run.
- Load: light. Priority: 1.

**2. Which healthy brakes does the bench-day kit refuse?**
- Why: bug 1.
- Method: healthy machines with grip times 19.4, 21, 22.5, 24 and 25.4 ms at 4 and 7 N·m, through the step "tap" only.
- By hand: at 4 N·m PASS from about 22.5 ms, at 7 N·m from about 24.1 ms.
- Would change our minds: PASS at 21 ms.
- Load: heavy, because the drive program runs. Priority: 2.

**3. Can the board see a stuck minus switch in time to help?**
- Why: bug 5. This fault has the worst top-speed distance in the table.
- Method: correct the reading, add the 1 ms rule, let the drive hold until 113 ms in a planned stop. Replay the 16 machines.
- By hand: seen at 0.83 A in all 16. The longest grip time is 90 × 1.252 = 113 ms.
- Would change our minds: a healthy machine trips the rule.
- Load: light to heavy. Priority: 3.

## Limits

- Everything here is code reading and hand sums.
- We did not read the whole plant solver, the firmware model or every caller.
- We did not open the maker's data for a hot coil. It stays unverified.
- No real brake was measured by this project.

**Sources:** mayr B.8981.EN, issue 2023-11, pp. 15, 16, 18, local copy `docs/datasheets/revc/mayr-8981.pdf`. Project code and pages as named.
