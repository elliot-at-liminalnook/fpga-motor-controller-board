# Compared: CAN command-to-torque delay, blind value against ours

**The bus arithmetic agrees. Two other parts do not.**

- **Order to transistors: broad agreement.** With six drives on one USB adapter, the blind page gives 0.59 ms for the average drive. Our fleet model's inputs give 0.73 ms.
- **The joint model's 0.3 ms is right for one drive on a bus.** It is too short for a limb with six: about 0.7 ms on average and 1.0 ms for the last drive. The reason written beside the value is also wrong.
- **The blind current rise is too slow.** It gives 1.8 ms to 90 % at a 200 Hz setting. The maker's code also feeds the wanted current forward, so we get about 0.4 ms by hand.
- **No published distance should move by more than about 2 mm at the hand.** That is a hand estimate, not a rerun.

Nothing here was measured by us. "Ours" means simulation, vendor code run in an emulator, or hand sums from those inputs. "Blind" means the estimates in [can-latency](can-latency.md).

## What we use today

| Where | Value | What it covers |
|---|---|---|
| `joint/host.py:6`, `BUS_S` | 0.3 ms, fixed, same for every joint | Order leaves the robot computer, until the drive has it |
| `joint/host.py:6`, `EVERY` | 2 ms | Time between orders |
| `joint/outside/data.py:32-34` | 600 Hz current loop, 20 kHz switching | Speed of the current in the virtual joint |
| [FLEET](../../FLEET.md) | 179 to 432 µs | Drive only: complete frame to new voltage, fastest to 99 %, moteus c1 |
| [FLEET](../../FLEET.md) | 4.5 ms at 250 Hz, 2.5 ms at 500 Hz | Oldest measurement still acted on. It includes waiting a whole cycle |

The last row answers another question. It must not be set against the blind 2.4 ms.

## Order to transistors, like for like

This runs from the computer handing over an order until the drive's new voltage acts. It is for the average drive on the bus. Our columns are hand sums from the inputs in `studies/fleet/bus.py` and the emulator's x1 median.

| Drives on one bus | Blind | Ours, USB adapter | Ours, PCIe card |
|---|---:|---:|---:|
| 3 | 0.42 ms | 0.52 ms | 0.34 ms |
| 6 | 0.59 ms | 0.73 ms | 0.45 ms |
| 12 | 0.95 ms | 1.16 ms | 0.67 ms |

**By hand, six drives on USB:**

- Computer and adapter: 5 + 130 + 20 = 155 µs.
- One 16-byte order on the wire: 64 µs. The adapter then rests 80 µs, so orders follow 144 µs apart.
- The average drive waits for 2.5 others: 2.5 x 144 = 360 µs.
- The x1 drive itself: 153 µs.
- Sum: 155 + 64 + 360 + 153 = 732 µs. For the last drive, 5 x 144 replaces 360, giving 1092 µs.

**By hand, six drives on PCIe:** 50 + 64 + 2.5 x 74 + 153 = 452 µs.

**Check:** the spacing predicts 5 x 144 = 720 µs between first and last drive. The stored simulation says 782 µs for x1, which also contains the drives' own scatter (`studies/fleet/results/arch.json`, `boards`).

## Where the two differ

### 1. Time inside the drive: ours is better

| Complete frame to new voltage | Typical | Slow |
|---|---:|---:|
| Blind estimate | 80 µs | 166 µs |
| Ours, x1 at 15 kHz | 153 µs | 367 µs (99 %), 411 µs (longest of 300) |
| Ours, n1 at 20 kHz | 159 µs | 325 µs, 445 µs |
| Ours, c1 at 30 kHz | 204 µs | 432 µs, 632 µs |

Ours comes from the maker's compiled firmware in an emulator ([emulator page](../../../../independent/commercial/emulator/README.md), section 3). The blind page had to guess and said so. The firmware handles orders in spare time between control steps, which makes the long tail.

