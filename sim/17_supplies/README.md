# Lesson 17: the 12 V, 5 V and 3.3 V rails

**What to take away:** the three supply rails as drawn in
`board/dual/circuit.py` come up in the right order, hold their voltage
at the worst load, and have room for a module that draws three times
what circuit.py assumes. One thing was wrong: the 12 V regulator's coil
saturated at the same current the chip's own limit can reach, where TI
asks for a coil "well above" it. The coil was changed on 2026-12-10 and
every check now passes (32 PASS).

Run it with `python3 run.py`. It takes about twenty seconds and ends
with exit code 0.

## The idea

A **buck regulator** turns a higher voltage into a lower one with a
switch and a coil. The switch connects the coil to the input for a part
of each cycle; the coil's current rises while it is connected and falls
while it is not. That rise and fall is the **ripple current**. If the
current's peak passes what the coil's core can carry, the coil
**saturates**: it stops acting as a coil and the current runs away.

The board has three of them in a row:

    battery bus -> 12 V (LM5164) -> 5 V (TPS62933) -> 3.3 V (TLV62569P)

Each has a **feedback divider**, two resistors that show the chip a
fixed share of its output; the chip moves the output until that share
equals its internal reference. So the divider sets the voltage.

## How it is simulated

TI publishes no open SPICE model of these chips that ngspice reads. Each
regulator is therefore a **behavioural model**: two ideal switches,
comparators, a timer and a latch, each following one sentence or one
table row of the datasheet. The page is named beside each in `run.py`.
The coils, capacitors and resistors are read from circuit.py when the
script runs.

Two things in the models are not in any datasheet: the insides of the
5 V and 3.3 V chips' error amplifiers. The 5 V one is set to the loop
bandwidth TI measured (49.4 kHz). The 3.3 V one is set so the model
repeats TI's own scope picture of a load step; part 1 of the script
runs that picture and fails if the model stops repeating it.

## What it shows

Each figure is worked out by hand in the script and then measured from
the simulation. The tolerance is printed in each line.

- **Voltages.** 12.20 V, 5.004 V and 3.318 V from the dividers; the
  simulation agrees within 1 %. The 12 V figure is 0.1 V above the plain
  divider sum because this kind of chip switches on at the lowest point
  of the ripple on its feedback pin, so the average sits above it.
- **Coil currents at the worst load** (both encoder cables shorted, each
  drawing its limit). 12 V coil: about 0.67 A with a peak of 1.0 A
  against the chip's lowest limit of 1.25 A. 5 V coil: 1.55 A, peak
  2.0 A against 4.2 A.
- **Ripple.** A few millivolts on the 5 V rail, under 50 mV on the 12 V
  rail, about 12 mV on the 3.3 V rail in the model (see the note below).
- **Start-up.** The 12 V rail is up in 2.9 ms. The 5 V regulator starts
  when the 12 V rail passes 3.6 V and takes 4.8 ms. The 3.3 V regulator
  starts when the 5 V rail passes 2.4 V. Nothing starts twice.
- **Load step.** Shorting both encoder cables at once takes the 5 V rail
  down about 60 mV, 1.2 %.
- **Battery range.** From 36 V to 63.9 V the 12 V regulator's frequency
  stays near 316 kHz and its shortest on-time is 626 ns, thirteen times
  the chip's 50 ns minimum.
- **Heat.** By hand, from TI's efficiency curves: the hottest junction
  is the 12 V chip, about 32 °C above the board at 48 V in.

## How much the module may draw

circuit.py assumes the FPGA module draws 200 mA from 5 V. Sipeed gives
no figure, so the script raises the module's current until a rail gives
up. **The 12 V rail runs out first**, because the LM5164 is a 1 A part:

| case | limit first touched | 12 V rail falls |
|---|---|---|
| both encoder cables shorted | about 0.7 A | about 1.2 A |
| two encoders at 50 mA each | about 1.9 A | about 2.3 A |

"Limit first touched" is where a chip with the lowest current limit in
the datasheet starts to cut its pulses short. The rail still holds past
that point, but by the chip's protection, not by design. If the module
is measured above about 0.7 A, this lesson's answer changes.

The 5 V regulator's own 3 A rating and the 3.3 V regulator's 2 A rating
are never the first to give out.

## What it found, and what was changed

Seen as a failed check first (run of 2026-12-10, before the change:
31 PASS, 1 FAIL).

