# Lesson 16. First bench day: instruments and habits that keep you safe

**On the first day nothing should spin. You prove the supply, the off switch and the meter, measure one motor winding, and power the drive without a motor.** The supply's current limit does not make a motor gentle.

*2026-12-23. Hand sums, makers' data and code reading. Nothing was built or measured. These are working rules, not a safety certificate.*

**This lesson is for study. It is not an approved bench procedure.** Do not carry out any step here, or in the pages it links to, until the owner has approved a written test plan.

## After this lesson you can

- set up a supply, meter and oscilloscope without damaging them or the drive;
- decide by a reading when a hand may go in;
- work out how hard a motor can push behind a small current limit.

**Not today:** calibration, gear, brake, arm or lithium pack. Calibration is the drive's own set-up run, and it spins the motor fast both ways [1]. On later days nobody, you included, comes within reach of a powered joint or raised arm.

## Words

- **Drive:** the board that feeds the motor, here a moteus x1.
- **Winding, phase:** the motor's copper coils form three groups, called phases. Each has one lead.
- **Capacitor:** a part that stores charge. It stays charged after the supply is off. Its size is in millifarads (mF).
- **Common minus:** the one minus wire that supply, drive and instruments share.
- **Earth:** the safety wire of the mains socket.
- **Short:** a path with almost no resistance, so a very large current flows.
- **N·m:** turning force. 1 N·m is 1 newton pushing on a lever 1 m long.

## The instruments

| Instrument | Job | Habit |
|---|---|---|
| **Bench supply** | Feeds the drive, with a voltage and a current limit you set | Output off, set, connect, then on |
| **Multimeter** | Checks plus and minus, tells when it is safe | Red lead back in the volts socket after each current reading |
| **Fuse, cut-off switch** | Limit a fault, take power away | Try the switch every session |
| **Oscilloscope** (draws voltage against time) | Shows what a meter is too slow for | Ground clip only on the common minus |
| **Eye protection, no rings or watch** | Sparks, hot metal | Glasses on, rings off, before power |

- **The drive has no protection against swapped plus and minus** [2]. Check three times.
- **Never plug a live power connector.** The rush of current into the drive's capacitors can damage it [2].
- **Closing the cut-off switch onto a live supply is the same mistake.** Close the switch first, then turn the supply's output on.
- **A lead forgotten in the amps socket is a short** at your next voltage reading [3].
- **The current limit misses the first pulse.** In a short, the supply's own output capacitor empties regardless [4].
- **Most mains oscilloscopes tie the ground clip to earth** [5]. To see a motor lead, use two probes, both clips on the common minus, and let the scope subtract. Never disconnect the scope's earth.

## The day, in order

Wiring for steps 2 and 4: supply, 5 A fuse, diode, cut-off switch, drive's side. The **diode** is a one-way valve that keeps returned current out of the supply.

Three things sit on the drive's side, across plus and minus:

- **A 2.2 mF, 50 V capacitor.** Most of this size have a marked minus. Fit it the right way round.
- **A 470 Ω resistor that empties it.** At 24 V it burns 24² / 470 = 1.2 W all the time, so a common quarter-watt part would overheat. Our bench page asks for a 10 W part [8].
- **The meter.** It reads somewhat below the supply's display, because the diode uses part of the voltage.

| Step | Do | Go on if | Stop if |
|---|---|---|---|
| 1. Supply alone | 12 V, 0.1 A limit. Meter on the supply's own terminals | Meter agrees with display | They differ |
| 2. Off switch, no drive | Switch closed, 24 V, 0.1 A, output on. Then open the switch | Below 2 V in about 3 s | It stays up |
| 3. One winding, no drive | See below | About 240 mV at 5 A | Over 275 mV: ask why |
| 4. Drive, no motor | Motor terminals insulated, switch closed, 12 V, 0.1 A, output on | Drive reports the meter's voltage | Still at the limit after a second or two, warmth, smell |

- **Steps 2 and 4** touch the current limit for under a second while the capacitors fill. That is normal.
- **Step 3** bypasses the wiring above. Fix the motor to the bench. With the output off, set at most 1 V and 5 A, then connect two motor leads. Switch on for a few seconds. Measure **at the motor's own leads**.
  - The current passes two phases of 24 mΩ [6]: 5 A × 0.048 Ω = 0.24 V. Here the supply is meant to sit at its limit.
  - If your supply shows another current, use resistance = voltage / current.
  - Fingers off the rotor. It can jump once, by up to half a magnetic cycle: 360° / 20 / 2 = 9°.
  - Switch off, move a lead, and repeat for all three pairs.
  - 275 mV is our warning mark, about 15 % high. It is not a heat limit.
- **Step 4** needs a computer and the maker's data adapter. The maker's `tview` program shows the voltage as `servo_stats.bus_V`.
  - The resistor alone takes 12 V / 470 Ω = 26 mA of the 100.
  - The drive may need more than the rest: we found no published standby current for the x1. Look for a fault before raising the limit.

**Before a hand goes in:** output off, lead unplugged at the supply, meter close to 0 V. On later days the arm must also hang at its lowest point.

**Write the expected value down before you measure.**

## Worked sum: what does "only 0.5 A" allow?

On a later day the supply is set to 24 V and 0.5 A. The motor pushes against something that does not move. The drive turns a small current at 24 V into a large motor current at a very low voltage, so the two currents differ.

