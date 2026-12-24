# New faults to simulate, merged from twelve parts

**Hardware checks and start tests on this page are proposals. None is an approved procedure.**

**Our 97 faults break one electronic part cleanly, in one joint, after a healthy start. The gaps that matter most are the opposite: a wrong start, a half-broken part, many joints at once, and a person in the way.**

*2026-12-23. Merged from [part 1](part-01.md) to [part 12](part-12.md) and their twelve reviews, plus our own reading of the code lines named below. Nothing was run, built or measured. Every distance, time and force is a hand sum or our simulation. The order is judgement: no part found a failure rate for a joint like ours. Outside sources were not opened again. Corrected the same day after a [review](NEWFAULTS-REVIEW.md): the faults stood, but many of the rules changed. See the last section.*

## The ten gaps that matter most

1. **A trapped person stays trapped.** Our stop closes the brake while the arm still presses. By hand 70 to 100 N stay after a slow contact and 90 to 170 N after a fast one. For comparison, the public limits in [numbers](../standards/numbers.md) are 65 N for a face and 140 N for a hand. Nothing in the simulation ever refuses to move. ([12](part-12-REVIEW.md))
2. **The arm's clamp can slip past every sensor.** If it slips beyond the joint sensor, motor and sensor agree while the arm falls. The brake is on the wrong side and cannot help. Only a keyed or pinned clamp, or a second brake on the arm, holds it. ([3](part-03-REVIEW.md))
3. **The robot can start with a wrong picture of the arm.** A joint sensor that turned while the power was off can hide a whole number of 24° steps. The arm then obeys perfectly in the wrong place. ([5](part-05-REVIEW.md))
4. **A wrong motor angle drops the arm at the start, and also fools the brake test.** The motor pushes less than it reports. So a weak brake passes, and then there is no good layer behind a bad motor. ([2](part-02-REVIEW.md))
5. **One board can drop all its joints.** If its program hangs, the processor's own watchdog releases the drives after about 5 ms. The brakes need about 27 to 36 ms. A dying battery does the same to every board at once. ([8](part-08-REVIEW.md), [10](part-10-REVIEW.md))
6. **A slow short can start a fire, and no rule sees it.** Between about 2 and 10 Ω it makes 140 to 700 W in one spot. All our limits lie above that. ([6](part-06-REVIEW.md), [9](part-09-REVIEW.md))
7. **A brake can look healthy and not be.** Its minus wire may touch the frame, it may rub and heat up, or its plug may sit on the neighbour's joint. With 8 kg more than expected, a hot brake may never stop the arm. ([4](part-04-REVIEW.md), [12](part-12-REVIEW.md))
8. **One loose contact for 0.1 ms can drop a loaded joint.** The stop wire is obeyed after two control steps. The drive lets go before the brake grips, and the branch is then usually cut. ([10](part-10-REVIEW.md))
9. **The last cut is not trustworthy in either direction.** The current sensor can be wrong by 0.8 A, but the limit is 0.5 A. So a *good* cut may switch off the whole robot. After a stop by button or timer, nobody checks the cut at all. The same is true when a short makes Q7 open by itself while the arm rests. ([8](part-08-REVIEW.md), [9](part-09-REVIEW.md))
10. **A dead computer or bus is a robot fall, not 24 good stops.** Every drive loses its supply after about 31 ms. In the nearest runs, 45 of 76 stepping robots fell when everything braked, and 22 of 76 when one limb was lost. ([11](part-11-REVIEW.md))

**A broken motor wire is not among the ten.** It is likely and it is missing from the list, but by hand our present checks catch it. It is N9 below.

**Most of the ten need a drawing, a rule or a start check first.** A simulation then shows whether the cure works. Nothing here argues for a custom motor drive.

## Words

- **Board:** the stop board. **Path rule:** joint 0.10 rad off its order. **Speed rule:** 1.5 rad/s faster than ordered. **Cross rule:** motor and joint angle differ by 0.065 rad.
- **Health wire:** the drive toggles it while it runs. **Stop wire:** when it opens, the drive lets go.
- **Branch:** one supply cable with its own switch, **Q7**. **Clamp:** the resistor that burns returned energy, switched by **Q8**. **Contactor:** the main relay.
- **δ:** error of the motor angle in electrical degrees, 20 times the error at the shaft. Useful torque is multiplied by cos δ.
- **Limp:** the drive has let go and the brake has not gripped yet.
- **NaN:** "not a number". Every comparison with it is false.
- **Light:** one joint, up to 16 machines for each value. **Heavy:** the robot model, or a full fault table. The parts used these two words differently. For scale: the full table of 97 took 862 s, about 9 s for each fault. We did not check how many processor cores that used.

## Repair these first

We opened each line on 2026-12-23. Other sessions edit this code, so check again. Paths start at `independent/commercial/`. "F" numbers belong to the [repair list](../code-joint/FIXLIST.md), and its [review](../code-joint/FIXLIST-REVIEW.md) corrects how to do them.

