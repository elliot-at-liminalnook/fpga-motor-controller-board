# Lesson 05 on the two-channel board

**Take away:** the lesson's claim holds on the board as now drawn. A
current loop that sees the motor only through this board's shunts,
amplifiers, filters and converters holds 76 A to within one step of the
converter, on both filter settings, and runs the motor up to the speed
the battery's voltage allows. **Nothing in the circuit fails.** What the
lesson adds for this board is the size of the room under the 80 A trip:
1.97 A with every part at its printed value, 0.20 A with the parts at the
edges of their tolerances, and none once the motor's winding is hot. So
**76 A is a figure for a board with ordinary parts and a cool motor. The
FPGA's own limit of 70 A has 6.3 A of room.**

`python3 dual.py` runs it in about ten seconds and fails if any figure
leaves its tolerance. [README.md](README.md) explains the motor's
equations and the words used; this page only says what changed.

![results](dual.png)

## What was asked

[run.py](run.py) was written for an earlier board: shunts under the low
switches, 30 A, a centre voltage that was "our working assumption", and
a loop that waited a whole period before acting. Its claim was that a
motor model and a model of how the board measures are enough to test a
current loop.

[dual.py](dual.py) repeats it with:

- **every part value read from `board/dual/circuit.py` when it runs**:
  the shunt, the amplifier and how its reference pins are tied, the
  filter's resistor and two capacitors, the converter's supply resistor,
  the three resistors that set the trip, the MOSFET type. It also checks
  that the two channels are drawn alike;
- **four constants of the FPGA's loop read from
  `fpga/dual/rtl/channel_core.v`**: the PWM period, the dead time, how
  late the reading is taken, and how fast the target may move;
- **this board's operating points**: 76 A held, 70 A as the FPGA's own
  limit, the trip at 80 A, 36 V and 50.4 V of battery.

It is still the small model of lesson 05, in Python. It is not the
FPGA's own code: lessons 14 and 15 run that.

## What is different on this board

| | Earlier board (run.py) | This board (dual.py) | Source |
|---|---|---|---|
| Where the shunt is | under the low switch: valid only while that switch is on | **in the motor wire: valid all the time** | circuit.py |
| Amplifier | the gate driver's own, gain 20 | INA240A1, gain 20, 400 kHz | INA240 datasheet p1, p5 |
| Output at zero current | 1.65 V, assumed | 1.65 V: one reference pin on ground, one on the supply | INA240 p14 |
| One amp | 10 mV | 10 mV | 20 × 0.5 mΩ |
| One converter step | 80.6 mA | 80.6 mA | ADS7038 p5: 12 bits |
| Converter's reference | 3.3 V | its own supply: 3.3 V less 2.4 mV in a 2.2 Ω resistor | ADS7038 p3, p6, p14 |
| Filter | 1 µs, or 16 µs | the same | circuit.py |
| Who else sees the signal | nobody | six comparators that stop the bridge at ±79.73 A | circuit.py; LM339LV |
| Resistance the bridge drives | 39 mΩ | 42.2 mΩ: winding, one MOSFET (2.7), one shunt (0.5) | IPB027N10N5 p4 |
| From a reading to its voltage | one whole period, then held for one | 23.4 µs (read mid-period, apply at the next start), then held for one | pwm3.v, channel_core.v |
| Target | jumps | moves 8 A a period at most | channel_core.v |
| Readings used | three | windings A and B, read at the same moment by two converters | circuit.py |

**The trip in amps.** The comparators' two levels come from a divider of
10 kΩ, 18.7 kΩ and 10 kΩ across 3.3 V: 2.447 V and 0.853 V. That is
0.797 V either side of the centre, and at 10 mV an amp, 79.73 A.

## Results

"By hand" is the sum written out in dual.py beside each check.