1. Supply power: 24 V × 0.5 A = **12 W**.
2. At standstill nothing moves, so it all becomes heat: 1.5 × R × I². I is the peak motor current, and 1.5 accounts for the three phases. R is 24 mΩ plus 3.1 mΩ for drive and leads (our estimate [7]).
3. Motor current: √(12 W / (1.5 × 0.0271 Ω)) = **17.2 A**.
4. Motor torque: 17.2 A × 0.083 N·m per ampere [6] = 1.43 N·m.
5. A 15:1 gear multiplies torque by 15. Without friction: **21.4 N·m**.
6. At a hand 0.4 m out: 21.4 / 0.4 = **53 N**, the weight of about 5.5 kg.

Our example arm needs 17.3 N·m when level [7]. That takes 13.9 A and 7.8 W, so half an ampere can hold it up, even if the drive's electronics use a few of the 12 W.

**This is an upper value for a steady push.** For a moment the capacitors can add their own 0.7 J (½ × 0.0024 F × 24²) on top.

## One common mistake

**Trusting the supply's current limit to keep a joint gentle.** Other things do that:

- **The drive's own limit**, `servo.max_current_A`, while its program works.
- **Distance and a fixed panel**, even when the program fails.
- **One stop action that cuts motor power and brake coil together.** Our brake is closed by springs and held open by current in its coil. Cut only motor power, and the brake stays open and the arm falls. Our bench kit still has separate switches. That must change before an arm is raised [8].

## Before the motor turns, another day

A braking motor returns energy, and a cheap bench supply typically cannot absorb it [2]. One model withstands only 40 V from outside [4]. The diode protects the supply, but the voltage on the drive's side can still rise.

- **Lower `servo.max_voltage`,** the drive's over-voltage stop. The x1 code starts at 56 V, above the board's 54 V maximum [9]. We propose 32 V on a 24 V bench [8]. At this stop the drive lets go of the motor.
- **Set `servo.max_regen_power_W` to 0.** The motor then burns the energy, but only while the program works and only up to the drive's current limit [9].
- **Fit a voltage clamp on the drive's side,** a switch and resistor that burn the rest. We propose about 28 V, untested [8].

[Lesson 8](lesson-08.md) explains returned energy, and [lesson 9](lesson-09.md) explains fuses and switches.

## Three questions

**1. Why wait three seconds after switching off 24 V?**
The capacitors hold about 2.4 mF: our 2.2 plus 0.17 on the drive. 470 Ω × 0.0024 F = 1.13 s, the time to fall to 37 %. Falling to 2 V takes 1.13 × ln(24 / 2) = 2.8 s. With a loose resistor it takes far longer, so read the meter.

**2. Step 3 reads 320 mV. What does that say?**
Each phase is 0.320 V / (2 × 5 A) = 32 mΩ. One user's drive reported that for this motor type [10]. First check that you measured at the motor, because cable adds resistance. If it stays, expect a third more winding heat at the same current.

**3. May the scope's ground clip go on a motor lead?**
No. The clip is earth. If the drive's minus also reaches earth, perhaps through a computer's USB cable, the clip shorts the drive's output. We have not checked whether the data adapter separates the two, so assume it does not.

## Read next

1. [BENCHDAY](../../topics/BENCHDAY.md): the later day, with the whole joint.
2. [Bench safety](../bench/safety.md), with the corrections in its [final count](../bench/SECOND.md).

## Sources

1. moteus `docs/guides/calibration.md`, safety warning.
2. moteus `docs/guides/electrical-setup.md`.
3. Fluke, [choosing a fuse](https://www.fluke.com/en-us/learn/blog/digital-multimeters/choosing-the-correct-fuse-for-your-tester).
4. Thurlby Thandar, [EX354 manual](https://people.ece.ubc.ca/~eng-services/files/manuals/Man_PowerSupply_TTI-EX354Tv.pdf), p. 8. Its main output gives 4 A. For step 3 use 4 A and expect 192 mV.
5. Tektronix, [Floating Measurements](https://physics.wisc.edu/courses/home/fall2022/321/lab_equipment/MSO2014_scope_manuals/advanced_scope_info/Making_floating_measurements_on_a_scope.pdf), pp. 2–4. Not reopened by the second reader: the site did not answer.
6. ODrive, [motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV: 24 mΩ per phase, 20 pole pairs, currents as peak values.
7. `independent/commercial/joint/outside/data.py`. The arm is an example job.
8. [Bench safety](../bench/safety.md) and [final count](../bench/SECOND.md). Our proposals.
9. moteus `fw/bldc_servo_structs.h` 518–526, `fw/moteus_hw.h` 29; `docs/reference/hardware.md`; `docs/reference/configuration.md`, `servo.max_regen_power_W`.
10. [Second look](../bench/SECOND-1.md), section 6: a forum post, one unit.

Also: [MEASURE](../../MEASURE.md), "Safety steps" (12 V, 0.1 A, fuse, capacitor); [winding test card](../bench/unknowns.md), card A (275 mV, three pairs); [OSHA 1910.333](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333)(c)(8) (rings, watches); moteus `hw/x1/bulk_capacitance.kicad_sch` (36 × 4.7 µF = 0.17 mF as labelled).

Checked by a second reader, 2026-12-23. Every sum was redone by hand and no main result changed. Sources 1 to 4 and 6 to 10 and the OSHA rule were opened; the Tektronix page could not be. Corrected: closing the cut-off switch onto a live supply is now forbidden like live plugging; reaching the current limit for a moment is normal, not a reason to stop; step 3 bypasses the fuse and capacitor, and a 4 A supply is enough for it. Added: a word list, the resistor's heat, the diode's voltage loss, the rotor's jump of up to 9°, all three lead pairs, the 7.8 W the arm really needs, the capacitors' short extra push, and the limits of the drive's own energy burning.
