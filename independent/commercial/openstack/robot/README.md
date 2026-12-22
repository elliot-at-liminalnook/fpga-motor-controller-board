# Robot bodies and contact

Written 2026-12-22 02:42 UTC. **Our own small engine works and passes both gates set for it, so nothing needs approval to start.** For contact beyond spheres and boxes, the best second engine is MuJoCo. It needs the owner's approval, because it is not in the Arch archive.

Everything measured here is **our simulation**. Masses, sizes and floor stiffness are estimates. No hardware was involved.

## Use it

```python
from independent.commercial.openstack import robot
r = robot.open('robot.urdf', floating=True, contact={'floor': True})
r.reset(q0, base=[0, 0, .8, 0, 0, 0, 1])
r.step(50e-6, torque)                     # torque at each gear output, N·m
```

```
cd /home/elliot/Projects/fpga-motor-controller-board
independent/commercial/openstack/robot/fetch.sh                                                   # optional: Bullet, signed Arch package
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.robot.gates       # all numbers below -> results.json, about 30 s
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_openstack_robot
```

| File | Job |
|---|---|
| `body.cpp` | Motion and contact, 144 lines, no libraries. Cost grows in line with joint count |
| `urdf.py` | Reads URDF, the common open robot file. Refuses anything it does not support, by name |
| `make.py`, `robots/` | Five example robots: 1, 3, 12, 24 and 48 joints |
| `bullet.py` | The same class with Bullet underneath |
| `gates.py`, `results.json` | Checks, and the numbers quoted here |

## Results

Step 50 µs. Limits are the ones in [SPEC.md](../SPEC.md), set before any result.

| Check | Result | Limit |
|---|---|---|
| G5: accelerations against the textbook two-link arm | 1e-15 | 1e-9 |
| G5: against the existing capstone arm code | 2e-15 | 1e-8 |
| G5: against Newton's laws for loose links, solved as one large system, 1 to 48 joints | 3e-12 worst | none set; we used 1e-8 |
| G5: against Bullet, 1 to 48 joints | 8e-6 worst | 1e-4 |
| G6: energy, 24 joints thrashing in free fall | 2.2e-5 of energy exchanged | 1e-4 |
| G6: energy, limp robots dropped 0.3 m (12, 24, 48 joints) | 2.1e-6 worst | 1e-4 |
| G6: landing speed against √(2gh) | 0.004% low | 1% |
| Pendulum swinging 90°, period against the exact formula | 3e-10 | 1e-6 |
| Double pendulum over 2 s, against a separate solver | 1.7e-7 rad | 1e-6 |
| Ball bounce speed against its exact formula | 7e-6 | 1e-3 |
| Block on a slope, friction 0.5 | Holds at 20°. Slides at 35° within 0.3% of theory | 1% |
| 48 joints, one simulated second | 0.9 s of processor time | 5 s |

**Whole robot.** The 24-joint robot (30 kg) stands with perfect torque and takes a 20 N push for 0.1 s. The floor carries 294.27 N against a weight of 294.30 N. Halving the step moves tilt, sway and floor force by under 0.01%. The three-joint arm follows a planned swing to 2.4e-7 rad with no feedback at all.

## Three things to know

**1. The update order in SPEC.md fails SPEC.md's own energy gate.** It says "speed first, then angle with the new speed". That misses by 14% in free fall and 0.65% on landing. It also adds false damping at the gear, by hand a damping ratio of (frequency × step ÷ 4). We measured 0.01276 against 0.01276 by hand on a wrist-sized link. That could hide real shaking. The default is now a second-order step, which adds none. It costs about twice as much and changes nothing for callers. `order=1` gives the old behaviour.

**2. Floor stiffness decides how far a robot tips.** The same push tilted our robot 2.2° on our default floor (20 kN/m per contact point) and 1.4° on a stiff one. Measure a real foot before trusting any balance result.

**3. Bullet's feet are always rigid.** Set up as in `bullet.py`, Bullet 3.25 ignored the contact stiffness we asked for on a jointed robot: on a soft 2 kN/m floor its feet sank 0.01 mm where 14 mm was right. It obeyed for a single free body. With a stiff floor on our side, the two engines agree on tilt within 3% (1.41° and 1.38°). `Robot.ignored` lists what an engine does not obey, and results should copy it.

## Limits

- Contact is spheres against a level floor or level boxes. A box on a robot is only its eight corners. Links do not touch each other, so **no grasping between fingers yet**.
- No closed loops, belts, meshes, bending links or rolling friction.
- Rotor spin carried by a moving link is left out, as SPEC.md 4.2 says.
- Dry bearing friction creeps slowly at rest. Friction that truly holds belongs to the drive model.
- Too long a step makes contact blow up. `safe_step()` gives the limit and is checked from both sides. The quadruped's is 0.39 ms, so 50 µs is safe there. Stiffer or lighter tips lower it.
- Standing used a simple spring at each joint with perfect torque. It is not a balance controller or evidence about any drive.
- Agreement with Bullet covers motion and one push. It says nothing about real floors.

## Which open engine?

