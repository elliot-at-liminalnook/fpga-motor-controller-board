# A router that negotiates

The aim: our board scripts should route a board themselves, without the
hand-laid fixes `board/channel/layout.py` gathered on 2026-11-27. Why our
first router could not is in
[docs/research/routing-and-placement.md](../../docs/research/routing-and-placement.md).

**What to take away:**
- On 119 open-source boards it had never seen, this router finishes 116
  completely, and KiCad's own rule check finds nothing new wrong with
  them. Each takes seconds.
- **Since 2026-11-27 it lays every signal track on our channel board**
  (`board/channel/layout.py`, `route_negotiated`; decision 27 in
  `board/decisions.md`), with none of the hand fixes the old router
  needed. All 63 of the board's check lines passed that day; the board
  has grown since, and `board/STATUS.md` says where it stands now.

## The idea

`boardlib.Router`, our first router, lays one net at a time and never
moves a track once it is laid. So a net routed early can block one routed
later, and on a crowded board whether a net gets through depends on the
order.

`negotiate.py` uses the method of PathFinder (McMurchie and Ebeling, 1995;
summarised in arXiv:2407.00009, section 2.3):

1. **Every net is routed, and nets may cross each other's space, at a
   price.** A track's centre line is surrounded by a "halo", the space no
   other net's centre line may enter. Halos are counted cell by cell.
2. **Each round, the nets in conflict are torn up and routed again.** The
   price of a cell rises with how many other nets claim it now ("present")
   and with how often it was fought over before ("history").
3. **It stops when no two nets share space.**

A net that still finds no path, or is still in conflict after eight
rounds, is tried at the board's minimum track width. Designers "neck
down" between fine-pitch pins the same way. A board that still fails on
the 0.1 mm grid is tried again on a 0.05 mm grid.

**When a run ends with nets still in conflict** (added 2026-12-06). A
conflict takes two nets: with one of them gone, the other is clear. So
the router does not leave every such net off the board, as it did before.

1. It takes off the net with the most cells in conflict, looks again, and
   repeats until no net is in conflict.
2. Each net taken off gets one more try, shortest first, with every other
   net's copper priced out of reach. It stays only if every connection
   was found and no net is then in conflict.

**Two vias of one net too close together** (added 2026-12-06) count as a
conflict too, so the net is routed again. Late in a crowded run a net
changed layer every few cells to dodge the others; one net ended with 27
pairs of holes closer than the board allows, some overlapping. The
distance asked for is the drill size plus the board's hole-to-hole gap,
centre to centre.

**Three limits on a run that does not settle** (added 2026-12-06, after
a three-hour pass on our board was killed for using 4 GB of memory):

- **The price of sharing stops rising at 1e8.** It grows 1.6 times a
  round. Past about 1e16 a computer's sums can no longer tell a long
  detour from a short one beside one shared cell, and every search
  floods the whole board to choose. At 1e8 one shared cell still costs
  more than any path across the board.
- **A connection that fixed copper walls off is searched for once.**
  Other nets are only a price, never a wall, so "no path at all" is the
  same answer every round. The log names each one. This assumes that the
  rule against a track doubling back never decides whether a path
  exists.
- **`patience`**: a run may be told to stop when so many rounds have
  brought no fewer nets in conflict.

What is left off is unconnected, never shorted to another net. "Worst
first" is a rule of thumb. It does not prove the fewest possible nets
were left off. `test_negotiate.py` checks it on two nets that must cross
on one layer: by hand, one can be made and one cannot.

## What it keeps away from

Each obstacle carries its own rule:

| Obstacle | How far away |
|---|---|
| Another net's pad or track | The larger of the two clearances (net class, or the pad's own setting) |
| A pad's solder-mask opening | Outside it. KiCad calls a track inside another net's opening a "mask bridge" |
| A drilled hole | The board's hole clearance |
| Copper text and drawings | The default clearance |
| The board's outline, holes in it included | The board's edge clearance |

**Shapes:**
- Round pads are circles and oval pads are lines with round ends.
- Every other pad is its bounding rectangle, which is never smaller than
  the pad.

**Pad centres off the grid.** A pad's centre is rarely on a grid point. A
track may leave it by a short straight "stub", checked against the real
shapes rather than the grid. Without that, a 0.5 mm-pitch chip could not
be reached at all.

## What a route costs: every weight, in millimetres of track

