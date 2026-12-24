# Standards and accidents: no standard clears a home robot, and the accidents point at the brake

*2026-12-23. Corrected after a [citation audit](../audit/standards.md) and three [second opinions](SECOND.md). Reading and hand sums only. Our own numbers are simulation or estimates. Nothing of ours was built or measured. This is not a safety assessment.*

**The answer**

- **No standard we found is written for a walking robot at home.**
- **The brake needs more care than the drive.**
- **The stop button is undecided for a stepping robot.** Two of our pages disagree.
- **Distance protects people, not our stop boards.**
- **Nothing here argues for a custom drive.** Weak evidence: we picked accidents where brakes failed.

Details: [which](which.md), [accidents](accidents.md), [numbers](numbers.md), [REVIEW](REVIEW.md), [SOURCES](SOURCES.md). **Where they differ, use this page.**

## What it changes in our design

All six stand after the second opinions, reworded.

| Change | File |
|---|---|
| **1. Stepping.** Until a stop-button rule is tested, step only under a nearly tight overhead support, sized for about 1.8 to 2.7 kN (50 or 100 mm of slack, by hand). The support is our judgement | ROBOTSTOP, STOPBOARD |
| **2. Brake test.** Test each brake at 1.3 times *its own* load, at every start and at least every 8 hours or shift. Count the torque at the brake, gravity included. Arm hanging or against a stop, travel limited | STOPBOARD 255 |
| **3. Weak brake supply.** Watch the 24 V rail while running, first limit 21.6 V, also in the start test. A sag warns and asks for a planned stop. It does not close the brakes at once. Set the coil's on-time to 8 V ÷ measured rail | STOPBOARD, board firmware |
| **4. Service.** Before loosening motor, gear or brake, the arm hangs, rests, or is held by a stand or pin | BENCHDAY |
| **5. Trapped person.** Write the plan before a joint with a brake first gets power: drive off, then support the arm | STOPBOARD, ROBOTSTOP, FAULTTREE |
| **6. Rotor screws.** Coated screws, no liquid thread locker | BENCHDAY |

**Fallen:** a stop at 0.54 A coil current, and the change to STOPBOARD 355, whose line is about the supply cut.

## Findings

