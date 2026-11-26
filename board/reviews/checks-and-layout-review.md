# Checks and layout review: the prototype channel

Written 2026-11-25. An independent reading of `board/channel/check.py`,
`sim/baseline_vesc6/board_quality.py` and `board/channel/thermal.py`,
and a set of measurements made on the board file with small `pcbnew`
scripts kept outside the project. Nothing in the project was changed
except this file. `layout.py`, `schematic.py` and `loop.sh` were not
run.

**Which board was measured.** `board/channel/kicad/channel.kicad_pcb`
was being rebuilt while this was written. It was read at 20:54 to
20:58 (the file saved at 20:51) and again at 21:00:36 (the file saved
at 20:59:56). Every figure below is from the second reading unless it
says otherwise, and every finding was present in both. The one
exception is the high-voltage spacing count (finding 6), run once on a
copy of the 20:51 file.

## What to take away

- **Today's fault (heat vias that touched nothing) is fixed.** Measured
  in 16 directions round each of the 150 heat vias, on every layer:
  all are fully joined to their copper on the front and on the back.
- **Two layout faults were found that no check looks for.** The whole
  motor current is squeezed through 2.4 mm of copper on the back of
  the board, and the current measurement is wired so that it also
  measures voltage lost in the power copper and the ground plane.
- **Two faults in the checks are of the same kind as today's.** The
  rule check throws away every warning (today's fault was announced by
  150 warnings that were explained away), and a failed rule-check run
  would be judged on the previous run's results.
- **The heat calculation leaves out a layer that is on the board**
  (the solder mask over the back islands) and passes its hardest case
  with 3 °C to spare using a resistance figure read at a lower
  temperature.

Terms used here. A **zone** is an area KiCad fills with copper. A
**via** is a plated hole joining layers. A **plane** is a whole layer
of copper. A **shunt** is the small resistor the current is measured
across. **Kelvin connection**: two thin tracks that leave from the
resistor's own pads and carry no power current, so the amplifier sees
only the resistor's voltage. **Creepage** is the shortest path along a
surface between two conductors.

## Findings, worst first

"Board" findings are about the copper. "Check" findings are about a
check that can pass while its claim is false.