| Part | Quantity | Simulation | By hand | Difference | Allowed |
|---|---|---|---|---|---|
| 0 | Both channels drawn alike | yes | | | |
| 0 | Trip level | | ±79.73 A | 0.3 % from 80 A | 1 % |
| 0 | Amplifier can reach both trip levels | yes: sure to +145 A and −164 A | | | |
| 0 | 76 A sine waves, read on A and B only | 76.000000 A | 76 A | none | 10⁻⁹ |
| 0 | Flux linkage, two ways | 2.952 mWb | 2.917 mWb | 1.2 % | 3 % |
| 1 | Winding alone: final current | 76.000 A | 76 A | 0.0 % | 0.1 % |
| 1 | Winding alone: time to 63 % | 379.15 µs | 379.15 µs | 0.0 % | 0.1 % |
| 2 | 30 A all at once (run.py's step): time to 63 % | 132.9 µs | 139.8 µs | −4.9 % | 8 % |
| 2 | 76 A, paced: steady current | 75.988 A | 75.944 A | 44 mA | 80.6 mA |
| 2 | 76 A without the FPGA's zero reading | 75.831 A | 75.823 A | 8 mA | 80.6 mA |
| 2 | 76 A, paced: time to 63 % | 406 µs | 396 µs | +2.5 % | 5 % |
| 2 | Torque at 76 A | 2.356 N m | 2.356 N m | 0.0 % | 0.18 % |
| 2 | Largest the comparators see on the way | 76.01 A | under 79.73 A | room 3.72 A | |
| 3 | Top speed, 50.4 V | 13,183 rpm | 13,184 rpm | 0.0 % | 0.5 % |
| 3 | Top speed, 36 V | 9,507 rpm | 9,507 rpm | 0.0 % | 0.5 % |
| 3 | Top speed, 50.4 V, inertia halved | 13,184 rpm | 13,184 rpm | 0.0 % | 0.5 % |
| 3 | Average d current at top speed, 50.4 V | +1.85 A | +1.83 A | 0.9 % | 10 % |
| 3 | Average d current at top speed, 36 V | +0.94 A | +0.94 A | 0.1 % | 10 % |
| 4 | 76 A on the slow filter: steady current | 75.989 A | 75.944 A | 45 mA | 80.6 mA |
| 4 | Slow filter: largest the comparators see | 76.01 A | under 79.73 A | room 3.72 A | |
| 5 | Swing in a period, 50.4 V, 76 A | 4.53 A | 4.53 A | 0.0 % | 5 % |
| 5 | Swing, 36 V, 76 A | 4.35 A | 4.34 A | 0.1 % | 5 % |
| 5 | Swing, 50.4 V, 70 A | 4.24 A | 4.21 A | 0.6 % | 5 % |
| 5 | Voltage the loop asks for, 50.4 V, 76 A | 3.766 V | 3.207 + 0.560 = 3.767 V | 0.0 % | 3 % |
| 5 | The same, 36 V | 3.606 V | 3.207 + 0.400 = 3.607 V | 0.0 % | 3 % |
| 5 | Average over a period, 76 A asked | 75.953 A | 75.944 A | 9 mA | 80.6 mA |
| 5 | Peak in the winding, 76 A held | 78.24 A | 78.27 A | 0.0 % | 1 % |
| 5 | Comparators see, 76 A held | 77.76 A | under 79.73 A | **room 1.97 A** | |
| 5 | The same, parts at their worst | 77.96 A | under 78.16 A | **room 0.20 A** | |
| 5 | 70 A held, parts at their worst | 71.86 A | under 78.16 A | room 6.29 A | |

34 checks, all pass.

## What each part found

### Part 2: the loop holds 76 A, 56 mA low

The steady current is right to within one converter step, as in run.py.
It is not exactly 76 A, and the reason is new. The FPGA takes one step
of the converter to be 3.3 V / 4096. The converter measures against its
own supply, which is 2.4 mV lower because its supply current flows
through the 2.2 Ω filter resistor. So each step is a little smaller,
every reading a little larger, and the loop settles 0.07 % low: 56 mA at
76 A.

The same 2.4 mV puts the converter's middle 1.2 mV under the
amplifier's, so zero current reads as +0.12 A. The FPGA already measures
its zeros each time the bridge starts (lesson 15, finding 6). The run
without that zero reading settles a further 121 mA low, as the hand sum
says. **The zero reading is needed on this board, and this is one
reason for it.**

**The rise is quicker and overshoots less than in run.py.** run.py's
loop acted one and a half periods after a reading (a whole period of
waiting, then half of the period the voltage is held for). The FPGA
reads in the middle of a period and applies at the next start, so it
acts one period after. With the same gains, 30 A asked for all at once
reaches 63 % in 132.9 µs (run.py: 145.3 µs) and goes 0.1 % past
(run.py: 2.7 %).

The hand figure for that step is worked period by period: the current
climbs at the full starting rate until the first reading that saw it
move takes effect, then at 83 %, then at 55 %. That gives 139.8 µs. The
4.9 % that is left is the integral part, which the hand sum leaves out:
it pushes a little early, as README.md found. run.py's shorter rule
(the wait plus 0.632 / bandwidth) gives 124.0 µs here and is 7 % off,
because it assumes two periods at the full rate and this loop gets one.

**Paced, the 76 A step takes 406 µs to reach 63 %.** The target is a
ramp of 8 A a period. A loop like this follows a steady ramp
1 / bandwidth behind (159 µs), whatever its delay. By hand 396 µs.

**The loop's gains were worked out for 39 mΩ and the bridge drives
42.2 mΩ.** The last 3 % of a step therefore creeps in over about a
millisecond (the red curve in the first panel). It is slow, not wrong.

### Part 3: top speed, and where a stray 2 A comes from

Top speed is 13,183 rpm on 50.4 V and 9,507 rpm on 36 V. The plain hand
figure (back-EMF equals battery voltage / √3) gives 13,445 and
9,604 rpm. The 2 % and 1 % between them are two effects of holding the
voltage still for a period while the rotor turns 28° (README.md found
the same two). Here both are put into the hand figure, which then
agrees to 0.01 %:

1. Seen from the rotor, the held voltage swings across its aim. Its
   average is sin(x)/x of the full size: 0.990.
2. The swing pushes the d current along a curve inside each period. The
   loop reads in the middle of the period, at the bottom of the curve,
   and holds that reading at zero. The average is then above zero by

       V × ω × T² / (24 × L) = 29.1 V × 9,660 rad/s × (50 µs)² / (24 × 16 µH) = 1.83 A

   The simulation gives 1.85 A while the loop's own readings average
   0.00 A.

**This may be the "about 2 A" that lesson 15 could not explain.** Its
README says the FPGA's figure for the current along the magnets is
about 2 A from the true one at top speed, "and why is not found". The
sum above gives 2.15 A at 15,500 rpm. A reading taken in the middle of
a period is being compared with an average over it. This is not proven:
it needs lesson 15's simulation to print the true d current at the
reading's own moment.

Lesson 15, with the FPGA's own code, dead time, a real battery and a
little load, found 12,900 and 9,250 rpm: 2.2 % and 2.7 % under these.

### Part 4: the slow filter works for current on this board

run.py's README says the earlier board could not use the slow setting
for current, because its shunts carried current only part of the time.
This board's shunts are in the motor wires. The loop holds 76 A on the
slow setting to the same 45 mA.

It also does not overshoot: 0.0 % on either setting at these gains,
where run.py found 10.4 % and 2.7 %. The difference is again the half
period less of delay. **This depends on the gains.** With the gains
doubled and the target not paced, 76 A goes 14.8 % past on the fast
setting and 32.6 % on the slow one, and the trip acts (the comparators
see 87 A and 98 A). Paced at 8 A a period, the doubled gains go 1.3 %
past and stay 2.8 A under the trip. So the pacing in the FPGA is what
makes the choice of gains safe, not the filter. None of these overshoot
figures has a hand calculation.

### Part 5: the bridge switching, and the room under the trip

run.py's inverter gave a smooth average voltage. A real bridge puts
each motor wire on the battery or on ground. With the rotor held and
76 A in winding A, that winding needs only 3.2 V on average. It gets
two thirds of the battery, 33.6 V, for 2.4 µs twice a period, and
nothing between. During each pulse the current jumps, and between
pulses it sinks back:

    swing = (2/3 × 50.4 V − 3.2 V) / 16 µH × 2.4 µs = 4.53 A, peak to peak

The simulation gives 4.53 A. The winding therefore peaks at 78.2 A
while its average is 76 A. The filter rounds the tip a little: the
comparators see 77.76 A.

**Dead time** is the 417 ns in which both switches of a pair are off, so
that they are never on together. In that time the winding's own current
decides where the wire goes, always against what the loop wants. It
costs dead time / period of the battery voltage in each wire, and 4/3
of that along winding A: 0.56 V at 50.4 V. The loop makes it up without
being told to: it asks for 3.766 V where the resistance alone needs
3.207 V. That is 17 % more voltage at standstill, and under 2 % of the
29.1 V available.

**The reading in the middle of the period is the average.** The
converter reads half-way between two pulses (the green lines in the
second panel), where the falling current passes through its average.
The loop holds 75.95 A of average with a 4.5 A swing on top.

**The room under the trip:**

| | Comparators see | Trip | Room |
|---|---|---|---|
| 76 A held, every part at its printed value | 77.76 A | 79.73 A | 1.97 A |
| 76 A held, parts at their worst | 77.96 A | 78.16 A | 0.20 A |
| 76 A held, parts at their worst, winding 80 °C warmer | about 78.6 A | 78.16 A | **none: it trips** (by hand only) |
| 70 A held, parts at their worst | 71.86 A | 78.16 A | 6.29 A |
| 70 A set, motor turning fast (lesson 15 saw 76 A peaks) | 76 A | 78.16 A | 2.2 A |

"Parts at their worst" is counted like this:

- **What cancels.** The shunt's 1 %, the amplifier's 0.2 % and the
  3.3 V rail move the loop's reading and the trip together. Both look
  at the same filtered voltage, and the trip levels are fractions of
  the same rail. A shunt that is 1 % high makes the loop hold 1 % less
  current and the trip act at 1 % less current.
- **What does not.** The three resistors of the trip's divider, if all
  are 1 % off the wrong way, lower the trip by 1.27 A. The comparator's
  offset, 3 mV at most, is 0.30 A. The converter's own errors let the
  loop hold 0.20 A more than it thinks.
- **Assumed:** that the divider's resistors are 1 % parts. circuit.py
  gives their values and no tolerance.

The swing grows with resistance × current. A winding 80 °C warmer has
31 % more resistance (copper, a textbook figure) and peaks about 0.65 A
higher. 76 A makes 338 W of heat in the winding, so it will not stay
cool.

**So: 76 A is the most a board with ordinary parts holds with a cool
motor.** A trip here is safe. The bridge stops; nothing is damaged. It
is a board that stops when it should not. The FPGA's limit after reset
is 70 A, which has room in every row.

## What is proposed

Nothing has to change for the lesson's check to pass. Three things are
worth the owner's decision. None is made here: this lesson may not edit
circuit.py or the FPGA's code.

1. **0.1 % resistors for the trip's divider** (three for each channel,
   six on the board). The trip's lowest level rises from 78.16 A to
   79.30 A and the room at 76 A from 0.20 A to 1.34 A. Cost: six
   resistors of a dearer kind, no new footprint. In
   `board/dual/circuit.py`, in `channel()`:

       R(trip, "10k 0.1%", "+3V3", m("OC_HI_REF"), note="trip thresholds, top")
       R(trip, "18.7k 0.1%", m("OC_HI_REF"), m("OC_LO_REF"), note="trip thresholds, middle")
       R(trip, "10k 0.1%", m("OC_LO_REF"), "GND", note="trip thresholds, bottom")

   Or leave them, and write down that the usable limit is 70 A.