| Id | Where | What is wrong | Needed by |
|---|---|---|---|
| **R1** | `joint/host.py:40`; `joint/cases/play.py:213-228` (F3, F4) | The healthy stop we compare with is too long, by 8 to 23 mm | **Every "mm beyond a healthy stop"** |
| **R2** | `joint/cases/scoring.py:35` (F7) | A gripping brake counts as "stopped" while the motor still pushes | N1, N10 |
| **R3** | `joint/cases/faults.py:46` (F6) | "Output stage ignores off" is planted with value 0, so it never happens | N10 |
| **R4** | `joint/host.py:15`, `studies/watcher/watcher.c:84` | The brake opens at 0.03 s, the motion rules wake at 0.15 s. The draft firmware waits with the brake closed | N3, N4, N13, N14 |
| **R5** | `joint/cases/play.py:215` | `before=True` moves the *arm* by the fault's value. That is right for the joint sensor only | N3 |
| **R6** | `joint/outside/boards.py:71`, `:85` | A frozen processor keeps its pins for ever. The real one is reset after 4.8 to 5.6 ms (`studies/boardfirmware/fw/board_g474.c:126`) | N2 |
| **R7** | `joint/outside/boards.py:86-88` | After a short health gap the coil gets power again, and the board later ignores a planned stop | N6, N25 |
| **R8** | `joint/outside/boards.py:138`, `studies/stopspec/walk.py:128` | The contactor drops only if the branch *also* reads over 20 V. A short blocks that. The rule on paper and the draft firmware (`decide.h:179`) use current alone | N8 |
| **R9** | `joint/outside/part.c:21`, `:31` | A "stuck" Q7 still opens on a short | N8 |
| **R10** | `joint/outside/supply.py:61` (F10) | A shorted Q8 shows a gate signal that it would not have | N21 |
| **R11** | `joint/cases/play.py:71`, `joint/outside/boards.py:140` | With the battery gone, board and brake keep full power. The 24 V rail is a constant | N5 |
| **R12** | `joint/outside/brake.py:19`, `joint/outside/__init__.py:13` | The brake opens at once. If it opens honestly, the board is not told and stops falsely after about 64 ms | N14 |
| **R13** | `joint/cases/play.py:102` (F11) | A lost order is lost for the drive *and* the board, and every machine loses the same ones. So random loss on one side only cannot be tested | N15, random part |
| **R14** | `joint/outside/part.c:8`, `joint/image/chip.py:58` | Angle limits are ±1,000,000,000 rad in the board and off in the drive | N18 |
| **R15** | `joint/cases/more.cpp:4-16`, `joint/cases/level1.py:45` | The joint cannot open a motor wire, and faults planted there cannot end again | N9 |
| **R16** | `joint/outside/boards.py:62-64` | A deaf board still hears the orders | N25 |
| **R17** | `joint/outside/boards.py:109` | Two lost angle pulses are a tie at exactly 3.5 ms, decided by rounding | N24 |
| **R18** | `joint/cases/more.cpp:11`, `joint/outside/data.py:27` | "Winding hot" raises the resistance twice | N29 |
| **R19** | `joint/cases/play.py:13` | We watch only 0.45 s after a fault | N18, N23 |
| **R20** | `joint/image/level1.py:4` | A drive that was reset never restarts | Any test of "supply comes back" |

**Three traps:**

- `play.py:217` books every `KeyError` as "not tested". A misspelt new fault vanishes quietly. Demand zero "not tested" rows.
- The confirmation machines are already opened. Try rules on development machines and use fresh ones for a final table.
- The model's weight and turning mass do not fit one real arm. A [separate study](../followup/true-arm.md) expects about 27 % more travel for a freeze at top speed, and less at rest. Treat every distance below as rough.

## The ranked list

All faults hit the heavy joint, 16 machines, at random moments, unless stated. "Pass" is the mark for the *design*. A run that fails it is a result, not a broken test.

### First: these can change a rule, or concern a person

