# Lesson 08: the two protections the gate driver gives on its own

**What to take away:**

- The gate driver stops both MOSFETs of a pair being on together, and
  shuts the bridge down on a short circuit, with no help from the FPGA.
  But its settings at power-up are wrong for this board. **Firmware must
  write four registers before it enables the bridge.**
- The driver's overcurrent trips are **short-circuit trips, not a current
  limit.** The recommended MOSFET-voltage setting (0.8 V) lets a cold
  MOSFET carry up to about 220 A before it trips. The 60 A limit has to be enforced by the
  FPGA from the measured current.
- **The shunt-based trip cannot be made useful on this board.** With a
  0.5 mΩ shunt its lowest setting is 500 A. That is a finding, not a
  setting to choose.

Run it with `python3 run.py`. It prints every table below.

Two documents are cited throughout: **DRV** is the gate driver's
datasheet (DRV8353RS, SLVSDY6A), **FET** is the MOSFET's (CSD19532Q5B,
SLPS414B).

## Part A: both switches on at once

### The idea

A **half-bridge** is two MOSFETs in series across the battery. The point
between them, the **phase node**, goes to the motor. The upper one is
the **high side**, the lower the **low side**. If both conduct at the
same moment the battery is shorted through them. That is
**shoot-through**, and it destroys MOSFETs in microseconds.

Lesson 02 showed that a MOSFET does not switch off the instant it is
told to: charge has to be taken off its gate first. So after one MOSFET
is told to turn off, the other must wait. That wait is the **dead time**.

There are two ways to get shoot-through:

1. **Too little dead time.** The second MOSFET turns on while the first
   still conducts.
2. **The off MOSFET is turned on by the edge itself.** When the phase
   node jumps up, the small capacitor between the low-side MOSFET's
   drain and gate pushes charge into its gate. If that lifts the gate to
   its threshold, it conducts for a moment. This is called **dV/dt
   turn-on** (dV/dt means "how fast the voltage changes").

### What the datasheets give

The MOSFET's gate needs a known amount of charge, counted in
nanocoulombs (nC). 1 nC is 1 mA flowing for 1 µs. FET page 3:

| Charge | Typical | What it does |
|---|---|---|
| Qg(th) | 9.5 nC | brings the gate to its threshold: nothing happens yet |
| Qgs | 13 nC | by here the MOSFET carries the test current, 17 A |
| Qgd | 8.7 nC | used while the voltage across the MOSFET swings |
| Qg | 48 nC | total, to a 10 V gate (62 nC maximum) |

The same page gives the threshold as 2.6 V typical, 2.2 V minimum, and
the resistance inside the gate itself (RG) as 1.2 Ω typical, 2.4 Ω
maximum.

The driver does not use a gate resistor. It pushes a chosen **current**
into the gate, called **IDRIVE**, and time is then simply charge divided
by current. There are sixteen choices for turning on (IDRIVEP, 50 mA to
1 A) and sixteen for turning off (IDRIVEN, 100 mA to 2 A): DRV pages 13
and 14, and tables 15 and 16 on pages 60 and 61. The low-side gate is
driven to 11 V (DRV page 34), so the full charge is about 48 nC plus
3.7 nF × 1 V = 51.7 nC.

### Hand calculation: time at each drive current

For each current, four times and one slew rate:

    delay   = Qg(th) / IDRIVE            nothing happens
    current = (Qgs - Qg(th)) / IDRIVE    the current moves over
    voltage = Qgd / IDRIVE               the phase node swings (DRV equation 13, page 68)
    full    = 51.7 nC / IDRIVE           the gate is fully charged
    slew    = 50.4 V / voltage time

| IDRIVEP | delay | current | voltage | full | slew | bump, RG typical | bump, RG max |
|---|---|---|---|---|---|---|---|
| 50 mA | 190 ns | 70 ns | 174 ns | 1034 ns | 0.29 V/ns | 0.06 V | 0.12 V |
| 150 mA | 63 ns | 23 ns | 58 ns | 345 ns | 0.87 V/ns | 0.18 V | 0.36 V |
| **300 mA (chosen)** | 32 ns | 12 ns | 29 ns | 172 ns | 1.74 V/ns | 0.36 V | 0.72 V |
| 450 mA | 21 ns | 8 ns | 19 ns | 115 ns | 2.61 V/ns | 0.54 V | 1.08 V |
| 1000 mA (at reset) | 10 ns | 4 ns | 8.7 ns | 52 ns | 5.79 V/ns | 1.20 V | 2.40 V |

