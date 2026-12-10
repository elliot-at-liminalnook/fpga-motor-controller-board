# Lesson 06 on the two-channel board

**What to take away:** the lesson's claim still holds. With the frame at
50 °C, 60 A never takes a MOSFET past our 125 °C limit on the two-channel
board, however long it lasts. And the question lesson 15 left open has an
answer: **76 A may also last as long as wanted with lesson 15's motor, but
only just, and only on a frame that stays under 60 °C.** Held still, the
hottest MOSFET settles at 112 to 115 °C.

That is 10 °C of margin, and it rests on the same unmeasured figures as
the lesson (hole plating, the pad, the frame). Any one of them, halved or
doubled, uses the margin up. **Nothing on the board acts if it is used
up:** the FPGA does not read the board's thermistors yet.

Nothing in the circuit needs changing for this lesson. Six things are
left OPEN for the owner; they are listed under "What it found".

Run it with `python3 sim/06_heat_path/dual.py` (about ten seconds). It
exits 1 if any line says FAIL. `make check` runs it (the Makefile
runs every `sim/*/dual.py` since 2026-12-10).

![76 A held still](dual_heat_path.png)

## Words used

- **Junction:** the working silicon inside a MOSFET, the part whose
  temperature is limited. The datasheet allows 175 °C; our own limit is
  125 °C.
- **Leg** (or half-bridge): the pair of MOSFETs that drives one motor
  wire. The high side joins the wire to the battery's +, the low side to
  its −.
- **Share:** the part of each PWM period one MOSFET of the pair conducts.
- **Dead time:** the pause with both MOSFETs off between one switching
  off and the other on, 417 ns here. The current then runs through the
  **body diode** inside the MOSFET, which drops about a volt and makes
  more heat than the switch does.
- **Hard-switched:** the MOSFET of a pair that switches with the whole
  battery voltage across it and the current in it. Its partner only takes
  over current that is already flowing. Which is which depends on the
  direction of the current.
- **Gate drive current:** how hard the driver chip pushes the MOSFET's
  gate. More current switches faster and wastes less heat at each edge.

## What is the same as the lesson, and what is new

The heat path is the lesson's: junction, tab, plated holes, copper on the
back, a soft insulating pad, the frame. `dual.py` measures it on the
board file as laid out: 90 holes of 0.3 mm under every one of the twelve
tabs, and at least 233 mm² (high side) and 171 mm² (low side) of filled
back copper for each MOSFET. It counts 162 mm² against the pad, the old
board's figure, and no more. The path is 3.74 °C/W, as `run.py` has it.
(The 3.54 in the lesson's README is the earlier MOSFET's.)

Five things are new:

1. **The currents.** 70 A is the FPGA's own limit on a winding after
   reset (register 32). 76 A is the most the board holds (lesson 15).
   The hardware trips at 80 A.
2. **More of the heat is counted.** `run.py` counts conduction and a
   little switching. `dual.py` adds the body diode during the dead time,
   the charge the diode stores, and the output charge.
3. **The gate drive as it really is.** The FPGA never writes to the gate
   driver (`dual_top.v` holds its chip select high), so the driver runs
   on its reset values: 1 A turning on, 2 A turning off (DRV8353 pages
   60 and 61). `run.py` assumes 0.3 A, the figure lesson 08 recommends.
4. **How a pair shares the heat when the motor is held still** is worked
   out, not assumed. It depends on the motor's resistance: the loaded
   winding's MOSFET conducts for 0.5 + 0.75 × current × resistance ÷
   battery voltage of each period. For lesson 15's motor (39 mΩ) at 76 A
   that is 0.55. The lesson's "one MOSFET takes it all" (a share of 1) is
   kept as a bound.
5. **Two chains, not one,** so a time is given as a bracket. The lesson
   found its own chain too slow for short bursts, because it puts the
   whole package's heat store at the junction. The second chain puts
   that store at the tab, which is too fast. The real part lies between.

## Results

Frame at 50 °C, battery at 50.4 V. Steady junction temperature of the
hottest MOSFET, on-resistance fixed at its 125 °C value:

| Current | Motor turning | Held still, lesson 15's motor | Held still, one MOSFET takes it all |
|---|---|---|---|
| 30 A (all day) | 57 °C | 64 °C | 71 °C |
| 60 A (the lesson's claim) | 70 °C | 92 °C | **120 °C** |
| 70 A (the FPGA's limit) | 76 °C | 106 °C | 143 °C: over |
| 76 A (the most held) | 80 °C | **115 °C** | 158 °C: over |

The lesson's own figures for 60 A were 71, 80 and 110 °C. The middle and
last are higher here because of the heat now counted.

What 76 A needs and how long the bound takes:

| Question | Answer |
|---|---|
| Heat in the hottest MOSFET at 76 A held still | 17.4 W: 14.2 W conducting, 2.7 W at the edges, 0.5 W of stored charge. Its partner: 12.7 W |
| The hottest the frame may be for 76 A held still | 60 °C (69 °C for 70 A) |
| The same with the on-resistance following temperature | 112 °C, not 115 |
| A winding's resistance (wire included) at which 76 A held still reaches 125 °C | 131 mΩ on a full battery, 115 mΩ at 36 V |
| Bound, one MOSFET taking it all at 76 A: time to 125 °C from turning at 30 A | 2.8 to 3.8 s |
| The same, on-resistance following temperature (not checked by hand) | 125 °C after 3.3 to 4.6 s; the datasheet's 175 °C after 10 to 14 s; settles at 198 °C |
| 76 A held still, lesson 15's motor, frame at 100 °C: time to 125 °C | 0.6 to 1.3 s |
| Heat into the frame, both channels at 76 A | about 105 W (MOSFETs 96 W, shunts 9 W). At 60 A: 69 W. At 30 A: 23 W |
| The loaded shunt at 76 A held still | 2.9 W of the 6 W it is rated for with its terminals at 70 °C |

## What is checked

42 lines pass. Every simulated figure has a hand figure beside it, and the
script fails if they differ by more than the tolerance on the line.

| Part | Hand | Simulation | Tolerance |
|---|---|---|---|
| 0. The board's figures | what the lesson expects (12 MOSFETs of this type, 0.5 mΩ, 20 kHz, 417 ns, 90 holes) | read from `circuit.py`, `dual_top.v` and the board file | exact |
| 1. Heat in one MOSFET | a formula | one PWM period laid out in 5 ns steps as the FPGA's dead-time rule makes it, added up; for a turning motor, 3600 angles of one turn | 0.5 % |
| 2. Steady temperature, twelve cases | frame + watts × 3.74 °C/W | the three-store chain stepped for 300 s | 0.1 % |
| 3. The claim | each steady figure against 125 °C | | |
| 4b, 4c. Time to 125 °C | two stores solved by formula | three stores, stepped; both chains | 3 % |
| 4d. On-resistance following temperature | a fixed point solved by formula | the chain with the heat recomputed from the junction's temperature at every step | 0.5 % |
| 5. Gate drive at 0.3 A | the same sums | the chain | 0.1 % |

What each is worth:

- **Parts 1, 2 and 5 test the sums, not the parts.** Both sides use the
  same datasheet figures and the same assumed path. They would catch a
  wrong share, a dead time counted twice, or a chain joined up wrongly.
- **Parts 4b to 4d are independent methods:** a formula against stepping
  through time. The formula leaves out the back copper's small heat
  store, which is why the tolerance is 3 %; the gap found is under 0.5 %.
- **Why the on-resistance is fixed at 1.65 times** for the question "is
  125 °C passed?": 1.65 is its value at exactly 125 °C. If the answer
  with 1.65 is under 125 °C, the true junction is cooler still. If it is
  over, the true junction is hotter still. Part 4d shows both.

## What it found

No line fails. Six lines say OPEN. An OPEN line is a shortfall that is
measured and written down, which the script cannot settle. It is never
printed as a pass.

1. **Nothing stops a MOSFET overheating.** The board has a thermistor
   beside each channel's MOSFETs, and `dual_top.v` says the temperature
   readings are "not here yet". Until the FPGA reads them and cuts the
   current back, every figure above depends on the frame staying cool
   and the pad being as good as assumed. This is the one to act on. It
   is a change to the FPGA's code, not to the circuit.
2. **The frame is assumed to stay at 50 °C.** With both channels at 76 A
   it takes in about 105 W, and 76 A held still needs it under 60 °C.
   What frame does that is not worked out anywhere.
3. **A motor with more resistance moves the heat onto one MOSFET.** Above
   about 131 mΩ a winding (115 mΩ on a low battery), 76 A held still
   passes 125 °C on a 50 °C frame. Lesson 15's motor is 39 mΩ. Such a
   motor would itself be making well over a kilowatt of heat, so this is
   a limit to know about, not a likely day.
4. **70 A and 76 A with one MOSFET taking it all** settle at 143 and
   158 °C, over our limit. That is the bound of finding 3, not a case
   lesson 15's motor can reach.
5. **At 76 A the bound passes the datasheet's own 175 °C** when the
   on-resistance follows temperature, after 10 to 14 s. Hotter silicon
   has more resistance, which makes more heat. The curve read off the
   datasheet ends at 175 °C; past it the line is carried on straight.
6. **Lesson 08's gate drive setting and this lesson pull opposite ways.**
   Lesson 08 recommends 0.3 A, to keep the bump on the off gate small and
   voltage spikes down. At 0.3 A the edges last 157 ns each, not 47 and
   24 ns, and the switching heat at 76 A goes from 3.2 W to 12.5 W. 76 A
   held still then settles at **150 °C, not 115**, and 60 A at 120 °C,
   not 92. As the board is now (reset values) the heat is fine, and what
   lesson 08 warned of at 1 A is not tested here. The setting needs
   deciding with both lessons in view.

The sensitivity table (part 7, not checked against anything) shows which
guess matters most for 76 A held still with lesson 15's motor, 115 °C as
assumed:

| Changed | Result |
|---|---|
| Hole plating 12.5 µm, half the assumed | **148 °C** |
| Pad twice as thick, or half as conductive | **133 °C** |
| Frame at 75 °C | **140 °C** |
| Frame at 100 °C | **165 °C** |
| Hole plating 50 µm | 98 °C |
| Pad half as thick, or twice as conductive | 106 °C |
| All the back copper counted (233 mm²) | 110 °C |
| Battery at the 60.3 V trip | 117 °C |
| Battery at 36 V | 113 °C |

## What this does not cover

- **Nothing here is measured,** as in the lesson. Plating, pad, heat
  stores and frame temperature are assumed. A built board with a
  thermocouple would replace all of it.
- **The switching heat is an estimate from charge figures.** It takes
  the gate charge while half on as 47 nC: the typical 36 nC plus the
  11 nC by which the maximum of one part of it exceeds the typical. The
  datasheet gives no maximum for the whole. It takes the driver's 1 A and
  2 A as delivered. At these speeds the copper's stray inductance shapes
  the edge, and no model of that is here. The diode's stored charge is
  the datasheet's maximum at 100 A/µs; the real edge is much faster,
  which stores more. Lesson 08 simulates edges; it has not been redone
  for 1 A and 2 A.
- **The dead time is taken as the FPGA's 417 ns.** The driver adds 100 to
  200 ns of its own in one direction of current (DRV8353 page 37), and
  the MOSFET's own delays shift it. About 0.4 W in the partner MOSFET,
  not the hottest one.
- **The diode's voltage is its maximum at 25 °C,** 1.2 V. It falls as
  the part warms, so this overstates.
- **Neighbours.** Twelve MOSFETs and six shunts heat one board. Each is
  modelled alone. The three high-side MOSFETs of a channel share one
  island on the back; each is given its own 162 mm² of it.
- **The frame warming,** and whether the back of the board is really
  pressed flat on it through a pad. The back copper is at battery
  voltage, so the pad must insulate.
- **Slow turning.** "Turning" means fast enough for a MOSFET's three
  seconds of heat store to smooth the sine wave: several electrical
  turns a second. Slower than that, the answer lies between "turning"
  and "held still".
- **The angle where two windings share the current.** Lesson 15 found
  the trip lets 89.6 A through there. Not worked here.
- **The shunt's own temperature.** Its 6 W holds with its terminals at
  70 °C; what they reach on this board is not worked out.
- **Short bursts under about 0.1 s.** Neither chain has the silicon's own
  small store. The bracket covers this for the times given, all over
  half a second.
- **The motor.** At 76 A held still lesson 15's motor makes about 340 W
  itself. That is the motor's limit, not this lesson's.
- **The board file moves while the layout is being routed.** The script
  measures whatever is there when it runs. If the holes or the copper
  are missing it says FAIL and uses the layout's intended figures.

## Where the figures come from

- **Infineon IPB027N10N5,** Final Data Sheet Rev. 2.4, 2017-07-11:
  on-resistance 2.7 mΩ at most (page 4, table 4); junction to case
  0.6 °C/W at most, and 175 °C (page 3, tables 2 and 3); switching
  charge 36 nC typical, gate-to-drain charge 23 nC typical and 34 nC at
  most, output charge 189 nC at most (page 4, table 6); diode 1.2 V at
  most and stored charge 332 nC at most (page 5, table 7);
  on-resistance against temperature (page 8, diagram 9, the "max" line,
  as `run.py` read it off the drawn page); package sizes (page 10).
- **TI DRV8353,** SLVSDY6A: gate drive currents after reset, 1111b for
  both, which is 1000 mA on and 2000 mA off (pages 60 and 61, tables 15
  and 16; the currents on pages 13 and 14); the extra dead time (page
  37).
- **Bourns CSS2H-2512,** REV. 01/26: 6 W for the 0.5 mΩ part with its
  terminals at 70 °C (page 1).
- **The board:** `board/dual/circuit.py` (parts, battery and trip
  voltages), `board/dual/layout.py` and the board file it writes (holes,
  copper, thickness), `fpga/dual/rtl/dual_top.v` (PWM period, dead time,
  gate driver left alone), `sim/15_limits` (the motor's 39 mΩ, 76 A).
- **Assumed, with no source:** hole plating 25 µm, pad 0.5 mm at
  3 W/m/K, frame 50 °C, 2 MJ/m³/°C for the package and the board, and
  that no more than 162 mm² of back copper works against the pad.