| # | Kind | What | How I know | To fix, or to check automatically |
|---|---|---|---|---|
| 1 | Board | Each motor wire's whole current passes through a neck of 2.4 mm of back copper (two strips of 1.2 mm), where the shunt's 20 ground vias punch through the phase island | Measured: island is 7.2 mm wide, 2.4 mm at y = 31 to 33, all three phases. The phase net has no other copper between the half-bridge and the motor pad | Move the shunt's ground vias out of the island's path, or add phase copper on the front. Check: narrowest cut of each power zone between its two ends, against a stated minimum |
| 2 | Board | The current amplifier's negative input is tied to the ground plane 18 to 47 mm from the shunts, and its positive input is tapped at the MOSFET's pin, not the shunt's pad. Neither is a Kelvin connection | `circuit.py` line 117 puts `SN` on net `GND`; measured: U1 pins 12, 13, 22 each go 0.7 to 1.3 mm to a via; the `SP_x` tracks end at y = 23.77 on the MOSFET source pads, the shunt pad starts at y = 25.43 | Give each shunt its own sense net pair, leaving from the pads' inner edges and routed side by side. Check: the sense tracks' ends lie inside the shunt pads, and the `SN` net is not the plane |
| 3 | Check | The rule check counts errors only. Warnings are dropped, so they can grow unseen. Today's moat showed as 150 "via not connected" warnings, which STATUS.md explained as harmless | `check.py` line 68 keeps `severity == "error"`. Today: 19 `track_dangling`, 27 `silk_over_copper`, 34 `silk_overlap`, 1 `silk_edge_clearance` | Record warnings by type as well as errors, each with a written reason |
| 4 | Check | If `kicad-cli` fails or is killed, the check reads the previous run's `drc.json` and can pass | `check.py` lines 65 to 67: return code not looked at, old file not removed first | Delete the file before the run, fail on a non-zero return code, compare the report's date with the board file's |
| 5 | Check + board | The decoupling check reports "0 too far" but looks only at 3.3 V pins. The gate driver's own capacitors (supply, charge pump, gate supplies) are about 9 to 11 mm from their pins | `check.py` line 168. Measured from placements: C9 to U1 pins 5/6 10 mm, C14 to pin 40 10.7 mm, C11/C12/C13 about 9 mm. Datasheet asks for "as near to the pin as possible" (DRV8353, SLVSDY6A, page 78) | Add every capacitor the datasheet names to the check, by pin. Then move them |
| 6 | Board | Battery-voltage copper sits 0.2 mm from 3.3 V signals in many places. Whether 0.2 mm is enough at 50 V is **not verified** | Custom rule on a copy of the board: 503 places where a high-voltage net is closer than 0.6 mm to another net, many at 0.2 mm (for example `VBUS` to `INH_C`, `PH_A` to `+3V3`) | Owner's decision on a spacing figure, from a standard that someone has read. Then a net class for the high-voltage nets, with a planted-violation test |
| 7 | Check | `thermal.py` leaves out the solder mask over the back islands, and judges the 147 °C case with an on-resistance factor read at 125 °C | Measured: nothing on the back mask layer opens the islands. `thermal.py` lines 27, 61, 94 | Add the mask (or open it) and read the factor at the temperature the answer lands on. See detail |
| 8 | Check | `thermal.py`'s "by hand" lines compare the script with numbers typed from the same formula. Its via count, hole size, board thickness and island area are typed in, not read from the board | Lines 34, 35, 42, 80, 88, 123. `check.py`'s heading says the calculation is "tied to the vias actually on the board"; the only tie is the number 25 written in both files | Pass the measured count, drill, thickness and island area from `check.py` into `thermal.py` |
| 9 | Check | The "joined to the island" test samples four points, north, south, east and west. Four thin spokes (KiCad's "thermal relief") point exactly those ways and would pass | `check.py` lines 190 to 195. Today the zones use solid connection, measured | Sample 16 directions, or assert the zone's connection setting is solid. Also check the front, and the inner supply plane for the high side |
| 10 | Board | The high-side gate tracks are 32 to 48 mm long and run 4 to 8 mm (up to 19 mm) from their return tracks | Measured, see detail. Datasheet: "Minimize the loop length" (SLVSDY6A page 78) | Route each gate track beside its return as a pair. Check: greatest separation of the pair |
| 11 | Board | Each bus capacitor's ground pad has one ground via within 4 mm | Measured, C1 to C8. Datasheet asks for "numerous vias" on this path (page 78) | Four or more vias at each pad. Check: count them |
| 12 | Check | The isolation-gap check looks at track **ends** only, samples zones every 1 mm, ignores pads, and does not check which side a net is on | `check.py` lines 115 to 122. Measured today: gap is clean (see detail) | Test each track as a line against the strip; add "no net has copper on both sides" |
| 13 | Check | The plane check measures each straight piece by itself, counts the battery plane as good cover, and leaves out the phase and shunt nets by name | `board_quality.py` lines 83, 87; `check.py` line 127. Measured: not hiding anything serious today | Follow each track end to end; report cover by plane net; exclude by place, not by name |
| 14 | Check | The factory check prints "smallest hole 0.30 mm". The smallest hole is 0.20 mm | `board_quality.py` line 222 looks at vias only; U1's footprint has 25 holes of 0.2 mm | Include pad holes. No factory's answer changes today |
| 15 | Board | 19 `track_dangling` warnings (17 traced): 9 are 0.3 mm width-change stubs, the rest are tracks that meet another track part-way along, and at least one is a 2.5 mm dead end | Each one traced, see detail | Make the router end tracks on a shared point; then hold the count at 0 |
| 16 | Board | Converters' centre pads have one via each | Measured: U8 1, U9 1 | Low priority. See detail |
| 17 | Check | `check.py` says "It does not rebuild anything" but runs `schematic.py`, which writes the schematic | `check.py` lines 4 and 61 | Say so, or split the checking half out |

## Detail

### 1. The motor current passes through a 2.4 mm neck

The path of one phase's current, measured: MOSFET pads on the front,
down the 25 heat vias under the low-side MOSFET, along the copper
island on the back (7.2 mm wide), to the motor wire pad at y = 41.5.
The phase net has no zone on the inner layers and its front zone stops
at y = 22.6, so the back island is the only path.

At y = 31 to 33 the shunt's ground pad sits on the front, directly
above. Its 20 ground vias go through the board and KiCad clears the
phase island round each. What is left is two strips, 1.2 mm each:

| Height y, mm | 30 | 31 | 33 | 35 |
|---|---|---|---|---|
| Phase island copper, mm (all three phases) | 7.2 | 2.4 | 2.4 | 7.2 |

A rough size for it, assuming 35 µm copper (the stack-up is not in the
board file; not verified): copper that thick is about 0.5 mΩ per
square. Two strips 1.2 mm wide and 3 to 4 mm long are about 0.8 mΩ,
more than the 0.5 mΩ shunt. At 60 A amplitude that is about 1.4 W in
a few square millimetres. The project's own track formula
(`board_quality.current_capacity`, written from memory, as its comment
says) gives 4.5 A for a 2.4 mm outer track at 10 °C rise. A short neck
with wide copper either end does much better than a long track, so
that is not the true limit. The true figure was not calculated.

README.md already says the power copper "was not calculated against
60 A". This is the specific place it matters.

Not covered: the length of the neck finer than 1 mm; heating; the 25
vias' share of current (60 A over 25 vias is 2.4 A each; a via's
current rating was not read from any source).

