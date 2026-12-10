# Lesson 06: the heat path, over time

**What to take away:** with the D2PAK MOSFETs (Infineon IPB027N10N5,
since 2026-11-30) and the frame at 50 °C, 60 A never takes a MOSFET
past our 125 °C limit, however long it lasts. The junction settles at:

- **71 °C** with the motor turning,
- **80 °C** held still, with the two MOSFETs of a pair sharing the heat,
- **110 °C** held still, with one MOSFET taking it all.

It gets 90 % of the way there in about 7.8 seconds.

That margin rests on figures nobody has measured yet. Four of them,
halved or doubled, take the worst case over 125 °C: the copper plating
in the holes (half the assumed thickness gives 141 °C), the pad's
thickness or its conductivity (126 °C either way), and the frame (at
100 °C, 160 °C, reached after about 1.4 s). See "What moves the
answer"; the sections below give the same figures in more detail.

### 2026-11-27 to 2026-11-30: TI's CSD19536KTT

The same D2PAK size, with 2.4 mΩ at most (2.7 now), 1.7 times that at
125 °C (1.65 now, from Infineon's "max" curve), and 0.4 °C/W junction to
case (0.6 now). It settled at 67, 76 and 102 °C, and only two of the
figures above took it over 125 °C: the plating (130 °C) and the frame
(152 °C after about 1.8 s). Changed for price and stock
(board/decisions.md, 34). Until 2026-12-10 the rest of this README gave
its figures; it now gives the IPB027N10N5's, as `run.py` prints them.

Run it with `python3 run.py`. `make check` runs it too (the Makefile
runs every `sim/*/run.py` from the top of the project and stops at the
first that exits non-zero).

### Until 2026-11-27: the 5 × 6 mm MOSFET

This lesson was first written for TI's CSD19532Q5B (5 × 6 mm, 4.9 mΩ,
0.8 °C/W junction to case, 150 °C maximum, 25 holes under a small pad).
For that part the steady temperature at 60 A was far over the limit, so
only the heat stores bought time. It found:

- turning: past 125 °C after about **1.3 s** (thermal.py's rough figure
  then said 3 s);
- held still: about **0.3 s** with the heat shared, **0.1 s** if one
  MOSFET took it all, and none at all if it was already holding 30 A
  still with one MOSFET (147 °C before the burst);
- the model of the part alone (check 4) agreed with its datasheet's
  curve at 1 of 4 points.

Those findings are why the MOSFETs were changed. The figures above are
from the old version of `run.py` in the project's history (commit
6a49715); the script now models only the D2PAK.

## The idea

Heat flows like current. A temperature difference pushes it, the way a
voltage pushes current, and each piece of the path resists it. That
resistance is counted in degrees per watt (°C/W): push 1 W through
3.5 °C/W and the hot end sits 3.5 °C above the cold end.

Each piece also stores heat as it warms, the way a capacitor stores
charge. That is its heat capacity, in joules per degree (J/°C). Storage
is why a short burst can be survived even where a long one cannot: the
heat goes into warming the metal before it has to get all the way out.

The **junction** is the working silicon inside the MOSFET, the part
whose temperature is limited.

[thermal.py](../../board/channel/thermal.py) treats the whole path as one
resistance and one store. This lesson splits it into a chain of three:

| Store | Holds | Then through |
|---|---|---|
| The MOSFET (junction and the D2PAK package) | 0.802 J/°C | 1.66 °C/W (junction to case, and half the holes) |
| The board under its tab | 0.325 J/°C | 1.06 °C/W (the other half of the holes) |
| The copper island on the back | 0.0196 J/°C | 1.03 °C/W, the insulating pad, to the frame |

The resistances add up to the same 3.74 °C/W as `thermal.py`. The
script steps the chain through time with scipy.

The package and board stores use the same assumed 2 MJ per cubic metre
per degree as `thermal.py`, on the D2PAK's body (10.06 × 8.98 ×
4.44 mm, the middle of each range, datasheet page 10: E, D, A) and on
the board under its tab land (9.40 × 10.80 mm, page 10: F2, F4). No
measurement is behind that figure.

