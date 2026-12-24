# Code review: the fault list and the backup-layer study

Files read completely: `faults.py` and `backups.py` in `independent/commercial/joint/cases/`.
Callers read as far as needed: `play.py`, `scoring.py`, `level1.py`, `more.cpp`, `core.py`, `boards.py`.
Nothing was run. Every number below is from our own simulation's stored results, or worked out by hand. Nothing here was measured on hardware.

## Verdict

**One planted fault does nothing, and published rows rest on it.** "Output stage ignores off" is planted with value 0, and the model reads 0 as "not broken". The stored results show it.

**The backup study plants the same fault correctly.** Its times are usable. The page built on it leaves out that the working reset lead made the arm fall further, and it gives too small a current for a motor nobody can switch off.

**The rest of the list is sound in units, signs and gear side,** as far as I checked. Three cases test less than their name says.

Words used here:
- *Stage*: the transistors that drive the motor.
- *Duty*: the share of time each transistor is on. It sets the voltage.
- *Reset lead*: a wire from the stop board that holds the drive's processor in reset.
- *Permission*: our rule that the drive lets go when no fresh order arrives for 20 ms.
- *q current*: the part of the motor current that makes torque. The *d current* makes only heat.

## Suspected bugs

### 1. "Output stage ignores off" is never planted

- **Where:** `faults.py:46` and `:92`, `:97`, `:100`. It is read at `level1.py:50` and `more.cpp:13`.
- **What it does:** `F('drive', 'stage_ignores_off')` leaves `value` at 0. `more.cpp:13` runs `keep_on = v != 0`, so the stage stays healthy. Only the side effect remains: the drive's 200 us guard is switched off (`level1.py:51`).
- **What it should do:** plant value 1, as `backups.py:12` does. Better: let "on" switch it, so that a forgotten value cannot disarm it.
- **Proof in stored results:** `level1-confirmation.json`, machine 0, has `values: [-0.6567, 0.0]`, and the motor is off after 0.152 ms. The reset came at 3.402 ms. A stage that ignores "off" could not stop 3.25 ms before the reset.
- **Stronger proof:** in `layers-moving-selection.json`, with **both boards taken away**, all 8 machines still switch off within 0.15 to 0.38 ms. Nothing was left that could have switched off a deaf stage.
- **By hand, what the real fault would do** (machine 0, nominal winding):
  - Voltage: 0.6567 x 0.95 x 37.8 V / 1.732 = 13.6 V.
  - Resistance: 0.0264 + 0.0031 = 0.0295 ohm. Final current at standstill: 13.6 / 0.0295 = 460 A. Dead time, speed and magnetic saturation are left out, so this is an upper value.
  - Time constant: 9.9 uH / 0.0295 ohm = 0.34 ms. At 0.152 ms the current is at most 36 % of the final value. At 3.4 ms it has had ten time constants.
  - So the push lasts about 22 times longer (3.4 / 0.152), unless the branch switch trips first at 140 to 180 A.
- **Published results that move:**

| Where | Now | After the fix |
|---|---|---|
| `VIRTUALJOINT.md`, "output stage ignores off" | 16 of 16 stopped, 0 noticed | Outcome may stay "stopped", see bug 2. Motor-off time grows from 95 ms, perhaps to "never" |
| Level 1 table, "strong wrong voltage, output stage ignores off" | 16 of 16, middle 9.2 mm | Longer push, more current. Direction: worse |
| Layer table | 2 of its 22 faults are empty: 14 of 154 and 6 of 66 runs | Reset lead and supply cut may no longer show 0. The plain relay should look worse |
| `BOARDFIRMWARE.md`, "output stage ignores off" | 7 of 7, nobody noticed | Not a test of this fault either |

- **Confidence:** high. Code and stored rows agree.
- **Already known in two places:** `studies/wholeleg/study.py:23` works around it, and `library/stopboards/REPORT.md` reports it. The list itself and the pages above still carry it.

### 2. A stop counts as "stopped" while the motor is still powered

