# Easy wins: the top 20

**Start with the first nine. Each costs nothing to begin and takes minutes to about two hours. Two make the joint safer to work near. Two prevent a battery fire. Two stop us buying the wrong brake or shaft.**

*2026-12-23, corrected after two checks: [sources](CHECK-SOURCES.md) and [use](CHECK-USE.md). Desk study: nothing was built or measured. Our joint figures are simulation or hand sums. The rules and their sources are in the [field guide](FIELD-GUIDE.md).*

**Words.** *Zero*: the stored number that says where 0° is. *Inertia*: resistance to starting or stopping a turn. *Kp, Kd*: the controller's stiffness and damping. *Kv*: motor speed per volt. *Play*: free movement before gear teeth touch. *Crossover*: roughly the fastest change the control loop corrects. *Yield*: the stress at which metal stays bent.

## Duties that come before any score

This list ranks what is easy, not what is most important. These four are conditions, not choices:

1. **Nobody within reach** of a powered joint (rule 43).
2. **A damped end stop before any powered swing** (rule 10). By hand it needs about 190 N·m at 4.7 rad/s, but about 680 if the motor runs away over 1 rad. So first limit the speed, or give the stop more travel.
3. **Gear play measured before tuning** (rule 14). Instruments cost over $430.
4. **The brake proven at 1.3 times the load before a load is raised** (rule 18).

## How the score works

**Score = benefit × evidence × readiness ÷ (effort + money).** All five inputs are my judgement. Change one and re-sort.

| Input | Scale |
|---|---|
| **Benefit** | 5: may stop injury, fire or a runaway or falling arm. 4: saves an expensive part, a wrong purchase or weeks. 3: fixes a wrong reading or setting |
| **Evidence** | Strong 1.0. Medium 0.8. Folklore would be 0.6; none made the list |
| **Readiness** | 1.0: finished at a desk. 0.8: write it now, but the gain comes only with hardware. 0.5: cannot start without hardware |
| **Effort** | Small, up to about 2 hours: 1. Medium, up to about 2 days: 2. Large: 4 |
| **Money** | For the listed job only, not for a part bought later. $0: 0. A few dollars: 0.25. Over $20, or unpriced and probably not small: 1 |

Ties go to the higher benefit, then to the shorter job. Differences under about 0.5 mean nothing. One exception: drive limits wait behind the saved angle, because they are unsafe without it.

## The ranking

"Now" means without hardware. Files are under `docs/independent-commercial/` unless they start with `independent/`.

