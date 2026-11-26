# Lesson 03: a filter trades noise for delay

## The idea

The board measures each motor phase current as a small voltage. On the
reference board in [sim/baseline_vesc6](../baseline_vesc6/README.md),
10 mV stands for 1 A. A **converter** (short for analog-to-digital
converter, the part that turns a voltage into a number) reads it.

On the way there the voltage passes through a resistor and then meets a
capacitor connected to ground. A capacitor's voltage cannot jump. It has
to be filled or emptied through the resistor, and that takes time. So
the pair lets slow changes through and flattens fast ones. This is a
**low-pass filter**. How slow it is depends on one number: resistance
times capacitance, called the **time constant**.

Two things depend on that number, and they pull in opposite directions.

- **Ripple.** Lesson 01 showed the current ramping up and down once per
  PWM period. The converter takes its reading at one instant, so it
  catches the ripple wherever it happens to be. The controller wants
  the average. Ripple left on the signal is an error in the reading. A
  slower filter leaves less of it.
- **Delay.** The current controller is the logic that compares the
  measured current with the wanted current and corrects the motor
  voltage, thousands of times a second. It only knows what the filter
  shows it. A slower filter shows it an older picture, so it corrects
  late and overshoots, and it has to be tuned more gently to stay
  stable. A fault is also further along before anything sees it.

**The takeaway: one capacitor sets both. Less ripple always costs more
delay, so no single value is right. That is why the board has a switch:
the controller picks the setting that suits what it is doing.**

## The circuit

[switchable_filter.cir](switchable_filter.cir) is the current filter of
the reference board: a 1 kΩ resistor into a 1 nF capacitor that is
always connected, plus a 15 nF capacitor that an **analog switch** can
add beside it. An analog switch is a chip that connects or disconnects
two of its pins on command.

| Setting | Switch | Capacitance |
|---|---|---|
| Fast | open | 1 nF |
| Slow | closed | 1 nF + 15 nF = 16 nF |

The switch is a TI SN74LVC1G66. The model uses two facts about it, both
typical values from its datasheet, both cited in the
[datasheet log](../baseline_vesc6/datasheet-log.md): closed, it is a
7.5 Ω resistance; open, each of its two terminals still has about 6 pF
to ground (the datasheet's figure is quoted at 5 V; this board runs it
at 3.3 V). The model draws that as 6 pF across the open switch. The
result is the same: 6 pF in series with 15 nF is 6 pF.

The test signal is an example, not a measurement. A 20 kHz **ripple**
swings 10 mV above and below the signal the whole time. That 10 mV is
its **amplitude**. Partway through, the signal steps up by 100 mV. At
10 mV per amp that is a 10 A step with 1 A of ripple either side. The
ripple is a sine wave, the shape the hand formula below is written for.

## Hand calculations

**Delay.** After a step, the output covers 63 % of the distance in one
time constant, R × C. (63 % is 1 − 1/e.)

    Fast: 1 kΩ × 1 nF  = 1 µs
    Slow: 1 kΩ × 16 nF = 16 µs

One PWM period at 20 kHz is 50 µs, so the slow setting lags by about a
third of a period.

**Cutoff frequency.** The frequency at which 71 % (1/√2) gets through.
Well below it nearly everything passes; above it, less and less.

    cutoff = 1 / (2π × R × C)
    Fast: 1 / (2π × 1 kΩ × 1 nF)  = 159 kHz
    Slow: 1 / (2π × 1 kΩ × 16 nF) = 9.95 kHz

**Ripple that gets through.** For a sine wave at frequency f:

    share = 1 / √(1 + (f / cutoff)²)
    Fast: 1 / √(1 + (20 / 159.2)²) = 0.992, so 10 mV becomes 9.92 mV
    Slow: 1 / √(1 + (20 / 9.95)²)  = 0.445, so 10 mV becomes 4.45 mV

The fast setting's cutoff is eight times above the ripple, so it barely
touches it. The slow setting's cutoff is below the ripple, so it removes
more than half.

## Run it

```bash
python3 run.py
```

## Result

| Quantity | Fast: sim | Fast: hand | Slow: sim | Slow: hand |
|---|---|---|---|---|
| Cutoff frequency | 158.2 kHz | 159.2 kHz | 9.88 kHz | 9.95 kHz |
| Ripple after the filter | 9.92 mV | 9.92 mV | 4.43 mV | 4.45 mV |
| Time to reach 63 % | 1.006 µs | 1.000 µs | 16.00 µs | 16.00 µs |

