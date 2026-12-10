# Lesson 23: the heat of the whole two-channel board

**What to take away:** the board cannot run at its rated currents without
a heatsink, and nothing in the project says what that heatsink is.

- **Bare, in still air at 40 °C, both channels together hold about 23 A**
  for as long as wanted (14 to 30 A over the range of things assumed).
  That is under the 30 A the board is meant to give all day.
- **With a heatsink pressed on the back, the heatsink decides.** For 30 A
  on both channels all day it must be 2.2 °C/W or better to the air; for
  60 A, 0.68 °C/W; for 70 A, 0.48 °C/W.
- **If the gate driver is set to 0.3 A** (the FPGA code to do so is
  written but not joined up), the board makes about 30 W more at 60 A,
  and those figures become 1.5, 0.46 and 0.31 °C/W.
- **A burst of 70 A from a board at 60 °C** lasts about 6 seconds bare,
  2 to 7 minutes on a poor heatsink, and for ever on one of 0.25 °C/W.
- **The two gate drivers make 3.8 W by themselves**, whatever the motor
  current, because they are fed from the battery and not from 12 V.

Nothing in the circuit was changed. Six things are left OPEN for the
owner; they are under "What it found".

Run it with `python3 sim/23_thermal_dual/run.py` (about a minute). It
exits 1 if any line says FAIL. The Makefile runs every `sim/*/run.py`,
so it is in `make check`.

![the four pictures](thermal_dual.png)

## Words used

- **Junction:** the working silicon inside a MOSFET. The datasheet
  allows 175 °C; our own limit is 125 °C.
- **Thermal resistance,** in °C/W: how many degrees a path warms for
  each watt pushed through it. Smaller is better.
- **Heat store,** in J/°C: how many joules warm a thing by one degree.
  It sets how long warming takes.
- **Tab:** a MOSFET's metal back, soldered to the board.
- **Island:** the patch of copper on the board's back under one MOSFET,
  joined to the tab by 90 small plated holes (**vias**).
- **Heatsink** (or sink): a block of metal pressed on the board's back
  through a soft insulating **pad**. **Sink to air** is the resistance
  from that metal to the air round it.
- **Bare:** no heatsink and no fan. The board loses heat only from its
  two faces to still air.
- **Field weakening:** current that makes no torque but lets the motor
  turn faster (lesson 15). It heats the board like any other current.

## What is new against lesson 06

Lesson 06 follows one MOSFET to a frame that is simply taken to be at
50 °C. That is a fair way to study one part. It cannot say what the
frame's temperature will be, because that depends on all the heat the
board makes. This lesson adds up all of it and lets the sink (or the
bare board) find its own temperature.

## 1. Where the heat is made

Both channels turning, 50.4 V, 20 kHz, on-resistance at its 125 °C
value. Watts for the whole board. "As is" means the gate driver's
reset values, 1 A to switch on and 2 A to switch off.

| Both channels at | MOSFETs (12) | Shunts | Phase copper | Battery copper | Fuse | Bus capacitors | Gate drivers | Logic | Total | Total at 0.3 A gate drive |
|---|---|---|---|---|---|---|---|---|---|---|
| 30 A | 21.3 | 1.4 | 2.1 | 0.7 | 1.2 | 1.1 | 3.8 | 2.5 | **34** | 48 |
| 60 A | 63.2 | 5.4 | 8.4 | 2.8 | 4.9 | 4.4 | 3.8 | 2.5 | **95** | 123 |
| 70 A | 82.4 | 7.4 | 11.5 | 3.8 | 6.6 | 6.0 | 3.8 | 2.5 | **124** | 157 |
| 30 A + 30 A field weakening | 35.8 | 2.7 | 4.2 | 0.7 | 1.2 | 2.2 | 3.8 | 2.5 | **53** | 73 |
| 60 A + 30 A field weakening | 76.5 | 6.7 | 10.5 | 2.8 | 4.9 | 5.5 | 3.8 | 2.5 | **113** | 145 |
| 70 A in all (30 A of it field weakening) | 82.4 | 7.4 | 11.5 | 3.1 | 5.4 | 6.0 | 3.8 | 2.5 | **122** | 155 |

