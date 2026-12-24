# Lesson 7. Angle sensors: encoders, magnets, slips and offsets

**The heavy joint needs two angle sensors, because they answer different questions.** The motor's sensor tells the drive which way to push. The joint's sensor tells the robot where the arm is. A tiny slip in the first ruins the push. A large slip in the second can look healthy.

*2026-12-23. Joint figures are simulation or hand sums. Nothing has been built or measured.*

## What you can do afterwards

- Turn an angle error at the motor into lost push, and into millimetres at the hand.
- Tell the two kinds of offset apart.

**Units.** A **radian** (rad) is an angle of 57.3°. A **milliradian** (mrad) is a thousandth of that. Angle in rad times arm length gives the distance at the hand: 1 mrad × 400 mm = 0.4 mm.

## The parts

An **encoder** is a sensor that reports an angle. Ours are magnetic: a chip reads the direction of a small magnet on the shaft. The magnet must be **diametric**: its north pole points out of the curved side, not the flat side [1].

**Motor side.** For the moteus x1 the maker's code selects a built-in MA600 chip [2]. The magnet goes on the **rotor**, the turning part of the motor, centred under the chip. With the magnets the maker sells, the gap should be 1.5 to 2.5 mm. The drive board must also sit rigidly on the motor's fixed part [1].

**Joint side.** Our **stop board** design has a second MA600, after the 15:1 gear [3]. That board watches the joint, closes its brake and resets the drive.

The MA600 is wrong by up to 0.6° as delivered, or 0.1° after calibration. Both figures are for 25 °C; the first also assumes a 45 mT magnet field. Heat adds up to 0.0045° per °C below 85 °C [4]. At the hand, 0.4 m out, that means:

| Source of error | Sum | At the hand |
|---|---|---:|
| Joint sensor, uncalibrated | 0.6° = 0.0105 rad × 400 mm | 4.2 mm |
| Joint sensor, calibrated | 0.1° = 0.0017 rad × 400 mm | 0.7 mm |
| Motor sensor, uncalibrated, seen through the gear | 0.6° / 15 = 0.04° = 0.0007 rad × 400 mm | 0.3 mm |
| Gear play, our estimate [5] | 0.010 rad × 400 mm | 4 mm |

The motor sensor looks best, but it sits before the gear teeth and cannot see **play**, the free movement between them.

## Why a small motor slip matters

The M8325s has 20 **pole pairs**, pairs of north and south magnets [6]. The magnetic pattern repeats 20 times per turn. One repeat counts as 360 **electrical degrees**, so one degree at the shaft is 20 electrical degrees.

The drive must push at right angles to the field of the rotor's magnets. If its angle is wrong, the useful push shrinks with the cosine of the electrical error. Beyond 90 electrical degrees the push reverses. That is 90 / 20 = **4.5° at the shaft**.

The chip's own 0.6° does little harm: 0.6° × 20 = 12 electrical degrees, and cos 12° = 0.98.

## Worked sum: the magnet slips 2.3°

The arm is held level. We leave out friction.

1. Torque at the motor: 17.3 N·m / 15 = 1.15 N·m.
2. Current with a correct angle: 1.15 N·m / 0.083 N·m/A = **13.9 A**.
3. Electrical error: 2.3° × 20 = 46°.
4. Push left: cos 46° = 0.69.
5. Current now needed: 13.9 A / 0.69 = **20 A**.
6. Heat in the winding grows with current squared: (1 / 0.69)² = **2.1 times**.
7. Shift at the joint: 2.3° / 15 = 0.153° = 0.0027 rad. At the hand: 0.0027 × 400 mm = **1.1 mm**.

**The winding makes twice the heat, yet the hand is off by less than the gear's play.** The joint sensor therefore cannot pick out this slip.

**In our simulation it hides too.** We added checks to the drive's firmware. One compares the winding's voltage with what the motor should need. A turning motor makes a voltage of its own, and a wrong angle makes it look wrong. At rest that voltage is zero, so there is little to compare. Results for a 46° electrical slip, watched for half a second [7]:

| State of the joint | Slips stopped |
|---|---:|
| Holding still, six simulated machines | 0 of 6 |
| Below 2 rad/s | 24 of 263 |
| 2 to 2.8 rad/s | 9 of 29 |
| Above 2.8 rad/s | 92 of 92 |

## Two offsets

An **offset** is a fixed number added to a reading. A drive with a gear needs two.

**Electrical offset: where are the magnets?** `moteus_tool --calibrate` finds it by turning the motor. The motor must spin freely, with no load, and normally reaches high speed [8]. Never run it with the arm on.

**Position offset: where is zero?** `moteus_tool --zero-offset` stores it [9]. It changes the reported position, not the push.

## Common mistake: curing a slip with a new zero

