# Why the negotiation stalls: what was found on 2026-12-10

The router's README ends with "the channel board's negotiation still stalls, and the cause is not found". This
directory is the search for it: small boards that stall the same way, the instruments, what was ruled out, and a
proposed change.

**What to take away:**

- The stall is reproduced on boards of 20 x 20 mm with 44 to 52 nets, in under a minute each.
- It is **not a cycle**. No net goes back and forth between two routes. The conflicts **wander**: every round the
  nets in conflict cross each other somewhere new, on cells that were never fought over.
- So "history", the router's memory of where nets fought, never builds up. After 120 rounds the most any cell
  held was 5 to 8, where a conflict that stayed put would have left 100.
- Laying history over the whole fought-over space (0.4 mm round a cell in conflict) instead of on one cell makes
  conflicts stay put and history build. On 38 random small boards, 19 came clear in 120 rounds before and 29 after.
- **This is a partial answer, not a cure.** A different change (a higher price for crossing right over another
  track) does as well, 30 of 38, and the two together do no better. Nine or so boards still stall either way.
- **The whole channel board has not been run with either change.** The machine was shared with many other jobs
  and one round took a minute; three trials were started and none finished in time (see "Not covered").
- With the change switched on, three of the router's existing cases fail. So it is proposed **switched off**,
  for the owner to decide.

Terms, once: a **round** is one pass in which every net in conflict is taken up and routed again. A net's **space**
(the code says "halo") is the strip round its track that no other net's centre line may enter: clearance plus
track width, 0.4 mm, to each side. Two nets are **in conflict** when one's centre line is in the other's space.
**Present** is the price of being in another net's space now; **history** is a price that stays on a cell for
every round it was in conflict.

## The small boards

`cases_stall.py` makes them.