The router finds each net the cheapest way, and "cheap" is a sum of prices. To make the prices comparable they are
given here as the length of plain track on the front that costs the same, on the 0.1 mm grid the board uses.
(Inside the program most are still held in grid steps: 10 steps to the millimetre.)

Take away: a via costs as much as 2 mm of track; anything that doubles a price makes a millimetre there cost two.

| what | price | where it is set |
|---|---|---|
| 1 mm of track on the front | 1 mm | the unit |
| 1 mm of track on the back | 1.3 mm | `layer_cost`, `board/channel/layout.py` |
| a via | 2 mm (4 mm for a noisy, quiet or paired net; 1 mm for a slow one) | `via_cost`; `board/channel/netkinds.py` |
| a 45 degree bend | 0.03 mm | `TURN` |
| a 90 degree bend | 0.2 mm (sharper bends are not allowed) | `TURN` |
| 1 mm with no plane on the next layer in | 10 mm | `no_plane_penalty`, `layout.py` |
| 1 mm of a quiet net within 1 mm of noisy copper, or under an inductor (and the other way round) | 2 mm | `NOISE_PRICE`, `NOISE_REACH` |
| 1 mm of a paired net away from its mate | 1.5 mm | `PAIR_PRICE` |
| 1 mm inside another net's space, first round | 1.2 mm at its rim, 1.6 mm at its track | `PRESENT_START`, `DEPTH` |
| the same, each later round | 1.6 times the round before, to a ceiling | `present_growth`, `PRESENT_MAX` |
| a cell that was fought over, per round it was | 1 mm more for every mm, for good | `history_step` |
| 1 mm of a wide net laid narrow | 3 mm | `NECK` |
| a net over its cap of vias | its own via price x 1.5, each round, 6 times at most | `VIA_CAP_STEP` |
| a net that matters more (`net_yield` under 1) | pays that share of the two "space" prices above, so others move | `netkinds.py` |

None of these figures has a source: each is "no reference, design decision", chosen so that the small cases
(below) come out as a person would route them. What they do not show: that they are the best values for our board.

## One negotiation, not three passes

Take away: no net's track is a wall to another net any more; only copper laid before the router starts is.