| # | Plant exactly | Reuse; repair first | Who should notice | Expected by hand | Pass | Load |
|---:|---|---|---|---|---|---|
| **N1** | **Blocked hand.** Spring of 10 to 100 N/mm at 0.4 m, met at 0.5 to 4.7 rad/s, up and down. Then a restart with the hand still there | New contact in `load.py`; R1, R2 | Path or speed rule | Stopped 16 of 16. 70 to 100 N left if slow, 90 to 170 N if fast | Under 65 N after 1 s. **We expect it to fail** | Light |
| **N2** | **Board program hangs, real watchdog.** `processor_frozen`, then all pins let go after 4.8 to 5.6 ms. Again after 71 to 81 ms. Record the branch voltage | `boards.py`; R6 | Alive timer, 2.25 to 3.75 ms | 7 to 15 mm from rest, then about 1 mm. Under 40 V | Slow watchdog: under 3 mm and under 54 V | Light |
| **N3** | **Motor angle wrong before the start.** δ = 45°, 90°, 120°, 180° and any angle. Again with the voltage rule off. **Also the brake test:** push of 17.3, then of 40 N·m, against brakes that hold only 10 and 18, at δ = 0°, 45°, 60°. Arm hanging or on a support, so that its weight does not help the push | `elec_offset_err_rad` of the machine, no new code; the brake test is new; R4, R5 | Start test. Otherwise the drive's voltage rule or the speed rule | 45°: nobody, 7 mm sag. 90°: 48 to 63 mm. 180°: 31 to 44 mm. With a push of 17.3, the brake of 10 **passes** at 60°, because it sees 8.7 N·m. The brake of 18 passes always | With S4 and S8: no *unsupported* arm is released at 45° or more. Both bad brakes fail | Light |
| **N4** | **Joint angle wrong before the start.** Offset of 0.3 to 3.14 rad; the same frozen; counting backwards. Then a slip in motion, a stop and a restart | `offset`, `freeze`; the angle must jump at 360° (`sensors.py:37`); R4 | Cross rule, start test, stored angle | 2 to 5 of 16 pass, 24° or more off | With the stored angle: 0 pass | Light |
| **N5** | **Battery and board die together.** Board and coils live on the drive capacitors. Also with the slow coil (`minus_stuck_on`), and with an open branch fuse. Power watcher at 20, 22 and 24 V. Then only a dip to 19 V for 0.3 to 5 ms, on the board's own supply too | `battery_lost`, `power_lost`; R11 | Power watcher | 13 mm from rest, 147 mm with the slow coil. Open fuse: 20 V after about 36 ms | Under 25 mm with the watcher. No healthy stop at 24.8 V, and none for a dip up to 2 ms | Light |
| **N6** | **A signal wire flickers.** Stop wire, health wire, reset lead: open for 0.05, 0.1, 0.2, 0.5, 1, 3, 10 ms. Then ten gaps of 0.7 ms, 5 ms apart | `stop_broken`, `health_broken`, `reset_open`, each with an end time; R7 | Drive for the stop wire, health timer after 0.17 to 0.29 ms | Stop wire past 0.10 to 0.14 ms: about 13 mm and a branch cut. Health wire: a stop, no fall | No fall from any single gap of 0.5 ms or less. Once the board has declared a stop, the brake never opens again by itself. Before that, coil power may return: a gap of 0.3 ms costs about 0.05 of 0.84 A | Light |
| **N7** | **A leak on the branch.** 0.5 to 100 Ω, spread evenly on a log scale, and fixed 1.2, 2, 5, 8, 10 Ω. Battery at 37.8 and 28.8 V. Score the heat, not the distance | `short`, no new code | Today the 20 A rule only | At 37.8 V, 1.2 Ω: 16 stopped. 2 Ω and more: **0** | With new rules B6: 2 to 8 Ω found within about 1 s at both voltages. 10 Ω draws only 2.9 A from the low battery and may be missed | Light |
| **N8** | **A cut that does not cut, in a short.** 1 Ω left in Q7 with a 0.5 Ω short; 15 Ω left with 0.1 Ω; Q7 welded with 0.02 to 0.5 Ω and a fuse. **Again with the arm at rest and Q7 tripping by itself.** Also a good cut with the current reading 0.8 A off | New value `switch_ohm`; `switch_stuck`, `short`; R8, R9 | Contactor rule, fuse | Model today: contactor stays closed, 620 W in Q7. Current rule: drops at 24.9 A. Welded: fuse about 2 ms at 0.02 Ω, contactor 25 to 33 ms at 0.1 Ω. At rest with 15 Ω left: nobody orders a cut, so 2.5 A and about 94 W stay in Q7 | With B4 and B15: everything off within 40 ms. The good cut never drops the contactor | Light |
| **N9** | **Motor wire opens.** One wire for good; one flickering for 5 to 50 ms; all three. At rest, moving, top speed down. Record the motor angle | `cut` in `bench/plant.hpp:70`; R15 | Drive's voltage rule | 1 to 3 ms under load. Over 10 ms at 8 % of rest angles, without harm | Hand drops under 10 mm before notice | Light |
| **N10** | **Drive destroyed through a signal wire.** Strong wrong voltage, stage really deaf (value 1), stop wire and reset useless | `wrong_volts`, `stage_ignores_off`, `stop_stuck`, `reset_broken`; R2, R3 | Branch trip or watcher | Strong push: off in about 0.5 to 1 ms by the branch trip. Weaker: about 13 ms by the cut. At half strength about 157 A flow, inside the trip range of 140 to 180 A, so expect both | Motor without power within 30 ms, 16 of 16 | Light |
| **N11** | **Minus wire of the brake touches the frame,** no stop ordered. Pause of 45 and 110 ms, and the careful handover | Like `minus_stuck_on`, but the current reads 0 | Watcher, under 1 ms | 32 to 63 mm from rest with 45 ms, about 0 with the longer wait | Under 25 mm with the new rule B14 | Light |
| **N12** | **More load than the computer believes.** 1, 2, 4, 6, 8 kg at the hand; brake cool and at 70 % | `load` of the machine; R1 | Path rule | 1 and 2 kg silent. 4 kg noticed in fast moves only; stop 242 mm, 490 with a hot brake. 8 kg on the weakest hot brake may never stop | Every machine stops up to the load we allow. Otherwise allow less | Light |

### Second: likely, and cheap to add

