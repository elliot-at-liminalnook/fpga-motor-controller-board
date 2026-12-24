# Desk review: `joint/drives.py` and `joint/host.py`

## Verdict

**The units, signs, gear side and step order are right. Three things around them are wrong or doubtful, and two of those touch published numbers.**

1. A drive that was reset or has "crashed" goes on running its program inside the model. The recorded results show this. It makes the "drive crashes in motion" row look worse than it should.
2. When the robot computer slows a joint down after a stop, it leaves out the torque needed for slowing down. The healthy stop becomes longer, by about 13 mm in our hand estimate. Every distance "beyond a healthy stop" for a drive that let go then looks too small.
3. The drive's own `supply_cut` fault does nothing. No published run uses it.

How this was checked: by reading the code, by hand sums, and by looking up rows in result files that already existed. **Nothing was run.** All distances are from our simulation or our hand estimates, never from hardware.

Words used here:

- **Feed-forward**: torque the robot computer adds to an order because it can work it out beforehand, for example to carry the load.
- **Health wire**: a line the drive toggles while its program runs well.
- **Beyond a healthy stop**: how much further the hand goes than in a planned stop of the same machine at the same moment.

Paths are relative to `independent/commercial/joint/` unless they start with another folder.

## Suspected bugs

### 1. A reset or crashed drive still runs its program

**Where.** `drives.py:65` orders the reset through `jc_reset`. That only switches the transistors off (`core.cpp:19`). The control program is skipped only when it is frozen or its supply is dead (`studies/capstone/joint.hpp:78`), not after a reset. Then:

- `image/level1.py:47-49` takes the health wire from the program's own counter and does not ask whether the drive was reset. The older `HostDrive` does ask (`core.cpp:27`, `lives`).
- `drives.py:76` hands the program's fault code to the scorer, also after the reset.
- `cases/scoring.py:60` credits such a code to "drive error check", even when a reset came first.
- The "crash" fault uses the same reset (`cases/level1.py:47`).

**What it should do.** A chip held in reset runs nothing. Its health wire should stop with the reset and it should report no new fault code.

**Evidence in the recorded results** (`cases/results/level1-confirmation.json`, our simulation, 16 machines):

| Fault | Noticed, ms, middle / worst | Beyond a healthy stop, mm, middle / worst |
|---|---:|---:|
| Drive clock stopped | 0.2 / 0.2 | 8.6 / 17 |
| Drive crashes in motion | 0.7 / 8.9 | 9.7 / 25 |

Both faults should silence the health wire at once. After the crash it goes on until our voltage rule trips on the missing current. On machine 15 the health timer was not first: the watcher noticed the silent bus after 8.9 ms.

The row "stop wire stuck at run", machine 0, shows the same thing from the other side: reset ordered at 96.40 ms, then "drive error check, error 75" at 96.65 ms. A chip in reset cannot report an error.

**Hand example.** Machine 11 was lowering at 3.0 rad/s when it crashed.

- The crash was noticed at 4.10 ms. The same machine with a stopped clock was noticed at 0.15 ms. The brake came 31.45 - 27.45 = 4.0 ms later.
- Until the brake grips, the joint falls faster. Free fall gains at most 17.28 / 0.308 = 56 rad/s², so about 1.6 rad/s in 28 ms.
- Extra distance: 4.0 ms x 4.6 rad/s x 0.4 m = about 7 mm.
- Recorded: 25.2 mm beyond a healthy stop. Corrected: about 18 mm.

**What would move.**

- The crash row gets better: noticed after about 0.2 ms, worst distance nearer 18 mm.
- Machine 11 comes back under 25 mm, so "699 within 25 mm" in VIRTUALJOINT.md would become about 700.
- Rows where a reset comes before the stop wire lose a false "drive error check" entry. The first one to act does not change there.

The error is on the cautious side.

**Confidence: high.** The code path and the recorded times agree. The corrected distance is an estimate.

### 2. The slow-down after a stop has no torque for slowing down

**Where.** `host.py:40` plans a slow-down at 100 rad/s² but sets the acceleration to `0.`. `host.py:41` works out the feed-forward from that zero. In normal motion the same line does include the acceleration.

**What it should do.** Use `a = -d` while the slow-down lasts and 0 after it. The robot computer chose this slow-down itself, so it knows the number. If the omission is meant, the page should say so.

