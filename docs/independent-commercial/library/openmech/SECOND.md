# Open gears, motors and brakes: count of the second reviews

*2026-12-23. Three reviewers; a change needs two votes. Joint figures are estimates or simulation. Nothing was measured.*

**The first joint does not change: bought steel gear, motor and brake.** What stands is one optional elbow test, one brake rule and some labels.

*Play*: how far the output turns before the gear touches. *Slip torque*: where a closed brake starts to turn.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Changes that stand

| Finding | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 2, 3 | Optional: bench-test the Twente 11:1 pinwheel gear beside the Berkeley gear, for an elbow. Keep the ranking until then | 3 | Paper, tables II to IV. Card A lacks the Berkeley gear | `OPEN-HARDWARE.md` |
| 2 | Do not forecast wear: "70 to 90 h" is a line through two points | 2 | Authors blame a raised printed edge that wore off | Card A |
| 2 | Add a steady 3.2 N·m hold | 2 | The arm always holds that; the gear tests were swings | Card A |
| 3 | Plan with the pinwheel's values. We found no finished CAD of the other type | 3 | [Its script](https://raw.githubusercontent.com/geez0x1/2023-cycloidal-drive-nonpinwheel/HEAD/design_tools/nonpinwheel/cycloidal_nonpinwheel_Fusion360.py) draws rotor and housing outlines only (checked) | `OPEN-HARDWARE.md` |
| Change 3 | Do not put **our 4 N·m brake** behind this gear: it may slip only at 4 × 1.75 × 11 = 77 N·m | 3 | The gear's 36.4 N·m is a load carried, calculated from current, not a strength | `OPEN-HARDWARE.md` |
| Change 3 | Size any smaller brake by its **upper** slip torque, then test repeated stops | 2 | No source tests a brake stop on a printed gear | Same |
| 6 | Ratchet row: "10 to 25 ms, our guess" | 3 | No source given | `HOLDARM.md` 145, `parts.py` 37 |
| 6 | Card B: add 20 ms to notice the fall. A 60 ms pawl then means 123 mm, not 69 | 2 | ½ × 96 × 0.4 × 0.080² m. Limit: 100 mm | Card B, now low priority |
| 9 | Beside "60 h", write "about 2.5 N·m from the weight alone" | 3 | 0.5 kg × 9.81 × 0.5 m. The paper gives no torque | `OPEN-HARDWARE.md` 97 |

**Confirmed, no action (2 votes each)**

- **1:** 28 N·m peaks stripped PLA planetary gears. That is a better reason for steel, not a new choice.
- **4:** the 2025 Twente files are the most complete; the numbers are second-hand.
- **5:** ROMOMO stays a comparison, not an open part.
- **8:** the Open-Source Leg does not fit.

## Changes that fell

- **"No motor brake behind a printed gear" as a general rule.** All three corrected it; two found it too broad.
- **Finding 7, home-made brakes** (1 vote; one could not check). We buy brakes.
- **High priority for the ratchet rerun.** Two hand sums already show that a 60 ms pawl misses the limit.

## Undecided, one vote each

| Proposal | What I found | What would settle it |
|---|---|---|
| Our load has too little inertia, so drops look too long (review 2) | Sum right: 17.28 N·m with 0.18 kg·m² needs 17 kg within 0.10 m. **Check first: it touches every hand-drop figure** | Real arm mass and shape |
| Guide: "Printed gears fail quickly" is not simply "Contradicted" (review 3) | Confirmed: `guide/motors-B.md` 168 cites two light tests only. **Worth fixing** | A second vote |
| Choose ratio and motor before printing (review 3) | Confirmed: be8108 at 11:1 is not among the bad-day passes; 11.5:1 passes by 1.1% | Package study with this gear's friction |
| Elbow brake of 1.3 N·m (review 2) or 0.64 (review 3) | They clash. 1.3 can slip at 25 N·m, above the gear's 15 N·m endurance test. 0.64 gives 7 at the joint, below our 9.6 peak | Decide what the brake must hold |
| ROMOMO needs about 31 V at our peak (review 2) | Sum right, but the voltage constant is inferred | Maker's definition |
| Force sensor in card A (review 2) | The test script says 40 A gives about 31 N·m, not 36.4 | The sensor |

**Do first, free:** open the Twente files (card C).

**Still unknown:** any open gear's life at 17 N·m steady.