| # | Plant exactly | Reuse; repair first | Who should notice | Expected by hand | Pass | Load |
|---:|---|---|---|---|---|---|
| **N13** | **Joint works backwards.** (a) Only the motor's direction; (b) motor and joint sensor together, a mirrored joint. Then ratio wrong by 5 and 20 % | Wrapper round orders and answers, torque included; R4 | (a) Cross rule. (b) Path rule or nobody | (a) 35 to 65 mm, or 0 if the start angle already disagrees. (b) fewer than half noticed. 5 %: nobody. 20 %: after 0.33 rad | With settings compared and the direction tested: 0 mm | Light |
| **N14** | **Drive freezes while the brake is still opening,** 0.15 s after opening starts | `squeezed=False`; R4, R12 | Health timer | Up to 57 mm, against about 13 for a settled brake | Under 25 mm. If it fails, rest the arm while a brake opens, or accept the fall. Forbidding motion does not help: the 57 mm is a fall from rest | Light |
| **N15** | **Answers lost, orders arrive.** 1, 5, 10 % at random; gaps of 5, 10, 15, 25 ms; 500 and 250 orders a second | `mute` with an end time for the gaps. Random loss needs a new kind; R13 | Watcher, 4 missed answers | 5 ms: nothing. 10 ms and more: a stop after about 8 ms at 500 a second. 5 % loss: one false stop in 14 s on 24 joints | Rates within three times the sum. No drive reset | Light |
| **N16** | **An order is not a number.** Torque, angle, speed, each alone. Holding and at top speed | Wrapper round orders. **First read what the chip makes of a NaN duty** | Path rule; the angle rules go blind | Torque: about 0.2 s and 46 mm when holding. Angle: a few mm | With the refusal D1: like a silent computer | Light |
| **N17** | **A clamp in the load path is a little weak.** Slips at 18 to 60 N·m, 50 ms before a planned stop, and with "drive program frozen" | `gear_slip`, new range only; R1 | Cross rule afterwards, or the next start | 57 mm further at 40 N·m, 102 mm at 30. The arm stays up | Under 25 mm further. **We expect it to fail:** it sets the strength of the clamp | Light |
| **N18** | **Orders drift or jump, with angle limits set.** Then a block at the end of the range. Limit 0.29 rad before the block. Watch at least 2 s | `drift`, `wrong`, `offset`; R14, R19 | Board's range rule | Drift caught at the limit. A sensor off by one motor turn is still missed | Drift 16 of 16. No healthy stop | Light |
| **N19** | **Two joints share a mistake,** three-joint run: brake plugs, health wires, reset leads, or addresses exchanged. Then one drive freezes, or one joint is paused | Three-joint rig; **start test must be in the model first** | Start test, one joint at a time | Brake plugs: 22 to 32 mm when frozen, 94 to 120 mm in a pause. Addresses: 90 % of swaps seen by at least one joint before any motion | All four swaps found before the arm moves | Light |
| **N20** | **Brake drags.** 0.1, 0.25 and 0.4 of its torque | `does_not_open` with `weak`, no new code | Nobody. The force advice, perhaps | No stop at any size. Advice at 0.4 on most machines | A new current check finds 0.1 (about 4.8 A more) | Light |
| **N21** | **Q8 shorted, without the false gate signal.** Then also with the current reading at zero | `clamp_stuck`; R10 | 20 A rule | 24 ms and 34 J. With zero reading: never | Under 100 J. A zero reading is found at the start | Light |
| **N22** | **A power contact goes bad.** Two joints: drive plug open for 0.3, 1, 1.5, 2, 3, 10 ms at rest, 300 and 956 W. Separately 0.05 to 0.5 Ω in that wire | `lead_cut` with an end time, `lead_ohm`; the scorer treats a cut wire as final (`play.py:14`), so change that. Add wire inductance before believing any peak | Branch switch; the 2.5 V gap rule, which is not built yet | Trip from 1.5 to 1.9 ms at 300 W, none at rest. Gap rule from 0.17 Ω in hard braking | Seen before 0.35 Ω. No unexplained loss of the neighbour | Light |
| **N23** | **Motor angle goes bad while running.** (a) Creep of 20° to 180° in 0.02 to 0.3 s; (b) error round the turn, 2.25° and 4.5° at the shaft; (c) frozen for 5, 20, 50 ms, then right; (d) slip 15 ms after a stop was ordered | `enc_jump` in steps, `encoder.ecc`, `enc_freeze` with an end time; R19 | Voltage rule, path rule | (a) silent to about 72°, then about 45 mm. (b) 2.25° silent. (c) slow: nobody, under 5 mm. (d) no fall with a good brake | No fall. Nothing over 72° unseen | Light |
| **N24** | **Joint sensor flickers or is disturbed.** Gaps of 1, 2, 3, 5, 7, 10, 50 pulses, in model and draft firmware. Then an error in step with one motor current, 2 to 30 mrad | New kinds `gaps`, `warp`; R17 | Board | 1 pulse: nothing. 2: brake. 7: also a drive reset. 50: also a cut. Field: false stops from 4 to 10 mrad | Model and firmware agree. No cut for a gap under 10 ms | Light |
| **N25** | **Stop button, and a deaf board.** (a) `button` on three joints, delay 45, 30, 15, 0 ms; (b) orders and answers both lost to the board | `button`, `bus_deaf`; R7, R16 | (a) nobody needs to. (b) board after 100 ms | (a) 0, 0, 3, 12 mm on every joint. (b) stop at about 100 ms | (a) no drop at 45 ms; the start test refuses under 33 ms. (b) noticed in 12 ms with a new rule | Light |

