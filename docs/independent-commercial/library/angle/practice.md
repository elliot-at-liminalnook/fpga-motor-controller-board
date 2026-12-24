# How real machines know the joint angle at power-up

*2026-12-23. Reading only: nothing was run, built or measured. Numbers about our joint are simulation inputs or hand sums.*

> **Read with the [report](REPORT.md), which counts where the two differ.** It uses limits of 65 and 100 mrad and a zero set midway. The 3.45 and 5 degree limits below are older proposals.

## The answer

**Three large makers, Yaskawa, Siemens and Universal Robots, do not rely on the sensor alone. At least two of them remember where the machine stood when it was switched off, and compare at the next start.** Yaskawa and Siemens describe this check openly. If it fails, Yaskawa blocks programs and Siemens disables its safe end positions until a person has confirmed the real position. Universal Robots has a fault for a large movement while the robot was off.

**That check would catch our worst case, and it needs no new part.** Our joint sensor can slip by 24 degrees, one motor turn, while the power is off. Afterwards the motor sensor and the joint sensor agree again. The angle stored at switch-off does not agree. Our brake makes this check sharp: while it holds, the joint should move only by gear play and gear twist, about 3 degrees at worst.

**One commercial legged robot, Spot, has a named fault for a shifted joint sensor.** It finds it by comparing the measured end stops with the stored calibration, in a separate check that a user starts (finding 16).

**The small open robots we read do less.** They start from a known pose, or drive to an end stop or index mark. One open robot's own manual describes our fault: a joint wrong by exactly one motor turn after start.

**We found user reports, but no accident report.** One user describes a robot elbow that read a whole turn wrong after a power cut and then tried to swing through the robot. A second describes a similar fault (finding 14). Makers write fault codes for such errors, but they do not publish how often they happen.

### Terms

- **Absolute sensor:** gives its angle at once, without moving. A *single-turn* one starts again after each full turn.
- **Multi-turn sensor:** also counts whole turns. Many keep the count alive with a battery.
- **Homing:** moving to a stop, switch or mark to find zero.
- **Index mark:** one pulse per turn of a sensor. Behind a gear it appears several times per joint turn.
- **Mastering:** an industrial word for teaching the robot its true zero.
- **Remainder:** what is left when joint angle and motor angle are compared and whole motor turns are removed. Zero means they fit.

## What it would change in our design

In order of value for effort. All of it is a proposal. None of it is in our model.

1. **Check the remainder before the brake opens.** Our model works out the motor turn by rounding, then throws the remainder away (finding 9). Refuse to open the brake if it is above a limit. This is a few lines of code.
2. **Store the joint angle and motor angle after the brake has closed, and compare at the next start.** Suggested first limit: 5 degrees at the joint. Store it on the stop board as well as on the robot computer, so that the board does not depend on the computer.
3. **When the check fails, ask for a second fact.** Either a person confirms a mark painted across the joint, or the joint creeps onto its lower stop at low torque.
4. **Park heavy joints on a rest before switching off.** The start angle is then known to a few degrees, and the rest carries the load.
5. **Do not touch an end stop at every start.** The heavy joint would have to open its brake and move a load while its angle is in doubt. Use it when the stored angle fails, and after any repair.
6. **Make the first order "stay where you are".** Refuse a first order that is far from the present angle (finding 15).
7. **Forget the stored angle after a repair.** A new sensor, drive, gear or brake needs a new zero, confirmed by a person.
8. **Touch both end stops now and then, unloaded, and keep the old and new offsets.** This finds a slow drift that the start check accepts (finding 16).

### Which check catches what

Hand reasoning, not simulated. "Stored" assumes the brake stayed closed.

| What happened while off | Remainder | Stored angle | Lower stop or mark |
|---|---|---|---|
| Joint sensor slipped 24 degrees | **Misses** | Catches | Catches |
| Joint sensor slipped another amount | Catches most | Catches above its limit | Catches above its own error |
| Somebody opened the brake and moved the arm | Passes, rightly | Refuses. A needless stop, but a safe one | Clears it |
| Sensor slipped 24 degrees *and* the arm was moved | **Misses** | Refuses, cannot say why. **Misses** if the arm moved about 24 degrees the other way | **The only one that settles it** |
| Sensor replaced and refitted | Catches most | Refuses, unless refitted near the old angle | Catches |
| Stored value lost or damaged | No help | Must count as a failed check | Settles it |

