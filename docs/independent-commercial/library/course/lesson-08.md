# Lesson 8. Braking energy: where it goes, clamps and batteries

**A motor that slows a load is a generator. Give its energy a place to go before you let the joint brake.**

Written 2026-12-23. Hand estimates; nothing was built or measured.

## What you can do afterwards

- Work out how many joules one stop sends back to the supply.
- Say where they go with a full battery, no battery or a dead clamp.
- Choose a clamp resistor by joules, not by its watt label.

## Four places for the energy

A **joule** (J) is one watt for one second. The **drive** is the board that feeds the motor; ours is a moteus x1. A **clamp** is a transistor that switches a resistor across the supply when the voltage gets too high.

| Place | What it can take here | Weak point |
|---|---|---|
| Motor windings | 146 W at 60 A, cold: 1.5 × 60² × 0.0271 Ω | Less than a hard stop returns |
| Capacitors at the drive, 1.2 mF | 0.5 J from 37.8 to 47.8 V | Full in milliseconds |
| Battery | Far more joules than any stop | Limits on voltage, current and temperature |
| Clamp, 1.0 Ω | 1,665 W at 40.8 V | Our design, not built |

The mechanical brake is a fifth place. It heats its lining and sends nothing to the supply.

## Worked sum: one stop

The arm lowers its load at 6 radians a second (rad/s), about its top speed in our simulation. One radian is 57°. The drive stops it at 100 rad/s², our planned setting. We ignore gear friction, which would help.

**1. Time and angle.** 6 / 100 = 0.060 s. The joint turns 6² / (2 × 100) = 0.18 rad.

**2. Energy to remove.** *Inertia* says how hard a thing is to speed up or slow down.
- Inertia at the joint: 0.18 (arm) + 5.69×10⁻⁴ × 15² (rotor, seen through the 15:1 gear, estimated) = 0.308 kg·m².
- Motion: ½ × 0.308 × 6² = 5.54 J.
- Load still sinking: 17.3 N·m × 0.18 rad = 3.11 J.
- Total: **8.7 J**.

**3. Heat in the windings.**
- Torque needed, counted at the joint: 0.308 × 100 + 17.3 = 48.1 N·m.
- Motor current: 48.1 / 15 / 0.083 N·m/A = 38.6 A.
- Heat: 1.5 × 38.6² × 0.0271 Ω = 61 W. Over 0.060 s that is 3.6 J.

The 0.0271 Ω is the maker's 0.024 Ω for a cool motor plus our 0.0031 Ω for the drive.

**4. Back to the supply.** 8.7 − 3.6 = **5.0 J** (before rounding). The peak comes at the start: 48.1 × 6 − 61 = **228 W**.

**5. Capacitors alone.** They hold ½CV². From 37.8 to 47.8 V there is room for ½ × 0.0012 F × (47.8² − 37.8²) = **0.51 J**. At 228 W it is used up in **2.3 ms**. If nothing else acted, all 5.0 J would mean √(37.8² + 2 × 5.0 / 0.0012) = 99 V. The x1 is rated for 54 V.

**6. With the clamp and no battery.** It can burn 40.8² / 1.0 = 1,665 W. We need 228 W, so at the peak it is on about 14% of the time.

**One joint is easy.** A **branch** is a group of joints on one fused supply wire. The hard case is two heavy and two arm joints on one branch, all braking at their limits, the heavy ones at 12 rad/s. We estimate 1,465 W. The clamp can burn 14% more than that, or 6% more with the worst parts.

## The order of the voltages

| Volts | What happens |
|---:|---|
| 37.8 | Battery full: 9 × 4.2 V |
| 40.8 | Clamp on. Off again at 39.8 |
| 44.8 | Drive starts heating its own motor with extra current that makes no torque (*flux braking*) |
| 47.8 | Drive reports a fault and stops controlling the motor: **the load falls until the brake grips** |
| 54 | Maker's limit for the x1 |

- **47.8 V is our setting.** The x1's firmware default is 56 V, above the board's own limit.
- **Surge diodes are the last backup.** They conduct above a set voltage and turn the energy into heat. Ours, the SMCJ40A, starts between 44.4 and 49.1 V.
- **One diode is not enough.** At 23.3 A it may let the voltage reach 64.5 V, so we plan eight at each x1. Its 1,500 W rating is for a pulse of about a millisecond, not a whole stop.

## Why a battery is not a promise

**A full battery is short of volts, not of joules.** Our 5.0 J is tiny for a battery. But pushing current in raises each cell above its limit. Take one string of nine Molicel P42A cells, as an example.

- 228 W at 37.8 V is 6.0 A. The sheet's standard charge current is 4.2 A.
- Nine cells at 16 mΩ make 144 mΩ, so the voltage rises 0.9 V, to 38.7 V.
- That is 4.3 V a cell. The sheet's charge voltage is 4.2 V.
- The clamp waits for 40.8 V, so it does **not** protect the cells from this.

**The pack can also refuse.** Its protection board may block charging. The sheet allows charging only from 0 to 45 °C.

