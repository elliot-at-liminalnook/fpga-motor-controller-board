# Lesson 13. Watchdogs, resets and independent stops

**A watchdog can switch a frozen drive off. It cannot hold the arm: only the brake can. So whatever switches the drive off must also tell the brake, at once.**

Afterwards you can:

- say which faults a watchdog sees and which it cannot;
- work out how far the arm drops before the brake holds;
- list what must happen after a reset before the joint may move.

Joint numbers are simulation or hand estimates; nothing was built or measured. Our firmware additions are [not cleared for a loaded joint](../../topics/PATCHREVIEW.md).

## Words you need

- **Drive:** the board that feeds the motor. Its six power transistors are fast switches between supply and motor.
- **Limp:** all six are off. The motor no longer pushes, so a loaded arm falls.
- **Brake:** a spring closes it, current keeps it open. "Order the brake" means cutting that current. It sits on the motor side of the 15:1 gear.
- **Main clock:** the fast beat that steps the processor's program.
- **Bus:** the data cable between the robot's computer and the drives.
- **Emulation:** the maker's real program running in a software copy of the chip.

## Three different tools

- **Watchdog:** a timer that resets the processor unless the program keeps restarting it.
- **Reset:** a restart of the processor. On this drive the pins let go, so the motor goes limp.
- **Independent stop:** something outside the drive that can end the motion even if the drive is wrong.

The drive's processor (STM32G474) contains two watchdogs. The *window watchdog* runs from the main clock [S1]. The *independent watchdog* has its own 32 kHz clock, so it still works when the main clock dies [S1, S2].

**moteus as sold starts neither:** its firmware source never names them [S3]. Our patch (a change to that source) adds both. It also adds a plain timer that switches the transistors off after 0.2 ms, just before the window watchdog resets the chip at 0.24 to 0.29 ms.

**Check one number.** The patch lets the independent watchdog count 8 steps of 4 clock ticks: 8 × 4 / 32,000 Hz = 1.0 ms. The clock may run anywhere from 29.5 to 34 kHz, and the count can be up to one step short [S1].

- Shortest: 7 × 4 / 34,000 Hz = 0.82 ms.
- Longest: 8 × 4 / 29,500 Hz = 1.08 ms.

**A command time limit is not a watchdog.** In position control, moteus as delivered stops following an order 0.1 s after the last one, and then tries to hold zero speed [S3]. This proves only that somebody is sending, not that the orders make sense. Some other modes, such as current control, [ignore silence](../patches/SECOND.md).

## Who catches what

The **health wire** is a pin our patch toggles at every healthy control step. A **control step** is one run of the code that sets the motor voltages, 15,000 to 30,000 times a second. The **stop board** is our paper design for the outside stop. It watches the health wire, the bus and the joint angle.

| Fault | Our patch, inside the drive | Outside stop board |
|---|---|---|
| Motor control frozen | Yes, 0.2 ms | Yes: the health wire goes quiet |
| Main clock stopped | Yes, about 1 ms | Yes, same wire |
| Only the part that answers the bus is stuck | Yes, but 35 to 43 ms | Yes: the bus goes silent first |
| Program runs, but is wrong | **Not by a watchdog**: the program keeps restarting it | Mostly, by comparing order and joint angle. Slowly drifting orders pass |
| Shorted transistor | **No**: nothing left to switch | Yes: brake and supply cut |
| Slipping gear, broken coupling | **No** | **Cannot hold it**: the brake is on the wrong side of the break |

## Worked sum: 0.2 ms is not the number that matters

The motor is holding the arm still. Motor control freezes and our patch makes the motor limp. How far does the hand drop?

**Given**

- Load: 17.3 N·m, hand 0.4 m from the joint.
- Inertia (resistance to speeding up): arm 0.18 kg·m². The M8325s rotor with brake, seen through the gear, adds 5.69 × 10⁻⁴ × 15² = 0.128. Total **0.308 kg·m²**. The rotor is an estimate [S4].
- Brake: 4 N·m [S5] × 15 = 60 N·m at the joint.
- Brake delay: 28 ms, the middle of our simulated 24 to 32 ms. The maker's 20 ms is a mean, and it needs up to 1,200 V across the coil while its current dies [S5]. Our circuit limits that voltage to protect its parts, so the brake is slower.

**Left out:** gear friction, which shortens the drop; gear play; and the brake's gradual grip. Our simulation agreed with this kind of sum [within 15%, plus the play](../../topics/FAULTWIRE.md).

**Falling:** 17.3 / 0.308 = 56.2 rad/s².
**Braking:** (60 − 17.3) / 0.308 = 138.6 rad/s². The brake must carry the load before it can slow the arm.

**Two cases, timed from the freeze**

- **A, with the health wire.** The board orders the brake after 0.5 ms without a pulse. That is the [corrected timer value](../stopboards/SECOND.md), 0.44 to 0.55 ms.
- **B, no wire.** The board notices only that the bus is silent, after [11 to 15 ms](../../topics/FAULTWIRE.md). We use 15.

| Step | A | B |
|---|---:|---:|
| Free fall, *t* | 0.5 + 28 = 28.5 ms | 15 + 28 = 43 ms |
| Speed, 56.2 × *t* | 1.60 rad/s | 2.42 rad/s |
| Angle while falling, ½ × 56.2 × *t*² | 0.0228 rad | 0.0520 rad |
| Angle while braking, speed² / (2 × 138.6) | 0.0093 rad | 0.0211 rad |
| **Hand drop, total × 0.4 m** | **13 mm** | **29 mm** |