**The dangerous shortcut is a "continue anyway" button.** The fourth row looks like the harmless third row to the computer. The person must compare the arm with a mark, not just press a key.

### The sums

- One motor turn at the joint: 360 / 15 = **24 degrees**, or 0.419 rad.
- Hand error at 0.4 m: 0.419 rad x 0.4 m = **168 mm**. Our simulation reports 173 mm in the middle case and 187 mm at worst (`topics/VIRTUALJOINT.md`, table of missed faults).
- Largest play in our inputs: 30 mrad = 1.72 degrees (`joint/outside/PARTS.md:26`).
- Largest gear twist under load: 17.3 N.m / (0.5 x 1614 N.m/rad) = 21.4 mrad = 1.23 degrees.
- Allowance for the sensor and its fixing: 0.5 degrees. This is **our guess**.
- Sum: 1.72 + 1.23 + 0.5 = **3.45 degrees**. A limit of 5 degrees leaves 1.5 degrees spare. A slip of 24 degrees is almost five times the limit.
- Share of random slips the remainder misses, with a limit of 3.45 degrees: 2 x 3.45 / 24 = **29%**. This assumes every slip angle is equally likely, which nobody has shown.
- A slip just under 5 degrees passes the stored check. At the hand that is 0.087 rad x 0.4 m = 35 mm.

## Findings

### 1. Yaskawa compares the turn count with the one stored at switch-off

