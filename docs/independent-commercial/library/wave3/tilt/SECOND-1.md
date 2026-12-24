# Second look 1 of 3, area "tilt": do the sources say what the report says?

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Robot numbers are the project's simulation or estimates.*

## The answer

**Most values are in their sources. The main changes stand, but four of them need a correction first.**

- **Finding 2 has the wrong conditions.** Its sums fit neither the open board's settings nor the makers' own noise figures. "Same value three times" is also ambiguous, and one reading of it is about 2,500 times worse.
- **The pi3hat question is answered.** Its firmware does not read the chip's clock and sends the computer no time or counter.
- **Finding 8 uses a foot's landing speed for the trunk,** and calls a line of open firmware "fixed".
- **The data sheet used for the ICM-42688-P describes a pre-production part.** It must not decide a purchase.

## Verdicts

| Finding | Change it asks for | Verdict | My evidence |
|---|---|---|---|
| 1 | Check that tilt is alive, not only recent | **Uphold** | `robot-stop-logic.md` line 88 asks for age, finite numbers and limits. A repeated value passes all three. `walk.hpp` line 52 keeps adding the held gyro speed. The times are hand sums |
| 2 | Alarm on repeated values, gyro **and** accelerometer | **Uphold with correction** | The rule is right. The numbers need new conditions, see below |
| 2 | Also read the chip's clock | **Uphold with correction** | BMI088 pp. 16 and 27 confirm the counter, in the accelerometer part only. The pi3hat firmware does not pass it on |
| 3 | Separate "tilt lost" from "program dead" | **Uphold with correction** | Lines 88 and 89, and 34 of 39 in ROBOTSTOP line 64, are as quoted. They show that braking is bad. They do not show that the new action is good |
| 4 | "Both feet down" needs a real signal | **Uphold** | `plant.cpp` line 38 starts its timer when the plan's rate is zero. It reads no contact. moteus lines 529 to 549 and 620 set torque to zero when stopped or in fault |
| 4 | Load cells in each sole before trusting "both feet down" | **Uphold with correction** | The need is shown. This part is not: the report cites no source for life, stiffness or impact |
| 5 | Use hip, knee and ankle torque together | **Uphold with correction** | I derived the formula again and it holds, for one pose only |
| 6 | Keep a raw chip with our own filter | **Uphold** | BMI088 pp. 9 and 10 give the values used. 23 of 24 is at STEPPING line 109 |
| 7 | Shake-test it first | **Uphold with correction** | The paper's values are right. It tested closed modules, harder than we walk |
| 8 | Choose the range on purpose | **Uphold with correction** | ±6 g and ±8 g are in `imu.h`. The 0.7 m/s belongs to a foot |
| 9 | Weakens the case for a second sensor | **Uphold** | 77.12 against 70.15%, and 90.4 ± 1.1 against 96.1 ± 0.5%, are both there |

## Details

### Finding 2: right rule, wrong conditions

**What "three times" means.** The report's results follow only if three *repeats* are needed, so **four equal readings**. With three equal readings, its own noise figures give:

- BMI088: 0.0919 / 4.36² = 0.0048 per axis. Cubed, times 4.5 × 10⁸ readings: about 50 false alarms in 500 h, not 0.02.
- ICM-42688-P: 0.0919 / 0.87² = 0.12 per axis. Cubed, times 250 a second: one every 2 to 3 s, not 40 s.

The specification must say "four equal readings in a row".

**The noise is taken too high.** The sums multiply the bandwidth by 1.57, which suits a simple first-order filter. Both makers' own totals do not:

- BMI088 p. 10: 0.1 °/s at 47 Hz. By hand 0.014 × √47 = 0.096.
- ICM p. 11: 0.028 °/s at 100 Hz. By hand 0.0028 × √100 = 0.028.

Without the 1.57, four equal readings at 230 Hz and ±2,000 °/s give about **0.2** false alarms in 500 h for the BMI088, and **one every 5 s** for the ICM. That is roughly ten times worse than reported.

**The open board uses other settings.** By default the pi3hat runs at 400 readings a second and ±1,000 °/s. At that rate its BMI088 driver writes 0x03 to the bandwidth register. The data sheet, p. 39, gives that as **47 Hz**, not 230 Hz.

- Noise is then 0.1 / 0.0305 = 3.3 digits. Four equal readings give about 0.3 false alarms in 500 h if readings are independent.
- At 47 Hz they are not independent. By hand, with a simple filter, that makes it about 1 in 500 h.

**What survives:** asking for gyro and accelerometer together. For the ICM at ±16 g I get about 0.02 false alarms in 500 h, even with the lower noise. So the change stands. The gyro-only count must be worked out for the chosen chip, range and filter.

**Side effect:** BALANCE line 187 and `stepping/__init__.py` line 29 model 230 Hz. That is a valid chip setting, but not this board's default.

**The clock.** In the pi3hat firmware:

- `bmi088.cc` reads only the acceleration and turning-speed registers. It never reads the sensor time.
- The records sent to the computer hold no time stamp and no sample counter. `update_time_10us` is how long the calculation took.
- An error counter exists, but it counts filter errors, not samples.

