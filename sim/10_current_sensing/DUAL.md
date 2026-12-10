# Lesson 10 on the two-channel board: measuring current

**What to take away:** lesson 10's blind spot is not on this board. The
shunts are in the motor wires now, so every current is visible all the
time, and the two readings the current loop uses (phases A and B, taken
at one instant) are within 0.25 A of the true current up to 72 % of full
voltage and within 0.4 A at full voltage, at 60 A. The chain reads
−160 to +145 A, so the 76 A the board holds and the 80 A trip both fit.
**One fault was found, in the FPGA's code and not in the circuit:** a
constant that corrects phase C's reading assumes C is read 5.3 µs after
A and B. It is read 1.97 µs after. `dual.py` fails on that line until it
is changed. Nothing in the circuit has to change.

Run it with `python3 dual.py`. It takes about 16 seconds and needs
ngspice and Verilator. `make check` runs it (every `sim/*/dual.py`
since 2026-12-10). **It exits 1 today: 68 checks pass, 1 fails.**

![What the converters see, and how far off the readings are](dual_current_sensing.png)

## What changed since lesson 10

Lesson 10 studied a shunt under each low-side MOSFET, read by the
amplifiers inside the gate driver. `board/dual/circuit.py` draws this
instead (the script reads every value from it when it runs):

    bridge output ─> shunt ─> motor      shunt ─> INA240A1 ─> 1 kΩ, 1 nF ─> ADS7038 ─> FPGA
                     0.5 mΩ                       ×20          (+15 nF        two per
                     four-terminal                              switched)      channel

- The gate driver's three amplifiers are tied off. The script checks
  that for both channels.
- Each channel has **two converters**. They share a clock and a chip
  select, so they sample at the same instant. Converter 1 reads A, then
  C. Converter 2 reads B, then the bus voltage.
- There are no isolators between the converters and the FPGA.

## Results

| | Lesson 10 (old board) | This board | Hand | Simulated |
|---|---|---|---|---|
| Range | ±140 A | −160 to +145 A | 145, 160 A | 145.1, 160.0 A |
| One count | 80.6 mA | 80.6 mA | 80.57 mA | 80.56 mA |
| Hardware trip | (lesson 08) | ±79.7 A, inside the range | 79.73 A | 79.73 A |
| Amplifier offset | ±6 A | ±50 mA | hand only | |
| Top of the range where all three can be read | 53 % of full voltage | no hard limit; settled readings up to 72 % | 0.7227 | 0.7227 |
| Wait before a reading is good | 7.55 µs from zero | 4.46 µs after a switching edge | 4.461 µs | 4.474 µs |
| How late the chain shows a current | 1.2 µs | 1.40 µs | 1.398 µs | 1.398 µs |
| Worst reading the loop uses | 3.2 A at 30 A | 0.24 A at 60 A; 0.12 A at 76 A | −0.23 A | −0.22 A |
| Phase C, read later | 2.1 µs later | 1.97 µs later: 2.1 A off at 60 A, 7500 rpm | −2.08 A | −2.07 A |
| Sampling capacitor | 0.45 A on every reading | 0.67 A at most, on phase C only | 6.67 mV | 6.69 mV |
| Slow filter setting | unusable (read 83 %) | reads the average, 7.5° late at 11 000 rpm | 7.535° | 7.535° |
| Fast setting, turning motor | | reads 1 % small | 0.9901 | 0.9901 |
| 1 mm of power copper in the sense loop | 14 % | cannot happen: ruled out by the netlist | 5.49 mV | 5.49 mV |

Operating points used: 76 A at 2000 rpm; 60 A at 7500 rpm, driving and
braking; 60 A at 5000 rpm on a 36 V battery; lesson 10's own 30 A at
6000 rpm; and 60 A at six depths of modulation up to full voltage
(11 700 rpm). Each at 72 rotor angles.

## 1. Range and resolution

    largest current into the motor   = (3.3 − 0.2 − 1.65) V / (20 × 0.5 mΩ) = 145 A
    largest current out of the motor = (1.65 − 0.05) V / (20 × 0.5 mΩ)      = 160 A
    one count = 3.3 V / 4096 / (20 × 0.5 mΩ) = 80.6 mA