| # | Do this | Rule | Prevents or gains | Cost | Effort | Now? | Score |
|---:|---|---|---|---|---|---|---:|
| 1 | Write two safety lines: removing a motor removes its brake; how to free a trapped person | 44, 47 | A falling arm: 17.3 N·m at the joint, 43 N at the hand | $0 | Small | Yes | 5 × 1 × 1 ÷ 1 = **5.0** |
| 2 | Test each brake at 1.3 times its load, every 8 hours or shift | 18 | A worn brake that still clicks. 22.5 N·m, not 17.3 | $0 | Small | Page yes, test no | 5 × 1 × 0.8 ÷ 1 = **4.0** |
| 3 | Correct the shoulder and knee brakes on the parts list | 18, 8 | An arm that sinks: about 14 N·m listed, at least 37 cold needed | $0 for the list | Small | List yes | 5 × 1 × 0.8 ÷ 1 = **4.0** |
| 4 | Draw a main fuse first after the battery | 53 | A short ahead of the branch fuses, and fire | $0 for the drawing | Small | Drawing yes | 5 × 1 × 0.8 ÷ 1 = **4.0** |
| 5 | Refuse impossible loads, and label the old stop tables | 2, 7 | Stop distances about a fifth too short: 98 mm, by hand about 125 | $0 | Small | Yes | 4 × 1 × 1 ÷ 1 = **4.0** |
| 6 | Write the battery charging rules | 55 | A battery fire from one bad cell | $0 for the page | Small | Page yes | 5 × 0.8 × 0.8 ÷ 1 = **3.2** |
| 7 | At every enable, aim at the measured angle first | 28 | A jump or a dropped arm: 20° of old target asks for 140 N·m | $0 | Small | Code yes, proof no | 4 × 1 × 0.8 ÷ 1 = **3.2** |
| 8 | List the worst torque on every part, and hold the shaft order | 8 | A bent shaft: up to 165 N·m, where the advised steel bends | $0 | Small | Table yes | 4 × 1 × 0.8 ÷ 1 = **3.2** |
| 9 | Answer three questions before any run | 1 | Four queued jobs shrank from 1,582 runs to 146. Saves computer time only | $0 | Small | Yes | 4 × 0.8 × 1 ÷ 1 = **3.2** |
| 10 | Print loop speed beside gear-spring speed for the real arm | 30, 31 | A loop nearly as fast as its gear spring: 4.2 against 4.8 Hz | $0 | Small | Yes | 3 × 1 × 1 ÷ 1 = **3.0** |
| 11 | Glue the encoder magnet; lock and paint-mark screws | 13, 11 | 4.5° of slip leaves no torque; 9° pushes backwards | A few dollars (guess) | Small | Page yes | 5 × 0.8 × 0.8 ÷ 1.25 = **2.6** |
| 12 | Correct the motor temperature setting | 16 | A real 110 °C reads about 95 °C | Three resistors, unpriced | Small | Setting yes, proof no | 4 × 1 × 0.8 ÷ 1.25 = **2.6** |
| 13 | Clamp cables on both sides of each moving joint | 41 | A brief break whose voltage spike can destroy a drive | A few dollars (guess) | Small for one joint; about 24 h for the robot | Page yes | 4 × 1 × 0.8 ÷ 1.25 = **2.6** |
| 14 | Compare each joint with a saved angle and a scribed mark before its brake opens | 29 | A one-turn slip: 24°, 168 mm at the hand. Missed on 16 of 16 simulated machines | $0 | Medium | Code yes, mark no | 5 × 1 × 0.8 ÷ 2 = **2.0** |
| 15 | Then set joint limits inside the drive | none; [copy 1](COPY-FROM-OTHERS.md) | Orders beyond the joint's range, such as ±70° | $0 | Small | Yes, in simulation | 4 × 0.8 × 0.8 ÷ 1 = **2.6**, after 14 |
| 16 | Let only a new order restart the deadline | 27 | An old order repeated for ever | $0 | Medium | Code yes, proof no | 5 × 1 × 0.8 ÷ 2 = **2.0** |
| 17 | Put 120 Ω at both ends of each data bus | 54 | Errors that look like random drive faults | A few dollars (guess) | Small | Page yes | 3 × 1 × 0.8 ÷ 1.25 = **1.9** |
| 18 | Judge brake timing by its spread, not by ten passes | 51 | Ten good closings alone still allow up to 26% late | $0 | Small | Page yes | 3 × 0.8 × 0.8 ÷ 1 = **1.9** |
| 19 | Write down Kv, and question over 10% | 33 | Torque wrong by the same share as Kv | $0; an oscilloscope if it fails | Small | Page yes | 3 × 0.8 × 0.8 ÷ 1 = **1.9** |
| 20 | Run two corner machines: weakest brake, strongest brake | 5 | By hand, a hot brake alone turns 98 mm into 129 | $0 | Medium | Yes | 4 × 0.8 × 1 ÷ 2 = **1.6** |

## What to change, and how sure we are

**1. Two safety lines.** Write in `topics/BENCHDAY.md`: "Prop the arm, isolate, check 0 V, then unscrew. The brake leaves with the motor." Add half a page on freeing a person: drive off, support the arm, then open the joint without the computer. The hand force is 17.3 ÷ 0.4 = 43 N. *Evidence: strong for propping and isolating, from three authorities; medium for the freeing plan.*

**2. Brake test.** `topics/STOPBOARD.md:255` asks for 17.3 N·m, at start only. Write 1.5 N·m net at the brake, arm hanging, slow rise, held 1 to 5 s, nobody in reach. It proves holding, not stopping. *Evidence: strong for vertical factory axes; for us a choice.*

**3. Shoulder and knee brakes.** A straight arm with 1 kg needs 19.8 N·m.
- With the 1.3 margin that is 25.7 N·m. A hot brake keeps 70%, so it needs 25.7 ÷ 0.7 = **37 N·m cold**. The earlier "at least 28" only broke even.
- The mayr size 80 through 15:1 passes: 60 cold and 42 at its hottest.
- **The knee does not have that margin.** A deep crouch needs 40 to 43 N·m. Keep its brake below 80 °C or fit size 90 ([brake sizes](../followup/brake-sizes.md)).
- Affects `topics/PACKAGE.md:28` and `topics/ROBOTPACK.md`. *Evidence: strong for the method; the loads are hand sums.*