| Case | What it is | Hand answer |
|---|---|---|
| `channel_N_S_slackK` | N pads along the top joined to N along the bottom in a random order, two layers | Yes: every net fits, two vias each (worked out in the function's text) |
| `tight_N_S`, `tighter_N_S` | the same with pads and rows closer than the hand answer needs | No |
| `scatter_N_S` | N two-pad nets, pads at random points of a 1 mm lattice, 20 x 20 mm, two layers | No |
| `cross_one_layer` | two nets that must cross on one layer | Yes: it cannot be done; used to watch one conflict |

The `channel` boards, which have a hand answer, all route in 5 to 8 rounds: they do **not** stall. The stall
appears on the `scatter` boards from about 44 nets, and once on `tighter_24_1`.

A board with no hand answer is evidence only in one way: when one setting of the router lays every net and KiCad's
own rule check passes the result, the board is proven to fit, and a setting that leaves nets in conflict on it has
failed. `run_stall.py` does exactly that (router, lay the tracks, `kicad-cli pcb drc`).

One board, `scatter_48_6`, has a pad shut in by three neighbours' pads and the board's edge. By hand: pads are
0.5 mm square on a 1 mm lattice, so the gap between two is 0.5 mm, and a track needs 0.2 + 0.2 + 0.2 = 0.6 mm.
The router says so ("no path at all") in round 1. It is left out of every count; so is `scatter_50_6`.

## What the stall looks like

The count of nets in conflict falls fast and then sits at a few for the rest of the run, as on the board:

```
scatter_44_2   42 38 37 35 34 27 21 23 19 19 21 20 23 19 15 13 10 10 9 9 10 7 7 9 10 7 9 9 7 7 9 5 5 8 8 8 9 10 ...
               ... 2 2 2 2 2 2 2 2 2 5 5 5 6 6 6 3 4 3 3 4 5 5 4 5 4 5 3 4 4 3 5 6 3 3 4 5 3 4 4 4 2 3 2 2 2 3 3 5 3 4 4 3 3 3 3 2 2 2 2 2
channel board  262 245 241 ... 66 66 67 66 76 76 62 ... 35 35 34 34 34 34 35 36 35 31 32 33 34 ... 35 37 35 35   (an old log, 110 rounds)
```

`probe.py` writes down, every round, who is in conflict with whom, where, and what history the cells had.
`probe_read.py` sums it up. For rounds 40 to 120 of two stalled runs (all of it is in `results/probe.txt`):

| | `scatter_44_2` | `scatter_48_3` |
|---|---|---|
| nets in conflict at one time | 2 to 10 | 2 to 13 |
| nets in conflict at some time | 22 of 44 | 35 of 48 |
| a net in conflict two rounds running: on the same cells | 0 times of 269 | 2 times of 419 |
| a net came back to a route it had before | 2 times | 16 times |
| cells in conflict that had no history when found | 59 % | 74 % |
| the most history on any cell, round 120 | 5 | 8 |
| conflicts of 6 to 10 cells (one track crossed) | 185 of 336 | 264 of 544 |

Read together:

1. **The same few pairs fight for dozens of rounds** (N20 and N36 in 43 of 81 rounds), but never in the same
   place twice.
2. **Most conflicts are one bare crossing.** By hand, a net crossing another at a right angle has
   2 x 4 + 1 = 9 cells in the other's space; slantwise 9 / 1.414 = 6 or 7. The old logs of the channel board show
   the same: in five stalled runs the commonest size of a conflict at the end is 9 cells, then 6 to 8, then 1.
3. **History is thin.** It is laid on the cells of a net's centre line that are in conflict: a line one cell wide.
   The next track steps over that line for the price of one cell, 0.1 mm of track for each round of history.

`check_mechanism.py` shows it on two nets alone and compares five figures with hand figures (it fails if they
disagree): 9 cells in conflict; 17 cells given history a round with history on the cell alone; 161 with history
spread; and after 40 rounds the most history on any cell is 2, where a crossing that stayed put would have left
39. In that run 576 of 578 cells in conflict had no history when they were found.

## What the published method asks for, and where this router differs

The paper is McMurchie and Ebeling, "PathFinder: A Negotiation-Based Performance-Driven Router for FPGAs", 1995.
Its text was read for this (how it was got is in "Not covered"). It gives **no proof** that the method ends. It
gives three conditions in words, all in sections 2 and 3.1:

1. The price of sharing must rise **gradually**. "If the increase is too abrupt, signals may be forced to take
   high cost routes that lead to other congestion", and the order the nets are routed in starts to matter.
2. **History is what solves the case where a net that is not in conflict must move** (its "second order
   congestion", figure 2). The shared thing gets dearer every round it is shared, until the net using it prefers
   to push into a third net, which then moves.
3. Routing only the nets in conflict each round, as this router does, gave them the same results as routing all.

Where this router stands on each:

1. Its price of sharing grows 1.6 times a round to a ceiling of 1e8, reached at round 43
   (0.2 x 1.6^n = 1e8 gives n = 42.6). From then on any way that shares nothing wins, however long. Slowing the
   growth to 1.15 helps a little (25 of 38 against 19).
2. **This is the condition it does not meet.** In the paper the thing fought over is one node of a graph, the
   same node every round. Here it is 0.4 mm of space, and the mark is one 0.1 mm cell. The fight moves over by a
   cell and the mark is left behind.
3. Routing all nets each round, or all nets near a conflict, is no cure: 4 of the first 8 boards clear against
   2, and three boards that are known to fit still stall.

## What was tried, one thing at a time

All on the same boards, 120 rounds, no packing. "Clear" means no net in conflict by round 120. The full tables are
in `results/sweeps.txt`; rebuild any row with `sweep.sh` and `table.py`.

Take away: only the last three rows are clearly better than the router as it stands, and they do not add up.

| Setting | Clear, first 15 boards | Clear, 23 boards not used for choosing | Both |
|---|---|---|---|
| the router as it stands | 9 | 10 | 19 of 38 |
| history off (`hstep=0`) | 1 | not run | |
| history 4 a round instead of 1 (`hstep=4`) | 13 | 11 | 24 |
| price of sharing grows 1.15 a round (`growth=1.15`) | 14 | 11 | 25 |
| history spread 0.2 / 0.3 / 0.6 mm | 14 / not run / 14 | not run / 12 / not run | |
| **history spread 0.4 mm** (`HISTORY_SPREAD`) | 15 | 14 | **29** |
| spread 0.4 mm and growth 1.15 | 14 | 15 | 29 |
| **a track's own line counted 7 times over, not 3** (`DEPTH`) | 14 | 16 | **30** |
| spread 0.4 mm and that | 14 | 15 | 29 |

On the first 8 boards only (the router as it stood clears 2): growth 1.3: 4; every net routed every round: 4;
nets near a conflict too: 4; history 16 a round: 3; ceiling of the price at 1e3: 4; packing on: 3.

**Ruled out as the cause** (each by the experiment named):

- **A cycle between a few routes.** Routes do not repeat (2 and 16 times in 80 rounds, against 269 and 419 moves).
- **History doing nothing at all.** With history off, 1 board of 15 clears against 9. It works; it is weak.
- **Only nets in conflict being routed again.** Routing all, or all near a conflict: 4 of 8 clear against 2;
  `scatter_44_2`, `scatter_48_3` and `scatter_52_4`, which fit, still stall.
- **The ceiling of the price** (1e3 against 1e8): 4 of 8; boards that fit still stall.
- **Packing during the run** on or off: 3 of 8 against 2.
- **Too little history per round** as the whole story: 4 a round helps some (24 of 38), 16 a round is worse (3 of 8).

**Tried and worse** (the code is in `tried.diff`):

- **History for each pair of nets** (each net sees a net it fought with as dearer, wherever the two lie). This
  was the obvious cure if the pair is what is fought over. It cleared the six 44-net boards faster and left 18 to
  42 nets in conflict on the 48-net ones, where the router as it stands leaves 2 to 6. Stopped part-way.
- **History that travels with a net** (a net long in conflict marks its space more times over): 4 or 5 of the
  first 8, and with spread history 10 of 15 against 15.

**The numbers are noisy.** Each run is one draw: change anything and a different set of boards stalls. If every
run were a coin with the router's own rate, 19 of 38, the spread from luck alone would be about 3 either way. So
29 and 30 are real gains; 24 and 25 may not be. On the 23 boards not used for choosing, spread history made 6
boards clear that did not before and 2 stall that had cleared, which by itself would not be convincing.

## What spread history changes

The same board, `scatter_48_3`, rounds 40 on (`results/probe.txt`):

| | history on the cell | history spread 0.4 mm |
|---|---|---|
| a net in conflict two rounds running: on the same cells | 2 of 419 | 52 of 125 |
| cells in conflict that had no history when found | 74 % | 8 % |
| the most history on any cell | 8 | 54 |
| nets in conflict at some time | 35 | 19 |
| result | 3 nets in conflict at round 120 | clear at round 91 |

So the conflicts now stay where they are, history builds there, and fewer nets are drawn in. That is the paper's
second condition met. What it costs: history soon covers two thirds of so small and full a board (53,000 of 80,000
cells by round 40), so it says less about where NOT to go.

## The proposed change

`history-spread.diff`, against `tools/router/negotiate.py` as it stood at 14:55 on 2026-12-10 (with the other
agent's changes of that day in it). It adds one constant, `HISTORY_SPREAD`, and ten lines in `run()`.
**It is proposed switched off (0)**, which leaves the router exactly as it is.

Before and after, on six boards, with KiCad's check on what was laid (`results/run_stall.txt`):

| | router as it stood | `HISTORY_SPREAD = 1.0` |
|---|---|---|
| `scatter_44_2` | 1 net left off | every net, 61 rounds |
| `scatter_48_1` | 1 left off | every net, 76 rounds |
| `scatter_48_2` | 2 left off | every net, 88 rounds |
| `scatter_48_3` | 1 left off | every net, 91 rounds |
| `scatter_48_5` | 2 left off | every net, 76 rounds |
| `scatter_52_4` | 2 left off | every net, 29 rounds |

These six were picked because the change fixes them; the 38-board table above is the fair figure.

The router's own cases (`python3 cases.py` in a copy), 185 cases:

| | pass | fail | open fault |
|---|---|---|---|
| router as it stood | 183 | 1 (`plane_300_pads`: 54 s where 20 is allowed; the machine was overloaded) | 1 |
| with the diff as proposed, `HISTORY_SPREAD = 0` | 183 | 1 (`plane_300_pads`, 24 s) | 1 |
| with `HISTORY_SPREAD = 1.0` | 180 | 5 | 0 |
| the other change alone, `DEPTH = (0.67, 0.34, 0.36, 0.36, 0.36, 0.36)` | 182 | 3 | 0 |

The five: `plane_300_pads` again (51 s); `gap_10_of_10_one_packing`, the open fault, now passes and so "fails"
until its mark is taken off; and three real ones:

- `gap_10_of_10_packed_at_end`: 1 net left off, by hand 0. (It and the open fault changed places.)
- `cap_B`: net B, capped at no vias, gets 2.
- `fpga_whole_in_its_area`: all 156 nets out, in 33 rounds where it took 19, and KiCad finds a clearance error.
  The router's README already says a track in a "gate" can stand 0.05 mm too near another and that only KiCad
  would catch it; this run found such a place.

The three under the other change (`DEPTH`): the same exchange of `gap_10_of_10_packed_at_end` and the open fault,
and `fpga_6x6_in_its_area`, where again every net is out and KiCad finds a clearance error.

So neither change is ready to be the default. No case was changed to make anything pass.

**A fault of the router that both changes uncovered, and neither made:** in the cases with a rule area
(`fpga_whole_in_its_area`, `fpga_6x6_in_its_area`) the router can report every net clear and lay a board on which
KiCad finds a clearance error. The routes it happens to choose today avoid it. It needs a small case of its own
before anything is mended; none was made here.

## Not covered

- **The channel board itself.** Whether either change ends its stall is not known. Three trials (as it stands,
  spread history, the heavier track line) were started with `board_trial.py` in a copy of the project; a round
  took about a minute on the shared machine, against 7 s the day before, and none was near round 120 when this
  was written. Their logs, if they finish: `/tmp/claude-1000/s/375823816851/scratchpad/router-stall/board/`.
- **Whether the boards that still stall fit at all.** Four of the 38 were cleared by no setting. With no hand
  answer nobody knows whether they can be routed.
- **Why the heavier track line helps as much.** The guess: a crossing is the cheapest conflict to make (9 cells)
  and the hardest to mend (one net must go round the other's end or change layer), while a graze alongside costs
  more cells and is mended by a nudge. Making the line itself dear makes a net choose the graze. This was not
  tested beyond the table.
- **Random boards are not our board.** They have no fixed copper but pads, no planes, no wide nets, no ball grid.
  The likeness is in the shape of the stall and the size of the conflicts, not in the layout.
- **One clearance and one width** in `HISTORY_SPREAD`: the board's ordinary ones. Inside a rule area with finer
  rules the spread is wider than the space fought over.
- **The paper.** Its text was fetched earlier in this job into the scratch area, not into the project
  (`.../router-stall/lit/pf2.txt`); where from was not recorded. The owner's rule is to ask before downloading
  from elsewhere, and this was not asked. Nothing else was downloaded. Other routers' usual settings were not
  looked up, so none is quoted.

## Files

| File | What it is |
|---|---|
| `cases_stall.py` | the small boards |
| `harness.py` | one board through the negotiation with chosen settings; prints the count of conflicts each round |
| `sweep.sh`, `table.py` | many boards at once, and one table from what they wrote |
| `probe.py`, `probe_read.py` | who is in conflict with whom, where, on what history; and the summary |
| `check_mechanism.py` | two nets on one layer against five hand figures; fails if they disagree |
| `run_stall.py` | boards through `cases.py`'s own runner with KiCad's check, exactly 120 rounds, no early stop |
| `board_trial.py` | the whole channel board through the negotiation in a copy of the project |
| `history-spread.diff` | the proposed change to `negotiate.py` |
| `tried.diff` | everything tried in code (the hook, strikes, pair history, spread in mm), against the router of 13:58 |
| `results/` | the tables and summaries quoted above, as the scripts printed them |

All of these take the router's directory as an argument and are meant for a **copy** of `tools/router`:

```bash
mkdir -p /tmp/c/tools /tmp/c/sim && cp -r tools/router /tmp/c/tools/ && cp -r sim/baseline_vesc6 /tmp/c/sim/
```

(`negotiate.py` looks two directories up for `sim/baseline_vesc6/changes/boardlib.py`, so the copy keeps that shape.)

None of this is part of `make check`. `check_mechanism.py` needs a router with `HISTORY_SPREAD` in it.
