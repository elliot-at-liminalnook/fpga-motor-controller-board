# Prior art 2: do the stop board's own rules attack healthy work?

**Answer: yes, as written. Do not run the job as planned. Change the rules on paper, then prove the repairs with nine tiny tests whose answers we already know.** Drive makers already avoid three of the four mistakes. The fourth is a slip in our own program, which only our code can show.

*2026-12-23, after challenge. Reading and hand sums only. Nothing was run, built or measured. Project numbers are simulation or estimates.*

**Three points changed most in the challenge:**

1. The clamp rule is worse than first written. In our layout it measures returned power, not the clamp.
2. The first repair for rule 3, "moved more than 4 counts", would fail too. A healthy arm swings further than that on its own gear.
3. The program has a *second* clamp check, with 0.1 V of room. It needs the same repair.

**Words.** *Clamp* (industry: brake chopper): a transistor and resistor that burn returned braking energy. *Stuck clamp*: that transistor has failed shorted. *Gate*: the transistor's control pin. *Count*: the smallest step an angle sensor can report. *Twist*: how far the gear winds up under load. *mrad*: a thousandth of a radian, 0.057°. *Play*: free movement before gear teeth touch. *Ringing*: an arm swinging on its springy gear after a stop.

## The question (copied from the queue, job 2)

> **Do the stop board's own rules attack healthy work?**
>
> - **Decides:** four rules that would be built into any board with a processor.
> - **Method:** feed the board program recorded healthy work: hard braking with a battery that refuses charge, a 3 ms angle error followed by a normal stop, one count of angle flicker, and the hardest lift. Then plant a stuck clamp.
> - **By hand:** the clamp rule trips at 41 A (limit 20 A). The angle error leads to a reset at 46 to 49 ms and a cut at 56 to 59 ms. Hard work twists the gear by 67 to 71 mrad (limit 65).
> - **Changes our mind:** no trip with today's rules. Or the new clamp rule, "only below 39 V", misses a stuck clamp.

## Known, partly known, or not known?

| Rule | Status | Answer | What is left to test |
|---|---|---|---|
| 1. Stuck clamp | **Known in principle** | Judge the clamp only while it should be off. Add a temperature switch on the resistor | That our new rule is coded correctly |
| 2. Pause becomes a reset | **Not known outside.** It is our own logic | The code already shows it | One regression test |
| 3. One count reads as motion | **Known** | One count in 5 ms is 0.31 rad/s; the limit is 0.15. Healthy ringing passes the limit too | Two tests |
| 4. Twist looks like a broken gear | **Formula known, our gear's numbers not** | Trips if the joint is softer than about 820 N·m/rad, with 35 mrad of play centred | A bench measurement, not a simulation |

## 1. The clamp rule

**Judge a clamp only when it should be off. That is how one drive maker does it.**