2. **Say "76 A with a cool motor and typical parts" wherever 76 A is
   quoted** (`sim/15_limits/README.md`, `board/features.md`).
3. **Check the 2 A of lesson 15** against the sum in part 3, by printing
   the true d current at the reading's own moment in
   `sim/14_closed_loop`.

Smaller, for the record:

- The loop's sum gain is worked out for 39 mΩ. For the 42.2 mΩ the
  bridge drives it would be 2277 × 42.2 / 39 = 2464 in lesson 14's
  units. It only removes a slow tail.
- The amplifier's output is sure to within 0.2 V of its supply, which is
  +145 A, not the +165 A of the converter's scale. Nothing on this board
  goes there: the trip is at 80 A.

## What this does not cover

- **The FPGA's own code.** The loop here is run.py's two PI controllers
  with the FPGA's timing and pacing. It has no feed-forward, no field
  weakening, no fixed-point arithmetic. Lessons 14 to 16 run the real
  code.
- **The swing at speed.** Part 5 is with the rotor held. With the motor
  turning the pulses are longer and the swing is larger: lesson 15 saw
  76 A peaks with 70 A set. No hand figure for that is given here.
- **Parts of the trip not counted in "at their worst":** the
  comparators' and the latch's delay (a peak that lasts under a
  microsecond may not trip at all), drift with temperature beyond the
  datasheets' limits, noise picked up on the board, and the 100 kΩ that
  keeps the slow capacitor charged (1 % of the fast filter's time).
- **A hot MOSFET.** 2.7 mΩ is the most at 25 °C. It rises with heat and
  adds to the swing in the same way as the winding. Not worked out.
- **The MOSFET's diode** during dead time (0.9 V at 100 A), and the
  shape of real switching edges. Switches here change in no time.
- **The amplifier as more than a gain and one 400 kHz lag.** Its
  rejection of the wire's 50 V jumps is the reason this part was chosen
  and is not modelled. The shunt's own inductance (under 2 nH, Bourns
  CSS2H p1) adds about 4 mV, 0.4 A, to the reading during a pulse and
  nothing where the converter reads.
- **The 3.3 V rail** is exactly 3.3 V here. Its error cancels between
  loop and trip but changes what "76 A" is in real amps, as the shunt's
  1 % does.
- **Phase C.** The loop uses A and B. C is read 5.3 µs later and only
  checked against them; that check is in the FPGA and not here.
- **Two channels at once, and the bus.** The battery is a fixed voltage
  here. The twelve 100 µF capacitors the two bridges share, and what one
  channel's switching does to the other's readings, are lessons 9 and
  15.
- **The motor beyond its equations,** as README.md lists: saturation,
  temperature, cogging, the rotor's inertia (assumed), whether it may
  turn at 13,000 rpm.
- **Everything a built board adds.** Nothing here has been measured.

### December 12 integration check

The simulated end is a counter valley after the last sample. Average
the four complete final valley-to-valley periods including both endpoints.
The earlier time window included part of a fifth period. The low-bus
76 A historical stress point still misses the one-code criterion
(76.034 A versus 75.944 A). Keep the discrepancy visible. This point
does not establish the accuracy of sensing at the 30 and 60 A targets.