### Third: whole robot, all heavy

| # | Plant exactly | Expected by hand | Pass |
|---:|---|---|---|
| **N26** | **Computer dead while stepping.** (a) today; (b) drives hold for 0.5 to 2 s, with all three time limits changed; (c) a second computer puts the foot down and the supply stays on | (a) about 45 of 76 fall. (b) 56 to 61. (c) near 1 of 36 | (c) at most 10 of 76. Otherwise a second computer is not worth its cost |
| **N27** | **One limb's bus dead.** For ever; for 30 ms; jammed two thirds of the time. With and without the supply cut | About 22 of 76 for the first two. Jammed: unknown | Near 2 of 76, as with one joint |
| **N28** | **One board takes 1, 2 or 3 joints of a leg.** (a) They go limp for 24 to 32 ms, then brake; (b) they lock at once, 24 V lost | About 9 of 39 with three joints and a foot in the air. (b) unknown | No more falls with three than with one. Otherwise split each leg over two boards |

First check that the robot model can keep a limb's supply on while its bus is dead. Nobody has read that.

### Fourth: new motor code, or a second fault needed

| # | Plant exactly | Expected by hand | Pass | Load |
|---:|---|---|---|---|
| **N29** | **Shorts in motor and power stage.** Build one model with three separate wires, then use it four times: one transistor shorted; two motor wires shorted (0 and 20 mΩ, 0.3 to 1 µH); 5, 20, 50 % of one phase shorted; dead motor temperature sensor in a long push. Orders go on after the stop | Transistor: 14 mm holding, 60 to 100 mm lowering. Two wires: 72 N·m drag moving; at rest up to 17 mm of sag, perhaps unnoticed. Turns: 5 and 20 % unnoticed. Dead sensor: nobody, heading for about 206 °C | Gear under 240 N·m, flange under 100 N·m. The drive never switches on again by itself | Heavy: new code and R18 |
| **N30** | **Protection against high voltage already gone.** (a) Drive capacitor lost (93 µF), then supply wire cut, with and without backup diodes; (b) dead clamp, battery refuses, diodes missing | (a) about 51 V with diodes, 61 V or more without. (b) 48 to 50 V | Under 54 V with cold diodes | Light. First move the diodes from the branch to the drive, and let the neighbour quit at 47.8 V |
| **N31** | **One hard short brakes the whole robot.** `sag` to 19 V for 0.3, 1, 2, 5 ms on a *healthy* branch, and on the supply of its board, which is fed in front of Q7 | Brakes from 1 ms on | With B8 and B10 together: no brake up to 2 ms, and no healthy branch cut by B15 | Light |
| **N32** | **Cable torn, several wires at once.** Joint sensor, brake coil, health wire, stop wire, reset lead, with and without the supply wire. Second version: 24 V on a signal wire | About 13 mm from rest, 122 mm lowering at 4.7 rad/s | 16 of 16 stopped | Light, existing kinds |
| **N33** | **Two senders on one bus** (0.05 to 0.3 rad apart), and **a pause of 5 to 50 ms followed by a burst** | Two senders under 0.2 rad: nobody. Pause of 15 ms: 3 mm. Over 20 ms: stop and cut | Two senders found in about 12 ms with a leaky count. No stop below 15 ms | Light |
| **N34** | **Drive is wrong about itself.** Supply reading times 0.7 to 1.3; `servo` settings back at the maker's defaults | Too low a reading is the open question. Defaults: 7.5 mm error, swings at 3.4 Hz, nobody notices | Every reading fault stopped. The defaults found by the settings check | Light |
| **N35** | **Two mechanical faults.** A clamp that weakens by a tenth for each 20 mrad of slip; gear jammed, moving and at rest | Clamp: noticed at the third slip, then **dropped by our own reset**. Jam: noticed in 10 to 20 ms, arm stays up | Clamp: many arms held with rule B1 | Light |
| **N36** | **Alarm for the slipped arm clamp.** Not the fall, which is certain. Compare the force flange with the expected weight, on healthy runs and on 4 runs with the clamp open | Seen within about 0.1 s near level, blind beyond about 62° from level. A person lifting the arm looks the same | No stop of healthy work. Otherwise use it only in the start test | Light |

## Rules that must change, and the fault that proves each

"Now" means that reading alone justifies it. "Test" means: run the named fault with the old and the new rule before deciding.

### Stop board

