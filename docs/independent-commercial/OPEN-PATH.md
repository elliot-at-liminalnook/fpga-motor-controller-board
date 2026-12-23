# The open test environment runs from one joint to a 24-joint robot

Written 2026-12-22 04:18 UTC, corrected after an independent review. Repairs added 2026-12-22 04:44 UTC. First version 02:27 UTC the same day.

**It works today, in simulation, with one command** after a [one-time set-up](../../independent/commercial/openstack/README.md#run-it). The same test files run on one knee, a three-joint leg and a 24-joint robot, each with a normal motion, a contact and a fault. The robot also stands on its own feet. In the one-joint and leg runs the drive maker's own control code can take the place of our short model. Joint angles barely change. The peak torque of a lightly loaded ankle does.

**The most useful result so far: the force on a one-joint bench is not the force in a leg.** The same knee with the same command pushed a pad with 9.3 N alone and 2.9 N as part of a leg. The hip's springiness alone would halve the push. Play in two gears, the free movement before the teeth touch, takes the rest. The springiness and play measured on one joint do predict the leg: 3.1 N by hand, without friction. So measure stiffness and play on the bench, and take forces from the robot model. The one-third is for this 13 mm press only ([other depths](../../independent/commercial/openstack/demo/limits.md)).

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: supply off, and the meter reads close to 0 V. No stop described here is certified, and none protects people. The simulation needs no such care. Everything after it does.

**No hardware was measured. We own none.** Run it with the [builders' guide](../../independent/commercial/openstack/README.md). All numbers here are in its [report](../../independent/commercial/openstack/demo/report.md) unless another page is named.

## How it fits together

```
your test script  →  the maker's messages  →  simulated drive, 3 levels  →  gear torque  →  robot body and contact
                                           ↘  real drive (later)         →  real gear   →  real robot
```

Scripts talk to drives only in the drive maker's own messages. Whatever answers can be swapped, so a script does not change when hardware arrives.

| Level | What runs | Trust it for | Time for one simulated second |
|---|---|---|---|
| 0 | The maker's compiled program in its processor model | Messages, settings, time-outs, changed programs | about 20 s per joint |
| 1 | The maker's control code on our detailed motor | Small currents, tuning, sensor faults | 1–1.5 s per joint |
| 2 | Our short model | Motion, contact, whole robots | about 2 s for 24 joints, scripts and messages included |

Levels mix: we ran 24 joints with one knee in full detail.

## What works today

| Part | Evidence, all simulated |
|---|---|
| One joint at all three levels | Same swing within 0.19 mrad RMS of the compiled firmware, for one motion of one nominal joint **without gear friction**, which level 0 cannot hold ([`chip.json`](../../independent/commercial/openstack/demo/chip.json)) |
| Leg and robot, level 2 against level 1 | **3 of 6 comparisons within limits** (6 of 9 with the single knee). All angles are within 0.8 mrad and knee torque within 1.3%. The three misses are the ankle's peak torque, off by up to 0.11 N·m or 17%, when its gear teeth hit once. In the robot only one joint of 24 ran the maker's code |
| Leg against robot, both at level 2 | Identical, 3 of 3. This checks the bookkeeping only |
| Contact | Steady push within 5% of a hand calculation, with and without gear play. The standing robot's floor force matches its weight within 0.1% |
| Fault: slipped motor sensor | **Large slips only.** The test program stops a 0.45 rad slip in 15–25 ms and a 0.2 rad slip in 91–155 ms, with the joint up to 88 mrad off. It never notices 0.1 rad, which leaves the joint up to 20 mrad off. The drive says nothing at any size. This is a check inside the test program at 500 cycles a second, not the separate [watcher board](../../independent/commercial/studies/watcher/), which so far stops healthy arms too often in its simple form ([count](topics/WATCHER.md), [better design](topics/GUARD.md)). A second angle sensor after the gears closes this gap |
| Road to hardware | Through the maker's Python library a script sees identical numbers, which only checks the plumbing. In real time, through the maker's serial code and a pretend serial port, one knee and the leg finished with no lost or bad message ([`realtime.json`](../../independent/commercial/openstack/path/realtime.json)) |
| Speed of the test program | Fine for a leg: 0.4 ms of each 2 ms cycle. **Too slow for 24 joints:** 1.4–2.1 ms, over the limit in 14–58% of cycles on a busy computer ([`pace.json`](../../independent/commercial/openstack/demo/pace.json)). A newer compiled version needs 5 µs for 24 joints and 10 µs for 48 ([engine](topics/ENGINE.md)) |
| Purchase and test plan | [Stages, prices, licences](OPEN-HARDWARE.md), with a program that refuses to skip a gate |

## What is still a stub

- **Walking.** Corrected on 2026-12-22: there is now a simulated tilt sensor and a balance program, in a study of their own. With balance on, the robot survived shoves about 23% bigger backwards, 13% forwards and 6% sideways than with stiff joints in the same stance ([balance](topics/BALANCE.md)). That program cannot take a step. A separate study now takes nine slow steps: 22 of 24 simulated robots finished ([stepping](topics/STEPPING.md)). The two programs are not joined yet.
- **Grasping.** Contact is balls against floors and boxes. Links pass through each other.
- **Motor choice.** All 24 joints use the same small motor and gear, as a placeholder.
- **The real cable.** The code for a real adapter has only met a pretend one, with up to three joints in real time.
- **Known defects.** One of six is left: ordinary test scripts cannot read tilt. The balance study has its own simulated sensor and program, not yet connected to them. That program also needs a filter: a drive that answers 1 ms later costs a fifth of the forward shove. The shared runner now takes floors, pads and free robots itself ([builders' guide](../../independent/commercial/openstack/README.md#defects-found-in-the-parts)).
- **Missing gates.** The three-joint arm has not been compared with our older arm model. Halving the time step changes the verdict in 2 of 58 drive scenarios, both at the torque limit ([twin](../../independent/commercial/openstack/twin/README.md)).

## The next five steps

1. **Mostly done on 2026-12-22: a fast test program, a body sensor and a simple balance program** ([engine](topics/ENGINE.md), [balance](topics/BALANCE.md)). Next, let ordinary scripts read the body sensor, give the balance program a filter, and join it to the separate [stepping](topics/STEPPING.md) program.
2. **Choose real motors and gears per joint** and rerun. The model already warns when a motor sits at its torque limit.
3. **Your decision: buy one moteus c1 and record its noise.** $298 and 12 hours, estimated, with no motor ([first joint, part A](topics/FIRSTJOINT.md#checklist-for-a-beginner-in-order)). The answer may be "unclear". **Skip this step if you will never need gentle fingers.**
4. **Name the exact motor and gear of the first joint, make its prediction and save it in Git, all before you order it.** The prediction we saved is for an mj5208 motor and a 9:1 gear that is no product: its friction comes from one actuator and its stiffness is borrowed from another part ([why](topics/FIRSTJOINT.md#the-first-joint-predictions)). It will not fit what you buy.
5. **Your decision: buy that joint.** About $1,490 and 97 hours from nothing, or about $1,260 and 85 to 90 hours more after step 3, estimated ([OPEN-HARDWARE.md](OPEN-HARDWARE.md)). Then one limb with a separate stop board, then the robot one limb at a time.

Steps 1, 2 and 4 cost only time. This is the same order as in the [recommendation](RECOMMENDATION.md).

## What the first real joint must measure

In this order, because the gear matters most. When the short model knew only the parts list and not the actual gear, its peak torque was off by up to 26% ([twin](../../independent/commercial/openstack/twin/README.md)).

| Measure | How | Why |
|---|---|---|
| 1. Gear friction, both directions, cold and warm | Slow turns with a known weight | Both simulated drives share one friction law, so only hardware can test it |
| 2. Gear play and stiffness | Clamp the motor, load the output both ways with a known weight and never by hand, read an outside angle sensor | Decides how contact settles, takes nearly half of the leg's push, and causes our three missed limits |
| 3. Torque per ampere | Lever and scale | Every force depends on it |
| 4. Link weight, balance point, swing period | Scale, edge, free swing | Checks the robot model without a drive |
| 5. Push and first hit on a pad | Load cell | Pad stiffness is a guess today |
| 6. Damping at which the motor starts to shake | Raise it in small steps at low torque | With factory loop settings the model shakes at 160 Hz while the arm still looks fine. Our demonstration joints also shake at the set-up tool's default of 200 Hz, so they use 667 Hz, the most that tool allows on this board |
| 7. Reply times for an hour, and what happens when messages stop | Recorder | Real cable delay has never been measured here |
| 8. Supply cut, frozen drive, unplugged cable | Current-limited supply, padded stops. **Not alone:** the frozen-drive test needs a helper who has used a debug probe | Fault behaviour is only simulated |

- **Predict first, then measure.** Otherwise the model is adjusted to fit and proves nothing.
- **Use a reference outside the drive:** a protractor or second angle sensor, a known weight and a strong end stop. In our [set-up study](COMMISSIONING.md), motor signals alone missed all ten wrong-gear and slipping-coupling cases. A push on the end stop found the slips. A wrong gear ratio needs the outside reference.
- **One good joint does not prove the next.** Measure three before trusting any estimate of how much they vary.

## How open is each drive, and how well can we simulate it?

| Drive | Board files | Program | Connected here today | What more could be connected |
|---|---|---|---|---|
| moteus | Apache 2.0. Source files only, no factory files or parts list | Apache 2.0 | All three levels | – |
| VESC 6 open hardware | MIT | GPL 3 | **Yes, since 2026-12-22**, with its messages. As delivered it does not yet replace moteus in a leg ([second drive](topics/SECONDDRIVE.md)) | Level 0: no processor model tried |
| ODrive | v3.4 is MIT but needs paid design software. No files found for newer boards | v0.5.6 is MIT | No | The same, for the old program |
| Revision E | Ours, no board exists | Ours | No | Level 1: our joint simulator already runs its [current loop](../../independent/commercial/adapters/reve/README.md). It has no message format yet |
| RobStride and similar | Closed | Closed | No | Only behaviour guessed from outside |

**Do not rank the drives by the "connected" column.** It shows where we put our work first. One advantage of moteus is real: its maker publishes the processor model that level 0 needs. We did not look for one for the others. Licences are from our [open-board study](topics/BUILDOPEN.md) and [pinned sources](../../independent/commercial/vendor.lock).

## Decision for you

**May we download MuJoCo when hands must grasp?** It is a free robot simulator under the Apache 2.0 licence, 10 MB. It is not in the Arch Linux archive, so your rules require your approval. Saying no delays none of the five steps.

## What this does not show

- Agreement between levels is not proof. They share assumptions about gears.
- The published runs use one nominal simulated robot. Weights, pads and gears are estimates or other people's measurements.
- Slip times, press depths and hand checks use the short model on one nominal unit.
- The program's speed was measured on one busy computer. An idle or faster one does better.
- Bending links and stretching cables are left out until a real limb shows they matter.
- A good simulation never makes powered testing safe by itself.