## What is checked

Every simulated figure has a hand figure beside it, and the script fails
if they differ by more than the tolerance printed on the line.

| Check | Result |
|---|---|
| 0. The figures copied from `thermal.py` still give what it prints | 57, 57, 65, 71, 80, 110 °C and 3.74 °C/W, all equal |
| 1. Steady temperature at 30 A, three cases | 57, 57 and 65 °C, within 0.1 % |
| 2. Time constant (how long to get 63 % of the way) | 4.2 s as one store; 3.4 s (area time) as a chain, within 0.5 % |
| 3a. Steady temperature at 60 A, three cases | 71, 80 and 110 °C, within 0.1 % |
| 3b. Does 60 A ever pass 125 °C or 175 °C? | never, in all five starting cases; simulation and hand agree |
| 3c. Time to cover 90 % of the rise | 7.8 s, within 0.2 % of the hand formula (tolerance 3 %) |
| 3d. A case that does pass 125 °C: frame at 100 °C | 1.41 s, within 0.1 % of the hand formula (tolerance 3 %) |
| 4. The MOSFET alone against its datasheet's pulse curve | not a pass or fail: 0 points of 4 agree |

What each check is worth:

- **Checks 0, 1 and 3a are wiring tests.** Check 0 shows the copied
  figures are copied correctly. Checks 1 and 3a compare a long
  simulation with "frame + watts × 3.74". A chain's steady temperature
  is set by the sum of its resistances whatever the stores hold, so the
  two cannot disagree unless the chain is joined up wrongly. With this
  part, though, the steady temperature *is* the answer, so 3a is the
  check that matters most, and it is only as good as the assumed parts.
- **Check 3b** is how an "infinite" burst is checked honestly. There is
  no time to compare, so the check is that both sides say "never": the
  hand side because the steady temperature is under the limit, the
  simulation because 120 s of 60 A (over 30 time constants) stays under.
  If either side gave a finite time and the other did not, it would fail.
- **Check 3c** is independent: a formula for two stores against
  stepping three through time. Because the on-resistance is held fixed,
  the chain is linear, and the share of the way covered at any moment is
  the same for every size of step. So one time serves all the cases; the
  script checks this too, on the smallest step against the largest.
- **Check 3d** keeps the search for the longest burst tested on a finite
  answer. With the frame at 50 °C it never finds one, and a search that
  only ever answers "for ever" could be broken without anyone noticing.
- **Check 4** is the only comparison with something outside this
  project, the datasheet's curve. The model does not pass it.

The hand formula in 3c and 3d leaves out the island's small store (2 %
of the total). That is why the tolerance is 3 %; the gap found is 0.2 %.
Both sides share the same assumed parts, so these checks show the sums
are right, not that the parts are.

## The result that matters

Starting steady at 30 A with the frame at 50 °C, then 60 A and held
there. Heat in one MOSFET: 5.5 W turning, 8.0 W held still and shared,
16.0 W held still with one MOSFET taking it all.

| 60 A | Settles at | Passes 125 °C |
|---|---|---|
| Motor turning | 71 °C | never |
| Held still, shared by the pair | 80 °C | never |
| Held still, one MOSFET takes it all | 110 °C | never |

A turning motor's current is a sine wave, shared in turn by all the
MOSFETs. Held still, the current stops at one point of the wave and
stays there, so the same MOSFETs carry it all the time. Whether the
pair shares it or one takes it all depends on where the wave stops and
on how the controller switches.

**When deciding how long the controller may hold 60 A:** as long as the
frame stays near 50 °C, the MOSFETs do not limit it. The worst case
keeps 15 °C below our limit. That margin is not large against the
unmeasured figures below.

The plot, `heat_path.png`, shows the worst case: turning at 30 A, then
60 A held still in one MOSFET for 25 s, then back. The dashed line is
the unchecked case with the on-resistance following temperature; the
dotted line is `thermal.py`'s single store.

## What moves the answer

The last table the script prints halves and doubles each assumed figure.
It is not checked against anything: it shows which guess matters most.