One MOSFET at 60 A makes 5.27 W: 3.94 W conducting, 0.68 W at the
switching edges, 0.26 W of stored charge, 0.38 W in its diode during
the dead time. At 0.3 A gate drive the edges are 3.02 W and the total
7.60 W.

Things worth noticing:

- **Field weakening counts through the winding current alone.** 30 A of
  torque with 30 A of field weakening is 42.4 A in the winding, and the
  board's heat goes from 34 W to 53 W for no more torque.
- **The copper between the MOSFETs and the motor wires makes more heat
  than the shunts:** 8.4 W at 60 A. The figure is from the layout as
  written up in `board/dual/LAYOUT.md` (0.78 mΩ a phase), copied, not
  measured again here.
- **With no current at all the board makes 9.4 W** once the bridges
  switch: 3.2 W of charge in the MOSFETs, 3.8 W in the gate drivers,
  2.5 W of logic.

## 2. The gate drivers' own heat

Each DRV8353 makes the gate voltages itself: a **charge pump** for the
high side and a **linear regulator** for the low side. A linear
regulator turns the whole voltage it drops into heat. TI's own sums
(datasheet page 70, equations 26 to 28):

- Gate current: 3 MOSFETs × 139 nC × 20 kHz = 8.34 mA from each. The
  limit is 25 mA each (page 11), so a third of it is used.
- Charge pump: 8.34 mA × (50.4 + 50.4 V) = 0.84 W.
- Low-side regulator: 8.34 mA × 50.4 V = 0.42 W.
- The chip itself: 13 mA × 50.4 V = 0.66 W.
- **1.92 W each** (1.44 W with typical figures; 2.29 W at the 60.3 V
  trip).

This is because `circuit.py` joins the driver's supply pin (VM) to the
battery. TI calls that "single supply" and warns that it is the hot
arrangement. Fed from the board's 12 V instead ("dual supply", page
76) the same sums give 0.78 W each. That is a change to the circuit and
is only proposed here; see "What it found".

The driver's junction runs 14 °C over the board under it (7.1 °C/W,
page 11). Its limit is 150 °C and its own warning may start at 130 °C
(page 16). So the board under a driver must stay under **114 °C** for
the warning to be sure to stay quiet. With a sink of 2 °C/W that is
what stops the board, before the MOSFETs do.