All six agree within 0.7 %; the script fails if any differs by more than
2 %.

How each is measured. The cutoff comes from a frequency sweep: the
simulator applies a sine wave of each frequency in turn and records how
much reaches the output. The ripple is half the swing over the two
periods just before the step. For the delay the script first removes
the ripple, by subtracting the output from two ripple periods (100 µs)
earlier, before the step. The ripple repeats exactly, so it cancels and
the step is left.

![Simulation result](switchable_filter.png)

## Why no single setting is right

On the slow setting the ripple error falls from 0.99 A to 0.44 A, and
the reading is 16 µs old instead of 1 µs old.

To see what 16 µs can mean, take two of our motor's 16 µH windings in
series, 32 µH between two motor wires (see the
[system map](../../docs/system-map.md)), and suppose a fault put the
full 50.4 V battery across them. This shows the scale; it is not a
design case. The current would climb at 50.4 V / 32 µH = 1.6 A per
microsecond, the same rate lesson 08 uses. In 1 µs that is 1.6 A. In
16 µs it is 25 A.

So the slow setting suits times when the current changes slowly and a
steady reading matters most. The fast setting suits times when the
current changes quickly, or when a fault must be seen at once. Which to
use when is a firmware decision. It is not made here.

## Why the numbers do not match exactly

The hand calculations treat the switch as perfect. The simulation does
not.

- **Fast setting, 0.6 % slower.** The open switch's 6 pF adds to the
  1 nF, making 1.006 nF.
- **Slow setting, cutoff 0.7 % lower, ripple 0.5 % lower.** The closed
  switch's 7.5 Ω is in series with the 15 nF and slows that branch a
  little.
- **Slow setting, 63 % time matches anyway.** The 7.5 Ω does two things
  here that cancel. The filter as a whole is slightly slower, but the
  1 nF sits directly on the output and charges first, which gives the
  output a small head start.
- **The slow curve levels off at the bottom right of the plot.** Above
  about 1 MHz the 15 nF looks like a short circuit and the 7.5 Ω is
  what is left. The share stops falling near 7.5 / 1007.5 = 0.7 %.

## What this lesson does not cover

- **On this board the slow setting cannot be used for current.** This
  lesson feeds the filter a signal that is always there. The board
  measures current in a resistor under each low-side MOSFET, which
  carries current only while that MOSFET is on. Lesson 10
  (`sim/10_current_sensing`) finds the slow setting needs 117 µs to
  settle and a whole PWM period is 50 µs. The trade described above
  (less ripple for more delay) holds for a steady signal only.

- **Real ripple is a triangle, not a sine** (lesson 01). A triangle is a
  20 kHz sine plus smaller ones at 60 kHz, 100 kHz and upward, and the
  filter treats each differently. The figures here are for 20 kHz only.
- **Switching spikes.** Each MOSFET edge can put a short spike on the
  measurement. Spikes are not modelled.
- **When the converter takes its reading.** Choosing that moment well is
  another way to deal with ripple, and the filter's delay shifts the
  right moment. That is a later lesson.
- **What delay does to a control loop.** The delay is measured here. No
  current controller is simulated, so "corrects late and overshoots" is
  stated, not shown.
- **The parts on either side.** The signal source is ideal and the
  converter draws nothing. The real amplifier has its own speed limit.
- **The switch beyond two typical figures.** The datasheet log gives a
  maximum on-resistance of 15 Ω. The two figures are quoted at 3 V and
  5 V supplies, and the board runs the switch from 3.3 V. Changes with
  temperature and signal level are not modelled.
- **The moment of switching.** Each run keeps the switch in one state.
  When it closes mid-run, the 15 nF may still hold an old voltage. What
  that does to the reading is not simulated.
- **Part tolerances.** Real resistors and capacitors differ from their
  marked values. Every value here is exact.

## Things to try

- Change `frip` to 100k, as if the PWM frequency had been raised.
  Predict the ripple for both settings before you run it.
- Change `cslow` to 47n. What happens to the delay, and to the ripple?
- Change `alterparam rsw = 7.5` to 15, the datasheet's maximum. Which of
  the slow setting's three numbers move, and which one does not?

Remember to change the matching constants at the top of `run.py`.