- **Where:** `scoring.py:35`, used by both files. `held` accepts "transistors off **or** brake gripping".
- **What it hides:** a motor that nobody could switch off, pushing against a closed brake. In `backups.json`, "supply cut" taken away, the row says `held: true`, `push_ended_ms: null` and 27 A still flowing.
- **What it should do:** report a separate outcome, "held by the brake, motor still on".
- **Why it matters with bug 1:** I followed the board's rules for a truly deaf stage in a planned stop.
  1. The brake closes, and 45 ms later the stop wire opens.
  2. The drive's program obeys, so the health wire goes quiet and the drive reports "stopped".
  3. `walk.py:98` then sees nothing wrong, because the board itself opened the stop wire. `walk.py:119` needs live health pulses, and there are none.
  4. So no reset and no supply cut follow. The motor stays on, unnoticed, and the row would still say "stopped".
- **By hand:** holding the level arm takes 17.28 / 15 / 0.0817 = 14.1 A. If that current stays on, winding and transistors turn 1.5 x 0.0295 x 14.1^2 = 8.8 W into heat, for as long as the branch is live.
- **Result that moves:** "stopped" counts stay. A new count of "motor still on" appears.
- **Confidence:** high for the scoring rule. Medium for the board's silence: read, not run.

### 3. "About 27 A" counts only part of the current

- **Where:** `backups.py:24`. `late_a` is the root mean square of `j0.iq_a` alone.
- **What happens in the model:** after its error the program says "off", and `apply()` returns early for a deaf stage (`level1.py:17`). The duties then stay at their last values. The voltage no longer turns with the rotor, so the rotor swings towards it. The q current shrinks and the d current grows.
- **By hand:** 0.15 x 0.95 x 37.8 / 1.732 = 3.11 V. Over 0.0295 ohm that is 105 A. Dead time (875 ns at 20 kHz) takes at most about 0.84 V, which leaves 2.27 V and **77 A**.
- **Heat:** 1.5 x 0.0295 x 27^2 = 32 W as published. With 77 A it is 262 W. The drive's limit is 60 A and the motor's 40 A in still air.
- **What it should do:** use the length of the whole current vector, sqrt(id^2 + iq^2), or the winding loss.
- **Result that moves:** "pushes against the closed brake for ever, with about 27 A" in `VIRTUALJOINT.md`. The current goes up, about three times. The case for the supply cut gets stronger.
- **Confidence:** high that only q current is counted. Medium for the size.

### 4. The page hides that the working reset lead lengthened the fall

- **Where:** `backups.py:28-30` prints the distances. The table in `VIRTUALJOINT.md` drops that column and warns only about the drive's watchdog.
- **Stored numbers** (`backups.json`):

| Layer | Hand moved with it | Without it |
|---|---:|---:|
| Reset lead | 86.7 mm | 28.6 mm |
| Drive's own watchdog | 127.5 mm | 59.4 mm |
| Stop wire | 63.2 mm | 63.2 mm |
| Supply cut | 28.6 mm | 28.5 mm |

- **Why:** the wrong voltage is planted only as +0.15, which lifts, while the arm is lowering (`backups.py:14-15`). The broken drive catches the arm, and the reset lets it fall until the brake grips.
- **By hand:** at the strike the arm lowers at 1.875 x 1 rad / 0.4 s = 4.69 rad/s. In the 28 ms until the brake grips, that speed alone gives 0.131 rad x 400 mm = 53 mm. Gravity and the brake's own stopping distance come on top.
- **What it should do:** plant both signs, and show distance beside "motor lets go". The other sign is not run, and its result is not obvious. By hand, -3.11 V drives the arm down below about 3.8 rad/s and slows it above that.
- **Result that moves:** the reading of the reset lead's row. The times stay.
- **Confidence:** high for the omission. The effect of the other sign is unknown.

### 5. "Winding hot" heats the winding twice