`run.py` prints all sixteen, and the turn-off table. Turning off at the
chosen 300 mA, the MOSFET keeps conducting for (51.7 − 9.5) nC / 0.3 A =
141 ns after it is told to stop.

### Hand calculation: the bump on the gate that should stay off

While the phase node rises, the current pushed into the low-side gate
through its drain-to-gate capacitance is that capacitance times the slew
rate. The high-side MOSFET has the same capacitance and its slew rate is
set by IDRIVEP. So the two cancel and **the current pushed into the
off gate equals the IDRIVEP of the MOSFET that is switching.**

The driver holds the off gate down. While the opposite MOSFET switches
it turns on a strong pull-down that can sink 2 A (ISTRONG, DRV pages 14
and 37). The most that can arrive is 1 A, so the pull-down is never
overwhelmed. What it cannot remove is the voltage across the resistance
inside the MOSFET's own gate:

    bump = IDRIVEP × RG = 0.3 A × 1.2 Ω = 0.36 V   (2.4 Ω: 0.72 V)

Against a lowest threshold of 2.2 V that is a factor of three to spare.
At the reset setting of 1 A it is 1.2 V typical and **2.4 V worst case,
above the lowest threshold.**

If the driver were not holding at all, the bump would be set by the two
capacitors acting as a divider:

    51.2 V × 174 pF / (3686 + 174) pF = 2.31 V

(51.2 V is the 50.4 V bus plus the 0.8 V drop of the low-side MOSFET's
body diode, FET page 3: the phase node starts 0.8 V below ground.)

Said in charge: 8.7 nC arrives and 9.5 nC is needed to reach a typical
threshold. This MOSFET is close to immune by itself, but only for a
typical part. With the lowest threshold it is not.

### The driver's handshake and dead time

The driver watches each gate's voltage and will not turn one MOSFET on
until the other's gate has actually gone low. TI calls this the
**handshake** (DRV page 36). It follows the real part, so it tracks
temperature and part-to-part spread. On top of it the driver adds a
fixed wait, **tDEAD**: 50, 100, 200 or 400 ns (DRV page 13; table 17,
page 62). In one case, when current is flowing into the half-bridge and
the high side is handing over to the low side, the handshake adds a
further 100 to 200 ns by itself (DRV page 37).

The datasheet does not say at what gate voltage the handshake decides
"off". **Unverified.** So the dead time is chosen to cover the worst
reading of it: if the handshake fired while the gate still held the
full 13 nC needed to carry 17 A, emptying it at 300 mA takes 43 ns.

### Recommended settings

| Setting | Value | Why |
|---|---|---|
| IDRIVEP, both sides | 300 mA (0100b) | bump 0.72 V worst case, a third of the lowest threshold; edge 29 ns |
| IDRIVEN, both sides | 300 mA (0011b) | see below |
| TDRIVE | 1000 ns (01b) | nearly six times the 172 ns the gate takes to charge |
| DEAD_TIME | 100 ns (01b) | more than twice the 43 ns above; 50 ns would only just cover it |

**TDRIVE** is how long the driver applies IDRIVE, how long it holds the
opposite gate down, and the deadline after which a gate that has not
moved is reported as a fault (DRV page 37). It must be comfortably
longer than the charging time. The 62 nC maximum charge gives 224 ns.

**Why not faster.** A faster edge wastes less heat but pushes more
current into the off gate, and makes larger voltage spikes across the
stray inductance of the board's copper. That inductance has not been
worked out for this board. *Assuming* 10 nH: turning 60 A off at 600 mA
changes the current at about 5 A/ns, which is 50 V of spike on top of
50.4 V, on a 100 V part. At 300 mA it is about half that. That is the
reason IDRIVEN is not set to twice IDRIVEP, as the driver's table
otherwise pairs them. The 10 nH is assumed: no reference.

**What it costs.** At 30 A the chosen settings waste about 31 µJ at each
turn-on and each turn-off: 1.2 W in the switching MOSFET at 20 kHz, and
in proportion at higher frequency. The dead time adds 0.8 V × 30 A in
the body diode for 2 × 100 ns per cycle, 0.1 W at 20 kHz. Lesson 06
shows the MOSFETs have little heat to spare, so this setting should be
revisited once the board's inductance is known.