**Same patch, more than twice the drop.** Both angles grow with time squared: (43 / 28.5)² = 2.3.

**Without the wire, the patch can be worse than nothing.** In simulation, a stock drive frozen at rest held the arm, because its last voltage makes the motor resist turning. If the arm was already being lowered, it [kept sinking](../../topics/WATCHDOG.md). So never fit the patch to a loaded joint without the wire.

## What a reset does, and does not do

- **It is quick.** Pulling the drive's reset pin low switches the transistors off in about 15 µs, calculated, with [no firm upper limit](../../topics/RESETSTOP.md).
- **It drops the load.** The brake must hold it.
- **It forgets which motor turn it is on.** One motor turn is 360° / 15 = 24° at the joint. At the hand: 0.419 rad × 0.4 m = 168 mm. An old position order can then drive the arm whole motor turns away.
- **It does not lock the drive.** Our patch stays off only after a *watchdog* reset. After a reset by the stop board, a computer still sending positions gets torque back. The [review](../patches/SECOND.md) wants a lock after every start.

**Safe order after any reset:** brake shut; send stop; check the settings; set the position again; only then allow motion.

**Order when the drive pushes wrongly:** brake and reset together, then cut the supply **at least 3 ms later**. The motor's windings store energy, and it flows back into the supply when the transistors open. With the supply already cut, only small capacitors catch it: a simulated stuck drive passed 200 V. Its limit is 54 V.

## What makes a stop independent?

Ask what it shares with the drive: processor, clock, supply, sensor, wire, brake.

- **Our board has its own processor and timer chips.** If its processor freezes, the timers still close the brake.
- **It shares the joint angle sensor with the robot computer.** If that sensor slips by about one motor turn while the power is off, [both believe it](../../topics/VIRTUALJOINT.md).
- **There is one brake.** If it does not grip, no path can hold the arm. Test it at every start, with the arm supported.

**Is the board worth it?** Not settled. We simulated 22 faults on seven machines, 154 runs. Without our stop boards, 106 runs that had been fine turned bad. With only a simple relay that closes the brake when the health wire goes quiet, 1 did ([layers table](../../topics/VIRTUALJOINT.md#which-layers-earn-their-place)).

Two warnings about that result:

- With the relay, four of the seven machines no longer noticed wrong orders.
- One of the faults we planted turned out to do nothing, so the comparison [must be repeated](../stopboards/SECOND.md).

## Common mistake

**"It still answers the bus, so it is in control."** In emulation we stopped only the code that sets the motor voltages. Stock moteus kept answering, with its outputs on. Watch the health pulse and joint angle, not the replies.

## Questions

**1. The arm is moving down at 6 rad/s when the drive goes limp. Case A. How far does the hand travel?**
Falling: 6 × 0.0285 + 0.0228 = 0.194 rad. Speed is then 6 + 1.6 = 7.6 rad/s. Braking: 7.6² / (2 × 138.6) = 0.208 rad. Total 0.402 rad × 0.4 m = **161 mm**. A healthy stop from that speed needs some distance too.

**2. The program is alive but puts out a wrong voltage. Will a faster watchdog help?**
No. The program restarts it on time. A current check inside the drive catches strong wrong outputs. Weak ones need a comparison of order and joint angle from outside.

**3. Why not wire the brake to a "drive OK" level instead of a pulse?**
A frozen pin can stay at "OK". A pulse stops with the program.

## Read next

1. [WATCHDOG](../../topics/WATCHDOG.md): every freeze we injected, and our six mistakes.
2. [STOPBOARD, "How a stop runs"](../../topics/STOPBOARD.md#how-a-stop-runs): the order of brake, reset and supply cut.

## Sources

- **S1** ST DS12288 Rev 6 ([STM32G474](https://www.st.com/resource/en/datasheet/stm32g474ce.pdf)): p. 38 watchdog clocks, p. 122 clock range, p. 170 times and the one-period uncertainty. Maker's specification. Reading that uncertainty as one 4-tick step is our choice.
- **S2** ST [RM0440](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) Rev 9, p. 1556. Maker's specification.
- **S3** moteus source, our saved copy: `fw/bldc_servo_structs.h:644` (0.1 s) and `:654` (zero speed), `fw/bldc_servo_control.h:1805`; `fw/` searched for IWDG and WWDG, no hits. Code reading.
- **S4** [`data.py`](../../../../independent/commercial/joint/outside/data.py) lines 11 and 21. Motor rotor and gear input estimated; brake rotor from S5.
- **S5** mayr B.8981.EN, 23/11/2023: p. 15 torque and inertia, p. 18 switching times, typically ±20%. Nominal torque is very likely but not guaranteed; it falls 10 to 30% between 60 and 120 °C. Page 18 says both "warm" and "cold" brake for its times. Maker's specification.
- Patch times: [WATCHDOG](../../topics/WATCHDOG.md) and [FAULTWIRE](../../topics/FAULTWIRE.md), emulation. Reset and voltage: [RESETSTOP](../../topics/RESETSTOP.md), simulation. The rest: linked project pages.

Checked by a second reader, 2026-12-23: all sums redone and agree. Added a word list, the two missing fault cases (stuck bus code, drifting orders), the reason our brake is slower than the maker's 20 ms, and the limits of the relay result. Corrected: the 0.2 ms comes from a plain timer, not a watchdog; a frozen stock drive holds only an arm at rest.