- **Where:** `faults.py:84`, done at `more.cpp:10` with `bench/plant.hpp:78`.
- **What it does:** `data.py:27` already sets the resistance for the machine's temperature. The motor model then treats that value as a 25 C value and heats it again.
- **By hand, machine at 110 C, fault to 150 C:**
  - Start: 0.024 x (1 + 0.00393 x 85) = 0.0320 ohm.
  - Model after the fault: 0.0320 x (1 + 0.00393 x 125) = **0.0477 ohm**.
  - Right: 0.024 x (1 + 0.00393 x 125) = **0.0358 ohm**. The model is 33 % too high.
  - For a 50 C machine it is 0.0393 against 0.0358 ohm, 10 % too high.
- **What it should do:** hand the model the 25 C resistance and the starting temperature, or scale by the ratio of the two temperatures.
- **Result that moves:** none expected. The fault was too harsh and still gave "no effect" on 16 of 16.
- **Confidence:** high.

### 6. Every machine loses the same orders

- **Where:** `faults.py:69`, done at `play.py:94` with the fixed seed 79.
- **What it does:** the random series starts at the fault and is the same on every machine. Only the loss share differs. So 16 machines are 16 thresholds on one random series, not 16 trials.
- **What it should do:** seed with the machine's own number, as the sensor noise at `play.py:76` does.
- **By hand:** the drive lets go after 20 ms, which takes about 10 lost orders in a row at 500 a second. For the 16 loss shares drawn, about 216 x (1 - p) x p^10 each, the sum is 0.14 expected stops. So 0 of 16 is the likely answer with good seeds too.
- **Result that moves:** the count probably not. The "at most 17 % of machines" limit does not hold for this row.
- **Confidence:** high for the code, high that the effect is small.

### 7. "Drive is one motor turn off" shifts the order but not the answer

- **Where:** `faults.py:74`, done at `play.py:38-44`.
- **What it does:** the order moves by one motor turn. The drive's answers keep the true angle.
- **What a wrong turn count does:** it shifts the answer too. The drive would report that it is on its order while the joint is 6.283 / 15 = 0.419 rad away.
- **Effect:** the board's rule "motor and joint angle disagree" (limit 0.065 rad) is denied the evidence it would really have.
- **Why nothing shows today:** the step is 1 turn and the drive's own limit is 0.5 turn (`servo.fault_position_error`, in revolutions by the maker's manual). The drive stops itself in 1.3 to 2.3 ms on all 16.
- **Result that moves:** none now. It would matter with that limit off, which is the maker's default.
- **Confidence:** medium.

### 8. Two cases are the same run

- **Where:** `faults.py:97`, "frozen, own watchdog dead" and "frozen, output stage ignores off".
- **What happens:** a frozen program never says "off", so a deaf stage changes nothing. Both cases only switch off the 200 us guard. Value 1 would not change that.
- **Evidence:** the stored distances of the two cases agree to the last digit on all 16 machines.
- **Result that moves:** 16 of the 976 "nobody asked for a stop" runs are repeats.
- **Confidence:** high.

## Hidden assumptions

- **"Orders late" tests a gap, not a delay.** The delay starts at once, so the drive first hears nothing for that long. The permission runs out after 20 ms, so delays above about 18 ms stop it. By hand: (50 - 18) / (50 - 5) = 71 % of draws, or 11.4 of 16. Published: 11 of 16. A delay that grows slowly was not tried.
- **Faults arrive as steps.** A slipping sensor jumps within one control step, which is the easiest form to notice. Slow creep is not on the list, apart from "orders drift away" and "one current sensor drifts".
- **The watch ends 0.45 s after the fault.** A current sensor drifting at 20 to 100 A/s has then moved only 9 to 45 A. "Nobody noticed" on 13 of 16 means "not within 0.45 s".
- **"Nothing left to hold the arm" is too wide** (`faults.py:107`). In "brake does not grip" the motor is healthy, and 14 A of its 60 A would hold the arm. The page says so, but the runs stay outside the main count. The arm at -1.4 rad needs only 17.28 x 0.170 = 2.9 N.m, which a gear slipping at 4 N.m still carries.
- **"Brake weak" is partly hopeless too, but is counted as winnable.** With a 4 N.m brake and a share of 0.2, the joint gets 4 x 15 x 0.2 = 12 N.m against 17.28. The limit is a share of 0.29, friction left out.
- **Pairs draw new values.** The random draw uses the case's name (`play.py:194`). So "strong wrong voltage" alone and inside a pair have different sizes on the same machine. Do not subtract those rows.
- **"Drive answers nothing" is not a cut bus cable,** although its source note says so. Orders still reach the drive.
- **A crashed drive stays off** (`level1.py:47`). The code says this would be wrong with a broken reset lead. No case combines the two.
- **The backup study is one nominal machine at one moment,** and it says so.