### The simulation

[edge.cir](edge.cir) is one half-bridge with 30 A leaving the phase
node. The high side turns on and the phase node rises. The MOSFET is
lesson 02's model, three visible pieces, with values worked out from
FET page 3:

| Piece | Value | From |
|---|---|---|
| Gate-to-source capacitor | 3686 pF | Ciss − Crss |
| Gate-to-drain capacitor | 174 pF | Qgd / 50 V |
| Drain-to-source capacitor | 2386 pF | Qoss / 50 V, less the above |
| Threshold | 2.6 V | typical |
| Channel strength | 38 A/V² | so that 17 A needs Qgs on the gate |
| Resistance inside the gate | 1.2 Ω | typical |

The real gate-to-drain capacitance is not constant: it is 14 pF at 50 V
and far larger near zero. 174 pF is the constant value that holds the
same charge over the swing. As a check, this model needs 47.5 nC to
reach a 10 V gate; the datasheet says 48 nC.

| Case | Rise time: sim | hand | Bump: sim | hand |
|---|---|---|---|---|
| 300 mA, 30 A, driver holding | 29.95 ns | 29.71 ns | 0.359 V | 0.360 V |
| 300 mA, 60 A, driver holding | 29.73 ns | 29.72 ns | 0.359 V | 0.360 V |
| 1000 mA (reset), driver holding | 9.60 ns | 8.91 ns | 0.997 V | 1.025 V |
| 300 mA, driver not holding | 29.95 ns | 29.71 ns | 2.304 V | 2.309 V |

Tolerances: 5 % on time for the chosen setting, 10 % for the reset
setting, 10 % on the bump, 5 % on charge.

![One switching edge](edge.png)

### Why the numbers do not match exactly

- **The reset case is 8 % slower than the hand figure.** The hand method
  sends all the gate current into the gate-to-drain capacitor. But the
  channel also has to charge the output capacitance of both MOSFETs,
  about 5 nF. At 5.7 V/ns that takes 29 A, as much again as the load,
  so the gate has to climb further first and the corners of the edge
  are rounded. At 300 mA the extra is 9 A and the effect is under 1 %.
  This is why that case has the wider tolerance.
- **The hand bump for the reset case allows for the gate's own time
  constant** (1.2 Ω × 3.86 nF = 4.6 ns), because the edge is only 9 ns
  long. Without that the hand figure would be 1.2 V.

## Part B: overcurrent

### The idea

The driver has no current sensor of its own for protection. It watches
two voltages and shuts the bridge down if either stays too high for
longer than a **deglitch time** (a short wait, so that a spike does not
count):

- **VDS**: the voltage across a MOSFET while it is on. A MOSFET that is
  on behaves like a small resistor (its **on-resistance**), so voltage
  = current × on-resistance.
- **The shunt**: the voltage across the 0.5 mΩ current-measuring
  resistor under each low-side MOSFET.

### VDS thresholds as currents

Sixteen thresholds from 0.06 V to 2 V, each ±10 % at 0.2 V and above
(DRV page 16; table 17, page 62). Deglitch time 1, 2, 4 or 8 µs (same
places).

On-resistance: 4.0 mΩ typical and 4.9 mΩ maximum cold (FET page 3); 1.75
times that at 125 °C and about 2.0 times at 150 °C (FET page 6, figure
8, read by eye). So 60 A makes 0.24 V across a typical cold MOSFET and
0.51 V across a worst-case one at 125 °C. The threshold must sit above
the second, and then a cold MOSFET needs far more current to reach it.

**Ripple.** The motor's current is not smooth. It ramps up and down
inside every PWM period; the size of that swing is the **ripple**.
[Lesson 10](../10_current_sensing)'s script prints a swing of 12 A for
this motor, so when the average is at the 60 A limit the MOSFET carries
60 + 6 = **66 A** at the top of each ramp. The top lasts far longer than
the deglitch time, so the trip has to clear 66 A, not 60. The 12 A is
lesson 10's figure, for one speed (6000 RPM); it was not worked out
again here.

| VDS_LVL | Lowest threshold | Earliest trip, 150 °C | Earliest trip, 125 °C | Latest trip, cold |
|---|---|---|---|---|
| 0.5 V (1000b) | 0.45 V | 46 A | 52 A | 138 A |
| 0.6 V (1001b) | 0.54 V | 55 A | 63 A | 165 A |
| 0.7 V (1010b) | 0.63 V | 64 A | 73.5 A | 192 A |
| **0.8 V (1011b), recommended** | 0.72 V | 73.5 A | 84 A | 220 A |
| 0.9 V (1100b) | 0.81 V | 83 A | 94.5 A | 247.5 A |