With our 153 µs in place of 80 µs, the blind figures become 0.49, 0.67 and 1.02 ms. Our USB figures are then 6 to 14 % higher.

The virtual joint runs its x1 at 20 kHz. That rate was not emulated on x1.

### 2. Rise of the current: ours is better

**The blind page treats the loop as first-order.** That gives 2.3 / (2 pi x 200 Hz) = 1.83 ms to 90 %.

**The pinned firmware does more.** It adds wanted current x resistance straight to the voltage. The code is at `vendor/moteus/fw/bldc_servo_control.h:1178-1181`, and the factor is 1.0 by default (`bldc_servo_structs.h:603`).

**Our bench shows the effect.** On c1 at the 200 Hz setting, delivered current falls to 71 % only at 652 Hz ([moteus adapter page](../../../../independent/commercial/adapters/moteus/README.md)). That is simulation of the maker's code, with a different motor.

**By hand for the virtual joint's motor.** Resistance is 0.0271 Ω and inductance 9.9 µH, so R / L = 2737 per second. The remaining error after a small step is:

- 200 Hz setting: 1.849 e^(-2737 t) - 0.849 e^(-1257 t). It reaches 10 % at **0.41 ms**.
- 600 Hz setting: 3.650 e^(-3770 t) - 2.650 e^(-2737 t). It reaches 10 % at **0.24 ms**.

Both then overshoot by 12 to 13 %. The sum ignores sampling delay, voltage limits and wrong motor values.

**Large steps are slower.** The firmware limits how fast part of the loop may change its wanted current, to 10 000 A/s. On n1, a 5 A swing cut the 71 % point from 1530 to 641 Hz in our bench. Neither page has a time for a 20 A step.

**So for six drives on USB and a small step, order to 90 % current is about 0.73 + 0.24 = 1.0 ms.** The blind page says 2.4 ms. Most of the gap is this item.

### 3. The adapter's rest between frames: open

