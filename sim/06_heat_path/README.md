# Lesson 06: the heat path, over time

**What to take away:** how long a MOSFET on this board survives 60 A
depends on whether the motor is turning.

- **Turning:** it passes 125 °C after about 1.3 seconds. The rough
  estimate in `thermal.py` said 3.
- **Held still** (what a balancing robot does much of the time): about
  0.3 seconds if the two MOSFETs of a pair share the heat, and about
  0.1 seconds if one takes it all. The real figures are shorter still,
  because the model runs cool for bursts this short (check 4).

All of it rests on figures nobody has measured yet: the copper plating
in the holes, the insulating pad, the heat capacities, and how hot the
frame is.

Run it with `python3 run.py`. `make check` runs it too.

## The idea

Heat flows like current. A temperature difference pushes it, the way a
voltage pushes current, and each piece of the path resists it. That
resistance is counted in degrees per watt (°C/W): push 1 W through
12.5 °C/W and the hot end sits 12.5 °C above the cold end.

Each piece also stores heat as it warms, the way a capacitor stores
charge. That is its heat capacity, in joules per degree (J/°C). Storage
is why a short burst is survivable: the heat goes into warming the metal
before it has to get all the way out.

[thermal.py](../../board/channel/thermal.py) treats the whole path as one
resistance and one store. This lesson splits it into a chain of three:

| Store | Holds | Then through |
|---|---|---|
| The MOSFET (its "junction", the working silicon, and its package) | 0.06 J/°C | 4.6 °C/W |
| The board under it | 0.13 J/°C | 3.8 °C/W |
| The copper island on the back | 0.005 J/°C | 4.1 °C/W, the insulating pad, to the frame |

The resistances add up to the same 12.5 °C/W as before. The script steps
the chain through time with scipy.

**The MOSFET's store is half what `thermal.py` uses.** `thermal.py`
takes the package as 5 × 6 × 1 mm holding 4 MJ per cubic metre per
degree. Solid copper holds 3.45, and a package is mostly moulding
plastic and silicon around a thin copper frame, all of which hold less.
This lesson uses 2, the figure both files already use for the board.
It is assumed: no measurement or datasheet is behind it. The "one
store" rows below keep `thermal.py`'s 4, so they still match what that
script prints. `thermal.py` itself has not been changed.

## What is checked

Every simulated figure has a hand figure beside it, and the script fails
if they differ by more than the tolerance printed on the line.

| Check | Result |
|---|---|
| 0. The figures copied from `thermal.py` still match what it prints | so the two cannot drift apart |
| 1. Steady temperature at 30 A, three cases | 78, 98 and 147 °C, same as `thermal.py`, within 0.1 % |
| 2. Time constant (how long to get 63 % of the way) | 3.2 s as one store; 1.4 s as a chain |
| 3. Longest burst at 60 A, turning and held still | see below |
| 4. The MOSFET alone against its datasheet's pulse curve | not a pass or fail: 1 point of 4 agrees |

What each check is worth:

- **Checks 0 and 1 are wiring tests.** Check 0 shows the copied figures
  are copied correctly. Check 1 compares a long simulation with
  "frame + watts × 12.53". A chain's steady temperature is set by the
  sum of its resistances whatever the stores hold, so the two cannot
  disagree unless the chain is joined up wrongly. They test nothing
  subtle.
- **Check 2** (chain) is independent: the simulated area under the
  curve against a sum worked from the parts.
- **Check 3** is independent for the chain rows: a formula against
  stepping through time.
- **Check 4** is the only comparison with something outside this
  project, the datasheet's curve. The model does not pass it.

## The result that matters

Starting steady at 30 A with the frame at 50 °C, then 60 A.

**Motor turning** (8.3 W in each MOSFET):

| Model | Under 125 °C for | Under 150 °C for |
|---|---|---|
| One store (`thermal.py`) | 3.1 s | 9.6 s |
| Chain of three (this lesson) | 1.3 s | 4.7 s |

The chain is shorter because the MOSFET's own store is small and fills
first. The heat cannot reach the board's store fast enough to share it.
The hand figure for the chain is within 9 % of the simulation; the
tolerance is 15 % because the hand method treats a curve that is not a
single exponential as if it were one.

**Motor held still.** A turning motor's current is a sine wave, shared
in turn by all the MOSFETs. Held still, the current stops at one point
of the wave and stays there: 60 A steady through the same MOSFETs. That
is 15.4 W each if the upper and lower MOSFET of a pair share it, and
30.9 W if one takes it all. Chain of three:

| 60 A held still | Before the burst | Under 125 °C for | Under 150 °C for |
|---|---|---|---|
| Shared by the pair | turning at 30 A (78 °C) | 0.34 s | 0.69 s |
| Shared by the pair | held still at 30 A (98 °C) | 0.18 s | 0.49 s |
| One MOSFET takes it all | turning at 30 A (78 °C) | 0.12 s | 0.21 s |
| One MOSFET takes it all | held still at 30 A (147 °C) | none | none (9 ms) |

The hand figure here is a formula for two stores (the package and the
board), with the island's small store left out. It agrees with the
simulation within 0.3 %; the tolerance is 3 %. Both sides share the
same assumed parts, so this shows the sums are right, not that the
parts are.

These times are too long, not too short. Every one is under a second,
and check 4 shows the model's MOSFET heats too slowly for short bursts.

**When deciding how long the controller may hold 60 A: about 1.3
seconds while the motor turns, and a few tenths of a second at most
when it is held still.** `board/STATUS.md` and `thermal.py` still say
2 and 3 seconds. They were not changed by this lesson.

## What moves the answer

The last table the script prints halves and doubles each assumed figure.
It is not checked against anything: it shows which guess matters most.

- **Frame temperature** matters most. At 100 °C no 60 A burst stays
  under 125 °C, however short.
- **Hole plating** is next. At half the assumed 25 µm, holding 30 A still
  reaches 125 °C even with the heat shared.
- **The pad:** twice as thin or twice as conductive, and 150 °C is never
  reached at 60 A.
- **Heat capacity** changes the burst time nearly in proportion (half
  the capacity: 0.7 s; double: 2.7 s), and the steady temperature not
  at all. This lesson already halved the MOSFET's own figure.

## What this does not cover

- **Nothing here is measured.** Plating, pad and heat capacities are
  assumed. A built board with a thermocouple would replace all of it.
- **The MOSFET's own model is too slow for short pulses.** Check 4 shows
  it: for a 10 ms pulse the model reaches 19 % of the datasheet's
  resistance where the datasheet's curve reads about 60 %, and for
  100 ms, 88 % against 100 %. Only the 1 s point agrees, and that point
  cannot disagree. So bursts under about a tenth of a second are hotter
  than this model says, and the held-still times above are optimistic.
  The curve was read by eye. Fitting the store to that curve would be
  the next step.
- **Resistance rising with temperature during the burst.** The script
  prints one unchecked line with it included, motor turning: 1.7 s
  under 125 °C but only 3.4 s under 150 °C.
- **Which case a held-still motor is in.** Shared or one MOSFET depends
  on where the wave stops and on how the controller switches. Not
  worked out here.
- **The sensitivity table and the plot** show the turning case only.
- **Solder and contact resistance** either side of the pad.
- **Part of the switching heat.** It counts the gate-to-drain charge
  time only. Lesson 08 finds the edge is about 1.4 times longer, and
  the diode's stored charge adds more.
- **Neighbours.** Six MOSFETs heat one board. Each is modelled alone.
- **Heat spreading sideways** in the copper, which helps.