| Id | Change | Proof | When |
|---|---|---|---|
| **B1** | **Treat a sudden jump of the joint angle as a bad sensor, not as motion:** close the brake, reset once it grips. A jump shows as speed at the joint that the motor angle does not show. Change three lines together: `watcher.c:53` (cross rule), `:54` (over 10 rad/s) and `:57` (faster than ordered). Keep the reset at once when the motor angle shows the speed too | Joint sensor slipped: today 16 of 16 were stopped first by line 54, with a reset at once and the branch cut. **Must not get worse: N3, N13, motor sensor slipped.** Refuse it if any motor fault moves the hand over 25 mm further | Test: trial A below |
| **B2** | **A problem without a rule yet.** The drive's own torque report alone decides "keep holding" (`watcher.c:57`), and a backwards motor reports that it is helping. But the same report tells a person's push from a runaway. Name a second witness first, for example the force flange | N3 at 180° with the voltage rule off, N13a, and the jobs with a pushing person | Design first, then test |
| **B3** | Processor watchdog: 600 counts instead of 40, so 71 to 81 ms. The slowest timer chain needs about 65 ms, so 5.6 ms are left | N2 | Now |
| **B4** | Contactor rule on current alone, above the sensor's error. Store the zero reading before each start, then use about 1.5 A for 1 ms. Keep the sign: current *into* the battery after a good cut is healthy | N8 | Now. The value needs a bench check |
| **B5** | After a stop by button or timer, check that Q7 opened. Start when the second delay is *seen* to have ended. Until then, up to about 61 ms, holding current is healthy | N8, N25a | Now. The draft firmware does not read that pin yet |
| **B6** | Leaks. **At the start:** a check of its own, as a share of the voltage in front of Q7, not a fixed 30 V. **While running:** about 3 A for 1 s, not counted while the clamp is on | N7, trial B below. The slow rule must first pass stored healthy runs with report errors of 0 to 5 A | First part after measuring the idle draw. Second: test |
| **B7** | Read three signals that are already planned: voltage before and after Q7, the driver's fault pin, the clamp's temperature. Alarm at 1 V across Q7 for 5 ms, except during slow charging. A healthy drop is 77 A × 4 mΩ = 0.3 V | N8 with 0.1 to 3 Ω and a 300 W job. By hand found from 0.13 Ω | Test for false stops |
| **B8** | A "too low" rule for the 24 V brake rail. A trip voltage for the power watcher, below 24.8 V. The watcher needs a hold-up capacitor or its own wait of 3 ms, or it undoes B10 | N5, N28b, N31 | Rail: now. Watcher: value and wait from N5 and N31 |
| **B9** | Health timer 0.5 ms, changed in the timer chip *and* in the firmware (`lapse_us`, `stopboard.c:17`). Decide how long the stop wire must be open before the drive obeys, and write down the cost of waiting | N6 | Test |
| **B10** | Let the 20 V rule wait 3 ms while running. Today one bit, "branch over 20 V", serves the start and the run (`stopboard.c:163`). Split it | N31, together with B8 | Test |
| **B11** | Turn on the angle limits of the board, placed one stopping distance before the end block. Trip only while the joint moves further out, or it trips again at every start | N18, N1 | Test. The draft firmware has no such rule yet. Decide how a person brings a joint back |
| **B12** | Fast clamp rule at 38.8 V instead of 39.3 V. That leaves 0.6 V instead of 0.1 V | Healthy braking runs, together with R10 | Test |
| ~~B13~~ | **Dropped.** Three missed answers instead of four at 250 orders a second gain 4 ms. At 5 % loss they cost a false stop every 1.4 s on 24 joints, against 28 s today | N15 shows the rates | No |
| **B14** | After "no brake current" with a healthy drive, keep the drive holding for 110 ms instead of 45. The careful handover may be better, but today it serves ordered stops only ([4](part-04-REVIEW.md)) | N11 | Test |
| **B15** | A branch voltage that stays lost while running counts as an ordered cut, so that B4 looks at the current. Use the 3 ms wait of B10. Otherwise one hard short elsewhere cuts every healthy branch | N8 at rest, N31 | Test |

### Start test, in this order

| Id | Change | Proof |
|---|---|---|
| **S1** | No brake opens before the watcher is awake and has compared both angles. The draft firmware does this, the simulated board does not | N3, N4, N13 |
| **S2** | Compare firmware, chip number, address and *every* setting with a file for that joint. Treat NaN as a value | N13, N19, N34 |
| **S3** | Compare the joint angle with the one stored at the last clean stop. Allow about 0.05 rad: play (up to 0.030) and gear twist (up to 0.021) move a healthy arm that far. Set the drive's position to the "nearest" turn, never "exact", which wipes the evidence | N4, N35 |
| **S7** | Refuse a motor temperature below −20 °C. Compare the resistance of the three motor wire pairs. Time the slow charging up to 63 % of the voltage in front of Q7: about 39 ms healthy, 21 ms with one capacitor lost. A fixed mark of 25 V would mislead: a battery at 28.8 V needs 79 ms, or 43 ms with the capacitor lost | N9, N29, N30, trial B |
| **S6** | Measure the delay between brake and reset. Refuse under 33 ms. The design's own range starts at 33.88 ms, and the slowest healthy brake needs 31.85 ms | N25a |
| **S5** | One joint at a time, all others quiet: reset lead, stop wire, brake, small motion. **The arm rests on something,** because the first brake opens untested. Check direction *and* size | N13, N19 |
| **S4** | **Prove the motor angle, still on the rest.** The brake sits on the motor shaft, so it must be open for this. On a rest the test shows direction only: an error between 45° and about 88° still passes | N3 |
| **S8** | **The size test:** hold the arm just above the rest in one known pose. Compare torque and flange with the expected weight. Enter the true load after each tool change | N3, N12, N36 |
| **S9** | **Only now test the brake.** Load it to about 40 N·m in total, gravity counted in, not 17.3. Repeat with only one of its two switches open. The value 40 is a proposal. A hot weak brake holds only 42 | N3, N11 |