The limits 0.05 V and VS − 0.2 V are the range the INA240's gain error
is stated for (INA240 page 5).

- **76 A** is 52 % of the smaller side. **The trip** (10 kΩ, 18.7 kΩ,
  10 kΩ give 0.853 V and 2.447 V) is at ±79.7 A, 55 %.
- **Gain 20 is the only one of the four INA240 gains that fits.** Gain 50
  stops at +58 A.
- The largest error at full current is the shunt's 1 %: 0.76 A.
- The converters' reference comes through a 2.2 Ω resistor. Their own
  supply current drops 2.4 mV across it, so zero current reads 1.5 counts
  high (0.12 A). The FPGA measures zero at each start, which removes it.
- The amplifier's inputs ride on the bridge's output. The bus trip is
  60.3 V; the amplifier is recommended up to 80 V (INA240 page 4).

## 2. The window is gone; a softer limit remains

In lesson 10 a reading started from zero each time the low-side MOSFET
turned on. Here the shunt always carries the motor current, so nothing
starts from zero. What changes when the bridge switches is the current's
**slope** (how fast it rises or falls). The amplifier and filter show a
steadily ramping current 1.40 µs late. When the slope changes, they need
time to settle onto the new ramp:

    largest change of slope = 2/3 × 50.4 V / 16 µH = 2.1 A/µs
    time to within half a count = 1 µs × ln(2.1 A/µs × 1.66 µs / 0.040 A) = 4.46 µs

The **quiet stretch** is the part of each PWM period when all three
bridge outputs are low and no slope changes. The FPGA reads A and B
1.61 µs after the middle of its PWM counter, and C 1.97 µs after that.
For all three to fall in a settled quiet stretch, it must reach 3.47 µs
either side of the middle. That holds while the highest duty cycle is
under 86.1 %, which is **72 % of full voltage** (about 8200 rpm at 60 A).

**Above 72 % the readings are still real.** That is the difference from
lesson 10. The simulation reads A and B within 0.27 A at 80 and 90 % and
within 0.40 A at 100 %, at 60 A.

**The 100 kΩ resistor costs 1 % when the motor turns.** It keeps the
switched 15 nF charged (a fix from lesson 14). At a standstill it changes
nothing. Above about 100 Hz of current the 15 nF cannot follow, and takes
1/101 of the signal: 0.59 A at 60 A. `circuit.py` already says "1 %";
this is that 1 % in amps. It is not a fault. It is as large as the
shunt's tolerance. 1 MΩ would cost 0.1 % (hand only, see below).

**The slow setting** now reads the true average. But it is 16 µs late:
7.5° at 11 000 rpm, which puts 7.9 A of a 60 A current on the wrong
axis. The hardware trip sees the same filtered signal, so it is 16 µs
slower too. It is for slow motors, as `channel_core.v` says.

## 3. Two converters, three currents