### 2. The current measurement is not a Kelvin connection

The datasheet (DRV8353, SLVSDY6A, pages 7 and 9) describes `SNx` as
"Shunt amplifier input. Connect to the low-side of the current shunt
resistor", and `SPx` as connecting to the MOSFET source "and high-side
of the current shunt resistor".

**Negative side.** `circuit.py` line 117 gives `SN` the net `GND`.
The layout then treats those pins like any ground pin: a 0.74 to
1.3 mm stub to a via into the ground plane, at x = 68 to 74. The
shunts' ground pads are at x = 27, 39 and 51: 18 to 47 mm away. The
amplifier therefore measures the shunt **plus** whatever voltage the
return current makes in the plane between the two. All three phases
share that plane, so each reading also contains a part of the other
two.

**Positive side.** The `SP_x` tracks end on the low-side MOSFET's
source pins (y = 23.77). The shunt's pad begins at y = 25.43. The
1.7 mm of power copper between them, about 4.4 mm wide, carries the
full current and is inside the measurement.

Rough size, same 35 µm assumption: the positive side adds about 0.1
to 0.2 mΩ and the plane a similar amount, against a 0.5 mΩ shunt.
That is an error of tens of percent, and it changes with temperature
because copper's resistance does. Not simulated; these are
order-of-size estimates.

A net name cannot fix this. As long as `SN` is the net `GND`, the
router is free to join it to the plane anywhere, and every check that
trusts net names will say it is connected. The usual cure is a
separate net for each sense line, joined to the power net at one
chosen point (KiCad calls the part a "net tie").

Sim/05's measurement chain should be told about this: it models the
shunt as exactly 0.5 mΩ.

### 3. Warnings are thrown away

`check.py` line 68 counts violations whose severity is "error". KiCad
files `via_dangling`, `track_dangling` and the silkscreen findings as
warnings. STATUS.md records the moat as "150 'via not connected'
warnings... They are connected. KiCad's warning looks for a track."
That sentence was wrong for hours. KiCad was right.

The same shape exists now: 19 `track_dangling` warnings (17 on the
20:51 board), none recorded, none explained. See finding 15 for what
they are.

Tighten: a recorded count per warning type, with the reason written
beside it, so that a new warning fails the check until someone looks.

### 4. A failed rule-check run is judged on old results

Lines 65 to 67 run `kicad-cli` with no look at its return code, then
read `out/drc.json`. If `kicad-cli` crashes, runs out of memory (it
happened today) or times out part-way, the file from the previous run
is still there and is read as if fresh.

Related: `kicad-cli pcb drc` in KiCad 9.0.8 has no option to refill
zones (checked in its `--help`). The rule check and every `pcbnew`
measurement use the fill saved in the file. A board saved with a
stale or empty fill is judged on that fill. With empty fills the
isolation check passes vacuously ("copper at 0 points"). Not seen
today; nothing would catch it.

### 5. The gate driver's capacitors are far, and the check cannot see

The decoupling check walks pins on nets `+3V3` and `+3V3_F` only. The
gate driver's capacitors are on other nets, so the check's "0 beyond
4 mm" says nothing about them. Measured from the placement (capacitor
pad or centre to pin centre, straight line):

| Capacitor | For | Distance to its U1 pin |
|---|---|---|
| C9, 100 nF 100 V | Battery supply, pins 5 and 6 | 10.1 mm |
| C14, 1 µF | `DVDD`, pin 40 | 10.7 mm |
| C11 or C12, 1 µF | `VCP` pin 7, `VGLS` pin 2 | about 9 mm |
| C13, 47 nF | `CPH`/`CPL`, pins 3 and 4 | about 9 mm |