**Hand example.** Job "lower", planned stop at 0.75 s, nominal machine, rigid gear.

- Speed: 1.875 x 1 rad / 0.4 s = 4.69 rad/s downwards.
- Inertia at the joint: 0.18 + 5.69e-4 x 15² = 0.308 kg m².
- Missing torque: 0.308 x 100 = **30.8 N.m**. With the load that is 48 N.m, or 48 / 15 / 0.083 = 39 A. The limit is 60 A, so the drive could do it.
- Stiffness is 400 N.m/rad. The joint settles towards an error of 30.8 / 400 = 77 mrad. Natural speed is sqrt(400 / 0.308) = 36 rad/s, damping 0.7.
- The brake grips about 28 ms after the stop, 26 ms after the robot computer was told. By then the joint is about 21 mrad behind its order and 1.25 rad/s too fast.

| | With the torque | As coded |
|---|---:|---:|
| Speed when the brake grips | 2.09 rad/s | 3.34 rad/s |
| Way until then | 99 mrad | 120 mrad |
| Way under the brake, at about 300 rad/s² | 7 mrad | 19 mrad |
| Sum at the hand | 42 mm | 56 mm |

The published healthy stop is 62.87 mm (SPEC.md). The sum leaves out play, gear twist and the slow rise of the brake, so 56 mm is a fair match.

**What would move.**

- The healthy stop at top speed gets about **13 mm shorter**. For the faster job "fast down" (6.25 rad/s) the same sum gives about 16 mm.
- A frozen drive hears no orders, so its own distance stays the same. The distance *beyond* a healthy stop therefore grows. In SPEC.md, 40.0 mm at 0.75 s would become roughly 53 mm.
- Fewer runs would count as within 25 mm. The table for top speed downwards (44 of 320) is hit hardest. Joints that hold still do not change.

The error flatters faults where the drive lets go.

**Confidence: high** that the code does this. **Medium** that it is a mistake and not a choice. **Medium** on the 13 mm, because the sum treats the gear as rigid.

### 3. `supply_cut` is accepted and then undone

**Where.** `drives.py:72-73` passes the fault on and it opens the supply (`openstack/twin/twin.cpp:32`). The next `advance` sets the supply again from `x.lead` (`core.cpp:25`). `core.py:73` never sets `lead`, so it is always true (`parts.py:20`). `lead_on` stays true as well, so the supply model is not told either.

**What it should do.** Remember the cut, use it in `advance`, and set `lead_on` to false. Or raise `KeyError`, which this project counts as "not tested".

**Hand example.** Fault at 0.700000 s. The next step starts at the same time, writes "connected" and draws current as before. The supply is open for 0 µs.

**What would move.** Nothing published. The fault list uses `lead_cut`, which `cases/play.py:35,51` does correctly around the drive. The danger is a later study that uses `supply_cut` and reports "no effect".

**Confidence: high.**

### 4. The older drive falls silent when its stop wire opens

**Where.** `drives.py:66` treats an open stop wire like a reset. After that `report()` returns nothing (`drives.py:61`), because `core.cpp:27` marks the program as not alive.

**What it should do.** The repaired program only lets go. It goes on answering, with fault 66. `image/level1.py` does this correctly.

**Hand example.** Stop wire open at t: transistors off at t + 2 x 50 µs = t + 0.1 ms, which is fine. The next question, at most 2 ms later, gets no answer where a real drive would answer "fault 66".

**What would move.** Only runs with `HostDrive`: the 16 runs of the "voltage that the program believes" table. The board may log "drive has gone quiet" and reset earlier. The transistors are off either way, so distances should hardly move.

**Confidence: high** on the code, **low** that any number changes.

## Hidden assumptions

