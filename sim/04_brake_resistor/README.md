# Lesson 04: braking sends energy back, and something must take it

## The idea

A spinning motor, and whatever it turns, holds energy of motion. To slow
it down, that energy has to go somewhere. When the controller brakes,
the motor works as a generator: it turns motion back into electricity
and pushes current backwards, into the supply. This is **regeneration**.

The **bus** is the supply rail the motor drive runs from. Across it sit
the **bus capacitors**, a small store of charge close to the switches.

If the supply can take the returned current, nothing bad happens: a
battery with room in it charges a little. If it cannot, the current has
one place left to go, the bus capacitors. That is the case with a full
battery, a battery that has been disconnected, or a mains supply that
can only push current out. Current into a capacitor raises its voltage.
The capacitors are a small store, so the voltage rises fast, and every
part on the bus has a voltage it must not exceed.

A **brake resistor** is the remedy: a resistor across the bus with a
switch in series. When the bus voltage gets too high the switch closes
and the resistor turns the excess into heat. The switch and its control
are called a **brake chopper**, because they chop the resistor on and
off.

**The takeaway: braking energy comes back into the bus. If nothing takes
it, the bus passes its voltage limit within milliseconds. A brake
resistor burns the power that comes back, all of it, so it is sized by
that power.**

## The circuit

[brake_resistor.cir](brake_resistor.cir): a current source stands in for
the braking motor and feeds one capacitor, the bus. There is no battery
in the circuit. That is the worst case.

| Quantity | Value | Where it comes from |
|---|---|---|
| Bus capacitor | 880 µF | The reference board in [sim/baseline_vesc6](../baseline_vesc6/README.md). A placeholder for ours. |
| Starting voltage | 50.4 V | Full battery: 12 cells × 4.2 V, a general figure |
| Voltage not to pass | 75 V | The gate driver's recommended maximum supply: DRV8353RS datasheet, SLVSDY6A, page 11 (9 to 75 V). Its absolute maximum, past which it may be damaged, is 80 V (page 10). A working limit is set by the first, not the second. |
| Current coming back | 10 A | Example |
| Switch-on and switch-off voltage | 60 V and 56 V | Placeholders. No reference, design decision still to make. |
| Brake resistor | 4 Ω | Example, chosen below |
| Flywheel | 0.001 kg·m² at 3000 rpm | Example: about a 1 kg solid disc 9 cm across. Hand calculation only. |

None of these is a property of a real part.

It runs twice. Run 1 has no brake resistor. In run 2 a switch connects
the resistor when the bus rises above 60 V and disconnects it when the
bus falls below 56 V. Using two thresholds like this is **hysteresis**.
With a single threshold the switch would flip on and off as fast as it
could, right at that voltage. The gap makes each state last a while.

In the model the switch senses the bus voltage directly. On a board that
is the job of a **comparator**, a circuit that compares two voltages and
says which is higher, driving a MOSFET.

## Hand calculations

**How fast the voltage rises.** A capacitor's voltage changes at current
divided by capacitance:

    10 A / 880 µF = 11 364 V/s = 11.4 V per millisecond

**Time to reach 75 V.**

    (75 − 50.4) V × 880 µF / 10 A = 2.16 ms

