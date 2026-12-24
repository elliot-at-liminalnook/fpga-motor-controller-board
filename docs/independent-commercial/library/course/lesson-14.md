# Lesson 14. CAN FD, time-outs and late messages

**A time-out notices silence. It does not notice an old message.** A joint needs a check for each.

Afterwards you can:

- work out how far the hand moves after the computer goes silent;
- choose the moteus time-out settings and say why;
- name three message faults that a time-out misses.

Joint numbers here are hand sums or our simulation. Nothing was built or measured.

## Words

- **Drive:** the board that powers one motor. Ours is a moteus x1.
- **Order:** one message to a drive: angle, speed and extra torque.
- **Planner:** the program that works out the orders. A separate **sending program** may put them on the bus.
- **Stop board:** our planned extra board. It watches the joint and can close its brake.
- **rad:** a unit of angle. One turn is 6.28 rad. Angle in rad × arm length = distance along the arc.

## The bus

**CAN FD** is a two-wire bus shared by several drives. A **frame** is one message on it. moteus sends the start and end of a frame at 1 Mbit/s and the data at 5 Mbit/s [S1].

A 16-byte order with a short address has 29 slow and 161 fast bits. Extra bits that keep receivers in step come on top [S2]:

29 / 1 Mbit/s + 161 / 5 Mbit/s = 29 + 32 = 61 µs

An order that asks for an answer usually needs the long address [S1]. That adds 19 slow bits: 80 µs.

**The wire is not the slowest part.** With six x1 drives on one USB adapter, we estimate 0.7 ms on average from computer to new motor voltage [S3].

**A damaged frame can become a late one.** The receiver rejects it, and the sender's bus chip may send it again. moteus does so for its answers [S4]. For orders it depends on your computer's adapter, so check its settings.

## When orders stop

Each order restarts a countdown in the drive. At zero the drive enters mode 11, "timeout". New motion orders are then ignored until a stop command arrives [S5].

| Setting | As delivered [S6] | Our choice [S7] |
|---|---|---|
| `servo.default_timeout_s` | 0.1 s | 0.05 s |
| `servo.timeout_mode` | 12: resist motion only | 10: slow down, then hold |

- **Mode 12 lets a loaded arm sink.** It resists speed but holds no angle.
- **Mode 10 holds only while the drive works.** It needs power, a good angle sensor and a running program. Other faults need the brake and the stop board.
- **Until zero, the drive obeys the last order.** If that order contained a speed, the target angle keeps moving. Ours do.

## Worked sum: the computer dies at top speed

The arm swings down at 6 rad/s, about the top speed in our simulation [S8]. The hand is 0.4 m from the joint. We use mode 10 and slow down at 100 rad/s² [S7].

1. **Hand speed:** 6 rad/s × 0.4 m = 2.4 m/s.
2. **Countdown:** 2.4 m/s × 0.05 s = 0.12 m = 120 mm.
3. **Slowing down:** speed² / (2 × deceleration) = 36 / 200 = 0.18 rad. Times 0.4 m, that is 72 mm.
4. **Sag:** the computer's orders contained extra torque to carry the load. Mode 10 drops it [S5]. The drive then acts like a spring of 400 N·m per rad [S9]. The load, 17.3 N·m, stretches it by 17.3 / 400 = 0.043 rad, or 17 mm.

| Time-out | Countdown | Slowing | Sag | Total |
|---|---:|---:|---:|---:|
| 100 ms | 240 mm | 72 mm | 17 mm | 329 mm |
| **50 ms** | 120 mm | 72 mm | 17 mm | **209 mm** |
| 20 ms | 48 mm | 72 mm | 17 mm | 137 mm |

**Can the motor do it?** Inertia says how hard it is to change a speed. Arm and motor together count as 0.308 kg·m² at the joint [S9].

- Joint torque: 0.308 × 100 + 17.3 = 48 N·m. The first part slows the arm, the second carries it.
- Motor torque, through the 15:1 gear: 48 / 15 = 3.2 N·m.
- Current: 3.2 N·m / 0.083 N·m/A = 39 A [S10]. Our limit is 60 A [S7].

**Left out:** friction, gear play, the arm's lag behind its target, and where the braking energy goes.

**Mode 10 needs a third setting.** It slows down at `servo.default_accel_limit`. As delivered that is 50 motor turns/s² [S6], or 50 × 6.28 / 15 = 21 rad/s² at the joint. Slowing then takes 36 / 42 = 0.86 rad: 343 mm instead of 72 mm. For 100 rad/s², set 100 × 15 / 6.28 = 239 motor turns/s².

**That setting also limits normal orders** that carry no limit of their own [S5].

## Why not 20 ms?

**A short time-out also stops healthy arms.** In one simulation the computer paused for 20 ms. With a 20 ms time-out, the drive stopped on three of three arms. With 25 ms, all three carried on [S11].

So that test does not prove that 50 ms is right. It shows that the time-out must be longer than the longest pause. Our simulated computer sends an order every 2 ms, so 50 ms is 25 orders. Measure your computer's longest pause, choose a time-out well above it, then check that the travel fits your space.