**4. Main fuse.** Order in the drawing: battery, main fuse, contactor, branch fuses. Write beside it "DC rating above 37.8 V"; many car-type fuses stop at 32 V. **Leave the size blank and do not order one:** no size is supported yet. Affects `topics/STOPBOARD.md:34`. *Evidence: strong for the place and the voltage.*

**5. Impossible loads.** Make `independent/commercial/joint/outside/data.py` refuse any load with inertia below (torque ÷ 9.81)² ÷ mass.
- **Add a mass to that file first.** It stores only torque and inertia, so the check cannot be coded today.
- Print "0.18 kg·m², not clear space" under the tables in `topics/VIRTUALJOINT.md`. With a middling brake 98 mm becomes about 125; with the weakest brake, by hand, 108 becomes 146.
- **The full rerun is not an easy win.** The [plan](../specs/virtual-joint-two.md) repairs the scoring first. *Evidence: strong; mechanics.*

**6. Battery charging.** Write: a charger that watches and balances every cell, never above 4.2 V or below 3 V a cell, never left alone, on a surface that cannot burn. The cell maker's limits come first. [Battery fires](../battery/fire.md) already says more; copy it to a page the builder follows. *Evidence: medium; one university's guidance.*

**7. First target.** Change `independent/commercial/joint/host.py:41`, which sends the planned angle, and the restart list in `topics/STOPBOARD.md`. Then simulate an old target 20° away. **Expect a fault, not a jump.** 20° is 0.83 motor turn, and `topics/PACKAGE.md:150` switches the drive off at 0.5. So the arm would drop until the brake grips. The wider walking limit, about 1.3 turns, would allow the jump. *Evidence: strong, mostly from one project's fixes.*

**8. Torque table.** One row per part: worst torque, rating, or "unknown". Affects `independent/commercial/joint/outside/PARTS.md`.
- **Use 165 N·m for the output shaft.** The 120 on our gear page is where the strongest brake begins to slip, not the peak ([true arm](../followup/true-arm.md), finding 7).
- At 165 the stress is 517 × 165 ÷ 120 = 711 MPa, above the advised 650. With a margin of 1.3 the steel needs roughly 920 to 1,010 MPa yield; our two shaft sums differ.
- **Do not order the shaft yet.** A lower test speed would also cut the peak. *Evidence: strong for the method; low for 165, a hand sum without damping.*