So using the clock means changing the firmware or reading the chip directly. The report's "unverified" can be closed for today's main branch.

Sources: [imu.h](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/imu.h), [imu.cc](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/imu.cc), [bmi088.cc](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/bmi088.cc), read 2026-12-23 through a page reader. Type: code reading. Confidence: high on the settings, medium on the false-alarm sums.

### The ICM-42688-P sheet is a pre-production one

- The local copy is revision 1.2 of 19 April 2020. Its first page says it covers a pre-production product.
- Search results list revision 1.8 of July 2023 as TDK's current one. TDK's page answered with an error, so **I could not check whether any value changed.**
- The report says a newer revision exists. It does not say that this one is pre-production.
- *Change:* mark every ICM number "pre-production sheet" until revision 1.8 has been read.

### Finding 3: the split is supported, the new action is not

- 34 of 39 is the row for a foot in the air, with one joint already stopped. The report says so.
- Requirement 15 already quotes the same result as 87%. It is one piece of evidence, not two.
- "Foot down, stand, call a person" after losing tilt has never been simulated, with or without a second sensor. The 2 of 39 beside it had healthy tilt.
- *Correction:* build the split and log the two causes separately now. Choose the action after card 2.

### Finding 4: the clock is confirmed, the cure is only a candidate

- The lock timer in `plant.cpp` runs when `ctl.rate` is zero. The comment there says "both feet down", but no contact is read.
- moteus: the torque field is zero in stopped, fault, calibrating and enabling. In the time-out mode it is zero only if `timeout_mode` is 0. The project plans mode 10, so a timed-out drive **would** still report torque.
- Vendor copy: commit `dfd74db6`. The line numbers match.
- The detailed page's load cell gives no stiffness and no life. So the first step is card D in [feet.md](feet.md), one sole on a scale, not a purchase for both feet.

### Finding 5: the formula is right for one pose

- Take the floor force F upward and S sideways, at distance p ahead of the ankle. The hip is 0.66 m above the ankle, the knee halfway up and 0.117 m ahead.
- Half the ankle's torque plus half the hip's, minus the knee's, leaves 0.117 × F. Both p and S cancel.
- The friction sum repeats: (1.05 + 1.05 + 4.2) / 0.117 = 54 N. Near the heel I get 88 to 89 N at the edge the controller allows.
- **The halves and the 0.117 m hold only with the hip straight above the ankle.** In a step it is not. The program must work out the three weights from the joint angles in every cycle.
- The knee's lever shrinks as the leg straightens, so the error grows.

### Finding 6: supported

- The sheet gives heat drift as *under* 0.2 mg per K. So 0.23° for 20 K is a ceiling for a typical part.
- The gyro's drift over 20 K, 0.3 °/s, adds up to 0.30° through a 1 s filter if nobody corrects it. The report's own [sensors.md](sensors.md) says this. The summary leaves it out.
- "Three of five use chips with built-in filters" is loosely worded. Open Duck's chip, a BNO055, also has one and runs in fusion mode, but the program reads only its turning speed and acceleration. *Corrected after the citation audit:* four of five carry such a chip, and only ToddlerBot's code shows the ready-made tilt in use. The papers for Berkeley Humanoid Lite and AGILOped do not say.

### Finding 7: true for those modules

- Confirmed: roll limit of 1° passed after about 80 s at 4 g, 40 s at 8 g and 20 s at 16 g. The 3DM-GX5-15 stayed inside 0.25° at 4 and 8 g.
- One unit of each model, three runs per level. Runs that reached the range limit were replaced.
- The gentlest level landed at 1.9 m/s on average. Our fastest simulated **foot** landing is about 0.7 m/s.
- The paper gives no cause for the roll drift. It tested no raw chip with an open filter.
- The 0.03% on p. 2 of the 3DM-CX5 sheet has no stated base. The report says "if", which is right.
- *Correction:* keep the test. Set its level from the trunk's simulated shock, and use 4 g as a harder second level.

Source: [Frontiers 2023, 1211531](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2023.1211531/full), read through a page reader.

### Finding 8: two words change the meaning

- **"Fixes ±6 or ±8 g"** is a constant in open firmware. The BMI088 itself offers ±3 to ±24 g (p. 9). A rebuilt firmware can change it, so the board is not ruled out.
- **"A 0.7 m/s knock"** is the fastest landing of a *foot* (STEPPING line 228). The trunk, where the sensor sits, sees less. The report's detailed page says so. The summary does not.
- The sums are right: 0.7 / (9.81 × 5) = 14 ms, and × π / 2 = 22 ms.
- *Correction:* add the range to the model and log the trunk's peak first. There is no evidence yet that slow walking clips.

### Finding 9: supported, with its limits

- The exoskeleton result is one run of about 12 s, labelled by hand from video. Mass 150 kg.
- The humanoid result is simulation over five training runs. The size of the pushes is not given. That program was trained without the sensor, and ours was not.

## What I could not check

- ICM-42688-P revision 1.8 (server error).
- Which chip today's pi3hat boards carry. The change that added the ICM names board r4.4b, in April 2021.
- The pi3hat and Frontiers sources word by word: a page reader answered questions about them.
- Any claim about what the robot does with a tilt fault. No such run exists.
