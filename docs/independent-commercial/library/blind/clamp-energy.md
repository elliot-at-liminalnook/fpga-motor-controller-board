# Blind repeat: braking energy for two leg joints

Written 2026-12-23 from outside sources and hand arithmetic. No project page was read. Nothing here was measured or simulated.

## Answer

| Quantity (two joints together) | Best value | Likely range | Confidence |
|---|---|---|---|
| Peak power into the resistor | 1.3 kW | 1.0 to 1.3 kW | High if 0.65 kW means power returned to the bus. Medium otherwise |
| Energy into the resistor, one stop | 100 J | 65 to 300 J | Medium to low. Joint speed was not given, and energy goes with speed squared |
| Energy to design for, no losses assumed | 170 J | 130 to 380 J; 680 J at 20 rad/s | Same limit |
| Bus voltage with no resistor, 1 mF | Passes 54 V in about 0.6 ms | 0.5 to 1 ms | High |
| Bus voltage with no resistor, 2 mF | Passes 54 V in about 1.1 ms | 1 to 2 ms | High |

The capacitors cannot do this job. Between 37.8 V and 54 V, 1 to 2 mF holds only 0.74 to 1.49 J, about 1% of the energy.

If nothing tripped or broke, 100 J would take the bus to about 450 V at 1 mF or 320 V at 2 mF. Those figures only show the size of the mismatch. The drive would fault or fail long before.

## What was assumed

- Inertia is 1.7 kg.m2 at each joint output, and 0.65 kW is each joint's peak power back to the bus. Both come from the question.
- The battery accepts no charge, and nothing else on the bus uses power. Any other load lowers the result.
- The bus starts at 37.8 V.
- **Joint speed is 10 rad/s. This is my choice, and it is the weakest input.**
- The gear passes 90% of the power. This is an estimate, not a specification.
- Braking torque is constant, so power falls in a straight line as the joint slows.
- Falling body weight is not included. Lowering a mass adds m x g x h: 10 kg lowered 0.1 m adds 9.8 J.

Why 10 rad/s:

- A review of human movement suggests design limits of 500 deg/s for the hip and 550 deg/s for the knee, which are 8.7 and 9.6 rad/s [1].
- A simulated Unitree G1 peaked at 16.6 rad/s in fast walking and 20.1 rad/s in jumping, with knee and hip samples pooled [2].

Those higher speeds may belong to the knee, which swings much less than 1.7 kg.m2.

## Hand calculation

**Motion energy.** E = 1/2 x J x w^2 = 1/2 x 1.7 x 10^2 = 85 J per joint, or 170 J for two.

**Losses.** The motor's own winding turns part of this into heat before it reaches the bus.

- Motor data: 0.083 N.m/A, 24 milliohm phase to neutral, 80 A peak for 3 s [3].
- With a 15:1 gear at 90%, motor current is T x 0.9 / (15 x 0.083) = 0.723 x T amps.
- Winding heat is 1.5 x 0.024 x (0.723 T)^2 = 0.0188 x T^2 watts.
- Bus power is 0.9 x T x w - 0.0188 x T^2. Setting this to 650 W at 10 rad/s gives T = 88.6 N.m and 64 A.
- Stop time is 1.7 x 10 / 88.6 = 0.19 s.
- Bus power reaches zero at 1.85 rad/s. Below that the motor draws power instead of returning it.
- Energy to the bus is 1/2 x 650 x 0.192 x (1 - 0.185) = 51 J per joint, or about 100 J for two.

**Other speeds**, by the same method with a 650 W bus peak each:

| Start speed | Torque | Stop time | Motion energy, two joints | Reaches the bus, two joints |
|---|---|---|---|---|
| 8.8 rad/s | 111 N.m (80 A limit) | 0.14 s | 133 J | 65 J |
| 10 rad/s | 89 N.m | 0.19 s | 170 J | 100 J |
| 15 rad/s | 52 N.m | 0.49 s | 383 J | 296 J |
| 20 rad/s | 38 N.m | 0.90 s | 680 J | 565 J |

Two points follow:

- This motor cannot return 0.65 kW below about 8.8 rad/s, because it reaches its 80 A peak first. That sets the low end of the range.
- The ideal no-load speed is 37.8 V x 100 rpm/V / 15 = 252 rpm, or 26.4 rad/s. Motion energy there is about 1.2 kJ for two joints. This is a ceiling, not a likely case.

If 0.65 kW means shaft power instead, T is 65 N.m at 10 rad/s. The bus peak falls to about 0.51 kW each (1.0 kW for two), and the energy is about 115 J.

**Capacitor rise.** Stored energy is 1/2 x C x V^2 [4], so V = sqrt(37.8^2 + 2E/C).

| Case | 1 mF | 2 mF |
|---|---|---|
| Room from 37.8 V to 54 V | 0.74 J | 1.49 J |
| Time to 54 V at 1.3 kW | 0.57 ms | 1.14 ms |
| Room from 37.8 V to 56 V | 0.85 J | 1.71 J |
| Arithmetic voltage after 100 J | 449 V | 318 V |
| Arithmetic voltage after 170 J | 584 V | 414 V |