Read from official sources on 2026-12-22 UTC (GitHub, PyPI and each project's own files). We ran only our engine and Bullet. **Speeds of the others are unknown here.**

| Engine | Licence | Contact | Drives as add-ons | Robot files | Upkeep: latest release | Arch archive |
|---|---|---|---|---|---|---|
| **Ours** | MIT | Spring and damper, sticking friction | Torque in, angle out | URDF subset | This project | not needed |
| **MuJoCo** 4.2.0 | Apache-2.0 | Always slightly soft, solved as one convex problem | Yes, actuator plug-ins | MJCF, URDF subset | 2026-12-16, very active | No |
| **Drake** 1.60.0 | BSD-3-Clause | Points or pressure patches. Its preferred law is one it calls experimentally validated | Written as systems. Rotor inertia and gear ratio built in | URDF, SDF, basic MJCF | 2026-12-15, very active | No |
| **Pinocchio** 4.1.0 | BSD-2-Clause | Contact solvers in a maths library, not a ready world | No | URDF, SDF, MJCF | 2026-07-07, active | No |
| **Bullet** 3.25 | Zlib | Rigid on jointed robots, as found above | Torque in, angle out | URDF; others not checked | 2022-04-24. Three commits in three months, all to its README | **Yes** |
| **DART** 6.20.6 | BSD-2-Clause | Rigid, solved exactly or by iteration | Not checked | URDF, SDF, trial MJCF | 2026-12-20, active | No |
| **Gazebo** 10 | Apache-2.0 | Borrowed; DART is its reference engine | Plug-ins | SDF | 2025-10-14, active | No |
| **Genesis World** 1.7.0 | Apache-2.0 | Several solvers, on processor or graphics card | Not checked | URDF, MJCF, USD | 2026-12-19, very active | No |
| **Newton** 1.9.0 | Apache-2.0 | Many solvers, MuJoCo among them. Aimed at NVIDIA cards | Actuator parts | URDF, MJCF, USD | 2026-12-10, very active | No |

Traps:
- Arch's package `dart` is Google's programming language, not this engine.
- Drake's Python package pulls in **Mosek**, a closed commercial solver. That breaks the open-only rule unless it is left out.
- Genesis asks for PyTorch as well. That is far more than one robot needs.
- ODE is also in the Arch archive (LGPL or BSD). We did not test it.

**Measured speed**, processor seconds per simulated second at 50 µs, through Python on a busy computer:

| Joints | 1 | 3 | 12 | 24 | 48 |
|---|---:|---:|---:|---:|---:|
| Ours | 0.08 | 0.11 | 0.28 | 0.48 | 0.87 |
| Bullet | 0.19 | 0.24 | 0.59 | 1.1 | 2.6 |

## Recommendation

1. **Use our engine now**, for joint, limb and whole-robot runs with drives in the loop. It is readable, closes its energy books and takes 50 µs steps.
2. **Keep Bullet as the outside check on motion.** Do not build on it: it is barely maintained.
3. **Add MuJoCo when hands must grasp or shapes get complex.** It has the actuator plug-ins, licence and upkeep we want, and a small package.
4. **Consider Drake later** if grip pressure across a soft pad matters, installed without Mosek.

### What the owner would need to approve

Nothing below was downloaded. Hashes are PyPI's, for Python 3.14 on 64-bit Linux.

| Package | Size | Needs | SHA-256 |
|---|---|---|---|
| `mujoco-core` 4.2.0 (**suggested**) | 10.0 MB | numpy only | `41323e84f384ada5f2fa753d0ce507611676671d12456a17b1a53e043f90c2f4` |
| `pin` 4.1.0 (Pinocchio, optional) | 10.0 MB, plus its libraries | several `cmeel` packages | `4f9ae5cd6738b86719a4e9877c874005cf08f988a402f0c7d5b991711a064289` |
| `drake` 1.60.0 (only without Mosek) | 39.2 MB | matplotlib, pydot, PyYAML | `5d6bd127154a01f7bae2201788064062d1e09bacc75979103daae052b3c20e24` |

## Swapping engines

An engine is a class with these members. `bullet.py` is a working example in 70 lines.

| Member | Meaning |
|---|---|
| `names, q, qd` | Moving joints in URDF file order. Read-only, updated in place |
| `reset(q, qd, base, base_vel)` | Base is x y z and quaternion with w last |
| `step(h, tau)` | Move on by h with constant torque at the gear outputs |
| `push(link, force, point)` | World force, stays until changed. One number means along x |
| `inverse(q, qd, qdd)` | Torque needed for a motion, bearing drag included |
| `base() contacts() energy()` | As in SPEC.md 4.4 |
| `accel() where() sums()` | Added here, for checks |
| `ignored` | Contact settings this engine does not obey |

A new adapter must pass G5, stand within 1% of its weight, and state what it ignores.

**Notes for a MuJoCo adapter** (from its documents, not tested):
- Its contact stiffness sets an acceleration, not newtons per metre. Fit it by matching how far a foot sinks.
- Its contact time constant is held to at least two steps, so 50 µs steps allow much stiffer contact than its default 2 ms step.
- It silently ignores misspelt URDF names. Run `urdf.read()` first.
- Keep rotor inertia out of the robot file, since the drive model already has it.

Sources, version 4.2.0 of MuJoCo's `doc/modeling.rst`, `doc/XMLreference.rst` and `doc/programming/extension.rst`; Drake 1.60.0 `multibody_plant.h`, `parsing_doxygen.h` and `LICENSE.TXT`; the README of each other project; release dates from the GitHub API; packages from the PyPI JSON API.