**1. Our stop button closes every brake. Our own simulation says that is wrong while stepping.**
- 45 of 76 stepping robots fell when everything braked. Each also had one joint with a frozen program. Nobody has simulated the button on a healthy robot.
- EU law that applies from 20 January 2027: an emergency stop must act "without creating additional risks".
- A real Unitree G1 came to a balanced stand 0.5 to 1.3 s after its *safety communication* was lost, in 12 of 12 trials (four ways of cutting it, three trials each). Its stop-button results are not published.
- Source: [ROBOTSTOP](../../topics/ROBOTSTOP.md) 32, 47; EU 2023/1230, Annex III, 1.2.4.3 and Article 54 ([EUR-Lex](https://eur-lex.europa.eu/eli/reg/2023/1230/eng), [copy](https://www.certifico.com/component/attachments/download/60146)); [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), section VII.
- Type: our simulation, legal text, measured. Confidence: high for the texts, low for the button.

**2. Test each load-holding brake at 1.3 times its load.**
- Heavy joint: 1.3 × 17.3 = 22.5 N·m, or 1.5 N·m at the brake (÷ 15).
- On a level arm a motor push of 1.5 N·m puts 2.65 N·m on the brake downwards and only 0.35 upwards.
- The test is automatic, in a safe position, and repeated after a brake repair. The maker allows 5° of rotor turn, plus play and twist.
- A passed push does not prove a good moving stop.
- Source: [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), Table 2, 2.1–2.5; mayr static test sheet, p. 1. More in [brakes](../brakes/REPORT.md).
- Type: insurers' guidance, maker's specification, estimate. Confidence: high.

**3. A weak supply can make a brake drag, and our board does not look for one while running.**
- Real case: a Kobe lift, 2018. The holding voltage was 56 V instead of 70 V. The panel presumes that the brake rubbed, overheated and lost grip.
- By hand: a cool coil carries 8 V / 9.55 Ω = 0.84 A, one 100 °C warmer 0.60 A. Our alarm acts below 0.4 A. A stop at 0.54 A would be too close to a healthy hot coil.
- Code: the running check looks only for a rail above 28 V. The start test accepts 20 V.
- The 21.6 V borrows the maker's ±10% on coil voltage, an assumption.
- Source: [Kobe report](https://www.mlit.go.jp/report/press/content/001479933.pdf), 2.4.5, 3.2, 3.3; `studies/stopspec/walk.py` 108–110, 201, 299; `studies/boardfirmware/fw/stopboard.c` 164, 206; mayr B.8981.EN p. 15, section 7.
- Type: measured voltage and presumed cause (lift), code reading, estimate. Confidence: high for the missing check, low for the limit.

**4. Taking the motor off takes the brake off.**
- Real case: a theatre, 2011. A motor's brake held 12 seats. Workers removed the motor, the seats fell and one worker died. Our brake also sits on the motor side.
- Source: [WorkSafeBC](https://www.worksafebc.com/resources/health-safety/incident-investigation-report-summaries/worker-suffered-fatal-injuries-after-being-struck-by-theatre-seating?lang=en). Official investigation. Confidence: high.

**5. Stopping does not free a trapped person.**
- Real case: in 1984 a stalled robot kept pressing on a man for about 30 minutes.
- Ours, brake **open**, motor off: the load presses with 17.3 / 0.4 = 43 N at the hand.
- Ours, brake **gripping**: the squeeze locked in is unknown. Lifting the arm against the brake takes about 150 N (hot brake) to 306 N (strongest brake), gear friction left out.
- Source: [Etherton and Collins](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf), pp. 15–16; date from [NIOSH 85-103](https://stacks.cdc.gov/view/cdc/148644/cdc_148644_DS1.pdf).
- Type: official investigation, estimate. Confidence: high for the case, medium for our sums.

**6. The brake's maker rules out liquid thread locker on the rotor disk.**
- It can reach the friction lining. Coated screws are recommended. The 2022 issue lacks the note, so use the 2023 one.
- Source: mayr B.8981.EN, 23/11/2023, section 9.1, p. 23. Maker's specification. Confidence: high.

### True, but they change nothing we build

**7. The public force table is not a pain limit.** We use only its hand and lower-leg rows, which roughly agree with measured pain.
- Value: its force limits run from 65 N (face) to 220 N (thigh) and are set to stay below minor injury. Its pressure limits, a separate column, are pain thresholds. Measured pain limits are lower in 10 of 12 body regions: chest 60 to 90 N against 140 (slow squeeze, padded, 75th percentile).
- Source: [DGUV FB HM-080](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), Table A.2; [Fraunhofer FP430](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf), Table 22. Guidance, measured on people. Confidence: high.

**8. No stop path in our table protects a finger already in a closing gap.**
- Value, by hand: a 15 mm finger is squeezed to 35% of its thickness, at 245 N, after 1.5° (0.375 m from the axis, 92 N·m of wrong torque with gravity) to 2.6° (0.21 m, 52 N·m). Arm motion is left out, so real cases can be worse.
- **245 N is not a safe limit.** It is the lowest injury in one study of donated hands (Kent and others, 2008). Hohendorff, who quotes it, warns of serious injuries even below 100 N.
- Source: [Hohendorff and others](https://d-nb.info/1194176852/34), discussion. Measured on donated hands, estimate. Confidence: medium.

**9. Most robot deaths we could count involved a robot moving under power:** 78% of 41 US deaths, 1992 to 2017. This supports RECOMMENDATION 7.
- Source: [Layne 2023](https://stacks.cdc.gov/view/cdc/230667), p. 458. Official statistics. Confidence: high.

**10. The nearest home standard is being replaced.** The successor to ISO 13482:2014 was listed as "under publication" on 11 November 2026. We could not confirm that it is out. File: ROBOTS.
- Source: [Genorma](https://genorma.com/en/standards/iso-13482). Standards catalogue. Confidence: medium.

## Contradictions with our pages

| File and line | It says | Better | Votes |
|---|---|---|---|
| `topics/STOPBOARD.md` 255 | 17.3 N·m | 1.3 times each joint's own load | 3 of 3 |
| `ARCHITECTURE.md` 215 | Over people: certified drive and *a* brake | One ordinary brake is not enough where people cannot be kept out in automatic running. For short set-up stays the guide accepts one tested brake | 3 of 3 |
| `topics/STOPBOARD.md` 149 | "24 V rail low" noticed | "Rail gone": tried only at 0 V | 2 of 3 |

One vote each, so not counted: STOPBOARD 40 and 49 should warn of falls, 131 should list a dragging brake, 286 omits the 0.4 A limit.

## What remains unknown

- The current at which our brake starts to drag, and its failure rate. Our 1% is a guess.
- Whether our 24 V rail can sag.
- Whether a failed robot arm brake has injured anyone. Our search was cut short.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A. What should the button do?** It may fell robots | Simulate healthy stepping robots, and one misbehaving program: all brakes, or foot down first | Many falls, against few | Second rule fells over 10% | Heavy, 1 |
| **B. Does the new rail rule work?** | Lower the simulated rail from 24 V, coil cool and hot | Today silent down to 0.4 A. With the rule, a warning at 21.6 V | No warning | Light, 1 |
| **C. When does the brake drag?** Sets the limit | Bench, no arm: lower the coil current, cold and hot | No basis for a number | Drag above 0.54 A | Hardware, 1 |
| **D. How hard is a trapped hand pressed?** | Force gauge, no person, brake open and closed | Open: 43 N | Closed exceeds open | Hardware, 2 |

## Corrected after the citation audit

All four corrections and all wording points of the audit were checked at their sources again.

- **Finding 1:** "radio link" became "safety communication". One of the four cuts was a cable and one stopped the safety controller. The date of the EU law was added.
- **Finding 3:** section 3.2 added. The cause is presumed by the panel, not measured.
- **Finding 5:** the year now has its own source. The audit's link to NIOSH 85-103 timed out, so we link another official copy, which we read.
- **Findings 7, 8, 10:** wording tightened. 245 N is credited to Kent and others.
- **Second opinions:** the six changes reworded. "193 N" is now a range. FIRSTJOINT dropped, since its joint has no brake. The 0.54 A stop and the STOPBOARD 355 row fell.
- **Rejected objection kept:** a jerk after torque-off of 0.6° at our joint, from the guide's 180° per pole pair with two power-stage faults at once (IFA Report 4/2018e, p. 23). Allow one electrical turn, 1.2°.
- **Withdrawn before the audit, still withdrawn:** seven claims, listed in the notes at the top of the detailed pages.
- **Audit corrections rejected:** none.
- **Confidential sources:** none found in this folder.
