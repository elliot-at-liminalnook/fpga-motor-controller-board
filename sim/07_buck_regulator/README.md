# Lesson 07: the 3.3 V regulator

**What to take away:** the regulator works with the parts on the board,
and the ripple it needs at its feedback pin is there (about 70 mV, where
25 mV is the least allowed). This lesson found three things wrong, and
two are now fixed on the board (`board/decisions.md`, entry 21). The
inductor's current rating was too low for start-up: it is now 0.75 A.
The resistor that sets the pause after an overload was ten times too
small: it is now 1.1 MΩ. The third stands: the board draws so little
that the regulator runs at about 37 kHz, not the 100 kHz written in
decision 7.

One caution about how far to trust this. The simulated regulator is a
model written for this lesson, not the maker's, and the hand figures
were refined until the two agreed. Agreement shows the arithmetic is
consistent. It does not show the real chip behaves this way.

Run it with `python3 run.py`. `make check` runs it too.

![Inductor current and feedback voltage](buck_regulator.png)

## What a buck regulator is

The battery is 36 to 50.4 V. The converters and isolators want 3.3 V.
A *buck regulator* (a switching step-down converter) makes one from the
other without burning the difference as heat.

It has a switch, an inductor (a coil, which resists changes in current),
a diode (a one-way valve for current) and a capacitor. Close the switch
and current in the inductor rises. Open it and the current keeps flowing,
round through the diode, and falls. The capacitor smooths what arrives.
The longer the switch is closed out of each cycle, the higher the output.

The regulator here is inside the gate driver chip, the DRV8353RS. Its
datasheet says it is TI's LM5008A (DRV page 46) and sends the reader to
the LM5008A datasheet for the design procedure (DRV page 68, note 1).

"DRV" below means the DRV8353 datasheet, SLVSDY6A. "LM" means the
LM5008A datasheet, SNVS583H.

## How this one decides when to switch

It uses *constant on-time* control. There is no clock. A comparator
watches the feedback pin, which sees a fixed share of the output. Each
time the pin falls below 2.5 V, the switch closes for a fixed time, then
opens, and stays open for at least 300 ns (DRV page 47).

That fixed time, the *on-time*, is set by one resistor and the battery
voltage (DRV page 49, equation 8):

    on-time = 1.385e-10 x 237 kΩ / 50.4 V = 651 ns     (912 ns at 36 V)

`buck_cot.cir` builds exactly that: a comparator, an on-timer, an
off-timer, a switch, the diode, the inductor, the capacitor and a load.
It is not TI's model of the chip.

## Why it needs ripple, and whether it gets it

*Ripple* is the small saw-tooth left on a voltage by the switching. Most
circuits want none. This one needs some: the comparator can only tell
"time to fire" if the feedback voltage visibly falls between pulses. The
datasheet asks for at least 25 mV at the pin, and quotes 25 to 50 mV
(DRV page 47, LM page 15).

A good capacitor gives almost no ripple, so the board has a 1 Ω resistor
between the inductor and the capacitor. The inductor's saw-tooth current
passes through it and makes the ripple. The feedback divider reads the
inductor side. The 3.3 V rail is taken from the capacitor side, which is
smooth (DRV page 47, figure 51).

| | Hand | Simulated |
|---|---|---|
| Inductor ripple current, 36 V | 90 mA | 90 to 91 mA |
| Inductor ripple current, 50.4 V | 92 mA | 93 to 94 mA |
| Ripple at the feedback pin | 68 to 70 mV | 68 to 71 mV |
| Ripple on the 3.3 V rail | 4 to 13 mV | 5 to 13 mV |

**This was the most likely place for a fault, and there is none.** About
70 mV is nearly three times the least allowed. The resistor could be
halved and still leave margin; that is a choice, not a need.

## What the board draws

(Since 2026-11-28 the regulator's output reaches the rail through a supply
switch-over chip, about 40 milliohm, that chooses between it and a USB
cable: board/decisions.md, 32. That chip is not in this lesson's circuit,
and the list below is the board as it was when the lesson was written.)

`run.py` adds up everything on the 3.3 V rail in `circuit.py`:

| Consumer | Typical | Most | From |
|---|---|---|---|
| Three isolators, power side | 10.8 mA | 25.7 mA | ISO776x datasheet SLLSER1H, page 15 |
| Two converters | 2.0 mA | 2.2 mA | ADS7038 datasheet SBAS979C, page 6. The digital half is an estimate |
| Gate driver's reference pin | 1.5 mA | 2.5 mA | DRV page 15, given at 5 V. Estimate |
| Pull-ups, thermistors, switches | 0.7 mA | 1.8 mA | Ohm's law. Estimates |
| **Total** | **15 mA** | **32 mA** | |

The regulator is a 350 mA part (DRV page 21). There is plenty to spare.
Not counted: whatever a force sensor draws from its connector.

## The frequency is not 100 kHz

The datasheet's formula, 3.31 V / (1.385e-10 × 237 kΩ), gives 101 kHz
(DRV page 47, equation 6). That formula assumes the inductor current
never falls to zero. It only holds when the load is more than half the
inductor's ripple current (LM page 12): here, more than 45 mA.