The datasheet (page 78) asks for the supply and `DVDD` capacitors "as
near to the pin as possible". Which of U1's three `VBUS` pins is the
driver supply and which the regulator input was not re-read here.

Other weaknesses in the same check: distance is a straight line, not
along copper; the "ground via close by" is the nearest ground via of
either ground (line 171 uses `startswith("GND")`, and the via list
mixes `GND` and `GND_F`), whether or not it is joined to that pad.

### 6. 0.2 mm between 50 V and 3.3 V: not verified

The board's rule is 0.2 mm everywhere. The outer zones keep 0.5 mm,
but tracks, vias, pads and the inner planes use 0.2 mm. A rule added
to a **copy** of the board (never the project) asked for 0.6 mm
between any of `VBUS`, `PH_x`, `GH_x`, `VCP`, `CPH`, `BUCK_SW`,
`BUCK_BST` and any other net. It found 503 places. Smallest gaps:

| Pair | Places | Smallest, mm |
|---|---|---|
| `VBUS` to `GND` | 104 | 0.20 |
| `PH_A/C` to `GND` | 58 | 0.20 |
| `VBUS` to `INH_C`, `INL_C`, `TEMP_FET`, `DVDD`, `BUCK_FB`, `VBUS_SENSE` | 10 | 0.20 |
| `PH_A` to `+3V3` | 1 | 0.20 |
| `PH_x` to `SO_x`, `SENS_x`, `EN` | about 20 | 0.30 |

Which layer each is on was not split out. The 0.6 mm figure is only
a threshold to count with, not a recommendation.

Is 0.2 mm reasonable at 50 V? **Unverified.** The usual source is the
standard IPC-2221, which is not free and was not read (the project's
own `board_quality.py` says the same). No figure from it is given
here. Two things can be said without it. First, 50.4 V with switching
spikes on top is the working voltage, not 50 V. Second, a single
solder bridge or whisker across 0.2 mm puts the battery on a 3.3 V
logic pin, and the isolators are then the only thing between the
battery and the FPGA. Some gaps cannot be widened: the driver's own
pins are 0.25 mm apart.

### 7. The heat calculation: what has nothing behind it

- **Solder mask on the back islands.** Nothing on the back mask layer
  opens the islands (measured: no zone or drawing on `B.Mask`), so
  they are covered by mask and the insulating pad presses on mask, not
  copper. `thermal.py` has no term for it. With typical figures
  (25 µm thick, 0.2 W/m·K: **assumed, not from any datasheet**) over
  the 40 mm² island it is about 3 °C/W, nearly as much as the
  insulating pad's 4.1. At 7.7 W that is roughly 24 °C more. Either
  open the mask or add the term.
- **The 147 °C case.** Line 94 uses the on-resistance factor 1.75,
  read by eye at 125 °C (line 27), and lands at 147 °C against a
  150 °C limit. At 147 °C the factor is higher than at 125 °C, so the
  heat is higher, so the temperature is higher again. The calculation
  should be repeated until it settles. The factor at 150 °C was not
  read here (figure 8 is a graph; not verified).
- **No margin on assumed figures.** Pad thickness and conductivity,
  plating, frame temperature are all "assumed", and the pass is by
  2%. The check says PASS where "depends entirely on assumptions"
  would be truer.
- **Contact.** No term for the two faces of the insulating pad, nor
  for the 25 open holes in the island's area.
- **Switching loss** uses one gate current for both edges and leaves
  out the diode's loss during dead time. 300 mA is a real setting of
  the driver (SLVSDY6A page 13); that firmware will choose it is
  assumed.
- **Island sizes** agree with the board today: 40.3 mm² measured for
  the high side against 7.2 x 5.6 in line 42. The low-side figure
  (7.2 x 12) is not the island on the board (about 177 mm², with the
  neck of finding 1 in it); it is not used in any pass or fail line.

### 8. "By hand" lines that are not independent

Line 80 passes if the script's result is within 0.05 of 3.86. Line 88
compares with 7.6. Line 123 recomputes with 12.5, 0.25, 154 and 78
typed in. Each number came from the same formula. They would catch a
typing slip later. They would not catch a wrong formula, a wrong
datasheet figure or a board that changed. The tolerance on line 124
is 0.5 s on about 3 s, 16%.