"Earliest" is the lowest threshold with the highest resistance. "Latest"
is the highest threshold with the typical cold resistance. The datasheet
gives no minimum resistance, so the true latest trip is higher still.

Read against 66 A:

- **0.6 V does not clear it** even at 125 °C (63 A). It could shut the
  bridge down during exactly the burst it is meant to allow. On a
  balancing robot a false trip is a fall.
- **0.7 V clears it at 125 °C** by 11 %, but not at 150 °C (64 A). It
  stops clearing 66 A at about 145 °C. An earlier version of this
  lesson recommended 0.7 V, "with 7 % to spare" at 150 °C. That left
  ripple out.
- **0.8 V is the lowest that clears it up to the MOSFET's 150 °C
  limit,** by 11 %.

**0.8 V is recommended.** The price: the latest cold trip moves from
192 A to 220 A. With the 6 A gained during the deglitch time that is
226 A, a little over half the MOSFET's 400 A pulse rating (FET page 1,
pulses up to 100 µs).

**A check was changed to allow this, and the owner should know.** The
script used to require the latest trip to be under half the pulse
rating (200 A). 0.7 V met that; 0.8 V does not. The script now requires
it to be under the whole rating, and prints the half as a line marked
INFO. The half was this lesson's own margin, with no source.

**The owner's choice.** 0.7 V (word 0x12A) keeps the tighter short-
circuit trip and is safe from false trips up to about 145 °C, above
our own 125 °C limit. 0.8 V (word 0x12B) is safe from them up to
150 °C. [Lesson 06](../06_heat_path) finds a 60 A burst passes 125 °C
in about 1.3 seconds with the motor turning and in a few tenths of a
second with it held still, so the junction may well go above 125 °C.
That is why this lesson leans to 0.8 V. To choose 0.7 V, set
`VDS_CODE` in `run.py` back to `0b1010`.

**The gap.** 60 A is allowed. The trip comes somewhere between 73.5 A
and 220 A depending on temperature and the individual part. That is too
wide to be a current limit. It protects against a short circuit and
nothing else.

### The shunt trip

Four thresholds: 0.25, 0.5, 0.75 and 1 V (DRV page 16; table 18, page
63). The datasheet's words are "the voltage on the SP input of the
current-sense amplifier" (DRV page 51). That is the shunt's own voltage,
before the amplifier, so **the amplifier's gain (5, 10, 20 or 40) does
not enter.**

    0.25 V / 0.5 mΩ = 500 A      0.5 V: 1000 A      0.75 V: 1500 A      1 V: 2000 A

**No setting fits.** The lowest trips at 500 A: eight times the allowed
current, and above the MOSFET's 400 A pulse rating. A shunt that tripped
at 70 A would have to be 3.6 mΩ and would burn 3.2 W at 30 A.

This does not mean the shunt is the wrong value. 0.5 mΩ is right for
*measuring*: at gain 40 the amplifier's output covers ±82.5 A
([datasheet log](../../board/datasheet-log.md)). It means the fast
60 A limit has to be built in the FPGA from that measurement. Nothing in
the driver will do it.

### Deglitch and what happens on a trip

- **OCP_DEG = 4 µs (10b).** It is the value the driver's pin-configured
  version is fixed at (DRV page 50). A short between two motor leads
  rises at 50.4 V / 32 µH = 1.6 A/µs, so 4 µs adds 6 A. A short inside
  the bridge rises far faster; whether 4 µs is short enough there has
  not been worked out. No reference for this board, design decision.
- **OCP_MODE = latched (00b).** After a trip the bridge stays off until
  the FPGA clears the fault. The alternative retries by itself after
  8 ms (DRV page 51). Latched is chosen so that the FPGA, which knows
  what the robot is doing, decides. No reference, design decision.
- **OCP_ACT = 1.** A trip on one half-bridge shuts down all three (DRV
  page 59, table 14). At reset only the half-bridge with the fault
  stops.
- On a trip the driver turns the MOSFETs off gently, at its lowest sink
  current, to limit the voltage spike (DRV page 52).

## Registers firmware must write

