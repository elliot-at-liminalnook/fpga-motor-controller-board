# Lesson 11: measuring current in the motor wire

**What to take away:** with the shunt in the motor wire, every phase
current can be read in every PWM period at every speed. Lesson 10's
blind spot, the top 30 % of the speed range, is gone. That holds on one
condition: each phase must be read at whichever of the two quiet
moments in the period is further from its own last switching edge. Read
only at the middle of the period, the switching edge's disturbance
brings back a limit about as bad as lesson 10's. Other results: the
chain reads −160 A to +145 A. One count is 81 mA. The amplifier's offset
is now 50 mA, not 6 A. The reading is 1.4 µs late, which is 0.8° at top
speed. The shunt makes at most 1.8 W against a 6 W rating. The thinnest
margin is the amplifier's voltage limit: 80 V recommended against a
75 V bus ceiling.

Run it with `python3 run.py`. It takes about two seconds. `make check`
runs it, because the Makefile runs every `sim/*/run.py`.

## The decision this lesson works out

The owner decided on 2026-11-27 to measure current **in-line**: in the
wire between each half-bridge's switch node and the motor terminal,
not under the low-side MOSFET. The **switch node** is the point between
a phase's high-side and low-side MOSFETs. It is joined to the motor
wire. The chain becomes:

    switch node ─> shunt ─> motor     shunt ─> INA240A1 ─> 1 kΩ, 1 nF ─> ADS7038 ─> FPGA
                   0.5 mΩ                      ×20          (+15 nF        12 bits
                                                             switchable)

- **Shunt:** the same Bourns CSS2H-2512R-L500F, 0.5 mΩ.
- **Amplifier:** one TI INA240A1 per phase, gain 20, TSSOP-8, powered
  from the channel's +3.3 V. REF1 goes to ground and REF2 to the supply,
  so the output rests at half the supply (INA240 datasheet, section
  8.4.3.2, figure 8-6, page 14). The gate driver's own amplifiers are
  no longer used.
- **Filter and converter:** the same as lesson 10. The ADS7038 uses its
  own supply as its reference (ADS7038 datasheet, page 14). That supply
  is the same 3.3 V.

The owner chose to measure in the motor wire. The part, gain and supply
were then chosen for the owner, with the reasons in
[board/decisions.md](../../board/decisions.md), entry 25. No datasheet
chose them. This lesson checks what they give.

Some figures are read from lesson 10: the board's values, the motor,
top speed, PWM frequency, and the converter's errors and reading time.
`run.py` reads them from the text of lesson 10's `run.py`, so the two
lessons cannot drift apart, and lesson 10 is not run. The motor itself
comes from [lesson 05](../05_motor_plant/README.md), as in lesson 10.

## 1. Full scale

The amplifier's output is

    V_out = 1.65 V + 20 × 0.5 mΩ × I = 1.65 V + 10 mV per amp

The datasheet states the gain error only while the output is between
GND + 50 mV and VS − 200 mV (page 5). Here that is 0.05 V to 3.10 V.
Treat that as the usable range:

    largest positive current = (3.10 − 1.65) V / 10 mV per amp = 145 A
    largest negative current = (1.65 − 0.05) V / 10 mV per amp = 160 A

The converter would only reach its ends at ±165 A, so the amplifier
sets the limit. The script sweeps a current through a model of the
chain and finds where the reading stops following: 145.1 A and −160.0 A.

**60 A fits, with room for an overcurrent trip.** 60 A peak is 2.25 V.
The largest current in the simulations below, 60 A plus the PWM ripple
on top of it, is 66.5 A. A trip at around 100 A would still be inside
the linear range. Choosing that trip is not part of this lesson.

One caution. The table is measured at a 5 V supply. The limits are
stated relative to the supply rails, so this lesson assumes they hold
at 3.3 V. That is a reading of the datasheet, not a stated figure.

## 2. Resolution, offset, noise, gain error

A **count** is one step of the converter:

    one count = 3.3 V / 4096 = 0.806 mV   (ADS7038: 12 bits, page 5; 1 LSB = VREF / 2^N, page 15)
              = 0.806 mV / 10 mV per amp = 80.6 mA

This is the same as lesson 10 at gain 20.

