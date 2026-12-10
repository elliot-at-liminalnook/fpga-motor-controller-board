# Lesson 08 on the two-channel board

**What to take away:**

- **The two-channel board, as coded today, does not meet this lesson.** `python3 dual.py` ends with
  `SOMETHING FAILED` (3 checks fail, 49 pass). That is left as it is on purpose.
- **Why:** the lesson's main finding was "firmware must write four registers before it enables the bridge".
  The FPGA does not. `fpga/dual/rtl/dual_top.v` holds the gate driver's chip select high
  (`assign cs_drv_n = 2'b11;`), so each gate driver runs on the settings it wakes up with.
- **What that means:** the driver pushes 1 A into each gate, not the 300 mA the lesson chose. The rising phase
  node then lifts the gate that should stay off by up to **1.8 V**. A MOSFET's lowest threshold is 2.2 V cold and
  an estimated 1.06 V at 175 °C. So a warm MOSFET could conduct for a moment at every edge, with both switches of
  the pair on. That is shoot-through, the thing this lesson is about.
- **The circuit needs no change.** The wires for writing the registers are drawn. The change is in the FPGA: write
  five words after **every** enable. It is given exactly under "The change proposed".
- **One of the lesson's own words is wrong for this board.** The lesson's overcurrent level, 0.5 V (word 0x328),
  was chosen for 66 A. This board runs to 80 A. A hot MOSFET would reach 0.5 V at 79 A, before the board's own
  trip acts. The level has to go one step up, to 0.6 V (word **0x329**).
- **Sharing one bus between two channels changes nothing in this lesson's sums.** Each channel has its own gate
  driver and its own gate supply. What the shared bus does change is how much is behind a short: 1200 µF and the
  battery. That case is not worked out here.

Run it with `python3 dual.py` (about 8 seconds). It reads the board from `board/dual/circuit.py` and the FPGA's
figures from `fpga/dual` each time it runs.

## Words used

- **Half-bridge:** two MOSFETs in series across the battery. The point between them is the **phase node**.
- **Dead time:** the wait between telling one MOSFET off and the other on.
- **Shoot-through:** both MOSFETs of a pair conducting at once. The battery is shorted through them.
- **IDRIVE:** the current the gate driver pushes into a gate (IDRIVEP) or pulls out of it (IDRIVEN).
- **Bump:** the voltage the rising phase node pushes onto the gate that should stay off.
- **Threshold:** the gate voltage at which a MOSFET starts to conduct.
- **VDS trip:** the driver watches the voltage across a MOSFET that is on (current × its on-resistance) and
  shuts down if it stays too high.
- **Reset values:** what the driver's registers hold when it wakes, before anyone writes them.

Documents: **DRV** is TI's DRV8353RS datasheet (SLVSDY6A), **FET** is Infineon's IPB027N10N5 (Rev. 2.4). Pages are
PDF pages.

## What the board is, as read

| | Value | From |
|---|---|---|
| MOSFETs | 12 × IPB027N10N5 | `circuit.py` |
| Gate drivers | 2 × DRV8353RS, the version set by serial registers | `circuit.py` |
| Driver's shunt inputs | all on ground: its shunt trip can never fire | `circuit.py` |
| Driver's serial pins | wired to the FPGA, chip select with a 2.2 kΩ pull-up | `circuit.py` |
| Board's own overcurrent trip | 79.7 A; 82.0 A with parts 1 % out (the 1 % is assumed) | `circuit.py`: 10 k, 18.7 k, 10 k; 0.5 mΩ; gain 20 |
| Bus | 36 V low, 50.4 V full, trip at 60.3 V; 12 × 100 µF | `circuit.py` |
| PWM | 20 kHz; dead time 15 clocks of 36 MHz = 417 ns | `dual_top.v`, `tang25k.sdc` |
| Driver's registers | **never written** | `dual_top.v` |

## The driver's reset values against the lesson's