(To the driver's absolute maximum of 80 V: 2.60 ms.)

**The same thing as energy.** A capacitor at voltage V holds ½ C V².
To go from 50.4 V to 75 V it takes in:

    ½ × 880 µF × (75² − 50.4²) = 1.36 J

(To 80 V: 1.70 J.)

A spinning mass holds ½ J ω². J is its moment of inertia, which says
how hard it is to spin up. ω is its speed in radians per second, and
3000 rpm is 314 of those. For the example flywheel:

    ½ × 0.001 × 314² = 49.3 J

That is 36 times what the capacitor can take. On its own the capacitor
could stop this flywheel from 498 rpm and no faster (557 rpm if it
were allowed up to 80 V).

**Choosing the resistance.** While the switch is closed the resistor
takes V / R. To pull the bus down it must take more than arrives, even
at the bottom of the band, where it takes least:

    R < 56 V / 10 A = 5.6 Ω

Lower gives more margin and more current in the switch. The example
uses 4 Ω, so the switch carries up to 60 V / 4 Ω = 15 A.

**Power.** Over whole on-off cycles the capacitor ends at the voltage it
started from, so it has kept nothing. Everything that came in went into
the resistor. The bus averages about the middle of the band, 58 V:

    average power = 58 V × 10 A = 580 W

While it is on, the resistor burns between 56² / 4 = 784 W and
60² / 4 = 900 W. So it must be on for part of the time only:

    share of time on = 10 A × 4 Ω / 58 V = 0.69

**One cycle.** Up through the 4 V band at 11.4 V/ms takes 0.35 ms. On
the way down the resistor takes 58 / 4 = 14.5 A, which is 4.5 A more
than arrives:

    4 V × 880 µF / 4.5 A = 0.78 ms, so 1.13 ms per cycle

**Choosing the power rating.** 580 W lasts only as long as the braking.
Stopping the example flywheel is 49.3 J, about 85 ms at that rate. Two
numbers follow, and a resistor has to meet both:

- **Average over time:** energy per stop × stops per second. One stop a
  second is 49 W.
- **One stop:** 49 J delivered in under a tenth of a second. Whether a
  part survives that is its pulse rating, read from its datasheet.

## Run it

```bash
python3 run.py
```

## Result

| Quantity | Simulation | Hand | Difference |
|---|---|---|---|
| Run 1: ramp rate | 11.364 V/ms | 11.364 V/ms | 0.00 % |
| Run 1: time to reach 75 V | 2.165 ms | 2.165 ms | 0.00 % |
| Run 1: energy taken in by then | 1.357 J | 1.357 J | 0.00 % |
| Run 2: highest bus voltage | 59.999 V | 60.000 V | 0.00 % |
| Run 2: lowest bus voltage after that | 56.004 V | 56.000 V | 0.01 % |
| Run 2: average heat in resistor | 579.3 W | 580.0 W | 0.12 % |
| Run 2: share of time resistor is on | 0.691 | 0.690 | 0.14 % |
| Run 2: peak resistor current | 14.996 A | 15.000 A | 0.03 % |
| Run 2: one on-off cycle | 1.138 ms | 1.134 ms | 0.32 % |

The script fails if a band edge differs by more than 0.1 % (0.06 V), or
any other number by more than 2 %.

![Simulation result](brake_resistor.png)

## Why the numbers do not match exactly

- **Run 1 matches exactly, and should.** One ideal capacitor and a
  steady current is the hand formula itself. Run 1 checks that the
  circuit and the script are set up right. It tests nothing subtle.
- **Average heat is 0.12 % low and the cycle 0.32 % long.** The hand
  calculation treats the fall as a straight line at the mid-band
  current. In fact the resistor takes more current at 60 V than at
  56 V, so the bus falls quickly at first and then more slowly. It
  spends a little longer in the lower half, and its true average is
  57.95 V, not 58 V.
- **The band edges are within 5 mV.** The simulator works in steps of
  1 µs, and the bus moves a few millivolts per step.

## What this lesson does not cover

- **A real battery absorbs some of the current.** How much depends on
  the battery and how full it is. No battery datasheet has been read.
  The lesson takes the worst case, none.
- **How much current really comes back.** 10 A is an example. The real
  figure depends on speed and on how hard the motor brakes. Our board
  is meant for 60 A peak per channel and up to four channels, so it
  may be several times larger. That is still to be worked out.
- **The resistor heats up.** A real one has a continuous rating and a
  pulse rating, and its resistance drifts as it warms. No part is
  chosen and no datasheet read. Where its heat then goes is a board
  question.
- **The switch has losses and limits.** Here it is ideal. A real MOSFET
  heats up and must stand the bus voltage and the peak current. Each
  time it opens, the wiring's inductance causes a voltage spike.
- **The thresholds are placeholders.** Real ones must sit above the
  highest normal bus voltage, with room for measurement error, and far
  enough below 75 V to leave room for spikes.
- **Measuring takes time.** The model reacts instantly. At 11.4 V/ms,
  every 100 µs of delay in sensing lets the bus rise 1.1 V further.
- **The flywheel is not in the simulation.** The current is a steady
  10 A for 10 ms. In a real stop it changes as the motor slows, and
  some energy is lost as heat in the motor before it reaches the bus.
- **Failure.** A switch stuck on puts 4 Ω across the battery:
  50.4² / 4 = 635 W without end. Nothing here guards against that.

## Things to try

- Change `alterparam rbrake = 4` to 8, above the 5.6 Ω limit. Where is
  the bus heading, and why? The script will report FAIL; look at the
  plot.
- Change `voff` to 59. What happens to the cycle time, and to the
  average heat?
- Double `cbus`. Which numbers change, and which do not?

Remember to change the matching constants at the top of `run.py`.
