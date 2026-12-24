# Whole-robot fall and stop: add a "stand still" request, keep the red button direct

**A walking robot needs a second control: "foot down, then stand".** The red stop button stays direct and within reach. It may fell a stepping robot. A hardware timer behind the request stays on paper until card A has run.

**Keep stopping one joint, not the robot, and keep a brake on every loaded joint.** In our stepping model a limp knee or hip roll was never survived.

**We cannot promise a push limit.** 10 N·s (100 N for 0.1 s) is a light knock.

Reading and hand sums, 2026-12-23. Project numbers are simulation or estimates. Nothing was built. The [second review](SECOND.md) decides where files differ. Details: [one joint](onejoint.md), [falling](falling.md), [pushes](pushes.md), [review](REVIEW.md), [sources](SOURCES.md).

**Limp:** no torque. **Locked:** cannot move. **Hold:** the drive's own time-out keeps the joint near its last angle. **Feed-forward torque:** torque asked for in advance to carry weight.

## What it changes in our design

| Change | After the second review |
|---|---|
| 1. A "stand still" request beside a direct button | Stands. The timer is only a card |
| 2. Silent balance program: brake after a short, agreed silence | Stands. "At once" fell |
| 3. Leg brakes: test knee and hip roll, then hip and ankle pitch | Stands as a test order. As a buying order it fell |
| 4. Simulate brake grip from 0.7 of the rating | Stands |
| 5. moteus "hold" is no stop for a carrying hip roll or hip pitch | Stands. "Any carrying leg" fell |
| 6. Reserve room for pads, thickness open | Stands. The 35 mm fell |
| Findings 5, 8 and 9 as changes | **Fallen:** nothing new to build |

## Findings

**1. Closing every brake felled most stepping robots.**
- *Value:* 45 of 76 fell. "Foot down, then stand" felled 2 of 76 with only the bad joint cut. All had one frozen joint. A healthy robot was not run.
- *Outside:* a real Unitree G1 stood after 12 of 12 lost safety links, in 0.5 to 1.3 s. Its own computer kept balancing. Its stop-button tests are not reported. 0 of 12 still allows 26% (95% limits).
- *Source:* [ROBOTSTOP](../../topics/ROBOTSTOP.md) lines 47 and 49; [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), VI-B and VII.
- *Type:* our simulation; measured. *Confidence:* medium: the button case is untested.
- *Price:* "stand still" trusts a program that may be misbehaving. So the direct button must stay.
- *Silent program:* the sign of life must come from the balance loop itself.
- *Affects:* `topics/STOPBOARD.md`, `topics/ROBOTSTOP.md`, `topics/RECOVER.md`.

