# Placing parts and routing tracks by algorithm: what is published

Read on 2026-11-27, to answer one question: how can the board scripts
place parts and route tracks themselves, without the hand-laid fixes
that `board/channel/layout.py` has gathered?

**What to take away:**

- **Our router has no way to change its mind.** It routes one net at a
  time, shortest first, with A* (a shortest-path search on a grid). Once
  a track is down it stays, so a net routed early can block one routed
  later. The 2026-11-27 change showed this: each fix moved the failure
  somewhere else, and changing the search's settings made no difference.
- **The standard cure is "negotiated congestion" routing**, from FPGA
  routing (PathFinder, 1995). It is cheap to add to a grid A* router like
  ours. It is the first thing worth trying.
- **Freerouting**, an open-source PCB autorouter, is the baseline that
  recent papers compare against. It could be tried on our board as it
  stands, to see what a mature router makes of it.
- **Machine-learning routers are not ready to replace that.** In the
  papers read, the best learned router only matched Freerouting.
- **For placement, the useful idea is "place the main chip, then put
  each small part near the pin it serves".** Our `put_beside` already
  does this by hand-written rule.

## How this was read

The arXiv searches and pages were read with a headless Firefox, driven
by geckodriver over Firefox's Marionette protocol, using a fresh
profile. The script lives in a scratch folder, outside the project.
**Only abstracts were read** for every paper below, except
arXiv:2407.00009, whose background section was read in its HTML
version. No PDF was downloaded. Every claim about a paper is what its
abstract says, not something we have checked.

## 1. Why our router gets stuck

`Router.route` in `sim/baseline_vesc6/changes/boardlib.py` is a grid A*
search. `route_signals` in `layout.py` calls it once per connection,
nets sorted by span (shortest first). `repair` asks KiCad what is
still unconnected and calls the same search again. Nothing ever
removes a track that has been laid.

So on a crowded board, whether a net gets through depends on the order
the nets were routed in. On 2026-11-27 the shunts moved, and the
unrouted connection moved from net to net as other things changed:

- MOT_C, then TEMP_FET, then SENS_A, and others.
- Changing `--greed` (how hard the search heads for its goal) from 0.7
  to 1.5 changed nothing.
- What finally worked were moves by hand: three hand-laid lanes, two
  parts moved, and two converter inputs swapped.

That is the "manual placing" this research aims to get rid of.

## 2. Negotiated congestion (PathFinder)

From the background section of arXiv:2407.00009 (*An Open-Source Fast
Parallel Routing Approach for Commercial FPGAs*, 2024), which cites
McMurchie and Ebeling, 1995:

- Every net is routed, and at first **nets may share a grid cell.**
  Sharing is not forbidden, only costly.
- Each cell's cost is **(base + history) × present**. *Base* is its
  ordinary length cost. *Present* rises with how many nets use the cell
  now. *History* grows each round that the cell was overused.
- Every net is torn up and routed again, round after round, with the
  costs rising. Nets that have other good paths move off contested
  cells. The net that truly needs a cell ends up keeping it.
- It stops when no cell is used by two nets.

**Why it fits us.** Our router is already A* on a grid, with cost maps
per layer. What it lacks is a cost for a cell other nets use, and a
loop that rips nets up and routes them again. Clearance makes it a
little harder than on an FPGA: a PCB track blocks a band around itself,
not one cell. A starting point is to charge the shared cost over that
band.

**Also in that paper:** a "connection-based" variant splits a net with
many pins into two-pin connections and routes each separately, while
encouraging them to share copper. Our `route_signals` already joins
pins one at a time, so this matches what we have.

**A PCB example of the same idea:** arXiv:2610.35601 (*Whole-Route
Planning of a Memory Bus Between Two BGAs*, Haas, 2026). It plans a
whole bus with an exact constraint model, then feeds the design-rule
findings back "as negotiated congestion prices" until the copper is
clean. That is the same loop at a higher level.

## 3. Freerouting, the open-source baseline

From its README (`github.com/freerouting/freerouting`, read
2026-11-27):

- It is "an advanced autorouter for all PCB programs that support the
  standard Specctra or Electra DSN interface". It reads a `.dsn` file
  and writes the tracks back as a `.ses` file.
- It has a GUI, a command line and an API, and lists KiCad among its
  integrations.
- It is a Java program.
- The README carries a security notice: an OpenJDK flaw affects
  Freerouting's network API, not plain offline use, and it recommends a
  patched Java.
