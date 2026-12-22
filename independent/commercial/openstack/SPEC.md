# One open test environment, from one joint to a 48-joint robot

Written 2026-12-22 02:27 UTC. For four builders: `twin/`, `robot/`, `interface/`, `path/`. The plain-English version is [OPEN-PATH.md](../../../docs/independent-commercial/OPEN-PATH.md).

**The design in one line.** A test script talks to drives in the maker's own CAN FD frames. Behind the frames sits either a simulated drive at one of three levels of detail, or later a real one. Simulated drives push on one rigid-body robot at the gear output.

**It already works end to end for one joint.** The maker's real firmware, in its emulator, answered 500 of 500 frames from our existing joint class and swung a simulated arm. See [What we proved first](#1-what-we-proved-first).

Read [RULES.md](../RULES.md) first. If this file and your brief disagree, follow your brief and say so in your report. MUST marks what another builder relies on. Everything else is advice.

## Words used

- **Drive**: board and program that run one motor. **Host**: the robot's main computer.
- **Frame**: one message on the CAN FD bus. **Seam**: a place where two parts meet and either can be swapped.
- **Rotor side / joint side**: before / after the gears. **Play**: free movement in gears.
- **Truth**: values only a simulator knows. Controllers and scripts never see them.
- **URDF**: a common open XML file for a robot's links, joints and masses.

## 1. What we proved first