1. **The 12 V coil saturated at the chip's own current limit.** The
   LM5164's peak current limit is 1.25 to 1.75 A. The coil drawn then
   (Bourns SRN8040TA-680M) saturates at 1.75 A. TI's datasheet (page 18)
   asks for a saturation current "well above" the limit. In normal
   running the peak is 1.0 A, so nothing happened; in an overload a chip
   with a high limit would have driven the coil into saturation.
   **Changed in circuit.py:** the coil is now a Bourns SRR1208-680YL:
   68 µH, saturation 2.6 A (1.49 times the highest limit), heating
   rating 1.8 A, 0.135 Ω at most. **Cost:** it is 12.7 mm square and
   8.5 mm tall, against 8 mm square and 4 mm: about 97 mm² more board,
   and the tallest part of the supplies. It needs a footprint of the
   board's own (`board/dual/footprints.py`). **Not proven:** the 2.6 A
   is the maker's typical figure, where the inductance has fallen 10 %;
   the datasheet gives no minimum.

After the change: 32 PASS, 0 FAIL. The check's question did not change
(is the saturation current above the highest limit); the script now also
puts the old coil through it and passes only if the old coil is refused.
The other figures moved by a few per cent at most with the new coil's
resistance; each is still inside the tolerance it had.

## Things to know that are not failures

- **The 3.3 V rail is up before the 5 V rail.** The 3.3 V regulator
  starts on a half-risen input and follows it up. The chip allows this.
  Whether the module minds is not known.
- **Ripple on the 3.3 V rail at light load.** At this board's load the
  chip sends single pulses and waits. The model gives 12 mV. TI's own
  scope picture shows about 50 mV on 10 µF, which scales to about 27 mV
  on this board's capacitors. Take the picture's figure. This rail is
  also the converters' reference (through a filter); the ripple has not
  been followed into a current reading.

## What this does not cover

- Switching losses. The model's switches change over instantly, so the
  heat sums use TI's measured efficiency curves, read by eye.
- Ceramic capacitors lose capacitance with voltage across them. The
  printed values are used; no capacitor maker's curve has been read.
- The TPS62933's "hiccup" after an overload: the model stays in its
  limit instead of stopping and retrying.
- The battery entry, and a bus that rises slowly or bounces. The bus is
  taken to rise in 0.2 ms.
- Part tolerances beyond the cases named, temperature drift, radio
  noise, and layout.
- Thermal resistances are for TI's test boards, not this one.
- Whether the FPGA module minds the order or speed its rails rise in.
- 36 V as "battery empty" is an assumption: `board/features.md` gives no
  lowest voltage.

## Changed on 2026-12-10, after the claims audit (findings 29 and 34)

- **[29]** The low-end line said the 12 V regulator "must be off 250 ns in each cycle once on-times get long",
  citing BK12 p13. The page says the reverse: the least off-time is 50 ns, typical, and is forced to 250 ns only
  while the on-time is under 300 ns. Near the low end the on-time is 2.9 µs, so 50 ns applies, and the 12 V rail
  holds down to about 13.0 V on the bus. The datasheet gives no maximum off-time, so the check now takes 250 ns
  as a stated **allowance** (13.8 V, as before) and also asks that the on-time there is over 300 ns, which is the
  condition the 50 ns needs. Still far under 18 V, half of 36 V. Still 32 PASS.
- **[34]** The module's 3.6 V is cited to Sipeed's specification section 1.4, Working Conditions (it said 1.2,
  Hardware Overview).

## Rev A rail capacitor sensitivity

The default retains the original printed-value experiment. Repeat it
with the exact BOM candidates in [ceramics.csv](../../board/dual/ceramics.csv).

```sh
python3 sim/17_supplies/run.py --bias typical --out board/dual/out/bias-typical
python3 sim/17_supplies/run.py --bias low --out board/dual/out/bias-low
```

The script applies fixed effective capacitance to each of the three
regulated rails. See the BIAS table in run.py and the Yageo Y-SIM
capacitance change plots on page 2 of the [maker sheets](../../board/datasheet-log.md).
The estimates are read to a few percentage points at 3.3, 5 or 12 V.
Typical credits 25% of the Murata 10 µF input part at 12 V as a guess.
Low excludes it and multiplies the remaining estimates by 0.90 and 0.85
for simultaneous tolerance and temperature sensitivity. This is a
stress case. Neither production variation nor aging is bounded.

This experiment retains the existing ideal upstream source, nominal
feedback parts, fixed ESR and controller approximations. It omits the
voltage dependence during charging, high-frequency spatial distribution
and short wiring impedance. Check the LM5164 input ceramics separately.
Verify regulator stability, startup sequence and cable faults on hardware.