**Noise.** The INA240's input noise is 40 nV per √Hz (typical, page 5).
How much of it gets through depends on the **noise bandwidth**: the
width of an ideal filter with a sharp edge that would pass the same
amount of noise. For two lags in a row, with time constants τ₁ and τ₂,
it is 1 / (4 (τ₁ + τ₂)). (A **lag** is a first-order filter. Its time
constant is how long it takes to get 63 % of the way after a step.)

    amplifier lag: 1 / (2π × 400 kHz) = 0.398 µs    filter: 1 kΩ × 1 nF = 1 µs
    noise bandwidth = 1 / (4 × 1.398 µs) = 179 kHz
    noise = 40 nV × √179 kHz = 16.9 µV = 34 mA r.m.s. = 0.42 counts

The script makes random noise of that density and passes it through
both lags. It gets 16.8 µV.

**Errors, in amps (hand only):**

| Source | Size | From |
|---|---|---|
| INA240 **offset** (what it reads at zero current) | 50 mA, maximum | 25 µV ÷ 0.5 mΩ, page 5 |
| Offset drift | 0.5 mA per °C, maximum | 250 nV/°C, page 5 |
| INA240 gain error | 0.12 A at 60 A | ±0.2 %, page 5 |
| Common mode at 75 V rather than the 12 V the table uses | 0.13 A | 120 dB minimum, page 5 |
| Mid-supply divider | 0.17 A | 0.1 % of 1.65 V, page 5 |
| Shunt | 0.6 A at 60 A | 1 % part |
| Converter offset, gain, bend | 0.16 A, 0.25 A, 0.10 A | ±2 counts, ±0.075 %, ±1.3 counts, ADS7038 page 5 |

Lesson 10's amplifier had a 6 A offset. This one has 50 mA, so the
converter's own offset is now the larger of the two. At full current
the shunt's 1 % is the largest error.

**Ratiometric.** The amplifier's resting output and the converter's
full scale both come from the same 3.3 V. If the supply is a little
high, both move together, and zero current still reads as the middle
code.

## 3. Common mode: the voltage the shunt sits at

**Common mode** is the voltage that both of the amplifier's inputs share,
measured from ground. Under the low-side MOSFET it was close to zero. In
the motor wire it is the switch node: it jumps between about −1 V and
the bus voltage 20 000 times a second. (It goes to −1 V while current
flows through a MOSFET's built-in diode. The CSD19532Q5B datasheet gives
1 V maximum at 17 A, page 3. The figure at 60 A was not read.)

| | Low end | High end |
|---|---|---|
| Switch node on this board | about −1 V | 75 V, the bus ceiling in use (board/questions.md item 3; board/STATUS.md) |
| INA240, recommended (page 4) | −4 V | 80 V |
| INA240, absolute maximum (page 4) | −6 V | 90 V |
| Margin to the recommended range | 3 V | 5 V |
| Margin to the absolute maximum | 5 V | 15 V |

At a full battery (50.4 V) there is 30 V to spare. At the 75 V braking
ceiling there are 5 V. **This is the thinnest margin in the in-line
design.** Ringing of the switch node above the bus, or below ground, is
not modelled, and it uses up that 5 V. Lesson 08's edges are fast. A
lower braking ceiling would widen this margin (board/questions.md item 3).

## 4. The main result: a reading at every duty cycle

### 4a. Why the window is gone

In lesson 10 the shunt carried current only while the low-side MOSFET
was on, so each reading had to fit inside that window. In the motor
wire the shunt carries the phase current whichever MOSFET is on. There
is no window. The script checks this directly.

It simulates three half-bridges switching with ordinary centred PWM.
Each phase current is a 60 A sine plus the **ripple** that the switching
makes in the motor's 16 µH. Each current goes through a model of the
amplifier and filter. The amplifier is modelled as one lag at its
bandwidth (400 kHz, page 5) whose output cannot move faster than its
**slew rate**, 2 V/µs (page 5). The slew rate is the fastest the output
can change. Each phase is read once per PWM period. The run is repeated
at **modulation depths** 0.1 to 1.0. (Modulation depth is the share of
the available voltage in use, as in lesson 10. Speed rises with it, and
1.0 is top speed, 13 445 RPM.)

At every depth, every phase is read in every period. None are missing.
The highest duty cycle reaches 100 %.

### 4b. The delay

The amplifier and filter make the reading late. For a slowly changing
current, each lag delays it by its time constant:

    delay = 0.398 µs + 1.000 µs = 1.40 µs
    top speed: 13 445 RPM × 7 pole pairs / 60 = 1 569 Hz electrical
    phase lag = atan(2π × 1569 × 0.398 µs) + atan(2π × 1569 × 1 µs) = 0.79°

