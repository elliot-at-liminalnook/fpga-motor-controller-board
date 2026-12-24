# Lesson 5. Measuring current: shunts, amplifiers, noise and drift

**A drive does not measure torque. It reads a few millivolts across a resistor and multiplies.** Fast noise can be averaged away. A slowly moving zero cannot, and on our heavy joint it could be worth over half a newton-metre.

We measured nothing here. **[maker]** is a specification, **[code]** the vendor's source, **[sum]** our arithmetic, **[sim]** our simulation. S1 to S10 are the sources at the end. Written 2026-12-23.

## What you can do afterwards

- Turn winding current into millivolts, converter steps and force at the hand.
- Tell noise, zero error and scale error apart.
- Say when a moteus x1, the drive we plan to buy, checks its own zero.

## The chain in our joint

A **phase** is one of the motor's three windings, with its wire. A **shunt** is a small, accurate resistor in the current's path. An **amplifier** enlarges its voltage; **gain** 20 means 20 times. A **converter** turns that into a whole number, counted in steps called **codes**. The **gate driver** is the chip that switches the drive's transistors. The x1's amplifiers sit inside it.

| Link | Value | Source |
|---|---|---|
| Shunt, one per phase | 0.5 mΩ, 1% | [maker] S1, S2 |
| Amplifier, in the gate driver | gain 20 by default | [code] S3 |
| Converter | 4,096 codes over 3.3 V | [code] S3 |
| Motor | 0.083 N·m per ampere, counted at the peak of the phase's wave | [maker] S5 |
| Gear | 15:1 | S6 |

**One code is 80.6 mA** [sum]: 3.3 V ÷ (4,096 × 0.0005 Ω × 20).

**The signal is tiny.** Holding 17.3 N·m needs 17.3 ÷ 15 ÷ 0.083 = 13.9 A, ignoring gear friction. In a phase at its peak that is 6.9 mV at the shunt: 172 codes.

**When it can be read.** Each phase has an upper and a lower transistor that take turns. The shunt sits below the lower one, so it carries the phase current only while that one is on. After each change the amplifier typically needs 1 µs to settle to within 1% at gain 20 [maker, S4 p. 14].

**Why not a bigger shunt?** More heat and less range. At 60 A, 0.5 mΩ makes 60² × 0.0005 = 1.8 W while it conducts. In a joint holding still that is about half the time [code, S8], so about 0.9 W on average [sum]. At gain 20 the amplifier's output stays proportional to current up to 1.4 V ÷ 20 ÷ 0.0005 Ω = 140 A [sum, from S4].

## Three kinds of error

The firmware combines the three phase readings into one number, the **torque current**: the part that makes torque. Lesson 6 shows how. Here we need only how errors pass through it.

**Noise** changes from reading to reading. The vendor's simulator uses 0.36 A RMS (typical size) per phase, set from its x1 bench [code comment, S7]. That is 4.5 codes. If the phases are independent, the torque current gets √(2/3) of it, 0.29 A. That looks like 0.37 N·m at the joint. Averaging 100 independent readings makes it ten times smaller, but at 20,000 readings a second that takes 5 ms. The answer comes late.

**Zero error** (offset) is a reading that is not zero at zero current. The chip allows ±3 mV at its input [maker, S4 p. 14]. Through 0.5 mΩ that is ±6 A, so the drive must measure the zero and subtract it. **Drift** is that zero moving later, mostly with temperature.

**Scale error** is a wrong multiplier. The amplifier's gain may be 3% off [maker, S4 p. 14]. The shunt may be 1% off. It may also change by up to 200 ppm/°C (millionths per degree), terminals included [maker, S2 p. 2]. A 40 °C rise can add 0.8%. Scale error grows with load. A known weight can correct the fixed part.

## Worked sum: a warm amplifier

The chip's zero drifts by 10 µV/°C. The sheet calls this typical and gives **no maximum** [maker, S4 p. 14]. Suppose the chip warms by 40 °C after it was zeroed. That rise is our example, not a measurement. Take one phase drifting alone.

1. Amplifier input: 40 °C × 10 µV/°C = 400 µV.
2. Current: 400 µV ÷ 0.5 mΩ = **0.8 A** in that phase.
3. Torque current: one phase counts for at most 2/3, at the worst motor angle [code, S8]. 0.8 × 2/3 = 0.53 A.
4. Joint: 0.53 A × 0.083 N·m/A × 15 = **0.66 N·m**, about 4% of the load.
5. Hand, 0.4 m out: 0.66 ÷ 0.4 = **1.7 N**.

**Best case:** all three phases drift equally, and the errors cancel. The three amplifiers share one chip, which helps. Nobody we found publishes how well they match. **Worst case at this drift:** one goes up and two go down equally. That doubles the result to 1.3 N·m, or 3.3 N.

