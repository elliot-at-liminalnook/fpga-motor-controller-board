# Lesson 08: the two protections the gate driver gives on its own

**What to take away:**

- The gate driver stops both MOSFETs of a pair being on together, and
  shuts the bridge down on a short circuit, with no help from the FPGA.
  But its settings at power-up are wrong for this board. **Firmware must
  write four registers before it enables the bridge.**
- The driver's overcurrent trip is a **short-circuit trip, not a current
  limit.** The recommended MOSFET-voltage setting (0.5 V since
  2026-11-30) lets a cold MOSFET carry up to about 230 A before it trips.
  The 60 A limit has to be enforced by the FPGA from the measured
  current.
- **The driver's shunt-based trip is now out of use.** The shunts moved
  into the motor wires (board/decisions.md, entry 25), so the driver's
  shunt inputs are tied to ground and that trip can never fire.

Run it with `python3 run.py`. It prints every table below.

Two documents are cited throughout: **DRV** is the gate driver's
datasheet (DRV8353RS, SLVSDY6A), **FET** is the MOSFET's. Since
2026-11-30 the MOSFET is Infineon's IPB027N10N5 (data sheet Rev. 2.4).
The sections after the next one were written for TI's CSD19536KTT
(SLPS540C) and give its numbers. `run.py` prints the current ones.

## What changed on 2026-11-30: Infineon's IPB027N10N5

The six bridge MOSFETs changed from TI's CSD19536KTT to Infineon's
IPB027N10N5, also a D2PAK, for price and stock (board/decisions.md, 34).
The figures this lesson uses, and where they come from:

| Figure | CSD19536KTT | IPB027N10N5 | Where (IPB027N10N5 data sheet) |
|---|---|---|---|
| Gate charge to 10 V, typical / most | 118 / 153 nC | 112 / 139 nC | page 4, table 6 |
| Gate-to-drain charge, Qgd | 17 nC | 23 nC | page 4, table 6 |
| Charge to threshold, Qg(th) | 24 nC | 24 nC | **not in a table**: diagram 14 (page 9) is a straight line to the 4.6 V plateau at Qgs = 37 nC, so 37 x 3.0 / 4.6 |
| Input capacitance, typical / most | 9250 / 12000 pF | 7920 / 10300 pF | page 4, table 5 |
| Threshold, least / typical | 2.1 / 2.5 V | 2.2 / 3.0 V | page 4, table 4 |
| Resistance inside the gate, typical / most | 1.4 / 2.8 ohm | 1.2 / 1.8 ohm | page 4, table 4 |
| On-resistance, typical / most, 25 C | 2.0 / 2.4 mohm | 2.4 / 2.7 mohm | page 4, table 4 |
| Rise of on-resistance at 125 / 150 / 175 C | 1.7 / 1.9 / 2.1 | 1.65 / 1.87 / 2.11 | page 8, diagram 9, the "max" curve, read off the drawn page |
| Pulsed drain current | 400 A | 664 A | page 3 |

What it changes in the advice:

| Setting | CSD19536KTT | IPB027N10N5 | Why |
|---|---|---|---|
| IDRIVEP, IDRIVEN | 300 mA, 300 mA | **unchanged** | the edge is 77 ns, the worst bump 0.54 V against a 2.2 V threshold |
| TDRIVE | 2000 ns | **unchanged** | the gate takes up to 498 ns to charge, under half of it |
| DEAD_TIME | 400 ns | **unchanged** | 123 ns to empty the gate, under half of it |
| VDS_LVL | 0.4 V | **0.5 V** | at 175 C the new part's most resistance is 2.7 x 2.11 = 5.7 mohm, so 0.4 V could trip at 63 A, under the 66 A it must clear. 0.5 V trips between 79 A (hot) and 229 A (cold) |

And in the conclusions:

- **Edges are a third slower:** 77 ns instead of 57 ns at 300 mA, because
  Qgd grew from 17 to 23 nC. Switching heat grows with it:
  `board/channel/thermal.py` counts 3.0 W per half-bridge at 60 A,
  against 2.2.
