# Coordinating 24 and 48 bought drives

**Bought drives on ordinary CAN FD are enough, if each drive holds its own joint stiffness.** One $39 USB adapter per six-joint limb, at 250 commands a second, adds less than 1% to the force error that geared joints already cause. We found no task here that needs Revision E's 5 µs timing. A custom gateway is not justified by coordination.

**Words.** *Host:* the robot's main computer. *CAN FD:* the two-wire network that moteus drives use. A USB adapter, or a faster PCIe card inside the computer, connects it to the host. *EtherCAT:* a faster network that needs other, dearer drives. *A drive holds its own stiffness* when the host sends a target angle, and the drive itself works out, thousands of times a second, how hard to push back when the joint is moved off it.

The exception is a robot whose main computer calculates stiffness itself. That needs about 1,000 updates a second, which stock moteus drives cannot give at useful bus sizes. Buy EtherCAT drives for that, or move the stiffness into the drive.

Written 2026-12-21 23:19 UTC, planetary results rerun 2026-12-22 04:39 UTC with corrected gear friction. **We have no measurements of our own.** Every force, tilt, skew and drives-per-bus figure is our simulation. Drive delays are vendor code executed in an emulator. Prices are documented by vendors, with the exceptions listed below.

## What the robot needs

*Internal force* is the squeeze that limbs put on a shared object without moving it. We clamped 2, 4 or 8 six-joint limbs to one object, moved it at up to 1 m/s and compared each run with a perfect link. *Skew* is the difference in time between joints acting on the same command. Forces below are contact forces at the limb tips, RMS.

| Source of error, 2 limbs | Soft joints, 60 N·m/rad | Stiff joints, 600 N·m/rad |
|---|---:|---:|
| Planetary gear friction, play and encoder | 2.86 N | 11.3 N |
| Cable or direct joint, same list without play | 0.18 N | 1.13 N |
| Host at 100 Hz | 0.25 N | 2.8 N |
| Host at 250 Hz | 0.02 N | 0.38 N |
| Host at 500 Hz | 0.009 N | 0.08 N |
| Host at 1,000 Hz | 0.008 N | 0.02 N |
| 5 µs skew, not corrected | 0.003 N | 0.03 N |
| 100 µs skew, not corrected | 0.07 N | 0.66 N |
| 1 ms skew, not corrected | 0.69 N | 6.6 N |
| 300 µs random timing, 500 Hz, worst of 8 runs | 0.05 N | 0.92 N |
| 1% of frames lost, 500 Hz, worst of 8 runs | 0.04 N | 0.20 N |

The host rows assume *centred* commands: the host works out each target for the moment the drive will act, with speed and torque aimed at the middle of the hold. This costs nothing and matters more than rate. Without it, stiff joints at 250 Hz show 4.4 N instead of 0.38 N.

**A fixed, known skew is harmless.** The host can calculate each joint's target for that joint's own time. Only the random part remains.

**5 µs would matter** if two limbs were joined by about 200,000 N/m and moved at 1 m/s, for 1 N of error. Our soft, stiff and extremely stiff (3,000 N·m/rad) limb pairs came to 1,100, 11,400 and 52,400 N/m. The last needs 19 µs. A much more rigid machine might; these limbs do not.

**Hard landings may want 500 Hz.** *Narrowed on 2026-12-23:* our 24-joint robot stood and stepped as well at 250 Hz as at 1,000 ([balance](topics/BALANCE.md), [stepping](topics/STEPPING.md)). In a 0.2 m drop of a small four-leg robot the peak force on a leg was 228 N at every rate, because it occurs before the host can react. Trunk tilt afterwards does depend on the host:

| Link for a four-leg robot | Peak tilt, ideal joints | Peak tilt, planetary joints |
|---|---:|---:|
| Perfect | 5.8° | 4.2° |
| CAN FD at 250 Hz | 7.3° | 5.9° |
| CAN FD at 500 Hz | 6.4° | 4.9° |
| CAN FD at 1,000 Hz | 6.1° | 4.5° |
| CAN FD at 500 Hz, host also calculates joint stiffness | 8.7° | 7.3° |

**Stiffness calculated in the host** was unstable in the grasp at 100 and 250 Hz, and at 500 Hz with one period of delay. It was stable at 1,000 Hz. Even then, 5 µs of skew changed the force by less than 0.0001 N. So Revision E's 1 kHz has a physical reason in this design. Its 5 µs does not.

## What the wiring gives

Smallest arrangement that worked: commands of 15 bytes (sent as 16) with no reply, then one broadcast question that every drive on the bus answers with 20 bytes. Stiffness and damping stay in the drive's settings. This is about 9 kB/s per joint, against 96 kB/s for Revision E's 48+48 bytes at 1 kHz.

Most stock moteus drives per bus, keeping 20% of each period free:

