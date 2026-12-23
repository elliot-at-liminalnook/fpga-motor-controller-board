# One coherent open robot

**One set of parts passes our sizing checks for the example arm and leg: 9 cells, moteus x1 on heavy joints and on an arm's shoulder that holds about 1 kg out in front, moteus n1 on the other arm joints, 15:1 gears on the leg, a stronger clamp than we first chose, and diodes. It does not pass every fault check, and the fingers are not decided.** The arm has room to spare. The heavy joint, at the 15:1 you can buy, has about 9% to spare on expected values and about 1% on a bad day. Treat that 1% as zero until the motor is measured. Most tables below still use 14:1. On paper, a one-stage 14:1 gear had 15% and 2%, but we found none to buy. With the friction of a real two-stage gear, 14:1 fails the bad day by 3% ([leg ratio](LEGRATIO.md)).

**Corrected 2026-12-22 07:38 UTC after review.** Our 1.5 Ω clamp was sized for an older motor that returns far less energy. It is now 1.0 Ω. "Only 9 cells" and "only 14:1" were too strong. **Later the same day** other studies changed the leg gear, the shoulder brake, the brake wiring, the ankle setting, two drive limits and the clamp for a leg. Those changes are marked below. We did not run the whole set again with them. **Corrected 2026-12-23** after a reader's review: the headline margins, the n1 firmware warning, the diodes' heat, the brake time and the stop order.

**Known gaps:**

- If the position sensor freezes while the joint is at rest, it usually goes unnoticed. In [our rerun with every check](GUARDPACK.md) 2 of 6 such freezes were noticed, after the hand had drifted up to 49 mm. In the runs below, one about three-quarters of the way up a lift went unnoticed too.
- The clamp is strong enough up to job speed. If legs and arms brake at their limit at 1.5 times that, the voltage reaches 46 V, where the drives in our runs switched off and dropped the limb. The new 47.8 V limit moves that only a little.
- Two faults drew 162 and 264 A in simulation. The x1's limit is 120 A.
- We found no 14:1 gear to buy. The newer [leg ratio](LEGRATIO.md) study looks at gears on sale and says: **start at 15:1. Change to 12:1 only if two measurements allow it.** The leg must need no more torque than our example leg, and the motor must keep its torque at high current. Real gears near 14:1 need two stages, and their extra friction uses up the bad-day margin below.
- **The branch switch is unproven.** Its driver chip may be damaged by the switch's own opening ([newest check](LATEST.md)). The fuse and the reset lead do not depend on it.

All of this is calculation and simulation. Nothing was bought or powered. The joint needs come from a synthetic example robot at pin `b4a9646`, not from a robot the owner has specified. Currents are the peak of one motor phase.

## The package