`N_VIAS`, `VIA_DRILL`, `BOARD_THICK` and the island areas are
constants. They match the board today (measured: 25 vias, 0.3 mm
drill, 1.6 mm). If the layout changes to 16 vias and `VIAS_PER_MOSFET`
is lowered to match, `thermal.py` still calculates with 25.

### 9. The joined-to-island test would pass four spokes

`touches_back` looks 0.08 mm outside the via's ring at four points
and wants three. KiCad's other way of joining a zone to a via is four
spokes, which point north, south, east and west: exactly where the
samples are. That board would pass with a small fraction of the
copper. The test also looks only at the back. On the front the via
sits in the MOSFET's pad, which is fine. For the high side the supply
plane on inner layer 2 also joins all 25 (measured), and nothing
checks that it stays so.

Measured today with 16 points per via: front 25 of 25 and back 25 of
25 for all six MOSFETs; inner layer 2, 25 of 25 for the three
high-side ones. The zones' connection setting is solid.

The count on line 185 counts any via whose centre is inside the pad's
box, whatever its net or size.

Not checked by anything: whether these open holes inside the MOSFET's
solder pad draw solder away from the joint. That is an assembly
question for the factory. Not verified.

### 10. Gate drive loops

The datasheet (page 78) defines the loops: gate pin to the gate, back
from the source to `SHx` (high side) or `SPx` (low side), and says to
keep them short. Measured, track against its return track:

| Gate | Length, mm | Typical gap to its return, mm | Largest gap, mm |
|---|---|---|---|
| High A | 47.4 | 7.6 | 18.7 |
| High B | 48.0 | 6.4 | 16.2 |
| High C | 32.1 | 3.7 | 11.0 |
| Low A | 46.7 | 0.8 | 6.8 |
| Low B | 39.0 | 0.8 | 3.3 |
| Low C | 33.2 | 1.4 | 3.6 |

The low side is close to a pair. The high side is not: gate and
return go separate ways. The first 4 to 7 mm of each gate track is
0.2 mm wide, the rest 0.4 mm. The length is set by where the driver
sits (x = 72, against x = 27 to 51 for the MOSFETs). What ringing
this causes was not simulated; lesson 02 could be given these
lengths.

The phase net's return track is one of the nets left out of the plane
check. Measured anyway (finding 13): it is covered except near the
motor pads.

### 11. Bus capacitors

Good: each ceramic's supply pad is 0.6 mm from a high-side MOSFET's
drain pad. The supply reaches the half-bridges through the inner
supply plane (49 mm wide) and the heat vias; the front supply band is
only 2.8 mm wide between the battery pad and the bridges, which is
fine only because the plane is there.

Weak: each of C1 to C8 has one ground via within 4 mm of its ground
pad. The return from the shunt comes back through the inner ground
plane, which has a hole about 4 mm wide under every MOSFET (measured:
4 to 6 mm of copper left in an 8 mm column there, known and recorded
in STATUS.md), and then up that one via.

### 12. The isolation gap

Measured today, and clean:

| | |
|---|---|
| Zones on all four layers stop at | x = 133.0 and 136.0: a 3.0 mm gap |
| Nearest track, via or pad either side | x = 131.2 and 137.2: 6.0 mm apart |
| Isolator pads, inner edge to inner edge | 7.24 mm |
| Copper under the isolator bodies, any layer | none |
| Nets with copper on both sides | none |

The isolator's package gives more than 8 mm of creepage (ISO776x,
SLLSER1H, page 9, DW-16 column). The same page warns that the board's
pads and copper must not reduce it. Here the board's 3.0 mm zone gap
is the smallest distance on the outer layers, so the board, not the
part, sets the figure. For keeping a 50 V battery from an FPGA that is
ample. It is not the part's rating, and README's "3 mm gap" is the
honest number to quote.

The check's weaknesses (none bites today): line 116 tests a track's
two ends, so a track from x = 132 to x = 137 passes; zones are
sampled every 1 mm from y = 1 to 49, missing the strips at each edge;
pads are not looked at; nothing says a power-side net may not appear
on the FPGA side. The printed "2156 sample points per zone layer" is
539 per zone layer.

### 13. Plane under signal tracks

Three weaknesses, each measured to see whether it hides something.

