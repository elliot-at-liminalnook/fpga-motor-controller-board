# One test script for the simulator and, later, the robot

You write a short Python script that moves joints. The same file runs against our short model, against the maker's
own control code, against the maker's real firmware in an emulator, and through the maker's Python library.
**Everything here is simulation. Nothing was tried on hardware, and no file here can open a device.**

## Start

    python3 independent/commercial/openstack/interface/hello.py

It swings a simulated arm three ways, draws the motion and compares the messages. The program is `scripts/hello.py`.

## Parts of a test

| File | Holds |
|---|---|
| `robots/NAME/robot.urdf` | links, weights, end stops |
| `robots/NAME/joints.toml` | per joint: drive, motor, gear, bus, limits, settings. A number of your own needs a `basis`: where it came from |
| `scripts/NAME.py` | the program. Each `yield` ends one control cycle |
| `scenarios/NAME.toml` | robot, script, length, faults, and pass or fail limits, each with a reason |
| `NAME.toml` named by `world = "..."` | optional: floor, pads, and whether the robot is free to fall. [Example](../demo/worlds/touch.toml). Needs `--parts openstack` |

    R="python3 -m independent.commercial.openstack.interface.run"
    $R swing                                 # our short model
    $R swing --level switch                  # the maker's control code
    $R swing --level chip                    # the maker's firmware, about 20 s per simulated second
    $R swing --level real --behind switch    # through the maker's Python library, robot in memory
    $R swing --parts openstack               # shared drive model (twin/) and robot (robot/) instead of the small stand-ins
    $R replay FOLDER                         # the script again, on recorded answers
    $R regress                               # every scenario against baseline.json

Write angles as `deg(20)` or plain radians. Mixing units, such as a speed sent as an angle, is refused.

## What stops a run

| Word | Meaning |
|---|---|
| `refused` | target outside the joint's range, or further than the speed limit allows |
| `stale` | the last answer is older than the joint's time-out. An old number cannot be read at all |
| `fault` | the drive reports a fault, timed out, or switched itself off |
| `aborted` | your script called `bot.abort()` |

A scenario may also say when the program has to end, with `end_from_s` and `end_to_s`. Use them in every fault test: a stop before the fault proves nothing.

After any of these every drive is told to stop. If the program dies instead, each drive lets go by its own time-out.

With `--parts openstack`, `truth/body/...` holds the push of the surroundings, the body's position and its tilt. The script cannot see them.

`outside_trusted_range` in a result names joints where the short model should not be believed. The limits are in [`twin/`](../twin/README.md). It does not turn a pass into a fail.

Checks on `truth/...` use values only a simulator knows. On hardware they read `cannot tell`, never `pass`.

## Moving to hardware

Only the link changes. `path/` owns that step, its permissions and the real serial device. Faults in a scenario are refused with a real link.

## What this does not show

- `slip_small` passes because the program does **not** notice an encoder that slipped by 0.1 rad. One encoder cannot show it. This is a known blind spot.
- An angle is taken from the declared starting pose. If the arm is not there, every angle is off by that much.
- An unsupported arm sags about 7 mrad while the drive measures its current sensors before switching on.
- An answer is matched to its request by a mark with four values. After several lost answers the age may read too high for a few cycles, not too low, provided a drive answers in order.
- The stand-in robot takes only separate hinges. Chains, contact and falling need `--parts openstack`.
- `WallClock`, which keeps real time, has only run against a simulated robot (`path/realtime.py`), never a real cable.

Tests: `tests/test_openstack_interface.py` and `tests/test_openstack_interface_drives.py`. Speeds: `speed.json`.
