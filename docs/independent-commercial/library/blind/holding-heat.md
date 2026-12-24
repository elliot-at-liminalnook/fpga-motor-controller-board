# Blind repeat: heat after holding 17.3 N.m for 10 minutes

Date: 2026-12-23.
This page was made without opening any project page.
It uses outside sources and hand arithmetic only.
Every temperature below is an **estimate**. Nobody has measured this joint.

## Answer

Air is 25 degC and still. The parts are open to the room, not inside a sealed housing.

| Item | Best value | Likely range | Confidence |
| --- | --- | --- | --- |
| Phase current (peak of the sine) | 15.4 A | 12.5 to 17.4 A | medium-high |
| Heat in the motor windings | 8.5 W | 5.6 to 11 W | medium-high |
| Hottest winding after 10 min | **37 degC** | 29 to 55 degC | medium |
| Heat in the drive board, 36 V supply | 5.3 W | 3.4 to 6.1 W | medium |
| Board sensor after 10 min | **67 degC** | 52 to 85 degC | medium |

- The board, not the motor, is the hotter part.
- The board has settled by 10 minutes. The motor has not: it is still warming.
- With a metal mount the hottest winding would settle near 41 degC.
- With a poor (plastic) mount and the high current, it could pass 100 degC after a few hours.
- A sealed joint is not covered. About 14 W would then heat trapped air, and both numbers would rise.

## Step 1: current

- Motor torque before friction: 17.3 / 15 = 1.153 N.m.
- Torque constant (torque per amp of peak phase current): 0.083 N.m/A [1].
- Current with no friction: 1.153 / 0.083 = 13.9 A.
- Gear friction, taken as 10 %: 13.9 / 0.90 = **15.4 A**.

At rest, friction can help or hurt.
If the load tries to fall, friction holds part of it, and the current drops to about 12.5 A.
If the joint has just been raised into place, or the gearbox is only 80 % efficient, the current is about 17.4 A (13.9 / 0.80).

The 10 % is a judgment between two maker's figures.
Neugart lists 97 % for its two-stage PLPE range, and 0.10 to 0.15 N.m idle torque for the size 070 [2].
That idle torque alone is about 10 % of 1.153 N.m.
Beckhoff lists 97 to 89 % for the two-stage PLE080 across all ratios [3].
Neither is a measurement at standstill.

## Step 2: motor heat

- Phase resistance: 0.024 ohm, phase to neutral [1].
- Copper heat = 1.5 x I^2 x R = 1.5 x 15.4^2 x 0.024 = **8.5 W** at 25 degC.
- Iron loss is zero because the rotor is still.
- Standing still is uneven. At the worst angle one phase carries the full 15.4 A and makes 15.4^2 x 0.024 = 5.7 W. The other two make 1.4 W each.
- So the hottest phase makes twice the average heat.

The maker's own table disagrees with itself by about 13 %.
Its speed/torque gradient of 43.53 RPM/N.m implies about 0.021 ohm, not 0.024 ohm.
That would lower the heat to about 7.4 W.

## Step 3: motor temperature

Thermal resistance is the temperature rise per watt (K/W). Heat capacity is the energy per degree (J/K).
No published thermal resistance was found for the M8325s.

The closest measured motor is the MAD 8318: 0.646 kg, 120 KV, 0.0208 ohm.
mjbots measured it in still air at **1.516 K/W and 735.5 J/K** [4].
The M8325s is heavier, at 840 g and 92 mm across [5], so it should be no worse on a similar mount.

One-part check:

- Time constant = 1.516 x 735.5 = 1115 s, about 19 min.
- Fraction reached at 600 s = 1 - e^(-600/1115) = 0.416.
- Rise = 8.5 x 1.516 x 0.416 = 5.4 K, or about 30 degC.

That is too low for a still rotor, because it hides the copper-to-steel step and assumes even heating.

Two-part estimate (used for the answer):

