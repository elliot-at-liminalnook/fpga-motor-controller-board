# Lesson 05: a motor is a few equations, and that is enough to test with

## The idea

The earlier lessons were about the board. This one is about the thing
on the end of its wires.

In control work, the thing being controlled is called the **plant**.
Ours is the motor. The FOC core in the FPGA is the **controller**: it
compares the current it wants with the current it measures and corrects
the motor voltage. A controller cannot be tested by itself. It needs a
plant to push against, and a real one needs a finished board.

A model needs neither. This lesson writes the motor down as equations
in [motor.py](motor.py). Then [run.py](run.py) closes a current
controller around those equations. The controller never sees the true
current. It sees what our prototype board would report: shunt,
amplifier, filter, converter.

**The takeaway: a motor is a small set of equations. With them, and a
model of how the board measures, a controller and a measurement chain
can be tested before any hardware exists.**

## The motor, seen from the rotor

The **rotor** is the part that turns and carries the magnets. The
**stator** stays still and carries three windings. While the motor
turns, the three winding currents are sine waves. Seen from the rotor
they are two steady numbers. That view is the **dq frame**:

- **d** points along the rotor's magnets.
- **q** points a quarter of an electrical turn ahead of d.

Current on q makes torque. Current on d makes none in this kind of
motor, so the controller holds it at zero.

Two conversions go from three phase values to dq and back. The
**Clarke transform** turns three values into two. The **Park transform**
turns those through the rotor's angle. Your FOC core already does both.
Here they are **amplitude-invariant**: three sine waves that each peak
at 30 A become a dq current of 30 A.

In that frame the whole motor is this:

    v_d = R i_d + L di_d/dt − ω_e L i_q
    v_q = R i_q + L di_q/dt + ω_e (L i_d + λ)
    torque = 1.5 × pole pairs × λ × i_q
    J dω/dt = torque − load − friction × ω
    ω_e = pole pairs × ω

| Symbol | Meaning |
|---|---|
| v_d, v_q, i_d, i_q | Voltage and current on each axis |
| R, L | Resistance and inductance of one winding |
| ω | Speed of the shaft, in radians per second. One turn is 2π radians. |
| ω_e | **Electrical speed**. One turn of the shaft passes every pair of magnets once, so the currents go through one cycle per pair. |
| pole pairs | Number of north-south magnet pairs on the rotor |
| λ | **Flux linkage**: how much of the magnets' field the windings catch. Unit: the weber (Wb), which is a volt-second. |
| J | **Moment of inertia**: how hard the rotor is to spin up |
| load, friction | Torque taken by whatever the shaft drives, and drag that grows with speed. Both are zero in every run here. |

Read the first two lines as: the voltage you apply is used up three
ways. `R i` is lost in the wire. `L di/dt` changes the current. The
terms with ω_e exist only while the motor turns. The largest, `ω_e λ`,
is the **back-EMF**: the voltage the spinning magnets generate in the
windings. It grows with speed and opposes the battery. When it reaches
all the voltage the battery can give, no more current can be pushed in,
and the motor has reached its top speed.

motor.py's docstring explains every symbol again, beside the code.

## The numbers

Every motor figure is from the table in the
[system map](../../docs/system-map.md), which records ODrive's published
data for the D5065 270KV. ODrive calls all of them approximate.

| Quantity | Value |
|---|---|
| Speed constant | 270 RPM/V, voltage as line-to-line amplitude |
| Torque constant | 0.031 Nm/A, current as phase amplitude |
| Pole pairs | 7 |
| R | 39 mΩ, phase to neutral |
| L | 16 µH, phase to neutral |
| J | **1 × 10⁻⁴ kg·m². Assumed. Not in our records.** |

"Line-to-line" is between two motor wires. "Phase to neutral" is from
one wire to the point inside the motor where the three windings join.
A voltage between two wires is √3 times the voltage from one wire to
neutral. A resistance or inductance between two wires is twice the
phase-to-neutral figure, not √3 times: 78 mΩ and 32 µH here.

The inertia is an example. It is what a 0.2 kg ring of radius 22 mm
would have (0.2 × 0.0224²). It is not a measurement of this motor. It
sets how long the motor takes to spin up and nothing else, and no
checked result depends on it. The script proves that by running the
spin-up a second time with half the inertia.

## Flux linkage, worked out two ways

The equations need λ, and ODrive does not publish it. It can be had
from either constant.

**From the torque constant.** The torque line says torque per amp is
1.5 × pole pairs × λ:

    λ = 0.031 / (1.5 × 7) = 2.952 mWb

**From the speed constant.** At 270 RPM the motor generates 1 V between
two wires, which is 1/√3 = 0.577 V phase to neutral. 270 RPM is
28.27 rad/s, and times 7 pole pairs that is 197.9 rad/s electrical.
Back-EMF is ω_e × λ:

    λ = 0.577 / 197.9 = 2.917 mWb