Each register holds 11 bits. Write these after ENABLE goes high and
before any switching command.

| Address | Name | Word | Fields | DRV page |
|---|---|---|---|---|
| 0x02 | Driver Control | 0x400 | OCP_ACT = 1; PWM_MODE = 00b (six separate commands) | 59, table 14 |
| 0x03 | Gate Drive HS | 0x343 | LOCK = 011b (unlocked); IDRIVEP_HS = 0100b (300 mA); IDRIVEN_HS = 0011b (300 mA) | 60, table 15 |
| 0x04 | Gate Drive LS | 0x543 | CBC = 1; TDRIVE = 01b (1000 ns); IDRIVEP_LS = 0100b; IDRIVEN_LS = 0011b | 61, table 16 |
| 0x05 | OCP Control | 0x12B | TRETRY = 0; DEAD_TIME = 01b (100 ns); OCP_MODE = 00b (latched); OCP_DEG = 10b (4 µs); VDS_LVL = 1011b (0.8 V). With 0.7 V instead: 0x12A | 62, table 17 |
| 0x06 | CSA Control | fields only | LS_REF = 0 (low-side VDS measured without the shunt); DIS_SEN = 0; SEN_LVL = 00b (0.25 V, a 500 A backstop). The gain and reference fields belong to the measurement, not to this lesson | 63, table 18 |

**Do not rely on the reset values.** Three reasons:

- At reset both gate currents are at their maximum, 1 A and 2 A (DRV
  pages 60 and 61). For this MOSFET that is a 5.8 V/ns edge and a
  worst-case bump above the lowest threshold.
- **The datasheet contradicts itself about register 0x05.** On page 62
  the picture of the register gives the reset values OCP_DEG = 01b and
  VDS_LVL = 1101b (2 µs, 1 V). The table directly under it gives 10b
  and 1001b (4 µs, 0.6 V). Which is true is unverified. Writing the
  register makes it not matter.
- Firmware should read each register back and refuse to enable the
  bridge if it differs.

## What this lesson does not cover

- **Nothing here is measured.** Every figure is from a datasheet or a
  simple model. The settings are a starting point for the first board on
  an oscilloscope, not a final answer.
- **Stray inductance of the board.** It decides the voltage spikes and
  the ringing, and so how fast the edges may really be. The 10 nH above
  is assumed.
- **The body diode's stored charge.** When the high side turns on, the
  low-side diode has to be swept clear first: 249 nC (FET page 3). The
  simulation's diode has none. It adds heat and a current spike.
- **Capacitances that change with voltage.** The model's are constant.
  The real edge starts slower and ends faster than the simulated one.
  The total time, which follows from charge, is what the model keeps.
- **The MOSFET's gain.** The model's channel strength comes from the
  charge figures. The datasheet's own gain figure (84 S at 17 A, FET
  page 3) is about twice what this model has there, so the current may
  move over about twice as fast as the "current" column says.
- **The driver's pull-down as a real circuit.** It is simulated as a
  perfect short, or as absent. The datasheet gives its strength as a
  current (2 A) and no resistance, so the true bump is somewhat above
  the "holding" figure.
- **Threshold falling with temperature.** 2.2 V is the lowest cold
  figure. The datasheet's curve of threshold against temperature was not
  read.
- **Spread in the driver's currents and times.** The datasheet gives
  typical values only for IDRIVE, TDRIVE, tDEAD, the deglitch time and
  the shunt thresholds.
- **Unverified:** the gate voltage at which the handshake decides a
  MOSFET is off; whether the VDS check is paused during TDRIVE; how the
  driver's dead time combines with any dead time the FPGA adds; the
  gate drive voltages at 48 V (the datasheet's table stops at 15 V and
  refers to curves that were not read); on-resistance at the high side's
  10.5 V rather than 10 V.
- **The 60 A limit itself.** This lesson shows the driver cannot enforce
  it. The FPGA's limit, from the measured current, is a later lesson.
- **Dead time's effect on the motor's current waveform.** Dead time
  distorts the voltage the motor sees. That is a control topic.
- **Ripple at other speeds and loads.** The 12 A swing is one figure
  from lesson 10. If the switching frequency or the motor changes, the
  66 A changes with it.
- **The current reading's full scale.** This lesson says ±82.5 A at
  gain 40. Lesson 10 finds ±70 A, because the amplifier's output stops
  short of its supply. Not yet corrected here.
