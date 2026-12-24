# Brake on a sagging 24 V rail: count of three reviews

2026-12-23. Counts votes on [brake-low-supply](brake-low-supply.md). Reading and hand sums only.

**Nine changes stand. The 0.54 A alarm must not close a brake yet.**

Votes in order: [review](brake-low-supply-REVIEW.md) (of an earlier version), [second vote](brake-low-supply-VOTE2.md), this reviewer. "Late" = agreed only after reading the second vote: weaker support. "–" = no vote.

## Stands

| Final wording | Votes | Evidence | File |
|---|---|---|---|
| 1. Pulse share = 8.96 / (rail + 0.63 V), at most 61 % | yes, yes, yes. Cap: –, yes, late | Today's fixed third gives 7.3 V, not 8 V | `board_g474.c` |
| 2. Opening push 200 ms | yes, yes, yes | mayr p. 18: 140 to 210 ms; a slow, worn brake needs 168 ms | `stopboard.c` |
| 3. After the push: above 1.1 A and rail at least 22.6 V, else close. Proves the push, not the plate's movement | yes, yes, yes | 8 V alone looks healthy today | `stopboard.c` |
| 4. Rail under 21.6 V: open no brake, ask for a planned stop | –, yes, yes | Code judges only above 28 V | `stopboard.c`, `walk.py` |
| 5. Rail under 14 V: close all brakes **of this board**, not of the robot. Delay still open | –, yes, yes | Braking everything while stepping: 45 of 76 simulated robots fell | `stopboard.c` |
| 6. First movement: half of (torque up − torque down). Take the limit from a measured healthy joint | yes, yes, yes | A constant load cancels. On a standing leg it is not constant | `VIRTUALJOINT.md` |
| 7. Drop-out guess: add 64 %, **keep 70 %** as stress case | remove, keep, keep | Below | `circuits.py` |
| 8. Test a sag and "8 V only" in both models; correct "low: kept, at once" | yes, yes, yes | They know only 24 V or 0 V | `walk.py`, `boards.py`, `STOPBOARD.md` |
| 9. Size the 24 V converter for 3.4 A; stagger the four brakes' pulses | –, yes, late | 2.5 + 3 × 0.31 A. LM5013: 3.0 A nominal, 3.5 A maximum | `STOPBOARD.md` |

**Why 70 % stays.** It sets our slowest stop (chosen clamp, stopped while opening, formula in `circuits.py`): 1.2 × (20 + 33.5) = 64 ms. With 64 % it is 1.2 × (20 + 28.2) = 58 ms. Removing it would shorten a safety time without a measurement.

**Cheaper first step for change 1** (this reviewer only, not counted): a fixed 37 % gives 8.15 V at 24 V and 7.27 V at 21.6 V. That changes one number.

## Fell

| Change | Why |
|---|---|
| Remove the 70 % case | One vote of three |
| "Let the drive hold the load" after a drop-out | Second vote against, this reviewer late. The program lets the drive go 45 ms after closing (`decide.h`) |
| Power good pin as a needed part | Yes, optional, no. The 24 V input sees the same rail |

## Undecided

| Question | Settled by |
|---|---|
| Close below 0.54 A? Votes: slow sags only, report only, undecided. A healthy hot coil can read that low in the pulse ripple. **Until then close at 0.40 A and only report 0.54 A** | Card A: drop-out current, cold and hot |
| Grip left with 8 V only: 46 to 73 %, or zero? | Card B |
| Does the plate always snap shut? | Card A, slow fall |
| Is 22.6 V too strict on an empty battery? By hand 22.7 to 23.5 V remain at 3.4 A | Measured converter |
| Does mayr's monitor suit this brake? | mayr |
