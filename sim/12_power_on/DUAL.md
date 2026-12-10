# Lesson 12 on the two-channel board: plugging in the battery

**What to take away:** the button, the electronic battery switch and its
gentle start are not on the two-channel board. Switching on is now
"the battery is plugged in". With the battery `circuit.py` assumes
(50.4 V, 0.05 ohm) that is safe for the board: about 790 A flows for a
tenth of a millisecond, the fuse does not notice, the bus does not swing
past the battery's voltage, and the MOSFETs stay off. **With a much
stiffer source it is not shown to be safe.** Below about 20 milliohm the
margin on the MOSFETs is gone, and below about 5 to 10 milliohm the bus
can swing past the 80 V its parts are rated for. A pre-charge resistor
on the lead (or an anti-spark plug) cures both, and the spark too.

Run it with `python3 dual.py`. It takes about seven seconds and ends
with exit code 0 (32 PASS).

## Why this is a different lesson

`run.py` and `README.md` are about the single-channel board: a button
raises `ON_REQ`, a TPS4811 turns the battery switch on gently, and the
FPGA holds it on through a gate and a diode. The owner cut all of that
on 2026-12-09 (`board/features.md`, "the board is cut down", row 4).
`dual.py` checks that none of those parts is in `board/dual/circuit.py`.
What is drawn instead: two solder pads, a 100 A fuse, a surge diode,
then the bus.

The old circuit did three jobs at switch-on. This lesson asks what
happens to each without it.

| Job the old circuit did | On the two-channel board |
|---|---|
| Charged the bus capacitors slowly (0.1 A or so) | Nothing limits it but the battery's own resistance |
| Kept the board off until asked | The board is on whenever the battery is joined |
| Let the FPGA switch the board off | It cannot |

## The ideas

- **Inrush.** An empty capacitor looks like a short circuit. The twelve
  bulk capacitors (1.2 mF together) take their charge in one rush of
  current, limited only by the resistance in the way.
- **Overshoot.** The battery lead has **inductance**: it resists a
  change of current. A coil and a capacitor in a row swing like a weight
  on a spring. If there is little resistance to damp the swing, the bus
  voltage goes past the battery's, up to twice as high. The **damping
  ratio** says which: above 1 the bus creeps up, well below 1 it swings.
- **A gate left alone.** A MOSFET has a small capacitance from drain to
  gate (called **Crss**). When the drain voltage rises, charge comes
  through it into the gate. A gate driver that is awake soaks that up.
  At plug-in the DRV8353 is asleep, and a sleeping DRV8353 holds each
  gate through 150 kilohm only (its datasheet, pages 14 and 53). If the
  gate reaches the **threshold** (2.2 V at the least for this MOSFET)
  the MOSFET starts to conduct. If both MOSFETs of a leg do, current
  runs straight from the bus to ground through them.

## Results

With the battery `circuit.py` assumes, through 0.5 m of 6 mm² lead:

| What | By hand | Simulated | Limit |
|---|---|---|---|
| Peak current | 784 A | 787 A | none on the board; a dead short would be 1008 A |
| Current² × time (what melts a fuse) | 29.6 A²s | 30.2 A²s | 5000 A²s melts the fuse: 0.6 % |
| Highest bus voltage | 50.4 V | 50.4 V | 80 V (gate drivers' VM pin, bulk capacitors) |
| Fastest rise of the bus | 0.65 V/µs | 0.64 V/µs | 2 V/µs (gate driver's VDRAIN pin) |
| Gate voltage, typical MOSFET, nothing draining it | 1.58 V | 1.58 V | |
| The same with the 150 kilohm | 1.42 V | 1.40 V | |
| As drawn: high side / low side | 1.42 to 1.91 V / under 1.42 V | 1.51 V / 1.29 V | 2.2 V least threshold |
| Current through a leg, typical MOSFETs | none | 0.00 mA | |
| How long the gates stay up | 1.21 ms | 1.26 ms | |

The worst MOSFET the datasheet allows (the most drain-to-gate charge,
the least threshold):

| Case | By hand | Simulated | What the MOSFET stands (by eye) |
|---|---|---|---|
| Board at 25 °C | gates 0.12 V under the threshold, no current | 0.0 mA | |
| Board at 100 °C (threshold 1.65 V) | 7.1 A through the leg | 6.0 A for 0.18 ms, 25 mJ | 19 A |

So on paper a leg of worst-case MOSFETs on a hot board conducts 6 A for
a fifth of a millisecond at each plug-in. That is inside the MOSFET's
limit with a factor of three to spare, and it stops by itself.

## What it found

**1. The battery's resistance is what protects the board, and it is an
assumption.** The 0.05 ohm is lesson 15's figure, with no datasheet
behind it. The same sums for stiffer sources (lead of 0.45 µH, worst
MOSFET, 100 °C):

| Source | Bus peak | Through a leg, simulated | MOSFET stands | |
|---|---|---|---|---|
| 50 milliohm | 50.4 V | 6.0 A | 19 A | fine |
| 20 milliohm | 56.5 V | 16.7 A | 25 A | over half the limit |
| 10 milliohm | 69.2 V | 27.4 A | 21 A | over the limit |
| 5 milliohm | 79.8 V | 34.1 A | 17 A | over the limit, and the bus is at 80 V |

A typical MOSFET stays off in every row. The rows that are "over" need
the worst MOSFET, a hot board and a stiff source at once, and the
current law used is crude near the threshold. This is a margin the
lesson cannot show. It is not a fault found.

**2. The bus can swing past 80 V with a stiff source.** The rule by
hand, confirmed by 25 simulations within 0.3 %: the peak stays under
80 V while

    source + lead resistance > 9.64 × √(lead inductance) − 1.5 milliohm

That is 4.9 milliohm at 0.45 µH (half a metre of lead) and 12 milliohm
at 2 µH. A lead brings resistance with its inductance, so a source of
more than about 2 milliohm (6 milliohm with the two wires far apart) is
safe at any lead length. A bench supply with a large output capacitor
can be stiffer than that: 86 V on the bus with half a metre of lead and
no source resistance.

**3. The surge diode does not help here.** It takes at most 0.3 V off
the peak. Against 1.2 mF it cannot do more, as `circuit.py` already
says.

**4. With a stiff source and a very short lead the bus rises faster
than the gate driver allows.** 2.3 to 2.7 V/µs with 2 to 5 milliohm and
0.2 µH, against 2 V/µs on the VDRAIN pin. With 0.05 ohm it is 0.64.

**5. A slow rise cures all of it.** Through 5 ohm (a pre-charge
resistor, or the resistor contact of an anti-spark plug; no part is
chosen) the rush is 10 A, not 787 A; the bus cannot swing; and the same
worst MOSFETs, hot, see 0.71 V on their gates and conduct nothing.

## What is proposed

Nothing has to change for the board to pass with the battery
`circuit.py` assumes. Two things for the owner to decide:

- **A pre-charge step on the lead** (an anti-spark plug, or a resistor
  and a second contact). `circuit.py` lists it as "not chosen: an
  owner's decision". This lesson's numbers are the case for choosing
  it: it costs nothing on the board.
- **Or a resistor from each gate to its source**, twelve 0603 parts.
  Simulated in the worst row above (5 milliohm): 10 kilohm leaves 1.79 V
  on the gates and 0.7 A; 4.7 kilohm leaves 1.40 V and nothing. It does
  not help the bus swing or the spark. Not drawn. Before it is, the
  current each resistor takes from the gate driver's supplies while a
  MOSFET is on (about 2 to 3 mA each) has to be checked against the
  driver's datasheet.

And one thing to find out: the real battery's resistance, from its
datasheet or a measurement. Above 20 milliohm, everything here holds.

## What the cut costs besides (hand sums, not simulated)

- The board is on whenever the battery is joined. At the heaviest load
  `circuit.py` lists, that is 10.8 W, or 5.1 Ah a day. The everyday
  figure is lower and has not been measured.
- After the plug is pulled the bus holds 1.5 J. The supplies use it
  down to 6 V in 0.14 s or longer. Below 6 V only the two bus dividers
  drain it, with 51 s for each fall to 37 %. Harmless to touch; enough
  to spark on a dropped screw.

## What this does not cover

- **The bulk capacitors' own limits, read since and logged in
  `board/datasheet-log.md`.** Panasonic's catalogue
  (`panasonic_hybrid_catalog_2026.5.pdf`, printed p4, PDF p6) says a
  rush current must not exceed 100 A: the 66 A per can for about 60 µs
  passes. The ZSU sheet (`panasonic_zsu.pdf`) gives 15 mΩ (p2) and a
  surge voltage of 1.25 × 80 = 100 V, valid only from 15 to 35 °C (p1).
  So the peaks over 80 V with a stiff source (finding 2) are inside the
  surge rating only in that temperature range, and nothing covers them
  outside it. **Not checked by `dual.py`:** the script does not yet
  compare its peaks with 100 V, nor the charging current with 100 A.
- **Three readings by eye** from the MOSFET's datasheet: the
  capacitance curves (page 8; the Coss reading is checked against the
  table's Qoss and agrees within 2 %, the Crss reading has no such
  check), the threshold's fall with heat (page 8), and the safe
  operating area (page 6).
- **How a MOSFET conducts just above its threshold.** The square law
  fitted to "100 A at 4.6 V" is crude there. The currents in the
  worst-case rows are good to a factor of two at best.
- A plug that bounces; plugging in while the motor turns; a battery the
  wrong way round (it destroys the board, as `circuit.py` says).
- The regulators' start (lesson 17) and what the FPGA's pins do while it
  loads (lesson 20).
- The gate driver's own pin capacitance, and the spread of its
  150 kilohm (TI gives one figure, no least or most).
- The spark at the plug. It wears the contacts. That is the plug's
  problem, and the reason anti-spark plugs exist.
- Board layout: the inductance between the capacitors and the MOSFETs.

## Files

- `dual.py`: the script. Reads every value from
  `board/dual/circuit.py`.
- `dual_plug_in.cir`, `dual_gates_worst_25C.cir`,
  `dual_gates_worst_100C.cir`, `dual_gates_precharge.cir`: the netlists
  it writes for ngspice.
- `dual.png`: the plug-in, the swing with stiff sources, and the gates.