- Its maintainer says the project now gets about four hours a week.

Not verified: its licence (the README shows a badge whose text did not
come through), and whether KiCad 9's Python module can still export and
import DSN and SES files. Trying it means **downloading Freerouting and
a Java runtime from outside Ubuntu's archive, which needs the owner's
permission** (CLAUDE.md).

## 4. Learned routers and benchmarks

| Paper | What its abstract says | Use to us |
|---|---|---|
| arXiv:2611.16913, *CADET* (2026) | 100,000 synthetic boards with recorded router actions; a policy trained on them routed 67.2 % of real test boards fully clean, "comparable to that of the open-source autorouter FreeRouting". Code and data are open source | It does not beat Freerouting. Its synthetic boards could test our router |
| arXiv:2607.05915, *PCBWorld* (2026) | An open-source routing environment on KiCad, with 679 real open-source boards in `.kicad_pcb` form and eight engine-checked scores | **A ready-made test set for our router.** It would show whether a change helps or only moves the failure |
| arXiv:2611.08175, *PCBRouteAgent* (2026) | A planner picks the routing order, corridors and layer changes; KiCad's own router lays the copper; failures go back to the planner. Clean on most synthetic sets, 40 % on the hardest | The split is worth copying: decide corridors and order first, then lay copper |
| arXiv:2110.03939, *Ranking Cost* (2021) | A* with extra "cost maps" and a learned routing order, tuned by evolution strategies | Supports the idea that the order and the cost map are what matter, which negotiated congestion also tunes |
| arXiv:2407.19195 (2024) | Length matching: give each track its own region, then add meanders to reach the length | Only if matched lengths are ever needed. This board has none |

## 5. Placement

| Paper | What its abstract says | Use to us |
|---|---|---|
| arXiv:2602.23540, *Component Centric Placement* (2026) | Fix the main part, then place small parts near the pins they serve, on a grid of the free space round it. Simulated annealing is tried alongside two learned methods, on nine real boards | This is what `put_beside` does for decoupling capacitors. It could become the general rule for every small part |
| arXiv:2502.14012 (2025) | Place whole functional modules: global placement, then legalising (removing overlaps), on both sides of the board | Matches the structure we have: power stage, driver, sensing and isolation each placed as a block |
| arXiv:2609.27522, *kicad-pycbnew* (2026) | An MIT-licensed Python library that writes KiCad boards without KiCad running | Close to what `boardlib.py` does. Worth a look for its via-grid and track-array helpers |
| The chip-design papers (DREAMPlace-style "analytical" placement: wirelength plus a density penalty, solved like a physics problem) | Built for millions of cells | Overkill for 120 parts, and its spread-out density does not suit power parts that must sit together |

## 6. What this suggests, in order

1. **Add negotiated congestion to `boardlib.Router`.** Let a search
   cross copper of another net at a cost rather than never. Keep a
   history cost per cell. Rip up and reroute the nets on overused cells
   until none is left. Then remove the hand-laid lanes from `layout.py`
   one by one, and see whether the board still routes. Test on the
   reference board too, which must still rebuild cleanly.
2. **Try Freerouting on the channel board once,** if the owner allows
   the download. It is a yardstick: if it routes the board cleanly where
   ours could not, the gap is the router, not the placement.
3. **Use PCBWorld's open boards as a test set** for whichever router we
   keep. That turns "it routed this board" into a number across many.
4. **Placement after routing.** Turn the rule "small part beside the pin
   it serves" into a general step. Then judge each placement by whether
   the negotiated router completes it, and by how much congestion it
   reports.

## 7. What came of it (added later on 2026-11-27)

Item 1 of section 6 was built: `tools/router/negotiate.py`, with its
inner search in C (`astar.c`). Item 3 too: `tools/router/bench.py` routes
PCBWorld's test boards from scratch and scores them with KiCad's rule
check. 116 of the 119 test boards come out complete and clean, each in
seconds. The details, and what that does and does not show, are in
[tools/router/README.md](../../tools/router/README.md). It is not yet
used on our own board.

## What this does not cover

- Nothing here has been tried on our board.
- Only abstracts were read, apart from one background section. The
  papers' results are their own claims.
- Freerouting's licence and its handling of our copper areas, net-tie
  shunts and hand-laid sense pairs are unknown.
- The classic books and older journal papers (Lee's maze router, the
  original PathFinder paper) are not on arXiv and were not read. What
  is said of PathFinder comes from arXiv:2407.00009's summary of it.