**What the arm does.** When the drive holds a position, it hides most of this by asking for more current. When it is told to press with a set force and has only current to go by, it presses 1.7 N wrong, or 3.3 N in the worst case, and reports that all is well.

**For comparison,** Revision E, our own drive design on paper, uses a separate amplifier, the INA240. It drifts by at most 0.25 µV/°C [maker, S9 p. 5]. With the same shunt and rise that is 20 mA instead of 800. This compares the amplifiers' data sheets only.

## Common mistake: "I will just filter it more"

Average 10,000 independent readings and noise falls 100 times. The 0.8 A zero shift stays 0.8 A.

**The cure for drift is a new zero.** The stock moteus switches its outputs off and averages 256 readings per phase whenever it goes from stopped to active [code, S3 and S8]. It does not repeat this while it runs, so an arm that starts cold keeps its cold zero.

So plan a pause once warm: arm resting on its lower stop, brake closed, drive stopped, then restarted. **The motor gives no torque during this.** Our stop-check study assumes a warm zero (S10).

**Start-up will not warn you either.** Its zero check faults only if a zero is more than 200 codes, 16 A, from the middle [code, S3].

## Would our guards notice?

Often not. In our simulation one current sensor drifted on 16 machines, and on 13 nobody noticed [sim, S6]. On those 13 the hand was 2.7 mm off its path (middle case), 20 mm at worst. That drift was 20 to 100 A per second, far faster than warming.

The three phase currents should add up to zero, a free check. Our limit for moteus is 6 A, to avoid false stops (S10), so a 0.8 A shift passes.

## Three questions

**1. You switch the amplifier to gain 40. What improves?**
The code halves to 40 mA. The range halves too, to 70 A, and settling takes twice as long. Amplifier drift in amperes does not improve, because it arises at the input. Noise improves only if it enters after the amplifier. Where it enters is still unmeasured.

**2. The motor turns steadily with one phase 0.8 A wrong. What do you feel?**
A ripple, not a steady push. The error stands still while the magnets pass, so it swings once for each pair of magnet poles. This motor has 20 pairs [maker, S5]: 20 swings per motor turn, 300 per joint turn.

**3. The arm lifts 3% too little at every load, but reads zero correctly. Noise, zero or scale?**
Scale. A zero error would not grow with load. Suspect amplifier gain, shunt or torque constant (the 0.083 N·m per ampere). Gear friction can look similar, so check it too.

## Read next in the project

1. [Quieter current](../../topics/QUIETFW.md): where noise enters, and how to record it.
2. [Calibration](../../CALIBRATION.md), section 3: why a steady zero beats finer steps.

## Not known

- The x1's real drift, and how warm its amplifier gets. The pages we read give no figure; we did not search the web.
- How much of the x1's noise is slow and so survives averaging.

## Sources

- **S1** [moteus](https://github.com/mjbots/moteus) commit `dfd74db`, `hw/x1/h_bridge.kicad_sch` (WSLF2512L5000FEA), `gate_driver.kicad_sch` (DRV8353S).
- **S2** Vishay [WSLF, document 30193](https://www.vishay.com/docs/30193/wslf.pdf), 14-Oct-2026, pp. 1–2.
- **S3** moteus `fw/bldc_servo.cc` l. 57, 304–328, 1087–1114 and 1334–1344; `fw/drv8323.h` l. 328; `fw/drv8323.cc` l. 240–245.
- **S4** TI [DRV8353, SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf), p. 14.
- **S5** ODrive [motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), read 2026-12-23. Its footnote gives currents as "phase amplitude".
- **S6** [Virtual joint](../../topics/VIRTUALJOINT.md), [parts](../../../../independent/commercial/joint/outside/PARTS.md), [fault list](../../../../independent/commercial/joint/cases/faults.py) (drift rates).
- **S7** moteus `fw/test/simulation_fixture.h` l. 190–201; `simulation_test.cc` l. 1311–1313.
- **S8** moteus `fw/foc.h` l. 78–87; `fw/bldc_servo_control.h` l. 880 (on-times centred on half) and 1660–1701.
- **S9** TI [INA240, SBOS662C](https://www.ti.com/lit/ds/symlink/ina240.pdf), p. 5. Its use in Revision E: [false stops](../../topics/FALSESTOP.md).
- **S10** [Stop checks](../../topics/GUARDPACK.md).

*Checked by a second reader, 2026-12-23. Every number was compared with its source and every sum redone by hand. Corrected: average shunt heat at 60 A is about 0.9 W, not 1.8 W, because the shunt conducts about half the time; the worst-case force error is 3.3 N, not 1.7 N; gain 40 also doubles settling time. Added: the delay that averaging costs, the loss of torque while zeroing, the simulated drift rate, and explanations of phase, gain, gate driver, torque current, ppm and Revision E.*