| Adapter, all with the arrangement above | 250 Hz | 500 Hz | 1,000 Hz |
|---|---:|---:|---:|
| mjcanfd-usb-1x, one bus, $39 | 11 | 4 | 0 |
| Four-port PCIe card, per port, card €392 | 16 or more | 8 | 1 |
| pi3hat, five ports together, $149 | 50 | 20 | 0 |
| CANopen drives at 1 Mbit/s with a shared SYNC frame | 11 | 5 | 2 |

Asking each drive in turn, the simplest way to use the library, gives only 3 per USB bus at 250 Hz.

| Complete link, moteus c1 delays | Adapters | Skew, typical / worst | Left after correction, typical / worst | Oldest data acted on | Force error, stiff cable joints: joints alone → with link |
|---|---:|---:|---:|---:|---:|
| 24 axes, 4 USB, 250 Hz | $156 | 786 / 1,163 µs | 218 / 474 µs | 4.5 ms | 1.44 → 1.77 N |
| 24 axes, 4 USB, 500 Hz | $156 | 786 / 1,163 µs | 218 / 474 µs | 2.5 ms | 1.44 → 1.59 N |
| 24 axes, 4 PCIe ports, 500 Hz | $459 | 451 / 811 µs | 212 / 454 µs | 2.5 ms | 1.44 → 1.57 N |
| 24 axes, 8 PCIe ports, 1 kHz | $917 | 299 / 590 µs | 210 / 453 µs | 1.5 ms | 1.44 → 1.49 N |
| 48 axes, 8 USB, 250 Hz | $312 | 848 / 1,187 µs | 257 / 482 µs | 4.5 ms | 1.73 → 2.05 N |
| 48 axes, 8 USB, 500 Hz | $312 | 848 / 1,187 µs | 257 / 482 µs | 2.5 ms | 1.73 → 1.89 N |
| 48 axes, 16 PCIe ports, 1 kHz | $1,835 | 354 / 595 µs | 243 / 458 µs | 1.5 ms | 1.73 → 1.80 N |
| 48 axes, EtherCAT, 1 kHz | on the drive | under 0.1 µs, documented for the clocks | | not modelled | 1.73 → 1.73 N |
| 48 axes, Revision E target | custom | 5 µs | | not modelled | 1.73 → 1.73 N |

With planetary joints every row above stays within 1% of the joints alone, at both stiffnesses.

- **What remains is the drive's own firmware.** It takes 179 to 432 µs (fastest to 99th percentile) to act on a frame. A faster bus or adapter does not fix that.
- **Stiff cable joints miss our own limit at 500 Hz.** We had fixed in advance that the link should cause at most one third of the joints' error. It causes 0.60 N against 1.44 N, raising the total by 10%. The 1 kHz rows pass, but use almost the whole period, so we do not recommend them.
- **USB at 500 Hz with six drives finishes in 1.91 of 2.00 ms.** Use four per USB bus, or PCIe, where 500 Hz matters.
- **All joints can be read at nearly one moment.** With the broadcast question, readings spread over 330 µs typically, against 3,270 µs asking in turn.
- **8 Mbit/s would save 21–28% of bus time**, but moteus fixes 5 Mbit/s in its firmware.
- **Bit errors are not the limit.** One bad bit in 100,000 caused retries but no missed cycle in 4,000.

**Cost.** For 24 axes, $156 of adapters joins about $4,500 of drives as [PACKAGE](topics/PACKAGE.md) chooses them: 8 moteus x1 and 16 n1, with fans, at single prices. The cheaper r4.11 would be $2,064, but it did not pass our leg check. The cheapest EtherCAT drives we priced total $11,504, and include features moteus lacks. Revision C allowed $357 for its custom gateways. Its calculation put 48 motors at 492 µs of a 1,000 µs cycle, so the gateway should work; it just buys little here.

## When something breaks

Four limbs carrying an object at up to 1 m/s with planetary joints, at 500 Hz. Peak internal force was 39 N with no fault.

**These runs have no gravity.** They show squeeze forces only, not whether the object or a limb falls. A limb that loses power drops unless its brakes hold it, and the others must then carry its load.

| Fault | Peak internal force |
|---|---:|
| Host silent 20 ms, then carries on with the plan | 37–40 N |
| Host silent 50 ms, drives keep their last speed | 43 N |
| Host silent 100 ms, drives keep their last speed | 109 N |
| Host silent 100 ms, drives stop after 20 ms, host then jumps to the current plan | 169 N |
| Same, but the host restarts the plan gently over 50 ms | 71 N |
| One limb loses its bus, holds after 20 ms, others carry on | 137 N (423 N with 8 limbs) |
| Same, others told to stop within 10 ms | 44 N (95 N with 8 limbs) |
| One limb loses power and goes limp, others carry on | 42 N |