Both sides rest on the same [maker's benchmark](https://blog.mjbots.com/2025/09/25/improved-performance-for-mjcanfd-usb-1x/).

- Blind: no rest between frames. A straight line through the points at 3 and 10 drives gives 618 Hz for 6. The maker measured 630 Hz.
- Ours: 80 µs of rest, fitted. It gives 661 Hz for 6, and 442 Hz for 10 against 410 measured.

In that benchmark, replies can fill the rest. Our fleet sends orders without replies, so there the rest counts in full. **No published test covers that pattern.** Without any rest, our six-drive average would be 155 + 64 + 2.5 x 64 + 153 = 532 µs, not 732 µs.

FLEET says the model was fitted to 1 and 10 drives. The stored fit is still 7.9 % too fast at 10, its worst point.

## The 0.3 ms in the joint model

**Its stated reason does not fit its use.** The comment in `host.py` cites 0.3 ms "from frame to current". That figure is 301 µs in `openstack/twin/README.md`. Its clock starts when a complete frame has already reached the drive. It holds no computer, adapter or wire time. The model uses it for exactly those parts, and then adds the drive's control steps again.

**One drive on a bus lands near 0.3 ms anyway.** Adapter 155 + wire 64 + missing background work 106 = 325 µs. The 106 µs is the part our level 1 leaves out, by the same README.

| Drives on one USB bus | Average order delay to use | Last drive |
|---|---:|---:|
| 1 | 0.33 ms | 0.33 ms |
| 3 | 0.47 ms | 0.61 ms |
| 6 | 0.69 ms | 1.05 ms |

Each drive after the first adds 144 µs, or 64 µs if the adapter does not rest.

## Should our values change?

| Value | Advice | What it would move |
|---|---|---|
| `BUS_S`, single virtual joint | **Keep 0.3 ms.** Correct the comment | Nothing |
| `BUS_S`, whole leg or limb | **Change.** Use 0.33 ms + 0.144 ms for each drive ahead in the queue | See below |
| Fixed delay | Add a slow tail: +0.2 ms at 99 % for x1 (367 - 153 µs) | Little. It is far under the 20 ms permission |
| 600 Hz current loop | **Keep.** The maker's tool allows 20 000 / 30 = 667 Hz | Nothing |
| FLEET's "179 to 432 µs" | Say that it is c1. For x1 it is 119 to 367 µs, for n1 130 to 325 µs | Wording only |
| FLEET's force and tilt tables | Keep. They already use the queue and the drive's delay | Nothing |

**Size of the change, by hand.** The last of six drives goes from 0.3 to 1.05 ms, so 0.75 ms later. The joint's top speed is 4.69 rad/s.

- Angle behind the plan: 4.69 x 0.00075 = 3.5 mrad. At 0.4 m that is 1.4 mm.
- When the robot computer falls silent, the last order arrives 0.75 ms later, so the drive lets go that much later. That is also about 1.4 mm.
- The whole-leg balance smooths its speed over 30 ms (`studies/wholeleg/rig.py`). We expect 0.75 ms to matter little there, but nobody has run it.

**The advice stays the same:** bought drives, each holding its own stiffness, on ordinary CAN FD. The stop boards do not use this path to stop a joint.

## What the blind page adds

- **A silent computer is a much larger delay.** It cites a published worst case of 9.4 ms on an ordinary Linux computer under stress. FLEET leaves out computer delays beyond a few tens of µs.
- **An old order could arrive late.** It reports that the USB adapter may hold an unsent frame for 50 ms by default. We found no such case in FLEET. The numbered orders in [WATCHMORE](../../topics/WATCHMORE.md) are the matching defence.
- **An event just after a cycle starts waits for the next one.** The joint model has this through its 2 ms beat.

Both pages agree that the factory setting keeps an old order alive for 100 ms. Our joint uses 50 ms.

## How sure

| Statement | Evidence | Confidence |
|---|---|---|
| Frame times and queueing agree | Two separate sums and the maker's measured rates | High |
| Drive's own delay is about twice the blind guess | Maker's firmware, our emulator | Medium: no hardware check of this delay |
| Current rises faster than the blind value | Code reading, our bench and a hand sum | High for the direction, medium for 0.24 and 0.41 ms |
| 0.3 ms is short for a six-drive limb | Hand sum from fleet inputs | High that it is short, medium for 0.7 ms because of the adapter's rest |
| Effect at the hand is under 2 mm | Hand sum at top speed | Medium: no rerun |

One wider warning comes from the [reality check](../reality/REPORT.md), item 6. It lists 7.5 ms of delay fitted on real legged robots. That may include the robot computer, so neither value here should be read as a whole robot's delay.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**A. Does queueing matter to the whole leg?**

- **Why:** the leg gives all its joints the same 0.3 ms.
- **Method:** rerun healthy standing and stepping with 0.33 ms + 0.144 ms per drive ahead, then with 1.05 ms for all.
- **Expected by hand:** under 2 mm of extra hand or foot error, no new false stops.
- **Would change our minds:** any fall or false stop that 0.3 ms did not show.
- **Load:** heavy. **Priority:** medium.

**B. Does the USB adapter rest between orders that ask for no reply?**

- **Why:** it decides between 0.53 and 0.73 ms for six drives.
- **Method:** send six 16-byte orders at once and record the bus. No motor is needed.
- **Expected by hand:** starts 144 µs apart with the rest, 64 µs without.
- **Would change our minds:** a spacing under 100 µs.
- **Load:** hardware. **Priority:** medium. It can share the set-up of the blind page's own card.

**C. How fast does current rise in the virtual joint?**

- **Why:** the two pages differ most here.
- **Method:** in the existing bench, step the wanted current by 2 A and by 20 A at 200 and 600 Hz, x1 at 20 kHz.
- **Expected by hand:** 2 A reaches 90 % in about 0.24 ms at 600 Hz and 0.41 ms at 200 Hz, plus sampling delay.
- **Would change our minds:** more than 1 ms for the 2 A step at 200 Hz.
- **Load:** light. **Priority:** high, because it is cheap.
