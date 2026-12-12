# The two-channel board's layout: where it stands

**December 12 update.** See [Rev A status](../STATUS.md#checks-2026-12-12) and [routing record](CAM.md). The December 10 figures below are historical. Use the exact revision in the owner review package for current evidence.

Written 2026-12-10 by the layout work, for merging into STATUS.md, features.md and decisions.md by whoever keeps
those. **Nothing here has been sent to a board maker, and nothing may be without the owner's own review.**

**Take away:** every part is placed with no courtyard overlap, the power copper is drawn and measured, and the
tracks are laid by the project's own router. The board is **not finished**: see "What is not routed" and the
OPEN items. The numbers in "Results" are from the last run and say which circuit they belong to.

## How it is made

`python3 board/dual/layout.py` writes `kicad/dual.kicad_pcb` from `circuit.py` (read at run time: a part added
there is placed on the next run), in stages. `--stop-after=place|power|left|rest` stops early.

| stage | what it does | about how long |
|---|---|---|
| place | outline, holes, every part, the module's printed outline, keep-out under it | 5 to 15 s |
| power | battery, bus, phase and ground copper, planes, the isolation gap | 5 s |
| left | the shunts' sense pairs by hand; then the left half by the negotiating router | 15 min |
| rest | the right half and what spans both | see Results |
| repair | what KiCad still lists as unconnected, tried again (up to 3 rounds) | see Results |

It also writes `kicad/dual.kicad_dru` (the custom rule) and `kicad/dual.kicad_pro` (the channel board's design
rules, word for word, so both boards are judged alike). `schematic.py` now lists KiCad's own footprint libraries in
`kicad/fp-lib-table`; without that KiCad's check compared 199 parts with nothing.

Checks: `layoutcheck.py` (power copper, fuse, sockets, isolation gap, driver capacitors, KiCad's rule check with
schematic parity, unrouted nets by name) and `layoutplanted.py` (plants a violation of the custom rule and a part
under the module, and confirms KiCad reports each). `check.py` runs both as its part 12, and **fails while anything
is unrouted**. The Makefile does not call `board/dual/check.py` yet; that line is for whoever keeps the Makefile.

## The board

- **191 by 121 mm, four layers.** Front and back 70 um ("2 oz"), inner two 35 um ("1 oz"). In1 is ground; In2 is
  3.3 V, with the battery's plane cut into it under the power stages and the band.
- **Why 2 oz outside:** the phase current runs on the outer layers (MOSFET tabs, shunts, wire pads); doubling
  them halves that heat. **COST / OPEN:** no board maker's rules for 2 oz copper were read. The board uses 0.2 mm
  tracks and gaps, and 0.15 mm tracks at the module's sockets. Makers often ask more for 2 oz. To settle first.
- **Floor plan.** Two "tiles", one per motor, 92 mm apart and alike part for part: motor pads at the top edge,
  current amplifiers, shunts, low-side then high-side MOSFETs, the bus band with the ceramic capacitors, six bulk
  cans, then the logic (filters, converters, trip, encoder port) down to the bottom edge. Between the tiles a 22 mm
  "seam": battery pads at the top edge, the fuse under the + pad, the surge diode, the bus running down to the
  band, the watchdog, and the module on its two sockets, with the JTAG header at the bottom edge. Left strip: the
  three regulators above, CAN below.
- **The module.** J2 is 13.97 mm from J1 on the side of J1's odd row, turned the same way (measured on the board to
  0.01 mm by layoutcheck.py; circuit.py's constraint, held against Sipeed's file by check.py part 11). Four 1.7 mm
  spacer holes 9.525 mm either side of each socket along its length. The outline is printed, with a dot and
  "J2 PIN 1" at the corner by J2's pin 1. Five keep-out areas (MODULE_KEEP0 to 4) forbid parts under it.
- **CAN isolation.** An L of bare board 3 mm wide on every layer cuts off the bottom left corner (x under 19,
  y over 83). The isolator stands across it. 3 mm is the channel board's figure; the part's own pads are 7.3 mm
  apart (SLLSER1H p47) and its package gives more than 8 mm (p9). What voltage 3 mm of board is good for was not
  read from any standard. **COST:** no mounting hole in that corner (a screw would join the frame to the cable
  side); the nearest holes are 60 mm away.
- **Mounting holes:** six M3 (3.2 mm, not plated, copper kept 3.6 mm from the centre), drawn on the outline layer.
- **Connectors on edges:** motor and battery pads top, CAN left, encoder ports and JTAG bottom.

## The power copper, by calculation (layoutcheck.py part 2 and 3)