- **The robot computer never corrects the sag of the gear.** It orders motor angle = 15 x joint angle. The loaded joint hangs lower by gear twist plus half the play: 17.28 / 1614 + 0.010 / 2 = 15.7 mrad, or 6.3 mm at the hand. With half the stiffness, 30 mrad of play and 6 % more load it is 15 mm. So "past the plan" is not zero for a healthy joint. The recorded row "motor angle sensor noisy" shows it: 16 times no effect, yet 2.5 / 21 mm past the plan. The host has the joint sensor but uses it once, at the start.
- **The position inside one motor turn is known perfectly.** `host.py:38` says so. Only whole turns are looked up.
- **The robot computer never reacts to a silent drive.** `Host.hear` acts on the board's message or on a reported fault. Silence is left to the board.
- **It reads the first answer 0.3 ms early.** `core.py:67-68` hands over the report when it is taken, not when it arrives. It is used only to find the turn, while the brake is closed, so no result changes.
- **Orders are 0.3 ms old when they arrive** and are not corrected for that. At 4.69 rad/s this is 1.4 mrad, or 0.6 mm. That is realistic.
- **Reset is final.** The model has no restart. The file says so.
- **`peak_a` counts from power-up** (`drives.py:76`). A current peak before the fault is reported as the peak of the run.
- **`timeout_s` inside an order is ignored.** The time-out is fixed at the start, 50 ms. The host never sends one, so nothing is wrong today.
- **Nominal machines share their noise.** `data.heavy()` always has seed 1, so the three joints of `leg.py` have the same noise in the drive and in the sensors. Machines drawn for the big tables have their own seeds.

## What is right, and how it was checked

| Point | Check |
|---|---|
| Smooth motion formula | Speed and acceleration in `host.py:9` are the exact derivatives of the position |
| Gear side of the orders | Position and speed x 15, torque / 15 (`host.py:42`). Motor inertia x 15² at the joint, then / 15, gives inertia x 15 at the motor. Correct |
| Sign of the load | Positive lifts. Feed-forward is +17.28 cos q, the link feels -17.28 cos q (`load.py:14`), and `place` gets the positive value |
| Slow-down path | Position and speed in `host.py:40` agree with each other, for both directions and for speed 0 |
| Finding the turn | Largest error by hand, soft gear and 30 mrad play: 0.038 rad x 15 = 0.58 rad. The limit is half a turn, 3.14 rad |
| Clock rate | `drives.py:49` gives the bench and the maker's code the same 20 kHz |
| Reset time | Order at t, transistors off at t + 11.28 µs, inside the 50 µs step |
| Frozen program | The duty stays as it was, and the guard acts at the first control step after 200 µs, so 200 to 250 µs |
| Random numbers inside one drive | Current channels, supply reading and angle sensor use separate streams (`studies/capstone/joint.hpp:43,51`) |
| Supply current | Mean over the step, positive into the drive |
| No foresight | The host uses the nominal load, not the machine's own. It hears of a stop 2 ms late |

**Not covered:** the maker's own code, the motor solver, the board's rules and the brake model were read only as far as these two files needed.

## A test for each bug

1. **Reset silences the drive.** Hold still, order a reset at a known time, run 5 ms more. The last health edge must be no later than the reset plus one control step, and the fault code must stay 0. Also play "crash" and "clock stopped" at the same moment on one machine: the times until noticed must agree within 0.1 ms. Today they differ by up to 8.7 ms.
2. **The slow-down carries its own torque.** Stop "lower" at 0.75 s. While the ordered speed falls, the feed-forward at the joint must be the load plus 30.8 N.m, within 1 %. Then compare joint and ordered angle 26 ms after the halt: the error should have changed by less than about 5 mrad. The hand sum gives 21 mrad today.
3. **A cut supply is cut.** Inject `supply_cut` while holding. The branch current of that drive must be zero in every later step, its capacitor must fall, and the supply's energy account must still close. Or the call must raise `KeyError`.
4. **An open stop wire is answered.** Open the stop wire on both level 1 drives and ask 2 ms later. Both must answer with fault 66, and the transistors must be off within two control steps.

## Experiment card

- **Question:** how far do the published distances move once bugs 1 and 2 are repaired?
- **Why it matters:** "within 25 mm" is a headline number, and bug 2 makes the yardstick itself too long.
- **Method:** repair both. Repeat the 16-machine tables, random moment and top speed, with the same seeds. Compare row by row.
- **Expected by hand:** healthy stop of "lower" at 0.75 s falls from 62.9 mm to about 50 mm. Frozen drive beyond it rises from 40 mm to about 53 mm. Crash is noticed after about 0.2 ms.
- **Would change our minds:** the healthy stop moves by less than 4 mm. Then gear twist or the brake hides the missing torque, and bug 2 does not matter.
- **Load:** heavy for the tables, light for the single "lower" run. **Priority:** high for the single run, then decide.
