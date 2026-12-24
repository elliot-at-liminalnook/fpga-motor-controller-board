# A supply switch for each joint: not now

*2026-12-23, corrected the same day. Reading and hand sums; nothing built or measured. Project numbers are our simulation or estimates.*

**Do not fit 24 switches because of our fall counts.** The good "switch per joint" result needs no switch. It comes from braking and resetting the bad joint and leaving its neighbours powered.

**Keep the supply cut, but make it late.** One known triple fault still needs it.

**A drive that shorts the battery is no reason either.** Our planned branch switch trips at once, so joints on that branch lose power anyway.

Details: [silicon](silicon.md), [regen](regen.md), [mechanical](mechanical.md), [failures](failures.md), [REVIEW](REVIEW.md), [SOURCES](SOURCES.md). This page overrides them. The votes are in [SECOND](SECOND.md).

**Words.** *Branch*: one supply cable and switch feeding a few drives. *Latch*: stay off after a trip until reset. *Slew*: how fast a voltage changes. *Clamp*: a resistor and switch that burn returned braking energy. *Body diode*: a transistor's built-in backward path. *Precharge*: filling the drives' capacitors slowly.

## What it changes in our design

1. Joint stop: brake, reset, leave the branch on while the robot steadies, then cut after **every** reset (1, 2).
2. In stop rule 4, delete "still moving after 9 ms". Current alone may not order the cut either (2).
3. End precharge when the measured gap is small enough. Add a time limit. Size the resistor for the number of drives (7).
4. Add the latch resistor (5). Use 82 A, not 77 A, for a heavy pair; fuse and trip stay (6).
5. Any *later* joint switch must conduct backwards (3).

## Findings

**1. In our simulation, cutting a joint's own supply does nothing.**
- Value: a frozen drive is off at 3.5 ms, a limp one at 12 ms. The cut comes at 13 or 21 ms and acts only on *other* joints.
- Limit: reset always works there, so the runs say nothing about a failed one.
- Source: `studies/robotstop/plant.cpp` 18–32. Code reading. Confidence: high, read by several reviewers.
- File: ROBOTSTOP 111, 128; RECOMMENDATION 72.

**2. The cut should come late, and no single reading should order it.**
- The fault that needs it: a weak wrong voltage, a drive that ignores "off", and a broken reset lead. The motor pushes its closed brake until the branch opens (WHOLELEG 71).
- WHOLELEG 223–225 cuts one second after any reset. With a frozen knee drive 0 of 12 legs fell, against 2 of 12 today. That can be chance: one leg, half the body.
- Holding 17.3 N·m takes about 0.21 A from 37.8 V, plus the board's own use. Our switch chip may be off by ±200 µV, or ±0.8 A at the heavy branch's 0.25 mΩ. A drive that brakes wrongly sends current *out*.
- Reset readback and health pulses are already in `stopspec/walk.py`. Both have blind spots: a broken lead also reads low, and a frozen drive has already stopped pulsing.
- Source: [TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf) p. 9; STOPBOARD 228; 13.9 A from `studies/legratio/points.csv` (M8325s, 15:1, load only); 0.0271 Ω from `joint/outside/data.py` 21. 1.5 × 13.9² × 0.0271 Ω = 7.9 W. Maker's specification, our simulation, estimate. Confidence: high for the offset, medium for 0.21 A, low for the leg counts.
- File: STOPBOARD 177. A loaded joint always moves until its brake grips, so its 9 ms test always fires.

**3. One transistor direction keeps the way to the clamp open.**
- Value: a heavy joint braking from 12 rad/s returns up to 704 W. A 1.2 mF capacitor passes the drive's 54 V limit in 1.3 ms. Through the body diode the branch clamp should hold about 43 V.
- After a reset, almost nothing returns below 26 rad/s.
- Source: [TI SLPS414B](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf) p. 3; [regen](regen.md) 1–3. Maker's specification, estimate. Confidence: high for the path, medium for voltages.
- File: none; STOPBOARD 232 already covers today's switch.