They differ by 1.2 %. Two rounded, approximate figures from the maker
agree about one property of the motor, which is some evidence that both
were read with the right units. The script fails if they differ by more
than 3 %. The model uses the first, so that 30 A gives exactly
0.031 × 30 Nm.

## The test loop

    wanted current ─> controller ─> limit ─> one-period wait ─> motor
                          ^                                       │
                          └─ converter <─ filter <─ amplifier <─ shunt

**The measurement chain** is the board's, from
[circuit.py](../../board/channel/circuit.py) and the
[datasheet log](../../board/datasheet-log.md):

| Stage | Value | Note |
|---|---|---|
| Shunt | 0.5 mΩ | One per phase |
| Amplifier | 20 times | One of the driver chip's four settings |
| Centre | 1.65 V at zero current | Half of 3.3 V. **Our working assumption**, not read from the datasheet |
| Filter | 1 kΩ and 1 nF: 1 µs | The slow setting adds 15 nF: 16 µs. [Lesson 03](../03_switchable_filter/README.md) |
| Converter | 12 bits over 3.3 V | 4096 steps |

All three phase currents go through it, and the controller turns the
three readings back into d and q.

**The controller** is a **PI controller**, one for d and one for q. PI
stands for proportional-integral. The proportional part gives voltage
in proportion to the error, which is the wanted current minus the
measured current. The integral part keeps a running total of the error,
so its voltage keeps growing until no error is left. It runs once per
**switching period**, the time between one PWM cycle and the next. At
20 kHz that is 50 µs. **20 kHz is a placeholder.**

**The delay.** A voltage worked out from one reading is applied during
the following period. That is how a PWM stage usually behaves: it takes
a new value only at the start of a period.

**The inverter is ideal.** It puts the asked-for voltage on each phase
as a steady average and holds it for the period. There is no switching
in this model, and so no ripple.

**The voltage limit** is 50.4 V / √3 = 29.1 V of phase amplitude. The
most the battery can put between two motor wires is its own 50.4 V. A
set of three sine waves with that much between wires has 1/√3 of it
from phase to neutral. Reaching this needs the PWM stage to shift all
three phase voltages up and down together (space-vector modulation
does this). Plain sine PWM stops at 50.4 / 2 = 25.2 V. If the two axes
together ask for more than the limit, d is served first and q gets the
rest.

## The bandwidth

**Bandwidth** says how fast the loop is. A loop with bandwidth ω closes
63 % of an error in a time of 1/ω.

The gains come from the usual rule for a motor winding:

    Kp = L × bandwidth        Ki = R × bandwidth

Left alone, a winding answers a voltage step with the time constant
L / R. These gains make the controller cancel exactly that lag (the
rule is called **pole-cancelling**), and what is left is one simple lag
of 1/bandwidth.

The bandwidth chosen is one twentieth of the switching frequency:

    2π × 20 kHz / 20 = 6283 rad/s     1/bandwidth = 159 µs
    Kp = 16 µH × 6283 = 0.1005 V/A    Ki = 39 mΩ × 6283 = 245 V/(A·s)

One tenth is the figure often quoted. It was not used because this loop
acts late: one period of delay, plus half a period on average because
the voltage is held. The script runs the one-tenth case too, without
checking it. The current goes 55 % past its target. At one twentieth it
goes 2.7 % past.

## Hand calculations

**Check 1: the winding alone.** Rotor locked, so ω is zero and the
q-axis line is just a resistor and an inductor. A step of 1.17 V:

    final current = V / R = 1.17 V / 39 mΩ = 30 A
    time constant = L / R = 16 µH / 39 mΩ = 410 µs

**Check 2: the loop.** Rotor locked, 30 A asked for.

One step of the converter, in amps. 20 × 0.5 mΩ is 10 mV per amp:

    3.3 V / 4096 / 10 mV per amp = 80.6 mA

The integral part will not rest while its readings are off, so the
steady current should be 30 A to within one converter step.

    time to reach 63 % = 1/bandwidth = 159 µs
    torque = 0.031 Nm/A × 30 A = 0.93 Nm

**Check 3: top speed.** Rotor free, 30 A asked for. Speed rises until
the back-EMF equals the voltage limit:

    ω_e = 29.1 V / 2.952 mWb = 9856 rad/s electrical
    ω   = 9856 / 7 = 1408 rad/s = 13 445 RPM

The speed constant gives the same thing in one line:
270 RPM/V × 50.4 V = 13 608 RPM. That is 1.2 % higher, the same 1.2 %
by which the two values of λ differ.

