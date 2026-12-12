> Historical run with 15 clocks. For Rev A use the archived dual.py log.
> The FPGA interlock is now 104 clocks at 36 MHz, with 14 bulk capacitors.
> The earlier dead-time and current estimates below do not describe Rev A.

# Lesson 01 again, for the two-channel board

**Take away:** the lesson's idea holds: a winding answers to the *average* of the square wave a half bridge makes.
Two of its smaller statements do not carry over to this board, and one number matters for safety:

1. **Dead time is not "a few per cent" here.** It takes 0.43 V from a leg, and this motor needs only 3.2 V for
   76 A. Left alone it would cost 13.5 A of 90. The lesson's own 5 % check fails with this board's values (12 %
   off). The current loop corrects it; the hand sums must count it.
2. **One leg alone gives the wrong ripple.** The lesson's circuit says 38.7 A peak to peak, straight through the
   trip. The board's three legs switch together, and the real figure with the rotor clamped is 4.6 A.
3. **The ripple is largest at about half speed, and it sets the current limit.** There it is bus / (12 × L × f):
   13.1 A peak to peak on a full battery. That is why 76 A holds clamped but not turning, and why the limit
   after reset is 70 A. With this motor, 70 A peaks at 76.6 A (full battery) to 77.9 A (bus at 60.3 V); the
   trip is at 79.7 A. **A motor with less than 12.9 µH a winding needs a lower limit.** Nothing in the FPGA
   checks this.

Nothing here asks for a change to the circuit. `python3 dual.py` runs it (20 seconds) and fails if a figure
leaves its tolerance.

![the result](dual.png)

## Words used

- **Leg, or half bridge:** two switches between the bus and ground. Their middle point goes to one motor wire.
- **Compare value:** the number the FPGA gives the PWM for a leg, 0 to 900. The leg is high for that share of
  the period. One step is 1/900 of the bus.
- **Dead time:** the pause with both switches of a leg off, so they are never both on. Here 15 clocks, 417 ns.
  During it the current runs through a MOSFET's built-in diode.
- **Centre-aligned:** all three legs' on-pulses share one middle. The windings only see the *difference*
  between legs, so most of the square wave cancels.
- **Back-EMF:** a turning motor is a generator. Its voltage opposes the board and grows with speed.
- **Ripple:** the saw-tooth the switching leaves on the current. "Peak to peak" is its whole height.
- **Trip:** the board's own comparators, which switch the bridge off above a set current.

## Where the numbers come from

Read when the script runs, nothing typed twice:

| What | Value | From |
|---|---|---|
| MOSFET on-resistance | 2.7 mΩ at most (25 °C) | `board/dual/circuit.py` names the part; Infineon IPB027N10N5 p4 |
| MOSFET's diode | 0.92 V at 100 A | the same datasheet, p5 |
| Shunt | 0.5 mΩ, 1 % | `circuit.py`; Bourns CSS2H-2512 p1 |
| Amplifier gain | 20 | `circuit.py` (INA240A1); INA240 p3 |
| Trip level | ±79.7 A | `circuit.py`: 10k / 18.7k / 10k from 3.3 V, gain 20, 0.5 mΩ |
| PWM | 20 kHz, dead time 417 ns | `fpga/dual/rtl/dual_top.v`: HALF 900, DEAD 15, at 36 MHz |
| Motor | 39 mΩ, 16 µH a winding | `sim/15_limits/run.py` (ODrive D5065 figures) |
| Limit after reset | 70 A | `fpga/dual/rtl/can_regs2.v`, register 32 |
| Battery | 36 V, 50.4 V; over-voltage trip 60.3 V | `circuit.py`, `ENTRY` |

One winding with its shunt and the one switch that is on: 42.2 mΩ.

## Results

All at this board's values. "Hand" is worked in `dual.py` beside each sum.

### Part 1: the lesson's circuit (one leg, far end at half the bus), 50.4 V

| Quantity | Simulation | Hand | Difference | Allowed |
|---|---|---|---|---|
| Average current, the lesson's formula (no dead time) | 76.1 A | 86.3 A | 12 % | shown, not checked: the lesson allowed 5 % |
| Average current, dead time counted | 76.15 A | 76.03 A | 0.1 % | 3 % |
| Ripple, peak to peak | 38.74 A | 38.55 A | 0.5 % | 5 % |

### Part 2: three legs together, rotor clamped, 76 A in one winding

| Bus | Average, sim / hand | Ripple, sim / hand | 76 A plus ripple peaks at | Room under the trip |
|---|---|---|---|---|
| 36 V | 76.20 / 76.09 A | 4.37 / 4.37 A | 78.2 A | 1.5 A |
| 50.4 V | 76.75 / 76.59 A | 4.60 / 4.59 A | 78.3 A | 1.4 A |
| 60.3 V | 77.08 / 76.90 A | 4.69 / 4.68 A | 78.4 A | 1.4 A |

| Quantity, 50.4 V | Simulation | Hand | Allowed |
|---|---|---|---|
| The same compare values with no dead time | 90.24 A | 90.24 A | 3 % |
| So dead time costs | 13.49 A | 13.64 A | 10 % |
| One step of one leg's compare value | 0.88 A | 0.89 A | 10 % |
| Current when the FPGA reads it, against the average | 76.78 A | 76.75 A | 0.3 A apart |
| Heat in a shunt at 76 A | | 2.9 W of the 6 W it is rated | |

### Part 3: the motor turning, at the speed where the ripple is largest