| Assumed figure | Halved: one MOSFET, 60 A held still | Doubled |
|---|---|---|
| Hole plating, 25 µm | **141 °C**, past 125 °C after 8.3 s | 95 °C |
| Pad thickness, 0.5 mm | 102 °C | **126 °C**, past 125 °C after 17.4 s |
| Pad conductivity, 3 W/m/K | **126 °C**, past 125 °C after 17.4 s | 102 °C |
| Every heat capacity | 110 °C (no change) | 110 °C (no change) |
| Frame temperature, 50 °C | 85 °C | **160 °C**, past 125 °C after 1.4 s |

- **Frame temperature** matters most. At 100 °C even the shared
  held-still case reaches 130 °C. How hot the frame gets, with all six
  MOSFETs and the motor heating it, is not worked out anywhere yet.
- **Hole plating** is next. A board house's thin plating would take the
  worst case over the limit. Worth asking for, or measuring.
- **The pad:** a worse pad (thicker, or half as conductive) reaches
  126 °C, just over the limit, after 17 s of 60 A held still.
- **Heat capacity** changes how fast the junction gets there, not where
  it ends up. With the steady figure under the limit, it does not change
  the answer at 50 °C.

## What this does not cover

- **Nothing here is measured.** Plating, pad, heat capacities and frame
  temperature are assumed. A built board with a thermocouple would
  replace all of it.
- **The MOSFET's own model is far too slow for short pulses.** Check 4
  puts the whole D2PAK's store (0.80 J/°C) behind 0.6 °C/W, a 0.48 s
  time constant. The datasheet's curve (diagram 4, page 6) says the
  junction gets 52 % of the way in 10 ms and 95 % in 100 ms; the model
  gets 2 % and 19 %. The silicon and the copper just under it fill
  first. This does not move the steady temperatures, which are the
  answer at 50 °C. It does mean the 1.4 s in a 100 °C frame, and the
  8.3 s with thin plating, are longer than the real times. The curve was
  read off the page drawn at 300 dots per inch, by measuring where the
  line's pixels fall: reading with a ruler, not data from Infineon.
- **Resistance changing with temperature.** The 1.65 factor is the
  value at 125 °C. The junction never gets that hot here, so the fixed
  factor overstates the heat. The script prints one unchecked line with
  the resistance following diagram 9: 67 °C turning (not 71) and 105 °C
  with one MOSFET held still (not 110). That curve was read the same
  way as diagram 4, at 150 dots per inch.
- **Solder and contact resistance** either side of the pad.
- **Part of the switching heat.** It counts the gate-to-drain charge
  time only, with a gate current that is a placeholder. Lesson 08
  finds the edge is longer than this, and the diode's stored charge
  adds more.
- **Neighbours.** Six MOSFETs heat one board. Each is modelled alone.
- **The frame warming.** It is held at a fixed temperature whatever
  flows into it.
- **Heat spreading sideways** in the copper, which helps.
- **The low-side MOSFETs.** Only the high side is modelled; `thermal.py`
  finds the low side's path the same to one decimal place.

## Where the figures come from

From the IPB027N10N5 datasheet (Infineon, Final Data Sheet Rev. 2.4,
2017-07-11, `docs/datasheets/ipb027n10n5.pdf`, logged in
`board/datasheet-log.md`): on-resistance 2.7 mΩ maximum at 25 °C and
10 V on the gate (page 4, table 4); junction to case 0.6 °C/W maximum
(page 3, table 3); 175 °C maximum junction (page 3); gate-to-drain
charge 23 nC typical (page 4, table 6); on-resistance against
temperature (diagram 9, page 8, "max" line, read from the drawn page:
1.65 times at 125 °C); transient thermal impedance (diagram 4, page 6,
single-pulse line, read from the drawn page); package size (page 10).
The CSD19536KTT's sources are in this file's git history. The board figures (90 holes of 0.3 mm under each
tab, a 12 × 13.5 mm back island per high-side MOSFET) come from
`board/channel/layout.py` by way of `thermal.py`.