**2. A limp knee or hip roll was never survived.**
- *Ours:* trials still up, of 48, "undo or finish" rule: knee 0, hip roll 0, hip pitch 4, ankle pitch 14, ankle roll 45, hip yaw 48. Six robots, no brake in that comparison.
- *Outside:* 20 s walks, program trained for faults. Knee 81% locked, 0% limp. Hip roll 80% and 0%. The other four average 82% and 79%.
- *Source:* `studies/stepping/results/dropconfirm.json`; [arXiv 2602.05596v2](https://arxiv.org/pdf/2602.05596v2), Table II.
- *Type:* our simulation; others' simulation, 100 kg robot. *Confidence:* medium: few robots, and their "locked" was software.
- *Affects:* `RECOMMENDATION.md` line 71 (keep it, arms included), `topics/ROBOTSTOP.md`.

**3. At 12:1 even a cold brake is short of the hip-roll peak.**
- *Value:* 4 N·m × 12 = 48 N·m cold, × 0.7 = 34 hot (100 to 120 °C). At 15:1: 60 and 42. The walk at 12:1 peaks at 51.3 N·m in the hip roll (24.4 RMS) and 73.0 in the knee.
- *Source:* mayr B.8981.EN p. 15, size 80; [STEPPING](../../topics/STEPPING.md) line 220.
- *Type:* maker's specification; estimate. *Confidence:* medium: gear friction helps, brake temperature is unknown.
- *Affects:* `studies/robotstop/__init__.py` line 55, which draws 1 to 1.75. One more reason for 15:1.

**4. moteus "hold" drops the carrying torque.**
- *Value:* the time-out passes feed-forward 0. The carrying hip roll stood 3 of 24, hip pitch 16 of 24, knee 24 of 24.
- *By hand:* the hip sags 24.4 / 400 = 0.061 rad = 3.5° at the walk's RMS load. One reviewer expects 40 N·m on one foot, so 5.7°.
- *Source:* `vendor/moteus/fw/bldc_servo_control.h`, `ISR_DoPositionTimeout`; [STEPPING](../../topics/STEPPING.md) line 285.
- *Type:* code reading; our simulation; estimate. *Confidence:* high for the code, low that sag is the cause.
- *Do:* keep time-out mode 10, the best of three. No new firmware for this before card B.
- *Affects:* `topics/STEPPING.md`, `topics/RECOVER.md`.

**5. Even a healthy robot's stop can fail. (Fallen as a change.)**
- *Value:* 96.4% success in simulation from random motion frames. Real G1, five movements: 3, 1, 1, 15 and 28 falls of 30.
- *Source:* [arXiv 2609.02358](https://arxiv.org/pdf/2609.02358), 5.2 and 5.3.
- *Type:* simulation; measured. *Confidence:* medium: falls were inferred from the program's own estimate.
- *Affects:* nothing to build.

**6. Our 10 N·s results fit hand sums, but the floor decides them.**
- *Value:* front or back, braked limit 8.1 N·s, balancing 11 to 14. On a rigid floor with our gears, braked is 10.0.
- *Outside:* real robots reached 59% and 74% of the simple sum. One of 43 kg stood 12 N·s, five times. So 6 to 12 N·s, unknown until tested.
- *Source:* [pushes](pushes.md) steps 1 to 4 and its findings 3 to 5.
- *Type:* estimate; measured. *Confidence:* medium for the sums, low for a real robot.
- *Affects:* `topics/ROBOTSTOP.md` line 199, wording only.

**7. Bare falls are hard. Pads work.**
- *Value:* a life-size stand-in saw 82 to 113 g bare, about 60 g with pads, 23 g with an airbag. A 42 kg robot survived over 30 padded falls. By hand, 23 g at 4 m/s needs 35 mm of squeeze. That is not pad thickness, and nobody requires 23 g.
- *Source:* [IEEE Spectrum](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls); [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857).
- *Type:* measured; estimate. *Confidence:* medium: the article does not say where the sensor sat. It names a sport mat for its opening example (well over 100 g), and no floor for the 82 to 113 g tests.
- *Affects:* the undrawn frame: knees, hips, elbows, shoulders.

**8. A closed brake may overload the gear in a fall. (Fallen as a change; card E stays.)**
- *Value:* about 130 N·m, up to 190. One reviewer gets about 200 for a fast limb, and 144 with the brake open. The gear's socket broke at 250 under steady load.
- *Source:* [falling](falling.md) finding 11; [SECOND-2](SECOND-2.md) point 8; [gear page](../gears/kit.md).
- *Type:* estimate. *Confidence:* low: the impact speed is a guess.
- *Affects:* `topics/PACKAGE.md`, no change now.

**9. One joint's false alarm should not stop the legs. (Already our rule.)**
- *Value:* no fall counts. Digit collapsed after an arm encoder fault. Another team found that footsteps push elbow torque past its own limit.
- *Source:* [IEEE Spectrum](https://spectrum.ieee.org/falling-robots); [arXiv 2611.15928](https://arxiv.org/abs/2611.15928), III.
- *Type:* user reports. *Confidence:* medium.
- *Affects:* `topics/FALSESTOP.md`: test whether footsteps trip an arm limit.

## Contradictions with our pages

| File, line | Problem |
|---|---|
| STOPBOARD 49, 74 | Should say that the direct button may fell a stepping robot |
| STOPBOARD 285, RECOVER 233 to 251 | Silent program: pause after 100 ms, or slow down and brake after 0.25 s. Write one rule |
| ROBOTSTOP, whole page | No rule for a button pressed on a healthy robot |
| ROBOTSTOP 130 | "How the joint stopped matters less" holds only if the brake grips |
| ROBOTSTOP 199 | 10.6 N·s is for an instant knock. A 0.1 s push gives 12.7 to 14.0 |
| STEPPING 285 | Carrying hip roll: 3 of 24 stood. ROBOTSTOP's rows: 13 of 14. Different stops: hold, brake |

## What remains unknown

- How a healthy stepping robot fares when the button is pressed.
- Torque inside a joint during a real fall.
- Any test of "one joint fails in mid step, foot down, stand". An emergency stop of HRP-2 with both feet down [was published in 2008](https://www.jstage.jst.go.jp/article/jrsj1983/26/4/26_4_341/_article/-char/en). We read only the abstract, which mentions no failed joint.
- Real floor and sole stiffness, and the real push limit.

The search budget ran out, so "not found" is weak evidence.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A. Does a timer help?** Decides the wiring | 80 healthy stepping robots; today's chain, timers of 1.5, 2 and 3 s. Add dead and wrong programs, robots already falling. Score hand travel | Today about 59% fall; two-step 1 to 5% | Over 10% at every timer | heavy, 1 |
| **B. Hold, hold plus torque, or brake?** Decides firmware | Carrying hip roll and pitch, landing included | Hold sags 3.5 to 5.7°, brake 0.9 to 1.4° | All survive equally | heavy, 1 |
| **C. Which joints need brakes?** | 12 leg joints limp, 20 robots each; grip 0, and 0.7 to 1.75 | Hip yaw and ankle roll stand without, the others mostly fall | The others often survive | heavy, 1 |
| **D. Floor: brake or balance?** | Bumps of 5 to 14 N·s, floor × 0.5 to 16 | Braked 5.5 to 10 N·s | Gap under 1 N·s on a firm floor | heavy, 2 |
| **E. Gear load in a drop?** | One unpowered joint, guided, brake open and closed, nobody near | 130 to 200 N·m, closed | Damage below 0.3 m with pads | hardware, 3 |

## Withdrawn after the first review

The table supports a brake on every loaded leg joint. Walking to a repair bench is a coin toss. Agility's powered stop came from the show collapse. 1.3 s as our timer. Speed decides whether a real stop works. Plan with 6 to 9 N·s. Ankle pitch is our worst joint. A 0.05 s estimator makes a fault wire needless.

## Corrected after the citation audit

All three corrections of the [audit](../audit/fall.md) were checked at the source and accepted.

- Finding 7: floor and sensor wording now matches the article.
- HRP-2, 2008: "healthy" removed. The abstract does not say it.
- [SOURCES](SOURCES.md), FT-WBC: Figure 3, not Table 3; four-legged; simulation or real not stated.
- Added: "95% limits", and the load behind the 3.5° sag.
- Matched to the second review: headline, design table, findings 1 to 5, 7 to 9, contradictions, cards.
- Confidential sources: no text from a known marked sheet is in this folder. Word search of the brake sheet and the two reseller manuals found no mark; the audit searched the papers behind this report. Other papers of the detail files, all public preprints, were not searched.