Until 2026-12-09 the channel board was routed in three passes (battery voltage, the hardware stops' nets, the rest),
each pass's tracks fixed copper to the next. Tracks of the first two ran across the ends of the FPGA's fan-out and
shut 29 nets of the third in. Three things made one negotiation possible:

- **A gap for each pair of kinds.** `pair_rule` gives a wider gap between battery-voltage nets and logic. Each kind
  of net reads its own count of whose space is where, in which the other kind's space is drawn wider.
- **A gap for each pair of widths.** A net's space reaches half the *reader's* track width beyond the clearance.
  Before, every reader was taken to be as wide as the widest track on the board.
- **Protected nets.** `protect` names the nets that must not be the ones left off. When a run ends with nets still
  in conflict, a protected net is taken off only when no unprotected net is in conflict any more (`settle`).

Other changes of the same day, each found by a small case (the case is named):

- A net in conflict looks further for a free way each round, up to 32 mm beyond its pads (`two_gaps`).
- A pad midway between two grid rows always goes to the same one (`bus_tight`).
- Another net's space costs more the nearer its track (`gap_8_of_2`).
- A net taken off at the end is put back by moving its neighbours, not only by looking for a hole (`gap_6_of_4`).
- When a terminal has no path, the log says what shuts it in: how much free board it has, whether a via fits, and
  whose copper is along the rim (`sealed`, `fenced_tight_says_why`).
- A net waiting for its first route holds the space at its pads (`Negotiator.reserve`).
- The most hemmed-in nets go first in the first round (`Negotiator.freedom`).

## Order first, then compact

Take away: when a net cannot be put back, its neighbourhood is laid again in the order the pads stand in, each
net pushed to one side. This is what a person does in a tight channel, and it closed the last four open faults.

The negotiation has two blind spots, both found by small cases:

- **A net that is legally clear has no reason to move.** Three tracks fit an opening only at exact places; the
  fight leaves two of them a grid step off those places, and the third has no room (`gap_4_of_3`).
- **Two nets the wrong way round cannot swap.** On one layer no single net's move puts it right (`river`).

`Negotiator._pack` handles both at the end of a run. For a net left off it takes up every net within 3 mm of
where that net is squeezed, sorts them by where their pads stand, and lays them one at a time with a price that
rises away from one side (0.05 per grid step). The first net goes to that side as far as it can, the next
against it. The four sides are tried in turn. If no side gets every net in, everything is put back as it was.

One more change was needed with it: while settling, the history price is ignored. History marks where nets
fought, which is the narrow places, and it kept tracks out of the row beside an opening's wall. With packing but
history left on, and with history off but no packing, the same nine cases fail; with both they pass.

It also runs during the negotiation (`_pack_round`, the owner's request): once the number of nets in conflict
has not fallen for 3 rounds, and then every 6 rounds at most, the nets in conflict are taken up and each is
offered its place back by packing. One that cannot be placed goes back as it was and the negotiation carries on.
The exact-fit cases then finish in 6 to 9 rounds where they took 18 to 27.

**A packing during the run keeps its word** (2026-12-09). It reports the nets it "put in clear". Until now it put
each one in while the other nets it had taken up were still off the board, so nothing kept the newcomer, or the
neighbours moved for it, out of the room those nets went back to. Now each net put in is looked at with every
net still off laid back where it was. It stays only if it is clear, every net put in before it is clear, and no
net that was clear before the packing is in conflict. Otherwise it is taken out again with all it moved.

- The small cases: `packing_keeps_its_word_10_of_7` and `packing_keeps_its_word_5_of_4`. Before the change, 6 and
  2 nets reported as put in clear were in conflict when the packing returned, and 1 clear net was put in conflict.
- The channel board, one trial, the packing at round 35 (59 nets in conflict). Before: 13 nets reported as put in
  clear, 10 of them in conflict again as it returned, 6 clear nets put in conflict, 185 s; the next five rounds
  had 86, 86, 74, 69 and 68 nets in conflict. After: 27 nets tried and none kept, 28 s; the next five rounds had
  64, 64, 61, 59 and 61.
- In two older logs of the board every packing during a run was followed by 12 to 19 more nets in conflict
  in the next round, six times out of six.

What this does not show: that packing during the run now helps on the board. In that trial it kept nothing.
It no longer sets the run back, and it costs less time. What it costs: a net is refused for crossing the old
place of a net that is itself put in a moment later.

What it does not cover: nets whose pads disagree about the order (they must cross, and need a via or a way
round); and neighbourhoods of more than 40 nets.

## Tidying at the end

Take away: when the routing is done, every net is laid once more by its cheapest way with the others in place,
and the shorter way is kept. Only nets in conflict are ever routed again during the negotiation, so a net pushed
aside early kept its detour for good, and packed nets leaned to one side.

`Negotiator.tidy` does up to three sweeps, worst detour first. A net still 1.3 times its direct length is packed
afresh with its neighbours, and that is kept if the group's track comes out shorter. Lengths are compared as
real lengths (a slanting step is 1.414), not as counts of cells: with counts, a straight way and a dog-leg of
the same number of cells looked equal and nothing was ever straightened. In `gap_7_of_7` one net was 28 mm
long where 14 does; the seven now total 99 mm against 120.

Bends are counted too, at the search's own price.

## Gates: a gap between two rows of the grid

Take away: where a gap takes one track only at a place that is not on the grid, the router now works that place
out exactly and lays the track there, off the grid.

The grid is 0.1 mm. Between two pads of a 1.27 mm connector one track fits, in a place 0.07 mm wide; inside the
FPGA's ball grid the place is 0.09 mm wide. When no row of the grid falls in it the router saw no way at all
(`header_2x5`). `Negotiator._gates` looks, once for each track width, for short straight runs of cells that are
nearly legal and shut in on both sides, tries the track exactly against the copper's own shapes at 11 offsets up
to 0.05 mm either way, and keeps the middle one that clears. Those cells are then open to the search, and the
track is laid at the offset. A path that enters a gate slantwise is checked piece by piece, and barred from the
gate if a piece fails.

Checked by: the connector at four offsets from the grid and turned a quarter; the FPGA's whole 16 x 16 grid at its
real pitch and rules with signals on the outer three rings, 156 nets, all out in 17 rounds and 3 seconds, with
KiCad's check clean (`fpga_whole_outer_3_rings`). That last case is the evidence that the hand-written fan-out
script in `board/channel/layout.py` could go. It does not cover the supply balls' vias to their planes.

What it changed besides: two cases had hand answers that leaned on the grid's slack without saying so (a wall
0.35 mm behind a pad, which is exactly one track's worth). The router found the way, KiCad passed it, and the
cases were corrected. Not covered: a gap that runs slantwise; a gate's track can stand up to 0.05 mm nearer
another net's track than the grid shows, more than the 0.03 mm of slack, and only KiCad's check would catch that.

## Narrow only where it must be

A net wider than the narrowest width may pass a place where only the narrowest fits past fixed copper. It is laid
narrow there and wide everywhere else, and each narrow millimetre costs three (`NECK`), so the narrow part is no
longer than the tight place (`neck_down_in_channel`; the score sheet's `thin` column). Not covered: a place made
tight by another routed net; there the whole net is still made narrow.

## Bends priced exactly, when tidying

The quick search remembers one direction of arrival per cell, so it can miss a way with one bend fewer. For the
tidying at the end the search keeps a state for each cell and direction (9 times the memory), and bends are priced
exactly. The step of one grid point left at a wall's tip is gone (`corner_no_right_angle`).

## Planes: a via down is an arrival

Take away: a supply net whose copper is a plane inside the board is routed like any other net now. A pad is joined
as soon as its track reaches a via that stands over the plane.

A plane is a whole inner layer of copper on one net (ground, 3.3 V). The router lays tracks on the outer layers
only, so until 2026-12-09 it left plane nets alone, and the board's script gave each pad its via with an older
router, one pad at a time, before the signals were routed (`to_planes`, `route_off_plane`, `controller_links`).
`Negotiator.set_plane(net, where)` says where a net's plane is. In the search a via over the plane ends the path.
Whether two pads share a via or get one each is settled by price. A plane via keeps out of the net's own soldered
pads (`VIA_OFF_PAD`): an open via in a pad draws the solder down the hole. A drilled pin standing in the plane is
joined already.

Checked by eight cases (`plane_*`): one pad, two far pads, a pad 7 mm from its plane's edge, a drilled pin, a
capacitor across two planes, a signal through another net's plane, a pad hemmed in, a row of pads with a signal
passing. Not covered: the router takes the plane to be in one piece (KiCad's check finds it if not); it does not
count how many vias a pad should have for its current (the bulk capacitors' and MOSFETs' via fields stay written
by hand, on purpose).

## Rules by area

Take away: one drawn region can have a finer clearance, track width and via, and the router keeps to the ordinary
rules everywhere else. That is what the FPGA's ball grid needs.

`Negotiator.set_area(rects, clearance, width, via, drill)`. A net's map of fixed copper is made twice and the
area's part cut in; a track is laid at the area's width inside it; a via at the area's size. Between two routed
nets the finer gap holds only where both are inside, as KiCad's own rule for the area says.

Checked by ten cases (`area_*`), each with KiCad given the same rule area and rule: a gap only the finer rules
open (straight through), the same with no area (no way), two tracks abreast in the area and one without it, an
area over half the gap (one fits), a wide net narrow only inside, a small via inside and an ordinary one outside.
And by `fpga_whole_in_its_area`: the FPGA's 16 x 16 grid, 156 signals, ordinary rules outside and the finer ones
only round the grid, all out in 19 rounds and 5 seconds. Found on the way: the board helper read every rule area
as a keep-out, even one that only names a region for a rule.

Not done: more than one area; every track in the area is laid at the area's width, also where the net's own
width would fit (`area_crossed_no_closer` says so).

## Direct connections

Take away: a pair of pads can be declared direct (a supply pin and its own capacitor). It is joined first, on one
layer, within 0.6 mm of the two pads, and other nets go round it.

`Negotiator.set_direct(net, pad, pad)`. The pair cannot detour, so in the negotiation the other net is the one
that learns to go elsewhere, and the pair's net is protected. Once joined the two pads are one terminal: on a
plane's net they share one via. Where fixed copper makes the direct way impossible the pair is joined like any
other and listed in `not_direct`.

Checked by seven cases (`direct_*`): the same small board left to prices (the pin's track goes round the
signal), declared (the signal goes round), with the signal's other way shut (the signal is left off, the pair is
laid), on two layers (the signal goes under), blocked (reported), and on a plane's net (one via for the pair).
Not covered: which end of the pair the via stands at (a designer wants pin, capacitor, via in that order).

## Repair

Take away: what KiCad still lists as unconnected is routed by this router, with all its rules, from the copper
each net already has.

`negotiate.repair(board, path, make)`: save, ask KiCad (`unconnected`), make a fresh router on the board as it
stands, route only the listed nets with their joined pieces as terminals (`Negotiator.islands`, moved here from
the board's script), lay, and look again. Until now the board's script did this with an older router that knew
one clearance and needed battery-voltage copper disguised as wider than it is.

Checked by ten cases (`repair_*`): 4 mm missing from a track (4 mm added, nothing laid again), a track short of
its pad, nothing to do, two breaks, a break crossed by another net (under it, two vias), only the broken net
touched, plane pads without vias, a pad whose via is there already, pins joined through a plane, a break through
an area's gap. Found on the way: KiCad lists a pair of pads, never one pad against a plane, so a net with a single
pad and no via is invisible to repair.

## What the cases say the router cannot do yet

- **`gap_10_of_10_one_packing`** (open fault): after one packing during a run and none after, the packing at the
  end does not find a fit that it finds when packing ran every time or not at all. Order-first packing depends on
  the state it starts from more than it should.
- Not a case, because I have no hand answer: a 6 x 6 ball grid on ONE layer with the outside pads in an order
  nobody chose leaves 2 off. With the hand answer's own order it routes in one round.
- On the whole board, packing during the run cost more than it gained (see `PACK_SHARE`). It is capped at a fifth
  of a run's time. Why it set the run back is found and has two small cases (see "A packing during the run keeps
  its word" above). It still gains nothing there.
- **The channel board's negotiation still stalls, and the cause is not found** (2026-12-09). Runs without any
  packing stall too: three of that day's trials ended 120 rounds with 27, 33 and 42 nets in conflict. What was
  looked at in one trial, and ruled out:
  - A pad's stub (the short track from a pad's middle to the grid) lying in another net's space, which no
    re-routing could mend: no net in conflict had a cell in conflict off its searched path, in rounds 25 to 36.
  - A net in conflict with nothing (space marked and never unmarked): every net in conflict had a partner
    that was also in conflict.
  - The search's window: at the end, 81 of 86 nets in conflict, each routed again alone at the highest price of
    sharing with all the others standing, still had cells in conflict, and for 79 of the 86 the whole board as
    window gave the same count. So nearly every such net is walled in by the others where they stand. That trial
    was stopped at round 36 by its time limit, just after a packing of the old kind, and before the stall
    proper, so this says little about round 100.
  - Not looked at: whether the conflicts move from place to place among the same few nets (the lists of nets
    left in conflict differ from one run to the next, which suggests it), and whether the board has room at all
    where they are.

Tried and left off, so that the trial can be repeated: a price for open board (`HUG`), which made 7 cases fail
instead of 3; and history that grows faster each round (`HISTORY_GROWTH`), which on the whole board left 74 nets in
conflict at round 30 against 53.

## Kinds of net, noise, pairs

Take away: the router can be told which nets are noisy, quiet, slow or paired; it then prices routes accordingly.
It is told by `board/channel/netkinds.py`, which is a proposal sorted by net name alone, for the owner to correct.

- **Noisy and quiet.** Each kind's copper marks a band 1 mm wide round itself, and a net of the other kind pays
  double inside it. Fixed copper of noisy nets and the bodies of inductors are marked before routing starts.
- **Pairs.** Each net of a pair pays half as much again wherever it is not beside its mate, on the mate's layer.
  Not done: the two lengths are not made equal; the score sheet reports the difference.
- **Which net gives way.** A net with `net_yield` under 1 pays that share of the price of shared space, so its
  neighbours move instead. A net with a cap on vias has its own via price raised while it is over the cap.

These are prices, not rules: where there is no other way, a quiet net still runs beside noisy copper, and the
score sheet says how far.

## The score sheet

`Negotiator.score` gives, for every routed net: its length, the least it could be, the ratio of the two (detour),
its vias, how much of it has no plane under it, how much of a quiet net runs beside noisy copper, and for a pair
how much runs apart from its mate and how the two lengths differ. `layout.py` writes it to
`board/channel/out/score.csv` and prints a summary. It compares two routings and finds the nets worth looking at.
It does not show that the board works.

## The cases: what the router is known to pass

`python3 tools/router/cases.py` runs small boards of a few square centimetres, each with an answer worked out by
hand: whether it routes, how many nets must be left off, the fewest vias, the shortest length. Each is checked by
the router's own count and by KiCad's rule check on the board it laid. The list, one line a case, is in
[CASES.md](CASES.md), rewritten on every full run.

The owner's rule (2026-12-09): any failure seen anywhere becomes a small case there before it is fixed.

A case the router is known to get wrong stays in the list as an "open fault". It is printed every run and does not
fail the check; if it starts to pass, the check fails until the mark is taken off.

## The graphics card

`gpu.py` makes each net's maps of fixed copper on a graphics card through OpenCL (`python-pyopencl`, Mesa's
`rusticl`), about 25 times faster than numpy. The card works in 7-digit numbers; any distance within 0.0005 mm of
a threshold is handed back to numpy, so the maps are the same, point for point (`test_negotiate.py` checks this).
With no card, or `ROUTER_GPU=0`, numpy makes them. The search itself runs on the processor, in C (`astar.c`).

## Files

| File | What it is |
|---|---|
| `negotiate.py` | The router. `route_board(board, nets, layers, ...)` routes and lays the tracks |
| `astar.c` | The grid search's inner loop in C, compiled with `gcc` on first use into `_build/` (not kept in git). Without `gcc` the same search runs in Python, about 30 times slower |
| `bench.py` | The test: strip a board's tracks, route it, run `kicad-cli pcb drc`, score it |
| `gpu.py` | Maps of fixed copper made on a graphics card (OpenCL); numpy does it when there is none |
| `test_negotiate.py` | Checks of the router's own parts, each with a hand expectation. Part of `make check` |
| `cases.py` | Small boards with answers worked out by hand: the quick loop for working on the router. Part of `make check` |
| `CASES.md` | The list of those cases and whether each passes, written by `cases.py` |

## The test boards

The boards are PCBench's (`github.com/PCBench/PCBench`, MIT licence; each
board keeps its own licence, recorded in its `metadata.json`). They were
downloaded on 2026-11-27 to `~/Datasets/PCBench`, outside this project,
because they are about 1.2 GB.

The selection is PCBWorld's (arXiv:2607.05915):
`configs/datasets/d3.json`, saved as `~/Datasets/pcbworld_d3.json`. It
sorts 679 of the boards into easy, medium and hard, each with a training
and a test part.

To get them again:

```bash
git clone --depth 1 https://github.com/PCBench/PCBench.git ~/Datasets/PCBench
```

```bash
curl -sS -o ~/Datasets/pcbworld_d3.json https://raw.githubusercontent.com/LGAI-Research/PCBWorld/main/configs/datasets/d3.json
```

**Running it:**
- `python3 bench.py --set easy` routes the 99 easy test boards, in about
  a minute.
- Add `--first 10` for a quick look, or `--only NAME` for one board.
- Add `--keep` to keep each board's routed file and rule-check report for
  inspection.

**What counts as COMPLETE.** Every track, via and copper pour is removed
first; keep-out areas stay. Then, after routing, KiCad's rule check must
find:
- no unconnected pads, and
- no copper error that the stripped board did not already have.

Copper errors here means clearance, shorts, crossing tracks, hole and edge
clearances, track and ring sizes, and mask bridges.

## Results, 2026-11-27 (test boards)

| Set | Boards | Complete and clean | Time, 3 at once |
|---|---|---|---|
| Easy | 99 | 97 | 62 s |
| Medium | 10 | 10 | 17 s |
| Hard | 10 | 9 | 95 s |

The three that fail:
- **`kitspace_f-91w`:** its file has no tracks at all; it was never
  routed by its author.
- **`memsarray_mems_modules`:** three connections find no path.
- **`AVR-ISP_pogo-plug_1.27mm`:** pads on the back have solder-mask
  openings on the front, which leave too little room.

**For scale only.** PCBWorld reports, on the same 99 easy test boards,
0.80 for Freerouting and 0.86 for its best learned router. Its scoring
("CP @5") is not ours and was not reproduced, so the numbers cannot be
set side by side.

## What this does not cover

- **Boards like ours in the benchmark.** The channel board has planes,
  copper areas, wide gate tracks and net-tie shunts; the benchmark's
  boards mostly do not. On the channel board, `check.py` is the judge,
  not `bench.py`.
- **Copper pours.** They are removed and their nets routed as tracks.
  The original boards fed some nets through pours instead.
- **Quality beyond complete and clean.** Length, via count, current
  capacity and signal quality are not judged.
- **One track width per net.** A net class's wider width is not used;
  only the board's default, or its minimum when a net needs it.
- **Square and rotated pads** are taken as their bounding rectangles.
  That blocks a little more than the real pad.
- **The board files are other people's** and are used as test data only.
  None is copied into this project.