**4. A shorted drive takes its branch down, with or without a voltage collapse.**
- Value: 37.8 V / 34 mΩ is about 1,100 A. The planned branch switch trips at 140 to 180 A.
- The shared point would stay near 37.8 × 14 / 34 = 15.6 V with our guessed wiring. That matters only if a fuse stands alone.
- No run of ours covers a drive that shorts the battery. The nearest is a knee drive frozen at full voltage, with a dead watchdog and a broken reset lead (WHOLELEG 217, first round). It opened the branch trip in under 1 ms, and 4 of 12 legs fell. A fuse per drive is too slow to protect a transistor (SHORT 122).
- Source: `joint/outside/data.py` 17; STOPBOARD 228. Estimate, our simulation. Confidence: high that the switch trips, low for 15.6 V.
- File: SHORT 121–122; WHOLELEG 217.

**5. The present driver chip needs a latch, and no chip is proven.**

| Chip | For | Against |
|---|---|---|
| TPS48111 (ours) | Opens in 1.6 µs. About 100 kΩ across its timer capacitor makes it latch | Allows 60 V/µs; we simulate 196 or more |
| TPS4800 | Prints no slew limit | 4 µs only with the timer pin *open*. TI's latch puts a capacitor there: about 14 to 15 µs per nF (equation 8) |
| TPS1685, TPS1689 | 0.2 µs typical | 20 A each, so three per joint. Output may not rise 0.3 V above input. Slew limits of 100 to 500 V/µs |