- **Claim:** at power-on the controller compares the number of turns with the value kept from the last switch-off. A mismatch raises "OUT OF RANGE (ABSO DATA)", alarm 4107. Playback and test runs stay blocked until the position is confirmed. The manual gives two causes: a sensor fault, or a robot that was moved while off.
- **Value:** the page gives no size for the power-on comparison.
- **Source:** Yaskawa MH24 manual, [page 70 of the online copy](https://www.manualslib.com/manual/2308564/Yaskawa-Mh24.html?page=70). The [NX100](https://www.manualslib.com/manual/2771559/Yaskawa-Nx100.html?page=78) and [DX100](https://www.manualslib.com/manual/2898009/Yaskawa-Dx100.html?page=85) manuals say the same. One maker, so this counts as one source.
- **Type:** maker's specification. **Confidence:** high, three manuals agree.
- **Affects:** `topics/VIRTUALJOINT.md:118`, `topics/STOPBOARD.md` (power-up).

### 2. Yaskawa's follow-up check allows one whole motor turn. Do not copy that limit

- **Claim:** after the alarm, a person drives the robot to a second taught check position and confirms. The controller accepts a difference within the motor's pulses per rotation.
- **Value:** plus or minus one motor turn. On our joint that would be 24 degrees, the size of the slip we want to catch.
- **Source:** Yaskawa MH24 manual, [page 71](https://www.manualslib.com/manual/2308564/Yaskawa-Mh24.html?page=71). Yaskawa also advises [new alignment marks on each axis](https://knowledge.motoman.com/hc/en-us/articles/4415152176791-Home-Position-Second-Home-Position-and-Work-Home-Position) if this position is moved.
- **Type:** maker's specification. **Confidence:** medium. The text is clear, but we do not know how the edge of the range is treated.
- **Affects:** the limit in any stored-angle check.

### 3. Siemens machine tools need a stored stop position or a person

- **Claim:** an axis becomes "safely referenced" in one of two ways. A person confirms the real position, or an earlier confirmation is still stored *and* the stored stop position matches the position at start. The drive and the machine control both make the comparison. The stop position is saved again and again while the safe position functions are active, not only at switch-off.
- **Value:** the limit is a machine setting, `$MA_SAFE_REFP_POS_TOL`. The manual says it must cover play, gear tolerance, twist and temperature. Its default is 0.01, in mm or degrees ([09/2011 edition, p. 8-391](https://cache.industry.siemens.com/dl/files/559/57024559/att_103854/v1/FBSIsl_0911_en.pdf)).
- **On failure:** alarm 27001 with fault code 1003, and a person must confirm again. Safe end positions do not work until then.
- **Source:** Siemens SINUMERIK 840D sl Safety Integrated manual, online copy, pages [91](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=91), [92](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=92) and [366](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=366).
- **Type:** maker's specification. **Confidence:** high for the method, low for any number.
- **Affects:** `topics/STOPBOARD.md`, `topics/VIRTUALJOINT.md:118`.

### 4. Universal Robots has faults for both halves of the problem

- **Claim:** code C161 reports a large movement while the robot was off. Its page names two causes: the joints were moved, or the encoders do not work. Code C160 says the last switch-off was due to a "joint position disagreement". Code C263A21 shows that the motor sensor is validated against a motor position calculated from the joint sensor.
- **Value:** no limit is published on these pages. C160 is listed for older models (CB3 and before).
- **Source:** Universal Robots error pages [C161](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-err-codes/topics/CODE_161.html), [C160](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-err-codes/topics/CODE_160.html) and [C263](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_263.html).
- **Type:** maker's specification. **Confidence:** high that the checks exist. Low on how they work inside.
- **Affects:** `topics/VIRTUALJOINT.md:118`. A robot arm with sensors on both sides of the gear still checks for movement while off.

### 5. An open robot documents our exact fault

- **Claim:** the Solo legged robots have motor sensors that lose their position without power. A person places the legs by hand, then each joint searches for the next index mark. If a joint starts near the edge between two marks, it can find the wrong one.
- **Value:** gear 9:1, so the error is exactly 360 / 9 = 40 degrees.
- **Source:** [Solo homing page](https://open-dynamic-robot-initiative.github.io/robot_interfaces_solo/doc/homing.html), Open Dynamic Robot Initiative.
- **Type:** maker's documentation of a known failure. No count of events. **Confidence:** high.
- **Affects:** `COMMISSIONING.md:106`. A start pose works only if it is well away from the edge. For us the edge is 12 degrees either side.

### 6. A stop gives the same mark every time

- **Claim:** the same group's finger robot first moves to an end stop, seen as speed falling to zero. It then searches for the index from there, so it always finds the same one.
- **Limit:** the page does not say what happens if something else blocks the joint. A person or a cable would also bring the speed to zero.
- **Source:** [drive library homing page](https://open-dynamic-robot-initiative.github.io/blmc_drivers/doc/homing.html).
- **Type:** maker's documentation. **Confidence:** high for the method. The false-stop risk is our reasoning.
- **Affects:** `topics/VIRTUALJOINT.md:118`.

### 7. The maker of moteus lists the same choices

- **Claim:** with a gear, the drive cannot know the output angle at power-on. The maker lists a known start pose, a rigid stop with homing, a mechanism that cannot be pushed back together with a stored turn count, or a second absolute sensor at the output. Its own four-legged robot used the known pose.
- **Why it matters:** the third choice is close to our joint. A closed brake stops the motor from being pushed round, so a stored count stays true.
- **Source:** [2021 article on auxiliary encoders](https://blog-575.pages.dev/2021/04/26/auxiliary-encoders-for-moteus), read on a mirror of the maker's blog.
- **Type:** vendor claim. **Confidence:** medium, because it is a mirror and describes old firmware.
- **Affects:** `COMMISSIONING.md:106`.

### 8. moteus picks the nearest turn and does not say how bad the match was

- **Claim:** with `motor_position.output.reference_source` set, moteus uses the joint sensor once, at start. It takes the two candidate turns around the joint reading and keeps the nearer one. It then sets its home state to "output". It neither stores nor limits the distance that was left.
- **Value:** it can be up to half a motor turn out, 12 degrees at our joint, and still report success.
- **Second limit:** the position mode checks we read ask for a valid relative position and no sensor error. We saw no check of the home state. A joint sensor that is silent *without* raising an error could therefore leave the drive on the wrong turn and still willing to move.
- **Third limit:** home state "output" does not prove that the joint sensor was used. A set-position command gives the same state.
- **Source:** moteus commit `dfd74db`, `fw/motor_position.h:1501-1583` and the block after line 934, `fw/bldc_servo_control.h` near line 1332, `docs/protocol/registers.md` (register 0x00c).
- **Type:** code reading. **Confidence:** high for the missing report. Medium for the second limit, because we did not read every path.
- **Affects:** `topics/RESETSTOP.md` (rule 1), `COMMISSIONING.md:106`. Our own plan sets the turn outside the drive, so this matters only if we change to this setting.

### 9. Our own model has the same gap

- **Claim:** the modelled robot computer and the modelled stop board both round to the nearest motor turn and drop the remainder.
- **Value:** the simulated "other" slips were 0.1 to 0.3 rad, or 5.7 to 17.2 degrees. The nearest whole turn was at least 5.7 degrees away. A limit of 3.45 degrees should therefore have refused all 16 before the brake opened. In the simulation they were noticed about 151 ms after the start.
- **Source:** `independent/commercial/joint/host.py:38`, `joint/outside/boards.py:112`, `joint/cases/faults.py:94`, `joint/cases/results/level1-confirmation.md:92`.
- **Type:** code reading and a hand sum on our simulation. **Confidence:** high for the code, medium for the prediction.
- **Affects:** `topics/VIRTUALJOINT.md:118`.

### 10. Battery-backed counters fail in a known, reported way

- **Claim:** when the battery fails, the count is lost, and the robot loses its place until a person realigns it.
- **Evidence:** Yaskawa describes HC robots whose shoulder axes lose their absolute data. They then cannot go to programmed positions, and a person jogs them to a check position. Toshiba calls battery voltage drop the most common encoder error, often after a missed yearly change or a long shutdown. It also warns against sudden hand movement while the power is off.
- **Also:** a robot controller guide lists a separate alarm for a shaft that was turned too fast while the power was off. The turn count is then probably invalid. Another maker, Robotis, reports a lost turn count as an error that forbids torque.
- **Value:** Toshiba expects a yearly battery change. The controller guide sets its battery alarm at 3.1 V. No failure rate is given.
- **Source:** [Yaskawa support article](https://knowledge.motoman.com/hc/en-us/articles/29186923868946-HC-Series-Encoder-Battery-Failure). Toshiba TH180 manual, pages [35](https://www.manualslib.com/manual/2369805/Toshiba-Th180.html?page=35) and [36](https://www.manualslib.com/manual/2369805/Toshiba-Th180.html?page=36). [Brooks guide to Panasonic, Tamagawa and Bosch encoders](https://www2.brooksautomation.com/Controller_Software/Software_Setup/Selected_Setup_Procedures/Abs_Encoders/ae_pan_a4_ref.htm), bits 0, 6 and 7. [Robotis YM070 manual](https://emanual.robotis.com/docs/en/dxl/y/ym070-210-r099-rh), error code 153.
- **Type:** maker's documentation of a field fault. **Confidence:** high that it happens, unknown how often.
- **Affects:** any idea of a battery-backed counter. With 24 joints it adds upkeep and gives a lost position when neglected. A stored angle with a closed brake avoids the battery.

### 11. A wrong count is treated as a danger

- **Claim:** ABB warns that a wrongly updated turn counter makes the robot go to wrong positions, and tells the user to check very carefully after each update.
- **Source:** ABB IRB 6640 manual, [page 396 of the online copy](https://www.manualslib.com/manual/2072466/Abb-Irb-6640.html?page=396).
- **Type:** maker's warning, not an accident report. **Confidence:** high.
- **Affects:** `topics/STOPBOARD.md`. Setting the turn deserves a check of its own.

### 12. Other ways to avoid homing

- **Two index marks at uneven distances.** A 2021 paper on a factory arm puts several index marks at unequal spacing on one incremental disc. The arm moves forward past one mark and back past another, and the distance between them gives the angle. In its test the error was 0.010 degrees. The authors warn that disc distortion, poor mounting or interference can spoil the count, and they add a third pass as a spare. The arm must move with an unknown angle, so this does not suit our loaded joint. Source: [Lu and others, accepted copy](https://vbn.aau.dk/ws/files/475859017/A_New_Position_Detection_and_Status_Monitoring_System_for_Joint_of_SCARA.pdf), sections on initial position detection and encoder tests. Measured by the authors. Confidence: medium, one test rig.
- **Vernier.** Two tracks or gears with slightly different counts give a unique pair of readings over a longer range. We read only a [secondary article](https://humanoid.guide/humanoid-joint-calibration-zero-offset/) on this. Whether a vernier helps depends on where it is mounted: two tracks on *one* ring slip together. That last point is our reasoning.
- **Absolute sensors on both sides of a spring.** The maker of the ANYdrive joint says precise absolute sensors make repeated calibration unnecessary. It gives 17-bit joint position, better than 0.025 degrees. Source: [ANYdrive sheet](https://echord.eu/public/wp-content/uploads/2018/01/D3.3-Integrated-Electronics-MODUL.pdf). Vendor claim. It does not address a sensor that slips.
- **Affects:** `COMMISSIONING.md:106`.

### 13. The joint sensor fails in other ways too

- **Claim:** Universal Robots lists, for its joint sensor, a tilted or misaligned reading head, a damaged ring, stray magnetic fields, metal particles, inconsistent calibration, and a position that does not change while the motor runs.
- **Source:** error pages [C75](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_75.html) and [C265](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_265.html). In a [user report](https://forum.universal-robots.com/t/shoulderb-c341a23-rls-motor-encoder-fault/38250), a motor sensor failed on a new robot with under 60 hours of use.
- **Type:** maker's specification, plus one user report. **Confidence:** high that these faults are watched for, unknown how often they occur.
- **Affects:** `topics/VIRTUALJOINT.md` fault list. "Slipped ring" is not named as such on the pages we read.

### 14. Users have reported a joint wrong by a whole turn after a power cut

- **Claim:** a user reports that a Universal Robots arm lost power while running. When it came back, the elbow read 360 degrees where it should have read 0. The joint tried to swing through the robot, and had to be set to zero again. A second user reports a similar swap on another arm. Nobody found the cause.
- **Doubt:** another member answers that these robots have true absolute sensors, so a power cut should not move them.
- **Value:** 360 degrees at the joint. This is a different mechanism from our 24 degrees, but the same kind of error: whole turns, invisible to a check within one turn.
- **Source:** [Universal Robots forum, thread 14410](https://forum.universal-robots.com/t/power-loss-safe-shutdown/14410).
- **Type:** user report, two robots. **Confidence:** low on the cause, medium that it happened.
- **Affects:** `topics/VIRTUALJOINT.md:118`. It is the nearest thing to a published case that we found. *Withdrawn:* we first wrote that a stored angle should have refused this start. In a [similar case](https://forum.universal-robots.com/t/axis-3-absolute-position-offset-by-360deg-after-power-loss/18694) the robot did warn, the user accepted, and the stored count was wrong.

### 15. A drive with a wrong count drives the whole error out

- **Claim:** a servo on a marine thruster still held old turns in its count. After reconnecting, its owner asked for 0 degrees, and it unwound about ten turns.
- **Source:** [robotics forum thread](https://discourse.openrobotics.org/t/dynamixel-servo-for-schottel-type-marine-thruster/22112).
- **Type:** user report. **Confidence:** medium, one user.
- **Affects:** `topics/RESETSTOP.md`, rule 1. Our emulator showed the same behaviour over three motor turns after a reset. The first order after a start should be "stay where you are", and an order far from the present angle should be refused.

### 16. A commercial legged robot has a fault named "encoder shifted", and finds it with end stops

- **Claim:** the Spot robot has a joint check that a user starts by command. For each joint it reports the new offset, the old offset and a health score. One of its errors, `ERROR_ENCODER_SHIFTED`, means that the measured end stops have moved from the stored calibration. Others report a slipping clutch, a wrong range of motion, and a joint that cannot be checked without a collision.
- **Value:** health runs from 0 to 1, and more than 0.8 is typical. No angle limit is given.
- **Why it matters:** this is the nearest match to our fault in a maker's own document. The check moves the joint, and is a separate command, not part of every start as far as this file shows.
- **Source:** [Spot programming interface, `spot_check.proto`](https://github.com/boston-dynamics/spot-sdk/blob/master/protos/bosdyn/api/spot/spot_check.proto), message `JointKinematicCheckResult`.
- **Type:** maker's interface definition. **Confidence:** high that the check exists. Low on how the robot does it, or how often the fault occurs.
- **Affects:** `topics/VIRTUALJOINT.md:118`. It supports the end stop idea there, as an occasional check with a reported offset. It also shows that a stop can be out of reach in some poses.

## Contradictions with our pages

| Our page | It says | What we found |
|---|---|---|
| `topics/VIRTUALJOINT.md:118` | A sensor that slips while off "fools everybody" | True only because nothing is stored. A stored angle is normal industrial practice and should catch it (findings 1, 3, 4) |
| `topics/VIRTUALJOINT.md:118` | Other slips were caught only once the brake was open | Avoidable. The needed number is already worked out and thrown away (finding 9) |
| `topics/VIRTUALJOINT.md:118` | Suggests a stop or mark touched at *every* start | Yaskawa and Siemens compare first, without moving, and use the mark when the comparison fails. For a loaded joint this is also gentler |
| `COMMISSIONING.md:106` | Use an output encoder, a homing move *or* a rest position | Each finds the turn. None of them alone shows that the output encoder itself has slipped |
| `COMMISSIONING.md:129` | Match the counts at joint angle zero | Agrees with practice. Add: store the result, and repeat it after any repair |
| `topics/STOPBOARD.md:241` | The turn is set again from the output angle after a reset | Right, but the remainder should be checked there too |
| `topics/RESETSTOP.md`, rule 1 | `reference_source` is documented to restore the position | It does, with no report of a poor match (finding 8) |

**Evidence against our advice, looked for on purpose:** nothing here argues against moteus as the drive. It argues that the outside board or the robot computer must do this check, because the drive does not.

**Evidence against our new proposal:** a stored angle also refuses good starts, whenever somebody has moved the arm by hand. If that happens daily, people will learn to press "confirm" without looking. The parking rest and a closed brake reduce this. We have no data on how often it would happen.

## What remains unknown

- **How often a joint sensor slips on its shaft.** Two searches, for slipped or loosened encoders with robot falls and for injuries after lost mastering, found no count and no accident report. The two user reports in findings 14 and 15 are about wrong turn counts, not slipped rings. This was not a full search of accident databases.
- **How large the makers' limits are.** Siemens delivers 0.01, in mm or degrees, as a changeable setting. Universal Robots does not publish its limit on the pages we read.
- **How far the brake lets the motor turn while closed.** Brake play was not looked up here. The motor-side check depends on it.
- **Whether the stored value survives a sudden power cut.** Siemens saves repeatedly. The stop board's memory and wear were not studied.
- **What FANUC, KUKA, Franka and Kollmorgen do exactly.** Search extracts suggest that FANUC and Kollmorgen also compare across a switch-off. We could not open their documents, so treat this as unverified. The Kollmorgen extract also says that a replaced sensor may go unnoticed if it is fitted close to the old angle.
- **What Unitree robots do inside.** Search extracts show that owners are told to lay the robot flat before switching on. We did not find an official reason.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

### Card 1. Stored angle against the 24 degree slip

- **Question:** does a stored angle with a 5 degree limit stop all 16 machines before the brake opens?
- **Why it matters:** today it is 0 of 16, and the hand ends up to 187 mm off.
- **Method:** store joint and motor angle after the brake closes. Rerun both "slipped while off" cases and the healthy starts. Add a start after the arm was moved by hand.
- **Expected by hand:** 16 of 16 refused in both cases. No healthy start refused, because 3.45 is below 5 degrees.
- **Would change our minds:** any healthy start refused, or any 24 degree slip accepted.
- **Load:** light. **Priority:** high.

### Card 2. Remainder check alone

- **Question:** what share of random slips does the remainder catch without any memory?
- **Why it matters:** it still works when the stored value is lost.
- **Method:** draw slips evenly from 0 to 24 degrees, with play and twist from the current inputs. Try limits from 1 to 5 degrees.
- **Expected by hand:** about 29% missed at 3.45 degrees, and 2 x 5 / 24 = 42% missed at 5 degrees.
- **Would change our minds:** healthy joints that need a limit above 6 degrees. Half of all random slips would then pass.
- **Load:** light. **Priority:** high.

### Card 3. A silent joint sensor at start

- **Question:** with `reference_source` set, does moteus accept a position order while its home state is still "rotor"?
- **Why it matters:** if it does, the host must read register 0x00c before every first order.
- **Method:** in the existing emulator, start with a joint sensor that never becomes active and raises no error. Then repeat with one that reports an error.
- **Expected by hand:** the silent one is accepted. The one with an error gives an encoder fault.
- **Would change our minds:** a refusal in the silent case.
- **Load:** heavy, because it uses the emulator. **Priority:** medium, high if we adopt this setting.

### Card 4. Creeping onto the lower stop

- **Question:** can a gentle move onto the lower stop tell neighbouring motor turns apart, without a hard hit?
- **Why it matters:** it is the only automatic way out when the sensor slipped and the arm was also moved.
- **Method:** simulate a slow, torque-limited move down with the angle wrong by plus and minus 24 degrees. Add an obstacle before the stop.
- **Expected by hand:** the stop is found within about 3.5 degrees, far less than 24. An obstacle less than 12 degrees from a false stop angle would be mistaken for the stop.
- **Would change our minds:** a contact force too high for the gear, or false stops that cannot be told from real ones.
- **Load:** light. **Priority:** medium.

### Card 5. Repeatability on a real joint

- **Question:** how far do both sensors move between switch-off and switch-on with the brake closed?
- **Why it matters:** the 5 degree limit rests on assumed play and an assumed sensor error.
- **Method:** later, on a bench joint without a load and with nobody in reach, record both angles over 100 power cycles, cold and warm.
- **Expected by hand:** under 2.2 degrees without a load (1.72 play + 0.5 sensor).
- **Would change our minds:** any change above 5 degrees without a slip.
- **Load:** hardware. **Priority:** high, but only once a joint exists.

## Sources

**How they were read.** Web pages were read through a text extractor that summarises, not as page images. Exact wording and tables should be checked before a number is used in a design. "Page" means the page of the online copy.

**Opened**

| Source | What was read |
|---|---|
| Yaskawa MH24 manual, pages 70 and 71 | Alarm 4107, position check, allowed range |
| Yaskawa NX100 manual, pages 78 and 80. DX100 manual, page 85 | The same check on two other controllers |
| Yaskawa support, second home position | Purpose, alignment marks |
| Yaskawa support, HC battery failure | Symptoms and recovery |
| Siemens 840D sl Safety Integrated manual, pages 91, 92, 366 | Safely referenced axis, confirmation by a person, tolerance |
| Universal Robots error pages C75, C77, C160, C161, C263, C265 | Fault names and causes. C77, C160 and C161 are very short |
| Universal Robots forum, thread 38250 | One failed motor sensor |
| Universal Robots forum, thread 39117 | A wrist turned while bolts were tightened. The cause was never settled, so it is not used above |
| Toshiba TH180 manual, pages 28, 35, 36 | Battery and position detector errors |
| ABB IRB 6640 manual, page 396 | Warning on turn counters |
| Solo robot homing page and drive library homing page | Index search, 40 degree error, end stop method |
| moteus article of 2021, mirror | Ways to resolve the turn |
| moteus code and documents, commit `dfd74db` | Start logic, home state, dual sensor guide |
| Lu and others, 2021, accepted copy | Abstract, start method, first encoder test |
| Spot programming interface, `spot_check.proto` | Joint check results, errors, commands |
| ANYdrive sheet | Sensor claims |
| Universal Robots forum, thread 14410 | A joint 360 degrees wrong after a power cut |
| Robotics forum, thread 22112 | A servo that unwound about ten turns |
| Brooks encoder alarm guide | Alarms for battery, turn count and movement while off |
| Robotis YM070 manual, first three quarters of the page | Battery and turn count errors |
| Siemens manual page 101, Siemens S120 manual page 127, a hobby forum thread on lost servos | Nothing useful for this question |
| ODrive forum, thread 13550 | Advice on homing with a gear: lower the current limit and creep into the stop. Not used as evidence |
| Humanoid joint calibration article (humanoid.guide) | Overview and leads. Secondary, used only for the vernier |
| PR2 start-up calibration page, Berkeley Humanoid Lite paper, a hobby humanoid's calibration page | No power-up failure data found |

**Could not be opened, so not used as evidence**

| Source | Why |
|---|---|
| Franka Research 3 operating manual | File too large for the reader, or not found |
| Kollmorgen AKD2G "Store Multiturn" page and fault card | Refused by the server. Search extract only |
| KUKA System Software manual, KUKA mastering guide | One needs a login, the other shows only a summary |
| FANUC alarm manual | No official copy found, and a robot integrator's page asked for payment |
| Harmonic Drive dual absolute actuator page | Not found |
| MIT actuator thesis, 2018 | Refused by the server |
| Robotis general FAQ | Rate-limited |
| Universal Robots complete error list and UR10 user manual | Timed out, file too large |

The shared web search budget ran out near the end, so Kawasaki and the second Kollmorgen search were not done.