**Check 4.** Check 2's rise time again, on the slow filter setting.
Printed for information, not as a pass or fail: see "does not cover".

## Run it

```bash
python3 run.py
```

It takes about three seconds.

## Result

| Check | Quantity | Simulation | Hand | Difference | Allowed |
|---|---|---|---|---|---|
| 0 | 30 A sine waves through the conversions | 30.000 A | 30 A | none | 10⁻⁹ |
| 0 | λ from torque constant, from speed constant | 2.952 mWb | 2.917 mWb | 1.2 % | 3 % |
| 1 | Final current | 30.000 A | 30 A | 0.00 % | 0.1 % |
| 1 | Time to reach 63 % | 410.26 µs | 410.26 µs | 0.00 % | 0.1 % |
| 2 | Steady current | 29.995 A | 30 A | 5 mA | 80.6 mA |
| 2 | Time to reach 63 % | 145.3 µs | 150.6 µs, delay counted | 3.5 % | 5 % |
| 2 | Torque | 0.9298 Nm | 0.93 Nm | 0.02 % | 0.27 % |
| 3 | Top speed | 13 554 RPM | 13 445 RPM | 0.81 % | 2 % |
| 3 | Top speed, inertia halved | 13 554 RPM | 13 445 RPM | 0.81 % | 2 % |
| 4 | Time to reach 63 %, slow filter | 145.3 µs | not checked: the same number as check 2 | | |

The script fails if any line is outside its allowance.

![Simulation result](motor_plant.png)

What each check is worth:

- **Check 1** proves the script solves the equations correctly. It says
  nothing about whether the equations fit the real motor.
- **The steady current** proves the chain and the loop work together.
  It cannot catch a wrong scale. The script turns readings back into
  amps with the same shunt and gain figures the chain was built from,
  so an error in either cancels. On the board it would not: the shunt
  is a 1 % part, so the real current can be 1 % off with every reading
  looking right.
- **The torque** mostly repeats the steady current. λ was worked out
  from the torque constant, so the two cannot disagree by much.
- **Top speed** tests the back-EMF term, the voltage limit and the
  controller's behaviour when it runs out of voltage.

## Why the numbers do not match exactly

**The rise time is 8.7 % short of 1/bandwidth (159.2 µs).** That
figure is for a loop with no delay. This loop has one. The script now
checks against the hand figure with the delay counted, 150.6 µs, worked
out in the list below: the gap is 3.5 % and 5 % is allowed. It used to
check against 159.2 µs with 10 % allowed.

- For the first 50 µs nothing happens. The first voltage is waiting to
  be applied.
- Then the current climbs at its full starting rate and keeps that rate
  for two periods, because the controller has not yet seen it move. A
  loop with no delay would be easing off by now. Counting that by hand:
  50 µs + 0.632 × 159.2 µs = 150.6 µs.
- The last 3.5 % is the integral part. The rule for the gains assumes
  it grows smoothly. Here it grows in steps, a whole period's worth at
  the start of each period, so it pushes a little early. A version that
  averages each pair of readings gave 151.0 µs. It was tried and not
  kept. The simpler sum is closer to what a first HDL controller does.

10 % is allowed because the gap is real and belongs to the loop. It was
not tuned away.

**Top speed is 0.81 % above the hand value.** Two effects of about 1 %
and 2 % pull opposite ways. Both come from the voltage being held still
for 50 µs while the rotor keeps turning. At top speed the rotor turns
28.5° of an electrical cycle in one period.

- Seen from the rotor, the held voltage swings across its target, and
  its average is sin(x)/x of the full size, with x half of 28.5° in
  radians: 0.990. That is 1.0 % less voltage, so 1.0 % less speed.
- The swing pushes the d current down and back up within every period.
  It is the bottom right panel of the plot. The controller reads at the
  top of the swing and holds that reading at zero. The average sits at
  −3.35 A. Negative d current weakens the field the windings see, by
  L × i_d / λ = 16 µH × 3.35 A / 2.952 mWb = 1.8 %. A weaker field
  means less back-EMF, so 1.8 % more speed.
- Together: 0.990 / (1 − 0.018) = 1.008, the 0.8 % seen.

Both shrink as the switching frequency rises. At 40 kHz the gap is
0.16 % (tried, see "Things to try").

**The steady current is 5 mA low.** The converter only reports steps of
80.6 mA. The loop settles somewhere inside one step.

**Changing the plant step changes nothing.** Halving it to 0.5 µs moved
the rise time by less than 0.001 µs.

## What the slow filter does

The 63 % time is the same on both settings to within 0.01 µs. That is
not a mistake. The voltage that carries the current through 63 % is the
one applied from 100 to 150 µs. It was worked out from the reading
taken at 50 µs, when the current was still zero. A filter cannot delay
a reading of zero.