The moteus guide says a battery helps only if never charged above 75 or 80%. For sharp braking it advises at most 8 cells, unless a battery that can take charge is always attached. **Our 9 cells go against that advice**, so the clamp must work with the battery absent.

## A common mistake: buying the resistor by watts

"The average is a few watts, so any 50 W resistor will do." But the heat arrives faster than it can leave the thin wire inside. What counts is **joules in one pulse**, and how long the pulse lasts.

| 1 Ω resistor | Maker's pulse energy |
|---|---:|
| Vishay RHA050, 50 W | 17.4 J, under 100 ms |
| TE HSC100, 100 W | About 360 J in 200 ms, read by eye from a graph |

- **One joint's stop, 5.0 J:** both pass.
- **A whole branch's hard stop:** about 27 J in 40 ms. The RHA050 fails.
- **Clamps on joined branches:** the one that switches on first can receive its neighbours' energy too. For that we ask about 165 J in 0.2 s. The HSC100 is our first candidate, unproven.

## Three questions

**1. The joint moves at 12 rad/s, with the same deceleration. Does four times as much come back?**
More. The energy to remove is four times larger, 34.6 J. The stop lasts only twice as long, so the windings burn 7.3 J. About **27 J** returns, more than five times as much.

**2. Is a cheap 24 V bench supply safer than the battery?**
Not for braking. Most cannot absorb current, and the moteus guide calls them the most dangerous choice. Our clamp would act only after a 17 V rise. Use a supply that can also absorb ("sink") current, or a clamp set for 24 V.

**3. The stop board closes the brake, then resets the drive, which switches the motor off. Where do the joules go?**
Mostly into the brake lining.
- **Drive still holds 6 rad/s until the brake grips:** about 8 J.
- **Drive already off:** the arm falls freely for about 28 ms and reaches 7.6 rad/s. Then it is about 12 J.
- **Allowed:** mayr gives 200 J for one stop, for up to 10 stops in a row.

Little returns to the supply. At 7.6 rad/s the motor turns at 114 rad/s and makes about 11 V between two wires (√3 × 0.083 × 114 / 1.5). That is too little to charge a 37.8 V supply.

*The 12 J:* the fall adds 17.3 / 0.308 × 0.028 = 1.6 rad/s. The brake's 4 N·m is 60 N·m at the joint, so it slows the arm at (60 − 17.3) / 0.308 = 139 rad/s². That takes 7.6² / (2 × 139) = 0.21 rad, and 60 × 0.21 = 12 J.

## Read next

1. [Braking energy](../../topics/REGEN.md): what three drives do when the battery disappears. Its clamp sizes are for an older motor.
2. [The clamp](../battery/clamp.md), with the corrections in its [second review](../battery/SECOND.md).

## Sources

- **Motor** (maker): [ODrive](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), read through a page summary.
- **Drive** (maker, saved copy): moteus `hardware.md` line 20, [`electrical-setup.md`](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md) lines 104–110.
- **Drive** (code reading): `bldc_servo_structs.h` 518–526, 657–660; `bldc_servo_control.h` 1460–1480, 1565–1576, 1786.
- **Brake** (maker): mayr B.8981.EN p. 15 (4 N·m), p. 16 (200 J). The 28 ms is the middle of our 24–32 ms estimate.
- **Cell** (maker): Molicel INR-21700-P42A p. 1.
- **Resistors** (maker): [Vishay 30406](https://www.vishay.com/docs/30406/rha.pdf) p. 4; TE 1773035 (10/2011) p. 3. The 200 ms is printed only in the newer Rev F2, as read in our [second review](../battery/SECOND-1.md).
- **Diode** (maker): [Vishay SMCJ](https://www.vishay.com/docs/88394/smcj.pdf) pp. 1–2. Eight per drive: [PACKAGE](../../topics/PACKAGE.md).
- **Inertia, load, capacitors** (our model): `independent/commercial/joint/outside/data.py`.
- **6 rad/s** (our simulation): [VIRTUALJOINT](../../topics/VIRTUALJOINT.md).
- **Settings, stop order** (our choice): [STOPBOARD](../../topics/STOPBOARD.md), [PACKAGE](../../topics/PACKAGE.md).
- **1,465 W, 27 J, 165 J** (estimates): [battery review](../battery/REVIEW.md), [clamp](../battery/clamp.md), [second review](../battery/SECOND.md). The 27 J was worked out at a 14:1 gear; 15:1 gives slightly more.

**Checked by a second reader**, 2026-12-23, against the saved data sheets, drive source and our model inputs; the sums were redone by hand and no code was run. Changed: the stop total is 8.7 J, not 8.6. A full battery is limited by voltage, not by room for joules, and the clamp does not protect its cells. The brake takes about 12 J, not 8, if the drive is already off. The brake closes before the drive is reset. The RHA050 fails on the 27 J branch stop; the 165 J case has a different pulse length. One surge diode can let through more than 54 V. Drive, radian, inertia and branch are now explained before use, and clamp in the first section after the goals.