Needed (sim/15_limits): 76 A held in one phase, about 47 A from the battery per channel, 95 A for both.
Method: the channel board's (`powerpaths.py`): cuts across the current every 0.1 mm, the copper KiCad actually
poured on each cut added up, at 100 C. Each rise assumes the back of the board is pressed on a frame through a
soft pad, as the channel board's thermal sums do. Limit 40 C over the frame (the channel board's; a design
decision). The IPC-2221 figure printed beside each is from memory, unverified, and decides nothing.

| link | current | copper at the narrowest cut | resistance | rise |
|---|---|---|---|---|
| + pad to fuse | 95 A | 9.6 mm on three layers, 1.68 mm2 | 0.012 mOhm | under 1 C |
| fuse to band, down the seam | 95 A | 3.26 mm2 | 0.135 mOhm, 1.2 W | 2 C |
| band to channel 1 | 47 A | 12.6 mm front + 28.5 mm In2, 1.88 mm2 | 0.37 mOhm (by hand 0.35) | 4 C |
| band to channel 2 | 47 A | 2.15 mm2 | 0.02 mOhm | under 1 C |
| ground back from channel 1 | 47 A | 1.16 mm2 (mostly In1) | 0.28 mOhm | 16 C |
| ground back from channel 2 | 47 A | 5.0 mm2 | 0.01 mOhm | under 1 C |
| phase: MOSFETs to shunt (back) | 76 A | 4.6 mm (A, C), **2.8 mm (B)** | 0.56 to 0.61 mOhm, 3.2 to 3.5 W | 12 C; **32 C on B** |
| phase: shunt to wire pad (back) | 76 A | 5.4 mm | 0.17 mOhm | 2 C |

(Figures from the run before the last; layoutcheck.py prints the current ones.) Vias: 16 on each phase island,
18 on each motor island, 20 on each low-side source: 3.8 to 4.8 A each at 76 A.

Loop, battery pads to the bridge and back, with the fuse cold: about 1.1 mOhm for channel 1, 0.5 for channel 2.

**Weak spots, said plainly:**
- **Phase B's island on the back narrows to 2.8 mm** beside the shunt (A and C: 4.6). It passes only because the
  sum lets the frame take the heat. It is the channel board's shape; worth widening.
- **Ground back from channel 1** leans on the 1 oz inner plane across the seam (21 mm of it at the neck).
- **Round the - pad** all 95 A converge on one drilled pad: 25 A/mm2 at its edge by hand. Not measured.
- **OPEN: the fuse's copper.** Bel asks 6 oz copper at least 33 mm wide at 80 to 100 A (6.93 mm2). The board has
  1.68 mm2 at the fuse, 24 % of that. With less copper the fuse runs hotter and carries less than its curves say.
  Choices: wider copper pours either side of the fuse (the seam is 22 mm; the - pad stands beside it), a bus bar or
  wire soldered across, a heavier-copper board, or a fuse off the board. The owner's to decide.

## Signals

- **Sense pairs** by hand, both channels alike: from each shunt's Kelvin fingers to its amplifier, 0.5 mm apart.
- **Everything else by the negotiating router**, with: 0.6 mm between battery voltage and logic; the stops' nets
  (commands, enables, trip, run, watchdog) and battery-voltage nets "protected" (when room runs out an ordinary net
  is left off, not one of these); 0.4 mm tracks for gate drive and small supplies; 0.15 mm allowed round the sockets.
- **The two channels are alike in placement, power copper and sense pairs, NOT in their signal tracks.** Tried
  first: channel 1's own 78 nets routed alone and copied 92 mm right. It routed in 17 rounds, but shut in pins of
  nets that go on to the module (22 connections then had no path), and a copy cannot suit both: channel 1's
  module pins are to its right, channel 2's to its left.
- **Gate driver capacitors: OPEN.** Seven of each driver's eight are 8 to 28 mm of copper from their pins (asked:
  4 mm; TI gives no figure, SLVSDY6A p78). The same seven as on the channel board, whose placement this is.
- Not done: hand-laid socket fan-out, gate tracks paired with their returns by hand, ground stitching vias, a
  check of track lengths or of each small chip's decoupling distance.

## Router faults found, each with a case in tools/router/cases.py first

- `repair_plane_via_beside_pad`: a ground via whose copper overlapped a pad's edge, its centre outside the pad,
  was not counted as joined; the pad got a second via 0.15 mm from the first (18 "hole to hole" findings). Two
  causes, both fixed in `negotiate.py`: the joining test asked only for the via's centre, and "does this via stand
  in its plane" used the map of where a NEW via may stand. All 185 cases: 184 pass, 0 fail, 1 open (as before).
- Not a router fault, a layout one: the watchdog's parts stood on the bus band, battery copper all round on three
  layers; five nets had no path. Moved into the seam below the band.
- Seen and not yet chased: a ground via 0.35 mm (hole to hole) from a gate driver's centre-pad hole. See Results.

## What the layout wants from the circuit (none made: circuit.py is not this work's to change)

RESULTS_PLACEHOLDER