The three regulators and everything they feed take 2.5 W from the
battery (lesson 17's efficiencies). All of it is counted as heat on
the board. The 12 V regulator runs 32 °C over its surroundings at its
worst load (lesson 17), so the board there must stay under 118 °C.

## 3. With a heatsink

The path under each MOSFET is lesson 06's:

| Step | °C/W | From |
|---|---|---|
| Junction to tab | 0.60 | datasheet page 3, the maximum |
| 90 plated holes, 0.3 mm, 25 µm wall | 2.11 | counted on the board; the wall is assumed |
| Pad, 0.5 mm at 3 W/m/K over 162 mm² | 1.03 | assumed |
| **One MOSFET to the sink** | **3.74** | |

All twelve then share one sink, and the sink has one resistance to the
air. That last figure is the unknown, so results are given for a range:
0.1 °C/W is a finned block with a fan; 2 °C/W is a plain plate in still
air.

Where the hottest junction settles (sink temperature in brackets), air
at 40 °C, gate drive as is, on-resistance following temperature:

| Both channels at | 0.1 °C/W | 0.25 | 0.5 | 1.0 | 2.0 |
|---|---|---|---|---|---|
| 30 A | 49 (43) | 53 (48) | 61 (55) | 78 (72) | 113 (107) |
| 60 A | 64 (48) | 78 (61) | 104 (86) | **171: over** | runs away |
| 70 A | 72 (51) | 91 (69) | **129: over** | **250: over** | runs away |
| 30 A + 30 A field weakening | 54 (45) | 61 (52) | 73 (64) | 101 (91) | **172: over** |
| 60 A + 30 A field weakening | 69 (50) | 87 (66) | 119 (96) | **218: over** | runs away |

"Runs away" means there is no steady temperature: hotter silicon has
more resistance, which makes more heat, and with a poor sink that
never stops. The curve read from the datasheet ends at 175 °C; past it
the figures are a straight line carried on, and mean only "far too
hot".

**The current both channels hold together, for as long as wanted:**

| Sink to air | 0.1 °C/W | 0.25 | 0.5 | 1.0 | 2.0 |
|---|---|---|---|---|---|
| Air 25 °C, as is | 80 A | 80 A | 75 A | 55 A | 37 A |
| Air 40 °C, as is | 80 A | 80 A | 69 A | 50 A | 32 A |
| Air 25 °C, 0.3 A gate drive | 80 A | 80 A | 64 A | 45 A | 28 A |
| Air 40 °C, 0.3 A gate drive | 80 A | 76 A | 58 A | 40 A | 24 A |

80 A is the hardware trip, not a thermal figure. The 2.0 °C/W column is
stopped by the board under the gate driver; the others by the MOSFETs.
These are the MOSFETs' and the drivers' limits only. The fuse and the
bus capacitors stop the board sooner: see "What it found".

## 4. Bare

No sink: the board is a sheet of copper that carries heat sideways and
loses it to still air from both faces. `run.py` solves that on a 1 mm
grid with the parts where `layout.py` puts them.

Two things are assumed, each as a range:

- **How well a face loses heat to still air:** 6 to 14 W/m²/°C,
  convection and radiation together. No source; a usual range.
- **How much of each copper layer is unbroken:** 50 to 100 %. The board
  has 210 µm of copper in four layers.

Heat made in one place warms the board for about 54 mm round it and
little further. The board is 191 mm long, so its far ends hardly help.
Both channels at 30 A (34 W) in 40 °C air:

| | Board under the hottest MOSFET | Its junction |
|---|---|---|
| Worst assumed | 216 °C | 221 °C |
| Middle (10 W/m²/°C, 70 %) | 150 °C | **155 °C: over** |
| Best assumed | 118 °C | 123 °C |

Seen from the MOSFETs the bare board is 2.3 to 5.2 °C/W to the air
(middle 3.2). Infineon's own figure for this MOSFET on 6 cm² of copper
in still air, 40 °C/W (page 3), gives 3.3 °C/W for twelve of them. The
two agree on the size of it.

**What the bare board can do,** both channels together, for as long as
wanted:

| | Worst assumed | Middle | Best assumed |
|---|---|---|---|
| Air 25 °C, as is | 17 A | 27 A | 34 A |
| Air 40 °C, as is | 14 A | 23 A | 30 A |
| Air 25 °C, 0.3 A gate drive | 11 A | 19 A | 25 A |
| Air 40 °C, 0.3 A gate drive | 8 A | 16 A | 22 A |

## 5. How long 70 A may last

Everything starts at 60 °C, the air is at 40 °C, and 70 A starts on
both channels. Time until a junction reaches 125 °C:

| | 0.1 °C/W | 0.25 | 0.5 | 1.0 | 2.0 | Bare |
|---|---|---|---|---|---|---|
| Turning, as is | for ever | for ever | 416 s | 146 s | 117 s | 5 to 7 s |
| Held still, as is | for ever | for ever | 53 s | 39 s | 34 s | not worked |
| Turning, 0.3 A gate drive | for ever | for ever | 109 s | 77 s | 67 s | 3 to 4 s |
| Held still, 0.3 A gate drive | **4 s** | **4 s** | **4 s** | **4 s** | **3 s** | not worked |

- "Held still" is the rotor stopped at the angle where one winding
  carries all 70 A, with lesson 15's motor. One MOSFET then makes
  14.9 W (23.5 W at 0.3 A gate drive).
- **The last row is the one to notice.** At 0.3 A gate drive, 23.5 W
  through 3.74 °C/W is 88 °C over the sink. From 60 °C that passes
  125 °C in four seconds on any sink at all.
- The times with a sink scale with the sink's heat store, taken as
  281 J/°C (an aluminium plate the size of the board, 5 mm thick). It
  is an example. Half the metal gives half the time.
- The bare times are short because the board under a MOSFET holds very
  little heat. They are on the safe side: the MOSFET's own body is
  given no heat store there.

## What is checked

32 lines pass. Every simulated figure has a hand figure beside it, and
the script fails if they differ by more than the tolerance on the line.

| Part | Hand | Simulation | Tolerance | Gap found |
|---|---|---|---|---|
| 0. The board's figures | what the lesson expects | read from `circuit.py`, `dual_top.v`, `layout.py` | exact | |
| 1. Heat in one MOSFET | a formula | one PWM period in 1 ns steps, at 360 angles of a turn | 0.5 % | 0.11 % |
| 2. Drivers, logic, the rest | typed out in full | the script's functions | 0.05 W | |
| 3. Steady temperature with a sink | air + total watts × sink + one MOSFET's watts × 3.74 | 37 heat stores stepped through time with numpy until they stop moving | 0.1 % | 0.00 % |
| 3. On-resistance following temperature | one line of arithmetic repeated until it stops moving | the same network, heat recomputed at every step | 0.5 % | 0.00 % |
| 4. The sheet solver | 30 W spread evenly: watts ÷ (2 × h × area) | the grid | 1 % | 0.00 % |
| 4. The sheet solver | a cooling fin heated at one end, the textbook formula | the grid | 2 % | 0.93 % |
| 4. The sheet solver in time | one store, one resistance: 63.2 % after one time constant | the grid, stepped | 1 % | 0.03 % |
| 4. The bare board against the datasheet | Infineon's 40 °C/W ÷ 12 | the grid's range | must lie within 1 °C/W of it | |
| 5. Time to 125 °C | one store through one resistance, solved for the time | the network, stepped | 2 % | 0.43 % |
| 5. Bare time | a bound: the whole board warming evenly, losing nothing | the grid, stepped | must be shorter | |
| 6. Sink needed for 60 A | (125 − air − watts × 3.74) ÷ total watts | found by halving a range | 1 % | 0.00 % |

What each is worth:

- **Parts 1 to 3 and 6 test the sums, not the parts.** Both sides use
  the same datasheet figures and the same assumed path. They catch a
  wrong share, a dead time counted twice, a network joined up wrongly.
  A wrong figure copied from a datasheet passes on both sides.
- **The fin gap, 0.93 %,** is the grid: the heat is put into the first
  millimetre, not on the edge itself.
- **The time check** first failed by 7 to 27 %. The hand formula had
  left out the small heat stores under the MOSFETs. They add 5 % to the
  sink's store, they take joules to fill, and the junction follows the
  sink 3.2 s late because of them. With those three in the formula the
  gap is under 0.5 %. It is checked only for times over 30 s.
- **Four faults were planted to see the checks bite:** half the holes'
  resistance doubled, the edge heat doubled, one face of the board
  losing nothing, the sink's store cut by a fifth. Each made 5 to 12
  lines fail. (Done by hand on a copy; not part of `run.py`.)

## What it found

No line fails. Six say OPEN: a shortfall that is measured and written
down, which the script cannot settle.

1. **No heatsink, pad, fan or frame is specified anywhere.** The pad's
   0.5 mm and 3 W/m/K, the frame, and every sink-to-air figure are
   assumptions. Bare, the board does not reach its own 30 A.
2. **Nothing acts on temperature.** The board has a thermistor beside
   each channel's MOSFETs; the FPGA does not read them yet. Every limit
   here is kept only by whoever sets the current.
3. **The gate drive setting.** Lesson 08 asks for 0.3 A, to keep voltage
   spikes down. `drv8353_cfg.v` is written to set it. Joined up, it
   raises the heat at 60 A from 95 W to 123 W, the sink needed from 0.68
   to 0.46 °C/W, and makes 70 A held still a four-second matter.
   Lesson 06's `dual.py` found the same for one MOSFET. It needs
   deciding with heat in view; a middle setting may serve both.
4. **The bus capacitors** are inside their all-day ripple rating
   (2.98 A each) only up to 36 A of phase current, on lesson 09's
   figures: 4.95 A each at 60 A. Lesson 09 passed 60 A "for 2 s only".
   Whether two channels on one bus add or cancel is not worked out.
5. **The fuse** is sure of 83 A on a warm board; two channels at 60 A at
   their corner speed take 95 A. Already OPEN in `board/dual/check.py`.
   At 95 A it makes 5 W in a part 12 × 4.5 mm.
6. **The shunts' 6 W rating is for terminals at 70 °C.** With any sink
   worse than about 0.3 °C/W the board is past 70 °C at 60 A. They make
   0.9 to 1.2 W, a fifth of the rating. Bourns's curve for hotter
   terminals is a drawing and was not read.

One change to the circuit is **proposed, not made** (it is the owner's
to decide): feed each gate driver's VM pin from the 12 V rail and leave
VDRAIN on the battery. By TI's sums that takes each driver from 1.92 W
to 0.78 W. Two things must be settled first. The gate voltages are
lower on 12 V: the high side 10 V typical and 7.5 V at least, the low
side 10.5 V typical and 9 V at least (page 13). The MOSFET's 2.7 mΩ is
promised at 10 V; at 6 V it is 3.5 mΩ at most (MOSFET page 4). So the
MOSFETs would conduct a little worse, by an amount the datasheets do
not pin down. And the 12 V regulator would have to give about 76 mA
more (TI's sums), when lesson 17 found it is the rail with least to
spare. A regulator of 15 V would keep the full gate voltage.

## What this asks of the layout

Numbers a check can test:

- **a.** Under each of the 12 tabs: at least 90 plated holes of 0.3 mm
  with a 25 µm wall (2.11 °C/W). Half the holes, or half the wall, is
  4.22 °C/W. `sim/06_heat_path/dual.py` counts them on the board.
- **b.** On the back under each MOSFET: at least 162 mm² of copper on
  its tab's net, flat, with no part, hole or printing on it, for the
  pad to press on.
- **c.** The pad: thickness ÷ conductivity at most 1.67 °C·cm²/W
  (0.5 mm at 3 W/m/K), and it must insulate the battery voltage. The
  islands are at battery and phase voltage.
- **d.** The twelve islands in one plane, nothing taller on the back
  inside the sink's outline, and screws near the two MOSFET blocks to
  press the board flat.
- **e.** The sink, to the air: 2.18 °C/W for 30 A on both channels all
  day, 0.68 for 60 A, 0.48 for 70 A (air 40 °C, gate drive as is). At
  0.3 A gate drive: 1.53, 0.46, 0.31.
- **f.** The board under each gate driver under 114 °C and under the
  12 V regulator under 118 °C. Keep both off the MOSFETs' islands, and
  give the driver's centre pad its own holes to the ground layers.
- **g.** If the board is ever to be used bare: unbroken copper matters.
  Going from half to whole copper in each layer is worth about 20 °C at
  30 A.

## What this does not cover

- **Nothing here is measured.** The hole plating, the pad, the air, the
  copper's cover and every heat store are assumed. A built board with a
  thermocouple would replace all of it.
- **The sink is one piece of metal at one temperature.** A real one is
  hotter under the MOSFETs than at its edges.
- **All the other parts' heat is put into the sink.** That is the safe
  side for the MOSFETs. Some of it would leave from the front of the
  board instead.
- **With a sink, each MOSFET is given its own 162 mm² of pad and no
  more,** and the board between them carries nothing sideways.
- **Bare, the junction is put at (its watts × 2.71 °C/W) over the board
  under it.** The holes are counted in full although the front copper
  also spreads heat; a little pessimistic.
- **Bare and held still** is not worked.
- **Moving air.** A fan changes the bare figures a great deal. None is
  specified, so none is modelled.
- **The battery's current is taken at the corner speed,** where it is
  largest (lesson 15: 47 A a channel at 60 A). At lower speeds the fuse
  and battery copper make less.
- **The switching heat is an estimate from charge figures,** as in
  lesson 06's `dual.py`, with the same limits: no stray inductance, the
  diode's stored charge at the datasheet's slow test edge.
- **The gate drivers' heat uses the datasheet's gate charge to 10 V.**
  The driver takes the gates to about 11 V, a little more charge.
- **The bus capacitors' and the regulators' figures are lessons 09's
  and 17's,** copied. Neither lesson was run again.
- **The copper's resistance is `LAYOUT.md`'s as written on
  2026-12-10,** copied. The board file is still being routed.
- **The module's own heat** beyond its share of the 2.5 W of logic.
- **Short bursts under a few seconds.** The MOSFET has no heat store of
  its own in the network. Lesson 06's `dual.py` brackets those.
- **The motor.** At 70 A held still lesson 15's motor makes about 290 W
  itself.

## Where the figures come from

- **Infineon IPB027N10N5,** Final Data Sheet Rev. 2.4, 2017-07-11:
  on-resistance 2.7 mΩ at most (page 4, table 4); junction to case
  0.6 °C/W at most, 40 °C/W to still air on 6 cm² of copper, 175 °C
  (page 3, tables 2 and 3, note 3); gate charge 112 nC typical and
  139 nC at most, switching charge 36 nC, gate-to-drain charge 23 and
  34 nC, output charge 189 nC at most (page 4, table 6); diode 1.2 V
  and 332 nC at most (page 5, table 7); on-resistance against
  temperature (page 8, diagram 9, as lesson 06 read it off the page).
- **TI DRV8353,** SLVSDY6A: gate drive 1 A and 2 A after reset (pages
  60 and 61); its own current 13 mA at most (page 12); 25 mA average
  gate current (page 11); junction to board 7.1 °C/W for the 48-pin
  package, junction 150 °C (page 11); warning from 130 °C (page 16);
  gate current needed (page 68, equation 11); heat (page 70, equations
  26 to 28; page 76 for 12 V); gate voltages against the supply
  (page 13, VGSH and VGSL).
- **Bel Fuse 0ACH,** Rev. Apr 2023, row 0ACH-K100: 0.29 mΩ cold, 55 mV
  at 100 A (page 2). The 55 mV figure is used: 0.55 mΩ.
- **Bourns CSS2H-2512,** REV. 01/26: 6 W with terminals at 70 °C
  (page 1).
- **Lessons:** 06 (the path, the charges), 09 (capacitor ripple and
  rating), 15 (the currents, the motor's 39 mΩ, battery current), 17
  (regulator efficiencies and the 32 °C).
- **The board:** `board/dual/circuit.py`, `board/dual/layout.py`,
  `board/dual/LAYOUT.md`, `fpga/dual/rtl/dual_top.v`,
  `fpga/dual/rtl/drv8353_cfg.v`.
- **Assumed, with no source:** air at 40 °C; hole plating 25 µm; pad
  0.5 mm at 3 W/m/K; 162 mm² of island per MOSFET; 6 to 14 W/m²/°C to
  still air; 50 to 100 % copper cover; 2 MJ/m³/°C for the package and
  the board; the sink's 281 J/°C.