| Case | Average, sim / hand | Ripple, sim / hand | Peak | Trip 79.7 A |
|---|---|---|---|---|
| 50.4 V, 70 A | 70.66 / 70.51 A | 13.14 / 13.14 A | 76.6 A | under, room 3.2 A |
| 60.3 V, 70 A | 70.87 / 70.68 A | 15.71 / 15.72 A | 77.9 A | under, room 1.9 A |
| 50.4 V, 76 A | 76.67 / 76.51 A | 13.14 / 13.14 A | 82.6 A | **over** (expected: see below) |

### Part 4: every rotor angle and speed (a sum, no SPICE)

The highest current in any winding at 70 A: 76.6 A at 50.4 V and 77.9 A at 60.3 V. It is at the angle and speed
part 3 simulated, so part 3 is the worst case. With the current 20° behind the voltage it is a little lower.

## The hand sums, in words

- **Average.** Round the loop from leg A through the motor's middle to leg B:
  1.5 × I × 42.2 mΩ = bus × (A's share − B's share) − what dead time takes from A − what it gives B.
- **What dead time takes.** Twice a period a leg's current runs in a diode for 417 ns. Once that puts the
  middle point at ground when it should be at the bus. Per leg: (bus + two diode drops − two switch drops) ×
  417 ns × 20 kHz = 0.43 V at 50.4 V. The leg carrying current the other way gains the same, so between two
  legs it is double.
- **Ripple.** The current rises only while A is high and B, C are low: twice a period. Winding A then has two
  thirds of the bus across it. Clamped, that time is short (the legs differ by 11 %), so the ripple is small.
  Turning, the legs differ more but the motor's own voltage uses up the two thirds. The product is largest when
  the winding's voltage is a third of the bus: bus / (12 × L × f) peak to peak.

## What it found

1. **The lesson's "ignore dead time" does not hold on this board.** This motor's resistance is so low that
   0.43 V is 13 % of what 76 A needs, and all of what 10 A needs. Lesson 16 already measures resistance from
   two points for this reason. No change asked.
2. **The 76 A / 80 A gap of lesson 15 now has a hand figure.** Clamped, the ripple's peak is 2.3 A over the
   average, so 76 A peaks at 78.3 A: 1.4 A under the trip. Turning at half speed it is 6.6 A over, so 76 A
   would peak at 82.6 A and trip. 70 A peaks at 76.6 A.
3. **The room is thinnest while braking hard.** With the bus pushed up to 60.3 V the ripple grows with it and
   70 A peaks at 77.9 A: 1.9 A under the trip. The trip's own level is only as sure as its parts: the shunt's
   1 % and the amplifier's 0.2 % alone could put it at 78.8 A. Still room, about 0.9 A. No fault, but no spare.
4. **The limit depends on the motor, and nothing says so.** Half the ripple, bus / (24 × L × f), must fit
   between the limit and the trip. For 70 A: 12.9 µH or more a winding (10.8 µH if the bus never passes
   50.4 V). This motor has 16 µH. Lesson 16 measures the inductance, so the FPGA could work the limit out.
   **Proposed, for the owner to decide (FPGA and notes, not the circuit):** after identification, set
   register 32 no higher than 79.7 A − bus trip / (24 × L × f) − 2 A, or at least write this rule in
   `board/channel/firmware-notes.md`.
5. **One step of the PWM is 0.88 A in a clamped motor.** 56 mV on a leg across 42 mΩ. The loop will hunt by
   about that much at standstill. Not a fault; worth knowing when reading a current trace.
6. **The FPGA reads the current at the right moment.** In the middle of the time all three legs are low, the
   current is at its average, within 0.03 A.
7. **The gate driver's settings are not written yet.** `dual_top.v` says the DRV8353RS runs on its reset
   values. Its own pause (50 to 400 ns by setting, DRV8353 p13) and its 200 ns delay (p12) are not in this
   lesson. They are lesson 02's and lesson 08's subject.

## What this does not cover

- **Real switching.** The switches here change over in 5 ns with no loss. Edges, ringing, the driver's delay
  and its settings, and the diode's recovery charge are not here.
- **Heat.** The MOSFET's 2.7 mΩ is its 25 °C figure. Hot, it is higher (the datasheet's curve on p8 was not
  read). The motor's 39 mΩ also rises as copper warms. More resistance hardly changes the ripple; it
  changes the heat. Lesson 06.
- **The bus.** It is an ideal voltage here. The twelve bulk capacitors, the battery lead and the second
  channel on the same bus are lesson 09's subject. Only one channel is simulated.
- **A rotor that really turns.** Part 3 holds the rotor still and puts the motor's voltage in by hand. At top
  speed there are only about 16 PWM periods in one electrical turn, so the real ripple is not quite this
  shape. Lesson 15 simulates the turning motor with the FPGA's own code and found the same 6 A.
- **The current loop.** The compare values are chosen by hand, as the loop would settle. Overshoot and the
  loop's own error come on top of the ripple; lesson 15 covers them.
- **The trip's own accuracy.** Only the shunt's 1 % and the amplifier's gain are counted in finding 3. The
  divider's resistors, the amplifier's and comparators' offsets, and the trip's filter (1 kΩ with 1 nF, or
  with 16 nF when the slow setting is switched in, which hides most of this ripple from the trip) are not.
- **Other motors.** Every figure is for 39 mΩ and 16 µH. Finding 4 says how the ripple scales.
- **The diode below 100 A.** The datasheet gives one point; the curve through it is an allowance.
- **The lesson's "things to try".** Not repeated.