After a slip the builder sets a new zero. The number is right again. The push is still wrong.

**Do this instead:** switch off, with the arm held by its brake and a support. Find out why the magnet moved, and fix it. Calibrate the bare motor again. Set the zero last.

The maker allows no slip and asks for glue at every junction between magnet and rotor [1]. For the joint sensor our reviewers want more: lock magnet to holder, holder to shaft, and sensor board to housing [10]. That is our design decision.

## The slip that looks healthy

The motor sensor knows its angle within one turn. After a restart it does not know *which* turn. One motor turn is 360° / 15 = **24° at the joint**. The robot computer picks the turn that best fits the joint sensor.

Suppose the joint magnet slipped 24° while the power was off. Another motor turn now fits perfectly, so both sensors agree on a wrong angle. The hand is 0.419 rad × 400 mm = **168 mm** away from where the robot thinks it is.

In our simulation nobody noticed this on 16 of 16 machines, with the hand up to 187 mm off its path [11].

**The proposed cure is two checks before the brake opens** [10]:

1. Do the two sensors agree within 65 mrad (3.7°)?
2. Is the joint within 100 mrad (5.7°) of the angle saved at the last planned stop, once the arm was still?

If either fails, the brake stays closed. The second check finds the 24° slip: 419 mrad is far above 100.

**What is not proven.** The 65 mrad limit left 40 healthy simulated machines alone while they moved [5]. As a check before the brake opens it has not been simulated. The 100 mrad limit is a first value, also not simulated. By hand, slips up to about 107 mrad, 43 mm at the hand, can still pass in the worst case. A slip while the robot runs could also be saved as the truth; that question is open [10].

## Three questions

**1. The motor magnet slips 9°. What does the drive do?**
9° × 20 = 180 electrical degrees. The drive pushes with full strength the wrong way. Its position control then orders more push, which makes it worse, until a check or a limit stops it.

**2. The joint magnet slipped 13° while off. Which check finds it?**
Both. 13° is nearer to 24° than to 0°, so the computer picks the wrong turn. The sensors then differ by 24° − 13° = 11°, far above 3.7°. The joint sensor also reads 13° away from the saved angle, above 5.7°.

**3. Can one good sensor on the joint do both jobs?**
Not here. An error of 0.6° at the joint is 0.6° × 15 = 9° at the motor, or 180 electrical degrees. Calibration to 0.1° leaves 30, but the gear's play of 0.010 rad (0.57°) alone is worth 172. The maker also wants this magnet on the rotor, never after a gear [1].

## Read next

- [Virtual joint](../../topics/VIRTUALJOINT.md), "The faults to worry about".
- [True angle at start](../angle/SECOND.md): the two checks, and what is undecided.

## Sources

`moteus/` means `independent/commercial/vendor/moteus/`, commit `dfd74db`.

1. Maker's guide: `moteus/docs/troubleshooting/calibration.md`, "Sense magnet issues" and "Less Common Sense Magnet Issues".
2. Code reading: `moteus/fw/moteus_controller.cc:514-517` (board family 3 gets the MA600) and `moteus/fw/moteus_hw.cc:573-574` (family 3 is the x1). Shop page not opened.
3. Our design: [STOPBOARD](../../topics/STOPBOARD.md), parts table.
4. Maker's specification: MPS MA600 Rev. 1.0, p. 7, integral non-linearity (the largest angle error over a turn) and temperature drift (`docs/datasheets/library/angle_ma600_r1.pdf`).
5. Our model: `independent/commercial/joint/outside/PARTS.md` and `data.py`. Play is a guess, 2 to 30 mrad. Load 17.28 N·m, hand at 0.4 m. The 65 mrad limit: PARTS.md, "Limits of the watching board".
6. Maker's specification: [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), read 2026-12-23: 20 pole pairs, 0.083 N·m/A.
7. Our simulation: [GUARDPACK](../../topics/GUARDPACK.md), "What the checks catch". The holding row and the speed rows come from different sets of runs.
8. Maker's guide: `moteus/docs/guides/calibration.md`, safety warning. A "limited rotation" option avoids the high speed.
9. Maker's guide: `moteus/docs/reference/client-tools.md`, "Setting the zero offset". Code reading: `moteus/fw/board_debug.cc:849-865` changes only the output offset.
10. Our review: [angle/SECOND](../angle/SECOND.md), changes 1 to 5 and "Undecided". Hand sums.
11. Our simulation: [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), "The faults to worry about".

*Checked by a second reader, 2026-12-23. Corrected: question 2 (both checks find the slip, not only the first); the 65 mrad limit has been simulated on moving joints, though not as a start check. Added: units, terms, conditions for the magnet gap and the MA600 error, the 2 to 2.8 rad/s result, and the effect of play in question 3.*