- **The gate supply limit moves up a little:** about 56 kHz.
- **The trip's gap widens:** 79 to 229 A, against 71 to 220 A.

## What changed on 2026-11-27: the new MOSFET

The six MOSFETs changed from the TI CSD19532Q5B (a 5 × 6 mm flat
package) to the TI CSD19536KTT (a D2PAK, a much larger package with a
tab). The new part has half the on-resistance, but its gate needs about
two and a half times the charge. This lesson was worked again for it,
with the same method. What changed in the advice:

| Setting | Before | Now | Why |
|---|---|---|---|
| IDRIVEP, IDRIVEN | 300 mA, 300 mA | **unchanged** | still the best balance; see "Why not faster" |
| TDRIVE | 1000 ns | **2000 ns** | the gate now takes up to 550 ns to charge |
| DEAD_TIME | 100 ns | **400 ns** | the gate holds more charge, so takes longer to empty |
| VDS_LVL | 0.8 V | **0.4 V** | half the on-resistance, so half the voltage at 60 A |
| DIS_SEN | 0 | **1** | not the MOSFET: the shunt moved (entry 25) |

And in the conclusions:

- **Edges are half as fast at the same current:** 57 ns instead of
  29 ns for the phase node to swing, because the charge that sets it
  (Qgd) doubled from 8.7 to 17 nC.
- **Switching heat roughly doubles** at the same setting: about 2.5 to
  3.1 W per switching MOSFET at 30 A and 20 kHz, against 1.2 W.
- **Turning on by the edge itself (dV/dt turn-on) is less of a worry
  for the MOSFET on its own** (its gate needs more charge to reach
  threshold, relative to what the edge pushes in), **but slightly more
  of one with the driver holding** (the resistance inside its gate is
  higher). The new part also runs to 175 °C, where its threshold is
  about half its cold value. That case is now checked.
- **A new limit appears: the driver's gate supply.** With the new gate
  charge the PWM frequency cannot go above about 50 kHz.

The old part's figures are kept at the end, under "History".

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
nanocoulombs (nC). 1 nC is 1 mA flowing for 1 µs. FET page 3, section
4.1, measured at 50 V and **100 A**:

| Charge | Typical | What it does |
|---|---|---|
| Qg(th) | 24 nC | brings the gate to its threshold: nothing happens yet |
| Qgs | 37 nC | by here the MOSFET carries the test current, 100 A |
| Qgd | 17 nC | used while the voltage across the MOSFET swings |
| Qg | 118 nC | total, to a 10 V gate (153 nC maximum) |

The test current matters. The old part's figures were measured at
17 A, so its Qgs meant "enough to carry 17 A". This part's Qgs means
"enough to carry 100 A", more than this board ever asks. Where the
lesson uses Qgs, it is now on the cautious side.

The same page gives the threshold as 2.5 V typical, 2.1 V minimum
(3.2 V maximum), and the resistance inside the gate itself (RG) as
1.4 Ω typical, 2.8 Ω maximum. Input capacitance (Ciss) is 9250 pF
typical, 12 000 pF maximum.

The same page also gives switching times (13 ns delay, 8 ns rise, 32 ns
delay and 6 ns fall). They were measured with **no** gate resistance and
a driver that is not current-limited. This board's driver limits the
current, so those times do not apply here; they show only how fast the
part can go.

The driver does not use a gate resistor. It pushes a chosen **current**
into the gate, called **IDRIVE**, and time is then simply charge divided
by current. There are sixteen choices for turning on (IDRIVEP, 50 mA to
1 A) and sixteen for turning off (IDRIVEN, 100 mA to 2 A): DRV pages 13
and 14, and tables 15 and 16 on pages 60 and 61. The low-side gate is
driven to 11 V (DRV page 13), so the full charge is about 118 nC plus
9.25 nF × 1 V = 127 nC (165 nC with the maximum figures).

### Hand calculation: time at each drive current