The delay shows a moment later, as **overshoot**: how far the current
goes past its target before it settles.

| Setting | Filter | Time to reach 63 % | Overshoot |
|---|---|---|---|
| Fast | 1 µs | 145.3 µs | 2.7 % (30.8 A) |
| Slow | 16 µs | 145.3 µs | 10.4 % (33.1 A) |

Lesson 03 said a slower filter makes the controller correct late and
overshoot, and noted that it had not shown it. The top right panel of
the plot shows it. The thin stepped lines are what the controller read.
On the slow setting each reading is lower than the true current, so the
controller keeps pushing for longer.

The overshoot figures are not checked against a hand value.

## Heat

Not checked, only printed. Each winding carries a sine wave that peaks
at the current I. A sine wave heats a resistor like a steady current of
I/√2, and there are three windings:

    3 × (I/√2)² × R = 1.5 × I² × R
    30 A: 1.5 × 30² × 39 mΩ = 53 W
    60 A: 1.5 × 60² × 39 mΩ = 211 W

These match the table in [features.md](../../board/features.md). This
is heat in the motor's windings at 39 mΩ. The board's own heat is a
separate sum.

## What this lesson does not cover

- **Check 4 tests a setting this board cannot use for current.** The
  loop here reads a current that is always there. The board's shunts
  carry current only while the low-side MOSFET is on, and lesson 10
  (`sim/10_current_sensing`) finds the slow filter cannot settle in
  that time. Check 4 is also not a check: its rise time is check 2's
  number again, so the script prints it as INFO. Only the overshoot
  differs (10.4 % slow, 2.7 % fast), and that has no hand figure.

- **Switching ripple.** The inverter here gives a smooth average. A
  real one switches between 0 V and 50.4 V, and with only 16 µH the
  current swings a long way within each period. The controller's
  reading then depends on the instant it is taken.
- **Dead time**, the short gap in which both switches of a pair are
  off. It distorts the voltage, most of all at low current.
- **When a reading is valid.** Our board measures in the low side of
  each half-bridge (decision 3 in
  [decisions.md](../../board/decisions.md)). A reading means something
  only while that phase's low switch is on. Here every reading is valid
  at every instant.
- **One reading after another.** The converter reads its inputs in
  turn (decision 4). Here all three are read at the same instant.
- **The amplifier's own speed, offset and noise**, and the tolerance of
  the shunt and of every other part.
- **The centre voltage.** Half of 3.3 V is an assumption until the
  driver's datasheet is read for it.
- **The switching frequency.** 20 kHz is a placeholder. The gains, the
  rise time and the gap in top speed all change with it.
- **The modulator.** The 29.1 V limit assumes a PWM stage that can
  reach it. It also ignores any on-time the low switches must keep so
  the current can be read. The usable limit will be lower.
- **Aiming ahead.** The controller aims its voltage with the rotor
  angle it has just read. The voltage is applied one period later and
  held for a period. Its middle comes one and a half periods after the
  reading, and by then the rotor has turned 43° further at top speed.
  The integral part absorbs this while things change slowly, so the
  checked results are not affected. A step in current at high speed
  would be, and that is not tested.
- **Feeding the back-EMF forward.** During the run-up the controller
  reads about 0.5 A less than it asked for, because the integral part
  trails the rising back-EMF. The size of this depends on the assumed
  inertia. Real controllers add the expected back-EMF directly. This
  one does not.
- **The motor beyond these equations.** No **saturation**: with enough
  current the iron stops helping and L and λ fall. No temperature: R
  rises as the copper warms, and the magnets weaken. No **cogging**,
  the lumpy torque felt when turning a motor by hand. The back-EMF is
  taken to be a perfect sine wave.
- **Errors in the rotor angle.** The controller is given the true
  angle. A real encoder has an offset, steps and delay.
- **The inertia is assumed.** Every time in the run-up of check 3
  scales with it.
- **Whether the motor may turn at 13 400 RPM.** Our records hold no
  speed limit for it. The figure is where the voltage runs out, not a
  speed that is known to be safe.
- **Whether the equations fit this motor.** They are the standard model
  with the maker's approximate numbers. Nothing here has been compared
  with a measurement.

## Things to try

Each of these has been run. Change the constant at the top of `run.py`.

- Set `GAIN` to 40, the driver's highest setting. The converter step
  halves to 40 mA and full scale falls from ±165 A to ±82 A.
- Set `V_MAX` to `VBUS / 2`, the limit of plain sine PWM. Predict the
  top speed first.
- Set `F_SW` to 40e3. The gap in top speed falls from 0.81 % to 0.16 %.
  What happens to the overshoot on the slow filter, and why?
- Set `INERTIA` to 3e-4. Which lines of the output change?
