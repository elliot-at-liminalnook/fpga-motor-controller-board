# True angle at start: report

*2026-12-23. Corrected after three [second reviews](SECOND.md) and a citation audit. Reading and hand sums only. Nothing was run or measured. Joint figures are simulation inputs or estimates.*

## The answer

**Compare twice before the brake opens.** First compare the motor sensor with the joint sensor. Then compare the joint angle with the record saved at the last clean stop. If either fails, stay braked, support the arm and call a person. This refuses a plain 24° slip without new parts or motion.

**First, make the slip hard to happen.** Lock magnet to holder, holder to shaft, and sensor board to housing.

**Two silent holes remain:** a slip that an equal arm movement cancels, and a slip below about 108 mrad (43 mm at the hand).

*Slip*: the magnet turned on its shaft. *Play*: the gear's free movement. *Twist*: its bending under load. *Zero*: the joint angle matched to the motor at set-up. Code paths start at `independent/commercial/`.

## What it changes in our design

Each point had at least two of three review votes.

1. **Fit check, brake closed:** refuse above 65 mrad (3.7°). Set the zero **midway** between readings loaded both ways (finding 4).
2. **Memory check, brake closed:** refuse a change over 100 mrad (5.7°), a first value. Save only when the arm is still. Clear the "clean" mark before the brake opens (finding 3).
3. **Memory may only refuse,** never set the turn. A person confirms by a painted mark or a stop, not a key press alone (findings 5, 6).
4. **Lock the whole magnet chain** (finding 8).
5. **Measure the angle pulse rate at set-up;** refuse an unexpected one (finding 9).
6. **Stop touch is only a fallback** without a good record, nobody in reach. Not ready to program (finding 7).

**Fallen:** subtracting the expected twist, a second sensor hub or turn counter, and the old finding 9.

## Findings

**1. The usual start step accepts a slip of any whole number of motor turns.**
- Value: one motor turn is 360 / 15 = 24° at the joint, 168 mm at 0.4 m. It went unnoticed on 16 of 16 simulated machines. More turns: code reading only.
- Source: `joint/outside/boards.py:112`, `joint/host.py:38`. moteus `fw/motor_position.h:1501-1583` keeps the nearer turn when a second sensor is set as reference. It sets no limit on the mismatch, gives no warning, and marks the position as "output". [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), line 101.
- Type: code reading, our simulation. Confidence: high, short code.
- Affects: VIRTUALJOINT, STOPBOARD.