- **Piece by piece.** A bare stretch crossing a bend is counted as two
  short ones. Half the pieces on this board are under 1.05 mm, so a
  2 mm limit is hard to reach. Following each track end to end
  instead: longest 1.74 mm (the check says 1.65), still none over
  2 mm. Nothing hidden today.
- **Any plane counts.** 149 mm of back-layer signal track has the
  battery plane as its only neighbour, including 45 mm of `TEMP_FET`
  and 8.6 mm of `VBUS_SENSE`. The battery plane carries switching
  noise. The check calls this covered.
- **Nets left out by name.** `PH_x` and `SP_x` tracks are the gate
  returns and the current-sense inputs, the tracks that most need a
  plane. Measured: 54 of 476 mm bare; end to end the longest are 5.2
  and 5.1 mm, at the motor pads (through-hole pads, which cut both
  planes), then 2.2 mm; elsewhere under 1.1 mm. Acceptable today, but
  it should be measured, with the area under the MOSFETs excused by
  place.

The "by hand" band on line 146 (measured within 25% above the hand
figure) was set after seeing the result. The recorded longest stretch
(line 40) would also match a different track of the same length.

### 14. Smallest hole

`board_minimums` takes "drill" and "ring" from vias only. U1's
footprint carries 25 plated holes of 0.20 mm in its centre pad, with
a 0.15 mm ring. All three factories list 0.15 mm or smaller holes, so
no answer changes, but the printed line is wrong, and PCBWay's ring
limit (0.15 mm) is met with no margin. JLCPCB and PCBWay both say
holes under 0.2 mm or small vias cost more (remarks in `limits.json`).

Also: "gap" is the board's rule, not a measurement; copper-to-edge
looks at tracks only, not zones, pads or vias.

### 15. The dangling tracks

The count was 17 on the 20:51 board and 19 on the 20:59 board. The
17 were each traced on the board; the two newer ones were not.

- **Nine are 0.3 mm long, 0.4 mm wide** (`GL_A`, `GH_B`, `GH_C`,
  `GL_C`, `VGLS`, `CPL`, `CPH`, `VCP`, `BUCK_SW`): the step where a
  track changes width. One end stops on the body of the
  next track, not on its end point. Joined by overlap; harmless.
- **`SO_C`, `INL_C`, `BUCK_FB`, `CS_ADC2`, `PH_C`:** the router ended
  a track part-way along another instead of at its end. KiCad counts
  the board as fully connected (0 unrouted), so they are joined.
- **`PWM_BL_F`:** a 2.52 mm track from isolator U10 pin 5 that ends
  on nothing. A dead end. Harmless at these speeds; it should go.

Not verified: whether every one of the second group truly touches.
KiCad's "0 unrouted" is the evidence, not a measurement here.

### 16. Centre pads of the converters and the gate driver

U8 and U9 (ADS7038) each have one via in the centre pad. The
datasheet says to connect it to ground (SBAS979C page 3) and to solder
it "for thermal and mechanical performance" (page 83). It is
connected. One via is thin for a ground return but these chips make
little heat. U1's centre pad has the footprint's own 25 holes; that
each reaches the ground plane was not measured.

### 17. Silkscreen

27 `silk_over_copper` warnings, all part labels that KiCad clips where
they cross a pad opening. 34 labels overlap each other and one runs
off the board edge (L1). No ink lands on a pad. Cosmetic, but they are
warnings nobody records (finding 3).

## What this review did not cover

- **Nothing was simulated.** Every milliohm and watt above is a rough
  estimate assuming 35 µm copper. The stack-up is not in the board
  file.
- **No spacing standard was read.** Finding 6 says how close things
  are, not how close they may be.
- **Layers of the 503 close places** were not split out, and the count
  is from the 20:51 board.
- **The neck** (finding 1) was measured in 1 mm steps along its
  length; its heating was not calculated.
- **Inner-layer connection of each via**, other than the heat vias,
  was not measured: whether every ground via truly joins its plane.
- **The MOSFET's on-resistance graph** was not re-read.
- **`layout.py` and `boardlib.py`** (the router) were not audited,
  only the board they made. `schematic.py`, `circuit.py` and the
  footprints are covered by the other review in this folder.
- **The 3.3 V regulator's layout** against the datasheet's page 78
  list was not looked at.
- **Solder paste, mask slivers, and how the board would assemble.**
- The board was being rebuilt during the review. A later build may
  differ from the one measured at 21:00:36.
