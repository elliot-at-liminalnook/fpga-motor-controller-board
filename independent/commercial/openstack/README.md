# One test environment, from one joint to a 24-joint robot

**You can test a robot joint, a leg and a 24-joint robot on your own computer, with one command and no hardware.** The same test files run on all three. Each gets a normal motion, a contact and a fault. The robot also stands on its own feet.

Everything here is **simulation**. No hardware exists yet and none was touched. First written 2026-12-22 04:18 UTC. Start page rewritten 2026-12-22 09:57 UTC.

## Run it

**1. Install, once.** On Arch Linux:

```sh
sudo pacman -S --needed git gcc make curl fmt boost python-numpy python-scipy python-yaml
```

Other systems were not tried. You need the whole Git history, so clone normally: no `--depth` and no zip file.

**2. Set up, once.** From the repository root. It needs a network and takes 1 to 3 minutes. It fetches the drive makers' sources, checks their versions and compiles them inside this folder. It installs nothing on your system.

```sh
independent/commercial/studies/fresh/setup.sh
```

**3. Run the demonstration.** 40 to 60 seconds on one processor core:

```sh
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.run
```

**What appears.** First 19 lines, one per run, each starting with `PASS`. Then tables of joint torque and pushing force, and how closely our short drive model follows the maker's own code. Expect "19 of 19" runs passed and "6 of 9" comparisons within limits. **The three misses are known**, explained in the output and do not count as an error. The last line names the report it wrote, `independent/commercial/build/openstack/demo/report.md`.

It ends with an error only if a run fails, a comparison misses its limit in a new way, or a known miss disappears. The [stored report](demo/report.md) that our documents quote is not touched. Add `--save` to replace it. (Until 2026-12-22 every run replaced it.)

**4. Check that your copy works.** About 2 minutes:

```sh
cd independent/commercial && python3 -B studies/fresh/suites.py --jobs 3 openstack
```

| Word in the output | Meaning |
|---|---|
| `pass` | Every test in that file ran and passed |
| `part` | Some tests were **skipped**: they need something you have not built or fetched, and the line says what. A skipped test proves nothing, good or bad |
| `NOTHING TESTED` | Every test was skipped |
| `FAIL` | Something is wrong. The full text is in `build/fresh/logs/` |

After the set-up above, five files here say `part`. They want the maker's compiled firmware in a processor model (about 6 GB and 10 minutes, [how](../emulator/README.md)), VESC joined to a robot joint ([how](second/README.md)) or the Bullet physics library ([`robot/fetch.sh`](robot/fetch.sh)). None is needed for the demonstration.

## Try one thing at a time

From the repository root:

```sh
R="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.run"
$R touch --robot leg3 --level switch       # the maker's control code in all three joints
$R slip --robot robot24 --level mixed      # 24 joints, the left knee in full detail
$R stand --unit development:1              # a robot whose joints differ from each other
RTIMEOUT=400 $R chip                       # optional: the maker's compiled firmware, needs twin/README.md done once
```

**Levels.** `joint` is our short model of a drive, motor and gear. `switch` runs the maker's control source on a detailed motor. `chip` runs the maker's compiled firmware in a processor model. `mixed` is one knee at `switch` and the rest at `joint`.

Three more programs, under a minute each. These still replace their stored results, so Git will show changed files:

```sh
L="independent/commercial/bin/light python3 -B -m independent.commercial.openstack"
$L.demo.limits       # other slip sizes and press depths, into demo/limits.md
$L.demo.pace         # processor time the test program needs per control cycle
$L.path.realtime     # the maker's serial code against the wall clock
```

## What the demonstration found

**1. The short drive model follows joint angles well, and single gear-tooth hits badly.** All nine comparisons with the maker's code agree within 0.8 mrad of joint angle (limit 1) and 1.3% of peak knee torque (limit 10). Three of the nine still miss, because the *ankle's* peak torque is off by up to 0.11 N·m, or up to 17%. That light joint's gear teeth cross their play and hit for 2 ms. Its average (RMS) torque agrees within 3%. We scored only the knee until a reviewer pointed this out.

In the robot rows only the left knee runs the maker's code; 23 joints are the short model on both sides. Leg against robot, both on the short model, agrees exactly, but that cannot fail unless the bookkeeping is wrong.

**2. The force on a one-joint bench is not the force in a leg, but the springiness and play measured there predict it.** Same knee, same command, same pad ([`demo/limits.md`](demo/limits.md)):

| Steady push | One knee | Knee in a leg |
|---|---:|---:|
| Gears as built | 9.3 N | 2.9 N |
| Gears without play | 10.6 N | 5.3 N |

The hip's springiness halves the push. Play in two gears, 5.8 mrad each, takes the rest. By hand with play, but no friction: 9.5 N and 3.1 N, against 9.7 N and 3.2 N simulated. The one-third belongs to this 13 mm press: at 7 mm the leg does not push at all, and at 26 mm it pushes half as hard as the knee.

**3. The program catches a slipped motor sensor only if the slip is large.** The drive reports nothing at any size.

| Slip at the motor | One knee | Leg |
|---:|---|---|
| 0.1 rad | never noticed, joint 20 mrad off | never noticed, 19 mrad off |
| 0.2 rad | stopped after 121 ms, 88 mrad off by then | 155 ms |
| 0.45 rad (the test) | 25 ms | 15 ms |

A second angle sensor after the gears would show the small ones.

**4. The road to hardware is plumbed, not proven.** Through the maker's own Python library the program sees the same numbers, which must be so: the same messages reach the same simulated drives. A stronger check ran against the wall clock, through the maker's serial code and a pseudo-terminal (a serial port inside the operating system), with the robot in another process. One knee and the leg finished with no bad frame and no lost answer ([`path/realtime.json`](path/realtime.json)).