For each current, four times and one slew rate:

    delay   = Qg(th) / IDRIVE            nothing happens
    current = (Qgs - Qg(th)) / IDRIVE    the current moves over (100 A's worth)
    voltage = Qgd / IDRIVE               the phase node swings (DRV equation 13, page 68)
    full    = 127 nC / IDRIVE            the gate is fully charged
    slew    = 50.4 V / voltage time

| IDRIVEP | delay | current | voltage | full | slew | bump, RG typical | bump, RG max |
|---|---|---|---|---|---|---|---|
| 50 mA | 480 ns | 260 ns | 340 ns | 2545 ns | 0.15 V/ns | 0.07 V | 0.14 V |
| 150 mA | 160 ns | 87 ns | 113 ns | 848 ns | 0.44 V/ns | 0.21 V | 0.42 V |
| **300 mA (chosen)** | 80 ns | 43 ns | 57 ns | 424 ns | 0.89 V/ns | 0.42 V | 0.84 V |
| 450 mA | 53 ns | 29 ns | 38 ns | 283 ns | 1.33 V/ns | 0.63 V | 1.26 V |
| 1000 mA (at reset) | 24 ns | 13 ns | 17 ns | 127 ns | 2.96 V/ns | 1.40 V | 2.80 V |

`run.py` prints all sixteen, and the turn-off table. Turning off at the
chosen 300 mA, the MOSFET keeps conducting for (127 − 24) nC / 0.3 A =
344 ns after it is told to stop (141 ns for the old part).

The gate-charge figure (FET page 5, figure 4-4, read by eye) shows the
**Miller plateau**, the flat part where the gate voltage stalls while
the drain voltage swings, at about 3.9 to 4.6 V for 100 A. This lesson
uses only the charge figures, not the plateau voltage.

### Hand calculation: the bump on the gate that should stay off

While the phase node rises, the current pushed into the low-side gate
through its drain-to-gate capacitance is that capacitance times the slew
rate. The high-side MOSFET has the same capacitance and its slew rate is
set by IDRIVEP. So the two cancel and **the current pushed into the
off gate equals the IDRIVEP of the MOSFET that is switching.** That is
true whichever MOSFET is fitted.

The driver holds the off gate down. While the opposite MOSFET switches
it turns on a strong pull-down that can sink 2 A (ISTRONG, DRV pages 14
and 37). The most that can arrive is 1 A, so the pull-down is never
overwhelmed. What it cannot remove is the voltage across the resistance
inside the MOSFET's own gate:

    bump = IDRIVEP × RG = 0.3 A × 1.4 Ω = 0.42 V   (2.8 Ω: 0.84 V)

Against a lowest cold threshold of 2.1 V that is a factor of 2.5 to
spare (the old part: 3). At the reset setting of 1 A it is 1.4 V typical
and **2.8 V worst case, above the lowest threshold.**

**Hot.** The threshold falls as the MOSFET warms. FET page 5, figure
4-6, read by eye, gives the typical threshold as 1.78 V at 125 °C,
1.55 V at 150 °C and about 1.25 V at 175 °C, against 2.5 V at 25 °C.
The datasheet has no curve for the minimum. Scaling the 2.1 V minimum
by the same ratio (this lesson's assumption, no reference) gives about
1.05 V at 175 °C. The worst bump at 300 mA, 0.84 V, is under that by
25 %. This was not checked for the old part, whose limit was 150 °C.

If the driver were not holding at all, the bump would be set by the two
capacitors acting as a divider:

    51.3 V × 340 pF / (9203 + 340) pF = 1.83 V

(51.3 V is the 50.4 V bus plus the 0.9 V drop of the low-side MOSFET's
body diode, FET page 3: the phase node starts below ground.)

Said in charge: 17 nC arrives and 24 nC is needed to reach a typical
threshold. That ratio, 0.71, is better than the old part's 0.92, so cold
this MOSFET does not turn itself on even with no driver holding it. Hot
it would: 1.83 V is above the 1.05 to 1.5 V estimated for a hot part.
So **the driver's hold is what keeps it off at high temperature.**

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
full 37 nC needed to carry 100 A, emptying it at 300 mA takes 123 ns.
Twice that is 247 ns, so 200 ns is not enough by this lesson's rule and
400 ns is the next setting.

This rule is cautious, more so than for the old part, because 37 nC is
the charge for 100 A, not for this board's 66 A peak. 200 ns would cover
the 123 ns 1.6 times. If the handshake's level is ever measured, 200 ns
may turn out to be enough.

### The driver's gate supply

The driver makes the gate voltages from a charge pump (high side) and a
regulator (low side), each able to supply about 25 mA (DRV page 13, and
page 68, section 9.2.1.2.1: "VVM = 48 V (IVCP = 25 mA)"). For sinusoidal
drive, which is what field-oriented control does, TI's rule (DRV
equation 12, page 68) is

    supply current > 3 × Qg × PWM frequency
    3 × 165 nC × 20 kHz = 9.9 mA  < 25 mA

So 20 kHz is fine, but **the ceiling is now about 50 kHz** with the
maximum gate charge (about 130 kHz with the old part's 62 nC maximum). The "3"
is TI's figure and "may vary based on implementation" (same page).

### Recommended settings

| Setting | Value | Why |
|---|---|---|
| IDRIVEP, both sides | 300 mA (0100b) | bump 0.84 V worst case, 40 % of the lowest cold threshold; edge 57 ns |
| IDRIVEN, both sides | 300 mA (0011b) | see below |
| TDRIVE | 2000 ns (10b) | 3.6 times the 550 ns the gate takes to charge with the maximum charge |
| DEAD_TIME | 400 ns (11b) | more than twice the 123 ns above; 200 ns would cover it 1.6 times |

**TDRIVE** is how long the driver applies IDRIVE, how long it holds the
opposite gate down, and the deadline after which a gate that has not
moved is reported as a fault (DRV page 37). It must be comfortably
longer than the charging time. The rule now uses the maximum charge
(165 nC, 550 ns), which is stricter than before; 1000 ns would cover it
only 1.8 times. TDRIVE "does not increase the PWM time and will
terminate if another PWM command is received" (DRV page 37), so the
longer setting costs nothing found here.

**Why not faster.** A faster edge wastes less heat but pushes more
current into the off gate, and makes larger voltage spikes across the
stray inductance of the board's copper. That inductance has not been
worked out for this board, and the D2PAK's own is not in its datasheet.
*Assuming* 10 nH (no reference): at turn-off, 60 A falls while the gate
goes from the plateau to threshold. In the model that is 10 nC at this
part's size. At 300 mA that takes 34 ns, 1.8 A/ns, 18 V of spike: 68 V
on a 100 V part at full battery, and **93 V at the 75 V braking
ceiling** (board/decisions.md, entry 25). At 600 mA it is 36 V: 86 V
and 111 V. That is why IDRIVEN stays at 300 mA and is not set to twice
IDRIVEP, as the driver's table otherwise pairs them.

**What it costs.** At 30 A and 20 kHz, per switching MOSFET:

- **Switching:** 3.1 W by this lesson's usual count, which includes the
  13 nC for 100 A's worth of current moving over. Counting the 7.1 nC
  the model needs for 30 A instead gives 2.5 W. Counting Qgd alone, the
  way `board/channel/thermal.py` does, gives 1.7 W. The old part, by the
  usual count: 1.2 W.
- **Dead time:** 0.9 V × 30 A in the body diode for 2 × 400 ns per
  cycle, 0.43 W (0.1 W before). The 0.9 V is FET page 3's figure at
  100 A; at 30 A figure 4-9 reads about 0.8 V, so this is on the high
  side.

These are hand figures, not checked by simulation. Lesson 06 is being
reworked for the new part; whether the heat fits is its question.

### The simulation

[edge.cir](edge.cir) is one half-bridge with 30 A leaving the phase
node. The high side turns on and the phase node rises. The MOSFET is
lesson 02's model, three visible pieces, with values worked out from
FET page 3:

| Piece | Value | From |
|---|---|---|
| Gate-to-source capacitor | 9203 pF | Ciss − Crss |
| Gate-to-drain capacitor | 340 pF | Qgd / 50 V |
| Drain-to-source capacitor | 6360 pF | Qoss / 50 V, less the above |
| Threshold | 2.5 V | typical |
| Channel strength | 101 A/V² | so that 100 A needs Qgs on the gate |
| Resistance inside the gate | 1.4 Ω | typical |
| Body diode | 0.9 V at 100 A | VSD |

The real gate-to-drain capacitance is not constant: it is 47 pF at 50 V
and about 2 nF near zero (FET page 5, figure 4-5). 340 pF is the
constant value that holds the same charge over the swing. As a check,
this model needs 113.0 nC to reach a 10 V gate; the datasheet says
118 nC, 4.2 % more, inside the 5 % tolerance but with less room than
the old part's 1 %. The gap is the gate-to-drain capacitance near zero
volts: the real gate needs more charge after the plateau than the
model's constant 340 pF asks for.

| Case | Rise time: sim | hand | Bump: sim | hand |
|---|---|---|---|---|
| 300 mA, 30 A, driver holding | 58.63 ns | 58.11 ns | 0.414 V | 0.415 V |
| 300 mA, 60 A, driver holding | 58.30 ns | 58.13 ns | 0.414 V | 0.415 V |
| 1000 mA (reset), driver holding | 18.75 ns | 17.43 ns | 0.997 V | 1.021 V |
| 300 mA, driver not holding | 58.63 ns | 58.11 ns | 1.825 V | 1.827 V |

Tolerances: 5 % on time for the chosen setting, 10 % for the reset
setting, 10 % on the bump, 5 % on charge. Unchanged from the old part.
The simulation uses typical RG only; the 0.84 V worst case is a hand
figure.

![One switching edge](edge.png)

### Why the numbers do not match exactly

- **The reset case is 7.6 % slower than the hand figure.** The hand
  method sends all the gate current into the gate-to-drain capacitor.
  But the channel also has to charge the output capacitance of both
  MOSFETs, about 13 nF. At 2.9 V/ns that takes 39 A, more than the 30 A
  load, so the gate has to climb further first and the corners of the
  edge are rounded. At 300 mA the extra is 12 A and the effect is about
  1 %. This is why that case has the wider tolerance.
- **The hand bump for the reset case allows for the gate's own time
  constant** (1.4 Ω × 9.54 nF = 13 ns), because the edge is only 17 ns
  long. Without that the hand figure would be 1.4 V.

## Part B: overcurrent

### The idea

The driver has no current sensor of its own for protection. It watches
two voltages and shuts the bridge down if either stays too high for
longer than a **deglitch time** (a short wait, so that a spike does not
count):

- **VDS**: the voltage across a MOSFET while it is on. A MOSFET that is
  on behaves like a small resistor (its **on-resistance**), so voltage
  = current × on-resistance.
- **The shunt**: the voltage on the driver's shunt input. Not used any
  more; see "The shunt trip" below.

### VDS thresholds as currents

Sixteen thresholds from 0.06 V to 2 V, each ±10 % at 0.2 V and above
(DRV page 16; table 17, page 62). Deglitch time 1, 2, 4 or 8 µs (same
places).

On-resistance: 2.0 mΩ typical and 2.4 mΩ maximum cold, at 100 A (FET
page 3). FET page 5, figure 4-8, read by eye on the 10 V curve: 1.7
times that at 125 °C, 1.9 at 150 °C and 2.1 at 175 °C. So 60 A makes
0.12 V across a typical cold MOSFET and 0.30 V across a worst-case one
at 175 °C. The threshold must sit above the second, and then a cold
MOSFET needs far more current to reach it.

**The MOSFET's limit is now 175 °C** (FET page 1, "Operating Junction
−55 to 175"), not 150 °C. So the trip must not fire below 66 A all the
way to 175 °C.

**Ripple.** The motor's current is not smooth. It ramps up and down
inside every PWM period; the size of that swing is the **ripple**.
[Lesson 10](../10_current_sensing)'s script prints a swing of 12 A for
this motor, so when the average is at the 60 A limit the MOSFET carries
60 + 6 = **66 A** at the top of each ramp. The top lasts far longer than
the deglitch time, so the trip has to clear 66 A, not 60. The 12 A is
lesson 10's figure, for one speed (6000 RPM); it was not worked out
again here.

| VDS_LVL | Lowest threshold | Earliest trip, 175 °C | 150 °C | 125 °C | Latest trip, cold |
|---|---|---|---|---|---|
| 0.2 V (0101b) | 0.18 V | 36 A | 39.5 A | 44 A | 110 A |
| 0.3 V (0110b) | 0.27 V | 54 A | 59 A | 66.2 A | 165 A |
| **0.4 V (0111b), recommended** | 0.36 V | 71.4 A | 79 A | 88 A | 220 A |
| 0.5 V (1000b) | 0.45 V | 89 A | 99 A | 110 A | 275 A |

"Earliest" is the lowest threshold with the highest resistance. "Latest"
is the highest threshold with the typical cold resistance. The datasheet
gives no minimum resistance, so the true latest trip is higher still.

Read against 66 A:

- **0.3 V clears it only up to about 125 °C**, by 0.3 %. That is less
  than the error of reading a curve by eye, and well short of 175 °C. It
  could shut the bridge down during exactly the burst it is meant to
  allow. On a balancing robot a false trip is a fall.
- **0.4 V clears it up to 175 °C,** by 8 %.

**0.4 V is recommended.** The latest cold trip is 220 A, the same as the
old part's at 0.8 V (the resistance halved and so did the setting). With
the 6 A gained during the deglitch time that is 226 A, a little over
half the MOSFET's 400 A pulse rating (FET page 1, pulses up to 100 µs).
The script requires it to be under the whole rating, and prints "under
half" as INFO; that half was this lesson's own margin, with no source,
and was relaxed while the old part was fitted.

**The gap.** 60 A is allowed. The trip comes somewhere between 71 A and
220 A depending on temperature and the individual part. That is too wide
to be a current limit. It protects against a short circuit and nothing
else.

### The shunt trip (out of use since 2026-11-27)

Since entry 25 of board/decisions.md, each shunt sits in the motor wire
and is read by its own INA240. The driver's amplifiers are unused, and
its SP pins are tied to ground, as its datasheet says to do then (DRV
section 8.3.1.4.4, page 38). The shunt trip compares "the voltage on the
SP input" (DRV page 51) with its threshold. With SP grounded that voltage
is always zero, so **the shunt trip cannot fire.** This lesson now
recommends DIS_SEN = 1, "Sense overcurrent fault is disabled" (DRV page
63, table 18), so the register says what is true. Leaving it at 0 would
do no harm. No reference, design decision.

What this section found for the old low-side shunt, kept because it is
why the move cost nothing here: the lowest threshold, 0.25 V, on
0.5 mΩ is 500 A, above the MOSFET's 400 A pulse rating. No setting
fitted. `run.py` still prints that arithmetic, marked as history.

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
| 0x04 | Gate Drive LS | **0x643** (was 0x543) | CBC = 1; TDRIVE = 10b (2000 ns); IDRIVEP_LS = 0100b; IDRIVEN_LS = 0011b | 61, table 16 |
| 0x05 | OCP Control | **0x328** (0x327 from 2026-11-27, 0x12B before) | TRETRY = 0; DEAD_TIME = 11b (400 ns); OCP_MODE = 00b (latched); OCP_DEG = 10b (4 µs); VDS_LVL = 1000b (0.5 V) | 62, table 17 |
| 0x06 | CSA Control | fields only | LS_REF = 0 (low-side VDS measured from SH to SP, which is now ground); **DIS_SEN = 1** (was 0). The gain and reference fields belong to the unused amplifier, not to this lesson | 63, table 18 |

**Do not rely on the reset values.** Three reasons:

- At reset both gate currents are at their maximum, 1 A and 2 A (DRV
  pages 60 and 61). For this MOSFET that is a 3 V/ns edge and a
  worst-case bump of 2.8 V, above the lowest threshold even cold.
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
- **Stray inductance of the board and of the D2PAK.** It decides the
  voltage spikes and the ringing, and so how fast the edges may really
  be. The 10 nH above is assumed. The 75 V braking case (93 V at 300 mA)
  leaves little room if the real figure is larger.
- **The body diode's stored charge.** When the high side turns on, the
  low-side diode has to be swept clear first: 548 nC for this part (FET
  page 3, at 100 A and 300 A/µs), against 249 nC for the old one. The
  simulation's diode has none. It adds heat and a current spike.
- **Capacitances that change with voltage.** The model's are constant.
  The real edge starts slower and ends faster than the simulated one.
  The total time, which follows from charge, is what the model keeps.
- **The MOSFET's gain.** The model's channel strength comes from the
  charge figures. The datasheet's own gain figure (329 S at 100 A, FET
  page 3) is about 2.3 times what this model has there (142 S), so the
  current may move over faster than the "current" column says, and the
  turn-off di/dt behind the spike estimate may be higher.
- **The driver's pull-down as a real circuit.** It is simulated as a
  perfect short, or as absent. The datasheet gives its strength as a
  current (2 A) and no resistance, so the true bump is somewhat above
  the "holding" figure.
- **The lowest threshold when hot.** Figure 4-6 gives the typical part
  only. The minimum at 125 to 175 °C is this lesson's scaling, not a
  datasheet figure. Whether RG changes with temperature is not given.
- **Spread in the driver's currents and times.** The datasheet gives
  typical values only for IDRIVE, TDRIVE, tDEAD, the deglitch time and
  the gate supply's 25 mA.
- **Unverified:** the gate voltage at which the handshake decides a
  MOSFET is off; whether the VDS check is paused during TDRIVE; how the
  driver's dead time combines with any dead time the FPGA adds; the
  gate drive voltages at 48 V (the datasheet's table stops at 15 V and
  refers to curves that were not read); on-resistance at the high side's
  10.5 V rather than 10 V.
- **Copper in the VDS measurement.** The low-side monitor reads from the
  phase node to SP, which is now the ground copper. Any copper or via
  resistance in that path adds to the MOSFET's and makes the trip
  earlier. Not worked out from the layout.
- **The 60 A limit itself.** This lesson shows the driver cannot enforce
  it. The FPGA's limit, from the measured current, is a later lesson.
- **Dead time's effect on the motor's current waveform.** Dead time
  distorts the voltage the motor sees; 400 ns is 0.8 % of a 20 kHz
  period. That is a control topic. Lesson 10's timing window used the
  old 100 ns and has not been redone.
- **Ripple at other speeds and loads.** The 12 A swing is one figure
  from lesson 10. If the switching frequency or the motor changes, the
  66 A changes with it.

## History: the CSD19532Q5B, until 2026-11-27

The same method, applied to the part this board had before (SLPS414B;
Qg 48 nC, Qgd 8.7 nC, Qgs 13 nC and Qg(th) 9.5 nC at 50 V and 17 A;
RG 1.2/2.4 Ω; threshold 2.2 V minimum; 4.9 mΩ maximum, 2.0 times at its
150 °C limit), gave:

- At 300 mA: a 29 ns edge (1.74 V/ns), worst bump 0.72 V, 1.2 W of
  switching heat at 30 A and 20 kHz. Undriven bump 2.31 V; Qgd/Qg(th)
  0.92.
- TDRIVE 1000 ns (01b), DEAD_TIME 100 ns (01b) against a 43 ns tail.
- VDS_LVL 0.8 V (1011b): earliest trip 73.5 A at 150 °C, latest 220 A
  cold. Before ripple was counted, 0.7 V had been recommended.
- Simulated rise times 29.95 ns (300 mA) and 9.60 ns (reset), bumps
  0.359 V and 0.997 V, all within tolerance; 47.5 nC to a 10 V gate
  against the datasheet's 48 nC.
- Register words 0x343, 0x543, 0x12B (or 0x12A for 0.7 V).

`run.py` keeps the old part's figures in `OLD_FET` and prints the
comparison at the end of Part A.
