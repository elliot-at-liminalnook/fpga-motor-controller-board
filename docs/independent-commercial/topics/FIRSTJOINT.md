# The c1 noise test and the first joint are ready to rehearse. One recording is not enough to change resistors

**One command turns a c1 recording into "fine as is", "change resistors" or "unclear".** Our first version was easy to fool. A reviewer laid ordinary disturbances, such as a fan or a bad contact, over quiet made-up boards. It answered a firm, wrong "change resistors" in 48 of 105 sessions.

**We repaired the rule, and it needed two repairs.** Recipes written after the first repair still fooled it in 2 of 144 sessions. After the second it was wrong in 0 of 224 new sessions. All these disturbances are made up, by people who knew the rule. A real bench may hold one that nobody thought of.

**So "change resistors" now needs a second recording that agrees:** in another place, with other wires, on a small sealed 12 V battery with a fuse. The program says so and compares the two. **"Fine" or "unclear" needs no battery.**

**This page's program gives the only verdict on a c1.** Until 2026-12-22 an older program gave a second one, and it could print FAIL for a c1 that is quiet enough. It now says NOT JUDGED HERE.

**What to expect: "fine as is" only if the c1's slow noise is small.** [Our estimate](QUIETFW.md) is 14 to 48 mA per reading, and nobody knows how much of it is slow. By hand, and confirmed in simulation, for the default mix of finger jobs:

| Fast noise | "Fine" only if slow noise is below |
|---:|---:|
| 14 mA | about 5 mA |
| 20 mA | about 4 mA |
| 26 mA | about 1.3 mA |
| 27 mA or more | never |

Otherwise expect "unclear". Noise that is purely fast would have to pass about 78 mA before the answer is "change resistors".

**If you need one-gram force steps, do not expect "fine" at all.** Their limit is 2.7 mA. At our lowest estimate, 14 mA, fast noise alone already counts as 2.8 mA (14 ÷ 5). The program judges the mix unless you add `--job gram` or `--job grip`.

**The first joint's behaviour is predicted and written down, with a checksum. But it is for a gear you cannot buy.** Name your exact motor and gear and make a new prediction **before you order**. After that the key step is: measure the gear first, then let the simulator predict the contact tests. A wide guess made today cannot be proved wrong.

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: the arm rests on its lower stop, supply off, and the meter reads close to 0 V. **With the power off nothing holds a raised arm: it falls.** No stop described here is certified, and none protects people.