The script passes a 60 A sine at 1 569 Hz through the chain. It reads
it once per period and fits a sine to the readings. It gets 0.79°.

**A slower amplifier.** The datasheet also gives a settling time of
9.6 µs to 0.5 % for this part (typical, page 5). That is much slower
than one lag at 400 kHz, which would take 2.1 µs. Figure 7-20 (page 9,
read by eye) shows why. The output reaches about 92 % at once, then
creeps the last 8 % over several microseconds. That figure is a gain-200
part, not ours. Modelled as 8 % with a 3.46 µs time constant (chosen so
it settles to 0.5 % in 9.6 µs), the delay becomes 1.64 µs and the lag
0.93°. The simulation agrees. Either way the lag is under 1°.

**The slew rate is not a limit here.** The steepest ripple in the
simulations moves the amplifier output at 0.023 V/µs, about 1 % of the
2 V/µs limit. Only a sudden step of more than 80 A would reach it. A
100 A step reaches 90 % in 0.93 µs, by hand and in the simulation.

### 4c. The error at the centre, and why it is predictable

The controller wants each phase's average current over the period. In
centred PWM there are two moments when the current equals that average.
One is the middle of the period, when all three low-side MOSFETs are on.
The other is the start, when all three high-side MOSFETs are on. At
both, the switching is the same in all three phases, so the winding has
no switching voltage across it. Its current runs down a gentle slope
set by the motor's average voltage.