## Right, and checked

- **Magnet pairs.** `PP = 20` matches `outside/data.py`. Half a pair is 3.1416 / 20 = 0.157 rad at the motor shaft, as the case uses it.
- **Gear side.** Orders are shifted by the gear ratio at the motor and by the plain value at the joint (`play.py:99-100`). Position and speed agree in the drift fault.
- **Slipping gear.** The slip term lowers the spring's twist, the right way. The existing test checks 8 N.m against gravity by hand.
- **Neighbour power.** Negative means braking. 600 W is below what the 1 ohm clamp takes at 40.8 V, 40.8^2 / 1 = 1665 W. So "no effect" with a battery that takes no charge is expected.
- **Slipped joint sensor.** The real start angle is the job's angle minus the slip (`play.py:215`), so the sensor reads the job's angle. One motor turn is 0.419 rad x 400 mm = 168 mm. Published: 173 middle, 187 worst.
- **Refused faults** count as "not tested", never as passed.
- **Backup faults** strike at one moment, use value 1 for the deaf stage, and all eight rows end with the arm held.
- **Supply cut time.** Motor off at 29.5 ms, 17 ms after the cut at 12.5 ms, fits the code: the drive's capacitor must first fall below 5 V.

Not checked: the winding and gear equations themselves, the maker's compiled firmware (level 0), and how the Revision E drive class handles the deaf stage.

## Tests to add

| Bug | Test | Expected |
|---|---|---|
| 1 | Weak wrong voltage plus deaf stage from the **list**, both boards off | Motor never switches off. Today it does, within 0.4 ms |
| 1 | Every kind that acts by a value must refuse value 0 | An error, not a silent healthy run |
| 1 | `test_joint_cases.py:73` excuses this fault as "matters only in a stop". Remove it from that list and test it with a wrong voltage | The test fails today |
| 2 | Hand-made trace: brake closed, arm still, transistors on | Outcome "motor still on", not "stopped" |
| 2 | Planned stop with a really deaf stage | Record whether the board ever resets or cuts. By reading: it does not |
| 3 | Fixed voltage vector, rotor held | Current length equals volts over ohms within 6 %, dead time off |
| 4 | Backup plan with +0.15 and -0.15, lowering and raising | Four distances for each layer, all shown |
| 5 | 110 C machine heated to 150 C | 0.0358 ohm within 1 % |
| 6 | Two machines, same loss share | Different orders are lost |
| 7 | One turn off, drive's own position limit off | Drive reports "on target", board notices 0.419 rad |
| 8 | Compare the traces of all cases on one machine | No two cases are identical unless the list says so |

## Experiment card

- **Question:** what do the layer table and the fault table say once the deaf stage is real?
- **Why it matters:** the comparison of a plain relay with the stop boards uses it. A relay can close the brake but cannot switch the motor off.
- **Method:** value 1 in the list. Rerun the 2 affected cases on 16 machines, and in the layer table with every layer taken away.
- **Expected by hand:** without boards the push ends only if the branch switch trips on overcurrent. With boards it ends at the reset, about 3.5 ms, or earlier if the branch trips.
- **Would change our minds:** the relay alone still ends the push in every run.
- **Load:** heavy, through the queue. **Priority:** high.
