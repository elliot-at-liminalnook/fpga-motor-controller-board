# Count: keep 20 ms, and do not split the time yet

2026-12-23. Reading and hand sums only. I voted before opening [review 1](permission-time-REVIEW.md) and [vote 2](permission-time-VOTE2.md), except where marked *late*. Review 1 judged an earlier version of [the page](permission-time.md).

"Permission" is the time limit in each order. "Mode 11" is the drive's state after the maker's own limit ends.

## Stands

| Final wording | Votes | Evidence | File affected |
|---|---|---|---|
| **Keep 20 ms.** Not proven quiet | 3 | 4.69 rad/s × 0.030 s × 0.4 m = 56 mm saved | topics/VIRTUALJOINT.md:22, no edit |
| **Do not set 60 / 20 ms with today's board.** It resets the drive about 23.5 ms after the last order | 3 | `decide.h` `T_ASK`; `stopboard.c:203`; `kHealthy`. Code reading, chain not run | topics/STOPBOARD.md |
| **Set real-time priority first, then add the real-time kernel** | 3 | arXiv 2604.19275, table 4; arXiv 2307.04148: 13.4 ms with priority alone | permission-time.md |
| **Say that 9.4, 0.70 and 1.85 ms come from an isolated core at fixed clock speed.** Remove "even on a badly set up computer" and "only a setting" | 2 (vote 2; mine *late*, after checking) | arXiv 2604.19275, sections 4 and 5, through a page converter | permission-time.md; library/guesses/REPORT.md, finding 8 |
| **Record gaps at the drive for 100 h. Above 10 ms, repair first.** A clean run is not proof of the target | 2 | 3 / 100 × 500 = 15 stops still possible; target 0.1 | permission-time.md, card 1 |
| **Give "a planted 20 ms pause" as the reason for 50 ms** | 3 on the finding; wording mine | topics/CAPSTONE.md:103 | topics/PACKAGE.md:140, FLEET.md:105, PROTECTION.md:150 |
| **"The board listens for the drive's answers; it does not ask"** | 3 on the mismatch, 2 on the wording | `board_g474.c:117` | topics/STOPBOARD.md:174 |

**Stand as tests only (card 2), not for the build:**

- The board waits for the brake when orders stopped first: 3. Include one drive with a broken bus lead: the board still hears orders, so it resets as today.
- The drive keeps the last extra torque: 2.
- `servo.inertia_feedforward`: 2. It does not carry the arm's weight.

## Fell

- **100 mm and 46 mm for the split.** With today's board the gain is under 2 mm by hand.
- **A 50 ms permission.** It adds 30 to 75 mm of blind motion in a moving arm.
- **A note beside PROTECTION.md:156.** Line 150 already says it.
- **A new rule "never save under load".** Already in topics/PATCHREVIEW.md:42.

## Undecided

| Question | What settles it |
|---|---|
| Does a repaired split gain 10 mm or more? | Card 2 |
| **Cheaper rival (mine only):** pulses go on in mode 11, and the board closes the brake when orders stop for about 20 ms, not 100 | Add to card 2. Risk: with one broken bus lead the brake may wait until the permission ends |
| topics/RECOVER.md:240 waits 30 ms, then slows. A 20 ms permission would end that first (mine only) | Decide whether legs use this permission |
| A 500 Hz sender for walking programs | Already in library/orders/REPORT.md:24. Read the walking source |
| Is the CAN path 3 or 10 ms late? | Card 1, with the real adapter |

## Order of work

1. Correct the text.
2. Card 1. It alone can change the number.
3. Card 2's light first step: check the reset time on one machine. The rest can wait.
