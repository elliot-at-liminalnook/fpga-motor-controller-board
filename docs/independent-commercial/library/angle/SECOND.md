# True angle at start: count of the second reviews

*2026-12-23. Three reviewers; a change needs two votes. Joint figures are simulation inputs or estimates. Nothing was measured.*

**The two checks before the brake opens stand, 3 of 3.** Twist subtraction, extra sensors and finding 9 fall.

"Zero" is the joint angle matched to the motor at set-up. "Record" is the angle saved at a stop.

## Changes that stand

| # | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1 | Brake closed: compare motor with joint sensor, then joint angle with the record. Refuse on either. Any whole number of motor turns (24° each) slips through today | 3 | `boards.py:112`, `host.py:38`. One turn: missed 16 of 16 (our simulation). More: code reading | STOPBOARD step 4; VIRTUALJOINT 11, 118 |
| 2 | Memory limit 100 mrad, a **first value**. Clear the "clean" mark before the brake opens. Save only when the arm is still | 3; "still" 2 | Healthy worst case 84 mrad; ringing up to 78 | STOPBOARD, BENCHDAY |
| 3 | Keep the 65 mrad fit limit. Set zero **midway** between readings loaded both ways | 2 | 21.4 twist + 15 half play + 5.5 calibrated sensor = 42 mrad | COMMISSIONING steps 1, 3 |
| 4 | Memory only refuses. A person confirms by a mark or stop, not a key press alone | 3 | Logic; one user report | STOPBOARD restart |
| 5 | Lock magnet to holder, holder to shaft, sensor board to housing | 3; whole chain 2 | No reference, design decision | WHERE-CUSTOM |
| 6 | Measure the angle pulse rate at set-up; refuse an unexpected one | 3 | Simulated board calls an angle dead after 3.5 ms | STOPBOARD start test |
| 7 | Stop touch only as fallback without a good record, nobody in reach. Not ready to program: no tested contact threshold | 2; review 3 against | Hand sums | BENCHDAY, HOLDARM |
| 8 | Add: an output encoder does not show its own slip | 2 | Follows from 1 | COMMISSIONING 106 |
| 9 | Card A first, adding load reversal with one-sided and midway zero | 2 | Expect 78 and 42 mrad | Virtual joint |

## Clashes settled

- **Smallest slipped reading in the memory check:** report 190 mrad, review 2 260 to 306, review 3 229. With a midway zero: 419 − 65 − 42 − 5.8 = **306 mrad**. Review 3 counted play and twist twice.
- **Largest silent small slip:** review 1's 122 mrad applies only with twist subtracted. With change 3 it is 65 + 42 = **107 mrad, 43 mm** at the hand.
- **Siemens window:** the report found no default. I opened [p. 366](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=366): machine data 36944 defaults to 0.01. The unit is mm or degrees ([09/2011 edition, p. 8-391](https://cache.industry.siemens.com/dl/files/559/57024559/att_103854/v1/FBSIsl_0911_en.pdf)). It does not support our 100 mrad.
- **MA600A sheet:** I checked. Its pages are marked confidential.

## Changes that fell

- **Subtract expected twist** (1 vote). It needs the load, unknown for a leg on the ground. Change 3 is simpler.
- **Second sensor hub or ADMT4000 turn counter** (1 vote, "study, not buy first"). It covers a rare double fault.
- **Finding 9, MA600 against MA600A** (0 votes). Unusable source. Change 6 replaces it.

**Before publishing:** the MA600A figures are now removed from this folder. Check `library/stopboards/` and `library/guesses/` too. The coordinator must decide whether the MA600 sheet's milder "proprietary" footer also bars it; STOPBOARD 71 and 328 rest on it.

## Undecided, one vote each

| Proposal | What would settle it |
|---|---|
| **Save a record only after a stop without an angle fault, and only if the drive kept its turn count** (review 3). Otherwise a slip caught while running is saved as truth. My reading of `boards.py` agrees. **Settle before coding** | Card A: slip one turn while running, stop, restart |
| A hand release of the brake clears the mark (review 2) | Card A: cancelling pair |
| Printed angle scale; the person types the reading before seeing the computer's (review 3) | Reading trial on an unpowered arm |
| First order is "stay here" (review 1) | Second reading of the moteus code |
| Prove the angle before the force zero, WATCHMORE 161 (review 3) | A second vote; it is free |

**Added after the citation audit:** these sums use the *typical* sensor error, 5.5 mrad. With the MA600's maximum after calibration it is 6.4, so 42, 78, 84, 107 and 306 become 43, 79, 85, 108 and 305 mrad in the [report](REPORT.md). No limit changes.

**Limits** still need card C (parked overnight) and each joint's measured play and stiffness. The 84 mrad omits the brake's own play: 1.2 mrad per degree. How often magnets slip is unknown.