Holding 100 J below 50 V would need C = 2 x 100 / (50^2 - 37.8^2) = 0.19 F, about 100 times more than 2 mF.

## What this means for the resistor

- **Value.** It must pass 1.3 kW at the clamp voltage, so R must be at or below V^2 / P. That is 1.36 ohm at 42 V, or 1.56 ohm at 45 V.
- **Peak while switched on.** The resistor sees V^2 / R, which can exceed 1.3 kW. A 1.2 ohm part at 45 V takes 1.69 kW and 37.5 A.
- **Average.** One 100 J stop per second is 100 W. Repetition may set the resistor size more than a single stop does.
- **Example part.** The TT Electronics WH series allows 10 times rated power for up to 1 s [5]. A 100 W part therefore allows 1.0 kW, which is too little for a 1.3 kW peak. The 200 W part allows 2.0 kW. Its rating assumes the maker's reference heatsink.
- **Speed.** The clamp must act well inside 0.6 ms at 1 mF. A slow software loop is not enough.

## Findings

1. **The moteus x1 may itself hold the pair below 1.3 kW.**
   - Its limit is 1000 W up to 36 V, falling linearly to 500 W at 44 V and above, at the default 15 kHz. The limit covers regeneration too [6].
   - By that line it passes 650 W at about 41.6 V. With a clamp at 44 V or higher, two drives give at most 1.0 kW.
   - Evidence: maker's documentation plus an estimate. Confidence: medium, because the page describes an attempt to limit power, not a guarantee.
2. **The x1's default overvoltage trip is above its documented maximum.**
   - The firmware default is 56 V for family 3 [7], and the x1 is family 3 [8]. The hardware page gives 54 V as the absolute maximum [6].
   - Evidence: code reading. Confidence: medium. The files were read through a page-reading tool on the main branch, so check the exact release.
3. **Flux braking cannot replace the resistor here.**
   - Flux braking burns energy in the motor winding. By default it starts 3 V below the trip [7], which is 53 V.
   - At 80 A one winding burns 1.5 x 0.024 x 80^2 = 230 W, or 460 W for two, against 1.3 kW. The table above already counts most of that heat.
   - Evidence: estimate. Confidence: high for this motor at its rated peak.
4. **The moteus regeneration power limit is off by default.**
   - `servo.max_regen_power_W` defaults to "not a number", which disables it [7]. The maker suggests a value near 0 to 10 W when the supply cannot absorb energy [9].
   - The excess then goes into the winding, so braking torque may fall. How far was not checked.
   - Evidence: code reading and maker's documentation. Confidence: medium.
5. **A commercial clamp exists in this current range.**
   - The ODrive Regen Clamp lists 10 to 58 V, 80 A brake current for 3 s at most, and 800 uF on board [10]. No joule rating was found.
   - Evidence: maker's specification. Confidence: medium.

Affected project files are not named, because this role may not open them.

## Not found

- No measured bus-voltage trace or peak braking power for a humanoid leg joint. One general search was made, so this is a weak negative.
- The x1's own bus capacitance. The hardware page does not give it.

## Experiment card

- **Question:** how much energy reaches the bus when one joint of known inertia brakes from a known speed?
- **Why it matters:** speed and losses set the range of 65 to 300 J.
- **Method:** simulate the drive, motor, gear and bus at 8.8, 10, 15 and 20 rad/s, with the battery blocked and an ideal clamp. Integrate clamp power over time.
- **Expected by hand, one joint:** 32, 51, 148 and 282 J.
- **Would change our minds:** more than 85 J at 10 rad/s, or a bus peak above 0.65 kW.
- **Load:** light. **Priority:** high, after the real top speed of each leg joint is fixed.

## Sources opened

1. [Human lower limb joint biomechanics review](https://pmc.ncbi.nlm.nih.gov/articles/PMC7805781/), Discussion 4.2. Read through a page-reading tool, first 100,000 characters.
2. [Geared actuator co-design paper](https://arxiv.org/pdf/2609.22795), Fig. 3 and its text. Simulation of a Unitree G1.
3. [ODrive motor specifications](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV.
4. [OpenStax University Physics 2, section 8.3](https://openstax.org/books/university-physics-volume-2/pages/8-3-energy-stored-in-a-capacitor), equation 8.10.
5. [TT Electronics WH datasheet](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Datasheet/WH.pdf), page 1 ratings and page 3 overload graph, read by eye.
6. [moteus hardware reference](https://mjbots.github.io/moteus/reference/hardware), voltage and power tables.
7. [moteus firmware defaults](https://raw.githubusercontent.com/mjbots/moteus/main/fw/bldc_servo_structs.h).
8. [moteus hardware families](https://raw.githubusercontent.com/mjbots/moteus/main/fw/moteus_hw.h).
9. [moteus overvoltage fault page](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/).
10. [ODrive Regen Clamp datasheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html).

The [Novanta shunt sizing page](https://novanta.com/robotics-automation/?p=4129) was also opened. It takes peak power as the larger of energy over stopping time and V^2 / R. For this case, 170 J / 0.19 s is about 0.9 kW, which is an average over the stop, so V^2 / R governs.