**2. Two large makers compare with a stored position at power-on.**
- Value: Yaskawa raises alarm 4107 and blocks playback. Siemens accepts a stored stop position only inside a window, machine data 36944. The delivered value is 0.01, in mm or degrees. That suits a machine tool and does not support our 5.7°.
- Source: [Yaskawa MH24, p. 70](https://www.manualslib.com/manual/2308564/Yaskawa-Mh24.html?page=70). Siemens 840D sl, 12/2017, [p. 91](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=91) and [366](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=366). Default and unit: [09/2011 edition, p. 8-391](https://cache.industry.siemens.com/dl/files/559/57024559/att_103854/v1/FBSIsl_0911_en.pdf).
- Type: maker's specification. Confidence: high for the method, none for our limit.
- Affects: STOPBOARD start list.

**3. A memory limit of 100 mrad separates healthy from slipped.**
- Healthy: play 30 + sensor 6.4 + brake 5.8 = 42 mrad. If gravity also reversed while off, add 2 × 21.4: **85 mrad**.
- Sensor, calibrated in place: 0.1° (1.75 mrad) + one step 1.53 + 40 K drift 3.14. Uncalibrated: add 9.
- Brake: mayr's 5° of rotor turn / 15. Its own play is left out: 1.2 mrad per degree.
- Slipped, midway zero: at least 419 − 65 − 43 − 5.8 = **305 mrad**.
- The arm can ring by up to 78 mrad after a fast stop. So save only when still.
- Source: `joint/outside/PARTS.md:26`; MA600 Rev. 1.0, p. 7; [mayr static test sheet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), p. 1, not specific to size 80; [review 2](SECOND-2.md).
- Type: estimate. Confidence: medium. Play and stiffness are guesses.
- Affects: STOPBOARD, BENCHDAY.

**4. The 65 mrad fit limit works only if the zero is set midway.**
- One-sided zero: twist 2 × 21.4 + play 30 + sensor 6.4 = **79 mrad**. A healthy joint can be refused when its load changes direction.
- Midway zero: 21.4 + half the play 15 + 6.4 = **43 mrad**. It fits.
- A slip of up to 65 + 43 = 108 mrad can stay silent.
- *Fallen:* subtracting twist. It needs the load, unknown for a leg on the ground.
- Source: same inputs; [SECOND](SECOND.md), change 3.
- Type: estimate, worst joint. Confidence: medium.
- Affects: COMMISSIONING steps 1 and 3.

**5. A cancelling pair passes both checks.**
- Value: sensor slip +24° and arm move −24° give zero change. The motor angle within one turn does not help. A mark or a stop sees it.
- Source: hand sum; [procedure](procedure.md), section 2.
- Type: estimate. Confidence: high for the logic, likelihood unknown.
- Affects: the restart rule after a hand release of the brake.

**6. A stored turn can itself be wrong, and a person can confirm it.**
- Value: after a power cut an arm reported movement. The user compared picture and arm, then accepted. One axis was 360° out, and the stored file held −1 turn. By eye 360° looks identical; our 24° does not, given a mark.
- Source: [forum thread 18694](https://forum.universal-robots.com/t/axis-3-absolute-position-offset-by-360deg-after-power-loss/18694).
- Type: user report. Confidence: low, one case.
- Affects: the restart rule.

**7. A stop touch can settle the turn, but is not ready to program.**
- Value: at a stop 60° below level, a wrong angle makes the expected torque 5.3 to 6.8 N·m wrong. The contact signal is only 5 N·m. Watching the *change* in torque has no tested threshold. An obstacle passes as the stop over an 80 mm zone.
- A failed touch does not prove that the arm is down.
- Spot has an error for [end stops that shifted](https://github.com/boston-dynamics/spot-sdk/blob/master/protos/bosdyn/api/spot/spot_check.proto).
- Source: [REVIEW](REVIEW.md), corrections 4 and 5.
- Type: estimate; maker's interface file. Confidence: medium.
- Affects: BENCHDAY, HOLDARM.

**8. A better chip on the same magnet does not help. A locked mount does.**
- Value: the worst sensor error read was ±1.2°, twenty times below the slip. Vishay screws its RAIK060 rotor on. Locking the whole chain: no reference, design decision.
- *Fallen:* a second hub, or an ADMT4000 turn counter (0 to 46 turns, also while powered down). They cover a rare double fault. Turned past its range while off, the counter can be wrong with no fault flag.
- Source: AS5047P p. 9, RAIK060 p. 9, ADMT4000 Rev. A p. 3 (range), p. 16 (powered down).
- Type: maker's specification. Confidence: high for the parts, low for our use.
- Affects: WHERE-CUSTOM.

**9. Set and measure the angle chip's pulse output. Do not trust the delivered state.**
- *Replaces the old finding 9,* which fell: one source is marked confidential.
- Value: on the MA600 the rate bit is delivered as 1, meaning 1 kHz. The pin setting is delivered as 000, which has no pulse pin. So it sends no angle pulses until programmed. Other versions: unverified.
- Our simulated board calls an angle dead after 3.5 ms.
- Source: [MA600 Rev. 1.0](https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf), p. 24, 25, 34, 36; `boards.py:109`.
- Type: maker's specification. Confidence: high for the sheet. No chip was measured.
- Affects: STOPBOARD lines 71 and 328, and the start test.

## Contradictions with our pages

| Page, line | Change |
|---|---|
| VIRTUALJOINT 118 | Lists a stop, mark or stored angle as untried. Compare first; touch only when that fails |
| VIRTUALJOINT 11, 118 | Not only *one* motor turn: any whole number |
| STOPBOARD 241 | Run both checks before setting the turn |
| COMMISSIONING 106 | Add: an output encoder does not show its own slip |

## Undecided, one vote each

- **Settle before coding:** save a record only after a stop without an angle fault, and only if the drive kept its turn count. Otherwise a slip caught while running is saved as truth.
- Others, in [SECOND](SECOND.md): hand release clears the mark; a printed angle scale; first order "stay here"; prove the angle before the force zero.

## What remains unknown

- How often magnets slip, and by how much. General searches found no figure.
- Real play, stiffness and overnight movement.
- Whether the board can finish saving in a power cut.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| | A. Both checks, virtual joint | B. Turn the magnet | C. Parked overnight |
|---|---|---|---|
| Question | All whole-turn slips refused, no healthy start? | Does the real check refuse? | How far do both sensors move? |
| Why | 16 of 16 pass today | Proves the chain | Sets the limit |
| Method | Slips over ±180°, cancelling pairs, old records, a slip while running, load reversal with both zeros. **Trap:** `cases/play.py` stands the arm where the slipped sensor reads the plan. Store the *healthy* reading | Power off, arm on its stop, plain test holder turned 24° and 12° | Load on brake, support just below, ten nights |
| By hand | Single slips refused, cancelling pairs pass. Healthy fit 79 or 43 mrad | 24° refused by memory, 12° by fit | Under 42 mrad |
| Changes our minds | A 24° slip passes with a good record | 24° passes | Over 70 mrad |
| Load, priority | Light, 1 | Hardware, 1 | Hardware, 2 |

Details: [practice](practice.md), [sensors](sensors.md), [procedure](procedure.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ, this page counts.

## Corrected after the citation audit

Every correction in the [audit](../audit/angle.md) was checked at its source.

**Applied**
- Finding 9: figures, page numbers and link from the confidential MA600A sheet removed in the whole folder. New text rests on the public MA600 sheet.
- Finding 2: the Siemens default (0.01, mm or degrees) added. "Set by the machine builder" removed; no page says it.
- Finding 1: moteus lines 1501-1583, and what the function does report.
- Finding 8: ADMT4000 p. 16 added for counting while powered down.
- Findings 3 and 4: sensor error 6.4 mrad (maximum) instead of 5.5 (typical).
- Sources: Siemens p. 92, RESETSTOP, missing links, and the unopened IncOder figure.

**Rejected in part**
- The audit's 84 and 78 mrad round the load reversal down to 42. We use 2 × 21.4 = 42.8, so 85 and 79.
- Its new sum with twist subtracted is not used, because that idea fell.

**Changed by the second reviews:** midway zero, save only when still, whole magnet chain, 305 instead of 190 mrad. Twist subtraction and extra sensors fell.

**Withdrawn earlier:** "slip plus arm move: refuses"; a stored angle "should have refused" the 360° forum case; "the arm is already down" after a failed touch; a proven 3° alarm with two hubs; the brake coil's field at start.
