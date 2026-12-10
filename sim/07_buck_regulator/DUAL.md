# Lesson 07 on the two-channel board

**What to take away:** the regulator lesson 07 studied is not used on
the two-channel board. Each of the two gate driver chips still has one
inside, and both are switched off by a wire to ground. That is done the
way the datasheet says, every pin is inside its rating, and the two
together cost about 11 mW. The cut was needed: this board wants more
than twice the power on its 5 V rail alone that both could give.

The lesson's real question was about a *kind* of regulator, and one of
that kind is still on the board: the 12 V regulator, the first step
down from the battery. Asked of it, the answer is the same as in lesson
07. It gets the ripple it needs at its feedback pin (18 mV with the
battery empty, where 12 mV is the least asked), and its frequency falls
when the board is quiet, to somewhere near the motors' own 20 kHz.
Nothing fails. Three things are worth knowing and are listed below.

Run it with `python3 dual.py`. It takes about twelve seconds and ends
with exit code 0 (90 PASS, 0 FAIL on 2026-12-10). `make check` runs it
(the Makefile runs every `sim/*/dual.py` since 2026-12-10).

![Coil current and feedback voltage](dual_buck_regulator.png)

One caution, the same as lesson 07's. The simulated regulator is a model
written from the datasheet's sentences, not the maker's, and the hand
figures were refined until the two agreed. Agreement shows the
arithmetic is consistent. It does not show the real chip behaves so.

Documents: "DRV" is the DRV8353 datasheet, SLVSDY6A. "BK12" is the
LM5164 datasheet, SNVSAU4D. Pages are PDF pages. Both files were
already in `docs/datasheets`; nothing was downloaded.

## 1. What became of the lesson's regulator

Lesson 07's board had one gate driver and took its 3.3 V from the small
regulator built into that chip. The two-channel board has two gate
drivers, so two of those regulators, and uses neither. `dual.py` reads
the pins of both from `board/dual/circuit.py` and checks each:

| Pin | Joined to | Against the datasheet |
|---|---|---|
| RT/SD (on-time, and shut-down) | GND | "can be remotely disabled by taking the RT/SD pin to ground" (DRV p49). Off for certain below 0.4 V (p17) |
| VIN (its supply) | the battery bus | bus trips at 60.3 V; pin recommended to 95 V (p11), stands 100 V (p10) |
| FB (feedback), RCL | GND | inside −0.3 to 7 V (p10). **No reference, design decision** |
| SW (switch), BST | left open | **No reference, design decision** |
| VCC (its own 7 V supply) | 470 nF to GND | "must be a minimum of 0.47 µF" (p48); the pin table asks 0.47 µF, 16 V (p9) |

"No reference" means the datasheet does not say what to do with these
pins on a regulator that is not used. Grounded inputs and an open
output are the ordinary choice, and with the switch held off nothing
can drive them.

What it still costs, by hand: a shut-down regulator draws 110 µA from
its supply, 176 µA at most (DRV p17, given at 48 V). At a full battery
that is 5.5 mW a chip, 11 mW for both. At the trip voltage and the
highest current it is 10.6 mW, which warms the chip by a quarter of a
degree.

**Could it have stayed?** No. By the lesson's own formulas, with this
board's load:

- The 3.3 V rail carries 180 mA here, against 15 mA then. The lesson's
  circuit has a 1 Ω resistor between coil and rail to make its ripple.
  At 180 mA the rail would sit at 3.18 V.
- This board also has a 5 V rail, 1.56 A at its worst (two encoder
  ports and the FPGA module). That is 7.8 W. Two 350 mA regulators set
  to 5 V could give 3.5 W between them.

## 2. The lesson's question, asked of the 12 V regulator

A *constant on-time* regulator has no clock. A comparator watches the
feedback pin; each time the pin falls to a reference the switch closes
for a fixed time. So the pin must visibly fall between pulses: it needs
*ripple* (a small saw-tooth). Lesson 07's regulator was of this kind,
and so is the LM5164 that now makes 12 V from the battery.

The two get their ripple differently. Lesson 07's had a 1 Ω resistor in
the load's path. This one has a *ripple network*: a 453 kΩ resistor and
a 3.3 nF capacitor make a saw-tooth from the switch node, and a 56 pF
capacitor passes it to the feedback pin. The rail itself stays smooth,
and no load current passes through the network.

Lesson 17 ran this regulator at its worst load only. Here it is run as
lesson 07 ran its own: ten runs, heavy and light, each figure by hand
first. The loads come from circuit.py's own tables:

| Load on the 12 V rail | | What it is |
|---|---|---|
| worst | 765 mA | both encoder cables shorted |
| normal | 216 mA | two encoders at 50 mA, the module at its 200 mA allowance |
| quiet | 41 mA | no encoder plugged in, the FPGA standing, other chips at their datasheets' most |
| "20 kHz" | 14.5 mA | the load at which, by hand, the pulses come 20 000 times a second |

Results, hand figure / simulated:

| | Empty, 36 V | Full, 50.4 V | At the trip, 60.3 V |
|---|---|---|---|
| On-time | 1111 / 1112 ns | 794 / 794 ns | 663 / 664 ns |
| Frequency, worst load | 316 / 315 kHz | 316 / 314 kHz | 316 / 314 kHz |
| Coil ripple current, worst load | 378 / 379 mA | 438 / 440 mA | 463 / 465 mA |
| Coil peak, worst load | 954 / 955 mA | 984 / 986 mA | 996 / 998 mA |
| **Ripple at the feedback pin** | **18.4 / 18.3 mV** | 21.3 / 21.2 mV | 22.5 / 22.5 mV |
| Ripple on the 12 V rail, worst load | 2.9 / 2.9 mV | 3.4 / 3.4 mV | 3.6 / 3.6 mV |
| 12 V rail, worst load | 12.19 / 12.18 V | 12.20 / 12.20 V | 12.21 / 12.20 V |
| Pulse rate, quiet board | 64.5 / 65.4 kHz | 56.3 / 56.6 kHz | not run |
| Ripple on the 12 V rail, quiet board | 18.6 / 18.5 mV | 22.0 / 22.1 mV | not run |
| 12 V rail, quiet board | 12.12 / 12.12 V | 12.12 / 12.12 V | not run |

**The ripple is there.** TI asks for 20 mV "at typical operating
conditions, while ensuring a 12mV minimum ripple voltage on FB at
minimum VIN" (BK12 p19). With the battery empty the pin has 18 mV, one
and a half times the least. The highest coil peak in any run is 998 mA;
the chip's limit is 1.25 A at least (BK12 p6).

Lesson 07's three findings, asked here:

1. *The coil must carry the chip's current limit.* It does: it
   saturates at 2.6 A (typical) and the limit is 1.75 A at most. Lesson
   17 found this same fault on this coil and it is already fixed.
2. *The resistor that sets the pause after an overload.* This chip has
   no such resistor. After its limit trips it waits until the coil
   current has fallen below a second, lower limit (BK12 p12).
3. *The frequency follows the load.* True here too: section 3.

## 3. Three things to know that are not failures

**a. On a quiet board this regulator's ripple is near the motors'
20 kHz.** Below about 0.2 A the coil current falls to zero between
pulses, and the lighter the load, the further apart the pulses. With no
encoder plugged in the board draws at most 41 mA from the 12 V rail and
the pulses come at 57 kHz. In the model they come in pairs, so the pairs
come at 28 kHz, with 22 mV of ripple on the rail (3 mV at the worst
load). The 41 mA is made of datasheet "most" figures and an 85 %
efficiency allowance, so the real figure is lower and the frequency
with it: pulses reach 20 kHz at 14.5 mA, pairs at 29 mA. Nothing on the
board runs from 12 V but the 5 V regulator, so this is unlikely to
matter. It is worth knowing when a 20 to 30 kHz tone turns up in a
measurement on a board with its motors stopped. **To be measured.**

**b. Whether the pulses come singly or in pairs cannot be told from
here.** When one pulse's current has run out, the feedback pin in the
model is 0.19 mV above its threshold. The switch node then rings, and
the ripple network passes 0.67 mV of that to the pin, so a second pulse
fires. With the rail's capacitors 20 % smaller the pin is 2.09 mV above
and no second pulse comes. A ceramic capacitor does hold less than its
printed value with 12 V across it, and the ringing depends on a stray
capacitance that is only an allowance (100 pF). The pulse rate and the
rail's average are the same either way. The ripple and its frequency
are not: 14 mV at 57 kHz, or 22 mV at 28 kHz.

**c. The ripple at the pin is 3 % under TI's "typical" figure at this
board's typical voltage.** TI's values give 20 mV at 48 V. At 44.4 V
(12 cells at 3.7 V) they give 19.5 mV. TI's own example uses these same
values from 15 V up (BK12 p16), so this is inside what TI itself shows.
A 432 kΩ resistor in place of the 453 kΩ would give 20.4 mV. Not needed;
the owner's choice.

Two smaller notes:

- **The VCC capacitors of the two dormant regulators are exactly the
  least the datasheet asks** (470 nF), with nothing to spare for
  tolerance. The reason TI gives for the least is a switch inside that
  is slow to open when the supply steps up; the same page says that
  switch is held off while the regulator is shut down (DRV p48). So the
  reason does not seem to apply here. A 1 µF 16 V part, a value already
  on the board, would remove the question at no cost.
- **The bus is not steady on this board.** Two motor bridges draw from
  it in pulses. With 4 V of ripple at 40 kHz on the bus, 0.5 mV reaches
  the 12 V rail (by hand 0.53 mV, simulated 0.48 mV). The on-time
  follows the bus within one pulse, which is what this kind of
  regulator is good at. The 4 V is an allowance: lesson 09 found 1.9 V
  for one bridge and has not been redone for two.

## What is checked

Each simulated figure has a hand figure beside it. The script fails if
they differ by more than the tolerance printed on the line.

| Figure | Tolerance | Why not 2 % |
|---|---|---|
| On-time, pulse rate, coil ripple and peak, ripple at the pin | 2 % | |
| Ripple on the 12 V rail | 3 % | the hand figure treats the current as straight lines |
| Average of the 12 V rail | 0.5 % | |
| The run at the edge between heavy and light | twice the above | within 10 % of the edge the two hand sums differ by 2.8 % from each other |
| Bus ripple reaching the rail | 25 % | the hand sum treats eight pulses to a ripple period as a smooth control |

Three hand terms are not in lesson 07 and came from looking at where
the first attempt disagreed:

- **Ripple at the pin** is the network's saw-tooth *plus* the coil's
  ripple current times the capacitors' own resistance (1.3 mV), which
  is in step with it.
- **The rail's lowest point at light load** sits a few millivolts above
  the divider's figure. While nothing switches the rail falls steadily;
  the 56 pF passes that fall to the pin whole, where the divider passes
  a tenth, so the pin reads low and the chip fires early.
- **Ripple on the rail at heavy load** has a small term from the
  capacitors' resistance: resistance² × capacitance × ripple current ×
  frequency ÷ 2 × (1/duty + 1/(1 − duty)), about 0.2 mV.

How many pulses come in a bunch is **taken from the simulation**, not
worked out by hand. The hand figures are then for bunches of that size.

The script was also tried on three planted faults in a scratch copy of
the board, and failed each time: RT/SD taken off ground (2 FAIL), the
network's resistor made 1 MΩ (8 FAIL, among them "8.0 mV by TI's
formula ... 12mV minimum"), and the coil made 47 µH (10 FAIL).

## What this does not cover

- **Nothing here is measured.** No board exists.
- **Whether a shut-down regulator's other pins may be grounded or left
  open.** The datasheet says how to shut it down and gives each pin's
  rating. It does not show an unused regulator. Whether its 7 V supply
  still runs while shut down is not stated either.
- **The shut-down current above 48 V.** TI gives it at 48 V only. The
  figures at 50.4 and 60.3 V use the same current.
- **The chip's sleep.** When nothing switches for 15 µs the real chip
  sleeps and takes 9 µs to wake (BK12 p15). On a quiet board that
  happens between every pulse or pair. The rail falls 7 to 9 mV further
  in those 9 µs. The model wakes at once.
- **Tolerances.** Typical values throughout. The reference alone is
  ±1.5 % (BK12 p5).
- **The capacitors.** Printed values, and 3 mΩ assumed for their own
  resistance. Less capacitance means more ripple in proportion, and
  decides thing (b) above.
- **The quiet load.** 41 mA is an upper figure. The FPGA's standing
  current is Gowin's typical figure, quoted in a comment of circuit.py;
  the script fails if that comment changes.
- **The edge between heavy and light load.** The normal load (216 mA)
  sits within 10 % of it at a full battery. Which side the real chip is
  on cannot be said. Both give 12.2 V and about 305 kHz.
- **The real ripple on the bus**, its shape, and switching spikes.
- **The current limit, start-up, heat, and the 5 V and 3.3 V
  regulators.** Lesson 17 has those. No run here reaches the limit.
- **What the 12 V rail's ripple does further on.** At a quiet board it
  is 14 to 22 mV at tens of kilohertz, into the 5 V regulator. Not
  followed to the 3.3 V rail or to a current reading.
- **36 V as "battery empty"** is 3.0 V a cell, assumed, as in lesson 07.

## Files

- `dual.py`: the script.
- `dual_lm5164_worst.cir`, `dual_lm5164_quiet.cir`: two of the ten
  circuits it writes, kept so the model can be read. Written again on
  every run.
- `dual_buck_regulator.png`: the picture above.
