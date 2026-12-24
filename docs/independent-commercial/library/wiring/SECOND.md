# Wiring: which changes stand after three second reviews

**Eight changes stand. The differential pair, alloy wire and one page correction fell.** 2026-12-23. Votes come from reviews [1](SECOND-1.md), [2](SECOND-2.md) and [3](SECOND-3.md) of the [report](REPORT.md). Joint figures are our simulation or hand estimates; nothing was measured.

*Ground shift* is voltage between a drive's ground and the stop board's, caused by current in the minus wire.

## Changes that stand

| # | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1 | Measure each drive's ground shift, in both directions. With a CAN ground wire, a fixed 1 V limit acts only from about 8 A | 3 of 3, corrected | 1 V ÷ 0.124 Ω (estimate) | STOPBOARD |
| 2 | Correct "open minus wire means no power": the drive can run on | 2 (1, 3) | `walk.py:165` | STOPBOARD, `walk.py` |
| 3 | Plan health receiver levels of 1.6 V rising, 1.0 V falling. Simulate first | 2 (1, 2). 3: not yet | Clash 1 | STOPBOARD |
| 4 | Keep the CAN ground wire until the open-minus test. It does not protect the pins by itself | 2 (1, 2). 3: not a change | Pin current 0.37 A without, 41 mA with; limit 5 mA (ST DS12288) | STOPBOARD, PACKAGE |
| 5 | Clamp cables beside each plug, signal plugs too | 3 of 3 | moteus `electrical-setup.md` asks for strain relief on the XT30; signal plugs are our extension | PACKAGE |
| 6 | Store the reset lead's voltage; warn on drift, never stop | 2 (1, 2). 3: against | Clash 3 | STOPBOARD, RESETSTOP |
| 7 | Halve the finger drive's (c1) health pulse rate, once the emulator confirms the longest gap | 3 of 3 | 0.092 ms, against 0.17 ms allowed | FAULTWIRE |
| 8 | Measure cable coupling before settling the health wire. State the limit with its cable length | 3 of 3 | 183 pF/m was for 2 m | STOPBOARD, FAULTWIRE |

**Facts to record, no design change (reviewers 1, 2):**
- The r4.11's CAN chip survives only ±14 V, so avoid it where a minus can open. We do not plan to use it. *PACKAGE.*
- A stop-wire gap can release an x1 after 0.067 ms, at latest about 0.17 ms, not 0.14. *FAULTWIRE, FALSESTOP.*

## Clashes settled from the files

1. **Room left for the x1 health pulse is 0.16 to 0.26 V, not 0.02 V.** The report used a driving current. `supply.json` gives 647 W returned per heavy joint. Two joints make 34 A at 37.8 V, or 52 A at the study's empty battery, 24.8 V. Overspeed could still use it up.
2. **"c1 on an arm branch" is not our robot.** PACKAGE puts n1 or x1 on arms.
3. **Ground shift would trigger the reset-lead warning, as coded.** `walk.py:103` divides by a constant 3.3. Divide by the drive's measured 3.3 V first.

## Changes that fell

- **Differential health pair:** only reviewer 1 kept it, as an option. New levels handle ground shift without another wire. Strong cable coupling could revive it.
- **High-strength alloy wire:** no votes as a rule. The patent test bends far more sharply than a clamped cable, and nobody found crimp data for our plugs.
- **"Health fails first" (STOPBOARD line 205):** wrong for the coded rules. When a joint pulls hard, the reset-lead limit trips at 0.09 to 0.23 V of shift and the 3.3 V limit at 0.30 V. Health needs about 0.52 V, while braking.

## Undecided: one vote each

| Proposal | What would settle it |
|---|---|
| Fix those two limits, or a healthy joint may be stopped (3). We confirmed the rules at `walk.py:103–104` | Sweep −1 to +1.5 V of shift; check all three limits. Light, **first** |
| Read shift on the drive's 3.3 V lead, not across the 10 Ω (3). No new pin | The drive's 3.3 V tolerance, unverified |
| Limit of 0.1 V + 13 mΩ × branch current (2) | Open-minus circuit run, with and without CAN ground |
| After an open minus, brake, then cut the branch (3) | Repeat the walk with the drive still powered |
| Four other page corrections (1) | A second reader |

Real ground shift, cable length and stop board position are unknown. Every margin scales with them.
