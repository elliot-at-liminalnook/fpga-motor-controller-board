# Lesson 10: measuring current, and when the board cannot

**What to take away:** the prototype channel can only see a phase
current while that phase's low-side MOSFET is on, and after it turns on
the reading needs about 7.6 µs to become true. At high speed the
low-side MOSFETs are on too briefly for that. With ordinary PWM, three
good readings are possible up to about 53 % of full voltage (roughly
7 000 RPM), and two good readings up to about 70 % (roughly 9 500 RPM).
**Above that, the top 30 % of the speed range has no trustworthy current
measurement.** Three smaller results: use amplifier gain 20; the slow
filter setting cannot be used for current at all; and 1 mm of the wrong
copper in the sense tracks would add 14 % to every reading.

Run it with `python3 run.py`. It takes about two seconds. It is not yet
in `make check`: that needs a line in the Makefile, which this lesson
was not allowed to change.

## The chain

All of it is in [circuit.py](../../board/channel/circuit.py).

    motor current ─> shunt ─> amplifier ─> filter ─> converter ─> SPI ─> FPGA
                     0.5 mΩ   ×20          1 kΩ,     12 bits      through
                                           1 nF                   isolators

- **Shunt.** A 0.5 mΩ resistor between each low-side MOSFET's source
  and ground. Current through it makes a small voltage: 0.5 mV per amp.
- **Amplifier.** Inside the DRV8353RS gate driver. It multiplies the
  shunt's voltage by its **gain**, which the FPGA sets over SPI to 5,
  10, 20 or 40. Its output rests at half of 3.3 V, so current in either
  direction can be shown. It is accurate only between 0.25 V and
  3.05 V.
- **Filter.** 1 kΩ into 1 nF (fast setting), or into 16 nF when the
  switch adds 15 nF (slow setting). [Lesson 03](../03_switchable_filter/README.md).
- **Converter.** An ADS7038. It turns a voltage between 0 and 3.3 V
  into a whole number from 0 to 4095. One step of that number is a
  **count**. It has one measuring circuit and eight inputs, so it reads
  one input at a time.
- **Isolators.** ISO776x chips that carry the SPI wires across the gap
  between the power side and the FPGA. Each crossing takes time.

Every datasheet figure used is listed with its page at the top of
[run.py](run.py) and in the table at the end of this page.

## 1. Range and resolution

**Range** is the largest current the chain can show. **Resolution** is
the smallest change it can show: one count.

    largest current = (1.65 V − 0.25 V) / (gain × 0.5 mΩ)
    amps per count  = 3.3 V / 4096 / (gain × 0.5 mΩ)

| Gain | Largest current | One count | 1 A is |
|---|---|---|---|
| 5 | ±560 A | 322 mA | 3.1 counts |
| 10 | ±280 A | 161 mA | 6.2 counts |
| 20 | ±140 A | 80.6 mA | 12.4 counts |
| 40 | ±70 A | 40.3 mA | 24.8 counts |

The amplifier's output limit comes before the converter's at every
gain. The script sweeps the current through a model of the chain and
finds the same figures.

**Gain 20 is the one to use.** It is also what the chip starts with.
Gain 40 stops at 70 A, and that is too close to 60 A, for two reasons
below: the offset, and the ripple in section 3.

**Errors, in amps, at gain 20:**

| Source | Size | From |
|---|---|---|
| Amplifier **offset** (it reads something at zero current) | ±6 A, before calibration | ±3 mV at its input ÷ 0.5 mΩ |
| Offset drift with temperature | 20 mA per °C, typical | 10 µV/°C |
| Amplifier gain, 19.4 to 20.6 | ±1.8 A at 60 A; ±30 mA at 1 A | ±3 % |
| Shunt | ±0.6 A at 60 A | 1 % part |
| Converter offset, gain, bend | ±0.16 A, ±0.25 A, ±0.10 A | ±2 counts, ±0.075 %, ±1.3 counts |