- Copper to stator: 0.4 K/W. This is a guess scaled from 1.09 K/W measured on a 193 g RI50 motor [6]. Dividing by the mass ratio 840/193 gives 0.25; it is rounded up for caution.
- Stator to air: 1.516 - 0.4 = 1.116 K/W. Time constant 1.116 x 735.5 = 821 s. Fraction at 600 s = 0.52.
- Stator rise = 8.5 x 1.116 x 0.52 = 4.9 K.
- Hot phase above stator = 2 x 8.5 x 0.4 = 6.8 K.
- Total 11.7 K, plus about 0.5 K because warm copper has more resistance: **about 37 degC**.

Low end: 12.5 A gives 5.6 W, and the one-part model gives about 3.5 K, so 29 degC.

High end, for a motor on a plastic mount that carries no heat away:

- Outside area is about 0.027 m^2. With an assumed 10 W/(m^2.K) that is 3.7 K/W.
- Heat capacity is about 0.84 kg x 450 J/(kg.K) = 380 J/K (assumed metal mix).
- Fraction at 600 s = 1 - e^(-600/1406) = 0.35.
- At 17.4 A the heat is 10.9 W. Stator rise = 14 K. Hot phase at 1.0 K/W = 22 K.
- With warm copper that is about 40 K, or 65 degC. This stacks every bad guess, so the likely range stops at 55 degC.

Cross-check: ODrive lists 40 A continuous in free air, with no test conditions [1].
40 A makes 57.6 W cold. A 100 degC winding at that load needs about 1.0 K/W.
So the rating assumes better cooling than the 1.516 K/W used here. A spinning rotor or a metal mount could explain it.

## Step 4: board temperature

The "small 60 A-class drive" is taken as the moteus-x1: 25 A with no cooling, 60 A with a fan, 56 x 56 mm [7].
The mjbots design tool publishes a fitted loss and thermal model for it [4]:

- Bare board in still air: 8.1 K/W and 14.8 J/K. Time constant 120 s, so 10 min is five time constants (99 %).
- Loss = k0 + k1 x I + k2 x I^2, at the default 15 kHz.

| Supply | Loss at 15.4 A | Rise at 10 min | Sensor |
| --- | --- | --- | --- |
| 24 V | 0.983 + 0.090 x 15.4 + 0.008 x 237 = 4.3 W | 34 K | 59 degC |
| 36 V | 1.266 + 0.105 x 15.4 + 0.010 x 237 = 5.3 W | 42 K | **67 degC** |

- Low end: 12.5 A at 24 V gives 3.4 W, 27 K, 52 degC.
- High end: 17.4 A at 36 V gives 6.1 W, 50 K, 75 degC. Air warmed 10 K by the motor makes 85 degC.
- The board limit is 100 degC [4][7], so the margin is about 33 K at best value and 15 K at the high end.

Check against the maker's rating: 25 A at 24 V gives 8.2 W and a 67 K rise.
That reaches 100 degC from 33 degC air, so the model and the 25 A rating agree.

The transistor chip inside is hotter than the board sensor.
The tool lists about 4 K/W from chip to pad [4], so a few degrees at least.
A still rotor also loads one half-bridge more than the others. A guess is 5 to 20 K above the sensor, low confidence.

## Findings

| # | Claim | Source | Type | Confidence |
| --- | --- | --- | --- | --- |
| 1 | M8325s: 0.083 N.m/A, 24 mohm phase-neutral, 40 A free air | [1] | maker's specification, "approximate" | medium: gradient disagrees by 13 % |
| 2 | MAD 8318 in still air: 1.516 K/W, 735.5 J/K | [4], dated 2025-04-17 | measured by mjbots | medium-high: mount not stated |
| 3 | moteus-x1 bare board: 8.1 K/W, 14.8 J/K, limit 100 degC | [4] | mjbots tool data; method in [8] | medium-high: agrees with the 25 A rating |
| 4 | RI50 in a plastic actuator, no fan: 1.09 K/W winding to housing, 6.68 K/W housing to air | [6], Table 3 | measured | high for that motor, low when scaled |
| 5 | Winding about 37 degC, board about 67 degC after 10 min | this page | estimate | medium |

