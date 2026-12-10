# Lesson 02 on the two-channel board: the gate drive is strong enough, and at the moment too strong

**Take away:** lesson 02's claim holds on this board. The gate driver gives the gates
enough current that switching makes about 1.9 W in a MOSFET that is carrying 76 A,
against about 26 W for simply carrying it. **But the driver is running at the settings it
wakes with, its strongest (1000 mA in, 2000 mA out), because the FPGA never writes to
it.** At those settings two rules that lesson 08 set are broken, so `dual.py` fails:

1. The MOSFET that should stay off has its gate lifted by up to 1.80 V at each edge. A
   hot, worst-case part may start to conduct at about 1.55 V.
2. With the 10 nH of stray inductance that lessons 08 and 09 assume, turning off 80 A
   puts 197 V across a 100 V MOSFET.

The circuit needs no change. The FPGA needs to write two registers of each driver
(below). That has a price in heat, which is this lesson's own subject: at lesson 08's
300 mA the switching heat is 8.2 W, not 1.9 W.

`python3 dual.py` runs it (about 3 seconds) and exits 1 while the two rules are broken.

![the two gate currents side by side](dual_gate_drive.png)

## Words used

- **Gate, threshold, plateau:** as in lesson 02 (`README.md`). The plateau is the flat
  step in the gate voltage while the voltage across the MOSFET swings.
- **Gate driver:** the chip between the FPGA and the gates. Here a TI DRV8353RS, one for
  each motor.
- **IDRIVEP, IDRIVEN:** this driver does not use a gate resistor, as lesson 02's did. It
  pushes a chosen current into the gate (IDRIVEP) and pulls a chosen current out
  (IDRIVEN). Sixteen choices each. So every time in this lesson is a charge divided by a
  current.
- **Reset values:** the settings a chip has when it wakes, until something writes others.
- **Phase node:** the point between the two MOSFETs of a pair, where the motor wire joins.
- **Dead time:** the wait with both MOSFETs of a pair off, between one going off and the
  other on. The FPGA makes 417 ns.
- **Stray inductance:** any length of copper resists a change of current. The faster the
  current is made to stop, the larger the voltage it makes.
- **Avalanche:** above its rated voltage a MOSFET conducts whether told to or not, and
  the energy becomes heat inside it.

Documents: **DRV** is TI's DRV8353RS data sheet, SLVSDY6A. **FET** is Infineon's
IPB027N10N5 data sheet, Rev. 2.4. Page numbers are PDF pages. Both files are in
`docs/datasheets` and were already logged; nothing was downloaded.

## What was read from the board

`dual.py` reads these when it runs, so the lesson follows the board:

| From | What | Found |
|---|---|---|
| `board/dual/circuit.py` | bridge MOSFETs and gate drivers | 12 x IPB027N10N5, 2 x DRV8353RS |
| | what is on each of the 12 gate wires | one driver pin and one gate, nothing else: no gate resistor |
| | the drivers' gate supply capacitors | 1 µF 16 V on VCP and VGLS, as DRV p67 asks |
| | battery and bus trip | 50.4 V, 60.3 V (36 V flat battery is lesson 15's figure) |
| `fpga/dual/rtl/dual_top.v` | PWM | 36 MHz / (2 x 900) = 20 kHz, dead time 15 clocks = 417 ns |
| | does the FPGA write the driver's settings? | **no**: `assign cs_drv_n = 2'b11;` holds both chip selects high |

So each driver runs at its reset values (DRV p60 table 15, p61 table 16, p62 table 17):
IDRIVEP 1000 mA, IDRIVEN 2000 mA, TDRIVE 4000 ns, its own dead time 100 ns. Lesson 08
advised 300 mA, 300 mA and 2000 ns for this MOSFET.

The two channels share only the bus. Each has its own driver and its own gate supplies,
so nothing in this lesson is halved by there being two.

## The model

Lesson 02's MOSFET of three visible pieces, with this part's values (FET p4, p5):

| Piece | Value | From |
|---|---|---|
| Threshold | 3.0 V | typical, table 4 |
| Channel strength | 78.1 A/V² | so that it carries 100 A at the 4.6 V plateau, table 6 |
| Gate to source | 7867 pF | input capacitance less reverse transfer capacitance, table 5 |
| Gate to drain | 460 pF | gate-to-drain charge, 23 nC, spread over its 50 V test voltage |
| Drain to source | 2380 pF | output charge, 142 nC, over 50 V, less the 460 pF |
| Resistance inside the gate | 1.2 Ω | typical (1.8 Ω at most), table 4 |
| Body diode | 0.92 V at 100 A | table 7, with no stored charge |

The circuit is one pair of MOSFETs with the motor's current leaving the phase node. The
high-side MOSFET turns on, then off. The low-side one is held off by the driver's 2 A
pull-down (DRV p14, p37). `dual_gate_drive.cir` is the netlist of the first run, written
by `dual.py`.

## Results

At 50.4 V and 76 A, the most a channel holds (lesson 15). Tolerance 10 %, 15 % for the bump.

| | As the board is (1000 / 2000 mA): sim | hand | Lesson 08's advice (300 / 300 mA): sim | hand |
|---|---|---|---|---|
| Plateau voltage | 4.50 V | 4.50 V | 4.43 V | 4.43 V |
| Voltage falls in (turn-on) | 23.6 ns | 23.6 ns | 78.7 ns | 78.7 ns |
| Voltage rises in (turn-off) | 12.1 ns | 11.8 ns | 78.7 ns | 78.7 ns |
| Turn-on energy | 72.4 µJ | 71.5 µJ | 216.3 µJ | 214.1 µJ |
| Turn-off energy | 20.3 µJ | 20.6 µJ | 194.3 µJ | 193.6 µJ |
| Bump on the gate held off | 1.10 V | 1.20 V | 0.37 V | 0.36 V |

All agree within 2.3 %, the bump within 8.7 %.

**The hand sum, for the turn-on as the board is:**

    voltage swings in   460 pF x 51.3 V / 1 A              = 23.6 ns
    meanwhile the phase node's own 5.22 nF takes
                        5.22 nF x 51.3 V / 23.6 ns          = 11.3 A, so the channel carries 87.3 A
    plateau             3.0 + sqrt(2 x 87.3 / 78.1)         = 4.50 V
    current rises in    8.33 nF x 1.50 V / 1 A              = 12.5 ns
    energy              51.3 V x (87.3 A x 12.5 ns / 3 + 76 A x 23.6 ns / 2)
                        + 6.9 µJ held by the phase node     = 71.5 µJ

Three things differ from lesson 02's sum. The gate gets a current, not a resistor, so
times are charge over current. The current rises as a square, so its average is a third
of its end value, not half. And the phase node is itself a capacitor (5.22 nF: both
MOSFETs' drain-to-source capacitance and the other one's gate-to-drain): its 6.9 µJ is
added at turn-on and comes off at turn-off. 51.3 V is the 50.4 V bus plus the diode's
0.92 V.

**Heat in the MOSFET that switches, at 20 kHz and 76 A at every edge** (a clamped rotor,
the worst case), by hand, with the 50.4 V column also simulated (1.85 W and 8.21 W):

| Gate current in / out | 36 V | 50.4 V | 60.3 V |
|---|---|---|---|
| 1000 / 2000 mA, as the board is | 1.05 W | 1.84 W | 2.52 W |
| 300 / 300 mA, lesson 08's advice | 4.63 W | 8.15 W | 11.14 W |
| 50 / 100 mA, the driver's weakest | 20.8 W | 36.7 W | 50.1 W |

For comparison, carrying 76 A makes 76² x 2.7 mΩ x 1.65 (hot) = 25.7 W, shared by the
pair. Not in the simulation, by hand: the other MOSFET's diode during both dead times,
0.92 V x 76 A x 2 x 417 ns x 20 kHz = 1.17 W; and that diode's stored charge, 0.17 to
0.33 W (FET p5, a figure given at a far slower edge than ours).

**Can the driver keep it up** (hand only, DRV's method):

| Check | Figure | Limit |
|---|---|---|
| Gate supply current, 3 x 165 nC x 20 kHz (DRV p68 eq. 12) | 9.9 mA | 25 mA (DRV p13) |
| Largest gate filled, 165 nC / 1 A | 165 ns | TDRIVE 4000 ns (DRV p37) |
| Gate emptied to threshold at 2 A | 70 ns | dead time 417 ns |
| Driver's supply pin | 36 to 60.3 V | 9 to 75 V, and over 15 V for full gate voltage (DRV p11, p13) |

## What it found

### 1. Nothing writes the driver's settings, so it runs at full strength

This was known as a gap ("NOT HERE YET" in `dual_top.v`). What was not written down is
what it costs. Two rules of lesson 08 fail.

**The bump.** When the phase node rises, current is pushed into the gate of the MOSFET
that is off. The driver holds that gate down, but cannot remove the voltage across the
resistance inside the MOSFET's own gate: (gate current of the one switching) x (that
resistance).

    1 A x 1.8 Ω (FET's most) = 1.80 V

Cold, the least threshold is 2.2 V (FET p4): 0.40 V to spare. At 125 °C, this project's
limit, the typical threshold has fallen from 3.0 to 2.12 V (FET p8 diagram 10), so the
least is about 2.2 x 2.12 / 3.0 = 1.55 V. That scaling is lesson 08's assumption; FET has
no curve for the least. 1.80 V is over it. The largest setting that stays under is
850 mA. At 300 mA the bump is 0.54 V.

**The spike.** At turn-off the current in the copper between the bus capacitors and the
MOSFET has to stop. With 10 nH assumed, 60.3 V on the bus and 80 A (the two trip levels):

| IDRIVEN | Spike, sim | Spike, hand | Peak across the MOSFET | Rated |
|---|---|---|---|---|
| 2000 mA, as the board is | 137 V | 205 V | **197 V** | 100 V (FET p4) |
| 300 mA, lesson 08 | 35 V | 42 V | 95 V | 100 V |

A real MOSFET would not reach 197 V. It would avalanche at every turn-off and take the
inductance's energy as heat: 0.5 x 10 nH x 80² = 32 µJ, 0.64 W at 20 kHz. FET rates
single avalanche pulses (p3, p9 diagram 13), not 20,000 a second.

How much inductance the board may have, by simulation:

| Stray inductance | 1 nH | 2 | 3 | 5 | 7.5 | 10 | 15 | 20 |
|---|---|---|---|---|---|---|---|---|
| Peak, as the board is | 92 V | 101 | 114 | 141 | 171 | 197 | 243 | 281 |
| Peak, 300 mA | 68 V | 72 | 75 | 82 | 89 | 95 | 107 | 118 |

So at the reset setting only about 1 nH keeps the peak under 100 V. At 300 mA about
10 nH does, with 5 V to spare.

**The hand sum for the spike is rough, and the tolerance is 35 %.** This is a departure
from the lesson's 10 %, said plainly. The sum treats the current as a ramp into the
inductance and the MOSFET's 1.21 nF. It lets the current start to fall only when the
diode takes over. In the simulation it starts sooner, because the other MOSFET's
capacitance takes a share of the motor's current while the voltage swings. The sum is on
the high side (33 % at 2000 mA, 18 % at 300 mA). The verdicts use the simulated figure.

### 2. The cure costs heat, and the settings trade against each other

| in / out, mA | edge on / off | heat, 76 A | bump, most | peak at 60.3 V, 80 A | gate empty in |
|---|---|---|---|---|---|
| 1000 / 2000 (today) | 24 / 12 ns | 1.8 W | **1.80 V** | **197 V** | 70 ns |
| 550 / 1100 | 43 / 21 ns | 3.3 W | 0.99 V | **153 V** | 128 ns |
| 300 / 600 | 79 / 39 ns | 6.1 W | 0.54 V | **120 V** | 234 ns |
| 300 / 300 (lesson 08) | 79 / 79 ns | 8.2 W | 0.54 V | 95 V | **469 ns** |
| 150 / 300 | 157 / 79 ns | 12.2 W | 0.27 V | 95 V | **469 ns** |

Rules: bump under 1.55 V; peak under 100 V; gate empty in under half the 417 ns dead
time. Bold breaks a rule. No row passes all three. 300 / 300 mA is the only row that
keeps the MOSFET inside its voltage rating, and it has two costs:

- **6.4 W more heat** in the switching MOSFET at 76 A (8.2 W against 1.8 W). Lesson 06
  must find room for it. This figure is an upper estimate (see "not covered").
- **The gate takes up to 469 ns to empty** (306 ns for a typical part), longer than the
  FPGA's 417 ns. The driver will not turn the second MOSFET on until the first gate is
  low (its "handshake", DRV p36), so the pair is still safe, but the dead time stretches
  and is no longer the FPGA's figure.

### 3. Proposed change

In `fpga/dual/rtl` (not edited by this lesson): once after each driver wakes (1 ms after
ENABLE, DRV p12), write two 16-bit words to it over its serial port, chip select
`cs_drv_n` low for 16 clocks each. The word is 0, four address bits, eleven data bits,
most significant bit first (DRV p55).

| Register | Fields | Word |
|---|---|---|
| Gate Drive HS, address 3 (DRV p60) | LOCK 011, IDRIVEP_HS 0100 (300 mA), IDRIVEN_HS 0011 (300 mA) | `16'h1B43` |
| Gate Drive LS, address 4 (DRV p61) | CBC 1, TDRIVE 10 (2000 ns), IDRIVEP_LS 0100, IDRIVEN_LS 0011 | `16'h2643` |

and in `dual_top.v` line 31, `assign cs_drv_n = 2'b11;` becomes the port of that writer.
Then read both registers back and refuse to run if they differ. When that is done,
`ADVISED` and `RESET` in `dual.py` swap roles: the script already fails if the
`cs_drv_n` line changes, to force that second look.

The values are lesson 08's. Which row of the table to take is the owner's choice. The
spike column rests on an assumed 10 nH, so measuring the layout's loop comes first.

**A gate resistor is not proposed.** It would slow the edge, but it would sit between
the driver's pull-down and the gate, and make the bump larger.

Until the FPGA writes them: the board as drawn should not be run at high current.

## What this does not cover

- **A real MOSFET's capacitances change with voltage.** The gate-to-drain one is about
  1800 pF near 0 V and 53 pF at 50 V (FET p8 diagram 11). The model spreads its charge
  evenly. The real voltage falls fast at first and slowly at the end, so the real
  switching heat is lower than these figures. They are an upper estimate.
- **The model's channel is softer than the part.** It gives 125 A/V at 100 A; FET gives
  204 typical. The real current edge is faster.
- **The stray inductance is assumed**, 10 nH, as in lessons 08 and 09. It has not been
  worked out from `board/dual/kicad/dual.kicad_pcb`.
- **Inductance shared between the power path and the gate's loop** (the MOSFET's source
  leg) slows the current's edge and shrinks the spike. FET gives no figure, so none is
  taken. The spike figures are on the high side for that reason.
- **Nothing damps the ringing in the spike runs.** Only the first peak is used.
- **The spike runs use the capacitances at 50 V and above** (53 pF and 1157 pF) and
  start with the MOSFET already on. They are for the spike only.
- **The diode's stored charge** is a hand figure from a data sheet line given at
  100 A/µs. Ours is thousands of A/µs. Not verified.
- **The least threshold hot is an estimate.** How much current flows when the bump
  passes it for 24 ns is not worked out.
- **The rule "switching under a fifth of conduction heat"** in part 3 of the script has
  no reference. It is this lesson's own line for "strong enough".
- **The driver's other reset values** (overcurrent levels, its own dead time) are lesson
  08's subject and are not checked here.
- **Whether the heat fits** is lesson 06's question. **Radio noise** from fast edges is
  not looked at. **Nothing is measured on a board.**