The offset is the surprise. 3 mV sounds small, but the shunt only makes
0.5 mV per amp. The chip calibrates itself at power-up. How much offset
is left afterwards is not in the datasheet. The firmware can find out:
while a low-side MOSFET is off, its shunt carries nothing, so whatever
the chain reads then is the offset.

## 2. The low-side window

This is the main result.

**Why there is a window.** The shunt sits under the low-side MOSFET.
Motor current flows through it only while that MOSFET is on. The rest
of the time the shunt carries nothing and the amplifier shows zero.
The **duty cycle** d is the share of each PWM period the high side is
on, so the low side is on for the rest:

    window = (1 − d) × 50 µs − dead time (100 ns, lesson 08)

At d = 50 % that is 25 µs. At d = 90 % it is 5 µs.

**Why the reading is late.** When the MOSFET turns on, the shunt's
voltage jumps from zero to its full value. The amplifier and the filter
each take time to follow. The reading is good when what is left of the
jump is under half a count.

The datasheet says the amplifier gets within 1 % in 1 µs at gain 20.
Treated as a single lag, that is a time constant of 1 µs / ln(100) =
0.217 µs. The filter is a second lag, 1 µs (fast) or 16 µs (slow).
After two lags in a row, what is left of a step is, late on:

    left = step × τf / (τf − τa) × e^(−t / τf)

For 60 A the step is 0.6 V, which is 1489 half-counts:

    fast: 1 µs  × ln(1489 × 1.277) = 7.55 µs
    slow: 16 µs × ln(1489 × 1.014) = 117 µs

The simulation steps both lags through time and gets 7.55 and 117 µs.

**The slow setting cannot be used for current.** 117 µs is more than
two whole PWM periods. The signal has gone back to zero long before the
filter catches up, so the filter shows a blend of the current and
zero. At 50 % duty it shows 83 % of the current, and the share changes
with duty. Lesson 03 treated the current signal as always present. On
this board it is not. The picture below shows it (orange).

**The budget.** One reading takes 2.1 µs (section 3). So, counted from
the moment the low-side MOSFET is told to turn on:

    three readings: 0.1 + 7.55 + 2 × 2.1 = 11.85 µs → d at most 76.3 %
    two readings:   0.1 + 7.55 + 1 × 2.1 =  9.75 µs → d at most 80.5 %

**From duty cycle to speed.** **Modulation depth** m is how much of the
available voltage the controller is using: m = 1 is the 29.1 V limit of
lesson 05. A faster motor needs more voltage, so m rises with speed,
and the highest duty cycle rises with m. With ordinary **centred** PWM
(space-vector modulation) the highest of the three duties reaches
0.5 + m/2. The three currents add up to zero, so two are enough: skip
the phase with the shortest window and work it out from the other two.
The second-highest duty only reaches 0.5 + 0.433 m.

| PWM | Phases read | Deepest m | Roughly |
|---|---|---|---|
| Centred | 3 | 0.526 | 7 100 RPM |
| Centred | 2, third worked out | 0.704 | 9 500 RPM |
| Flat-bottom | 3 | 0.763 | 10 300 RPM |
| Flat-bottom | 2, third worked out | 0.930 | 12 500 RPM |

The simulation gets the same limits a different way: it tries every
rotor angle at each depth and finds where a window first comes up
short. The RPM column is m × 13 445 RPM, lesson 05's top speed. It is
rough: it ignores the voltage lost in the winding.

**What this means.** Above the limit the motor still runs, but at some
rotor angles in every turn one or two readings are taken before they
have settled, and they are wrong. The controller would be steering on
wrong numbers exactly where the motor has least voltage to spare.

**Flat-bottom PWM** is one way to get further. It shifts all three
phase voltages down so that one low-side MOSFET stays on for the whole
period. The motor sees the same voltages between its wires. It has
costs this lesson did not study (heat shifts towards the low-side
MOSFETs, for one). It is a proposal, not a decision. The other way out
is in [decisions.md](../../board/decisions.md), decision 3: measure in
line with the motor wire, where the current is always visible.

