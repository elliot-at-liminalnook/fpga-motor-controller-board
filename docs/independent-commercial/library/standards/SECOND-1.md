# Second opinion 1 on standards: the sources hold, but the weak-supply limit has a maker's figure the report missed

*2026-12-23. Reading and hand sums only. Lens: is each value really in the cited source, for this part and version? I did not read the other second opinions. I did look up single points in the first review (REVIEW.md) after opening the sources.*

**The answer**

- **I found no invented source or misquoted value among the design changes.**
- **Uphold changes 2, 3, 4, 5 and 6.** Change 3 can be made stronger.
- **Change 1 is right in direction.** The part about an overhead support is our own judgement. No cited source says it.
- **Finding 8 credits the wrong paper for 245 N.** The number is real, but it comes from an older study.

## Verdicts

| No. | Change or claim | Verdict | My evidence |
|---|---|---|---|
| 1 | No free stepping until the button rule is tested | **Uphold with correction** | 45 of 76 is in ROBOTSTOP, line 47. The legal words are in Annex III, 1.2.4.3. The support rule has no source |
| 2 | Test each brake at 1.3 times its load, at least every 8 hours or shift | **Uphold** | DGUV FBHM-005, Table 2, points 2.1 to 2.3 and 2.5 |
| 3 | Check for a weak brake supply while running | **Uphold with correction** | `walk.py` 108 to 111, 201, 278, 299. The brake manual, section 7, gives ±10% on coil voltage |
| 4 | A stand or pin carries the arm before service | **Uphold** | WorkSafeBC summary. DGUV Table 3 asks for the same, which the report does not mention |
| 5 | Plan how to free a trapped person | **Uphold** | Etherton and Collins, pp. 15 and 16. OSHA directive, p. A-7, item 11 |
| 6 | Coated rotor screws, no liquid thread locker | **Uphold** | mayr B.8981.EN, 23/11/2023, section 9.1, p. 23 |
| 7 | The public force table is not a pain limit | **Uphold** | DGUV FB HM-080, Table A.2 and note 2. FP430, Table 22 |
| 8 | No stop path protects a finger in a closing gap | **Uphold with correction** | 245 N is from Kent and others, 2008, quoted by Hohendorff |
| 9 | 78% of 41 US robot deaths: robot moving under power | **Uphold** | Layne 2023, abstract. Page 458 itself not opened |
| 10 | ISO 13482 is being replaced | **Uphold** | Genorma: stage 60.00, 11 November 2026. ISO's own page refused access |
| Table | One ordinary brake is unsuitable where staying below cannot be avoided | **Uphold** | DGUV Table 1, case A3, asks for a redundant device. Table 3 agrees |

## Details

### 1. The stop button

- **The simulation figure is quoted correctly.** All 76 robots also had a frozen joint, as the report says.
- **The law:** the clause is there word for word. This regulation applies only from **20 January 2027**. Until then the older directive, 2006/42/EC, applies. Its Annex I, 1.2.4.3, has the same words. So the point holds today.
- **Not checked:** a July 2026 EU law also amends this regulation. The cited copy is dated 29 May 2026. I could not see whether 1.2.4.3 changed.
- **The G1 test:** 0.5 to 1.3 s with no topple is in section VII. It was four ways of cutting the link, three trials each. It is a preprint from one company's team. The paper leaves the full stopping-distance curve to later work.
- **Correction:** mark "only under an overhead support" as our judgement. It is a sensible precaution, not a finding.

### 2. The brake test

- **The guide says** 1.3 times the load torque, applied automatically, after 8 hours or a shift at the latest.
- **Its scope is industrial axes that gravity can pull down,** jointed-arm robots included. It is guidance, not a rule for a home robot.
- **By hand:** 1.3 × 17.3 N·m = 22.5 N·m. Divided by 15, that is 1.5 N·m at the motor.
- **The maker leaves the factor open at 1 to 1.3.** So 1.3 is the top of its range.
- **The maker also wants a margin above the test:** the brake's lowest torque must exceed 1.25 times the test torque. That is 1.25 × 1.5 = 1.9 N·m. Size 80 has 4 N·m, or 2.8 N·m at 100 to 120 °C (30% less). It passes.
- **A search found no issue newer than 17 August 2021.**

### 3. The weak brake supply

- **The lift case is correct:** 56 V instead of 70 V. The magnet pulled about 1,968 N against a 2,169 N spring. The report words the cause as an estimate.
- **The code reading is correct.** While running, the 24 V rail is checked only for more than 28 V. "Low" means exactly 0 V. The start test accepts anything above 20 V.
- **The sums are correct:** 8 / 9.55 = 0.84 A. At 100 °C warmer, copper has about 1.39 times the resistance, so 0.60 A. At 10% low voltage, 0.54 A.
- **What the report missed:** the brake manual, section 7, designs the coil voltage for **±10%**. Both issues in the project say so.
- **So a first limit has a maker's basis:** 24 V − 10% = **21.6 V** on the rail. Our start test at 20 V is 17% low, which is outside that range.
- **Better change:** act on a rail below 21.6 V, while running and in the start test. The board already reads this voltage in the model.
- **Limits:** the manual states ±10% for the nominal voltage. Applying it to the 8 V holding level is my reading. A rail check also misses a bad wire or a wrong pulse width, so the current check stays.
- **Card C is still needed.** ±10% says where the maker's promise ends, not where the brake starts to drag.

### 4 and 5. Service and trapped people

- **Theatre, November 2011:** the brake came off with the motor, 12 seats rotated down, and one worker later died. Confirmed through a page reader.
- **A second source for the stand:** DGUV Table 3 lists a support or mechanical lock for maintenance under a gravity-loaded axis.
- **1984:** the robot stalled and kept pressing. The man was freed about 30 minutes after he was trapped. The article gives no year for this case. The government alert of December 1984 gives 21 July 1984, so cite it too.
- **OSHA, 1987:** the page is marked as an archive. It describes a robot that can be moved by hand on any axis without drive power.
- **Our 43 N and 193 N:** the arithmetic is right. No source stands behind the 193 N case.

### 6. Thread locker

- The 2023 issue says not to use a thread securing product such as Loctite on the rotor disk screws. It recommends coated screws.
- The 2022 issue has no such warning. I searched its full text.
- One search showed no newer issue. I did not open the copy on the maker's site.

### 7. Force limits

- Table A.2 gives 65 N for the face and 220 N for the thigh. Note 2 says the force values mark the start of minor injury.
- I compared all 12 regions with Table 22. Ten are lower. Hand (130 to 190 N against 140) and lower leg (150 against 130) are not.
- Table 22 holds third-quartile values, as the report says.

### 8. Fingers

- **Wrong credit:** Hohendorff quotes 245 N from Kent and others, 2008 ([DOI](https://doi.org/10.1080/15389580701697112)). It is a little fingertip, from 8 adult donors, between metal edges 3.1 mm thick.
- **Hohendorff's own lowest fracture was at 467 N.**
- **The warning below 100 N is Hohendorff's.** It is worded as a possibility.
- **A figure worth adding:** the same paper reports bone or joint deformation at about 78 N in one infant's finger. A home can have children.
- **The angles assume full wrong torque:** 92 N·m gives 245 N at 0.375 m, and 52 N·m gives it at 0.21 m. The report should say so.
- The conclusion does not change.

## What I could not check

- ISO's own page for 13482, and the full text of Layne 2023.
- Whether the July 2026 EU law changed the emergency stop clause.
- The copy of the mayr manual now on the maker's site (not opened).