Nothing here was measured on hardware. Written 2026-12-22 08:22 UTC. Corrected after review 2026-12-22 10:27 UTC, and on 2026-12-23 ([list](#review-objections)).

## Terms

- **Code**: one step of the drive's current reading. On a c1 it is 20 mA at gain 20 and 10 mA at gain 40.
- **Gain** (`csa_gain`): how much the drive magnifies the current signal before reading it.
- **Slow and fast noise**: below and above 300 changes a second. A finger feels slow noise much more.
- **Torque axis**: the part of the three phase currents that makes torque. Noise shared by all three phases cancels there.
- **Play**: how far the output moves before the gear teeth touch. Angles are in mrad; 17 mrad is 1 degree.

## How the noise verdict is made

1. Record all three phases at the same moment, 30,000 times a second: five runs of 20 s at gain 20, then at gain 40.
2. Refuse dead, clipped, copied, broken or incomplete recordings.
3. Convert to the torque axis, at its worst motor angle. Split at 300 Hz.
4. Combine: **√(slow² + (fast ÷ 9.7)²)** from [Shake](SHAKE.md), and again with 5 in place of 9.7, which is what [Showdown](SHOWDOWN.md) implies. Both must agree.
5. Compare with Showdown's limits, using the range over the five runs.
6. Repeat without steady tones, without drift, and without anything that stands out of a smooth noise curve from 0.1 Hz to 15 kHz. If the answer changes, it is "unclear" and names the cause.
7. Check the shape. Noise of electronics spreads like a bell curve. A contact that jumps between two levels, a tone or a rain of spikes does not. Then a "change" becomes "unclear".
8. A "change" stands only when a second recording gives it too.

| Job | Fine below | Change above |
|---|---:|---:|
| Mix of ten finger jobs (default) | 5.4 mA | 8.0 mA |
| Holding a grip | 8.9 mA | 12.5 mA |
| One-gram force steps | 2.7 mA | 5.4 mA |

*Slow noise per phase, RMS, measured below 300 Hz. These are Showdown's simulated limits times 0.89, because 11% of its noise lay above 300 Hz.*

"Change resistors" is short for **a revised c1 board, not a soldering job**. With 20 mΩ resistors that board also needs, per phase, a 10 Ω resistor in each amplifier pin and two small diodes there **and a 10 A power diode from ground to the motor terminal**. Without the power diode, a shorted motor lead took the driver chip past its limits in 5 of 36 simulated cases. Nobody has shown that the transistors survive a short ([Short](SHORT.md)). **Do not follow the program's last line here:** `noise.py` still prints the older recipe, without the power diode and "on a spare board". The program also prints whether a revised finger board would pay, by the table in [Shake](SHAKE.md): never if gentle fingertips are worth $50,000 or less to you, and above 11.5 mA at $100,000 for the mix of jobs. That counts your design time as a cost. *Corrected on 2026-12-22:* it still printed older, withdrawn limits. A test now compares the two.

## How often it is wrong (our simulation)

Today's rule, one recording each:

| Made-up board | Sessions | Right | Unclear, though the board is clear | Wrong |
|---|---:|---:|---:|---:|
| Clean: quiet, noisy, near a limit, uneven | 215 | 212 | 3 | 0 |
| Noise shared by all phases | 50 | 50 | 0 | 0 |
| Mains hum | 50 | 23 | 27 | 0 |
| Another steady tone | 50 | 20 | 30 | 0 |
| Loose wire | 50 | 13 | 37 | 0 |
| Warming up | 50 | 46 | 4 | 0 |
| One amplifier dead, its converter alive | 50 | 28 | 22 | 0 |
| Clipped or constant channel (must be refused) | 24 | 24 | 0 | 0 |
| **Disturbances the first version did not know** | | | | |
| The five kinds that fooled the first version | 80 | 35 | 45 | 0 |
| Six written after the first repair | 96 | 27 | 69 | 0 |
| Three written after the second repair | 48 | 19 | 29 | 0 |

**What the first 539 sessions can show.** Only 442 of them have a clear right answer. In the others a wrong firm answer was impossible, so they do not count. At 95% confidence:

- a quiet board is called noisy in fewer than 1 in 71 sessions, and a noisy one quiet in fewer than 1 in 76;
- for any single kind of disturbance, with 25 sessions, only "fewer than 11%" can be said.

The last three rows hold 112 quiet boards. None was called noisy, which only shows "fewer than 1 in 37". The repairs can turn a firm answer into "unclear", never the other way round.

**These figures describe our recipes, not a bench.** Two things that fooled earlier versions show why:

- **A wide rumble around 12 Hz.** The foot of such a hump looks like slow noise. The rule now answers "unclear" whenever more than a third of the noise power sits in a hump.
- **A bad contact that is closed a fifth of the time.** One measure of shape happens to be zero there. The rule now uses two.
- **One hole must remain.** A rumble that is widest at its lowest pitch looks exactly like real slow noise. Only a recording in another place can tell.

The recorder also ran against the **maker's real firmware in our processor model** (vendor code executed). Every reading we fed in came out, in the right step, at both gains. At the factory serial speed over half the bytes were lost, and the program refused the recording.

## Where this differs from earlier reports

- **[MEASURE](../MEASURE.md) test 4 is stricter.** It allows a finger 1 mA between 10 and 100 Hz, which is Revision E's target. In our trial, 26 mA of fast noise is "fine" here and 1.6 mA in that band, over the target. What counts for a c1 is whether fingers do worse, so **only this page's verdict counts**. `noise.py --csv` writes MEASURE's format if you want its numbers. Zero and drift are not meaningful from raw codes.
- **Shake's formula counts even noise twice** if used as written: once as slow, once as fast. That reads 1.7 times too high. We count it once.
- **Shake says fast noise matters 9.7 times less, Showdown about 5 times.** We did not settle this. Between them the answer is "unclear".

## The first joint: predictions

The joint is openstack's `knee1`: moteus n1, mj5208 motor, 9:1 planetary gear, and the leg in its robot file. Another motor, gear or leg needs a new prediction.

**This gear is not a product.** Its friction comes from one bought actuator, the AK80-9. Its stiffness is borrowed from a cable stage, and its play is our assumption ([`joints.json`](../../../independent/commercial/bench/joints.json)). So whatever you buy needs its own prediction, **made and saved in Git before you order**. That is not one command yet. The motor and gear in the robot file `knee1`, and the ranges at the top of [`predict.py`](../../../independent/commercial/studies/firstjoint/predict.py), must change first. It is also not a motor of the planned robot: those are larger.

| | Low | Likely | High | Basis |
|---|---:|---:|---:|---|
| Friction, holding 2.4 N·m | 0.37 | 0.64 | 1.96 N·m | published spread |
| Play | 2 | 5.8 | 45 mrad | published spread |
| Gear stiffness | 200 | 1,614 | 22,000 N·m/rad | published spread |
| Step: RMS error | 3.1 | 5.3 | 33 mrad | our simulation |
| Step: largest error | 7.5 | 11 | 65 mrad | our simulation |
| Touch: steady push | 0 | 9.3 | 12.9 N | our simulation |
| Touch: peak push | 0 | 32 | 56 N | our simulation |
| Gentle touch: steady push | 0 | 2.8 | 5.1 N | our simulation |
| Gentle touch: peak push | 0 | 25 | 44 N | our simulation |
| Winding warming, 10 A peak held still | 15 | 33 | 72 °C | estimate, weak |
| Reset pin to no motor current | 21 | 33 | 79 µs | our simulation, by hand |

Simulated ranges hold the middle 95% of 150 made-up joints. Zero push means so much play or friction that the heel never reaches the pad.

**The checksum** is this number (SHA-256), also written into a test:

`92a8714ca10fd078d5eca1a62c70ec22f26ddab53ecd432bef5677932c0e8405`

The scoring program refuses an edited prediction, another prediction, a recording dated earlier, a changed recording or another joint. It calls anything not from hardware "practice". Until this review it read only one date for the whole file, and accepted a recording dated 2020. Now every recording needs its own date.

**This shows that the prediction was not changed. It does not prove when it was made.** Dates inside the files are typed by hand. This prediction has been in Git since 2026-12-22 (commit `1d1aaf9c`, branch `independent-commercial`), so a later change would show. It is still for a gear you cannot buy. **To make a real lock, commit the prediction for your exact motor and gear before you order them.** Giving the number to someone else also works.

### What would prove the simulation wrong

Measure friction, play, stiffness, torque per amp and the pad. Run `predict narrow`. Write its number down **before** the step and touch tests. With the likely gear, measured as well as our fitting program promises:

| Test | Must fall in | If not, the owner changes |
|---|---|---|
| Step, RMS error | 2.5–8.3 mrad | Drive loop or friction law. Distrust simulated tracking |
| Touch, steady push | 7.1–11.4 N | Play and friction at standstill |
| Touch, peak push | 20–44 N | Contact law. Distrust every simulated impact and grip |
| Gentle touch | about 2–4 N steady | Friction law. **Every simulated gentle-force result, and with it the case for quieter current sensing** |
| Second heat test, at a current where room temperature plus the predicted rise stays under 70 °C (about 11 A for the likely motor in a 25 °C room) | within 15% of the value the first test gives | Cooling model. Size motors from measured holds only |
| Reset stop | under 1,000 µs | The stop plan. Do not rely on the reset pin |

A blind value outside its range means our **inputs** were wrong. Fix the gear numbers and repeat.

**What these tests would miss.** We drew 24 joints from the published spread, "measured" each with a realistic error, and planted one mistake at a time:

| Planted mistake | Noticed, of 24 joints |
|---|---:|
| None (false alarms) | 0 |
| Friction three times too high | 15 |
| Friction 1.7 times too high | 7 |
| Friction half as high | 2 |
| Play three times too large | 15 |
| Gear a fifth as stiff | 11 |
| Pad three times as stiff | 14 |
| Torque 20% low | 7 |
| Rotor twice as heavy | 2 |

- **A joint that survives may still have its friction wrong by a factor of two.** Our first report said the gentle touch "catches" threefold friction. That was one joint with likely values. A reviewer's 38 other joints gave 29.
- **So surviving is weak support for the simulated gentle-force results,** and for any case for or against quieter current sensing built on them.
- Check torque directly, with a known weight.
- The step test was narrow enough to use on only half the joints.

## Checklist for a beginner, in order

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: the arm rests on its lower stop, supply off, and the meter reads close to 0 V. **With the power off nothing holds a raised arm: it falls.** No stop described here is certified, and none protects people.

**Limits that always hold: 12 V for the noise test, never above 24 V. The supply switch within your reach and outside the joint's. Never plug or unplug live. Never leave it powered alone.** Read the [full safety steps](../MEASURE.md#safety-steps-before-any-motor-turns) first.

**A. Noise test: $298, 12 hours, no motor**

| Step | Should look like | Stop if |
|---|---|---|
| 1. Rehearse on the computer: `independent/commercial/studies/starter/try c1` from the top folder. Then `try c1 --slow 15` and `try c1 --slow 7` | Fine, change, unclear, in that order, on made-up recordings | Any error |
| 2. Insulate the three motor terminals. Check plus and minus three times | Meter shows no short from plus to minus | Any doubt: there is **no reverse protection** |
| 3. Supply 12 V, limit 0.1 A, 5 A fuse. Connect, then switch on | About 12 V, small steady current | It hits the limit, warms, smells |
| 4. Off. Connect CAN and the 3.3 V serial adapter: ground, and its receive wire to aux2 pin C. On | Drive answers, mode 0, fault 0 | Any fault. Never use a 5 V adapter |
| 5. Wait 15 minutes. Record: 10 runs of 20 s | 10 files of about 4.2 MB, supply reading 12 V | The program stops itself. Find out why first |
| 6. Read the verdict, from the program on this page only | One of the three words below | The recording is refused: find out why |

- **Fine as is:** stop recording and keep the board. Go to B.
- **Unclear, which is quite likely:** fix the cause it names and record once more **on the bench supply**. Still unclear? Stop. Only a real gentle-touch test can then decide. Do not repeat until you like the answer.
- **Change resistors:** record once more, by the rules just below. **Only two that agree count.** Even then order nothing yet. Have a second board recorded, because one board proves little.

### The second recording, on a battery

**Do this only after a "change resistors".** Its purpose is to take away the mains supply, the room and the wires as causes. No motor is connected. The battery, fuse holder, connector and charger are not in the $298.

1. **Use a small sealed 12 V battery. Never a bare lithium pack.** A battery has no current limit, so a short can melt wires and start a fire.
2. **Put the same 5 A fuse right at the plus terminal,** before any other wire. Insulate both terminals. Keep tools and rings away.
3. **Check plus and minus three times with the meter.** The drive has no protection against swapped wires, and here nothing limits the damage but the fuse.
4. **Do not just plug it in.** The maker warns that joining a drive to a live battery causes a very large rush of current that may damage it (`vendor/moteus/docs/guides/electrical-setup.md:67-78`). A bench supply starts softly, a battery does not. The maker names a connector with a built-in resistor, the XT90-S, and it must be the **last** thing you connect. If you have not done this before, ask someone who has, or leave the second recording out and treat the answer as "unclear".
5. **Another room, other wires,** and the computer on its own battery if it is a laptop.
6. **Type the words for a battery,** shown under [Commands](#commands). Then compare the two with `--second`. If they differ, the answer is "unclear". It is also "unclear" if both were made on a bench supply.
7. **Afterwards take the battery off first** and charge it with a charger made for its type.

**B. First joint: about $1,490 and 97 hours from nothing. After part A, about $1,260 and 85 to 90 hours more.** The c1 is not reused here, because the prediction is for an n1.

| Step | Should look like | Stop if |
|---|---|---|
| 7. **Before you order:** write down the exact motor and gear. Make the prediction for them and commit it in Git. Then run `score check` with its number | "unchanged", and a commit older than the order | "REFUSED", or the parts are not the ones predicted |
| 8. Fit guard, diode, capacitor, discharge resistor. Set `servo.timeout_mode` 0 and a low current limit | `measurement.before` accepts your numbers | It refuses |
| 9. Calibrate the bare motor, lever off, guard on, everyone out of reach | Spins both ways, then stops | Grinding, heat, fault |
| 10. Tiny torque, then pull the data cable at the computer's end, out of the joint's reach. Try the supply switch | Torque ends about 0.1 s later | It does not. **Go no further** |
| 11. **Not alone.** Have someone with you who has used a debug probe on a motor drive. **First, unpowered,** check with a meter that debug pin 2 is not ground. Then clamp the joint. Reset-pin test, small current | Current gone well within 1,000 µs | No helper. Pin 2 is ground. Slower, or any restart |
| 12. Measure friction, play, stiffness and torque with a second sensor and known weights, then the pad. Change weights with the supply off and the arm on its lower stop | Inside the table above | Slipping, or drive and sensor disagree |
| 13. Run `predict narrow` ([how](#files-for-steps-8-13-15-and-16)). Write down its number and the date | Ranges like the second table | "cannot tell": measure more finely |
| 14. Step, then gentle touch, then touch | A smooth 0.45 s move; pushes as predicted | Buzzing, any fault, push over 100 N |
| 15. Winding thermometer on, nobody in reach. Run `measurement.before` again with the higher current limit. Hold 10 A until the heat levels off. Then choose a second current. **`predict narrow` prints the rise above the air, not the temperature:** add your room temperature and keep the sum under 70 °C. For the likely motor in a 25 °C room that is about 11 A. 12 A would reach about 75 °C and 14 A about 98 °C | Slow, flattening rise | Winding 80 °C (our choice), or drive board 50 °C (where the maker's code starts to cut torque) |
| 16. Run `score judge`, twice ([how](#files-for-steps-8-13-15-and-16)) | A verdict and one line per test | |

**After any reset, treat the position as lost.** The drive forgets which turn it is on and can drive three full turns ([Resetstop](RESETSTOP.md)). Switch the supply off, take the load off and start again. Never use the `d raw` command with a motor attached.

**The helper of step 11 is not in our price or hours.** No helper, no reset-pin test: the other steps can still be done, but then nothing shows that a frozen drive can be stopped.

## Commands

From `independent/commercial`. Only the last block needs hardware.

**The first block works after the one-time set-up** ([Starter](STARTER.md#set-up-once)):

```
studies/starter/try c1                                                             # the rehearsal of step 1
bin/light python3 -B -m studies.firstjoint.noise SESSION_FOLDER                    # a real recording. After "change" add: --second OTHER_FOLDER
bin/light python3 -B -m studies.firstjoint.score check 92a8714ca10fd078d5eca1a62c70ec22f26ddab53ecd432bef5677932c0e8405
studies/firstjoint/rates.sh ; studies/firstjoint/fooled.sh ; studies/firstjoint/power.sh      # repeat our tables, about 15, 10 and 10 min
studies/firstjoint/predict.sh                                                      # makes a NEW prediction, see below
bin/light python3 -B -m studies.firstjoint.power                                   # the planted errors on one likely joint
bin/light python3 -B -m studies.firstjoint.expect                                  # what the c1 estimates would give; add  slow  for the slow part
```

**A longer rehearsal, optional.** It runs the recorder against the maker's own firmware in a model of its processor. That model needs about 6 GB and is not part of the set-up ([how](../../../independent/commercial/emulator/README.md)). Without it, both commands say so and stop.

```
studies/firstjoint/probe/build.sh                                                  # once, about a minute
bin/light python3 -B -m studies.firstjoint.record rehearse /tmp/try quiet          # also: noisy shared dead clipped
bin/light python3 -B -m studies.firstjoint.noise /tmp/try
```

**With hardware.** The last words must be typed exactly, and only if they are true. The first line is for the bench supply, the second for the battery:

```
python3 -B -c "from studies.firstjoint import record as r; r.hardware('noise-1', 'BOARD-SERIAL', CAN_PORT, SERIAL_PORT, 'no motor, terminals insulated, 12 V, current limit set')"
python3 -B -c "from studies.firstjoint import record as r; r.hardware('noise-2', 'BOARD-SERIAL', CAN_PORT, SERIAL_PORT, 'no motor, terminals insulated, sealed 12 V battery, 5 A fuse at plus')"
```

### Files for steps 8, 13, 15 and 16

**Steps 8 and 15:** `measurement.before` is the line under "Run this before each new setup" in [Measure](../MEASURE.md#safety-steps-before-any-motor-turns), with your own numbers.

```
bin/light python3 -B -m studies.firstjoint.predict narrow BENCH.json NARROW.json                              # step 13, about a minute. Prints SECOND_NUMBER
bin/light python3 -B -m studies.firstjoint.score judge BENCH.json FIRST_NUMBER NARROW.json SECOND_NUMBER      # step 16. FIRST_NUMBER is the one of step 7
```

**You write BENCH.json yourself, and we have no filled-in example yet.** Every measured value is a list: value, lowest possible, highest possible.

- **For `narrow`:** `gear`, with all seven names from `SPREAD` at the top of [`predict.py`](../../../independent/commercial/studies/firstjoint/predict.py). No step here measures the rotor's inertia, so give `rotor_share` the range printed there.
- **For `judge`:** the fields listed at the top of [`score.py`](../../../independent/commercial/studies/firstjoint/score.py). Each value names the recording it came from, with that file's date and SHA-256 checksum. `joint` repeats the text in `predictions.json` word for word.
- **The heat test needs its own second pair of files.** After the first hold, add `heat_1` (amperes, then the **rise above the air**, not the thermometer reading) and `heat_2_amps`, and run `narrow` into a new file. Judge the heat with that file and everything else with the first one. We tried it: with one file for both, the program refuses the step and touch recordings, because they are older than the second prediction. Heat values in `judge` are rises too.

Results are in [`rates.json`](../../../independent/commercial/studies/firstjoint/rates.json), [`fooled.json`](../../../independent/commercial/studies/firstjoint/fooled.json), [`expect.json`](../../../independent/commercial/studies/firstjoint/expect.json) (what the c1 estimates would give), [`predictions.json`](../../../independent/commercial/studies/firstjoint/predictions.json) [`power.json`](../../../independent/commercial/studies/firstjoint/power.json) and [`detect.json`](../../../independent/commercial/studies/firstjoint/detect.json). `predict.sh` makes a **new** prediction with a new number. Do that if the robot file or simulator changes, and only before recording.

## Review objections

An independent reviewer checked this page. All five objections were right. On 2026-12-22 a second reader followed it as a beginner. Those points are the next five rows. The last five came from an independent reader on 2026-12-23.

| Objection | What we did |
|---|---|
| The verdict is easy to fool: 48 of 105 sessions | Confirmed with all five kinds. Rule repaired twice, second recording required, seven cases kept as tests |
| "Fewer than 1 in 180" counted sessions that could not be wrong | Confirmed. Now given per direction, on clear boards only |
| The forecast assumed no slow noise at all | Confirmed, and tighter than the reviewer thought at 26 mA: 1.3 mA, not 2 to 3. Table added |
| The lock believed one hand-typed date | Confirmed and fixed. It is now called a checksum |
| "Catches it" was shown on one joint | Confirmed. Rates over 24 joints given |
| The second recording asked for a battery, not a sealed and fused one, and gave no warning | Right. Only after a "change", with rules |
| Two programs disagreed about the same quiet c1 | Right. Reproduced, one verdict now, kept as a test |
| The reset-pin step dropped the helper and the meter check | Right. Both are back |
| The first step failed in a clean copy | Right. Step 1 is now one that works after the set-up |
| The program printed withdrawn money limits | Right. Corrected and compared with Shake by a test |
| "Change resistors" read like a soldering job and left out the power diode | Right. Corrected here. The program's own last line is still wrong |
| The second heat current mixed up rise and temperature | Right. 12 A would reach about 75 °C in a 25 °C room. Now 11 A |
| The forecast table did not say that it holds only for the mix of jobs | Right. One-gram steps cannot come out "fine" at our estimates |
| "None of these files is committed" | No longer true. Commit named |
| Steps 8, 13, 15 and 16 named programs without showing how to run them | Right. Section added. Trying it showed that the heat test needs its own files |

## What this does not show

- **That a real c1 is quiet.** No c1 was recorded, and one board would not speak for others.
- **That the hardware path works.** Its commands ran against the maker's firmware and its serial side against a pretend port. No real adapter, cable or drive was used.
- **That your serial adapter keeps up.** The drive's real speed is 1.2% above the 3,000,000 asked for. We did not check any adapter's data sheet.
- **That the limits are right.** They come from simulated fingers. The program cannot repair a wrong limit.
- **Noise with a motor running.** Switching a loaded motor may add noise that this test cannot see.
- **Every way to be fooled.** The table lists only what we and a reviewer thought of. Three equally dead amplifiers look like a very quiet board. So does a board whose resistors were already changed. Check the first by seeing the drive read a known current in step 12.
- **That surviving proves the simulator.** It would have passed a few tests, on one joint, and these tests miss many errors.