- **Give each limb its own bus.** A cut or shorted cable then costs one limb.
- **One sick drive can spoil its bus.** A drive that corrupts every frame is forced off after about 3 ms, but moteus firmware rejoins at once. By our estimate the bus would be jammed about two thirds of the time. The host must treat that as a lost limb.
- **A stuck transmitter lets go by itself** after 1.2–3.8 ms on the r4.11's bus chip. An unpowered one does not load the bus. Both are from its datasheet.
- **Choose the time-out and what follows it.** moteus waits 100 ms by default, then only damps, so a loaded limb sinks. Set `servo.timeout_mode` to 10 (slow down, then hold) and the wait to 50 ms, as in [PACKAGE](topics/PACKAGE.md). At 20 ms, healthy arms stopped when the computer paused. Then stop the other limbs, and restart gently.
- **A standing robot survived** a 60 N push during a 100 ms host silence: 43 mm and 5.7° with stiffness in the drives, 68 mm and 10.9° with it in the host.

## Recommendation

1. Geared arms and grasping: 250 Hz, one USB adapter per limb. $156 for 24 axes, $312 for 48.
2. Legs that only stand or step slowly: start with the same, 250 Hz on USB.
3. Jumping, hard landings or stiff low-friction joints: 500 Hz on PCIe, six drives per port. $459 for 24, $917 for 48.
4. Stiffness calculated in the host, or stiffer rigid mechanisms: EtherCAT drives.

A cheap improvement would be a moteus firmware change that stores a command and applies it on a shared signal. Stock firmware cannot: our attempt produced no torque. We have not built it.

## What this does not show

- Planetary friction is one published test of one gearbox: 0.37 N·m plus 8.8% of the *calculated* motor-side torque, which is 1.24 N·m when the gear delivers 8.64 N·m. Before the rerun this model took 8.8% of the delivered torque, about 9% too little friction. The largest change in this report's own tables was 8%, and no advice changed.
- Each fault row is one run. One case not in the table, joint stiffness calculated in the host through a 100 ms silence, moved from 63 to 159 N for that 9% change in friction. Read fault forces as sizes, not exact values.
- The grasp and fault runs have no gravity, so they cannot show a dropped object or a falling limb. Only the four-leg runs have weight.
- The robots are flat, two-dimensional models. The legs copy published Mini Cheetah values; other joint values are the project's or published measurements. There is no bending of links, no cable stretch and no sensor noise beyond encoder steps.
- The host knows trunk position perfectly. Real estimation adds delay and error.
- The USB model was fitted to the maker's published rates for 1 and 10 drives. It then came within 8% for the eight sizes between, up to 7% too fast. PCIe delay is from a Kvaser card, not PEAK, and has no such check. The pi3hat figures come from reading its driver.
- Computer delays beyond a few tens of µs, and several USB adapters sharing one hub, are not modelled.
- Drive delays are five stored points per board, from an emulator at default settings. r4.11 was not run; we used c1.
- EtherCAT timing is a sum, not a simulation. EtherCAT drives following the usual standard (CiA 402) take position, speed or torque, and we found no standard stiffness command. Check that before buying.
- moteus and USB adapter prices came from a search index. Cables, connectors, computer, tax and shipping are left out. €1 = $1.17 is assumed.
- This covers coordination only. It says nothing about cutting motor power safely.

## Sources and reproduction

| Fact | Source |
|---|---|
| USB adapter rates | [mjbots, 25 Sep 2025](https://blog.mjbots.com/2025/09/25/improved-performance-for-mjcanfd-usb-1x/), read 2026-12-21 |
| PCIe 45 µs each way, USB 100 µs more | [Kvaser test](https://kvaser.com/developer-blog/comparing-can-interface-transfer-delays/), read 2026-12-21 |
| EtherCAT clocks under 100 ns | [Beckhoff](https://infosys.beckhoff.com/content/1033/ethercatsystem/2469118347.html), read 2026-12-21 |
| Frame layout | Bosch CAN FD Specification 1.0, 17 April 2012 |
| Bus chip timeout | [TI TCAN334, SLLSEQ7F](https://www.ti.com/lit/ds/symlink/tcan334.pdf); part named in moteus `controller.sch` |
| Fixed 5 Mbit/s; rejoining the bus | moteus `fw/moteus.cc:230`; `fw/fdcan_micro_server.h:90` |
| Revision E targets | `REQUIREMENTS.md:339` at `b4a9646` |
| Revision C gateway timing and cost | `docs/rev-c/FLEET.md` at `b4a9646`, `docs/rev-c/ECONOMICS.md` at `e77d0b5` |

From the repository root, with PART from each script's list:

```
independent/commercial/bin/light python3 -B -m independent.commercial.studies.fleet.need PART --record
independent/commercial/bin/light python3 -B -m independent.commercial.studies.fleet.arch PART --record
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_fleet_need independent.commercial.tests.test_fleet_bus
```

Results: [need.json](../../independent/commercial/studies/fleet/results/need.json), [arch.json](../../independent/commercial/studies/fleet/results/arch.json), [probe.jsonl](../../independent/commercial/studies/fleet/results/probe.jsonl). Tests compare weight, landing speed, skew force, control limits, frame times and retries with hand calculations. One failure we kept as a test: our balance controller once divided by nearly zero and asked a leg for 10 kN, which had looked like a fall caused by slow communication.
