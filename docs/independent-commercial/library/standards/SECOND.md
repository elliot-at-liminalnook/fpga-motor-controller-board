# Second opinions counted: all six changes stand, five of them reworded

*2026-12-23. Count of reviews [1](SECOND-1.md), [2](SECOND-2.md) and [3](SECOND-3.md) of the [report](REPORT.md). Two of three votes needed. Nothing measured. Not a safety assessment.*

## Changes that stand

**1. Stepping (3 of 3, corrected).** Until a stop-button rule is tested, step only under a nearly tight overhead support.
- The support is our judgement. Size it for about 1.8 to 2.7 kN (50 or 100 mm of slack, by hand).
- Evidence: 45 of 76 simulated robots fell when everything braked (ROBOTSTOP 47).
- Files: ROBOTSTOP, STOPBOARD.

**2. Brake test (3 of 3, corrected).** Test each brake at 1.3 times *its own* load, at every start and at least every 8 hours or shift.
- Count torque **at the brake**, gravity included: 1.5 N·m for the heavy joint.
- Test with the arm hanging or against a stop, and limit travel. On a level arm the same push gives 2.65 N·m down, 0.35 up.
- Evidence: DGUV FBHM-005, Table 2, 2.1 to 2.5.
- File: STOPBOARD 255.

**3. Weak brake supply (3 of 3, corrected).** Watch the 24 V rail while running.
- First limit 21.6 V, also in the start test, which now accepts 20 V. It borrows mayr's ±10% on coil voltage (B.8981.EN, section 7), an assumption.
- A sag **warns and asks for a planned stop**; it does not close brakes at once (reviewers 2, 3).
- Set the coil's on-time to 8 V ÷ measured rail, not a fixed third (reviewers 2, 3).
- Evidence, reopened: `walk.py` 110, 299; `stopboard.c` 164; `board_g474.c` 114.
- Files: STOPBOARD, board firmware.

**4. Service (3 of 3, corrected).** Before loosening motor, gear or brake, the arm hangs, rests, or is held by a stand or pin.
- Evidence: WorkSafeBC case; DGUV FBHM-005, Table 1, W1 and W2.
- File: BENCHDAY, not FIRSTJOINT, which never mentions a brake.

**5. Trapped person (3 of 3, corrected).** Write the plan before a joint with a brake first gets power. Drive off, then support the arm.
- Replace "193 N" by about 150 N (hot brake) to 306 N (strongest brake), gear friction left out.
- Files: STOPBOARD, ROBOTSTOP, FAULTTREE.

**6. Rotor screws (3 of 3).** Coated screws, no liquid thread locker.
- Evidence: mayr B.8981.EN, 23/11/2023, p. 23. The 2022 issue lacks the note.
- File: BENCHDAY.

**Page corrections**
- ARCHITECTURE 215 (3 of 3, as wording): one ordinary brake is not enough where people cannot be kept from under the arm in automatic running. DGUV Table 1 (E3) accepts one tested brake for short set-up stays.
- STOPBOARD 149 (2 of 3): "low" was tried only at 0 V. Write "24 V rail gone".

## What fell, and why

- **STOPBOARD 355, "once per working day".** Checked: that line is about the supply cut.
- **A stop at 0.54 A.** Too close to a healthy hot coil, 0.60 A.
- **Finding 7.** One vote; we use only two of its rows.
- **Finding 8.** A valid warning (2 of 3), but no change. Checked: 245 N is from Kent and others; Hohendorff only quotes it.
- **Findings 9, 10.** Nothing to build.

## One vote only (reviewer 3), not counted

The first three are true in our files.
- The push test needs a live drive, but the start test holds drives in reset (STOPBOARD 238–242).
- STOPBOARD 286 omits the 0.4 A limit, a bare number in the code.
- FALSESTOP stage 5 drops the tether without a tested button rule.
- STOPBOARD 131 should list a dragging brake as "not modelled".
- STOPBOARD 40 and 49 should warn of falls.

## Undecided

| Question | What would settle it |
|---|---|
| What should the button do while stepping? | Card A, plus a misbehaving program |
| When does the brake drag? | Card C, on a bench |
| Free a person by opening the brake (reviewer 2), or with a bar and removable coupling (3)? | Ask mayr about a hand release; dummy trial, supply off |
| Can our 24 V rail sag? | Converter datasheet above 3 A, then a bench test |