**In the virtual joint another limit acts first.** Our firmware change puts a 20 ms **permission** in each order. When it ends, the drive lets go and the brake must catch the arm. The 50 ms hold never gets its turn.

- For a computer that dies at 4.7 rad/s we predict 115 to 148 mm of hand travel [S8].
- The sum above, at 4.7 rad/s and 50 ms, gives 94 + 44 + 17 = 155 mm.
- A 20 ms permission has the same weakness as a 20 ms time-out: a pause that long stops a healthy arm.

This change is [not cleared for a loaded joint](../../topics/PATCHREVIEW.md).

## Common mistake: "it arrived, so it is new"

**Any valid motion order restarts the countdown, however old its content.** We found no order number or time stamp in the maker's protocol pages [S1].

Three faults pass a time-out:

1. **One order repeated for ever.** The sending program lives, but the planner has stopped. In simulation this went unnoticed on 5 of 16 machines, with the hand up to 182 mm off its path [S8].
2. **Every order late by the same amount.** After the first gap, the rhythm looks perfect.
3. **Fresh orders with wrong angles.**

**Each needs its own check.** Stock moteus has none of the first two; they are our proposals [S13].

- **Order number,** written by the planner. It stands still in the first fault.
- **Echo.** The drive sends its clock count in each answer, and the planner copies it into the next order. An old count exposes the second fault.
- **Limits on angle and speed.** They only bound the third fault.

**Do not stop for one late order.** An early version of our stop board's rule would have stopped 20 of 28 healthy simulated machines. The later one ignores one old order and acts on two in a row [S12].

**Check the mode too.** The countdown acts in position mode and in "stay within bounds" mode. It does not act in current mode, where the order is a motor current and not an angle [S5]. Such an order can outlive the computer.

## Three questions

**1. The hand moves at 1 m/s and the time-out is 50 ms. How far does it go before the drive reacts?**
1 m/s × 0.05 s = 50 mm. Slowing and sag come on top.

**2. Orders come every 2 ms, and suddenly all are 10 ms late. Does a 20 ms time-out act?**
No. There is one gap of 12 ms, then the rhythm returns. At 6 rad/s the hand is 6 × 0.010 × 0.4 = 0.024 m = 24 mm behind.

**3. The sending program runs, but the planner has crashed. Which check notices?**
An order number written by the planner. A number written by the sending program would keep counting.

## Read next

1. [How a wrong order gets through our design](../orders/ours.md).
2. [Coordinating 24 and 48 drives](../../FLEET.md): drives per bus, and what one failure does to the rest.

## Sources

Read 2026-12-23. "Code" is our saved moteus source, commit `dfd74db6`.

- **S1** moteus [CAN page](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/protocol/can.md) and [registers](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/protocol/registers.md), searched for "sequence" and "timestamp". Maker's specification. Long address: the example ID 0x8001 asks for an answer, and the maker's library uses the long form above 0x7ff (`lib/python/moteus/transport.py:337`).
- **S2** [frames.py](../../../../independent/commercial/studies/fleet/frames.py), `bits`. Our calculation; we did not reopen the CAN FD standard.
- **S3** [Delay comparison](../blind/can-latency-COMPARE.md). Estimate.
- **S4** Code, `fw/moteus.cc:235`. This covers frames that the drive sends. Resending in general: [delay page](../blind/can-latency.md), "Faults"; not checked against the standard.
- **S5** Maker's [time-out page](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/troubleshooting/timeout-mode-11.md) and [settings page](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/reference/configuration.md); code, `fw/bldc_servo_control.h:1582-1604` (mode 10), `:1755`, `:1805`.
- **S6** Code, `fw/bldc_servo_structs.h:624`, `:644-654`.
- **S7** [PACKAGE](../../topics/PACKAGE.md), settings list. Our choice. It is written for a 14:1 gear, so it says 223 where 15:1 needs 239.
- **S8** [VIRTUALJOINT](../../topics/VIRTUALJOINT.md). Our simulation. The 4.7 rad/s is in [predict.py](../../../../independent/commercial/joint/predict.py), line 16.
- **S9** [data.py](../../../../independent/commercial/joint/outside/data.py), lines 21-34. Model inputs; the inertia is partly estimated.
- **S10** [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s, amps at the peak of the wave. Maker's specification.
- **S11** [CAPSTONE](../../topics/CAPSTONE.md), "False stops and pauses". Our simulation.
- **S12** [WATCHMORE](../../topics/WATCHMORE.md), "The late message". Our simulation.
- **S13** [Our orders page](../orders/ours.md), checks B and C. Proposal, not built.

Checked by a second reader, 2026-12-23. Changed: the drive's resending covers its answers, not your orders; orders that ask for an answer take 80 µs; the 115 to 148 mm prediction is for 4.7 rad/s, not 6; the 20 ms permission acts before the 50 ms time-out; the 25 ms result was added; the 239 setting for 15:1 was added; terms are now explained before use.