| Finding | Source | Type, confidence |
|---|---|---|
| Danfoss watches the brake transistor for a short, and does that test "when there is no braking" | [VLT HVAC Drive Programming Guide, parameter 2-15, printed p. 47](https://www.manualslib.com/manual/1596356/Danfoss-Vlt.html?page=48) | Maker's manual. High for this drive |
| With a shorted transistor the resistor can keep heating. The remedy is to remove power | [Danfoss FC 302, warning 27](https://www.manualslib.com/manual/3369205/Danfoss-D9h.html?page=147) | Maker's manual. High |
| ABB also reports a shorted chopper transistor as its own fault (7191). The page does not say how it is found | [ACS880 firmware manual, p. 368](https://www.manualslib.com/manual/2578872/Abb-Acs880.html?page=368) | Maker's manual. High that the check exists |
| **KEB uses no current rule for this.** A temperature switch on the resistor opens the main contactor. While the motor returns energy, that is not enough: the drive must be stopped as well | KEB braking resistor manual, table 12 and sections 6.3 and 6.4, pp. 20 to 22, local copy `docs/datasheets/library/keb_braking_resistors.pdf` | Maker's manual. High |
| Set a chopper above the highest supply voltage, tolerances included. Set too low, it may never switch off. For 48 V, SEW advises 54 V | [SEW, setting the threshold](https://download.sew-eurodrive.com/download/html/33351589/en-EN/60504848907.html) | Maker's manual. High |
| ODrive's clamp compares output with input: on at 2.35 V above, typical. It has a resistor temperature limit. Its page mentions no stuck-clamp detection | [Regen Clamp page](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html) | Maker's page. High for the numbers, and that the page is silent |

None of these pages gives a current limit or a time we could copy. The TI power switch cited in the first version is gone: it needs an external resistor for this check, and it drives a different kind of load.

### Hand sum: today's rule

- **What the program computes:** branch current, minus the current each drive reports (`stopboard.c`, the `extra` lines). It trips above 20 A for 20 ms.
- **Our layout:** clamp and capacitors sit on the drive side of the branch switch ([STOPBOARD](../../topics/STOPBOARD.md), "Fit an output diode").
- If the battery takes nothing, the branch current is about zero. Drives returning 1,437 W at 41 V report −35 A. So the excess is 0 − (−35) = **35 A, whether the clamp is on, off or chopping.**
- **The queue's 41 A** needs 6 A more flowing in through the branch switch, for example from a neighbouring branch. Both figures are over the limit.
- **The trip point:** 20 A × 40.3 V = **806 W** returned for 20 ms.
- **The first version was wrong here.** It said that a chopping clamp clears the timer below 1,624 W. That holds only if the capacitors sit on the battery side of the current sensor.
- **How often?** The trip needs at least 806 × 0.020 = 16 J. The bench arm (0.70 kg·m²) at 4.7 rad/s holds ½ × 0.70 × 4.7² = 7.7 J. It would need about 6.8 rad/s. So this is a fault for legs and shared branches, hardly for the first bench joint.
- *Type:* estimate and code reading. *Confidence:* high for the logic, medium for the layout, which exists only on paper.

### Hand sum: does "only below 39 V" miss a stuck clamp?

| Case | Branch voltage | Seen? |
|---|---|---|
| Full pack, 37.8 V, 0.02 Ω in the pack | 37.8 × 1 ÷ 1.02 = 37.1 V, 37.1 A | Yes, after 20 ms. Heat in the resistor: 37.1² × 0.02 = 27 J |
| Empty and sagging pack, 24.8 V | About 24.3 V, 24.3 A | Yes, but only 4 A above the limit. Report errors could hide it |
| Hard braking above 39² ÷ 1 = 1,521 W, battery takes nothing | Over 39 V | **Not until braking eases.** The clamp should be on then anyway |

**So the new rule does not lose a stuck clamp. It finds it later, when braking eases.**

**Use 38.5 V, not 39 V.**

- The lowest healthy switch-off is 39.4 V. The project's model gives the voltage reading an error of 0.3%, or 0.12 V. Three times that is 0.36 V.
- A healthy clamp can therefore read 39.04 V. A stuck one reads at most 37.1 + 0.36 = 37.4 V.
- 38.5 V lies between them, with 0.54 V and 1.1 V to spare. Another draft uses 38.8 V, which also fits.
- These figures are for nine cells. Eight cells need new ones. ODrive's "output above input" method would not, because it follows the battery.

**A second check has the same fault, and the first version missed it.** The program also trips if the clamp's gate is on below 40.8 − 1.5 = **39.3 V**. That leaves 0.1 V under the lowest healthy switch-off, less than the reading error. It acts on a **single** reading. Move it to 38.5 V as well, and ask for two readings in a row.

**One false trip stays.** A drive that goes silent stops reporting its current. Up to 41 A of real draw then counts as "extra", at any voltage. Sensing the resistor's own current avoids this: "gate off, current flowing" needs no drive reports. It is also closest to what Danfoss describes.

**After a stuck clamp is found, cutting the battery is not enough while the motors still return energy.** KEB says so. Our rule closes the brakes, resets the drives and cuts the branch, which covers it.

## 2. The harmless pause that becomes a reset

**No outside source can settle this one, and it needs no study. I traced the program again and it does what the first version said.**

1. A 0.12 rad error for 3 ms passes the 0.10 rad limit twice. The watcher asks for a pause and notes "off its path".
2. The brake closes. After 45 ms the board tells the drive to let go.
3. The drive answers "stopped, code 66". The watcher raises its request to "drive fault", but **keeps the first reason**.
4. The rule that excuses our own stop looks for the reason "drive fault". It finds "off its path", so it does not excuse it. More than 32 ms have passed, so the board resets the drive.

- **Order of events:** 45 ms wait, plus 1 to 4 ms: 46 to 49 ms.
- **Lines:** `decide.h`, the `ours` line; `stopboard.c`, functions `stop` and `watch`. Same finding as repair 2 in the [repair list](../code-studies/FIXLIST.md).
- **What industry adds:** a waiting time before a path error counts. Lenze offers 0 to 60,000 ms, so that acceleration does not cause a false error ([Lenze 8400, p. 37, C01244](https://www.manualslib.com/manual/1657455/Lenze-8400.html?page=37)). Its factory setting is 0 ms. Beckhoff also pairs a window with a time ([EL7062](https://infosys.beckhoff.com/content/1033/el7062/17026694795.html)); that window is off by default.
- **Do not copy a long wait.** Ours is 2 readings, about 2 ms. A longer wait gives a real runaway more room. The fault is what happens after the pause, not the pause.
- *Type:* code reading. *Confidence:* high.

## 3. One count of flicker, and a swinging arm

**A speed limit must be larger than one count divided by the time window. Ours is half of that. But a finer sensor alone would not save the rule.**

### Flicker

- **Formula:** smallest speed step = 2π ÷ (counts per turn × window).
- **Ours:** 6.283 ÷ 4,096 = 0.00153 rad. Over 5 ms that is **0.31 rad/s**. The limit is 0.15 rad/s. One flip trips it.
- **It never expires.** The check runs from 9 ms after the reset for as long as the branch is on. One flip a minute later still cuts the supply.
- **Will a parked joint flip?** Yes, sooner or later. The MA600's pulse output has 12 bits, so one count is 0.088°. Its noise is 0.002 to 0.015° RMS (MA600 datasheet Rev. 1.0, p. 7, local copy `docs/datasheets/library/angle_ma600_r1.pdf`). At the noisy end the ±3σ band is 0.09° wide, a full count. At the quiet end it is 0.012°, so about 1 position in 7. Temperature drift also moves the reading across steps.
- **A finer output is no cure at the noisy end.** 0.09° is 1.57 mrad. Over 5 ms that is again 0.31 rad/s.
- **Source for the principle:** Siemens says the encoder's coarse steps must be considered when setting a standstill window ([840D sl Safety Integrated, "Safe operating stop"](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=106)). The first version also cited an [IFAC 2008 paper](https://skoge.folk.ntnu.no/prost/proceedings/ifac2008/data/papers/2571.pdf). Its server did not answer twice, so I could not check that quote. The arithmetic does not need it.

### Ringing (new)

**A healthy arm also breaks this limit, with a perfect sensor.**

- An arm on a springy gear swings at ω = √(stiffness ÷ inertia). Its top speed is the swing size × ω.
- With 1,614 N·m/rad and 0.70 kg·m²: ω = 48 rad/s, one swing in 131 ms. The limit is passed by a swing of 0.15 ÷ 48 = **3.1 mrad**.
- With the soft kit shaft, 640 N·m/rad: ω = 30 rad/s. The limit is passed by 5.0 mrad.
- An arm caught at only 0.5 rad/s swings by about 0.5 ÷ 48 = 10 mrad. The reset comes about 45 ms after the brake, inside the first swing.
- *Type:* estimate without damping. *Confidence:* high that it can happen, low for how long it lasts. Damping of the real gear is unmeasured.

### Which repair?

| Repair | Result |
|---|---|
| Longer window, same limit | One count passes only above 0.00153 ÷ 0.15 = 10.2 ms. Does not help against ringing |
| Higher limit, same window | At least two counts: over 0.61 rad/s. A 13 mrad swing at 48 rad/s still passes it |
| "Moved more than 4 counts, 6 mrad" (first version) | **Withdrawn.** Stops flicker, but not a 10 mrad swing |
| **"Moved more than 50 mrad from its resting place"** | **Best fit.** The program already has this check, and even a version that cuts on it (`SB_LATE_CUT`) |

- **Industry agrees on the form.** Siemens watches a safe standstill with a *position* window (same page as above). SEW says two-encoder windows should exceed "the sum of encoder noise, slack and spring movements" ([SEW, encoder coupling](https://download.sew-eurodrive.com/download/html/31970060/en-EN/49395396235.html)). Neither gives a number for us.
- **What 50 mrad costs:** 20 mm at a hand 0.4 m out. The late-cut version was tried in our simulation. A comment in the code says neighbours moved up to 3.7 mm farther, and the supply peak was 0.8 V lower.
- **Its limit:** a joint that falls until its brake grips can move that far as well. So distance alone does not prove a failed reset. [Conflict 3](../CONFLICTS.md) proposes dropping the cut on motion altogether. That is simpler, and nothing here speaks against it.

## 4. The hardest lift

**Two angle sensors with a gear between them never agree under load. Makers say so and leave the limit to the machine builder.**

| Finding | Source | Type, confidence |
|---|---|---|
| Siemens names backlash and torsion as reasons why two encoders differ. It says to set the limit from the machine's own risk analysis | [840D sl Safety Integrated, MD36942](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=365) | Maker's manual. High |
| For slip between two encoders, Siemens takes the largest *observed* speed difference and multiplies by **1.5** | [Same manual, p. 97](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=97) | Maker's rule for speed. We borrow it for angle: medium |
| Printed planetary 7.2:1: 0.010 rad of play, 243 N·m/rad. Printed 14:1: 0.046 rad, 202 N·m/rad | [COMPAct, section V-B, table II](https://arxiv.org/html/2510.07197v2) | Measured, output locked, up to ±20 N·m. High for those two gears |
| Industrial planetary, two stages, size 60: under 12 arcmin of play, 2.3 to 2.8 N·m per arcmin, which is 7,900 to 9,600 N·m/rad | Neugart PLE sheet, technical data table, local copy `docs/datasheets/revc/ple.pdf` | Maker's specification. High, gear alone without shaft or coupling |

**Formula:** difference = torque ÷ stiffness + half the play + sensor error. "Half" is true only if the sensors were matched in the middle of the play. **Matched with the teeth resting on one side, count all of it.**

### Our joint and others at 34.4 N·m

This is the peak of the project's "hard work" job. Sensor error is left out here, as in the queue's figure.

| Gear | Twist | Half play | Sum, mrad | Against 65 mrad |
|---|---:|---:|---:|---|
| Kit gear with its own shaft, 640 to 700 N·m/rad | 49 to 54 | 17.5 | **67 to 71** | Trips |
| Same gear, steel shaft, 1,100 | 31 | 17.5 | **49** | Passes |
| Size 60 industrial gear alone, 7,900 | 4.4 | 1.7 | **6** | Passes easily |
| Printed 7.2:1, 243 (beyond its tested load) | 142 | 5 | **147** | Trips. At 17.3 N·m: 76, also trips |

### The turning point moves with two unmeasured things

| Assumption | Left for twist | Trips if softer than |
|---|---:|---:|
| Sensor 5.5 mrad, play 35 mrad centred | 42 mrad | **820 N·m/rad** |
| Same, but play only 10 mrad | 54.5 mrad | 630 |
| Sensor at the MA600's 0.6° limit before calibration, 10.5 mrad | 37 mrad | 930 |
| Sensor 5.5, all 35 mrad of play on one side | 24.5 mrad | **1,400** |

- **The last row matters.** The steel shaft (1,100) then trips as well: 31 + 35 + 5.5 = 72 mrad. The board program finds only which motor turn the drive began in. It does not centre the play.
- **34.4 N·m is not a ceiling.** It came from a light model arm. With 0.70 kg·m² it is reached at (34.4 − 17.3) ÷ 0.70 = 24 rad/s².
- **Our weakest inputs:** the 35 mrad of play is one forum post. The stiffness is a calculation. The [gear area](../gears/SECOND.md) found no published figure for this kit gear.

### The repair

- **Do not simply raise the limit.** 1.5 × 71 = 107 mrad is 43 mm at a hand 0.4 m out. A wide limit also hid a wrong gear ratio in one of our studies.
- **Subtract the expected twist first,** only up to 35 N·m, as the gear area voted. The older `studies/guard/guard.c` already does this. The board program does not.
- **Then apply Siemens's 1.5 to what is left.** Half the play 17.5, sensor 5.5, and a stiffness that is 20% wrong (0.2 × 54 = 11) make 34 mrad. Times 1.5 is 51. **Today's 65 mrad limit then has room.**
- **A simulation cannot answer this.** It would return the stiffness and play we typed in.

## What an experiment would still add

- **Rules 1 and 3:** only proof that the repaired code does what we think.
- **Rule 2:** proof of the repair, and that a real "drive does not obey" still causes a reset.
- **Rule 4 and the ringing:** stiffness, play and damping come only from the bench. Clamp the output, push slowly both ways, read both angles. That test belongs in the bench procedure, which is not yet approved for use.

## Recommendation: shrink

**Drop the recorded healthy work. Use made-up inputs with hand answers.** Run each test on the old code first, to show that it finds the fault.

| # | Input | Old rule | Repaired rule |
|---|---|---|---|
| a | Branch current 0, drives report −35 A, 41 V, for 25 ms | Trips at 20 ms | Quiet |
| b | Extra current 37 A at 37.1 V, clamp gate off | Trips at 20 ms | Trips at 20 ms |
| c | Extra current 24 A at 24.3 V, clamp gate off | Trips at 20 ms | Trips at 20 ms |
| d | One drive silent, drawing 41 A, 37 V | Trips | Quiet only if the resistor current is sensed. Otherwise write the limit down |
| e | 0.12 rad off for 3 ms, then "stopped, code 66" | Reset at 46 to 49 ms | Stays let go for 1 s |
| f | In reset, angle flips by one count | Cut about 9 ms after the reset, or at the flip if later | No cut |
| g | 34.4 N·m, 640 N·m/rad, 35 mrad of play, centred | Trips | Quiet. A further jump of 80 mrad still trips |
| h (new) | In reset, angle swings ±10 mrad at 7.6 Hz | Cut about 9 ms after the reset, or within one swing | No cut |
| i (new) | Clamp gate on, voltage reads 39.2 V once | Trips at once | Quiet. Gate on at 37.1 V still trips |

### Experiment card

- **Question:** do the repaired rules stay quiet on the healthy tests and still catch the planted faults?
- **Why it matters:** these rules would be in any stop board with a processor.
- **Method:** nine short inputs to the board program. No joint model and no recordings.
- **Expected by hand:** the table above.
- **Would change our minds:** the old code does *not* fail a, e, f, g, h or i. Then our reading of the code is wrong. Or the repaired code misses b or c.
- **Load:** light. **Priority:** high, but only when somebody is about to write the board program. No board is being drawn now.

## The decision it can change

- **It can change** the four rules, and whether the clamp needs its own current sensor and temperature switch. We advise both.
- **It cannot change** the choice between relay, small guard and watching board. That is job 7. These repairs must come before job 7, or the watching board is scored with known faults.
- **Rules 1 to 3 can be changed on paper today.** Rule 4 can subtract twist today, but its numbers wait for a measured gear.

## Rules for the guide

| # | Rule | Why | Fails when | Strength | Quick check |
|---:|---|---|---|---|---|
| 1 | Judge a braking clamp only while its gate is off, or while the supply is below its lowest switch-off voltage minus three reading errors. Add a temperature switch on the resistor that removes power | A working clamp and a stuck one draw the same current | Hard braking hides a stuck clamp until it eases. A temperature switch is slow | Medium: Danfoss for the first half, KEB for the second, our sum for the voltage | Compare the trip voltage with the lowest switch-off voltage minus the reading error |
| 2 | Judge "has it stopped?" by distance, not speed. The window must exceed sensor noise + play + spring swing. If you must use speed, stay above two counts ÷ window: 12 bits over 5 ms is 0.61 rad/s | One flip of a parked sensor, or a swinging arm, looks like motion | A slow creep stays inside the window. A falling joint leaves it although its drive is off | Strong for the count sum. Medium for the window: Siemens and SEW agree on the form | One division, then swing = speed at the stop ÷ √(stiffness ÷ inertia) |
| 3 | Between two sensors, subtract the expected twist, then set the limit at 1.5 × the largest healthy remainder | Twist and play are normal | The healthy test missed the hardest load, or the sensors were matched on one side of the play | Medium: Siemens rule for speed, borrowed for angle. The subtraction is our design | Torque ÷ stiffness + half play + sensor error |

## What this page does not cover

- **Search depth.** About 15 web searches by the first reader, three more in the challenge, and the pages linked here. "Not found" means not found that way.
- **Page-reading tool.** Web manuals were read through a tool that extracts text, not by eye. Check the original before copying a setting.
- **Not opened:** the safety standards themselves, the newest Danfoss guide, the IFAC paper (in the challenge), and a Rockwell page on encoder settings that refused access.
- **Nothing here is proof on hardware.** Other healthy work may upset other rules. This page looks only at the four in job 2, plus the second clamp check.

## Changed after challenge

| What | Before | Now | Why |
|---|---|---|---|
| Excess current in hard braking | 41 A, and only while the clamp conducts | 35 A for a branch alone, all the time. 41 A only with 6 A from elsewhere | Currents summed for our own layout |
| "Between 806 and 1,624 W it depends on averaging" | Stated as a catch | Withdrawn | Same sum. Chopping does not clear the timer |
| Who is affected | Not said | Legs and shared branches; hardly the first bench joint | 16 J needed, 7.7 J in the arm |
| Second clamp check at 39.3 V | Missed | Added, with a repair and test i | Code reading |
| Repair for flicker | 4 counts, 6 mrad | 50 mrad, already in the program, or no cut on motion | Healthy ringing exceeds 6 mrad |
| Ringing | Missed | Added, with test h | Swing of 3 to 5 mrad already trips today's limit |
| Turning point for twist | 820, or 630 with little play | Also 930 and 1,400 N·m/rad | Uncalibrated sensor; play matched on one side |
| Guide rule 3 | Limit = 1.5 × largest difference | Subtract twist first, then × 1.5 | The old rule gave 107 mrad, which the page itself rejected |
| Sources | TI switch, IFAC paper | TI removed, IFAC marked unchecked; KEB, ABB and SEW coupling page added | Opened, or could not be opened |

**Held up:** the main answer, the trace of rule 2, 0.31 rad/s, 67 to 71 mrad, 38.5 V, and the advice to shrink the job. I found no source that says the opposite. The nearest is KEB, which relies on temperature instead of current.