Project files affected: not identified, because this was a blind repeat.

## What this does not cover

- Heat from a brake coil held open next to the motor. Its power was not looked up here. It may matter as much as the 8.5 W.
- A sealed or plastic-walled joint, or air above 25 degC. Add any extra air temperature directly.
- Several joints heating each other.
- No published 10-minute locked-rotor test of an M8325s was found. Four web searches were tried, on this motor's data, 83xx outrunner thermal tests, and locked-rotor tests.

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** How hot do the winding and the board get in 10 min at 15.4 A with the rotor still?
- **Why it matters:** The motor figure rests on a different motor and a guessed copper-to-stator step.
- **Method:** Motor alone on its real mount, no gearbox and no load. Hold a fixed current along the magnet axis, so it makes no torque. Log the motor thermistor, the board sensor and the resistance of each phase. Repeat at several fixed angles.
- **Expected by hand:** hottest phase 37 degC, board 67 degC at 36 V, from 25 degC air.
- **Would change our minds:** winding above 55 degC or board above 85 degC.
- **Load:** hardware. **Priority:** high once hardware exists.
- **Lighter first step:** enter the same case in the mjbots tool with the locked-rotor option, to get a chip temperature. Load: light.

## Sources opened

1. ODrive, [ODrive Motors](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV table. The same 40 A figure appears in a [2024 forum post](https://discourse.odriverobotics.com/t/m8325s-specifications/11435); counted once.
2. Neugart, [PLPE catalogue chapter, 05/2026](https://cdn.neugart.com/fileadmin/user_upload/Downloads/Catalog_Chapters/05_2026/PLPE/PLPE_2026_05_EN.pdf), page 36.
3. Beckhoff, [PLE080 technical data](https://infosys.beckhoff.com/content/1033/ag2250_ba/8411886091.html).
4. mjbots, [performance analysis tool source, mpat.html](https://raw.githubusercontent.com/mjbots/moteus/main/docs/mpat.html), moteus-x1 and MAD8318 classes. Read through a page-reading tool, not line by line. The 25 A check above supports the x1 numbers.
5. ODrive EU shop, [M8325s](https://eu.odriverobotics.com/shop/motor-with-encoder-magnet-m8325s-100kv). The main shop page refused access.
6. [3D printed open-source actuators for legged locomotion](https://arxiv.org/pdf/2202.12395), arXiv 2202.12395, Tables 1 and 3.
7. mjbots blog mirror, [moteus-x1](https://blog-575.pages.dev/2025/05/01/moteus-x1). A [later post](https://blog-575.pages.dev/2025/09/11/updated-moteus-output-specifications) keeps 25 A and raises the cooled figure to 62 A.
8. mjbots blog mirror, [Measuring thermal parameters empirically](https://blog-575.pages.dev/2025/06/26/measuring-thermal-parameters-empirically). Method only, no numbers.

Also opened, not used for the numbers:

- [Maxon EC22 cooling study](https://www.mdpi.com/2076-0825/4/3/182): a much smaller motor.
- [U8Lite dynamometer study](https://www.mdpi.com/2076-0825/12/8/318/htm): 3.5 s tests, no thermal resistance given.
- [Motor modelling paper](https://arxiv.org/html/2310.00080v1): no thermal values in the part read.
- [mjbots thermal modelling introduction](https://blog-575.pages.dev/2025/06/19/thermal-modeling-for-moteus-and-motors-a-beginning): equations only.
- [moteus hardware reference](https://mjbots.github.io/moteus/reference/hardware): used for the 15 kHz default only.