**A and B are read at one instant, in the quiet stretch.** Their worst
error at the points tried is 0.24 A. By hand: the reading shows the
current 0.2 µs before the true middle of the quiet stretch (the gate
driver's 200 ns and half the dead time move the middle), and the slope
there is back-EMF divided by inductance:

    60 A, 7500 rpm: (16.2 V + 2.5 V) / 16 µH = 1.17 A/µs × 0.195 µs = 0.23 A

**Phase C is read 1.97 µs later**, and the current has moved on:
1.17 A/µs × 1.78 µs = 2.1 A. The loop does not use C. It works C out
from A and B. C is used only by the check that the three currents add
to zero, which allows 5 A for 16 periods in a row.

**The sampling capacitor** inside the converter still pulls the 1 nF
filter capacitor when it changes input (lesson 10, section 3). Now that
touches only C: 0.67 A at worst, 861 ns after the change. A and B are
connected 47 µs before they are sampled.

**The middle value is not quite the period's average.** The back-EMF
turns while the duty is held, so the current curves: up to 0.94 A between
the two at 60 A and 7500 rpm (hand 0.67 A without dead time, simulated
0.72 A). This belongs to 20 kHz PWM on a 16 µH motor, not to the sensing
chain. Lessons 14 and 15 already run with it.

## The fault found

`fpga/dual/rtl/channel_core.v` moves phase C's reading back to A and B's
moment before adding the three. It uses `C_LATE = 27`, which is 27/256 of
a period: 5.27 µs. Its comment says "5.3 us".

The converter link it sits beside, `ads7038_link.v`, samples C **71
clocks = 1.97 µs** after A and B: chip select high for 22 clocks, 12 bits
of 4 clocks, one clock to latch. The script counts this by hand and
measures it by running the Verilog in Verilator. Both give 71.

That is 10.1/256, not 27/256. The script's failing line:

    FAIL  FACT channel_core.v moves phase C's reading back by C_LATE = 27 / 256 of a period = 5.27 us
          (its comment: '5.3 us'). The link it sits beside samples C 1.97 us after A and B, which is
          10.1 / 256. They should agree within 1

**What it costs.** The sum the FPGA checks, worst over a turn, at 60 A:

| Depth of modulation | C_LATE = 27 (as built) | 10 | 0 |
|---|---|---|---|
| 0.5 | 2.23 A | 1.85 A | 1.73 A |
| 0.7 | 3.16 A | 2.59 A | 2.46 A |
| 0.9 | 3.78 A | 3.25 A | 2.94 A |
| 1.0 | 4.27 A | 2.69 A | 3.50 A |

At 70 A (the winding limit after reset) and full voltage, with the
sampling capacitor's worst case added, the sum as built reaches 5.02 A:
just over the 5 A limit, at 1 % of rotor angles. The check waits for 16
periods in a row and the rotor turns 24° each period there, so **no false
stop is expected**. What is lost is the margin: 4.3 A of 5 A is used
with nothing wrong.

**Why the correction helps so little even when right.** C_LATE takes off
how far the current *turned* between the two readings. But most of what
moved C is the slope inside the quiet stretch, which follows the back-EMF.
The two are a quarter turn apart, so one cannot cancel the other.

**Proposed change** (not made: the FPGA's code was not this lesson's to
edit). In `fpga/dual/rtl/channel_core.v`, line 35:

    parameter signed [7:0] C_LATE = 8'sd27,               // 5.3 us of the 50 us period, in 256ths
    ->
    parameter signed [7:0] C_LATE = 8'sd10,               // 1.97 us (71 clocks: the link's GAP + 12 x DIV + 1) of the 50 us period, in 256ths

and "5.3 us" in the comments at lines 13 and 108 becomes "2.0 us". The
same figure is in `board/decisions.md` (entries near lines 933 and 984)
and `sim/15_limits/README.md` (change 3). Lessons 14 and 15 must be run
again after the change; this lesson was not allowed to run them. If
lesson 20's `GAP = 23` is adopted, the frame is 72 clocks and the
constant is still 10.

## 4. Kelvin connection

Lesson 10 found that nothing forced the sense tracks to start at the
shunt. Here the shunt is a four-terminal part. Each amplifier input is on
a net of its own that touches only the shunt's sense pad. The script
checks this for all six shunts. In the footprint the sense pads are thin
fingers that meet the power pads at their inner edges.

What it saves, with this board's 70 µm copper and 76 A:

    0.246 mΩ per square × 1 mm / 3.4 mm = 0.072 mΩ = 14 % of the shunt = 11 A at 76 A

## An option, not a fault

Change the 100 kΩ that keeps the 15 nF charged to 1 MΩ (`circuit.py`,
the line `R(sense, "100k", m(f"CURR_{p}"), m(f"CF_{p}"), ...)`). The 1 %
loss at speed becomes 0.1 %. The capacitor then takes 75 ms to charge
after power-on, not 7.5 ms. **Not simulated:** whether the filter change
of lesson 14 still passes with it, and the switch's own leakage (the
SN74LVC1G66 datasheet was not read for this). The owner decides.

## What is checked

`dual.py` prints PASS or FAIL for each figure with the hand value, the
simulated value and the tolerance. FACT lines check the netlist or the
Verilog. Lines marked "must not exceed the bound" compare a simulated
error with a hand-worked worst case. FINDING lines do not change the exit
code.

Tolerances wider than 2 %:

- **Reading errors, 0.2 A.** In amps, as in lesson 10, because some are
  near zero. Covers rounding to a count (0.04 A) and the slope bending as
  the rotor turns.