Commands and sources are in the [appendix](#appendix-probes). One run each, on a shared computer with a load of about 20.

| Question | Result | Label |
|---|---|---|
| Can the maker's frames drive the real firmware in simulated time? | 500 of 500 answered. Link error 0.58–0.70 mrad RMS on a 0.6 rad swing | vendor code executed, our joint |
| How slow is that? | 17–20 s per simulated second, one joint | same |
| How slow is firmware code on the switched motor? | 0.27–0.47 s per simulated second per joint. The three-joint arm took 1.3–1.6 s | vendor code executed |
| How slow is a reduced 48-joint robot? | 0.11 s per simulated second at 50 µs steps, flat model, [`robot.c`](../studies/fleet/robot.c) | our simulation |
| Does Python cost too much? | Under 180 µs per joint and control cycle, probe bookkeeping included: about 4 s per simulated second for 48 joints at 500 Hz. 40,000 calls into C, enough for two parts at 50 µs, took 0.06 s | our simulation |
| How often must drives and robot exchange torque? | At 50 µs, peak gear torque is within about 1% without play and 6% with it. At 1 ms it is up to 25% low | our simulation |

**The first useful catch.** With `kd` 0.6 and the default 100 Hz current loop, the drive shook at 162 Hz with 1.37 N·m RMS of gear torque error. The arm still followed within 0.7 mrad and no fault was raised. Lower damping cut the error to 0.004 N·m; faster loops cut it to 0.008. *Hand check:* the lags of a 100 Hz loop, a 400 Hz filter (each taken as one simple lag) and 1.5 control periods add to 90° near 180 Hz, close to the 162 Hz seen. This is scenario `ring`, and every level must reproduce it.

**What the exchange test cannot promise.** With play and a light link, two runs at different step sizes drift apart in detail. Compare peaks, averages and pass or fail there, never point by point.

## 2. What exists, and what to do with it

"Works" means we ran it or its tests today, or its own report shows passing tests, as marked.

| Existing part | State | Decision |
|---|---|---|
| [`bench/`](../bench/README.md) switched motor, bridge, sensors, gear, faults | Works, ran today. Checked by its authors against two other solvers | **Keep.** Physics for level 1. Do not copy `plant.hpp` |
| [`emulator/`](../emulator/README.md) moteus firmware in the maker's processor model | Works, ran today. Within 0.5% of published step lengths for release 1.2.1, about 6% off the maker's table for our pin | **Keep.** Level 0 |
| [`firmware/`](../firmware/README.md) our additions inside moteus | Reported working in the emulator | **Keep.** Any image can be loaded at level 0 |
| [`adapters/moteus`](../adapters/moteus/README.md) | Works, ran today | **Keep.** Level 1 control code |
| `adapters/vesc` (GPL), `odrive`, `simplefoc`, `reve` | VESC and Revision E ran today | **Freeze.** Load at run time only. Never link or copy into `openstack/` |
| `studies/capstone` three-joint arm with real firmware per joint | Works. 14 tests passed today | **Reuse** `joint.hpp` for level 1 and `arm.hpp` as a robot check |
| `studies/fleet` flat robots and CAN FD timing | Works. 9 tests passed today | **Reuse** `bus.py` for timing, `robot.c` as a check. No new features |
| `studies/brushed/onejoint` one joint class over four drives | Works. 35 tests passed today | **Copy once** into `interface/`. This becomes the command API |
| `studies/commission` automatic set-up, hidden truth in another process | Reported working | **Reuse** the method when fitting real joints |
| `studies/tasks`, `studies/faults` | Reported working | **Reuse** task limits and fault cases as scenarios |
| `studies/telemetry` fault naming | Reported working | Leave alone |
| `measurement/` bench recording format and scoring | Reported working. No recorder for a real drive | **Keep.** `path/` adds to it |
| Pin `e77d0b5`: `sim/01`–`30` circuit lessons, `sim/14` FPGA code with a motor, `revb/`, `revc/plant` arms, `reve/lab` | Read only, not run here. Each has its own case format and serves custom hardware | **Do not connect.** Use as references |

## 3. The levels

| Level | Name in files | What runs | Trust it for | Never use it for | Speed target per simulated second |
|---|---|---|---|---|---|
| 0 | `chip` | Compiled firmware in the maker's processor model, maker's small motor | Frames, settings, timeouts, step timing, firmware changes | Small currents, bridge effects, any other motor | 20 s per joint |
| 1 | `switch` | Maker's control source, switched bridge, sensors, gear | Current and torque accuracy, tuning, encoder and sensor faults | Processor overload, bus code, frozen background code | 0.5 s per joint |
| 2 | `joint` | Our short model of drive, motor and gear | Motion, contact, many joints, long runs, many varied units | Currents below about 1 A, new firmware behaviour, new faults | 0.02 s per joint |
| – | `real` | A real drive | What it measured | Anything not measured | real time |

**The robot model is not a fourth drive level.** It is the other half of every run. Any joint may run at any level, so a 48-joint robot can have one knee at level 1 and 47 joints at level 2.

**Level 0 has a fixed motor.** The maker compiled in one motor (0.047 Ω, 28.6 µH, 7 pole pairs). So all cross-level checks use the joint `mj5208` with that motor.

### How each level is checked against the one below

Limits were chosen here before the results exist. They are our judgment. Do not loosen one after seeing a result; report the miss.

| Gate | Compare | Scenario | Pass |
|---|---|---|---|
| G0 | Level 0 against the maker's published hardware timing | existing `tests/test_emulator.py` | Existing limits |
| G1 | Level 1 against 0, after giving level 1 the command delay seen at level 0 | `swing`, `hold` | Joint angle within 1 mrad RMS. Mean motor torque within 3% of the drive's torque limit |
| G2 | Level 2 against 1 | `swing`, `hold`, `hit` | Joint angle within 1 mrad RMS. Peak gear torque within 10%. Contact impulse within 5% |
| G3 | All levels | `ring` | Rings at `kd` 0.6, quiet at 0.15. Frequency within 15% of level 0 |
| G4 | Levels 1 and 2 | `slip`, `freeze`, `silent` | Same event: runs away, stops or holds. Time to the drive's fault within 20% |
| G5 | Robot against closed-form two-link arm, `arm.hpp` and Bullet | direct calls | Accelerations within 1e-9, 1e-8 and 1e-4, relative |
| G6 | Robot with ideal torque | `fall`, `land` | Energy change below 1e-4 of the energy exchanged. Landing speed within 1% of √(2gh) |
| G7 | Level 2 with robot, against `studies/capstone` | `arm_reach` | Hand path within 0.5 mm RMS on the nominal unit |
| G8 | Step size | every scenario | Halving 50 µs changes no pass or fail, and no scored number by over 5% |

A level that fails a gate is still usable for scenarios outside that gate. Results MUST list which gates the build passed.

## 4. Seams

Python calls C or C++ through `ctypes`. Arrays are `numpy.float64`, updated in place. Import as `independent.commercial.openstack.<part>`, from the repository root.

### 4.1 Units and signs

- SI everywhere: rad, rad/s, N·m, A (peak phase), V, kg, m, s, °C. Names end in the unit, using `bench` key names (`ratio`, `k_nm_rad`, `backlash_rad`).
- Two exceptions: frames use the maker's units (turns), and drive settings keep the maker's names and units.
- Positive torque increases the angle. Joint angle zero and axis come from the URDF.
- `rotor angle = sign × ratio × joint angle`, plus wind-up and play.
- Time is seconds from the start of a run, as `float`. Only `interface/run.py` and `path/live.py` may read a real clock.

### 4.2 The cut between drive and robot

The cut is the **gear output shaft**. Everything on the motor side belongs to the twin: rotor inertia, gear friction, play, gear spring. Links, joint bearing friction, gravity, contact and joint end stops belong to the robot.

- URDF link inertia MUST NOT include the spinning rotor. It MUST include the actuator's own mass.
- The robot applies `+τ` to the child link and `−τ` to the parent.
- Left out: turning momentum of rotors carried by a moving link. For a rotor in line with its joint this is about 1/ratio of the reflected-inertia torque, 11% at 9:1. Do not use for gears below 6:1 without adding it.

**One exchange step**, `h` = 50 µs by default. `run.py` does exactly this:

```
1. If this is a control tick, resume the script. Give its frames to the bus model.
2. twin.push() every frame that reaches a drive before t+h, with its exact arrival time.
3. twin.advance(t+h, q, qd, tau)   # link angle runs on at speed qd inside the step; tau = mean gear torque
4. robot.step(h, tau)              # speed first, then angle with the new speed; updates q, qd in place
5. twin.pop() replies, delay them on the bus, put them in the script's inbox.
```

`h` MUST divide the control period. Never exceed 100 µs with play, or 200 µs without.

### 4.3 Twin

```python
class Twin:                                    # openstack/twin/__init__.py: open(joints, seed) -> Twin
    names: list[str]
    def advance(self, t_end, q, qd, tau): ...  # joint side, length n. Fills tau
    def push(self, j, t, id, data): ...        # one CAN FD frame reaches drive j at time t
    def pop(self): ...                         # -> [(j, t, id, data)] frames the drives sent, t = when queued
    def fault(self, j, kind, on, value): ...   # raises KeyError if this level cannot do it
    def truth(self): ...                       # -> array n x len(TRUTH), for scoring only
    def close(self): ...
TRUTH = 'rotor_rad rotor_rad_s iq_a motor_nm gear_nm bus_v bus_a winding_c fet_c enabled fault'.split()
```

`open()` takes resolved joints (4.6) of any mix of levels and hides the grouping. Level 0 is one process per joint. Levels 1 and 2 do not parse frames themselves. They offer two calls, and `interface/regs.py` turns them into `push` and `pop`:

```python
    def command(self, j, t, c): ...   # c: dict(mode='stop'|'position', pos_rad, vel_rad_s, ff_nm, kp_scale, kd_scale, max_torque_nm, timeout_s), rotor side
    def report(self, j): ...          # -> dict(mode, fault, pos_rad, vel_rad_s, torque_nm, iq_a, bus_v, fet_c), what the drive believes
```

`pos_rad` may be NaN: hold no position. `fault` uses the maker's numbers. `mode` uses moteus numbers: 0 stopped, 1 fault, 10 position, 11 timeout.

### 4.4 Robot

```python
class Robot:                                   # openstack/robot/__init__.py: open(urdf_path, floating, contact) -> Robot
    names: list[str]; q: ndarray; qd: ndarray  # moving joints, in URDF file order
    def reset(self, q, qd=None, base=None): ...    # base: 7 numbers, x y z then quaternion w x y z
    def step(self, h, tau): ...
    def push(self, link, force, point): ...    # world N, point in link frame m; stays until changed
    def inverse(self, q, qd, qdd): ...         # torque for a motion. Controllers use their OWN Robot built from nominal files
    def base(self): ...                        # -> 13 numbers: pose, then linear and angular velocity in world axes
    def contacts(self): ...                    # -> array m x 7: link index, point xyz, force xyz
    def energy(self): ...                      # kinetic + potential, J
```

### 4.5 Script, joint class and link

A test script is a Python generator. Each `yield` ends one control cycle. The same file runs in simulation and on hardware.

```python
def script(bot, args):
    yield from bot.start('position')
    q0 = bot['knee'].position
    while bot.t < 2.0:
        bot.command('knee', position=q0 + .3 * math.sin(bot.t), velocity=.3 * math.cos(bot.t), torque=0.)
        yield
    bot.stop()
```

- `bot[name]` is the last **received** `State`, with its `time`. Older than the timeout, it reads as fault `TIMEOUT`.
- `bot.command(name, position, velocity=0, torque=0, stiffness=1, damping=1)`. Add `damping` to our copy of `core.Command`; the original lacks it.
- Torque only: `stiffness=0, damping=0`. This stays in the drive's position mode, because raw current mode has no timeout.
- Commands are sent with the drive's own trajectory limits off (`velocity_limit=-1, accel_limit=-1`), so all levels mean the same thing. In `ring` that behaved like the capped form. It also removes a drive-side speed cap, so `bot` MUST refuse a target step larger than `velocity limit × cycle` and clamp speed, torque and angle.
- No `asyncio`, `sleep` or `time` in scripts. The maker's library is used only to build and read frames.

```python
class Link:                                    # what bot talks to. Simulated in run.py, real in path/live.py
    def now(self): ...
    def send(self, frames): ...                # core.Frame list
    def poll(self): ...                        # -> [(t, Frame)] received since last call
    def wait_until(self, t): ...
```

The simulated link MUST carry a private mark that `run.py` checks before it opens truth. `path/live.py` never imports `twin` or `robot`.

### 4.6 Files people write: TOML

Python reads TOML without extra packages, and it allows comments. A robot is a folder:

```
robots/mj5208_arm/robot.urdf      links, joints, masses, collision spheres and boxes, end stops
robots/mj5208_arm/joints.toml     drives, motors, gears, settings
```

```toml
schema = 1
[joint.knee]                      # MUST equal the URDF joint name
bus = 0
id = 1
drive = "moteus_n1"               # moteus_c1 | moteus_n1 | moteus_x1
motor = "mj5208"                  # bench/motors.json
gear = "planetary"                # bench/joints.json
sign = 1
[joint.knee.set]                  # replaces library values; bench key names
ratio = 9
k_nm_rad = 1614
[joint.knee.limits]
torque_nm = 4.0
velocity_rad_s = 6.0
lo_rad = -2.0
hi_rad = 2.0
timeout_s = 0.1
[joint.knee.conf]                 # sent to the drive unchanged, at every level and on hardware
"servo.pid_position.kp" = 40.0
"servo.pid_position.kd" = 0.15
"servo.pid_position.ki" = 0.0
"servo.pid_dq_hz" = 100.0
[joint.knee.basis]                # where each number in [set] comes from
ratio = "design"
k_nm_rad = "estimate: borrowed from the cable stage"
```

- `basis` starts with `design`, `estimate`, `documented`, `published` or `measured:<receipt file>`. A value in `set` without one stops the run.
- An unknown key stops the run. A level that ignores a `conf` key MUST list it in the results.
- `interface/load.py` returns one plain dict per joint. **This is what `twin.open()` receives:** `name bus id drive level sign motor{} gear{} limits{} conf{} encoder{} sense{} bridge{} bus_supply{v r_ohm c_f} q0_rad ambient_c basis{}`. Inner names are those of `bench/README.md`.
- Start-up order: `load` → `robot.reset(q0)` → `twin.open()` with the gear preloaded by `robot.inverse(q0, 0, 0)`, brakes released at t = 0.

**Why URDF.** MuJoCo reads it. Bullet and ROS tools are known to as well; `robot/` confirms Bullet when it runs G5. MuJoCo says URDF covers only part of its own format, and that it silently ignores misspelt names ([source](https://mujoco.readthedocs.io/en/stable/modeling.html), read 2026-12-22). So `load.py` MUST check names itself. Drive data stays out of the URDF.

### 4.7 Scenario

```toml
schema = 1
robot = "robots/mj5208_arm"
script = "scripts/swing.py"
# world = "worlds/touch.toml"     # optional: floor, pads, free robot
args = { amplitude_rad = 0.3 }
duration_s = 1.0
control_hz = 500
level = "joint"                   # default for every joint
levels = { }                      # e.g. { knee = "switch" }
unit = "nominal"                  # or "development:3", "selection:0", "confirmation:0"
bus = "ideal"                     # or "mjcanfd", "pcie": delays from studies/fleet/bus.py
[[fault]]
t = 0.5
until = 0.8                       # optional
target = "knee"                   # joint, "host", "bus:0", "supply" or a link name
type = "enc_jump"
value = 0.45
[[check]]
name = "follows"
signal = "truth/knee/q_rad"
minus = "seen/knee/ask_rad"       # optional
measure = "rms"                   # rms | max_abs | mean | final | first_time_above
from_s = 0.4
limit = 0.002
why = "TASKS.md track screen, rounded down"
```

Varied units use `bench.bm.device()` and the spreads in `studies/capstone/sim.py`. Those spreads are our estimates. Scripts never receive the unit name or the fault list.

### 4.8 Faults

| Type | Level 0 | 1 | 2 | On hardware |
|---|:-:|:-:|:-:|---|
| `enc_freeze`, `enc_jump` (rad, rotor) | ✓ | ✓ | ✓ | Only by firmware or a simulator plug. Not in the first year |
| `hang` (last outputs stay on) | – | ✓ | ✓ | `measurement` test *freeze* |
| `gate_off` (external stop) | – | ✓ | ✓ | Reset lead, after its own test |
| `supply_cut` | ✓ | ✓ | ✓ | Switch, `measurement` test *cut* |
| `phase_sensor_dead` | – | ✓ | – | No |
| `silent` (host stops sending), `bus_lost`, `frame_loss` (share) | ✓ | ✓ | ✓ | Unplug or stop sending |
| `push` (N, world x) | ✓ | ✓ | ✓ | By hand or weight |

The last two rows are done by `run.py`, not the twin. An unsupported fault stops the run. It is never skipped.

### 4.9 Results

One folder per run: `build/openstack/runs/<scenario>-<hash>/`.

- `run.json`: resolved scenario and joints, SHA-256 of every input file, firmware image and library, gates passed, ignored settings, model limits hit, checks with value, limit and pass, wall time, and `label`.
- `trace.npz`: numpy arrays at 1 kHz by default. `t`, then `seen/<joint>/{ask_rad,q_rad,qd_rad_s,torque_nm,iq_a,bus_v,fault,age_s}`, `truth/<joint>/{q_rad,qd_rad_s}` plus the `TRUTH` names, and `truth/body/{push_x_n,push_y_n,push_z_n,base_x_m,base_y_m,base_z_m,tilt_rad}`.
- A hardware run writes the same files with no `truth/`. A check that needs truth reports "cannot tell", never "pass".
- `label` is worked out by `run.py`: `vendor code executed, our simulation` for levels 0 and 1, `our simulation` for level 2, `measurement` for `real`. It also counts how many input numbers are estimates.
- Quoted results MUST be copied to a tracked file with the command, as RULES.md says.

## 5. Who builds what

Write only in your folder and in `tests/test_open_<part>.py`. `bin/check` already finds tests there. Sizes are ceilings for one maintainer.

### `twin/` — three drive levels, up to 800 lines

| File | Job |
|---|---|
| `chip/` | Level 0. Start from `fwnode` in the appendix. Add `[conf]`, encoder faults from `emulator/crate`, torque and rotor state |
| `switch.cpp` | Level 1. A C interface over `studies/capstone/joint.hpp`, included and not copied. One private copy of the drive library per joint, because the firmware keeps global state |
| `joint.cpp` | Level 2. New. See below |
| `__init__.py`, `gates.py` | `open()`, and gates G1–G4 written to `gates.json` |

**Level 2 has only these parts:** the drive's position law at its control rate; encoder steps; the drive's speed filter (`pll_filter_hz`); torque limit; current as a first-order lag at `servo.pid_dq_hz` plus the level-0 delay; voltage limit at speed; torque per ampere with roll-off; rotor inertia; cogging; gear friction that can hold at rest; play; spring; winding heat; bus current; and the timeout modes 0, 10, 12 and 15. The current lag and speed filter are not optional: without them `ring` cannot happen.

*Build without the others:* use a pendulum of ten lines instead of `robot/`. *Done when* G1–G4 have been run and reported, pass or fail.

### `robot/` — bodies and contact, up to 700 lines

| File | Job |
|---|---|
| `urdf.py` | Read links, joints, inertias, spheres and boxes. Refuse what is not supported |
| `body.cpp` | Articulated-body method: cost grows in line with joint count. Fixed or free base. Hinge and slider joints |
| `contact` in `body.cpp` | Spheres against a flat floor or box: one-sided spring and damper, with friction that can stick |
| `make.py` | Writes four robots: `mj5208_arm` (1 joint), `arm3` (capstone numbers), `quad12`, and `robot24`/`robot48` made from repeated limbs |
| `gates.py` | G5, G6 |

Own code, because it must take 50 µs steps, close its energy books and be readable. Two traps from earlier work: feet side by side can ask for 10 kN if a balance law divides by foot spread, and a link's stiffness and mass set the largest safe step.

**Bullet is the outside check.** `python-pybullet` 3.25 is in Arch's signed archive under the Zlib licence. Extract locally; do not install. **MuJoCo is the intended second engine** once contact matters more than step size: `mujoco-core` 4.2.0, Apache-2.0, needs only numpy, 10.0 MB for Python 3.14 (PyPI, read 2026-12-22). It is outside the Arch archive, so **the owner must agree before anyone downloads it.** Keep the class in 4.4 and it can slot in.

*Build without the others:* apply torque arrays directly. *Done when* G5 and G6 are reported and `robot48` runs one simulated second in under 5 s on one thread.

### `interface/` — files, scripts, runner, results, up to 800 lines

| File | Job |
|---|---|
| `core.py`, `moteus.py` | One-time copies of `onejoint/core.py` and `moteus_drive.py`, plus `damping` and the off switch for drive trajectory limits |
| `regs.py` | Reads the frames we send and writes the replies, for levels 1 and 2. Registers 0x000–0x00f and 0x020–0x02b only. Anything else raises an error |
| `load.py`, `bot.py`, `run.py`, `checks.py` | Files, script object, the exchange loop, scoring |
| `scenarios/`, `scripts/` | `swing hold ring hit slip freeze silent fall land arm_reach stand grasp` |

**The check that matters:** send the same frames to `regs.py` with a stand-in and to the appendix's `fwnode`. Mode, fault and reply layout must match byte for byte; position and torque within the reply's resolution.

*Build without the others:* write `fake.py` with a one-line spring twin and a free inertia robot. Swap when the real parts land. *Done when* one scenario file runs on the fakes at 1 and 48 joints and a planted misspelt key, missing basis, late reply and truth leak are all caught.

### `path/` — from nothing to a real joint, up to 600 lines

| File | Job |
|---|---|
| `live.py` | `Link` for a real adapter, using the maker's transport. Test only against a fake port. No device is opened in this study |
| `conf.py` | Writes `[conf]` to a drive, reads it back, refuses a mismatch |
| `fit.py` | Turns a scored bench recording into `measured:` entries for `joints.toml`, with a range |
| `ladder.toml`, `ladder.py` | Stages, price, entry and exit rules. Prints what is allowed next |
| `compare.py` | Plays a hardware run's commands through each level and reports gate R1–R4 |

*Build without the others:* use recordings made by `measurement/synth.py`. *Done when* the ladder refuses to skip a stage, and a recording with a planted wrong ratio, play or friction is caught.

**`demo/` is for the coordinator:** join the parts, run all scenarios, publish the table of gates.

## 6. What the first real joint must prove

Until its row is done, a level's numbers are predictions. Tests in *italics* exist in [`measurement/`](../measurement/). The rest are new work for `path/`.

| Before trusting | Measure on the first joint | Fills | Gate for "trusted on this joint" |
|---|---|---|---|
| Level 0 | Reply time and command-to-current time, 1 hour (*latency*). Behaviour when commands stop | bus delays | R1: median within 10%, 99th percentile within 25% |
| Level 1 | Current noise and zero drift (*noise*), small steps (*steps*), motor resistance and inductance, torque per ampere (*torque*) | `sense`, `motor` | R2: noise within a factor of 1.5, torque within 5% |
| Level 2 | Gear *friction* both ways, hot and cold. Play and stiffness: hold the rotor, push the output both ways, read the angle. Rotor inertia from a coast-down. `kd` raised in small steps at low torque until shaking starts | `gear`, `rotor_j` | R3: swing angle within 2 mrad RMS, onset of `ring` within 25% in `kd`, frequency within 15% |
| Robot | Link mass on a scale, balance point on an edge, swing period as a pendulum. Force of a padded stop | URDF | R4: swing period within 2%, holding torque within 5% |
| Faults | *cut*, *freeze*, then unplugged data cable | `faults` | Same event, time within 25% |
| Many joints | Repeat on joint 2 and 3 **before** using spreads. Then all drives on one bus | unit spreads | Predictions made before measuring |

- **An outside reference is required.** The drive cannot reveal its own wrong gear ratio or slipping coupling. In [our set-up study](../../../docs/independent-commercial/COMMISSIONING.md) motor signals alone missed all ten. Use a protractor or output encoder, a known weight and a clamp.
- **Predict first.** Commit the simulated result, then measure. Fit on one recording and score on another.
- One joint proves one joint. Three units say little about spread.

## 7. Growing from one joint to the robot

| Stage | Simulated | Real | Go on when |
|---|---|---|---|
| 1 | 1 joint, all levels | none | G0–G6, G8 reported |
| 2 | 3-joint limb | none | G7, and every fault scenario ends as expected |
| 3 | 24 and 48 joints, level 2, one joint at level 1 | none | Speed target met. Same pass or fail when the detailed joint moves |
| 4 | 1 joint | 1 joint, 12 V, no load, then padded stops | R1–R4 |
| 5 | limb | limb, with a separate stop board | R-gates per joint, prediction of the first reach made beforehand |
| 6 | robot | robot, one limb at a time | Each limb passed alone |

Nothing here authorizes buying, powering or programming anything. The owner decides at stages 4–6. Simulation never grants permission to operate.

## 8. Drop, or do not start

- A new physics case format, a second joint class, a graphical program, a database, cloud runs, ROS nodes, learned models.
- Wiring the FPGA simulators into this. If a custom drive returns, it joins as one more `bm_api` library at level 1.
- VESC, ODrive and servo support inside `openstack/`. The joint class allows it; add one when a real one is bought.
- New features in `fleet/robot.c` and `capstone/arm.cpp`. After G7 and the leg and grasp checks pass, they become test references only.
- Real-time simulation of 48 joints with firmware code. Nothing needs it.
- Bending links, cable stretch and state estimation, until a real limb disagrees with the model for that reason.

## 9. Not known yet

- No hardware measurement exists. Agreement between levels shows consistency, not truth: levels 1 and 2 share gear assumptions.
- `studies/capstone/joint.hpp` was cut down for one study. It may lack a fault or setting listed here. Report gaps, do not patch the study.
- The trajectory-limit choice in 4.5 rests on one joint and one motion.
- Level 0 updates its motor once per switching period and ignores bridge effects, so G1 may fail for good reasons.
- Contact by spring and damper is a model choice. Peak forces depend on pad stiffness nobody has measured.
- `bus.py` timing was never measured on this computer. Its PCIe delay comes from another maker's card and its frame gap is a guess.

## Appendix: probes

Extract and run from `independent/commercial`. Needs the emulator built once, as in [its guide](../emulator/README.md). Output goes to `build/openstack/probe`.

```sh
D=$PWD/build/openstack/probe; mkdir -p $D/src
awk -v d=$D '/^```/{f="";next} /^(#|\/\/) file: /{f=d"/"$3;printf "" >f;next} f{print >f}' openstack/SPEC.md
sed -i "s,@TOP@,$PWD," $D/Cargo.toml; cp -r build/cargo-home $D/cargo
(cd $D; CARGO_HOME=$D/cargo CARGO_TARGET_DIR=$D/target CARGO_BUILD_JOBS=1 MOTEUS_VENDOR=$OLDPWD/vendor/moteus RTIMEOUT=300 $OLDPWD/bin/light cargo build --release --offline)
bin/light python3 -B $D/swing.py 0.6 100 400        # rings
bin/light python3 -B $D/swing.py 0.15 100 400       # quiet, lower damping
bin/light python3 -B $D/swing.py 0.6 1000 1000      # quiet, faster loops
bin/light python3 -B $D/step.py                     # exchange step
bin/light python3 -B $D/speed.py                    # speeds
```

`swing.py` and `step.py` stop with an error if a known answer changes. Results on 2026-12-22 UTC. Nothing is random, so only the times vary:

| `swing.py` | Gear torque error, RMS / peak | Strongest motor ripple | Reply after |
|---|---:|---:|---:|
| `kd` 0.6, loop 100 Hz (default), filter 400 Hz (default) | 1.3696 / 2.021 N·m | 162 Hz | 132 µs |
| `kd` 0.15, same loops | 0.0042 / 0.026 N·m | 503 Hz, the command rate | 132 µs |
| `kd` 0.6, both 1,000 Hz | 0.0082 / 0.045 N·m | 503 Hz | 119 µs |

| `step.py`, error in peak gear torque | 50 µs | 100 µs | 200 µs | 500 µs | 1 ms |
|---|---:|---:|---:|---:|---:|
| Shoulder, no play / play | −0.2 / −0.2% | −0.4 / −0.4% | −0.9 / −0.6% | −1.9 / −0.8% | −2.5 / −3.5% |
| Elbow | −0.1 / −0.3% | −0.2 / −0.6% | −0.5 / −1.2% | −1.0 / −2.3% | −2.1 / −4.2% |
| Wrist | −0.7 / −6.2% | −1.6 / −9.0% | −3.7 / −8.3% | −10.8 / −11.6% | −16.7 / −5.8% |
| Cable finger | −1.1 / +1.5% | −2.3 / +2.4% | −5.0 / +1.0% | −13.4 / −6.3% | −25.2 / −13.9% |

```toml
# file: Cargo.toml
[package]
name = "fwnode"
version = "0.0.0"
edition = "2021"
[dependencies]
moteus_emulator = { path = "@TOP@/build/emu" }
[profile.release]
opt-level = 3
```

```rust
// file: src/main.rs
// One real moteus image as a bus node in simulated time. SPDX-License-Identifier: Apache-2.0
// stdin:  "run <until_us> <load_nm> [id:data ...]" in hex.   stdout: "<us> <rev> <rev/s> <nm> [us:id:data ...]"
use moteus_emulator::{motor::Motor, soc::{Board, CanFrame}, Machine};
use std::io::{BufRead, Write};
fn hex(s: &str) -> Vec<u8> { (0..s.len() / 2).map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).unwrap()).collect() }
fn main() -> Result<(), String> {
    let a: Vec<String> = std::env::args().collect();
    let mut m = Machine::new(&std::fs::read(&a[1]).unwrap(), Board::from_name(&a[2]).unwrap())?;
    m.run_isrs(100, 50_000_000)?;
    m.attach_motor()?;
    m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862); // switch sensor at 30 C, see emulator/README.md section 9
    let p = Motor::params();
    let own = [format!("motor.poles {}", 2 * p.pole_pairs), format!("motor.resistance_ohm {}", p.resistance_ohm),
        format!("motor.inductance_d_H {}", p.inductance_h), format!("motor.inductance_q_H {}", p.inductance_h),
        format!("motor.Kv {}", p.kv), "servopos.position_min nan".into(), "servopos.position_max nan".into()];
    for c in own.iter().chain(&a[3..]) { m.command(&format!("conf set {c}"))?; }
    { let mut s = m.soc.borrow_mut(); s.can_tx.clear(); s.can_tx_log.clear(); }
    let t0 = m.cpu.cycle_count;
    println!("ready");
    for l in std::io::stdin().lock().lines() {
        let l = l.unwrap();
        let w: Vec<&str> = l.split(' ').collect();
        let until = t0 + (w[1].parse::<f64>().unwrap() * 170.) as u64;
        m.soc.borrow_mut().motor().unwrap().load_nm = w[2].parse().unwrap();
        for f in &w[3..] {
            let (i, d) = f.split_once(':').unwrap();
            let id = u32::from_str_radix(i, 16).unwrap();
            m.soc.borrow_mut().can_send(CanFrame { id, extended: id > 0x7ff, data: hex(d) });
        }
        while m.cpu.cycle_count < until { m.step()?; }
        let mut s = m.soc.borrow_mut();
        let st = s.motor().unwrap().state();
        let mut r = format!("{:.1} {} {} {}", (m.cpu.cycle_count - t0) as f64 / 170., st.position_rev, st.velocity_rev_s, st.torque_nm);
        for (f, t) in s.can_tx.iter().zip(&s.can_tx_log) {
            r += &format!(" {:.1}:{:x}:", (*t - t0) as f64 / 170., f.id);
            for b in &f.data { r += &format!("{b:02x}"); }
        }
        s.can_tx.clear();
        s.can_tx_log.clear();
        println!("{r}");
        std::io::stdout().flush().unwrap();
    }
    Ok(())
}
```

```python
# file: swing.py
"""Real firmware, the maker's frames, our joint class, a geared arm. Arguments: kd, current loop Hz, encoder filter Hz."""
import math, subprocess as sp, sys, time
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent; TOP = D.parents[2]; sys.path.insert(0, str(TOP))
from studies.brushed.onejoint.core import *
from studies.brushed.onejoint.moteus_drive import Moteus
TAU = 2 * math.pi; N, JL, K, DG, GRAV = 9., .02, 1614., 1., 1.      # ratio, link kg.m2, gear N.m/rad, N.m.s/rad, N.m of gravity
H, CYCLE, END = 50., 2000., 1e6                                     # us
kd, dq, pll = sys.argv[1:4]
conf = ['servo.pid_position.kp 40', f'servo.pid_position.kd {kd}', 'servo.pid_position.ki 0', f'servo.pid_dq_hz {dq}', f'motor_position.sources.0.pll_filter_hz {pll}']
node = sp.Popen([str(D / 'target/release/fwnode'), str(TOP / 'build/firmware/moteus.elf'), 'n1', *conf], stdin=sp.PIPE, stdout=sp.PIPE, text=True)
assert node.stdout.readline() == 'ready\n'
def pad(d): n = next(x for x in (8, 12, 16, 20, 24, 32, 48, 64) if x >= len(d)); return bytes(d) + b'\x50' * (n - len(d))
def run(until, load, frames):
    node.stdin.write(' '.join([f'run {until:.3f} {load:.9g}', *(f'{f.id:x}:{pad(f.data).hex()}' for f in frames)]) + '\n'); node.stdin.flush()
    w = node.stdout.readline().split(); return [float(x) for x in w[:4]], [(float(t), int(i, 16), bytes.fromhex(d)) for t, i, d in (x.split(':') for x in w[4:])]
j = Moteus(Spec(id=1, limits=Limits(torque=4., velocity=6., lo=-2, hi=2, timeout=.1), torque_per_amp=N * .0273, gear=N))
def encode(self, c, now):                                           # the drive's trajectory limits off: SPEC 4.5
    l = self.spec.limits
    return [self._frame(self.c.make_position(position=self.shaft(c.position) / TAU, velocity=self.rate(c.velocity) / TAU, feedforward_torque=c.torque / N, kp_scale=1., kd_scale=1.,
                                             maximum_torque=l.torque / N, watchdog_timeout=l.timeout, velocity_limit=-1., accel_limit=-1., query=True))]
Moteus._encode = encode
KNOWN = {('0.6', '100', '400'): True, ('0.15', '100', '400'): False, ('0.6', '1000', '1000'): False}      # does it ring?
q = w = t = load = sent = py = 0.; pend = j.poll(); asked = 1; got = 0; base = th0 = None; rows, late, wall = [], [], time.time()
while t < END - 1e-6:
    t += H; (_, pos, vel, tau), replies = run(t, load, pend); pend = []; th, v = pos * TAU / N, vel * TAU / N; th0 = th if th0 is None else th0
    f = K * (th - th0 - q) + DG * (v - w); w += H * 1e-6 * (f - GRAV * math.cos(q)) / JL; q += H * 1e-6 * w; load = -f / N
    now, z = t * 1e-6, time.time()
    for a, i, d in replies:
        if j.receive(Frame('canfd', d, i, True), a * 1e-6): got += 1; late.append(a - sent)
    x = 0. if base is None else now - t1; ref = .3 * (1 - math.cos(TAU * x)); want = GRAV * math.cos(ref) + JL * .3 * TAU**2 * math.cos(TAU * x)
    if base is not None: rows.append((now, q - ref, f - want, tau))
    if t % CYCLE < 1e-6 and t < END - 1e-6:
        if base is None: base, t1 = j.last.position, now; pend = j.start(Mode.POSITION)
        else: pend = j.command(Command(Mode.POSITION, position=base + ref, velocity=.3 * TAU * math.sin(TAU * x), torque=GRAV * math.cos(ref)), now)
        sent = t; asked += 1
    py += time.time() - z
node.stdin.close(); node.wait(); a = np.array(rows); a = a[a[:, 0] > .4]; rms = lambda x: float(np.sqrt((x**2).mean())); m = a[-8000:, 3]; X = abs(np.fft.rfft((m - m.mean()) * np.hanning(len(m)))); X[:8] = 0
print(f'kd {kd} loop {dq} Hz: answered {got}/{asked}, fault {j.last.fault.value}, link error {1e3 * rms(a[:, 1]):.2f} mrad RMS, gear torque error {rms(a[:, 2]):.4f} N.m RMS {abs(a[:, 2]).max():.3f} peak, '
      f'strongest motor ripple {np.argmax(X) / (len(m) * H * 1e-6):.0f} Hz, reply after {np.median(late):.0f} us, {time.time() - wall:.0f} s per simulated s, Python {1e6 * py / asked:.0f} us per cycle')
assert got == asked and rms(a[:, 1]) < 1e-3 and KNOWN.get((kd, dq, pll), rms(a[:, 2]) > .1) == (rms(a[:, 2]) > .1), 'differs from the known answer'
```

```python
# file: step.py
"""How often must drive and robot exchange torque? Reference: 1/960000 s steps, checked against the exact solution without play."""
import math
import numpy as np
from scipy.linalg import expm
TAU = 2 * math.pi; R, T = 1 / 960000, .1
def split(Jr, J, K, D, h, lash, tau, sub=1 / 120000):
    q = w = th = v = 0.; o = []; n = max(1, round(h / sub)); d = h / n
    for k in range(round(T / h)):
        g = 0
        for i in range(n):
            z = th - (q + w * (i + .5) * d); e = z - math.copysign(min(abs(z), lash / 2), z); f = K * e + D * (v - w) if e or not lash else 0.
            if lash and f * e < 0: f = 0.
            g += f; v += d * ((tau if k * h + i * d < T / 2 else -tau) - f) / Jr; th += d * v
        g /= n; w += h * g / J; q += h * w; o.append(g)
    return np.array(o)
def exact(Jr, J, K, D):
    A = np.array([[0, 0, 1, 0], [0, 0, 0, 1], [-K / Jr, K / Jr, -D / Jr, D / Jr], [K / J, -K / J, D / J, -D / J]]); M = expm(np.block([[A * R, np.array([[0, 0, R / Jr, 0]]).T], [np.zeros((1, 5))]])); x = np.zeros(5); o = []
    for k in range(round(T / R)): x[4] = 1 if k * R < T / 2 - 1e-12 else -1; x = M @ x; o.append(K * (x[0] - x[1]) + D * (x[2] - x[3]))
    return np.array(o)
mean = lambda x, m: x[:len(x) // m * m].reshape(-1, m).mean(1)
# reflected rotor inertia, link inertia, gear stiffness, drive torque (reversed half way). Joints of studies/capstone; finger from bench/joints.json
for name, Jr, J, K, tau in (('shoulder', 3.125e-4 * 64, .35, 21762., 20.), ('elbow', 5.6e-5 * 64, .05, 5440., 6.), ('wrist', 5.6e-5 * 64, .003, 1614., 1.), ('finger', 5e-7 * 100, 4e-6, 2., .02)):
    red = 1 / (1 / Jr + 1 / J); D = .1 * math.sqrt(K * red); a, b = mean(split(Jr, J, K, D, R, 0., 1., R), 48), mean(exact(Jr, J, K, D), 48); assert abs(a - b).max() < 2e-3 * abs(b).max(); print(f'{name}: rings at {math.sqrt(K / red) / TAU:.0f} Hz, reference within {100 * abs(a - b).max() / abs(b).max():.2f}% of exact')
    for lash in (0., .00576):
        ref = split(Jr, J, K, D, R, lash, tau, R); out = []
        for h in (50e-6, 100e-6, 200e-6, 500e-6, 1e-3): out.append(f'{h * 1e6:.0f} us {100 * (abs(split(Jr, J, K, D, h, lash, tau)).max() / abs(mean(ref, round(h / R))).max() - 1):+.1f}%')
        print(f'   play {lash:.5f} rad, peak gear torque: ' + ', '.join(out))
```

```python
# file: speed.py
"""Speed of the parts we would reuse, and of a Python call into C."""
import ctypes, subprocess as sp, sys, time
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent; sys.path.insert(0, str(D.parents[4]))
from independent.commercial.bench import bm
from independent.commercial.studies.capstone import sim
from independent.commercial.studies.fleet import robot
for a in ('libmoteus', 'libmoteus_n1', 'libmoteus_x1'):
    t = time.time(); r = bm.run(bm.case(a, 'mj5208', speed=20, iq=2, duration=.5)); print(a, f'{2 * (time.time() - t):.2f} s per simulated s', r.err)
c = sim.case('moteus', sim.nominal(), dict(moves=[dict(t=.3, dur=.5, to=[.5, .1, 0.])]), 1.); t = time.time(); r = sim.run(c, trace=False); print('three-joint arm', f'{time.time() - t:.2f} s per simulated s', r.err)
robot.lib()
for L in (2, 4, 8): t = time.process_time(); robot.run(robot.GRASP, L=L, T_end=1., dt=5e-5, rate=500., lead=2, rec_dt=1e-3, **robot.REAL); print('robot.c', 6 * L, 'joints', f'{time.process_time() - t:.3f} s per simulated s')
(D / 'x.c').write_text('int f(void*h,double t,const double*q,const double*v,double*o,int n){for(int i=0;i<n;i++)o[i]=q[i]+v[i];return 0;}'); sp.run(['gcc', '-O2', '-shared', '-fPIC', str(D / 'x.c'), '-o', str(D / 'x.so')], check=True)
f = ctypes.CDLL(str(D / 'x.so')).f; P = ctypes.c_void_p; f.argtypes = [P, ctypes.c_double, P, P, P, ctypes.c_int]; z = [np.zeros(48) for _ in range(3)]; p = [x.ctypes.data for x in z]; t = time.process_time()
for i in range(40000): f(None, i * 5e-5, *p, 48)
print('40000 calls into C', f'{time.process_time() - t:.3f} s')
```