**9. Three questions.** Put them at the top of each new study page. The 1,582 to 146 count covers the four jobs that stated enough to count ([source](ALREADY-KNOWN.md#work-saved)). One job supplies most of it. It is runs, not hours. *Evidence: medium; our own count.*

**10. Loop speed.** With a 0.70 kg·m² arm, total inertia is 0.828 kg·m².
- Today's Kd of 15.5 N·m·s/rad gives a damping ratio of 0.43 and a crossover near 4.2 Hz.
- The gear spring sits at 7.6 Hz for 1,614 N·m/rad, but **4.8 Hz with the kit's aluminium shaft** (640, a low case).
- **So do not raise Kd on that shaft.** The value for a ratio of 0.7 is 1.4 × √(400 × 0.828) = 25.5. It would lift crossover to 5.4 Hz, above the spring.
- Fit the stronger shaft, measure stiffness, then choose Kp and Kd together. A lower Kp is the other way out. Affects `topics/PACKAGE.md`. *Evidence: strong for the direction, low for our stiffness.*

**11. Magnet and screws.** Add both to `topics/FIRSTJOINT.md`. Keep wet threadlocker off the brake's rotor screws: its maker forbids it. *Evidence: medium to strong; the drive's maker requires the glue.*

**12. Temperature.** Set `servo.motor_thermistor_ohm` to about 15,800 in `topics/PACKAGE.md`. The motor's sensor follows 3435; moteus assumes 4050. At 110 °C the sensor is about 776 Ω, which reads 94 °C today and 110 °C after the change. At 25 °C it would then read about 35 °C, which is harmless but must be written down. M8325s only. *Evidence: strong for the mismatch.*

**13. Cables.** Add clamps to `topics/FIRSTJOINT.md`, `topics/PACKAGE.md` and `independent/commercial/joint/outside/PARTS.md`. Cable or plug faults appear in 11 of the robots we read about, more than any other problem. *Evidence: strong.*

**14. Saved angle.** Refuse a start if the angle differs by more than 100 mrad, a first value. The saved angle may refuse, never set, the zero. The scribed line takes about an hour per joint (guess). Affects `topics/STOPBOARD.md` step 4 and `host.py:38`. *Evidence: strong; exact geometry.*

**15. Drive limits, only after 14.** The drive wakes knowing its angle within one motor turn, not which turn.
- At 15:1, ±70° is ±2.9 motor turns. An arm resting at 60° can wake two or three turns out, so its limits would be 48 to 72° wrong, or a healthy arm would report fault 39.
- **First set the drive's position from the output angle**, as `topics/STOPBOARD.md:241` says. Or wire an output sensor to the drive and set `motor_position.output.reference_source`. Neither is tested here.
- Then add `servopos.position_min` and `servopos.position_max` to `topics/PACKAGE.md`, generated from the robot file. The source default is ±0.01 turn. *Evidence: medium; two teams.*

**16. New orders only.** Accept numbers 1 to 10 newer, modulo 65,536, in drive and board together. Include the restart rule, or a restarted joint may stay locked out ([count](../orders/SECOND.md)). Affects `topics/PATCHREVIEW.md` and `topics/BOARDFIRMWARE.md`. *Evidence: strong.*

**17. Bus ends.** moteus drives contain no end resistor. With power off, the two data wires should read about 60 Ω. Add the check to `topics/FIRSTJOINT.md`. *Evidence: strong; chip maker and drive maker agree.*

**18. Brake timing.** Pass if the mean plus a multiple of the standard deviation is inside the limit: 4.0 times for ten closings, 3.3 for twenty. Ten cool clicks are enough, as [ALREADY-KNOWN](ALREADY-KNOWN.md) says, if the spread is used. Time the bare brake, with no arm attached. Affects [brake-time](../procedures/brake-time.md), which is not approved for use yet. *Evidence: strong as statistics, but rough at ten; medium for brakes.*

**19. Kv.** moteus works out torque per ampere from Kv, so one wrong number spoils both. Affects `topics/FIRSTJOINT.md`, whose pass sign is only "spins both ways". *Evidence: strong for calibrating unloaded; the 10% is our choice.*

**20. Corner machines.** Try 2.8 N·m with the slowest grip, then 7 N·m with the fastest. The model's brake never falls below 3.6. Do it after the scoring is repaired, which is why I call it medium. Affects `data.py`. *Evidence: strong for combining, medium for the brake.*

## Just outside the top 20

| Job | Score | Why it still matters |
|---|---:|---|
| Keep one weight table (rule 40) | 3 × 1 × 1 ÷ 2 = 1.5 | Guessed gears and brakes hide 8 × 0.35 = 2.8 kg: 6% more weight, about 13% more winding heat. Half a day |
| Write four layout lines for the stop boards (rules 21, 22, 23, 25) | 4 × 1 × 0.8 ÷ 2.25 = 1.4 | Current readings 18 to 35% wrong, a voltage spike, floating gates, cracked capacitors. **Do it before either board is drawn;** [the brief](../BRIEF.md) says to draw neither yet |
| Three-phase current sum check in the drive (no guide rule) | 4 × 0.8 × 0.8 ÷ 2 = 1.3 | By hand, bad runs with a wrong current sensor fall from 26 of 40 to about 8 to 12. Our patch's filter must be repaired first ([page](prior-8.md)) |
| Bolt motor and drive to a metal limb (rule 15) | 4 × 0.8 × 0.8 ÷ 2.25 = 1.1 | One robot ran 30 minutes instead of 10 |
| Test the stop board through its real switch (rule 50) | 4 × 0.8 × 0.5 ÷ 2 = 0.8 | Needs a board and an oscilloscope, about $459 |

## Five popular rules we should not follow

**1. "When in doubt, cut all power."**
- A held arm falls until its brake grips. A stepping robot may fall too: 45 of 76 simulated robots with one failed joint fell when every brake closed.
- On mjbots' robot, one hot servo shut down all the others. The robot fell and broke a leg.
- **Instead:** close the brake, reset the bad drive, steady the robot, then cut the supply. To *touch* the machine, prop it and isolate it (rule 44).
- *Source: [safety](safety.md), [COPY-FROM-OTHERS](COPY-FROM-OTHERS.md), [fall](../fall/SECOND.md). Strong for held loads.*

**2. "Below 250 mm/s, contact is safe."**
- That speed gives people time to react. It does not limit force. By hand, one chapter gets 144 N at that speed, and clamping pain limits in one volunteer study run from 50 N at the jaw to 190 N at the palm.
- A slow joint can still crush a trapped hand.
- **Instead:** nobody within reach (rule 43).
- *Source: [safety A](safety-A.md), rejected list. Strong.*

**3. "Raise the gain until it shakes, then halve it."**
- It makes a loaded joint shake on purpose, through a gear with play.
- No opened source gives a safe margin for a geared joint. ODrive's guide uses halving, but only as one step for its own loop.
- **Instead:** compare the loop with the gear spring (rule 30), then calculate Kd from the inertia (rule 31).
- *Source: [control A](control-A.md) and [control B](control-B.md). Medium.*

**4. "A current-limited bench supply makes testing safe."**
- It limits what goes out. It does not absorb what a braking motor sends back.
- One user's 24 V supply rose to about 37 V and tripped, even with a small brake resistor.
- **Instead:** name the part that takes the energy (rule 17). Our plan has a series diode, a capacitor and a clamp.
- *Source: [motors](motors.md) and [testing](testing.md). Strong physics; the number is one user's report.*

**5. "Always keep the gear below 10:1."**
- It suits legs that land hard. An arm that holds a load pays in heat: halving the ratio makes four times the winding heat.
- Our bad day needs 303 A ÷ 21.0 A = 14.4:1.
- **Instead:** use the smallest ratio that passes holding heat (rule 19). 15:1 is still tight: with motor drag counted, its margin falls to between 0 and −7%.
- *Source: [motors](motors.md), [SIMULATIONS](SIMULATIONS.md), [the brief](../BRIEF.md). Strong for the heat law.*

## Changed after checking

| Now | Was | What changed | Why |
|---:|---:|---|---|
| 3 | 13 | Up. "At least 28 N·m" became 37 cold, and the knee was added | 28 failed the guide's own 1.3 test when hot |
| 4 | 14 | Up. The DC voltage line was added | A drawing costs nothing; the part had been charged to it |
| 5 | 4 | 145 mm became about 125. A mass must be added first | 98 and 145 belonged to two different brakes |
| 6 | new | Battery charging | Missing from the main pages |
| 7 | 3 | Down to 3.2. Expect a fault, not a jump | The gain needs hardware; the drive trips at 0.5 turn |
| 8 | 17 | Up. 120 N·m became 165, and the shaft order is on hold | 120 is where slipping starts. The advised steel would bend |
| 9 | 5 | Now described as saving computer time only | It is not a safety gain |
| 10 | 6 | "Raise Kd" became "do not raise it on this shaft" | More damping also makes the loop faster |
| 15 | 8 | Moved behind the saved angle | Wrong limits are possible at every start |
| 17 | new | Bus end resistors | Missing from the main pages |
| 18 | 15 | "Twenty, not ten" became "use the spread" | It contradicted another page of ours |
| outside | 19, 20 | Weight table and board lines | They score below the two new wins |

The end stop, play and brake test moved to a list of duties above the ranking. The others kept their content and moved only in number.

## Not checked

- **The scores are opinions with arithmetic.** Items 11 to 19 are close, so their order could change.
- **Efforts and small costs are guesses.** "A few dollars" and "unpriced" mean nobody checked a shop.
- **"Yes" for now means the text, sum or simulation.** No item clears a loaded joint for use.
- **Not reopened by me:** the 3435 and 4050 sensor constants, fault 39, the ±0.01 turn default, the 129 mm hot-brake sum and the count of 11 robots with cable faults. The earlier author and the checkers read some of these.
- **The shaft torque, runaway torque and crossover figures** are hand sums on unmeasured inputs.
- These rules do not make a machine safe, and this is not a safety assessment.