- **The three added, 0.3 A.** Three readings' rounding, and C's reading
  from the period before.
- **Average less middle value, 0.1 A.** The hand figure treats the slope
  as changing evenly through the period. This one line is simulated
  without dead time, because dead time near a current's zero crossing
  adds up to 0.25 A that the hand figure does not have. Both numbers are
  printed.
- **Bounds above 72 % depth.** The hand bound (7 to 18 A) is far above
  what is simulated (0.4 and 3.1 A). It shows only that nothing is
  wildly wrong. The simulated figures are the result there.

## Where the figures come from

| Figure | Source |
|---|---|
| Shunt, amplifier part, filter, trip divider, reference resistor, which pin goes where | `board/dual/circuit.py`, read when the script runs |
| Clock divider, sample moment, C_LATE, limits | `fpga/dual/rtl/*.v`, read as text; 36 MHz from `fpga/dual/tang25k.sdc` |
| Gains 20/50/100/200; gain error ±0.2 % for GND + 50 mV to VS − 200 mV; offset ±25 µV; drift 250 nV/°C; bandwidth 400 kHz; slew 2 V/µs; divider 0.1 % | INA240, TI SBOS662C, page 5 |
| Common mode −4 to 80 V recommended | SBOS662C, page 4 |
| Sampling capacitor 12 pF; offset, gain, INL | ADS7038, TI SBAS979C, page 5 |
| Acquisition 300 ns minimum; analog supply current 550 µA at most | SBAS979C, page 6 |
| Conversion 600 ns; clock to data 16 ns | SBAS979C, page 7 |
| Switch resistance 150 Ω | SBAS979C, page 14 |
| The next input is named in the first 5 bits | SBAS979C, page 26, figure 7-15 |
| Gate driver delay 200 ns, typical | DRV8353, TI SLVSDY6A, page 12 |
| MOSFET 2.7 mΩ at most | IPB027N10N5, page 4 |
| Motor 39 mΩ, 16 µH, 7 pole pairs | [lesson 05](../05_motor_plant/README.md) |
| 76 A held, 80 A trip, 70 A winding limit, speeds | [lesson 15](../15_limits/README.md) |
| Copper 70 µm outside | `board/dual/layout.py`, `STACK` |
| Copper resistivity 1.72×10⁻⁸ Ω·m | textbook figure, no reference |

No datasheet was downloaded.

## What this does not cover

- **The amplifier's disturbance at each switching edge.** The INA240's
  output jumps when its inputs jump by the bus voltage. That is lesson
  11's subject and is not in this simulation. It is the largest thing
  missing: lesson 11 found it can matter more than everything here when
  a reading falls close to an edge.
- **The amplifier at 3.3 V.** The INA240 table is for a 5 V supply. Its
  limits are taken relative to the rails, and bandwidth and offset are
  assumed the same at 3.3 V.
- **The amplifier as one lag.** Its real step response settles more
  slowly (9.6 µs to 0.5 %, page 5). Lesson 11 looks at that.
- **The other channel.** Two bridges share one bus. The second channel's
  switching edges, through the bus, ground or the layout, are not
  modelled. Each channel is simulated alone on a steady bus.
- **Switching noise and ringing** on the bridge output, and the 19.7 V of
  common-mode room it would use.
- **What the sampling capacitor holds between readings.** Not in the
  datasheet. 0.67 A is the worst case.
- **The 100 kΩ and 15 nF in the three-phase simulation.** The time
  simulation uses the plain 1 kΩ, 1 nF filter. The 1 % is checked on its
  own, in ngspice. The filter switch's resistance is not included.
- **The closed loop.** The three-phase simulation applies fixed voltages
  for four PWM periods. The FPGA's loop is not in it. Lessons 14 and 15
  have the loop.
- **Field weakening** and speeds above the battery's own top speed.
- **Where the sense tracks run on the layout.** The netlist and
  footprint are checked. The routed board is not.
- **Shunt heat.** With the shunt in the motor wire it carries current all
  the time. The shunt's datasheet is not in `docs/datasheets`, so its
  rating was not read here.
- **Noise.** Every figure is an offset, a delay or a limit.
- **The serial link's bit timing.** Done properly in lesson 20; only
  lesson 10's simple sum is repeated here.