## 3. One converter, three currents

**How fast can the SPI clock be?** The FPGA sends a clock edge. It
crosses an isolator (up to 18.5 ns). The converter answers with the
next data bit (up to 16 ns). The bit crosses an isolator back (18.5 ns).
If the FPGA reads on the opposite clock edge, as plain SPI does, that
53 ns plus the FPGA's own needs (3 ns, assumed) must fit in half a
clock period:

    fastest clock = 1 / (2 × 56 ns) = 8.9 MHz

**Use 8 MHz.** The simulation sends a 12-bit word through the delays at
rising clock speeds and finds the same limit. One reading is then 12
clocks plus the converter's 600 ns conversion: 2.1 µs. Three readings
span 4.2 µs from first to last.

**The sampling capacitor.** To read an input the converter connects a
12 pF capacitor to it for a moment. If that capacitor still holds the
last input's voltage, it pulls our 1 nF filter capacitor towards it by
12/1012 of the difference, and the 1 nF then refills through 1 kΩ. For
two currents 90 A apart that is a 10.7 mV dip, 13 counts. The frame
leaves 875 ns to recover, and 5.6 counts (0.45 A) are still missing.
Half a count would need 3.3 µs per reading. The datasheet does not say
what the capacitor holds between readings, so this is the worst case.

**The current is never still.** This motor's inductance is small
(16 µH). While all three low-side MOSFETs are on, nothing drives the
windings but the motor's own back-EMF, and each current ramps at

    slope = (back-EMF + R × i) / L
          = (13.0 V + 1.17 V) / 16 µH = 0.88 A per µs   (6 000 RPM, 30 A)

The current swings 12 A inside every PWM period. The controller wants
the value at the centre of the window, which is close to the average.
Each reading is taken some time after the centre, and the filter shows
it 1.2 µs late, so:

    error = slope × (time after centre − 1.2 µs)

The simulation switches three half-bridges into the motor of lesson 05
for four PWM periods and passes each shunt's signal down the chain.

| Rotor angle | Worst reading, hand | Simulation |
|---|---|---|
| Phase A at its peak | 1.70 A | 1.75 A |
| 30° later | 3.23 A | 3.26 A |

So the worst reading is about 3.2 A wrong at 30 A, or 11 %. Taking
turns is the smaller part of it (2.1 µs between readings is 1.9 A).
The larger part is the 7.6 µs wait for settling, which pushes every
reading past the centre. The error is predictable, so firmware could
correct it, but only by knowing the speed and the motor's inductance.

![What the motor does and what the board sees](current_sensing.png)

## 4. Kelvin connection

A **Kelvin connection** is a pair of thin tracks that leave from the
shunt's own pads and carry no power current, so the amplifier sees the
shunt's voltage and nothing else.

Suppose a sense track instead joins the power copper 1 mm away from the
pad. A sheet of copper has a resistance "per square" that depends only
on its thickness:

    35 µm copper: 1.72×10⁻⁸ Ω·m / 35 µm = 0.491 mΩ per square
    1 mm of a 6.8 mm wide path: 0.491 × 1 / 6.8 = 0.072 mΩ
    at 60 A: 4.3 mV, which reads as 8.7 A

That is 14 % of the shunt. The shunt is so small that a millimetre of
copper competes with it. Copper's resistance also rises with
temperature, so the error would not stay put.

The 6.8 mm is the width of the copper between MOSFET and shunt in
`layout.py`. The copper figure is the usual textbook value, assumed.
The simulation solves a grid of resistors for the same strip. It
agrees exactly, which only shows the arithmetic is right: the real
current does not spread evenly near a pad.