| Part | Choice | Why |
|---|---|---|
| Battery | 9 lithium cells in series: 37.8 V full, 24.8 V empty and sagging | The only count that passes the bad day at every reading of friction at rest. 8 cells also passes the bad day if the motor carries only the load at rest |
| Heavy joint | moteus x1 with 12 V fan, ODrive M8325s motor. **15:1 to start**, sized here at 14:1 | 14:1 to 15:1 pass the bad day on every reading of friction with one-stage friction. With real two-stage gears 15:1 has about 1% left, so treat it as zero ([leg ratio](LEGRATIO.md)) |
| Arm shoulder, if the arm holds about 1 kg out in front | **moteus x1 and M8325s, as on the heavy joint.** *Added on 2026-12-22* | Our example arm needs up to 21 N·m there and a be8108 gives 17 ([FALSESTOP](FALSESTOP.md)). Holding 1 kg still also passes the 13.8 A an n1 can hold ([ROBOTPACK](ROBOTPACK.md)). About $78 more per shoulder, by the prices below |
| Other arm joints | moteus n1 with 5 V fan, mjbots be8108 motor, 14:1. **Update the n1 to firmware 1.1 or newer with `moteus_tool` before it runs at this voltage** | Older firmware switched its transistors too hard. The maker saw damage mostly at 36 V and up with poorly soldered motor wires, and this robot runs at 37.8 V ([evidence](../EVIDENCE-DRIVES.md)). Survives a dead clamp. One arm is $4 cheaper but has half the heat margin |
| Finger | Open. A moteus c1 fits the example motor from 13:1 | It ties with a Revision E that has 3 mA of slow current noise if its own is below about 6 to 8 mA per phase. Both are unmeasured ([showdown](SHOWDOWN.md)) |
| Clamp | On each branch's stop card: **1.0 Ω**, on at 40.8 V, off at 39.8 V, own comparator. Rate it for 1.8 kW and about 50 J in one hard stop, 72 J at 1.5 times job speed | Holds 42.3 V with every drive braking at its limit, **for two heavy and two arm joints on a branch, at job speed**. 1.5 Ω let it reach 44.4 V. Other branches need less, see [below](#which-clamp-for-which-branch) |
| Backup | 8 SMCJ40A diodes at each x1 and n1 | Holds 52.9 V when warm, 1 V under the x1 and n1 limit. **Heat not proven for this motor:** in our rerun the diodes stay under their 150 °C from a 60 °C start, but not from 85 °C ([Regen](REGEN.md)) |
| Brake | 37.8 N·m heavy, 7.0 N·m arm, **about 14 N·m at the shoulder**. **Expect it to grip 24 to 32 ms after the order** ([stop board](STOPBOARD.md)). One shared wire closes them all, **but only on a robot that does not step**: while stepping, that felled 45 of 76 robots, so there brake only the bad joint and keep balancing ([ROBOTSTOP](ROBOTSTOP.md)) | Estimates, from [Protection](../PROTECTION.md). In the [whole-robot study](ROBOTPACK.md) 7 N·m let an arm with 1 kg sink 37°, and brakes that close one limb at a time let the robot fall. One 4 N·m motor brake gives 50.4 N·m through 14:1, by hand ([Architecture](../ARCHITECTURE.md)). See [what the brake cannot do](#what-the-brake-cannot-do) |
| Stop order | 1. Order the brake. 2. Reset the drive: **at once** if the board's own sensors saw a wrong movement, but **only after the brake grips** if the drive went silent or says it has already stopped. 3. Cut the supply 3 ms after the reset, never before | After a reset only the brake holds the load. From [Protection](../PROTECTION.md#the-stop-sequence) and [Reset and stop](RESETSTOP.md). Our [stop board](STOPBOARD.md) design does not wait for the brake yet |

A **clamp** is a resistor switched across the supply to burn energy that braking motors send back. The **diodes** are SMCJ surge parts that start conducting at a fixed voltage.

### What the brake cannot do

- **The stops below are too short.** They assumed a brake that grips after 20 ms. With 24 to 32 ms, a program that freezes while lowering lets the hand run 71 to 106 mm past its path, not 53 ([GUARDPACK](GUARDPACK.md)).
- **Do not rely on it for a hard landing.** It caught 9 of 9 at 1.28 m/s but 1 of 9 at 1.4 m/s ([landing test](REVENEW.md)).
- **It sits on the motor side.** If the gear slips or the coupling breaks, it holds nothing ([virtual joint](VIRTUALJOINT.md)).

### Which clamp for which branch

**The right resistor depends on which joints share a branch and how fast they can go.** The table is from our [newest check](LATEST.md), our simulation, with every joint braking at its limit.

| Joints on one branch | At job speed | At 1.5 times job speed |
|---|---|---|
| Two heavy and two arm joints, as here | 1.0 Ω | 0.7 Ω, to survive one dead clamp |
| A whole leg: four heavy and two arm-size joints | 0.5 Ω, or two branches | 0.5 Ω reaches 45.9 V. Use two branches |

- **By hand,** the resistor must be below 40.8² divided by the watts sent back: 1.23 Ω for the first row and 0.63 Ω for the second.
- **The 1.0 Ω rests on a bound,** each heavy joint returning 647 W at once. In our whole-robot runs with working clamps the supply stayed near 41 V with anything from 1 to 10 Ω ([ROBOTPACK](ROBOTPACK.md)). The bound is what a hard fault could ask for.
- **Rate each resistor for its neighbours' energy too.** The clamp with the lowest threshold works first.

Drive, fan and motor cost about $356 per heavy joint and $278 per arm joint, before gears. The be8108 price is an estimate.

## What passes

We tried 6 to 12 cells (25.2 to 50.4 V) and 8:1 to 16:1 in half steps. Each combination had to pass speed on an empty battery, drive heat, winding heat, motor torque, drive current and power limits, and the supply voltage when the battery drops out **with the clamp working**. The last column of each pair also survives a dead clamp on the diodes alone.

A **margin** of 10% means the demand on that part could grow 10% before the part stops it. The **bad day** has a motor 10% weaker, 30% more winding resistance, twice the gear friction and a hotter drive.

| Joint | Passes, expected | also with a dead clamp | Passes, bad day | also with a dead clamp |
|---|---:|---:|---:|---:|
| Heavy | 145 of 6,545 | 123 | 5 of 6,545 | 5 |
| Arm | 5,971 of 12,852 | 3,709 | 4,963 of 12,852 | 3,094 |
| Finger, example motor, c1 only | 70 of 119 | 42 | 35 of 119 | 21 |

**Every one is listed with its margins and limiting part in [passes.csv](../../../independent/commercial/studies/package/passes.csv).** Many rows are close relatives, so the counts show width, not probability.

**Heavy joint.** Only the x1 passes. This is the best margin at each ratio with the M8325s, on expected values:

| Cells | 10:1 | 11:1 | 12:1 | 13:1 | 14:1 | 15:1 | 16:1 | Bad day |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 6 | – | – | – | – | – | – | – | none |
| 7 | 2% | 10% | 4% | – | – | – | – | none |
| 8 | 2% | 12% | 18% | 12% | 6% | 0% | – | none; best is 13.5:1, short by 2% |
| **9** | 2% | 12% | 23% | 22% | **19%** | 13% | 7% | **14:1 to 15:1**, best 4% at 14.5:1 |
| 10 | 2% | 12% | 15% | 14% | 12% | 10% | 7% | none; short by 5% |
| 11, 12 | – | – | – | – | – | – | – | none |

- Low ratios fail on winding heat. High ratios fail on speed. From 10 cells the drive's own power limit falls quickly.
- The 19% is at the delivered 15 kHz switching rate, where the bad day keeps 0.5%. We chose 20 kHz: 15% expected, 2% bad day. **Use 20 kHz only with gears near 14:1.** At 8:1 the hold needs 30 A, and [Thermal](THERMAL.md) finds that a pessimistic x1 cannot carry that at 20 kHz.
- **Higher ratios make landings harder, and this check leaves that out.** In our landing study the hardest hit is 698 N at 14:1, against 627 N at 12:1, 549 N at 10:1 and 466 N at 8:1 ([landing test](REVENEW.md)). That is one more reason to earn 12:1 or 13:1 with better cooling or less torque at rest.
- The MAD8318 motor also passes from 12:1 on 7 to 10 cells, but not on a bad day as counted here.
- An x1 on a metal plate, without a fan, passes from 12:1 on expected values. Its best margin is 14%, and it does not pass a bad day.
- r4.11, r5 and n1 never pass here. At 9 cells the n1 with a fan falls 5% short on drive heat even on expected values. The r4.11 falls at least 33% short there, on speed or power. The r5 cannot take the voltage: its limit is 34 V.

**The bad day depends on what friction does when the joint stands still.** Our tables make the motor pay for the full, doubled friction for ever, on top of the load. That is the harshest reading. At rest, friction can just as well help hold the load. Which one happens depends on how the joint arrived and on the controller.

| Motor current at rest | Bad-day passes | Cells | Ratios | Best margin | Chosen joint |
|---|---:|---|---|---:|---:|
| Pays for all friction (tables above) | 5 | 9 | 14 to 15 | 4% | 2% |
| Half | 17 | 8, 9 | 12.5 to 16 | 9% | 7% |
| Load only | 33 | 8, 9 | 11.5 to 16 | 13% at 9 cells, 12.5:1; 8% at 8 cells, 12:1 | 7% |
| Friction helps fully | 83 | 7 to 9 | 9.5 to 16 | 21%, with the MAD8318 | 7% |

So 8 cells and 12:1 to 13:1 are not ruled out. A controller that eases its torque after stopping, until the joint just holds, could earn that room. Nobody has tried it. **Put it on the first bench list.**

**Arm joint.** At 9 cells n1, x1 and r4.11 all pass on both days with the 1.0 Ω clamp. The r4.11 saves about $74 per arm because it needs no fan. It has 1.7 V of room above a working clamp. With the old 1.5 Ω clamp it had none: braking legs push the supply to 44.4 V and its limit is 44 V. It also dies if the clamp fails, because the diodes let 52.9 V through. The c1 never passes a bad day. The r5 never passes: braking legs on the same branch exceed its 34 V.

**A second open drive.** VESC's open boards are not in the table. We found no heat data for them, so we cannot say they pass.

## Smallest changes for the heavy joint

| Change | Expected | Bad day |
|---|---:|---:|
| As chosen | 15% | 2% |
| Motor carries only the load at rest | 15% | 7% |
| Same, with 12.5:1 | 25% | 13% |
| 14.5:1 | 12% | 4% |
| Winding cooled 20% better | 15% | 7% |
| **Winding cooled 30% better, and 13:1** | 22% | 12% |
| Winding cooled 20% worse | 15% | fails by 7% |
| 8 cells | 2% | fails by 5% |
| Motor loses torque like the small U8 | 5% | fails, at any ratio up to 16:1 |

Better motor cooling, or easing the torque at rest, helps most. A bigger drive does not help.

**Field weakening is a trade, not a gift.** This is a moteus option, off as delivered, that spends extra current to turn the motor faster on the same battery ([configuration.md](https://github.com/mjbots/moteus/blob/main/docs/reference/configuration.md), `servo.fw.enable`; `bldc_servo_control.h:1036-1085`). The maker's code in our bench, 14:1, expected motor, empty battery, torque current as a share of what we asked:

| | 8 cells, job speed | 8 cells, 10% faster | 9 cells, job speed | 9 cells, 20% faster |
|---|---:|---:|---:|---:|
| Off, as delivered | 99% | 56% | 99% | 91% |
| On, other settings as delivered | 85% | 83% | 85% | 81% |

It costs torque at job speed because the drive then keeps 15% of the voltage in reserve. It helps where a joint must sometimes go faster than its battery allows. We did not try a smaller reserve, so it stays an open option. *Added on 2026-12-22:* leave it off if you use our [current check](CURRENTCHECK.md). In the emulator that check stopped 10 of 12 healthy runs with field weakening.

## One moteus settings list

Use these values together. The heavy and arm columns ran together in the bench, except the driver chip's trip and the winding sensor, which it does not model. The finger column was not run. Turns are motor turns, so leave `motor_position.rotor_to_output_ratio` at 1.

**The numbers are for 14:1.** For a 15:1 joint multiply the limits in turns, turns/s and turns/s² by 15/14, and multiply `kp` and `kd` by (14/15)² = 0.87.

| Setting | Heavy, x1 | Arm, n1 | Finger, c1 | Reason | Source |
|---|---:|---:|---:|---|---|
| `servo.pwm_rate_hz` | 20000 | 20000 | 30000 | x1: up from 15 kHz. Lifts its power limit by a third, so the bad day keeps 34% instead of 0.5%, for a little more drive heat | structs.h:505-511; limit scales with rate: bldc_servo.cc:1031-1046 |
| `servo.pid_dq_hz` | 600 | 600 | 1000 | Current loop speed. The maker's tool allows control rate / 30 | moteus_tool.py:2459-2478 |
| `servo.max_current_A` | 60 | 20 | 5 | Just above the bad-day burst | structs.h:673 |
| `servo.max_velocity` | 40.1 | 16.7 | 6.2 | 1.5 x joint top speed, motor turns/s | structs.h:691 |
| `servo.max_voltage` | **47.8**, ran at 46 | **47.8**, ran at 46 | **its own supply + 10 V**, listed as 46 | Full battery + 10 V. The drive starts burning energy in the motor at 44.8 V, after the clamp (42 V). See [below](#why-478-v) | structs.h:518-526, 658; configuration.md:172 |
| `servo.max_regen_power_W` | NaN | NaN | NaN | As delivered. A limit takes braking torque away just when it is needed | structs.h:669 |
| `servo.default_timeout_s` | 0.05 | 0.05 | 0.05 | Command lost for 50 ms: act. 20 ms stopped healthy arms when the computer paused (CAPSTONE) | structs.h:644 |
| `servo.timeout_mode` | 10 | 10 | 10 | Then slow down and hold position. 0 drops a loaded limb, 15 lets it sink | structs.h:654; configuration.md:361-375 |
| `servo.default_accel_limit` | 223 | 223 | 207 | How hard the drive slows down by itself after lost commands: 100 rad/s2 at the joint. The delivered 50 gives only 22 and lets a leg run on 50 degrees. Commands that carry their own path must switch it off | structs.h:624; configuration.md:361-375 |
| `servo.timeout_max_torque_Nm` | 5 | 5 | 5 | As delivered. Applies to mode 12 only; not used | structs.h:645 |
| `servo.cooldown_cycles` | 64 | 64 | 64 | After a fault of its own the drive lets go at once. As delivered it keeps driving for 192 control periods, 9.6 ms at 20 kHz | structs.h:694-695; bldc_servo_control.h:1565-1574 |
| `servo.fet_junction_hot_start` | 1 | 1 | 1 | As delivered. After power-up or a reset the drive assumes hot transistors and gives less current for a while | structs.h:561-564; configuration.md:240-248 |
| `drv8323_conf.vds_lvl_mv` | **Measure first.** As delivered: 700 | **Measure first.** As delivered: 700 | **Measure first.** As delivered: 940 | We first said 200, 200 and 260. *Withdrawn on 2026-12-22.* At 200, x1 trips between 81 and 208 A and n1 between 48 and 116 A. In harsh but healthy work 173 of 200 simulated x1 machines passed 81 A, and all 200 n1 machines passed 48 A. c1 at 260 (6-21 A) was not counted. `settings.csv` held the old values until this correction | [Current check](CURRENTCHECK.md), [Reset and stop](RESETSTOP.md) |
| `servo.pid_position.kp` | 12.823. **Ankle pitch 19.2** | 3.206 | open | 400 N.m/rad at the joint. Used for the hold after lost commands. Ankle pitch needs 600, or the robot falls after repeated lifts ([ROBOTPACK](ROBOTPACK.md)). Its `kd` is then 0.586 | structs.h:599, 711-715 |
| `servo.pid_position.kd` | 0.4787 | 0.1158 | open | Damping ratio 0.7 | structs.h:711-715 |
| `servo.pid_position.ki` | 0 | 0 | open | No slow build-up of torque against a stop | structs.h:711-715 |
| `servo.fault_position_error` | 0.5. **Wider for walking** | 0.2 | open | Motor turns. Twice the smallest value that never stopped a healthy joint, standing or moving one joint. For walking see [below](#walking-needs-a-wider-position-limit) | structs.h:574 |
| `servo.fault_velocity_error` | 14 | 6 | open | Motor turns/s. Same | structs.h:575 |
| `servo.enable_motor_temperature` | 1 | 1 | open | Winding sensor. The motor, not the drive, limits a long hold | structs.h:569-572 |
| `servo.motor_fault_temperature` | 110 | 110 | open | Our winding limit; starts cutting 20 C earlier | structs.h:572 |

`structs.h` is `vendor/moteus/fw/bldc_servo_structs.h` and `configuration.md` is in `vendor/moteus/docs/reference/`. Both are the pinned copies. Values without a maker's source are our choices.

**The voltages must stay in order:** battery, clamp, motor heating, then the guard's own check in the drive. [One shared list](ENGINE.md#one-voltage-list-for-this-page-and-the-guard-study) gives the steps. Do not lower `servo.max_voltage` to 40 V if you rely on that check.

### Why 47.8 V

**`servo.max_voltage` is 47.8 V on x1 and n1, full battery + 10 V.** *Corrected on 2026-12-22.* This page said 46 V and the [stop board](STOPBOARD.md) said 47.8.

- **At 46 V the drive can hide a cut supply wire.** The guard's check in the drive sits at 45.8 V. With 46 V the drive starts burning energy at 43 V and does so almost fully by 45.8 V. A falling load may then never lift the supply that far. With a low setting, [GUARD](GUARD.md) noticed the cut wire after 161 ms instead of 22.
- **It still leaves 6.2 V** to the 54 V limit of x1 and n1, and the maker asks for at least 5 V above the supply.
- **It does not save a robot whose clamps are all dead.** With either value every drive then switches off ([ROBOTPACK](ROBOTPACK.md)).
- **All bench runs below used 46 V.** With working clamps the supply stayed under 42 V, where neither value acts. The rows with a dead clamp were not run again.
- **A finger drive on its own 24 V converter needs 34 V,** its own supply + 10 V. That was never run.

### Walking needs a wider position limit

**Do not walk with 0.5 turn.** At the joint that is 0.22 rad. In our [walking study](STEPPING.md) 5 of 12 robots finished with it, and 12 of 12 with 0.6 rad, which is about 1.3 motor turns at 14:1. A soft loaded leg simply sags further than 0.22 rad. **With all our checks acting, the wider limit missed nothing more** on six simulated heavy joints that swing freely: freezes and slips of 90° and 180° were stopped at the same moments ([GUARDPACK](GUARDPACK.md#the-wider-limit-for-walking)). A drive without our checks missed every freeze while moving. A leg with its foot on the ground was not tested.

### Limits for the checks inside the drive

These checks are our own code from [GUARD](GUARD.md). No bought drive has them. GUARD's limits stop healthy arms with the motors chosen here. [FALSESTOP](FALSESTOP.md) gives limits that fit:

| Check | Use | It needs |
|---|---|---|
| Winding voltage does not fit the speed | 1.5 V plus a tenth of the speed | Your own set-up test of resistance, magnet strength and inductance. The motor's angle known to about 0.25° at the shaft |
| Three currents do not add up to zero | 6 A, not a share of peak current | Current sensors set to zero again once warm |

With this winding limit no healthy arm of 8,000 simulated ones was stopped. The wider limit also misses more: a winding that slowly overheats was noticed in only 5 of 15 runs. GUARD's fault tests have now been [run again with these limits](GUARDPACK.md): no healthy joint was stopped, but many slips and weak magnets are missed in slow or still joints.

**Three settings were wrong or missing before.**

- **`default_accel_limit` decides how far a limb runs on when the computer goes silent.** The delivered 50 turns/s² is only 22 rad/s² at a 14:1 joint. A lowering leg ran 42° past its range. With 223 it ran 4° past.
- **The speed-error limit must come from the drive's own speed estimate.** We first chose 6 turns/s from the true motor speed. That stopped a healthy leg, because the estimate jumps when the gear play closes. The smallest clean value was 7. We use 14.
- **Keep `fet_junction_hot_start` at 1.** [Protection](../PROTECTION.md) runs with 0. The maker calls 0 safe only if a drive is never restarted while hot, and our stop resets drives. The cost is small in the bench: up to 24% less current for under a second. The other bench runs used 0, to stand for a drive that has been on for a while.

After a silent spell longer than 50 ms the drive holds still and ignores new motion commands. The computer must notice, stop the drive and start again.

## All settings together in the bench

The moteus firmware ran on simulated x1 and n1 boards, with our simulated motor, gears, load, brake and supervisor. The **supervisor** is a small separate computer that watches the joint and can stop it. **Past its range** means beyond where a healthy joint goes in the same motion.

| Test | Heavy joint | Arm joint |
|---|---|---|
| Normal lift and lower, 24 fresh varied units | No false stops | No false stops |
| Peak torque held for 200 ms | 34.6 N·m, no cut | 9.6 N·m, no cut |
| Peak at top speed, empty battery, bad-day motor | Got 56.2 A of 56.9 A asked | Got 16.5 A of 16.5 A |
| Battery opens while lowering, one joint, clamp working | 40.8 V, keeps control | 40.8 V, keeps control |
| Battery opens while braking at the 60 A limit, with this drive's share of a full branch | 40.9 V. With the old 1.5 Ω: 44.6 V | not run |
| Same, clamp dead, with supervisor and brake | 44.8 V, stops 8° past its range | 43.7 V, stops 5° past |
| Computer silent for good | Stops 4° past | Stops 1° past |
| Computer pauses 45 ms | Carries on | Carries on |
| Encoder slips half an electrical turn, lowering, **no checks inside the drive** | Stops 20° past | Stops 6° past |
| Encoder freezes, lowering | Stops 9° past | Stops 11° past |
| Encoder reports itself dead, lowering | Stops 19° past | Stops 16° past |
| Encoder freezes 75% of the way up a lift | **Not noticed.** Drifts 4° further up, 101 A | **Not noticed.** Drifts 3° |
| Encoder freezes at 25, 50 or 85% of a lift | Noticed | Noticed |
| Encoder freezes while standing still | **Not noticed** | **Not noticed** |

**No run in this table had our checks inside the drive.** With them, at 15:1, the same slip left the heavy joint's hand at most 18 mm off its path, and not off it at all while lowering ([GUARDPACK](GUARDPACK.md)). The arm column is a joint with n1 and be8108. Our fault and false-stop studies on a whole arm used x1 and M8325s at the shoulder.

Four warnings come with this table.

- **The clamp must work for the leg to stay up.** Without it and without a brake, the x1 reaches 46 V, switches itself off and the leg falls. The old 1.5 Ω clamp came within 0.3 V of that if the arms braked at their speed limit too. The diodes save the drive, not the limb.
- **Faults draw more than the x1 is rated for.** The M8325s has very low inductance. A slipped or frozen encoder reached up to 162 A and a frozen processor 264 A, against 120 A. The driver chip's own trip, 81 to 208 A, should act but was not simulated.
- **The driver chip's trip is close to normal current.** The bad-day peak is 65 A with ripple, and the lowest trip at 200 mV is 81 A. Harsh healthy work passed that on 173 of 200 simulated machines ([current check](CURRENTCHECK.md)). Measure your board's trip before you lower it.
- **A weaker brake costs travel.** With the 28.8 N·m brake that [Architecture](../ARCHITECTURE.md) prices, the slipped-encoder stop grows from 20° to 37°.

## The contradictions, settled

| Question | Answer |
|---|---|
| Voltage | **9 cells**, as the choice with the most room. 8 passes on expected values, and on the bad day if the motor carries only the load at rest. PROTECTION's 42 V fails the bad day |
| Arm drive and clamp | **n1.** r4.11 works only if the clamp never fails. At 9 cells no diode choice protects it. At 8 cells an SMCJ33A would hold 43.9 V warm, 0.1 V under its limit, which is no margin |
| Gear ratio | **Start at 15:1**, because no 14:1 gear was found. 15:1 passes every reading, but only by about 1% with a two-stage gear. 14:1 passes every reading only with one-stage friction. 12:1 to 13:1 is better on expected values. 10:1 is the lowest that passes, with 2%. THERMAL's 8.5:1 is right for the drive and wrong for the motor |
| Torque lost at high current | **Still open.** With 5% loss the package passes. With the 21 to 25% seen on small motors it passes expected values by 5% and fails the bad day. Only measuring an M8325s settles it |
| Settings | **The list above.** Mode 10 with a 50 ms wait. Mode 0 drops the limb. Mode 15 drew up to 101 A in the leg |

Mode 0, "stopped", is still right for a clamped motor on a test bench.

## What the package can stretch to

One need raised at a time, the rest left at the example's value:

| Need | Example | Heavy reaches: expected / bad day | Stopped by |
|---|---:|---:|---|
| Hold for ever, N·m | 17.28 | 24.8 / 17.6 | Winding heat |
| Peak for 200 ms, N·m | 34.56 | 67.4 / 56.0 | Drive power |
| Speed at the peak, rad/s | 12 | 14.1 / 13.0 | Battery voltage |
| Acceleration, rad/s² | 100 | 181 / 144 | Drive power |

| Need | Example | Arm reaches: expected / bad day | Stopped by |
|---|---:|---:|---|
| Hold for ever, N·m | 3.2 | 6.2 / 4.1 | Winding heat |
| Peak for 200 ms, N·m | 9.6 | 33.1 / 26.9 | Motor torque |
| Speed at the peak, rad/s | 5 | 18.1 / 16.3 | Battery voltage |

So the package can take harder pushes, but not longer standing loads or much more speed in the legs. The gears must also survive these torques, which we did not check.

**The finger supply needs one more part.** The c1's limit is 51 V, and the warm diodes let 52.9 V through. More diodes do not help. Feed the hands from their own 24 V converter, or accept the clamp as their only guard.

## How open and how testable

The moteus firmware is open (Apache-2.0) and is the code that ran here. x1 and n1 have builds in our bench. The r4.11 and r5 do not, so their rows rest on tables alone. The clamp and stop card are our own design and do not exist yet.

## Run it again

From `independent/commercial`, each line through `bin/light`:

```
python3 -B -m studies.package.heat BOARD      # c1 r4 r5 n1 x1 x1real
python3 -B -m studies.package.supply
python3 -B -m studies.package.sweep
python3 -B -m studies.package.spec
python3 -B -m studies.package.runs PART JOINT # parts are listed in the file
python3 -B -m studies.package.stretch
```

Results: [sweep](../../../independent/commercial/studies/package/sweep.json), [supply](../../../independent/commercial/studies/package/supply.json), [drive heat](../../../independent/commercial/studies/package/heat.json), [settings](../../../independent/commercial/studies/package/settings.csv), [bench runs](../../../independent/commercial/studies/package/runs.json), [stretch](../../../independent/commercial/studies/package/stretch.json).

## What this does not show

- **No measurement.** The M8325s heat path is a rule of thumb from its weight. If its cooling is 20% worse, the bad day fails.
- **The newer choices were not run together here.** 15:1, the 14 N·m shoulder brake, the shared brake wire, the stiffer ankle, 47.8 V and the wider walking limit come from other studies.
- **No real gear.** The 14:1 gear is a guessed 0.45 kg, $200 part with friction measured on another actuator. We did not find one to buy.
- **n1, r4 and r5 heat uses one sensor reading for the whole board.** The bad day simply cuts their current by 10%.
- **The bad day is our choice**, not a statistical limit. Air is 40 °C.
- **No false stop in 48 healthy runs on 24 fresh units per joint** still allows a true rate of up to 12% of units (95% confidence).
- **The bench drives start cold.** Whether a hot drive cuts back is judged in the sweep, not in the bench.
- **The bench ran one joint at a time.** The shared-supply result comes from a simpler model of 24 joints. It leaves out gear friction and the energy a drive burns in its motor from 43 V. Both would lower the voltage.
- **Friction at rest is an assumption at every row of that table.** The drive's heat limit was taken from the nearest burst size we had run.
- **The driver chip's trip and the winding sensor were not simulated here.** A [later study](CURRENTCHECK.md) counted how often healthy current passes the lower trip level: often. Hot-motor cut-backs are untested.
- **The brake, supervisor and stop card are assumptions.** No person should rely on them.