- By hand, 1 nF (our choice) means about 18 to 19 µs. That gives about 1,150 to 1,200 A at 0.5 µH, for a stiff supply of 12.5 mΩ in all and a trip near 98 A. Two transistors allow 800 A, for pulses up to 100 µs (SLPS414B p. 1).
- Source: SLUSEE5E pp. 7, 10, 23–25; [SLUSEZ1B](https://www.ti.com/lit/ds/symlink/tps4800-q1.pdf) pp. 5, 7, 17–19; [SLVSHA1D](https://www.ti.com/lit/ds/symlink/tps1685.pdf) pp. 6–7, 11; [SLVSHO1B](https://www.ti.com/lit/ds/symlink/tps1689.pdf) pp. 6–7, 12. Maker's specification, estimate. Confidence: high for ratings, medium for currents. No printed limit is not proof.
- File: STOPBOARD 322 (no latch named; ARCHITECTURE 140 asks for one); SHORT 119, 129; ARCHITECTURE 90.

**6. A heavy joint draws at most about 41 to 43 A.**
- Value: (4.489 × 15 × 12 + 150.5) W / 0.95 / 24.8 V = 40.7 A at 15:1. At the 60 A motor limit: 43 A. A pair: 82 A, so the lowest trip has 140 / 82 = 1.7 times room.
- Source: `studies/short/branch.py`; `studies/legratio/points.csv`. Estimate. Confidence: medium.
- File: SHORT 113, STOPBOARD 228.

**7. Our precharge time fits two heavy drives, not six.**
- Value: 110 ms through 15 Ω fills 2.4 mF to 95%, but 7.2 mF only to 64%. Closing then could draw about 320 A and trip the switch.
- A shorted branch heats the resistor with 37.8² / 15 = 95 W, hence the time limit.
- Source: [failures](failures.md) 6. Estimate. Confidence: high for the charge, medium for the peak.
- File: STOPBOARD 302; RECOMMENDATION 73.

**8. Two bought switches exist. Joints have no job for them.**
- mjbots mjpower-ss: 10–54 V, 45 A, trips at 100 A, at most 4 mF, open design.
- MAB power stage: 10–54 V, 50 A, up to 10 mF once fully on, about 60 ms after enabling. Bus command, so it trusts a program.
- Neither states its opening time or returned current.
- Source: [mjbots](https://blog.mjbots.com/2024/09/19/mjpower-ss/), [README](https://github.com/mjbots/power_dist), [MAB](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/power_stage.html). Vendor claims. Confidence: medium.

**9. Relays per joint lose.**
- Value: 24 Omron G9EN-1: 3.4 kg, about 120 W. Vibration over 44.1 m/s² may upset them.
- Source: [Omron](https://www.farnell.com/datasheets/2341341.pdf) pp. 1–2. Maker's specification, estimate. Confidence: high.

**10. We found no robot with a tested switch per joint.**
- Closest: a student biped with a 3 A fuse for each connection; not all new parts were mounted ([report](https://digital.wpi.edu/downloads/rf55zb339?locale=en), pp. 11–12, 28).
- About nine web searches. Confidence: medium.

## Other contradictions with our pages

| File, line | It says | We find |
|---|---|---|
| ROBOTSTOP 201 | A cut leg's drives live about 0.2 s | Its own formula at 60 W gives 0.08 s |
| STOPBOARD 169 | Shorted transistor: push ends by supply cut | The drag stays: 24 N·m before, 26 after, for another motor at 8:1 and 12 rad/s (FAULTTREE 78) |
| PACKAGE 48–49 | 647 W; below 1.23 or 0.63 Ω | That is 14:1. At 15:1: 704 W, 1.13 and 0.58 Ω. Our 1.0 and 0.5 Ω still pass |

## What remains unknown

- How often a drive shorts the battery, or a switch trips falsely.
- What a wrong cut does to a loaded arm. More under "Undecided" in [SECOND](SECOND.md).

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question and method | By hand | Would change our minds | Load, priority |
|---|---|---|---|
| **A.** Cut after 1 s, or once still and held? Whole robot, broken reset, two joints a branch | Fewer falls than today | As many falls | heavy, 1 |
| **B.** Can a good cut drop the main contactor? Add the sensor offset to `boards.py` 138 | 0.8 A error against a 0.5 A limit | No false drops | light, 1 |
| **C.** Watcher limit 85 or 95 A? Recount false stops | A pair can reach 86 A | None at 85 A | light, 1 |
| **D.** What does a waking drive draw? Bench, no motor, owner's approval | About 0.4 V missing per watt at 15 Ω | Close to nothing | hardware, 2 |

## What changed

**Fallen after the second reviews:**
- "Run card A first", the supply fall during a short. Settled by hand (4).
- "4 of 12 legs fell" as evidence for a shorted drive.
- Reset readback plus health pulses as the better cut rule.
- "Leave the branch on" without a later cut.
- Bench-testing bought switches for joints.

**Withdrawn after the first review:**
- TPS4800 as first choice (silicon).
- "No slew limit problem" for eFuses (silicon 6).
- Charge sum as proof of collapse (failures 5).
- Current alone as the cut rule (failures, change 2).
- "17 to 1" and "three to one" for false cuts (failures 11).

## Corrected after the citation audit

*Audit: [switch](../audit/switch.md). Each repair was checked at the source first.*

- **Findings 1 to 4:** WHOLELEG was rewritten today. Its lines are now 71, 217 and 223–225, and the late cut is included. "4 of 12" is a frozen drive with two more faults, not a battery short.
- **Finding 2:** ±0.8 A at 0.25 mΩ replaces ±0.4 A at 0.5 mΩ. The inputs of 0.21 A now have sources.
- **Finding 5:** TI's latch equation (8) replaces its retry equation (6). The 0.2 µs is typical, on pp. 11 and 12.
- **Finding 6:** uses the 15:1 motor current, 56.7 A. The rounded result is unchanged.
- **Findings 8 and 10:** conditions added for the MAB switch and the student biped.
- **Table:** the drag figures now name their motor and gear.
- **SOURCES:** pages corrected; two project pages that the report never cites removed; RB-Y1 link added.
- **Confidential source:** one maker's sheet marked confidential is removed from the folder. No public replacement was sought, because nothing depended on it.
- **Audit row 76 not followed:** the audit could not open the Vishay SMBJ-D sheet. It is stored now, and p. 2 confirms our SMBJ51D values.
- **Not corrected line by line:** the detailed files and the first review keep their dated reasoning. Notes at their tops say what no longer holds.