| Setting | At reset (as built) | The lesson | DRV page |
|---|---|---|---|
| IDRIVEP, into the gate | **1000 mA** | 300 mA | 60, 61 |
| IDRIVEN, out of the gate | **2000 mA** | 300 mA | 60, 61 |
| TDRIVE | 4000 ns | 2000 ns | 61 |
| Driver's own dead time | 100 ns | 400 ns | 62 |
| VDS level | 1.0 V or 0.6 V (the page contradicts itself) | 0.5 V | 62 |
| On a trip | tries again by itself; stops one half-bridge only | stays off; stops all three | 59, 61, 62 |

**Once is not enough.** "In sleep mode all the device registers will reset to their default values" (DRV p53).
The driver sleeps when its ENABLE pin is low for 1 ms (p12). On this board that pin goes low on every stop and
every trip. So the words have to be written after every enable, not once at power-up.

## Results: hand rules

| Rule (the lesson's) | As built | With the proposed words |
|---|---|---|
| The FPGA writes the registers | **FAIL** | (this is the change) |
| Bump, worst gate resistance ≤ half the lowest cold threshold (1.10 V) | **FAIL: 1.80 V** | 0.54 V |
| The same bump ≤ lowest threshold estimated at 175 °C (1.06 V) | **FAIL: 1.80 V** | 0.54 V |
| Current into the held-off gate ≤ half the driver's 2 A pull-down | 1.00 A, just | 0.30 A |
| TDRIVE ≥ twice the time to charge a gate | 4000 ns ≥ 298 ns | 2000 ns ≥ 996 ns |
| FPGA's dead time ≥ twice the time to empty 100 A's worth of gate charge | 417 ns ≥ 37 ns | 417 ns ≥ 247 ns |
| Gate supply: 3 × 149 nC × 20 kHz ≤ 25 mA | 9.0 mA | 9.0 mA |
| VDS trip clears 85.4 A at 175 °C | 158 A or 94.8 A | 94.8 A |
| VDS trip's latest point ≤ the MOSFET's 664 A pulse rating | 462 A or 283 A | 283 A |

By a straight line between the 25 °C and 125 °C figures, the 1.80 V bump is above the lowest threshold from about
87 °C. That needs three worst cases together: the highest gate resistance, the lowest threshold and a warm part.
A typical part (1.2 Ω, 3.0 V) has a bump of 1.1 V and room to spare. The failure is in the margin, not a
certainty.

Two more figures, printed but not counted as pass or fail because they rest on an **assumed** 10 nH of stray
inductance (the lesson's assumption; no layout figure exists):

| Turn-off spike at 80 A | As built (2 A out of the gate) | Proposed (300 mA) |
|---|---|---|
| Current falls in | 6 ns | 38 ns |
| Spike | 139 V | 21 V |
| On top of the 60.3 V trip level, on a 100 V part | **199 V** | 81 V |

The real spike as built would be lower than 139 V, because nothing switches 80 A in 6 ns through a real package.
The point stands: at 2 A the edge is as fast as the MOSFET can go, and the lesson chose 300 mA to avoid that.

## Results: one hand-over, simulated

The lesson simulated the second half of a hand-over only (the high side turning on). `dual.py` simulates the
whole of it at 76 A: low side told off, the FPGA's 417 ns, high side told on. The netlist of the first case is
kept as [dual_handover.cir](dual_handover.cir).

| Case | Rise time: sim / hand | Bump: sim / hand | Both gates below threshold: sim / hand | Diode heat, one edge: sim / hand |
|---|---|---|---|---|
| As built, 50.4 V | 23.6 / 23.6 ns | 1.10 / 1.10 V | 409 / 408 ns | 28.9 / 28.9 µJ |
| As built, 60.3 V | 28.1 / 28.2 ns | 1.14 / 1.15 V | 409 / 408 ns | 28.9 / 28.9 µJ |
| Proposed, 50.4 V | 78.5 / 78.7 ns | 0.37 / 0.37 V | 279 / 278 ns | 21.3 / 21.1 µJ |
| Proposed, 60.3 V | 93.7 / 93.9 ns | 0.37 / 0.37 V | 279 / 278 ns | 21.3 / 21.1 µJ |
| Proposed, 36 V, driver not holding | 56.4 / 56.6 ns | 2.03 / 2.04 V | 279 / 278 ns | 21.3 / 21.1 µJ |

Tolerances: 5 % on time (10 % for the 1 A cases), 10 % on the bump, 5 % on the gap and the heat. The largest
difference is 1.2 %. In every case the current through the low-side channel after the high side is told on is
0.00 A.

The simulated bumps use the typical gate resistance (1.2 Ω). The 1.80 V worst case is a hand figure.

One case is shown and not compared: at 60.3 V with the driver **not** holding the off gate, the two capacitors
alone would lift it to 3.38 V, above the typical 3.0 V threshold, and the model's low side conducts 5 A for a
moment. The driver's hold is what prevents this at the top of the bus range.

![One hand-over](dual_handover.png)

**Why sim and hand agree so closely.** The model's capacitors are made from the same datasheet charges as the
hand sums. So the simulation checks the arithmetic and the reasoning (that the hold holds, that no current
crosses, that the gap is what the sums say). It does not check the datasheet, and it is not a measurement.
`board/reviews/lessons-review.md` said the same of the lesson's own simulation.

## What it found

1. **The registers are not written.** See the top of this page. Three checks fail because of it.
2. **They would be lost at every stop.** Writing once at power-up, as the lesson's wording suggests, would not
   be enough on this board (DRV p53).
3. **The lesson's VDS level is too low here.** 0.5 V trips a hot MOSFET at 79.0 A. This board's own trip acts at
   79.7 A (82.0 A with parts 1 % out), and the current rises about 3.4 A more before the gates act. So the driver
   could trip first, at a current the board is meant to allow. 0.6 V trips no lower than 94.8 A (11 % clear).
4. **The FPGA's dead time alone is enough as built, and just enough with the proposed words.** At 2 A a full
   gate is below threshold in 63 ns; 417 ns covers that 6.7 times. At 300 mA, with the most gate charge the
   datasheet allows, it takes 417 ns: covered once, not twice. With the proposed words the driver's own
   handshake (it will not turn one MOSFET on until the other's gate is really low, DRV p36) is relied on.
5. **Dead time costs 1.17 W in the body diode per half-bridge at 76 A** (0.92 V × 76 A × 2 × 417 ns × 20 kHz),
   and 1.7 % of each period. If the driver's 400 ns is **added** after its handshake, that becomes about 2.2 W
   and 3.2 %. The datasheet does not say which. **Unverified.**
6. **`sim/14_closed_loop/netlist.py` has `drv_dead: 100e-9` marked "ASSUMED: its reset setting was not read".**
   It is now read: 100 ns is the reset value (DRV p62, the picture and the table agree on this field).
7. **Two channels on one bus change none of these sums.** The gate supply's limit (25 mA) is each driver's own.

## The change proposed

**In `fpga/dual/rtl` (not in the circuit).** After the driver's ENABLE goes high, wait 1 ms (DRV p18, "SPI ready
after enable"), then write these five 16-bit words on the channel's serial bus with `cs_drv_n` low, before any
PWM. `channel_core.v` already holds the PWM for 1.2 ms after enable (`WAKE = 24`); the words fit in the last
0.2 ms of that (five words at the converter link's 9 MHz take about 12 µs). Then drop this line of `dual_top.v`:

    assign cs_drv_n = 2'b11;

| Register | 11-bit word | 16-bit word sent | What it sets |
|---|---|---|---|
| 0x02 Driver Control | 0x400 | 0x1400 | a trip stops all three half-bridges |
| 0x03 Gate Drive HS | 0x343 | 0x1B43 | 300 mA in, 300 mA out |
| 0x04 Gate Drive LS | 0x643 | 0x2643 | TDRIVE 2000 ns; 300 mA in, 300 mA out |
| 0x05 OCP Control | **0x329** | 0x2B29 | dead time 400 ns; a trip stays off; 4 µs; **0.6 V** |
| 0x06 CSA Control | 0x2A3 | 0x32A3 | the reset word with the shunt trip off |

The 16-bit word is a 0 for "write", the 4-bit address, then the 11 bits (DRV p55). The driver takes data on the
falling edge of the clock (p55), wants chip select high for 400 ns between words and a clock no faster than
10 MHz (p18).

Three things for the owner to decide or have looked at:

- **The driver's own dead time, 400 ns or 100 ns.** 400 ns is the lesson's cautious choice. If it adds to the
  FPGA's 417 ns it doubles the diode heat (finding 5). With 100 ns the word is 0x129. This needs the datasheet's
  maker or an oscilloscope to settle.
- **Reading the words back.** The lesson says firmware should read each register back and refuse to run if it
  differs. The driver's data output is open-drain with a 4.7 kΩ pull-up, which is slow to rise. Whether it
  reads correctly at 9 MHz is not worked out.
- **Room in the FPGA.** The design was 98 % full at `board/decisions.md`, 38. A five-word writer is small, but it
  has not been fitted.

If the FPGA cannot do it, the alternative is a different part: the DRV8353RH takes its settings from resistors
on four pins (300 mA is "IDRIVE = Hi-Z", DRV p13). Its VDS levels have nothing between 0.4 V and 0.7 V
(p16), its dead time is fixed at 100 ns and it always retries (p13, p50). That is a circuit change and is not
proposed.

## What this does not cover

- **Nothing is measured.** Every figure is from a datasheet or a simple model.
- **Stray inductance** of the board and the package. The spike figures assume 10 nH. No layout figure exists.
- **The body diode's stored charge** (166 nC typical at 100 A, FET p5). The model's diode has none. It adds a
  current spike and heat at every hard turn-on.
- **The driver's own handshake and dead time.** The simulation has the FPGA's 417 ns only. How the driver's
  dead time combines with it is not in the datasheet.
- **Current flowing into the bridge.** Only the direction of the lesson is simulated (current leaving the phase
  node, the high side switching hard). The other direction, where the low side switches hard, is the same sum
  by symmetry and was not run.
- **A short inside the bridge.** The bus holds 2.18 J at 60.3 V and the battery can add about 1000 A. Whether a
  MOSFET lives through the 2 to 4 µs before the driver acts is not worked out. Nor is what the reset "try
  again" mode does to a shorted bridge.
- **Whether the FPGA holds a brief fault.** At reset the driver clears its own fault at the next PWM edge. The
  FPGA drops its run request while the fault line is low; whether it stays stopped after the line comes back
  was not read.
- **Three readings off drawn curves are the lesson's**, not read again: on-resistance against temperature (FET
  p8, diagram 9), threshold against temperature (diagram 10), charge to threshold (p9, diagram 14). The lowest
  threshold when hot is the lesson's own scaling, with no datasheet figure behind it.
- **Tolerances of the trip's resistors.** 1 % is assumed; `circuit.py` gives none. The amplifier's offset is not
  counted.
- **The motor.** The 32 µH (two windings of 16 µH) is the motor of `sim/14_closed_loop`. A motor with less
  inductance lets the current rise further before either trip acts.
- **Heat.** Whether 1.17 W (or 2.2 W) per half-bridge fits is lesson 06's question, not this one's.
- **Spread in the driver's currents and times.** The datasheet gives typical values only.
- **The contradiction on DRV p62** (the reset VDS level and deglitch time). Both readings are carried. Writing the
  register makes it not matter.