The reading is 1.4 µs late, so it is off by that slope times 1.4 µs:

    error = −1.40 µs × (sine's slope − average winding voltage / 16 µH)

The formula needs the quiet stretch around the centre to last at least
5 filter time constants. That is true for 83 % of the 1 134 readings
in the sweep, and for all of them up to depth 0.6. Where it holds, the
worst reading is 1.11 A off by hand and 1.04 A in the simulation. Above
depth 0.6, at some angles the quiet stretch is too short for the
formula. The simulation still reads every phase there. The worst error
at any depth is 2.5 A with 60 A flowing.

| Depth | Highest duty | Roughly | Worst error, 60 A flowing |
|---|---|---|---|
| 0.2 | 60 % | 2 700 RPM | 0.57 A |
| 0.5 | 75 % | 6 700 RPM | 1.4 A |
| 0.7 | 85 % | 9 400 RPM | 1.8 A |
| 1.0 | 100 % | 13 400 RPM | 2.5 A |

The firmware can work this error out, because it knows the duties it
set. Or it can read 1.4 µs after the centre, which removes most of it.
Neither is designed here.

### 4d. The switching edge disturbs the amplifier

When the switch node jumps, the shunt's two pins jump together by up to
75 V. The INA240 is built to reject this (page 10), but not perfectly.
Figures 7-21 and 7-22 (page 9) show its output after an 80 V edge. They
were **read by eye**: the page was rendered at 300 dpi and the trace
located column by column. The output jumps by up to 0.35 V and then
sags by up to 0.18 V. After about 1.6 µs it is back inside the width of
the line on the graph (±20 mV, which is 2 A here). The figure ends at
2 µs.

**Blanking** is the time after an edge before a reading can be trusted.

- **At the amplifier's output, about 2 µs.** If that were all, centre
  sampling would only run into it when an edge came within 2 µs of the
  centre. The nearest edge is (1 − duty) × 50 µs / 2 before the middle,
  so that happens only above 1 − 2 × 2 / 50 = **92 % duty.**
- **At the converter it is longer, 6.1 µs.** The 1 µs filter takes in the
  disturbance and lets it out slowly. The falling-edge sag holds
  82 mV·µs, centred 0.81 µs after the edge. A short kick like that
  leaves 82 mV in the filter, and it decays with the filter's time
  constant. To fall below half a count:

      blanking = 0.81 µs + 1 µs × ln(82 mV / 0.40 mV) = 6.1 µs
      duty limit = 1 − 2 × 6.1 / 50 = 75.5 %

  The simulation gets 6.2 µs and 75.3 %. For a rising edge it is
  6.7 µs.

**Read only at the middle of the period, that is no better than lesson
10.** The highest duty is 75 % at depth 0.51 with all three phases read,
or 0.59 with two read and the third worked out. At top speed the worst
reading becomes 4.3 A off instead of 2.5 A.

**The fix costs no parts.** Read each phase at whichever centre is
further from its own last edge. That is the middle of the period if its
duty is low, or the start if its duty is high. The edge before it is
then about a quarter period (12.5 µs) earlier. At top speed the duty
changes a lot from one period to the next, and the shortest gap in the
run is 7.7 µs. That is still longer than the 6.1 µs needed. With the
disturbance added at every edge, the readings at top speed change by at
most one count (0.08 A). Only the amplifier's own edges are modelled;
see "What this lesson does not cover". This needs two converter frames
per period instead of one. The ADS7038 is fast enough for that
(lesson 10: 2.1 µs per reading).

**Not verified, and it matters.** Figures 7-21 and 7-22 do not say which
gain their part has, or how fast the edge is. By eye the edge is about
80 V in 20 to 30 ns. Lesson 08's chosen edge is 1.74 V/ns, which is
slower. If the disturbance is proportional to the gain and the figure
is a gain-200 part, ours is ten times smaller. Blanking at the
converter would then be 0.81 + ln(8.2 / 0.40) = 3.8 µs, and reading at
the middle would work up to about 85 % duty (hand only). This lesson assumes the figure applies to our part
unchanged, which is the cautious choice. Measure it on the first board.

![What the converter sees at top speed, and the worst error at each depth](inline_current_sensing.png)

The top half shows phase A at top speed. The dashed line adds the edge
disturbance: the dips just before some middle readings are why those
phases are read at the start instead. The bottom half shows the worst
error at each depth. The grey band is where lesson 10 had no
trustworthy reading.

## 5. Shunt heat

Under the low-side MOSFET the shunt carried current only part of each
period. In the motor wire it carries the whole phase current all the
time. Heat is current squared times resistance. For a sine, use the
**r.m.s.** current (the steady current that heats the same): the peak
divided by √2.

| Current | Turning (sine) | Held still, one phase at full current | Rating |
|---|---|---|---|
| 30 A | 0.23 W | 0.45 W | 6 W |
| 60 A | 0.90 W | 1.80 W | 6 W |

"Held still" is the worst case. With the rotor not turning, one phase
can carry the full current without stopping. The rating is 6 W at a
70 °C terminal temperature (board/bom.md section 1, from the Bourns
datasheet, REV. 01/26). The margin is 3.3 times at 60 A held still.

The simulation includes the ripple, which adds about 3 A r.m.s. It gets
0.229 W and 0.905 W.

How the rating falls above 70 °C was not read from the maker's curve
(board/bom.md says so). The terminal temperature depends on the copper
around the shunt, which is not modelled.

## What it costs

- **Parts:** three INA240A1 (TSSOP-8), each with a supply decoupling
  capacitor. The datasheet's recommended decoupling was not read for
  this lesson. The gate driver's three amplifiers are left unused.
- **Board:** the shunt moves from the ground side of the half-bridge to
  the motor wire, so the high-current path from the switch node to the
  motor connector goes through it. The board area this needs was not
  worked out here. The layout is being changed separately, under
  `board/`.
- **Firmware:** reading each phase at its better centre needs two
  converter frames per period.

## What is checked

`run.py` prints one PASS or FAIL line per figure and exits non-zero if
any fails. Most lines compare a hand value with a simulated one, within
a stated tolerance. Three lines are **bounds** instead: the simulated
figure must not exceed a hand-worked worst case. These are the reading
error at every depth, the amplifier's steepest output slope, and the
slew rate. They are marked "must not exceed the bound". FINDING lines
are conclusions and do not change the exit code.

Tolerances wider than 2 %:

- **Noise, 3 %.** The noise is random. The two million samples hold
  about 7 000 independent stretches, so the result scatters by about
  1 %.
- **Shunt watts, 3 %.** The hand figure is a pure sine. The simulation
  adds about 3 A r.m.s. of ripple, which adds 2 % at 30 A.
- **Blanking time, 5 %.** The hand method treats the disturbance as one
  short kick. Its real spread of about ±0.4 µs changes the result by
  about 0.08 µs.
- **Reading error where the formula holds, 0.12 A.** This is given in
  amps because some errors are near zero. It covers rounding to a count
  (0.04 A), what is left of the filter's memory (about 0.03 A), and the
  sine curving within 1.4 µs.
- **Edge disturbance at the better centre, one count.** What is left is
  0.015 A, but that can tip a reading over a count boundary.

## Where the figures come from

| Figure | Source |
|---|---|
| Gain 20; gain error ±0.2 % for GND + 50 mV ≤ output ≤ VS − 200 mV; offset 25 µV; drift 250 nV/°C; CMRR 120 dB; divider 0.1 %; noise 40 nV/√Hz; bandwidth 400 kHz; slew 2 V/µs; settling 9.6 µs to 0.5 % (A1); swing to VS − 0.2 V | INA240, TI SBOS662C, page 5 (7.5) |
| Common mode −4 to 80 V recommended, −6 to 90 V absolute; supply 2.7 to 5.5 V | SBOS662C, page 4 (7.1, 7.3) |
| Step response; common-mode transients, rising and falling | SBOS662C, page 9, figures 7-20, 7-21, 7-22, **read by eye** |
| Mid-supply output, REF1 to GND, REF2 to VS | SBOS662C, page 14, section 8.4.3.2, figure 8-6 |
| Rejecting PWM edges | SBOS662C, page 10, section 8.3.1.1 |
| 12 bits; offset, gain, INL | ADS7038, TI SBAS979C, page 5 |
| Input range 0 to AVDD | SBAS979C, page 4 |
| AVDD is the reference | SBAS979C, page 14 |
| 1 LSB = VREF / 2^N | SBAS979C, page 15, equation 1 |
| Diode forward voltage 1 V maximum at 17 A | CSD19532Q5B, TI SLPS414B, page 3 |
| Bus ceiling 75 V | board/questions.md item 3; board/STATUS.md |
| Shunt rating 6 W at 70 °C terminal | board/bom.md section 1 (Bourns CSS2H-2512, REV. 01/26) |
| Shunt, filter, PWM, battery, currents, top speed, converter errors and timing | lesson 10's `run.py`, read as text |
| Motor 16 µH, 7 pole pairs | [lesson 05](../05_motor_plant/README.md) |
| INA240A1, 3.3 V supply, one per phase, in-line placement | Owner's decision, 2026-11-27. No reference: design decision |

## What this lesson does not cover

- **Ringing of the switch node** above the bus or below ground. This is
  the biggest gap, because the common-mode margin is only 5 V at the
  75 V ceiling.
- **The edge disturbance on our board.** The figures are for an unknown
  gain and a faster edge than ours, and they end at 2 µs. They cannot
  show anything under about 20 mV. Both 2 µs and 6.1 µs are read from
  them. **Unverified. Measure it.**
- **Disturbance from the other phases' edges**, through ground or
  through the layout. Only each amplifier's own common-mode edge is
  modelled.
- **Reading three phases with one converter.** The simulation reads
  all three at the same instant. The ADS7038 reads one at a time,
  2.1 µs apart (lesson 10, section 3). In-line sensing does not change
  that. At the steepest the current can run, 2.1 µs is up to about 8 A.
  This is not solved here.
- **The converter's sampling capacitor** pulling the 1 nF filter
  capacitor (lesson 10, section 3). The filter is unchanged, so that
  finding still applies.
- **The amplifier's slow settling.** Its size (8 %) is read from a
  figure of a different gain. The 3.46 µs time constant is fitted to a
  typical settling time. It changes the lag from 0.79° to 0.93°.
- **Figures given at 5 V.** The electrical table is for a 5 V supply.
  At 3.3 V, the output limits, bandwidth and noise are assumed to be
  the same.
- **The amplifier driving the filter.** The datasheet allows at most
  1 nF directly on the output (page 5). Here 1 kΩ sits between the
  output and the 1 nF (and the switchable 15 nF), so the output sees a
  resistor. That is a design judgment, not a datasheet statement.
- **The slow filter setting** (16 nF). It is not studied here. In-line,
  the signal is always present, so lesson 03's trade of noise against
  delay applies again. Lesson 10's reason for rejecting it is gone.
- **How the current and voltage are lined up.** The simulated current
  is in step with the voltage. A real motor has an angle between them.
  That shifts where the slopes fall, but not the size of the delay.
- **The diode voltage at 60 A**, the shunt's derating curve, and the
  heat path from the shunt's terminals. None were read.
- **An overcurrent trip** using the INA240's output. Only the room for
  one was checked.
- **Layout:** Kelvin sense tracks (lesson 10, section 4), and where the
  shunt and amplifier go. That work is under `board/` and is not touched
  here.