### Drive firmware

| Id | Change | Proof |
|---|---|---|
| **D1** | Refuse NaN in position, speed, torque and the two gain scales. **Allow it in the limits:** our own order sends "no torque limit" as NaN every time (`joint/image/chip.py:26-27`). The time limit must be a number above 0 and at most 50 ms. Check at the bus entry (`moteus_controller.cc`), because the maker's own code uses a NaN time limit inside. Do the same in the robot computer | N16, and healthy runs |
| **D2** | After *every* reset stay locked until a stop arrives ([lock study](../followup/lock-after-reset.md)). Keep fault 33 on record, and do not start that drive again | N29 |
| **D3** | An impossible motor temperature is a fault. The temperature stop must also be switched on | N29 |
| **D4** | Count old order numbers with a leaky counter, so that two senders show | N33 |

### Robot, and people

| Id | Change | Proof |
|---|---|---|
| **P1** | Plan how to free a trapped person before any powered test. After a stop on a contact, ask a person before pushing again | N1 |
| **P2** | A dead balance computer needs an answer other than "every brake closed, every supply off" | N26 |
| **P3** | The planner itself writes the number in each order, so that a dead planner shows | Existing case "one order repeated for ever" |

### On the drawing, no simulation needed

- Key, flat or pin on the arm's clamp. Joint sensor on the arm, past the last clamp. A second holder needs a clamp of its own.
- Motor magnet and drive board fixed so that neither can turn.
- Main fuse at the battery. Decide whether the frame is joined to battery minus. A resistor and clamp on every wire that leaves the board.
- Plugs that do not fit the neighbour. Stop wire in another cable than the wires that report its loss.
- A seal between gear grease and brake. Paint marks on every screw in the load path.
- A separate limiter for each joint sensor's supply.

## Two trials that decide rules

**A. Is a jump of the joint angle a sensor or a movement?** (decides B1)

- *Why:* today a slipped joint sensor makes the board reset a healthy drive and cut its neighbours.
- *Method:* "joint angle sensor slipped" and "motor angle sensor slipped", 16 machines each, plus the jobs with a pushing person. Three rule sets: today; line 53 changed; lines 53, 54 and 57 changed. Add slips of 0.03 to 0.05 rad. The stored runs drew none below 0.056, and by hand those stay under the 10 rad/s limit.
- *By hand:* a jump of 0.1 rad looks like 0.1 / 0.005 s = 20 rad/s. Line 53 alone changes 0 of 16. With 53 and 54 only, line 57 still resets at once when the jump goes the way the motor pushes. With all three: no reset before the brake grips, and most cuts gone. The gain in distance is small, 14 mm at worst.
- *Would change our minds:* any motor fault over 25 mm further, or a new false stop.
- *Load:* light. *Priority:* 1.

**B. Do the new start checks pass every healthy battery?** (decides B6 and S7)

- *Why:* a start check that is too strict locks out a good robot.
- *Method:* slow charging at 28.8, 31.5 and 37.8 V, idle draw 0 to 5 W a drive, capacitors ±20 %. Healthy, one capacitor lost, leaks of 10 to 100 Ω. Slow charging must first be added to the joint model.
- *By hand:* a fixed 30 V refuses the low battery and is a tie at 31.5 V. A share of 80 % finds a leak below 15 × 0.8 / 0.2 = 60 Ω. But two idle drives at 5 W each (an estimate) pull a 28.8 V battery down to 22.0 V, which is 76 %. So 80 % would also refuse a healthy robot, unless the drives draw less while in reset. A share of 70 % passes it and finds leaks below 35 Ω.
- *Would change our minds:* an idle draw so large that no share separates a leak from a healthy branch.
- *Load:* light. *Priority:* 2.

## Where the parts disagreed

| Question | Decision |
|---|---|
| Does a short block the last cut? | **In the model only** (R8). Part 9's review blames the design. The rule on paper and the draft firmware use current alone. Their own weakness is the 0.5 A limit |
| Contactor limit of 3 A? | Too high. A dead short behind the 15 Ω charging path draws 37.8 / 15 = 2.5 A, and 28.8 / 15 = 1.9 A with a low battery. So: remove the zero error, then about 1.5 A. This also assumes that this current passes the sensor, which is not written down |
| Simulate the slipped arm clamp? | Not the fall. Only the alarm (N36) |
| Open motor wire: 1 to 3 ms, or 13 to 76 ms? | The long times come from older checks. N9 settles it |
| Lost capacitor: 61 V? | Only if the backup diodes are gone too (N30) |
| Reversed motor: which rule? | The cross rule at about 35 ms, not the speed rule |
| "Hold the brake for longer" or "reset at once"? | Both are right for different faults. Trial A plays both groups. B2 stays open until a second witness is named |

