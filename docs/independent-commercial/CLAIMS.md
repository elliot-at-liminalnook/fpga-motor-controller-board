# The project's own evidence does not yet require a custom motor controller

**Revisions A–E never show an open bought drive losing a force, position or task result to a custom controller.** They never ran a bought drive's real firmware on the same manipulation task either. So custom hardware is "not shown to be needed". It is not "shown to be unnecessary".

"Open bought drive" means one with open firmware and an encoder on the motor shaft, such as moteus. Closed bus servos are not covered by this claim, because they did lose contact tasks ([section 7](#7-precision-sensors-buy-an-ordinary-force-sensor-before-a-better-encoder)).

**We have since run that comparison ourselves, in simulation.** Real moteus and VESC control code matched Revision E on arm, leg and wheel jobs. On fine fingertip force Revision E did better in one study ([tasks](TASKS.md)). With better settings the two tied, unless the bought drive has more than about 6 to 8 mA of slow current noise per phase. That compares it with a Revision E assumed to have 3 mA ([showdown](topics/SHOWDOWN.md)). Neither noise has been measured. The ledger below covers only the project's own notes.

- **Against custom.** Swapping the processor for programmable logic changed 0 of 48 lift verdicts. Seven current-measurement models gave the same pass or fail in all 36 rapid-force combinations.
- **For custom.** A 60 kHz control loop passed 958 of 1,008 motor-torque tests, against 704 for the stable 20 kHz loop. With gear friction removed, one force error was 0.312 gf on programmable logic and 1.00 gf on an Arm processor. Coarse rounding in the Arm path's current sensor is part of the cause ([smooth finger](topics/SMOOTHFINGER.md)). Neither test included a bought drive.
- **Cost.** Custom saves $1,678 per robot only if each bought drive needs a $158.41 adapter, which is an assumed price. The two cost the same at about $88 per adapter.

Three needs survive:

1. **A stop that works when the drive's own processor has failed**, and that stops every joint of a limb together. No published moteus connector reaches the gate controls, the signals that switch the power transistors. The reset pin may do the job indirectly ([cut-off study](VETO.md)). Cutting the supply is a different and weaker function. Neither has been bench tested.
2. **A force sensor near the contact.** Its reading may arrive a few milliseconds late.
3. **The motor-angle loop on the drive itself**, using angle data less than about 0.4 ms old. A loop through the robot computer is too slow. In our later simulation, moteus did this on arms, legs and wheels.

## How to read this ledger

Project files are quoted from commit `b4a9646`. Results marked † exist only at the later commit `e77d0b5`. All project evidence is **our simulation** or **estimate**. Nobody has measured any of this on hardware. The joints called P (finger), arm and H (heavy) are synthetic examples from `revb/profiles.json`.

- **Physical outcome** means a simulated force, position or completed task.
- **Electrical proxy** means a current, a voltage or a torque calculated from current.
- Currents are peak phase amperes unless marked otherwise. A gram-force (gf) is 0.0098 N.
- Vendor source was read, not run. moteus is `dfd74db`, VESC is `87253a9` and ODrive is `3a2e4dd`. That ODrive source covers the old v3 board only. S1 and Pro firmware is not in it.

## Nine assumptions, and what supports each

| Assumption | Best project evidence for it | Best project evidence against it | Evidence reaches a physical outcome? | Status |
|---|---|---|---|---|
| FPGA (programmable logic) | 0.312 against 1.00 gf with gear friction removed, partly explained since | 0 of 48 lifts changed. $40.25 more per motor | Yes, mostly against | Unsupported with a gearbox. Open without friction |
| Custom power stage | Modeled x1 misses a 60 A, 200 ms burst at 8:1 gearing. A stressed lift needs 11.25:1 | The burst passes at 8.5:1 in the nominal case. The custom stage also heats quickly at 60 A | No, thermal and power model | More gearing clears the base case. Long and fast cases are open |
| Milliampere current sensing | Mean current wrong by 193 mA in one 50 mA case | Quieter sensing rescued 0 of 7 failed force trials | Yes, against | Unsupported on geared joints |
| 40–100 kHz switching | 60 kHz updates passed 958 of 1,008 torque tests, against 704 at 20 kHz † | Brushed finger passes 63 of 96 at both 20 and 80 kHz | Yes, against, brushed motor only | Open, with an electrical benefit under sudden motion |
| One processor per actuator | Contains one failure. Cheaper than paired FPGA | Stopping one joint alone let the hand move 133.42 mm | Yes, for stopping joints together | Common in bought drives. A shared stop is needed with any drive |
| Custom protocol or gateway | Damping through a delayed 1 kHz host was unstable in 92 of 98 cases | Unstable in 0 of 98 with damping on the drive. moteus damps on board | Yes, for local damping | Local damping needed, custom protocol not shown |
| Precision sensors | Pad force sensing beats current sensing | 10-, 12- and 14-bit encoders all scored 104 of 192 on seven jobs | Yes, both ways | Ordinary force sensor needed, read at 2 kHz or faster |
| Two encoders | One undetected motor turn moved the hand 136 mm | Cannot measure torque: 3.56 N·m uncertainty | Yes, for position | Needed on some joints, and moteus supports it |
| Independent hardware stop | No moteus connector reaches the gate controls directly. A 1 µs gate stop held a frozen-clock peak to 38.01 A, against 74.38 A | The reset pin may already stop the drive. The project's first checker rejected normal motion. The newest stopped 8 of 704 healthy runs, all at start-up † | Partly | Strongest surviving reason |

## The arithmetic checks out

I recomputed 21 of the project's numbers without using its code. All agree within the stated tolerance.

| Number | Project | Recomputed | Tolerance | What it means |
|---|---:|---:|---:|---|
| Custom H current step | 48.83 mA | 48.83 mA | 0.1% | 3.3 V ÷ (4096 × 0.5 mΩ × 50 × 0.66) |
| moteus x1 current step | 80.57 mA | 80.57 mA | 0.1% | Only 1.65 times coarser |
| moteus c1 current step | 20.14 mA | 20.14 mA | 0.1% | Finer than custom H, 4 times coarser than custom P (4.88 mA) |
| CAN FD ask and reply, one axis | 215.2 µs | 217.6 µs | 2% | My count uses worst-case bit stuffing |
| Saving, $11,591 less $9,913 | $1,678 | $1,678 | 0.1% | One 24-motor robot |
| Adapter price at which costs tie | $88.49 and $88.80 | $88.49 and $88.80 | 0.2% | Two notes price different baskets. Say about $88 |
| Robots to repay $100,000 | 57 | 57 | Exact | Margin is only $434 or $5, so say roughly 60. Assumes x1 drives on the arms and a fan charged only to the bought side. With r4.11 arms and equal cooling it is 120 |
| H power, 60 A at 12 rad/s | 671.4 W | 671.4 W | 0.2% | 460.8 W motor shaft and 210.6 W winding heat |
| Torque uncertainty from two encoders | 3.56 N·m | 3.56 N·m | 1% | Half a count on each |

The table shows the main ones, and the script prints all 21. I also recounted the lift, rapid-force, finger-job, 60 kHz torque, stressed-gear and 72 A results from the raw rows. Matching arithmetic does not validate the inputs. The prices, friction and motor values remain assumptions.

## 1. FPGA: no benefit found with a gearbox, one open result without friction

- **Reason given.** Precise parallel timing if individual processors cannot keep up (`docs/rev-c/DECISION.md`).
- **For.** The logic fits. It needs 36 MHz and reached at least 57.63 MHz (`COMPUTE.md`). That shows feasibility, not need.
- **For, physical.** With gear friction set to zero, the FPGA path followed a small 50 Hz force with 0.312 gf RMS error and the Arm path with 1.00 gf (`force/CLAMP.md`). This is the only Arm-against-FPGA force difference we found. The two paths also differ in current sensing, arithmetic and pulse generation. Our later study removed the rounding from the Arm path's current reading, and its error fell to 0.27 gf. The same rounding barely hurt the FPGA path, so rounding is needed but is not the whole cause ([smooth finger](topics/SMOOTHFINGER.md)). On a different, moving finger, both reached 0.106 gf after calibration (`force/COMMON.md`).
- **Against, physical.** "None of the 48 lift verdicts changed" (`force/CLOCK.md`). The largest force difference between processors was 0.00183 gf. Refining the simulation moved one result by 0.00197 gf (`force/COMMON.md`), so the difference is below numerical resolution. On the heavy joint, changing the load added 71.53 percentage points of error and changing the processor added 0.31 (`rev-e/HISTORY.md`).
- **Cost.** $40.25 more per motor at one robot and $35.52 at 100 (`SHORTLIST.md`, estimate).
- **Vendors.** moteus runs position and current loops at the switching rate, by default up to 30 kHz, on a microcontroller (`moteus/docs/reference/theory.md`, documented by vendor).
- **Settling experiment.** Run the ten tasks, and the friction-free finger, with a real vendor loop and an ideal zero-latency loop on the same plant. If the ideal loop gains nothing, no FPGA can.

## 2. Custom power stage: more gearing clears the base case, not every case

- **Reason given.** 30 A holding and 60 A bursts (requirement ELE1), an exposed stop input and better sensing.
- **For, model only.** At 37.8 V, 15 kHz, 40 °C air and a 12 V fan, the x1 at 8:1 is cut back to 48.98 A during a 200 ms, 60 A request (`rev-e/REDUCTION.md`). At 42 V and 17 kHz it ends at 38.81 A (`BUYER-RATES.md`). Both start from a warm 30 A hold at the worst stationary angle.
- **Our later studies.** In the expected case an x1 at 8:1 [passes this burst](topics/THERMAL.md). 8.5:1 clears the drive's heat only. For the motor too, [Package](topics/PACKAGE.md) works with 14:1. No such gear was found for sale, so [start at 15:1](topics/LEGRATIO.md).
- **Against, model only.** At 37.8 V, the same 34.56 N·m needs 56.47 A at 8.5:1 and passes at 124.34 °C. That is only 0.66 °C below the study's 125 °C screen. With a weaker motor and gear, the first ratio to pass was 10.75:1 (`rev-e/REDUCTION.md`). At 12:1 it needs 40 A and keeps 34.20 K of margin (`REPEAT-HEAT.md`).
- **Lifting while accelerating needs more.** The first ratio to pass is 8.75:1 nominally and **11.25:1** under combined stress, with 59.33 A of the 60 A budget used. That assumes the rotor was 10% of the joint's inertia. At 30% it becomes 12.5:1.
- **Two cases stay open.** Holding the stressed acceleration current for 2 s passed only at 14:1, in one of twelve samples. No gear reached 24 rad/s. The best was 21.80 rad/s. The 2 s hold is not a stated requirement, and 24 rad/s is optional (`rev-e/REDUCTION.md`).
- **Battery limit.** The bought option needs nine cells or fewer to stay under the drives' voltage limit. **That is not advice to buy nine.** For hard braking the maker advises at most eight, unless a battery that can still take charge is always connected (`moteus/docs/guides/electrical-setup.md:108`). Do not buy a battery yet ([recommendation](RECOMMENDATION.md#what-to-buy-later)). The project's ten-cell shutdown budget of 55 V is above the published maximum of x1 (54 V) and c1 (51 V) (`BUYER-RATES.md`, `moteus/docs/reference/hardware.md`). Nine cells stay under 50 V in the project's estimate (`RAIL-CHOICE.md`).
- **The cost of more gearing.** At 12:1 the rotor's reflected inertia is 2.25 times the 8:1 value. Impact and backdriving get worse. Corrected on 2026-12-22: the project has now scored impact. Its hardest landing is 466 N at 8:1, 549 at 10:1, 627 at 12:1 and 698 at 14:1. So 14:1 lands 50% harder than 8:1, 27% harder than 10:1 and 11% harder than 12:1 ([landing test](topics/REVENEW.md)).
- **The custom stage has the same problem.** At 60 A, cooled only by a frame, a Revision B model warms from 105 to 110 °C in 107 ms (`revb/RESULT.md`). Its routed board reached 141.5 °C with two motors holding 30 A. One missing capacitor raised a transistor from 112.80 to 213.65 V, above its 200 V rating (`board/rev-b/qualification/SWITCHING.md`). Conditions differ from the x1 model, so this does not rank the two.
- **Vendors.** The project's product table lists x1 at 62 A continuous with cooling and 120 A peak, and Pro at 70–80 A with cooling (`rev-e/COMMERCIAL.md`, documented by vendor). S1 peak falls from about 80 A at 36 V to 40 A at 51 V. I did not recheck those ratings. The project's thermal model is harsher than the x1 rating, and nobody has measured which is right for this load.
- **Settling experiment.** Score the leg job, impact included, at 8:1, 8.5:1, 11.25:1 and 14:1. Hold x1 and the custom stage to the same 30 A hold, 60 A burst, cooling and temperature limit. Then test a drive rated above x1 at 8:1.

## 3. Milliampere current sensing: friction hides it

- **Reason given.** Smallest repeatable steps of 5 mA (P) and 50 mA (H), and zero error of 2 and 20 mA (`REQUIREMENTS.md`, "Proposed acceptance numbers · P").
- **For, all electrical.** One sampling scheme read +48.7 mA while the winding carried −143.3 mA (`SAMPLING.md`). At 60 A, 850 of 864 heavy cases missed a 10 mA target (`rev-e/INCREMENTS.md`). The project itself says of its frequency study, "None of these rows measures fingertip force" (`rev-e/MATCHED.md`).
- **Against, physical.** Cutting sensor disagreement from 7.19 to 2.75 mA rescued none of the seven failed force trials. All seven sensing models passed the same 12, 9 and 8 of 12 (`force/RECEIVER.md`). A locked shaft reproduced less than 0.007% of a requested small variation because friction held it (`force/FINDINGS.md`).
- **Vendors.** One count is 80.57 mA on x1 and on 0.5 mΩ VESC 6 hardware, 20.14 mA on c1 and 134.3 mA on VESC 60_100 (calculated from vendor source constants). Count size is not accuracy. Averaging can beat it, while offset, drift and timing can be worse.

Compare each step with the friction in the project's own gear model:

| Joint and load | Modeled no-motion half-band | Custom step | Bought step |
|---|---:|---:|---:|
| H at 17.28 N·m | 0.909 N·m | 0.028 N·m, 32 times smaller | x1 0.046 N·m, 20 times smaller |
| P at 0.14 N·m (4 N) | 72 gf | 2.0 gf, 36 times smaller | c1 8.2 gf, 9 times smaller |

Real breakaway friction is unknown. A nearly friction-free direct drive reopens the question, as the one result in section 1 shows.

- **Settling experiment.** Put 0, 5, 20, 80 and 200 mA of current error into the ten tasks, with and without a pad sensor, at several friction levels. Find where success falls.

## 4. 40–100 kHz switching: a real electrical benefit, with no contact result yet

- **Reason given.** Low-inductance motors (16 µH) ripple heavily, and reading at the wrong instant biases the average.
- **For, the strongest result.** † With the bridge at 60 kHz, updating the voltage every 16.67 µs passed 958 of 1,008 motor-torque tests. The stable 20 kHz loop passed 704 (`rev-e/CARRIER.md`). The gain came from sudden slowdown (139 against 33 of 144) and 417 Hz vibration (142 against 36).
- **Limits of that result.** It scores motor torque under imposed motion, not contact force. One extra pulse of delay cut it to 765. A hot motor failed all 48 trials. An earlier 20 kHz loop passed 821 but failed the project's stability check. The new voltage must be ready about 1 µs after the last reading. The project said "Feasibility is open." Its newer version fits on paper with 1.4 µs to spare in the middle guess, and misses by 0.2 µs with busy memory. Nobody has timed it on a chip ([newer work](topics/REVENEW.md)).
- **For, average current.** Worst mean error was 92.4, 42.2, 31.1 and 17.4 mA at 15, 24, 30 and 60 kHz (`CYCLE-MEAN.md`). At 92.4 mA, H output torque is off by 0.053 N·m, or 6% of its 0.909 N·m modeled friction band. That counts the example's assumed 90% gear efficiency. Before gear losses it is 0.059 N·m, the basis used in [EVIDENCE-MECHANICS.md](EVIDENCE-MECHANICS.md).
- **For, current peaks.** Two stressed cases at 15 kHz peaked at 73.20 A and 76.86 A, above the project's 72 A comparison level. Only 1 of 252 and 5 of 475 cases crossed it (`WINDING-CYCLE.md`, `rev-e/MOTORS.md`). That level is not a hardware limit.
- **Switching gap.** This is the short pause between turning one transistor off and the other on. A modeled 60 ns gap raised the worst finger force error from 0.43 to 7.30 gf when damping relied on commanded voltage. A better force controller passed 24 of 24 with the same gap (`force/TOUCH.md`). The DRV8316C motor chip lists 500 ns typical (`force/SOURCES.md`). That was not tested.
- **Against, physical but for a brushed finger.** The seven-job score was 63 of 96 at 20 kHz and 63 at 80 kHz. At 65 µH it was 62 at 40 kHz and 61 at 80 kHz, although 74 of 96 motors exceeded the 0.75 A search target at 40 kHz (`rev-d/CURRENT.md`).
- **Cost.** In the model, 20 kHz at 42 V leaves x1 unable to start a 30 A hold (`BUYER-RATES.md`).
- **Vendors.** moteus defaults to 15 kHz (x1), 20 kHz (n1) and 30 kHz (c1) and allows 60 kHz, with control every second period above 30 kHz. Stock moteus therefore cannot copy the 60 kHz update (`fw/bldc_servo_structs.h:505-511`, `fw/bldc_servo_control.h:151-171`). The VESC 6 default setting of 30,000 gives a 15 kHz carrier because its timer counts up and down (`mcpwm_foc.c:191-192`). ODrive v3 constants give 24 kHz switching and 8 kHz control (`Board/v3/Inc/main.h:69-75`).
- **Settling experiment.** Run the real vendor loops and the 60 kHz loop on a 16 µH motor, at default and maximum rates. Score contact force and motor heat. For finger drives, add switching gaps of 60 to 750 ns. Our simulation has done the contact-force part: the fast loop changed one narrow case ([fast loop](topics/FASTLOOP.md)). Heat is still open.

## 5. One processor per actuator: common in bought drives, but joints must stop together

- **Reason given.** One failed processor should stop one motor. It is also cheaper than paired FPGAs, at $9,913 against $10,879 per robot (estimate).
- **Evidence, physical.** Containing a fault to one joint can make things worse. In a fast 68 ms lift, stopping the shoulder alone let the hand move 133.42 mm. Stopping both joints within 150 µs held it to 1.96 mm (`force/AFTER_TRIP.md`). So **all joints of a limb need a shared stop signal**, with any drive.
- **Partly tested by the project.** At the first pin, none of its task tests covers a frozen processor, gateway or supply branch. Newer ones cover power loss, frozen readings and expired permission ([newer work](topics/REVENEW.md)). The newest also simulate a failed supply branch and a neighbour that stops pulling ([latest](topics/LATEST.md)). A frozen gateway is still not covered. We have since simulated frozen drives on a three-joint arm ([arm](topics/CAPSTONE.md)).
- **Vendors.** One moteus board controls one motor, as do the S1 and Pro. The old ODrive v3 runs two motors from one processor (`Board/v3/Inc/board.h:31`).
- **Settling experiment.** Freeze one drive, one gateway and one supply branch in turn, and count which joints lose support. Repeat with a shared stop for the limb.

## 6. Custom protocol: keep damping on the drive, but use the bought network

- **Reason given.** 1 kHz commands, ≤5 µs skew between joints and checked intent.
- **For, physical.** With an arm touching a stiff wall at 0.12 m/s, 4 ms of extra delay raised peak force from 8.95 to 16.67 N (`APPROACH.md`). A trip through the robot computer took 2.05–3.00 ms (`REACTION.md`).
- **Damping must run on the drive.** In 98 linear joint and load cases, damping inferred on a delayed 1 kHz host was unstable in 92, and speed damping at 2 kHz in 44. Damping on the drive at 20 kHz was stable in all 98, even with the force correction left on the host (`EFFORT.md`). So choose only drives that compute damping on board. That suits moteus, although its x1 default is 15 kHz, which this study did not test. It rules out drives that take only torque commands over a slow bus.
- **Limits of the wall evidence.** In 7 of 23 withdrawals the peak came before the round trip could finish. In all seven the force sensor was silent and a motion check reacted. The project warns that this timing study "cannot predict what force the delayed controller would produce".
- **Bus loading.** At 217.6 µs per axis, one CAN FD bus carries 3 axes at 1.5 kHz, 12 at 383 Hz or 24 at 191 Hz before turnaround time. For 48 axes at 1 kHz the project needs 16 ports. The 1 kHz rate is a choice.
- **Vendors.** moteus accepts position, velocity, feedforward torque and stiffness and damping scales in one message (`docs/protocol/registers.md`, 0x020–0x025). It closes that loop on the drive. I found no published drive function that coordinates two joints from one hand force sensor.
- **Open interface question.** These messages carry no execution time, session or separate permission to apply power (`BUS-TIMING.md`). Exactly simultaneous moves across joints are unproven on them. No arm trial showed that they are needed.
- **Settling experiment.** Repeat the wall test with moteus on-drive stiffness and 1, 2, 5 and 10 ms host delay. Then try limiting approach speed.

## 7. Precision sensors: buy an ordinary force sensor before a better encoder

- **Reason given.** Repeatable 1 gf changes and contact response.
- **For, physical.** With gear play, a contact sensor changed the motor drive in 450 µs and a sensor inside the gearbox took 9,950 µs (`INTERACTION.md`). Calibrating force gain and zero restored 44 of 96 fine adjustments when mounting errors were broad. With a tightly specified cell it changed none (`force/affordable/INTEGRATION.md`).
- **Force sampling rate matters.** Across all seven finger jobs, 1 kHz force sampling passed 84 against 104 of 192 units at 4 kHz. Sampling at 2 kHz passed 98 (`rev-d/SENSING.md`).
- **Against extra encoder bits, physical.** In the same test, 14-, 12- and 10-bit encoders each passed 104. A 12-count encoder passed 14.
- **Judge an encoder by movement at the contact, not by bits.** That finger has 100:1 gearing, so a 10-bit count is only 0.4 µm at the fingertip and a 12-count step is 32 µm. Behind 8:1 gearing, 0.01° of angle noise (0.76 µm) passed 16 of 24 strong holds and 0.0025° passed 24. Reversal error matters too: 0.06° cut the same holds to 4 of 24 (`force/FOLLOW.md`).
- **Closed bus servos failed, even with a force sensor.** STS3215 kept 0.52 to 0.64 of the reference's successes and XL330 0.55 to 0.59. One count of their output encoder is 54 µm at 35 mm. A hypothetical motor-shaft encoder raised XL330 to 0.90. STS3215 also has friction 2.6 times the load. The project drove them with its own current loop, so this says nothing about their electronics or firmware (`force/affordable/team/MOTORS.md`).
- **Paired sensors need tight timing.** Where torque and acceleration are combined to detect contact, 5 µs of extra shift caused no false contact over 1 N. A shift of 25 µs caused one on all 64 instruments (`force/PERCUSSION.md`).
- **Vendors.** The sensor sits outside the motor controller. Any host or small sensor board can read it. Feeding it directly into a drive's inner loop was not verified.
- **Settling experiment.** Sweep force noise, zero drift and sample rate through the ten tasks with a bought drive.

## 8. Two encoders: useful for position, useless for fine torque

- **Reason given.** Know the joint position at startup, and detect slip or a broken shaft.
- **For, physical.** A false reading of one motor turn at startup passed every check and moved the hand 136 mm off target (`SHAFT-WORD.md`). The second encoder did not solve this by itself. The startup case stayed undetected.
- **Against, for torque.** Half a count on each encoder gives 3.56 N·m of uncertainty through the example gearbox. That is 124 times the 0.0288 N·m target step (`FORCE.md`).
- **Vendors.** moteus documents rotor plus output encoders for removing this ambiguity (`docs/guides/dual-encoders.md`). VESC and S1 support for two simultaneous encoders is **unknown** here.
- **Settling experiment.** Inject one-turn, slip and broken-shaft faults into the vendor's dual-encoder path at startup and in motion.

## 9. Independent trip: the strongest reason, and still not a reason for a whole controller

- **Reason given.** Owner requirement SAF1 asks for a latched hardware stop. SAF2, an engineering requirement, asks for limits that hold without correct software. SAF3 requires support for loaded joints before torque disappears.
- **For.** The published moteus x1, c1 and n1 boards give an outside supervisor no direct contact on the gate controls (`BUYER-INTERFACE.md`, `rev-e/INTERLOCK.md`). In a frozen-clock test at 50.4 V and low inductance, stopping the gates after 1 µs held the peak to 38.01 A. The project's existing protection let it reach 74.38 A, switching off after about 19 µs (`CLOCK.md`).
- **A supply cut is weaker.** The project says opening a supply branch "cannot guarantee that a faulty bridge will cease applying torque" (`ECONOMICS.md`). Do not count it as an equal stop until a bench test measures it.
- **An indirect route exists.** Pin 2 of the debug connector on x1, c1 and n1 reaches the processor's reset line. Holding it low should switch the transistors off in about 15 µs, or 61 µs with the worst leakage the data sheets allow. There is no guaranteed maximum. That is **our simulation** from drawings and data sheets, plus the time to notice the fault ([reset stop](topics/RESETSTOP.md)). It would not have lowered the 74.38 A peak above, and it cannot stop a drive whose power parts have failed.
- **For, voltage.** The x1 voltage filter takes 19 updates to see a full step to 54 V. The rail can cross that in 353 µs, about 5 updates (`rev-e/INTERLOCK.md`).
- **A wrong current scale fools both options as first tested.** Halving all current readings made the project's own simulated drive deliver 60.006 A while reporting 30.003 A, with no fault (`PRECISION.md`). Its two-sensor design missed the same fault: a 15 A request reached nearly 30 A (`COMBINED.md`). Swapping two motor wires gave +9.922 A in feedback and −8.659 A in the motor (`BOUNDARIES.md`). An output torque sensor or an independent reference is needed with any drive. The project's newer simulation agrees: of 912 planted scale errors, 658 stay hidden if both readings share the error, 77 with a second, separately scaled reading, and none with more hardware still, though 166 of 768 were found late ([newer work](topics/REVENEW.md)).
- **An outside supervisor should check simple limits, not repeat the control law.** One encoder count of difference changed the checked current by a median 2.429 A. It would reject 21,416 of 21,876 good decisions (`force/PERMISSION.md`).
- **Against, or limiting.** The project's own checker found 20,849 of 22,626 ordinary intervals incompatible (`COMMAND-FIT.md`). A later version fixed the tested reversals. Stopping torque also dropped the simulated arm by 1.85 mm with fast brakes and 94.69 mm with slow ones (`force/AFTER_TRIP.md`). A trip therefore needs a brake or counterbalance with any controller. A hard strike peaked at 200.88 N·m with or without force feedback (`INTERACTION.md`).
- **Vendors.** In its position modes, moteus leaves normal control 0.1 s after the last command by default (`fw/bldc_servo_structs.h:644`, `fw/bldc_servo_control.h:1805`). Its other modes, current mode included, have no such timeout. VESC has a selectable kill-switch pin, but firmware polls it (`timeout.c:190-235`), so it does not survive a frozen processor alone. VESC also has a hardware watchdog (`timeout.c:51-80`). Its default command timeout is 1,000 ms in source and 0.5 s in its CAN document. The [S1](https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html) and [Pro](https://docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html) pages, checked 2026-12-21 through an automated page summary, list a configurable enable pin and no independent hardware disable. Confirm with the vendor before relying on that.
- **Settling experiment.** Freeze the vendor processor at its worst switching state with the motor turning and the supply opened. Compare a held reset, a supply cut and both together. Measure peak current, rail voltage and load drop, with a local voltage clamp and a brake fitted.

**Least extra hardware to test first:** one small separate supervisor per limb. It works in this order ([stop sequence](PROTECTION.md#the-stop-sequence)):

1. **Order the brakes at once.** The ones we chose need 24 to 32 ms to grip.
2. **Reset every drive in that limb together.** If a drive has only gone silent, wait until the brakes grip. If one pushes wrongly or draws high current, reset at once: the load then drops until the brakes grip.
3. **Open the supply branch at least 3 ms after the reset,** never before it or together with it. That could damage a drive ([reset stop](topics/RESETSTOP.md)).

It also drives one voltage clamp. **After a reset only the brake holds the load, and a brake on the motor side holds nothing if a gear or coupling slips** ([virtual joint](topics/VIRTUALJOINT.md)). *Corrected on 2026-12-23:* this paragraph named the brakes last and gave them no time. This is a candidate, not a proven stop. Reset covers a frozen program. The supply cut covers failed power parts, but it leaves stored energy and a turning motor.

## The cost case depends on one estimated part

Custom cards already contain most of what the adapter does. So its price can vary, but leaving it out of the bought robot alone is not a fair comparison.

| Price of the same functions, per motor | Bought minus custom, one 24-motor robot |
|---|---:|
| $158.41, assumed | +$1,678 |
| About $88 | $0 |
| $50 | −$924 |

Two project notes give the tie as $88.49 and $88.80, because they price different baskets. An earlier basket put the adapter at $93.62 if the drive already covers monitoring and storage. Custom was then ahead by only $218 (`ECONOMICS.md`).

The $100,000 development cost is an illustration at $100 per hour. On the project's inputs, roughly 60 robots repay it. That charges a fan only to the bought side and puts x1 drives on the arms. With equal cooling and the cheaper moteus r4.11, our re-check gives 120, if a 44 V maximum is acceptable ([comparison](../../independent/commercial/replication/cost/COMPARE.md)). No supplier quoted any of these totals.

## What the tasks really need

These are **estimates** from first principles. They use the limits in `docs/rev-c/force/affordable/PROTOCOL.md`, a 35 mm finger and the P example's ideal 0.14 N·m per ampere.

| Job | Accuracy needed at the contact | Same thing as P current | Speed needed |
|---|---|---:|---|
| 1. Touch gently | ±0.5 gf | 1.2 mA | 440 ms to settle |
| 2. Fragile surface | ±0.01 N | 2.5 mA | 500 ms |
| 3. Tiny adjustment | ±0.25 gf at 4.5 N | 0.6 mA | 200 ms holds |
| 4. Hold pressure | ±0.02 N mean at 1 N | 5 mA | Below about 1 Hz (judgment) |
| 5. Change strength | ±0.08 N at 4 N | 20 mA | Schedule set |
| 6. Lift 100–360 g | ≤1 mm slide, ≤6 N | Not current-limited | 1.5 s |
| 7. Recover from slip | ≤2 mm slide | Not current-limited | 20 ms if the whole weight is unsupported, 30 ms at 45% |
| 8. Surprise contact | <1 N at 20 mm/s | 250 mA | 5.7 ms on the stiffest 8.8 kN/m pad, 31 ms with a 2 kN/m spring in series |
| 9. Release | Both contacts clear | Not current-limited | 500 ms |
| 10. Track 5 Hz | ≤0.025 N RMS | 6.3 mA RMS | ≤11 ms total delay, or ≥13 Hz force bandwidth |

**Current cannot meet jobs 1–3 on either drive.** One custom P count is 2.0 gf and one c1 count is 8.2 gf. Modeled friction at 1 N is 18 gf. A pad force sensor is needed either way, and it can correct slow current errors.

**The force reading may be a few milliseconds late. The motor angle may not.** The project scored each delay by the share of the reference controller's successes it kept (`force/affordable/team/EMBEDDED.md`):

| What was delayed or slowed | Share kept |
|---|---:|
| Force reading up to 2 ms late | 0.958 |
| Motor angle up to 0.4 ms old | 0.958 |
| Motor angle 0.8 ms old | 0.847 |
| Motor angle 1.6 ms old | 0.10 |
| Whole outer loop at 1 kHz | 0.29, or 0.81 after rescaling one filter |

So the angle loop must run on the drive. The robot computer may send the force target. Job 8 sets the tightest limit on the force path. The bounds in the table ignore moving mass, filtering and actuator rise, so aim for about half. No finger job needs a 1 kHz current loop bandwidth.

| Larger joint | What sets the need | Requirement | Bought drive |
|---|---|---|---|
| Wheel balance | 3° start falls to 15° in 0.40 s for an assumed 0.3 m height | A simple balance simulation returns within 2° in 1 s with 50 ms delay | 10 ms host loop looks ample |
| Arm at a 25 kN/m wall | Force rises 3 N per ms at 0.12 m/s | 1.7 ms for a 5 N rise, or 10 ms at 0.02 m/s | On-drive stiffness and damping, slower approach or a soft hand |
| Leg | 34.56 N·m bursts, 12 rad/s. Published legs reach 57.8–62.4 Hz torque bandwidth | About 300–600 Hz current loop, using a 5–10 times rule of thumb | moteus allows 500 Hz at 15 kHz. Its calibration default is only 200 Hz |

The balance test has unlimited torque and does not score the 0.5 m travel limit. Published leg figures come from Yu et al., cited in `docs/rev-c/EFFORT.md`. I did not reopen that paper. The moteus limit is control rate ÷ 30 (`moteus_tool.py:2476`). **A bought drive left at its default bandwidth would be an unfair comparison.**

## Requirements with no traceable physical need

These are review targets in the project's own words. None cites a task that fails without it. The project rule asks for a requirement, physical limit or credible failure.

| Threshold | Why it looks arbitrary |
|---|---|
| 5 mA step for P, "Finger example 0.1 N" | 0.1 N is 25 mA at 35 mm. The target is 5 times tighter than its example |
| 50 mA step, 20 mA zero error for H | 50 mA is 0.029 N·m, 32 times below modeled friction |
| Current noise over 0–100 Hz | The band edge decides pass or fail. 10 of 16 M8325s cases fail at 100 Hz and none at 120 Hz with the same total error (`MATCHED.md`) |
| ≥1 kHz current bandwidth | Leg target is ≥50 Hz torque. No task in the project derives 1 kHz |
| 20 kHz update, ≤0.5 µs jitter | No derivation found |
| ≤5 µs skew between joint commands | Worth 24 µm at 12 rad/s and 0.4 m. A limit between 5 and 25 µs is derived, but only for paired torque and acceleration sensors |
| 1 kHz network for every axis | Conflates planned motion with local reaction. Sets the 16-port count |
| ≤1 ms to first corrective pulse, 2 kHz stiffness loop | A local loop is needed. These numbers are not derived. Damping at 2 kHz was unstable in 44 of 98 cases, and at 20 kHz in none |
| 60 A at 8:1 | An owner goal in amperes. The job is 34.56 N·m, or 40 A at 12:1. The burst length was never set |
| 72 A trip comparison | The project says it has no hardware qualification |
| 0.75 A brushed search level | Exceeding it did not change the score by more than two units |
| $100,000 development, $158.41 adapter | Unquoted assumptions that decide the cost case |

**Our later [needs study](topics/NEEDS.md) derived some of these from physics.** The 1 kHz current bandwidth, 20 kHz update, 0.5 µs jitter and 1 kHz network come out close to the project's numbers. The bandwidth and update rate assume a sine may be missed by only 5%. At 10%, about half the bandwidth and a third of the update rate are enough. The network rate assumes the stiffness loop runs over the network. The current steps, noise, joint skew and 2 kHz loop are mostly tighter than needed.

Keep SAF1–SAF3. They trace to a failure someone can describe. Missing owner inputs, listed in `REQUIREMENTS.md`, include joint torque and accuracy by task. Those would settle most of this table.

## What this audit does not cover

- The first version read about 30 Revision E notes only at their opening sections. A [later review](PROJECT-EVIDENCE.md) of 425 notes found counterexamples and 21 corrections. The text above now includes them, two in a changed form. A further 426 notes were not read in full.
- Results at commits after `e77d0b5` are not included.
- No vendor code ran for this ledger. Vendor behavior above comes from source or documents. Later studies that did run it are linked where they matter.
- The task limits themselves are engineering choices, and the friction and motors are synthetic.
- The wheel and arm calculations are simple bounds. They ignore tire slip, joint flexibility and unmodeled mass.
- Prices were not refreshed.

## Reproduce it

```sh
independent/commercial/bin/light python3 -B -m independent.commercial.studies.claims.claims
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_claims
```

[Script](../../independent/commercial/studies/claims/claims.py) · [Checked quotations](../../independent/commercial/studies/claims/quotes.csv) · [Tests](../../independent/commercial/tests/test_claims.py)

The 20 tests check the arithmetic, confirm 103 key quotations at their pinned commits and confirm 15 vendor constants. They also recount the main results from raw rows, plant plausible mistakes that must be caught, and fail if a withdrawn claim returns. My first version of the 671.4 W check failed at 625.3 W because it charged output power and left out gear loss. That mistake is now one of the planted ones.