The board draws 15 to 32 mA. So each pulse pushes a 93 mA triangle of
current into the capacitor, the current falls to zero, and the regulator
waits until the load has drained the capacitor back to the threshold.
The left half of the picture shows it. A lighter load means a longer
wait:

| Load | Frequency, hand | Simulated |
|---|---|---|
| 15 mA (the board, typical) | 37 to 38 kHz | 37 to 38 kHz |
| 100 mA (a test load) | 114 to 115 kHz | 114 kHz |

This is normal behaviour for the chip, not a fault. Two things follow:

- The frequency moves with the load, and at 7 or 8 mA it would be near
  the motor's 20 kHz switching. Ripple from the two could then be hard to
  tell apart in a measurement.
- The amplifiers in the gate driver centre their output on half of this
  rail (DRV page 15). So ripple on the rail, 13 mV here, reaches the
  current readings at about half its size, unless the converter's own
  use of the same rail cancels it. That is not worked out here.

Even with a heavy load the simulation gives 114 kHz, not 101. The
datasheet's formula ignores the diode's 0.3 V, the resistances and the
ripple resistor, all of which make the regulator work harder for 3.3 V.
The hand calculation in `run.py` includes them and agrees within 0.3 %.

## The output voltage

The divider sets 2.5 V × (10 k + 3.24 k) / 10 k = 3.31 V (DRV page 47,
equation 7). The comparator holds the *lowest* point of the inductor
side at that. The rail sits where that leaves it:

- at the board's 15 mA: 3.317 V
- at 100 mA: 3.256 V, because the load current now drops 1 Ω × (load −
  half the ripple current) across the ripple resistor

The datasheet warns of this ("R3 slightly degrades the load regulation",
DRV page 47). At this board's load it does not matter.

## Three values to change

`run.py` prints these as FINDING lines. They do not make it fail: the
simulation agrees with the hand figures, it is the board that needs
changing, and that is the owner's decision.

**1. The inductor: 0.5 A is not enough.** In normal running it peaks at
93 mA. But at every start-up the current climbs to the chip's current
limit, which may be as high as 0.61 A (DRV page 17), and the datasheet
says the inductor must carry that without saturating (LM page 15).
*Saturating* means the core is full: the coil stops resisting and the
current runs away. Choose a 330 µH part rated above 0.61 A. No part
number is chosen yet, so this costs nothing but possibly board area.

**2. The current-limit resistor: 100 kΩ should be about 1 MΩ.** After
the current limit trips, the chip keeps the switch off for a time set by
this resistor, so the inductor current can fall. The procedure says that
time must be longer than the longest normal off-time (LM page 15). At
101 kHz that is 9.3 µs, or 14.9 µs with the datasheet's margins. 100 kΩ
gives 2.4 µs (DRV page 49, equation 9). 100 kΩ was copied from the
datasheet's test condition, which is not a recommendation. With it, an
overload or a short may let the current creep up pulse by pulse. This
lesson does not simulate that, so "may" is as far as it goes.

**3. `board/decisions.md` says "about 100 kHz".** It should say the
frequency follows the load and is about 37 kHz at 15 mA.

## What is checked

Each simulated figure has a hand figure beside it. The script fails if
they differ by more than the tolerance printed on the line.

| Figure | Tolerance | Why not 2 % |
|---|---|---|
| On-time, frequency, peak current | 2 % | |
| Inductor ripple current | 3 % | after each pulse the current rings a milliamp or two below zero, which the hand figure leaves out |
| Ripple at the feedback pin | 4 % | the same ringing, plus the capacitor's own small ripple |
| Ripple on the 3.3 V rail | 4 % | the hand figure treats the current as straight lines |
| Average of the 3.3 V rail | 0.5 % | |

It also checks that the values in the circuit file are still the ones in
`circuit.py`, and that the off-time formula as typed reproduces the two
figures in the datasheet's table.

## What this does not cover

- **Nothing here is measured.** No board exists.
- **Start-up, overload and short circuit.** The model has no current
  limit. Findings 1 and 2 come from the datasheet's rules, by hand.
- **Tolerances.** Typical values throughout. The on-time alone may be
  25 % off (LM page 15), and the frequency with it.
- **The real parts.** No inductor, diode or capacitor is chosen. Winding
  resistance (1 Ω), capacitor resistance (5 mΩ) and the diode are
  assumed. A 22 µF ceramic capacitor holds less than 22 µF with voltage
  across it; how much less is unverified. Less capacitance means more
  ripple on the rail and a higher frequency, in proportion.
- **The load is partly estimated.** The table says which rows. Two
  datasheet figures are given at 5 V, not 3.3 V.
- **A disagreement inside the DRV datasheet.** Its table gives the
  feedback pin's bias current as 100 µA (page 17); its text (page 49)
  and the LM5008A datasheet (page 5) say 100 nA. At 100 nA the effect is
  a third of a millivolt. At 100 µA the output would be about 0.3 V
  off. 100 nA is assumed. A built board would settle it.
- **36 V as "nearly empty"** is 3.0 V a cell, assumed. The chip's own
  supply, its bootstrap capacitor, heat in the chip, and noise from the
  motor's switching reaching the feedback pin are all left out.
- **The DRV table's on-time at 95 V** (page 17) is printed
  in microseconds and can only be nanoseconds. Not used here.