**On our board:** `circuit.py` ties the amplifiers' negative inputs to
the general ground net, and the positive inputs share a net with the
MOSFET's source current. Nothing forces the sense tracks to start at
the shunt. The datasheet log already lists this as not done.

## What is checked

`run.py` prints one PASS or FAIL line per figure, with the hand value,
the simulated value, the difference and the tolerance, and exits
non-zero if any fails. Lines starting FINDING are the conclusions about
the board. They do not change the exit code.

Tolerances looser than 2 %: none, except the reading errors in section
3, which are allowed 0.2 A. That is given in amps because the smallest
errors are near zero. It covers one count of rounding (0.08 A), up to
half a count of settling left over, and the ramp bending slightly as
the rotor turns.

## Where the figures come from

| Figure | Source |
|---|---|
| Gain 5, 10, 20, 40 and their limits; settling 0.25, 0.5, 1, 2 µs (typical); offset ±3 mV; drift 10 µV/°C; output linear 0.25 V to VREF − 0.25 V | DRV8353, SLVSDY6A, page 14 |
| Output centre VREF/2; slew 10 V/µs; bandwidth 1 MHz for the R parts | SLVSDY6A, page 15 |
| Gain 20 and VREF/2 at power-up | SLVSDY6A, page 63, table 18 |
| Calibration | SLVSDY6A, pages 44 and 45 |
| Dead-time settings | SLVSDY6A, page 13 |
| Sampling capacitor 12 pF; 12 bits; offset, gain, INL | ADS7038, SBAS979C, page 5 |
| 1 million readings a second at most; acquisition at least 300 ns; SPI clock up to 60 MHz | SBAS979C, page 6 |
| Conversion up to 600 ns; clock to data up to 16 ns | SBAS979C, page 7 |
| Switch resistance 150 Ω | SBAS979C, page 14 |
| 12 clocks per reading | SBAS979C, page 19 |
| Naming the next input in the first 5 bits ("on-the-fly" mode) | SBAS979C, page 26, figure 7-15 |
| Isolator delay 6 to 18.5 ns at 3.3 V | ISO776x, SLLSER1H, page 20 |
| Motor 39 mΩ, 16 µH, 7 pole pairs | [lesson 05](../05_motor_plant/README.md) |

## What this lesson does not cover

- **How the amplifier really settles.** The settling times are typical
  figures with no maximum, given once for the whole chip family. The
  same table gives our part (the R version) a bandwidth of 1 MHz where
  the others have 10 MHz. If the amplifier were as slow as 1 MHz
  divided by its gain, it would need 23 µs, not 1.6 µs, and every limit
  in section 2 would be much lower. **Unverified. Measure it on the
  first board.**
- **Switching noise.** When a MOSFET switches, the shunt voltage rings
  for a while. That adds to the wait. Not modelled.
- **Offset left after calibration.** Not in the datasheet.
- **What the sampling capacitor holds between readings.** Not in the
  datasheet. The 0.45 A is the worst case.
- **The converter's exact timing.** That the input changes after the
  fifth clock, and that the chip select must stay high for the whole
  600 ns conversion, are read from the datasheet's figures, not from a
  stated number. The second is the cautious reading.
- **The FPGA's input timing.** 3 ns is assumed. A design that reads
  later than the opposite edge could clock faster. Not worked out.
- **Dead time in the waveform.** The window budget includes it. The
  three-phase simulation switches instantly.
- **A smarter reading order.** The budget puts all readings inside the
  narrowest window. The wider windows open earlier, so their phases
  could be read first. That would gain a little.
- **Current in a MOSFET's body diode**, which also passes through the
  shunt, and current while a phase's low side is off.
- **Where the sense tracks join on the present layout.** Not inspected.
- **Whether flat-bottom PWM is acceptable.** Only its window was
  worked out.
- **Noise.** Every figure here is an offset, a delay or a limit. How
  much the readings jitter is not studied.
- **Copper's resistivity** and its 0.4 % per °C are textbook values
  with no reference.
