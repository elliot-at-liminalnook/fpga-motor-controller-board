# Guess register: the count after three second checks

**Eight changes stand, all with corrected wording. "Order MA600, not MA600A" fell. None argues for a custom drive.**

Written 2026-12-23 from [REPORT](REPORT.md) and checks [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md). Numbers are hand sums or our simulation; nothing was measured. REPORT has since been brought into line with this page.

**Words.** *Play*: free movement before gear teeth touch. *Twist*: how far a loaded gear bends. *Flange*: the torque sensor between gear and arm.

## Changes that stand

| No. | Final wording | Votes | Evidence | Affects |
|---|---|---|---|---|
| 1 | Describe the arm by mass, balance point and inertia. Predict again before ordering | 3 of 3 | Today's arm needs 17.2 kg within 0.10 m. "31 to 48 % further" is the extreme arm; an even bar gives about 13 to 21 % | VIRTUALJOINT 34, `data.py` 21 |
| 2 | Fit a short steel output shaft **and** allow for 35 mrad of play. Until then, model aluminium | 3 of 3 | Maker states aluminium 7075. 640 N·m/rad is a low case. Play is one user's report | `data.py` 14, 22 |
| 3a | Write down the largest push allowed | 3 of 3 | Trips at about 68 N (nominal gear), 34 N (kit, low case) | STOPBOARD, PARTS |
| 3b | Subtract twist in the **angle** rule | 3 of 3 | Twist is about 43 of 60 mrad in a quick lift | `boards.py` |
| 3c | Subtracting it in the **path** rule is optional, not the cure | 2 of 3 | Gains only 8 to 17 N; the drive's own softness dominates | `boards.py` |
| 4 | Test the brake at 1.3 times the load for holding (1.5 N·m at the motor), and at about 2.8 N·m for stopping | 3 of 3; the 2.8: 2 of 3 | A brake that just passes 1.3 lets the hand move about 0.3 m. The guidance is for machine tools: our choice, not a duty | STOPBOARD 255 |
| 7 | 105 N·m is not the gear's ceiling. If the owner approves such a test, start with slow brake stops and watch the flange peak | 3 of 3; slow start: 2 of 3 | Hand peaks: about 95 to 160 N·m. Flange: rated 100, safe to 120, last limit 150 | PARTS 20, BENCHDAY 274 |
| 11 | State how the arm arrives before reading the holding current | 3 of 3 | 11.4 to 15.6 A by hand; locked range 10.8 to 12.9 A | VIRTUALJOINT 268 |

Smaller, 2 of 3 (finding 10): turn the bare motor first, and do not widen the friction mark to 3 N·m (BENCHDAY 83).

**Limit on change 4.** I opened mayr's test leaflet (04/26/2022, p. 1). The brake's lowest torque must exceed 1.25 times the test torque. So 2.8 N·m fits up to 80 °C; above that, ask mayr. It also expects 5° of rotor movement, so "nothing may move" is too strict.

## Changes that fell

- **5, "Order MA600, not MA600A": 1 of 3.** As delivered, the MA600 puts the pulse signal on no pin (MA600 Rev. 1.0, Table 29). The MA600A is unverified, because its only sheet found is confidential. **Instead:** name the exact chip, program pin setting and pulse rate, read both back, and measure the pulses at start. All three checks ask for that measurement. Affects STOPBOARD 71, 328.
- **6, current sensors: no design change.** Noise moves the hand about 0.4 mm. Correct SPEC 109.
- **8, longer permission: no votes.** Check 1 called 20 against 50 ms a real conflict. The files show two settings: our permission (`joint/image/settings.py`) and the maker's time limit (PACKAGE 140). Keep 20 ms.
- **9, battery: 1 of 3, for the cell figures only.** 647 W per joint needs about 12 rad/s; the board stops the joint at 10.

## Undecided

| Question (one check each) | What settles it |
|---|---|
| Must the path rule use the ordered torque? A drive that misreads current could excuse itself | Card C |
| Should an unusual gear stop the bench day? Play over 32 mrad does today (`marks.json`, `judge.py`) | Card F, with a hard upper limit set beforehand |
| Reset the drive's damping for the new arm? | Card A |
| Real-time priority for the robot computer? | Card D, both ways |
| How high is the flange peak? (hand sums disagree) | Card A with the strongest brake |
| Which steel shaft? | A maker's sheet with yield strength |
