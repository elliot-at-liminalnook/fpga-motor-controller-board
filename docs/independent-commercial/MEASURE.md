# Five bench tests could settle custom hardware for one small joint, for about $4,250

**Five tests on one bought drive and one finger-size motor could answer the three reasons still given for a custom controller.** They need about $1,168 of equipment and 68.5 hands-on hours. At the project's $45 an hour that is about $4,250 in all ($3,786–5,208).

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: the arm rests on its lower stop, the supply is off, and the meter reads close to 0 V. **With the power off nothing holds a raised arm: it falls.** No stop described here is certified, and none protects people.

**Start with test 4, noise, on a moteus c1.** It costs **$298 and 12 hours**, or $838 with labour, and needs no motor. **Follow [First joint, part A](topics/FIRSTJOINT.md#checklist-for-a-beginner-in-order) for it, and take the verdict from the program there.** This page's program gives no verdict on a c1. Our [finger studies](TASKS.md) turn on that one unknown number. The rest of this plan is priced with a larger drive, the n1.

**Answer five questions before that. They cost nothing**, and they can change what is worth measuring ([why](topics/SHAKE.md)):

1. What is a finger that can press gently worth to you?
2. Is your design time a cost, and how many hours a week do you have?
3. Must the hand hold a grip, or make one-gram steps?
4. What are usable arms and legs worth to you?
5. How far may a hand move after a fault?

**The best answer possible is "no reason found on this small joint at 12 V".** It would not cover the 48 V supply, heavy joints or a whole robot.

**Nothing has been bought, powered, programmed or measured.** Every result here comes from made-up recordings, simulation or hand calculation. Prices and hours are mostly **estimates**. The owner decides whether any of it happens.

## What to do, in order

*Changed on 2026-12-22: the five questions above now come first and the c1's noise second. Corrected on 2026-12-23: the safety rules now say that a raised arm falls when the power goes off.*

**Why noise goes first although the table puts it fourth.** The table ranks each test by how much it should reduce doubt about the **final decision** for one drive, per dollar and hour. It does not count that several of our own studies are waiting for the c1's noise. In simulation, going from 0.6 to 2.1 converter steps took moteus from 11 of 12 finger units to 1 of 12. "Added" leaves out anything an earlier test already paid for.

| | Test | Question | Added cost | Added time | Can it change the decision? |
|---|---|---|---:|---:|---|
| 1 | **latency** | Does a touch turn into current fast enough, for a whole hour? | $958 | 30 h | Yes |
| 2 | **cut** | Does motor current stop soon after the supply is cut? | $20 | 6 h | Yes, with test 3 |
| 3 | **freeze** | Can one wire stop a drive whose program has frozen? | $45 | 9 h | Yes |
| 4 | **noise** | Is the drive's current reading quiet, centred and steady? | $25 | 7 h | Only if touch fails |
| 5 | **touch** | Can it hold a gentle force? | $120 | 16.5 h | Yes |
| 6 | **steps** | Where do very small torque steps get lost? | $0 | 4 h | No. Explains a failed touch test |
| 7 | **friction** | How much does a gear hide? | $320 | 14 h | No. Helps choose a gear |
| 8 | **torque** | Does torque per ampere fall at high current? | $0 | 4 h | No. Helps choose a motor |
| 9 | **heat** | Can it hold a load without overheating? | $0 | 6 h | No. Helps choose a drive size |

- **Stop after test 5.** Tests 6–9 can never change buy or build. They matter whoever makes the controller.
- **Noise alone on the n1** costs $378 and 12 hours, or $918 with labour. **It does not tell you the c1's noise.** The two boards have different sense resistors.
- **Noise alone cannot settle buy or build.** It says which finger result to believe, and it teaches you the drive. **Expect that the answer may be "unclear".** With a c1, the program below then leaves "finer current sensing" open.
- **One drive for all five tests is simplest.** With the c1 they need $1,088 of equipment. The program refuses to combine results from two drives. Tests 7–9 use a larger motor, so plan on the n1 there.
- **How firm is the order?** We varied our guesses 200 times. Latency's middle place was first and touch's was fifth. Noise ranged from first to fourth.

## How the results decide

[`plan.py`](../../independent/commercial/measurement/plan.py) applies this rule, fixed before any data exists.

| Reason for custom hardware | Dropped only if | Stands only if | Try first if it stands |
|---|---|---|---|
| Finer current sensing | The drive holds the force | Touch fails, worse current makes it worse, **and** noise fails | A quieter drive or better force sensor. Larger sense resistors only past the limits under test 4 |
| A faster local reaction | Both latency results pass | Either fails | The drive's own firmware, or a small processor board beside it |
| A stop that works with a frozen program | The freeze test passes | Freeze **and** cut both fail | A drain resistor, or a certified torque-off drive |

- **Missing, unclear or invalid results leave a reason open.** Protection stays open until someone runs the freeze test.
- **A failure is not proof that a custom board would do better.** It shows a need, not that our design meets it.
- **Latency may fail because of an ordinary computer.** One pause over 20 ms in an hour is enough. That calls for a processor board of about $32, not a custom motor controller.

## Safety steps, before any motor turns

These are our engineering rules for a first-timer, not a safety certificate. If a step is unclear, stop and ask someone with motor-drive experience.

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: the arm rests on its lower stop, the supply is off, and the meter reads close to 0 V. **With the power off nothing holds a raised arm: it falls.** No stop described here is certified, and none protects people. Mount the supply switch where you can reach it from outside the joint's reach. Hold weights, scales and pads with clamps, never by hand.

1. **Practise soldering first.** Motor wires need a hot iron, a wide tip and extra flux. The maker warns that poor joints cause voltage spikes that can damage the drive. Buy the power lead ready-made.
2. **Check plus and minus three times with the meter.** The drive has **no reverse-polarity protection**.
3. **First power-up:** no motor, 12 V, supply limit 0.1 A, 5 A fuse. Connect everything, then switch the supply on. Stop if the voltage sags, or if anything warms or smells. Never plug or unplug live.
4. **Fit the diode, capacitor and discharge resistor before the first motor test, not only for test 2.** Use a capacitor rated for 50 V or more, the right way round. Low-cost bench supplies cannot absorb energy from a braking motor.
5. **Limit voltage in the drive too.** The maker suggests `servo.max_voltage` at least 5 V above the supply, and `servo.max_regen_power_W` near 0 for a supply that cannot absorb energy.
6. **Calibrate the bare motor.** Take the lever and stops off, fit the guard and keep hands clear. The motor **spins fast in both directions** and must turn freely. The maker's limited-rotation option still turns it a full turn each way. Refit the lever afterwards.
7. **Set the drive's own current limit.** The supply's limit does not protect you, as the example below shows. Check the force with a spring scale that is clamped to the bench.
8. **Never use raw or direct-current mode with a motor attached.** In the pinned firmware the command timeout works only in position and stay-within-bounds modes. If the computer hangs, the last current stays on. Command torque through position mode with all three gain scales at zero and a 0.1 s timeout.
9. **Set `servo.timeout_mode` to 0, "stopped".** The default instead damps the motor with up to 5 N·m. Then command a very small torque, pull the data cable **at the computer's end, out of the joint's reach**, and see that torque stops. This is the only cable you may pull with the power on. **Do this with no weight on the arm and the arm on its lower stop:** when the drive lets go, a raised arm falls. Repeat every session.
10. **Test the supply switch before every session.** Clamp the motor, wear eye protection and never leave it powered alone. Stay at or below 24 V.
11. **Use the bench supply for every test. Never a bare lithium pack.** A battery has no current limit. A short can melt wires and start a fire. The one exception is the second c1 recording, with no motor, on a small sealed battery with a fuse ([rules](topics/FIRSTJOINT.md#the-second-recording-on-a-battery)).

**Why 0.5 A is not gentle.** At 24 V it is 12 W. In a stalled mj5208-size motor that can sustain about 13 A, or 11 N at the end of a 0.3 m arm with 9:1 gears. At 5 A it is about 34 N. These are **estimates** that ignore gear loss.

**Run this before each new setup, with your own numbers.** It refuses if the force or returned energy is too high:

```
bin/light python3 -B -m measurement.before supply_v=24 supply_a=0.5 drive_limit_a=2 r_ohm=0.047 kt_nm_a=0.0273 gear=9 arm_m=0.3 bus_c_f=0.0022 safe_v=30 motion_j=0.1 max_force_n=5
```

2.2 mF has room for 0.83 J between 12 V and 30 V, but only 0.36 J from 24 V.

## The tests

PASS and FAIL each need 97.5% confidence. Anything between is UNCLEAR. **You may extend a test once, to double its size, and never again.** Looking repeatedly until a drive passes would break the confidence. Every real recording is logged, and a third look is refused. Limits and reasons are in [`limits.json`](../../independent/commercial/measurement/limits.json), SHA-256 starting `126e04f93fc94158`. This is version 3. It changes two explanations and no limit.

### 1. latency

- **Limits:** at most 1 in 100 answers later than 2.85 ms, and **no pause over 20 ms**. From physical touch to current, at most 1 in 20 later than 5.7 ms.
- **Size:** one hour in 12 blocks, then 200 touches. Up to 3 late touches still pass.
- **Steps:** Load the computer and data bus fully. Alternate small current steps every 20 ms. For touches, let the finger close an electrical contact and record that and motor current on the same oscilloscope.
- **Force sensor speed matters.** At 80 readings a second, one reading takes 12.5 ms, over twice the budget. Use 1,000 or more.
- **Does not show:** pauses rarer than about one every 16 minutes on average, or torque.

### 2. cut

- **Limit:** motor current gone within 15 ms. **A pass does not mean fast enough for a robot.** 15 ms is only how slow our own card is on an arm branch ([ARCHITECTURE.md](ARCHITECTURE.md)). It misses the 7–11 ms our [blind check](../../independent/commercial/replication/cutoff/COMPARE.md) chose for the example arm. Nobody has decided what a robot can accept, so compare the measured time with your own joint.
- **Size:** 6 cuts and 6 braking stops at 12 V, with at most 0.3 J in the flywheel.
- **Steps:** Record bus voltage, supply current, **motor current** and the switch together. Load power is calculated from the recording, never typed in.
- **We expect a failure at light load.** By hand, 2.2 mF runs a 12 W load for 11 ms, 6 W for 21 ms and 1 W for 126 ms. Anything under about 8.4 W is too slow without a drain resistor.
- **Also reported:** whether the capacitor formula holds, and how much energy returns. Neither changes the decision.
- **Does not show:** a cut while the joint lowers a load. The motor can then feed the drive, and torque may not end at all.

### 3. freeze

**Do not do this one alone.** Have someone with you who has used a debug probe on a motor drive. That person is not in our price or hours. It comes after test 2, so the supply cut is known to work.

**First, with everything unpowered, check with a meter that debug pin 2 is not ground.** The maker's drawing says it is on some boards. If it is, stop: the reset lead would do nothing.

- **Limit:** current gone within 1 ms of pulling the processor's reset pin. By [simulation](topics/RESETSTOP.md), the transistors are off in about 15 µs, or 61 µs with the worst leakage. No maximum is guaranteed.
- **Size:** 10 pulls with the program running, then 10 with the processor halted by the probe.
- **Filter the transistor at the drive:** 1 kΩ and 10 nF on its input, and a type that switches on at 1 V or more. If you also cut the supply, do it 3 ms later. Expect the drive to forget its position.
- **Steps:** Clamp the motor so that it cannot turn, wear eye protection, and keep a hand on the supply switch, outside the joint's reach. Use 12 V, the supply limit at 0.5 A or less, and a very small motor current. **While the program is halted, the drive's own current limit, timeout and fault checks do not work.** Only the reset wire and the supply switch can stop it. A frozen run counts only if current still flows after the halt.
- **Does not show:** a damaged processor pin, gate driver or transistor. Those still need the supply cut. Nor does it show a freeze while a loaded joint is lowering. In simulation such a joint keeps sinking until something stops it ([PROTECTION.md](PROTECTION.md)).

### 4. noise

**For a c1, stop reading here and use [First joint, part A](topics/FIRSTJOINT.md#checklist-for-a-beginner-in-order).** It has the steps and the only scoring program that judges a c1. The 1 mA finger limit below is Revision E's target, not what a finger needs. Until 2026-12-22 this page's program printed FAIL for a c1 that the other program called "fine as is". Now it shows the numbers and says NOT JUDGED HERE. The rest of this section is for an n1 or x1.

- **Limits:** for a heavy joint, 10 mA of noise from 10–100 Hz, 20 mA of zero error and 10 mA of drift from 0.05–10 Hz. For a finger, a tenth of each.
- **Size:** 5 runs of 2 s recording **every control step**, plus 5 runs of 20 s at 500 readings a second.
- **Steps:** No motor. Insulate the three motor terminals. Send `d raw 0.5 0.5 0.5`, the maker's idle state. For every-step data, moteus has a serial debug stream (`servo.emit_debug`). It is a development feature, and we have not run it.
- **Record twice before you change any resistor.** *Added on 2026-12-22.* Make the second recording in **another place**, with **other wires**, on a **small sealed 12 V battery with a 5 A fuse at its plus terminal**, never on a bare lithium pack. [First joint](topics/FIRSTJOINT.md#the-second-recording-on-a-battery) has the rules. Act on "this board is noisy" only if both agree. Noise from a mains supply or the wiring can look just like the drive's own.
- **Why every step?** Slow reports fold fast noise down into the band. We no longer subtract an estimate of it. With slow reports only, a quiet drive stays UNCLEAR.
- **Why this limit does not suit a c1:** it is met only below about 0.8 converter steps, by hand calculation. Record at the finer range too (`csa_gain` 40), because our finger studies prefer that setting.
- **Record all three phases at the same moment**, at `csa_gain` 20 first and then 40. Combine them into the part that makes torque, the *torque axis*. Noise shared by all three phases cancels there. Look up to about 300 Hz, not only to 100. The 10–100 Hz limit above does not cover the rest. First joint's program does all of this. This page's program does not.
- **This finger limit is stricter than our newest finger study.** There a bought drive tied with a Revision E at 3 mA until about 5 to 6.5 mA of slow noise on the torque axis ([showdown](topics/SHOWDOWN.md)). So a c1 can fail 1 mA and still be good enough.
- **When would larger sense resistors be worth it?** Combine slow noise, below about 300 Hz, with fast noise: √(slow² + (fast ÷ 9.7)²), in mA per phase. Compare the result with the limit table in our [decision study](topics/SHAKE.md), step 1. The limit depends on what gentle fingertips are worth to you. Larger resistors now need a revised c1 board with power diodes ([short circuits](topics/SHORT.md)), so the limits are high. With fingertips worth $50,000 or less to you, the board never pays on average. At $100,000 it pays above 11.5 mA for our mix of jobs, or 8 mA for one-gram steps. That assumes your design time costs you something. If you count your time as free, a board pays at a lower value than this. *Corrected on 2026-12-22,* when the table was finished. **Do not simply solder larger resistors onto a c1.**
- **What might you see on an n1?** A comment in the maker's code gives 0.36 A per phase. That would be 28 mA on n1, a fail. It assumes the three phases are independent. Pickup shared by all three mostly cancels, so **the true figure could be much lower**.

### 5. touch

- **Limit:** hold 1 N for 0.8 s, with average error under 0.02 N and every reading within 0.05 N. At least 75% of trials must truly succeed.
- **Size:** 40 sets of three. 36 successes pass.
- **Joint:** gear friction must be under 0.25 N at the contact. The 0.37 N·m planetary gear on a 0.3 m arm has 1.2 N, so the software refuses it.
- **First show the job is possible.** Tune until a slow, careful loop passes 5 practice trials. If it cannot, change the joint. Then freeze the settings.
- **Force check:** cell scale, zero drift and weights may be wrong by 0.005 N in total, a quarter of the limit. Zero the cell before every set. A second, separate cell does the scoring.
- **Worse on purpose:** run each set normally, then with 2 and 4 times the drive's own error added, in random order. Record the current asked for, sent and reported. The software compares average error, peak error and lost trials.
- **"Worse changed nothing" counts only if the normal runs pass,** and it never drops a reason by itself.

### 6–9. steps, friction, torque and heat

| Test | Limit | Size | Main trap |
|---|---|---|---|
| steps | Within 20% of a 50 mA request, 29 of 30 in the right direction | 30 pairs, plus 30 with a tiny weight | The drive's own current reading can have a wrong scale |
| friction | Friction left after calibration at least 3.12 times the drive's current error | 6 slow cycles at 0.3 kg and at 1 kg | A drive whose reading wanders looks like a rough gear. Repeat with another drive |
| torque | At most 3.6% of torque per ampere lost at top current | 5 sweeps of 7 levels | Hot motor or bending arm |
| heat | Below the drive's own cut-back point, 50 °C on n1 | 3 runs of about 45 minutes | Stopping early. Motor windings can be hotter |

## Shopping classes

| Item | Low | Likely | High |
|---|---:|---:|---:|
| Open drive with full-precision current, such as moteus-n1 | $139 | $149 | $175 |
| moteus-c1, for noise first, or instead of the n1 in tests 1–5 | $69 | $69 | $69 |
| USB to CAN FD adapter | 39 | 39 | 120 |
| Supply with current limit, 0–30 V, 5 A | 50 | 80 | 150 |
| Multimeter with temperature probe | 20 | 35 | 60 |
| Cut-off switch, 5 A fuse, ready-made power lead, insulation | 30 | 50 | 80 |
| Fast serial adapter for the every-step stream | 10 | 25 | 50 |
| Soldering iron, flux, practice boards | 40 | 80 | 150 |
| Diode, 2.2 mF 50 V capacitor, discharge resistor | 15 | 30 | 60 |
| Finger-size low-friction motor with rotor magnet | 35 | 70 | 140 |
| Clamp, 35 mm lever, padded stops, guard, eye protection | 25 | 45 | 90 |
| Four-channel oscilloscope, 1 million readings a second, current sensor | 200 | 380 | 700 |
| Two load cells, amplifiers at 1,000 readings a second, processor board | 55 | 90 | 160 |
| Weights near 100 g and 200 g, true to 0.1 g | 15 | 30 | 60 |
| Small flywheel | 10 | 20 | 40 |
| Debug probe, cable, transistor | 20 | 45 | 90 |
| *Tests 7–9 only:* geared arm motor without electronics | 90 | 220 | 330 |
| *Tests 7–9 only:* 0.3 m arm, stops, larger guard, 1 kg weight, 20 kg cell | 50 | 100 | 190 |

Sources are in [`plan.json`](../../independent/commercial/measurement/plan.json). No product was checked for stock or fit. **Use the same drive throughout.** The software refuses to combine two.

## Can the software be trusted?

An outside review broke the first version. Its rule could say "Buy" for a drive that failed the force job. Each valid failure is now [a small test](../../independent/commercial/tests/test_measurement_attacks.py). All of this is **our simulation**.

| Check | Result |
|---|---|
| Clearly good or bad case at the planned size | Right verdict in 84–100% of sessions, never the opposite |
| Case exactly on a limit | Wrongly passed in at most 6% of sessions, wrongly failed in up to 16% |
| Touch, exactly on the limit, with both looks | Wrongly passed 3.3%, by exact calculation |
| Planted recording faults | 102 of 102 refused for the right reason. We chose these faults, so this is not proof against others |
| Gear friction from moteus firmware on the simulated bench | Torque per ampere 2% low, total friction 2% high |

**Mistakes it still cannot see:**

- A drive that misreports its own current by 10%, or an arm length 10% wrong
- Drive wander during friction that the noise test did not catch
- A note that says something untrue, such as "halted by debugger"
- Real noise that continues just past the fastest reporting rate, if you skip the every-step stream
- A recording that nobody scored or logged

## Review points we did not take in full

- **An energy limit for the supply cut.** We report energy fed after the cut, but judge only time. No requirement gives an energy figure, and inventing one would look firmer than it is.
- **A drive swap or separate current meter for friction.** It is advice, not a requirement, because friction can no longer affect the decision.
- **Keeping protection open whatever the results say.** We agree until a frozen-processor test exists, so we added one. If it passes, the reason closes for this joint only.
- **Noise as the first purchase.** It is still the cheapest start. It no longer ranks first, because it rarely changes the decision.

## What this plan cannot settle

- **Other units.** After two good drives, up to 78% of all units could still be bad at 95% confidence.
- **Higher voltage.** Noise, returned energy and stopping all change with voltage. Nothing here runs near 48 V.
- **Heavy joints, 48 joints together, people nearby, or lifetime.**

## Recording format and rehearsal

One CSV file per test. Notes come first, then column names with units, then numbers. [`fmt.py`](../../independent/commercial/measurement/fmt.py) lists them. The program that records from a real drive is **not written**.

```
# bench_csv: 1
# test: latency
# date_utc: 2027-01-10T14:00Z
# drive: moteus-n1 firmware-version
# unit_id: serial-number
# synthetic: no
# bus_v: 24
# look: 1
# period_s: 0.02
# computer_load: full
rep,kind,sent_s,seen_s,step_a,i_seen_a
0,command,5.000412,5.001290,1,0.93
```

From `independent/commercial`:

```
bin/light python3 -B -m measurement.synth build/rehearsal              # made-up recordings, marked SYNTHETIC
bin/light python3 -B -m measurement.score build/rehearsal/*.csv
bin/light python3 -B -m measurement.faults                             # planted faults
bin/light python3 -B -m measurement.power touch                        # error rates, one test at a time
bin/light python3 -B -m measurement.plan                               # order, cost and what can change the call
bin/light python3 -B -m unittest tests.test_measurement tests.test_measurement_attacks tests.test_measurement_faults
```

Stored results: [`power.json`](../../independent/commercial/measurement/power.json), [`faults.json`](../../independent/commercial/measurement/faults.json), [`order.json`](../../independent/commercial/measurement/order.json), [`from_bench.json`](../../independent/commercial/measurement/from_bench.json).

**Sources.** Project inputs are pinned at `b4a9646` (tasks, motors) and `e77d0b5` (current limits, drive prices). moteus is pinned at `dfd74db`, read and not run: calibration `docs/guides/calibration.md:22-44`; polarity, soldering and returned energy `docs/guides/electrical-setup.md`; timeout `fw/bldc_servo_control.h:1805-1809` and `fw/bldc_servo_structs.h:644-653`; torque through position mode `docs/guides/control-modes.md:168-186`; idle command `docs/protocol/diagnostic.md`; every-step stream `fw/bldc_servo.cc:1116-1170`; temperature limits `fw/bldc_servo_structs.h:539-545`; noise `fw/test/simulation_fixture.h:194-201`. Motor figures for the force example are from `bench/motors.json`.
