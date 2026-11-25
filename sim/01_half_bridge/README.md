# Lesson 01: one half-bridge leg and one motor phase

## The idea

A half bridge is two switches stacked between the bus and ground. The
point between them, the switch node, is connected to one motor wire.
Only one switch is on at a time, so the switch node is either at the bus
voltage or at 0 V. It is never in between.

The fraction of time the top switch is on is the **duty cycle**. The
motor winding is an inductor, and an inductor resists changes in current,
so it responds to the *average* of that square wave. A 70 % duty cycle on
a 24 V bus looks, to the motor, like about 16.8 V.

## The circuit

[half_bridge.cir](half_bridge.cir): two ideal switches with freewheel
diodes, a 0.5 Ω resistor and 500 µH inductor as the motor phase, and the
far end of the phase held at 12 V to stand in for the other two phases.

## Hand calculations

**Average current.** The phase sees 16.8 V on one end and 12 V on the
other, so 4.8 V across 0.5 Ω:

    I = (0.7 × 24 − 12) / 0.5 = 9.6 A

**Ripple.** While the top switch is on, the inductor has extra voltage
across it and the current ramps up; while it is off, the current ramps
down. The size of the ramp is voltage × time / inductance:

    ΔI = 24 × 0.7 × (1 − 0.7) / (500 µH × 20 kHz) = 0.504 A

**Time to settle.** L / R = 500 µH / 0.5 Ω = 1 ms. The current is within
1 % of final after about five of these.

## Run it

```bash
python3 run.py
```

## Result

| Quantity | Simulation | Hand | Difference |
|---|---|---|---|
| Average current | 9.219 A | 9.600 A | 4.0 % |
| Ripple, peak to peak | 0.512 A | 0.504 A | 1.7 % |

![Simulation result](half_bridge.png)

## Why the average is 4 % low

The hand calculation ignores two things the simulation includes, and
together they account for the gap of about 0.38 A:

- **Dead time.** For 200 ns per edge both switches are off, and the
  current flows through the bottom diode, so the switch node sits near
  0 V. That removes 0.4 % of the duty cycle: about 0.1 V, or 0.19 A.
- **Switch resistance.** 10 mΩ carrying 9.2 A drops about 0.09 V, or
  another 0.18 A.

The lesson for later: dead time distorts the voltage the motor actually
gets, and FOC implementations often compensate for it.

## Things to try

- Change `duty` to 0.5. The average current should go to zero. Why?
- Halve `lph`. What happens to the ripple, and to the settling time?
- Set `tdead` to 2 µs and see how far the average current drops.

Remember to change the matching constants at the top of `run.py`.