**5. This Python program is too slow for 24 joints at 500 Hz.** It has 2 ms per cycle. It used 1.4–2.1 ms (median) in three runs, and ran over in 14–58% of cycles, on a busy computer ([`demo/pace.json`](demo/pace.json)). One joint takes 0.2 ms, three 0.4 ms. A real cable adds more. **Solved in simulation since then:** the compiled runner in `fast/` needs about 5 µs for 24 joints and gave the same results in 70 of 70 comparisons. It has no link to real hardware yet ([engine](../../../docs/independent-commercial/topics/ENGINE.md)).

## The parts

| Folder | Job | State |
|---|---|---|
| [`interface/`](interface/README.md) | Test scripts, robot and scenario files, messages, scoring | Works |
| [`twin/`](twin/README.md) | Drive, motor and gear at three levels of detail | Works. Read its table of when not to trust the short model |
| [`robot/`](robot/README.md) | Moving bodies and contact | Works. No grasping yet |
| [`path/`](../../../docs/independent-commercial/OPEN-HARDWARE.md) | Prices, stages, licences, fitting and scoring a real joint | Programs work on made-up recordings |
| `demo/` | Joins the four | This page |
| [`fast/`](../../../docs/independent-commercial/topics/ENGINE.md) | The same loop, compiled, for 24 and 48 joints | Works in simulation only |
| [`balance/`](../../../docs/independent-commercial/topics/BALANCE.md) | A simulated tilt sensor and a balance program | Works on its own robot runs. Not connected to `interface/` yet |
| [`second/`](second/README.md) | VESC, a second open drive, behind the same scripts | Works. As delivered it cannot replace moteus in a leg |

## Make it yours

| To change | Edit | Then |
|---|---|---|
| What the robot does | `demo/scenarios/step.toml`: joint, start, duration, angle | Run it |
| What it bumps into | `demo/worlds/touch.toml`, named by `world = "..."` in the scenario | Run it |
| A motor, gear or drive setting | `demo/robots/…/joints.toml` | Run it. A number of your own needs its source beside it |
| The body | `demo/make.py` | Run `demo.make`, then the demonstration |
| The program itself | `demo/scripts/move.py` | The same file runs every robot |

A misspelt name stops the run and suggests the right one.

## What this does not show

- **Nothing about real hardware.** All gear, mass and pad numbers are estimates or other people's measurements.
- **The levels share one friction and gear law.** Their agreement cannot test it.
- **Leg and robot agree exactly because the robot hangs from a stand**, so its other limbs cannot disturb the leg. That checks the bookkeeping, not the physics.
- **The published table is one nominal simulated robot.** `twin/` holds the study over varied units.
- **Drive settings are ours, not the maker's.** Current loop and speed filter run at 667 Hz, the most the maker's set-up tool allows on this board. Its default is 200 Hz. With our stiffness (40) and damping (0.5) these joints then shake, with up to 16 N·m in the knee gear. Do not copy the stiffness without the loop speed.
- After the slip, the short model is at the motor's torque limit, outside its trusted range. How far the knee coasts differs by up to 0.03 rad between levels.
- `slip` passes only if the program stops within 50 ms after the slip. A bump that trips the guard early now fails.
- Every joint has the same small motor. That is a placeholder, not a design.
- Standing here works because stiff joints hold a still pose. The scripts in `interface/` cannot sense tilt. The separate balance program in `balance/` can.
- **If one drive drops off the network while the robot stands, this program stops every drive and the robot falls** ([engine](../../../docs/independent-commercial/topics/ENGINE.md)). Braking every joint with at least 7 N·m kept it up in simulation ([balance](../../../docs/independent-commercial/topics/BALANCE.md)).
- Messages arrive at once, except in one check with the modelled delays of a USB adapter. That check passes.

## Defects found in the parts

**One is still open: scripts have no tilt or contact sensor** (`interface/bot.py`). A simulated body sensor and a balance program now exist in `balance/`, but nobody has connected them to the scripts.

Five were repaired on 2026-12-22, each with a test. The demonstration's results did not change.

| Where | Was | Now |
|---|---|---|
| `twin/joint.hpp` | Reported gear torque was 20,000 times too small at level `joint`. The torque the robot felt was right | Equals the torque delivered |
| `interface/` | No floor, pad or free body. The demonstration lent it a replacement | A scenario names its world file, and `truth/body/...` is recorded (`interface/scene.py`) |
| `interface/run.py` | Hid the short model's own warnings | In every result as `drive_limits`. A run outside the trusted range says so on the screen |
| `twin` `limits_hit()` | Gave zeros for level `switch`, which looks like "never at the limit" | Leaves those joints out |
| `interface/run.py` | Level `real` dropped per-joint levels without a word | Obeys them with the robot in memory, refuses them on hardware |

**Changed after seeing a result.** After the review: every joint's torque is scored, with 10% or 0.05 N·m allowed, whichever is more; the current loop went from 1000 to 667 Hz, which also removed an earlier miss of 1.1 mrad. We do not count that as a better model. Before it: The hit limit in `touch` was a guess of 40 N that forgot the impact. The first runs gave 57 and 74 N, and a hand calculation gave 72 N, so the limit became 100 N. The first motions also drove the hip and shoulder motors to their torque limit. They were slowed down, which lowered the hit to 32 and 38 N.

Tests: `tests/test_openstack_demo.py`, 23 tests, about 15 s. The builders' design is in [SPEC.md](SPEC.md).