## Left out on purpose

| Failure | Why |
|---|---|
| Slightly weaker magnets, worse wire joint, rising friction, slow sensor creep, off-centre joint magnet | The sum already says "nobody notices". Log the values at each start |
| Phase touching the frame | Decide the frame question first |
| Loose base, twisted output shaft, skipping teeth, growing play | Inspection, a steel shaft, or no known numbers |
| Brake disk slips, or grips only at some angles | The arm falls by hand. By another sum the screws must lose 91 % of their squeeze first. Mark them and push at several angles |
| Partly rubbed brake wire, shorted turns in the coil | Once hidden, the first equals "minus switch stuck on". The second needs a bench |
| Motor loose from its mount, brake still on the gear | The sum gives about 65 mm, then held |
| Too much voltage on the board; bus chip blocks the bus | A circuit question; and the same effect as N27 |
| Random wrong angle words, magnet gone, magnetic field of the brake coil | No known numbers. Measure the field first |
| Save cut short, restart loop, one crash in many drives | 0 mm; ended by the board; close to N26 |
| Voltage jump when the branch switches on | Ask for 95 % of the voltage after slow charging |
| Weak cells, burning cell, swapped plus and minus, short before the fuse | Battery specification, main fuse, checklist |
| Planner dead, orders mixed up inside the computer, robot hung with balance on | Known result, missed by construction, or a rule: no balancing without force from the floor |

## Order of work

1. Write the rules marked "now" and the drawing changes. They need no computer time.
2. Repair R1 to R4. Without R1 no distance counts. Repair R7 before N6, or its short gaps give wrong results.
3. Run what needs no new fault code: N7, N17, N20 and the first half of N3.
4. Run trial A for B1. Name the second witness for B2.
5. Then the rest of N1 to N12. The robot runs wait until the one-joint rules are settled.

## What this page does not show

- **Whether any of it is true in hardware.** No joint exists.
- **How often anything happens.** The parts searched and found cases, not rates.
- **That the hand sums are right.** They mostly use one middle machine and leave out play and most friction. Each part explains its own sums.
- **A complete list.** Heat over hours, water, two boards failing from one cause and service mistakes were hardly studied.
- **That the corrected rules work.** None was run. The review did not check N16 to N36 one by one.

## Changed after review

*2026-12-23. We opened the [review](NEWFAULTS-REVIEW.md) and the code lines it names. All nine of its rule corrections stand. In four places our own reading goes further, or differs.*

**Taken over**

| What | Before | Now |
|---|---|---|
| D1 | Refuse every order that is not finite. That refuses our own healthy orders | NaN allowed in the limits |
| B6, start | Fixed 30 V. A healthy battery at 28.8 V can never pass | A share of the battery voltage |
| B6, running | "2 to 10 Ω found" | 2 to 8 Ω, and clamp time left out |
| B1 | Changed the cross rule only. The stored runs were stopped by another line | A jump counts as a bad sensor |
| B2 | Written as a rule | An open problem: no second witness named |
| S4 | Prove the motor angle before any brake opens. Impossible, because the brake holds the motor shaft | Rest the arm, open, check direction, then size (S8), then the brake (S9) |
| Brake test | 17.3 N·m. A brake of 18 passes and in practice never stops the arm | About 40 N·m, a proposal |
| S6, S7 | 34 ms; a charging time without its mark | 33 ms; time to 63 % |
| B8, B10 | Worked against each other | Both need the wait, and are tried together |
| B11 | "Now" | "Test", and it trips only while moving out |
| B13 | Test | Dropped |
| B14, B15 | Missing | Longer wait after "no brake current"; a lost voltage counts as a cut |
| N3, N5 to N8, N10, N11, N14, N25, N31 | | Pass marks or cases corrected in the rows |

**Where we differ from the review**

1. **B1 needs a third line.** The review changes lines 53 and 54. Line 57 sees the same false speed after the same two ticks. It resets at once when the drive's torque points the way of the jump. Code reading, high confidence.
2. **A share of 80 % is too strict for B6,** if the review's own idle draw of 5 W a drive is right. At 28.8 V: V × (28.8 − V) / 15 = 10 W gives V = 22.0 V, or 76 %. Hand sum, high confidence. The 5 W is an estimate.
3. **N3 needs another pose.** The review plants the weak brake more than 55° from level. If the push points down, the weight helps it: at δ = 60° the brake then carries 8.65 N·m plus half the weight. The brake of 10 N·m hides only below 2.7 N·m of weight, beyond about 81° from level. So we use a hanging or supported arm. Hand sum, high confidence.
4. **B15 needs the wait of B10.** Without it a short on one branch, which pulls the shared supply under 20 V, would cut the healthy branches too. Code reading and part 9's sum, medium confidence.

**Not changed:** the fifteen faults N1 to N15 stay in the list, and so do the repairs R1 to R20. The review confirmed them by reading.
