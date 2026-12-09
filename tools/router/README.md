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

## Files

| File | What it is |
|---|---|
| `negotiate.py` | The router. `route_board(board, nets, layers, ...)` routes and lays the tracks |
| `astar.c` | The grid search's inner loop in C, compiled with `gcc` on first use into `_build/` (not kept in git). Without `gcc` the same search runs in Python, about 30 times slower |
| `bench.py` | The test: strip a board's tracks, route it, run `kicad-cli pcb drc`, score it |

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
