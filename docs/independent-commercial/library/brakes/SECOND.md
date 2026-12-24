# Brakes: count of the second reviews

*2026-12-23. Three reviewers; a change needs two votes. Joint figures are estimates or simulation. Nothing was measured.*

**All six design changes stand, reworded. None changes the brake or drive we choose.**

## Changes that stand

| Finding | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1 | Push test: **1.5 N·m net on the brake**, arm hanging. Slow rise, 1 to 5 s hold, angle limit, nobody near | 3; "net, hanging" 2 | DGUV p. 9; mayr leaflet p. 1. Level arm, pushing up: 1.5 − 1.15 = 0.35 N·m, so a nearly dead brake passes | STOPBOARD 255 |
| 1 | Repeat after about 8 hours or a shift, in a safe pose | 3 | DGUV 2.1, 2.2 (guidance) | STOPBOARD, new line; 355 is another test |
| 2 | Measure a good brake's turn before changing the 3.4° slip limit | 3 | Leaflet: twist + play + 5°. After a false alarm the drive holds on | `hold.py` 25, BENCHDAY step 4 |
| 3 | Also simulate 45 ms, on **lowering** jobs: a stress case, not a limit | 2; review 3 against | By hand: 34 ms from mayr's table, 49 ms from his text | `brake.py` |
| 5 | "No grease path from gear to brake": shield **without contact**. Keep the push test | 3; "no contact" 2 | B.8981.EN pp. 13, 19. A leak is unproven | Housing drawing |
| 6 | Planned stop: the drive stops the arm first, if the risk assessment allows. Faults brake at once. A second brake never waits | 3; second brake 2 | DGUV 1.6; mayr p. 19 | STOPBOARD rule 3 |
| 6 | A passed push does not prove a short stop | 2 | Brake at 1.5 N·m, from 6 rad/s: 0.49 to 0.75 m by hand | STOPBOARD |
| 8 | Brake check before reset: **study only** | 2; review 3 against | Our handover does it for planned stops | HOLDARM |

**Page corrections**

- `RECOMMENDATION.md` 113 (3 votes): replace "so buy a fast one" with "fit the clamp and measure the grip time".
- `PROTECTION.md` 198 (3): a counterweight helps a slipping gear (287 of 300 held), not a broken coupling (28 of 300).
- `NEEDS.md` 55 (3): right for its 30 N·m brake. Add: 60 N·m gives 16 mm at 32 ms.
- `STOPBOARD.md` 186, `ARCHITECTURE.md` 93 (2): 1200 V is mayr's upper limit, not a need.

Finding 9 is confirmed and changes nothing.

## Changes that fell

- **BENCHDAY push of at most 3.2 N·m** (0 votes). mayr p. 25 allows a slow push to the lower torque limit, 4 N·m. At 3.2 the 3.6 pass mark is out of reach.
- **"HOLDARM tables are empty"** (0). They are filled.
- **45 ms as priority 1.** A 90 to 108 ms brake already ran at top speed downwards: 16 of 16 stopped, also with a frozen drive (VIRTUALJOINT 80, 86).

## Undecided, one vote each

| Proposal | What I found | What would settle it |
|---|---|---|
| **Move the push test after the drives wake** (review 3) | Confirmed: STOPBOARD 238–241 tests before the branch is on. **Fix before coding** | A second vote |
| **Slow BENCHDAY's ramp** (review 3) | Confirmed: 4.3 N·m in 0.28 s. If a good brake turns 5° evenly, `fits.py` 99–111 misreads it. **Fix before measuring the turn** | Light test: planted brake that turns 5° |
| Separate constant for slip (review 3) | Confirmed: `motor` also decides "the drive pushes" | Same test |
| Stop board waits about 30 ms (review 2), or robot computer stops the arm and the board never waits (review 3) | Use the second meanwhile: no new wait in the board | Simulate a fault during the wait |
| Ask for 20 A, not 18 (review 2) | 1.5 / 0.0755 = 19.9 A | Measured torque per ampere |
| Rare push to 3.2 N·m at service (review 2) | Fits the leaflet | Card D, more brake strengths |
| Set the 45 ms reset timer after measuring (review 3) | It can fire at 33.9 ms | BENCHDAY step 6 |
| Study Kendrion High Torque size 05 (review 1) | Confirmed: 5 N·m "minimum guaranteed". Permanent-magnet type | Gear load, coil drive |

**Still unknown:** real grip time, friction growth with angle, torque left after grease. Only a bench can tell.
