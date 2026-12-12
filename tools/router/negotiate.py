"""A router that negotiates: every net may at first cross another's space, at a price, and the prices rise
until no two nets share space. The method is PathFinder's (McMurchie and Ebeling, 1995), as summarised in
arXiv:2407.00009, section 2.3: the cost of a grid cell is (base + history) x present, where "present" grows with
how many other nets use the cell now and "history" grows every round the cell was fought over.

Why: boardlib.Router lays one net at a time and never moves a track once laid, so a net routed early can wall
off one routed later (docs/research/routing-and-placement.md, section 1). Here every net is torn up and laid
again, round after round, until the board is free of conflicts or the rounds run out.

How spacing is kept on a grid:
  - Fixed copper (pads, kept zones, tracks already on the board, the board's edge) is a hard obstacle, from
    boardlib.Grid's distance maps, kept per clearance class so that a net with a larger clearance (a "POWER"
    class, say) keeps it.
  - Each laid net marks a "halo" round its centre line: another net's centre line may not enter it. Halos are
    counted cell by cell ("occupancy"); a search pays more to enter a cell the more other nets claim it.
  - A pad's centre is rarely on a grid point. Where no grid point inside a pad leaves room for a track (fine-pitch
    chips), the track leaves by a "stub": a straight piece from the pad's exact centre out to the first grid
    point that has room, checked against the real shapes rather than the grid.

Not covered: one track width for every net (the board's default; a wider class width is not used); blind or
buried vias; pads taken as their bounding rectangle (boardlib.copper_shapes), which blocks a little more than a
round or turned pad; any electrical rule beyond spacing (current, length, impedance).
"""
import contextlib
import fnmatch
import heapq
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim" / "baseline_vesc6" / "changes"))
import boardlib as bl  # noqa: E402
import pcbnew  # noqa: E402

DIRS = bl.DIRS
SQRT2 = math.sqrt(2)
TURN = (0.0, 0.3, 2.0)          # extra cost for a 0, 45 or 90 degree bend


def _load_c():
    """astar.c compiled to astar.so beside it (rebuilt when the source is newer): its search and its stamp, or
    (None, None) to use the Python search and scipy."""
    import ctypes
    import subprocess
    here = Path(__file__).resolve().parent
    src, lib = here / "astar.c", here / "_build" / "astar.so"
    try:
        if not lib.exists() or lib.stat().st_mtime < src.stat().st_mtime:
            lib.parent.mkdir(exist_ok=True)
            # built under a name of its own, then renamed into place in one step: several processes may start at once,
            # and one must never load a library another is half-way through writing
            import os
            part = lib.with_name(f"astar.{os.getpid()}.so")
            subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(part), str(src), "-lm"], check=True, capture_output=True)
            os.replace(part, lib)
        dll = ctypes.CDLL(str(lib))
        f, stamp = dll.route_search, dll.stamp
    except (OSError, subprocess.CalledProcessError, AttributeError):
        return None, None
    p, i, d = ctypes.c_void_p, ctypes.c_int, ctypes.c_double
    f.restype = i
    f.argtypes = [i] * 7 + [p] * 9 + [d] * 5 + [p, d, i, p, d] + [p, p, p, i, p, p, i, ctypes.POINTER(ctypes.c_long)]
    stamp.restype = None
    stamp.argtypes = [p, i, i, p, i, p, i]
    return f, stamp


FAST, STAMP = _load_c()
USE_GPU = True                  # make the maps of fixed copper on a graphics card when there is one (gpu.py)
TURN_C = np.array(TURN, dtype=np.float64)


def disk(radius_cells):
    r = int(math.ceil(radius_cells))
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= radius_cells * radius_cells


class Route:
    """One net's copper as laid by the negotiator."""

    def __init__(self):
        self.weight = 1        # how many times over its halos are marked (more than 1: a reservation, see reserve)
        self.cells = {}        # layer index -> set of flat cells on the centre line (stubs included)
        self.vias = set()      # flat cells
        self.paths = []        # lists of (layer index, flat cell), one per connection
        self.band = None       # for a net with a mate: where the mate's map reads 1, [(layer, y0, x0, mask)]
        self.plane_vias = set()   # flat cells of vias that end on the net's own plane (see Negotiator.planes)
        self.thin = set()      # (layer, cell) where a wide net runs at its narrowest width: see NECK
        self.halo = None       # its halos, worked out once: [(viewer's side, grid name, layer, y0, x0, mask)]


# The ceiling on "present", the price of sharing a cell with another net (2026-12-06). It grows by a fixed factor each
# round; left alone it passed 1e18 after 90 rounds. A path's cost is kept as a 64-bit number, good to 16 digits, so
# beside one shared cell at 1e18 every unshared cell counted as nothing: all detours cost "the same", the search
# flooded the whole board to choose among them, and a run was killed for memory. At 1e8 one shared cell still costs
# more than any path across the board, and the difference between two detours is kept.
PRESENT_MAX = 1e8

# "History" is what a cell has cost in past rounds: every round a cell is fought over, its price goes up, and stays up.
# It goes up by 1 a round (HISTORY_GROWTH = 1). On 2026-12-09 a rise that itself grew 1.12 times a round was tried,
# with the order of the nets changed every round, because our board's last pass had sat at 51 to 58 nets in conflict
# for 70 rounds. On the whole board it was worse: 74 nets in conflict at round 30 and rising to 98, against 53 with
# the steady rise (every fought-over cell soon stood at the ceiling, HISTORY_MAX, and history told the nets nothing).
# The stall had another cause (the search's window, see Negotiator.reach). The growth is kept so that the trial can
# be repeated; no small case shows the difference, which is a gap in cases.py.
HISTORY_GROWTH = 1.0
HISTORY_MAX = 1e4

# A cell with open board on every side can be made to cost this much more than one beside copper's keep-out or
# another net's space (astar.c, track_price), so that tracks run along what is there. Tried on 2026-12-09 at 0.03 and
# left OFF: with it 7 of the 54 cases in cases.py failed, without it 3. It is kept so that the trial can be repeated.
HUG = 0.0

# A net's space counts once at its rim and once more inside each of these fractions of its width, so three times over
# at the track itself (2026-12-09). Sharing then costs more the nearer the other track, and a net that cannot get
# clear moves as far off as it can. Before, anywhere inside another net's space cost the same: two tracks through an
# opening with room for exactly two sat 0.2 mm apart, each seeing nothing better, for ever (cases.py, gap_8_of_2).
DEPTH = (0.67, 0.34)

# The furthest beyond its own terminals a net's search looks while a way exists inside that (mm). With no limit a
# round of our board took five times as long: at a high price of sharing a search floods all it is shown.
# Not covered: a free way further out than this is not found while a shared one exists nearer.
REACH_MAX = 32.0

# The price of sharing in the first round. 0.5 until 2026-12-09. At 0.5 a net met by three others laid first went
# under all three (two vias) sooner than through them, and ten nets of a fan-out did so where the three could have
# gone under instead: 20 vias for 6 (cases.py, mouth_3). At 0.2 the first round is nearer "everyone takes their
# shortest way", and who gives way is settled by the rounds after. At 0.1 five of the tight-opening cases failed.
PRESENT_START = 0.2

# How far round a noisy net's copper a quiet net pays to be, centre to centre, and how much more each cell there
# costs it (and the same the other way round). 1.0 mm is five track widths: the usual "3W" rule of thumb, three
# widths centre to centre, is for logic beside logic; a motor drive's switching node swings the battery voltage in
# tens of nanoseconds, so more is kept. A price of 1.0 means a millimetre beside noisy copper costs as much as two
# millimetres elsewhere. Both are judgments, not measurements: no reference, design decision.
NOISE_REACH = 1.0
NOISE_PRICE = 1.0

# A net of a pair pays this much more for every cell not within PAIR_BAND grid points of where its mate may lie
# beside it. 0.5: it will go half as far again to stay with its mate. No reference, design decision.
PAIR_PRICE = 0.5
PAIR_BAND = 2.5

# A net over its cap of vias has its own via price raised this many times over, each round, at most this often.
VIA_CAP_STEP, VIA_CAP_TRIES = 1.5, 6

# A net not yet routed marks the cells of its terminals as if RESERVE nets were there (Negotiator.reserve).
RESERVE = 4
# How many times over a net's neighbours are routed again to let it back in at the end (Negotiator._push_in).
PUSH_TRIES = 6
# PACKING (Negotiator._pack). When a net cannot be put back, every net within PACK_NEAR mm of where it is squeezed is
# taken up, and all are laid again one at a time: in the order their pads stand across the board, each pulled to one
# side by a price that rises PACK_PULL for every grid step away from that side, over PACK_SPAN mm at most.
# No more than PACK_MOST nets at a time. No reference, design decisions; the cases that need them are named in _pack.
PACK_NEAR, PACK_PULL, PACK_SPAN, PACK_MOST = 3.0, 0.05, 12.0, 40
# During the negotiation too (Negotiator._pack_round): once the number of nets in conflict has not fallen for
# PACK_AFTER rounds, and then no more often than every PACK_EVERY rounds, and not before round PACK_FROM (the
# first rounds are cheap and clear most conflicts by themselves).
PACK_AFTER, PACK_EVERY, PACK_FROM = 3, 6, 6
DIRECT_ROOM = 0.6           # mm round its two pads that a direct connection may use (see Negotiator.set_direct)
# What a via down to a net's own plane costs, as a part of an ordinary via. At the full price a row of supply pads
# 1.5 mm apart was chained together with track and given ONE via (cases.py, plane_300_pads: 15 vias for 300 pads),
# because a millimetre of track to the next pad was cheaper than a via. A supply pad wants its own way to the
# plane: the current then does not run along a thin track past its neighbours. At 0.25 a pad shares only with a
# pad nearer than about half a millimetre.
PLANE_VIA = 0.25
VIA_OFF_PAD = True          # a via down to a net's plane keeps out of that net's soldered pads (see Negotiator.set_plane)
# ... and only while packing has taken no more than PACK_SHARE of the run's time so far. On the whole channel board
# (298 nets) each packing took 2 to 4 minutes, five of them made a run 2.3 times as long, and the number of nets in
# conflict at round 60 was no lower for it (60, against 52 without). No small case shows this yet.
PACK_SHARE, PACK_FREE = 0.2, 2.0                             # (the first PACK_FREE seconds of packing are not counted)
# In the tidying at the end (Negotiator.tidy), a net whose track is this many times the distance between its
# furthest pads is packed afresh with its neighbours, to see whether the group comes out shorter.
TIDY_DETOUR = 1.3

# NECKING DOWN (2026-12-09). A net wider than the router's narrowest width may run through a place where only the
# narrowest fits past the fixed copper, narrow there and wide everywhere else, as a person lays a power track
# through a tight channel. Every narrow millimetre costs NECK millimetres, so it is no longer than it must be.
# Not covered: a place made narrow by another routed net (there the whole net is still made narrow, see run).
# No reference, design decision.
NECK = 3.0

# GATES (2026-12-09). The grid is `pitch` apart, and a gap between two pads can be so narrow that the one place a
# track fits falls between two rows: between the pads of a 1.27 mm connector it is 0.07 mm wide (cases.py,
# header_2x5). A gate is a short straight run of cells through such a gap whose track is laid up to GATE_SHIFT
# off the grid, sideways, at the place worked out exactly from the copper's own shapes (Negotiator._gates).
# Runs longer than GATE_LONG mm are not looked at. Not covered: a gap that runs slantwise.
GATE_SHIFT, GATE_LONG, GATES = 0.05, 4.0, True
RESERVE_CELLS = 600

# How many bytes of packed maps of fixed copper a router keeps (see Negotiator.fixed_maps). Our board's maps are 1 MB
# a net packed, so 600 MB holds every net several times over.
PACKED_BUDGET = 600e6


def nearest_remaining(centres, nearest, remaining, new_x, new_y):
    """Cache the shortest distance to the growing tree for each unjoined pad.
    The former all-pairs scan on the dual board revisited thousands of plane
    cells for every remaining pad after each new connection. Only the new
    cells can improve those minima. Keep the first pad in an exact tie."""
    if len(new_x):
        for i in remaining:
            x,y=centres[i]
            nearest[i]=min(nearest[i], float(np.hypot(new_x-x,new_y-y).min()))
    return min(remaining, key=nearest.__getitem__)


class Negotiator:
    def __init__(self, board, layers, width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=0.1, via_cost=10.0,
                 layer_cost=None, free_nets=(), plane_layers=(), blocks=(), slack=0.03, margin=4.0, edge_clearance=0.3,
                 net_clearance=None, hole_clearance=0.25, hole_gap=0.0, min_width=None, log=None, pair_rule=None):
        self.board, self.layers = board, list(layers)
        self._fine, self._probing = False, False            # (asked for while the fixed copper is being read, below)
        self.width, self.clearance, self.via, self.drill, self.pitch, self.slack = width, clearance, via, drill, pitch, slack
        # A net that cannot be routed at the normal width is tried again, whole, at min_width: designers "neck down"
        # between the pins of fine-pitch chips the same way. net_width holds the nets that were.
        self.min_width = min_width if min_width is not None else width
        self.net_width = {}
        self.via_cost, self.margin, self.edge_clearance = via_cost, margin, edge_clearance
        self.net_clearance = dict(net_clearance or {})
        # pair_rule = (patterns of "high" nets, patterns of exempt nets, gap): copper of a high net and copper of any
        # net that is neither high nor exempt keep `gap` apart. Between any other two nets the usual clearance holds.
        # (A board's battery-voltage nets against its logic signals: a wider gap than the board needs elsewhere.)
        self.pair_rule = pair_rule
        self.layer_cost = [1.0 if layer_cost is None else layer_cost.get(L, 1.0) for L in self.layers]
        self.hole_clearance = hole_clearance
        self.hole_gap = hole_gap          # bare board between a new via's hole and any other drilled hole, edge to edge
        # The grid covers the board's outline and every pad: a connector may hang over the edge.
        box = board.GetBoardEdgesBoundingBox()
        x0, y0, x1, y1 = bl.mm(box.GetLeft()), bl.mm(box.GetTop()), bl.mm(box.GetRight()), bl.mm(box.GetBottom())
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                b = pad.GetBoundingBox()
                x0, y0 = min(x0, bl.mm(b.GetLeft()) - 0.5), min(y0, bl.mm(b.GetTop()) - 0.5)
                x1, y1 = max(x1, bl.mm(b.GetRight()) + 0.5), max(y1, bl.mm(b.GetBottom()) + 0.5)
        self.g = bl.Grid(board, (x0, y0, x1, y1), pitch, free_nets=free_nets, plane_layers=plane_layers, blocks=blocks,
                         remember_zones=True)     # copper areas never change during a run: work their distances out once
        self.nx, self.ny = self.g.nx, self.g.ny
        self.shapes = self._fixed_shapes(board)      # (layers, net, shape, kind, value)
        self.groups = {}
        for layers, net, shape, kind, value in self.shapes:
            self.groups.setdefault((kind, value), []).append((layers, net, shape))
        self._edge_map(board)
        nl = len(self.layers)
        self.history = np.zeros((nl, self.ny, self.nx), np.float32)
        # Extra cost per cell, layer by layer, that the caller may set (multiplies the step's price): for instance
        # where the layer underneath has no plane, so a track crosses a gap in a plane rather than running along it.
        self.penalty = np.ones((nl, self.ny, self.nx), np.float32)
        # Whose space is where: halos counted cell by cell. One set of maps for each kind of net that reads them
        # (a "viewer"), because how far two nets keep apart depends on both of them (2026-12-09):
        #   - their sides under pair_rule: a battery-voltage ("high") net and an ordinary ("other") one keep the wider
        #     gap, so the maps an ordinary net reads hold a high net's halo drawn wider, and the other way round;
        #   - their widths: a halo reaches half the reader's own track width beyond the gap. Until now every reader
        #     was taken to be as wide as the widest track on the board, so one 0.4 mm net anywhere made every pair of
        #     0.2 mm tracks keep 0.6 mm apart instead of 0.5 (cases.py, thin_bus_wide_elsewhere).
        # Before the first of these the router knew one clearance a net, and the board's nets had to be routed in
        # separate passes, each pass's tracks a wall to the next: two passes' tracks shut 29 nets of the third in.
        # The maps are made when first needed (_viewers), once the nets' widths are known.
        self.side_names = ["other"] if pair_rule is None else ["high", "other", "exempt"]
        self.sides, self.occ_track, self.occ_via = None, None, None
        self._side, self._disks = {}, {}
        self._layer_cost = np.array(self.layer_cost, np.float64)
        self.protect = set()        # nets left off last when a run ends with conflicts (see settle)
        # How far beyond its own terminals each net's search looks, where that is no longer self.margin. A search
        # sees only a window round the terminals; until 2026-12-09 always 4 mm. A net whose only free way lay further
        # out never saw it, and stayed in conflict to the end however high the price of sharing rose (cases.py,
        # two_gaps). Now the window of a net still in conflict doubles each round, up to REACH_MAX.
        self.reach = {}
        self._pull = None
        self.pack_undone = 0        # nets a packing in mid-run put in and had to take out again (see _pack_round)
        self._settling = False
        self.pack_limit = PACK_MOST
        self.tidy_sweeps = 3
        self._exact = False                                  # bends priced exactly (astar.c): on while tidying
        self.gates, self._barred, self._probing = {}, {}, False   # see GATES
        # PLANES (2026-12-09). planes: {net: a map, True where a via lands on a plane of that net on an inner layer}
        # (set_plane). The router lays tracks on the layers it was given, the outer two on our board; a supply net's
        # real copper is a plane inside. For such a net the plane is copper it already has: a pad is joined as soon
        # as a track from it reaches a via that stands over the plane, or reaches copper of the net that does.
        # Whether one via serves two pads or each gets its own is settled by price (a via against the track between).
        # Taken for granted: the plane is in one piece under the map (KiCad's check finds it if not), and a via
        # through another net's plane is cut clear by KiCad's filler.
        self.planes = {}
        # RULES BY AREA (2026-12-09). area: None, or one drawn region of the board with finer rules of its own
        # (set_area): a clearance, a track width, a via. Inside a ball grid the pitch leaves no room for the board's
        # ordinary rules, and KiCad is told the same with a rule area. Here:
        #   - a net's map of fixed copper is made twice, by the ordinary rules and by the area's, and the area's
        #     part is cut into the ordinary one;
        #   - a track is laid at the area's width where both ends of a piece, or either, stand in the area, and a
        #     via at the area's size where it stands in it;
        #   - the space a routed net claims is worked out cell by cell: by the area's rules for its cells inside,
        #     by the ordinary rules for the rest. Two nets are checked against each other from both sides, so where
        #     only one of the two is inside, the ordinary gap holds. KiCad's rule says the same (both must be in).
        # Not done: more than one area; an area's own hole rules (the board's hold everywhere).
        self.area, self._fine, self._gate_nominal = None, False, None
        # DIRECT CONNECTIONS (2026-12-09). direct: {net: [(pad, pad), ...]} (set_direct). Some connections are
        # worth nothing unless they are short: a supply pin to its own capacitor, above all. Such a pair is joined
        # first, before the net's other terminals, on one layer, inside a window DIRECT_ROOM beyond the two pads,
        # and with the net's plane (if it has one) not counted as an arrival. It cannot go a long way round, so
        # where another net wants the same room the other net is the one that learns to go elsewhere; and the net
        # is protected, so at the end the other is the one left off. Once joined the two pads are one terminal: on
        # a plane's net they then share one via. Where the pair cannot be joined in its window at all (fixed copper
        # in the way), it is joined like any other, and listed in not_direct.
        self.direct, self.not_direct = {}, set()
        self._grounded = set()      # islands already joined to their net's plane (see islands)
        # NOISY AND QUIET NETS (2026-12-09). net_kind: {net: "noisy" or "quiet"}; any other net is neither.
        # A noisy net is one whose voltage or current changes fast and hard (a switching node, a gate, a clock);
        # a quiet one carries a small signal that such a neighbour would disturb (a current-sense line, an ADC input).
        # Each kind's copper marks a band NOISE_REACH wide round itself in `field`, and a net of the other kind pays
        # NOISE_PRICE more for every cell inside the band. A price, not a wall: where there is no other way the
        # track still goes through, and the score sheet (score) says how far each quiet net ran beside noisy copper.
        self.net_kind = {}
        self.field = None           # [0]: round noisy copper, [1]: round quiet copper; made by _fields
        self.net_via_cap = {}       # the most vias a net should have; over it, the net's own via price goes up (run)
        # PAIRS (2026-12-09). pairs: {net: its mate}, both ways round (set_pairs). Two nets that carry one signal
        # between them (USB's D+ and D-, a differential encoder line, CAN) should run side by side: what disturbs
        # one then disturbs the other the same, and the receiver, which takes the difference, does not see it.
        # Each net of a pair has a map of its own (extra_maps) that reads 1 in a band along its mate's track, on the
        # mate's layer, and 1 + PAIR_PRICE everywhere else: so it follows the mate wherever that costs less than
        # half as much again. A price, not a rule: the two can part. The score sheet says how far they ran together
        # and how much their lengths differ. Not done: making the lengths equal (no track is lengthened to match).
        self.pairs = {}
        self.hug = HUG
        self.net_yield, self.net_via_cost, self.net_extra, self.extra_maps = {}, {}, {}, {}      # see prices
        self.routes, self.stubs, self.fixed, self._others, self._terms = {}, {}, {}, {}, {}
        self._dead = set()          # connections found to have no path at all (see route_net)
        self._packed = {}           # every net's maps of fixed copper, one bit a grid point (see fixed_maps)
        self.gpu = None             # gpu.Maps once a map has been asked for; False when there is no card to use
        self.log = log or (lambda *a: None)
        # where the time goes, in seconds: fixed = the maps of fixed copper; search = the grid search itself;
        # halo = marking and unmarking a net's space; conflicts = looking for nets that share space; route = route_net
        # as a whole (it contains fixed and search)
        self.clock = {"fixed": 0.0, "search": 0.0, "searches": 0, "halo": 0.0, "conflicts": 0.0, "route": 0.0,
                      "unpack": 0.0, "maps made": 0, "maps by card": 0, "steps": 0}

    def _fixed_shapes(self, board):
        """Everything a new track must keep away from, each with the rule that sets how far:
          kind "net", value c: copper of another net, kept max(c, this net's clearance) away. c is the pad's own
                               clearance (its net class, or a value set on the pad itself);
          kind "abs", value g: kept exactly g away, whatever the net: a pad's solder-mask opening (a track inside
                               another net's opening is bared next to it; KiCad calls that a mask bridge), and
                               drilled holes (the board's hole clearance)."""
        out = []
        for layers, net, shape in bl.copper_shapes(board):
            if shape[0] == "seg":                                    # tracks already on the board
                out.append((layers, net, shape, self.kind_of(net), self.cl(net) if self.pair_rule is None else self.clearance))
        for t in board.GetTracks():                                  # vias already on the board
            if t.GetClass() == "PCB_VIA":
                x, y = bl.xy(t.GetPosition())
                out.append((set(bl.COPPER), t.GetNetname(), ("circle", x, y, bl.mm(t.GetWidth(pcbnew.F_Cu)) / 2), self.kind_of(t.GetNetname()),
                            self.cl(t.GetNetname()) if self.pair_rule is None else self.clearance))
                out.append((set(bl.COPPER), t.GetNetname(), ("circle", x, y, bl.mm(t.GetDrill()) / 2), "hole", self.hole_clearance))
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                box = pad.GetBoundingBox()
                rect = ("rect", bl.mm(box.GetLeft()), bl.mm(box.GetTop()), bl.mm(box.GetRight()), bl.mm(box.GetBottom()))
                exact = self._pad_shape(pad, rect)
                layers = {pcbnew.LayerName(L) for L in pad.GetLayerSet().CuStack()}
                if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                    layers = set(bl.COPPER)
                net = pad.GetNetname()
                if layers and pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                    own = bl.mm(pad.GetOwnClearance(pad.GetPrincipalLayer()))
                    out.append((layers, net, exact(0.0), self.kind_of(net), max(own, self.clearance)))
                if pad.GetDrillSize().x > 0:
                    x, y = bl.xy(pad.GetPosition())
                    # A slot (an oval hole, as under a USB-C socket's shell) is taken as a circle of its LONG size: more room
                    # than it needs across, never less along. Its short size was used until 2026-11-28, and a via landed
                    # 0.15 mm from a slot's end by check.py's measure, which takes the long size too.
                    hole = max(bl.mm(pad.GetDrillSize().x), bl.mm(pad.GetDrillSize().y))
                    out.append((set(bl.COPPER), net, ("circle", x, y, hole / 2), "hole", self.hole_clearance))
                for side, L in ((pcbnew.F_Mask, "F.Cu"), (pcbnew.B_Mask, "B.Cu")):
                    if pad.IsOnLayer(side):                          # an opening bares the copper under it, pad or not
                        grow = max(bl.mm(pad.GetSolderMaskExpansion(side)), 0.0)
                        out.append(({L}, net, exact(grow), "abs", 0.01))
            for item in fp.GraphicalItems():                          # copper drawn in a footprint: logos, text, shapes
                if pcbnew.IsCopperLayer(item.GetLayer()):
                    b = item.GetBoundingBox()
                    out.append(({pcbnew.LayerName(item.GetLayer())}, "", ("rect", bl.mm(b.GetLeft()), bl.mm(b.GetTop()), bl.mm(b.GetRight()), bl.mm(b.GetBottom())), "net", self.clearance))
        for item in board.GetDrawings():                              # copper text and shapes on the board itself
            if pcbnew.IsCopperLayer(item.GetLayer()):
                b = item.GetBoundingBox()
                out.append(({pcbnew.LayerName(item.GetLayer())}, "", ("rect", bl.mm(b.GetLeft()), bl.mm(b.GetTop()), bl.mm(b.GetRight()), bl.mm(b.GetBottom())), "net", self.clearance))
        return out

    @staticmethod
    def _pad_shape(pad, rect):
        """A function giving the pad's outline grown by `grow` mm, as exactly as boardlib.Grid can draw it: a round
        pad as a circle, an oval as a line with round ends, anything else as its bounding rectangle (never smaller
        than the pad). The rectangle alone made a 10 mm round pad's corners swallow a small pad beside it."""
        # the copper's own centre: a pad's copper can be offset from its position (the drill), as on the ESP-12E
        # module, by 0.7 mm; drawn round the position, the router's pad was 0.7 mm off (2026-11-27)
        x, y = bl.xy(pad.ShapePos(pad.GetPrincipalLayer()))
        sx, sy = bl.mm(pad.GetSize().x), bl.mm(pad.GetSize().y)
        shape = pad.GetShape()
        if shape == pcbnew.PAD_SHAPE_CIRCLE:
            return lambda grow: ("circle", x, y, sx / 2 + grow)
        if shape == pcbnew.PAD_SHAPE_OVAL and abs(sx - sy) > 1e-6:
            a = math.radians(pad.GetOrientationDegrees())
            r, half = min(sx, sy) / 2, (max(sx, sy) - min(sx, sy)) / 2
            ux, uy = (math.cos(a), -math.sin(a)) if sx > sy else (math.sin(a), math.cos(a))
            return lambda grow: ("seg", x - ux * half, y - uy * half, x + ux * half, y + uy * half, r + grow)
        return lambda grow: ("rect", rect[1] - grow, rect[2] - grow, rect[3] + grow, rect[4] + grow)

    def side(self, net):
        """'high', 'exempt' or 'other' under pair_rule; 'other' for every net when there is no such rule."""
        if self.pair_rule is None:
            return "other"
        high, exempt, _ = self.pair_rule
        if any(fnmatch.fnmatchcase(net, p) for p in high):
            return "high"
        return "exempt" if (not net or any(fnmatch.fnmatchcase(net, p) for p in exempt)) else "other"

    def gap(self, net, kind, value):
        if self._fine and kind == "net":                # in the area its clearance holds, whatever a pad's own says
            return self.clearance
        if kind == "net":                               # under pair_rule: exempt copper (ground and the like), the plain clearance
            return max(self.cl(net) if self.pair_rule is None else self.clearance, value)
        if kind in ("net-high", "net-other"):          # fixed copper of a high net, or of an ordinary one, under pair_rule
            mine = self.side(net)
            apart = (kind == "net-high" and mine == "other") or (kind == "net-other" and mine == "high")
            return max(self.pair_rule[2], value) if apart else (self.clearance if self._fine else max(self.clearance, value))
        return value                                    # "abs" and "hole": the value itself

    def kind_of(self, net):
        """The kind a piece of fixed copper on `net` is filed under."""
        return {"high": "net-high", "other": "net-other", "exempt": "net"}[self.side(net)] if self.pair_rule else "net"

    def cl(self, net):
        if self._fine:
            return self.clearance
        return max(self.net_clearance.get(net, self.clearance), self.clearance)

    def w(self, net):
        w = self.net_width.get(net, self.width)
        if self._fine:
            if self._probing and net == self.GHOST:           # a gate's trial widths: as far from the area's width
                return max(min(self._gate_nominal, self.area["width"]) + (w - self._gate_nominal), 0.02)   # as from the net's
            return min(w, self.area["width"])
        return w

    def set_area(self, rects, clearance, width, via=None, drill=None):
        """A region with finer rules (see area in __init__): rects [(x0, y0, x1, y1), ...] in mm."""
        mask = np.zeros((self.ny, self.nx), bool)
        for x0, y0, x1, y1 in rects:
            mask |= (self.g.X >= x0) & (self.g.X <= x1) & (self.g.Y >= y0) & (self.g.Y <= y1)
        self.area = dict(mask=mask, flat=mask.ravel(), clearance=clearance, width=width, via=via or self.via, drill=drill or self.drill)
        self.fixed.clear(); self._packed.clear(); self._others.clear(); self.gates.clear(); self._terms.clear()

    @contextlib.contextmanager
    def _fine_rules(self):
        """Inside: every question about rules is answered by the area's."""
        if self._fine or self.area is None:
            yield
            return
        saved = (self.clearance, self.via, self.drill)
        self.clearance, self.via, self.drill, self._fine = self.area["clearance"], self.area["via"], self.area["drill"], True
        try:
            yield
        finally:
            self.clearance, self.via, self.drill = saved
            self._fine = False

    def in_area(self, cell):
        return self.area is not None and bool(self.area["flat"][cell])

    def width_at(self, net, cells, thin=False):
        """The width a piece of track is laid at: the net's, or the narrowest if `thin`, or the area's if narrower
        and any of `cells` stands in the area."""
        w = min(self.w(net), self.min_width) if thin else self.w(net)
        return min(w, self.area["width"]) if any(self.in_area(c) for c in cells) else w

    def via_at(self, cell):
        return (self.area["via"], self.area["drill"]) if self.in_area(cell) else (self.via, self.drill)

    def radii(self, net, viewer):
        """A net's halo radii in cells, centre to centre, as a net of the kind `viewer` = (side, track width) must
        read them: (its track to the viewer's track, its track to a via, its via to the viewer's track, its via to
        a via). Under pair_rule a high net and an ordinary one keep the rule's gap."""
        c, w, v, s, p = self.cl(net), self.w(net), self.via, self.slack, self.pitch
        side, other_w = viewer
        if self._fine:
            other_w = min(other_w, self.area["width"])
        if self.pair_rule is not None and {self.side(net), side} == {"high", "other"}:
            c = max(c, self.pair_rule[2])
        return (w / 2 + other_w / 2 + c + s) / p, (w / 2 + c + v / 2 + s) / p, (v / 2 + c + other_w / 2 + s) / p, (v + c + s) / p

    def _edge_map(self, board):
        """Distance from every grid point to the board's outline (Edge.Cuts), 0 outside it. boardlib.Grid knows only
        the outline's bounding box, which would let copper run off a round or notched board."""
        from matplotlib.path import Path as MplPath
        outline = pcbnew.SHAPE_POLY_SET()
        board.GetBoardPolygonOutlines(outline, False)      # KiCad 10: the second argument is new; False = only a drawn outline counts
        pts = np.column_stack([self.g.X.ravel(), self.g.Y.ravel()])
        inside = np.zeros(len(pts), bool)
        for i in range(outline.OutlineCount()):
            chain = outline.Outline(i)
            inside |= MplPath([bl.xy(chain.CPoint(j)) for j in range(chain.PointCount())]).contains_points(pts)
            for h in range(outline.HoleCount(i)):
                hole = outline.Hole(i, h)
                inside &= ~MplPath([bl.xy(hole.CPoint(j)) for j in range(hole.PointCount())]).contains_points(pts)
        self.to_edge = ndimage.distance_transform_edt(inside.reshape(self.ny, self.nx)) * self.pitch

    # ---------------------------------------------------------------- fixed obstacles
    def fixed_maps(self, net, width=None):
        """A net's maps of where a track's middle (ok_t, per layer) and a via (ok_v) may stand among the fixed
        copper. width: for another track width than the net's own (see NECK)."""
        if width is not None and abs(width - self.w(net)) > 1e-9:
            had = self.net_width.get(net)
            self.net_width[net] = width
            try:
                return self.fixed_maps(net)
            finally:
                if had is None:
                    del self.net_width[net]
                else:
                    self.net_width[net] = had
        key = (net, self.w(net))
        if key in self.fixed:
            return self.fixed[key]
        # Worked out before, and put away one bit a grid point (2026-12-09): unpack it. Fixed copper does not change
        # while a router lives, so a net's maps are the same every round. They were being worked out again every
        # round all the same, because only a few nets' maps fit in the 150 MB below, and that was 99 % of a run's
        # time: 163 of 164 seconds of our board's first pass, against 1 second of searching.
        if key in self._packed:
            began = time.time()
            pt, pv, shape = self._packed[key]
            ok_t = np.unpackbits(pt, count=shape[0] * shape[1] * shape[2]).reshape(shape).view(bool)
            ok_v = np.unpackbits(pv, count=shape[1] * shape[2]).reshape(shape[1:]).view(bool)
            self._open_gates(net, ok_t)
            self._keep(key, ok_t, ok_v)
            self.clock["unpack"] += time.time() - began
            return ok_t, ok_v
        began = time.time()
        ok_t, ok_v = self._raw_maps(net)
        if self.area is not None and not self._fine:         # the area's part, by the area's rules
            with self._fine_rules():
                fine_t, fine_v = self._raw_maps(net)
            inside = self.area["mask"]
            ok_t[:, inside] = fine_t[:, inside]
            ok_v[inside] = fine_v[inside]
        self._open_gates(net, ok_t)
        self._keep(key, ok_t, ok_v)
        # ... and every net's maps packed, an eighth of the size, up to PACKED_BUDGET in all. Past that the oldest go,
        # and are worked out again if asked for.
        packed = (np.packbits(ok_t), np.packbits(ok_v), ok_t.shape)
        size = packed[0].nbytes + packed[1].nbytes
        while self._packed and (len(self._packed) + 1) * size > PACKED_BUDGET:
            self._packed.pop(next(iter(self._packed)))
        self._packed[key] = packed
        self.clock["fixed"] += time.time() - began
        self.clock["maps made"] += 1
        return ok_t, ok_v

    def _raw_maps(self, net):
        """A net's maps of fixed copper by the rules in force, made afresh: nothing kept, no gates opened."""
        # On the graphics card when there is one (gpu.py, 2026-12-09): the same maps, point for point, many times
        # faster. Made by numpy below when there is no card, or when the card hands a map back (it says why).
        made = None
        if self.gpu is None:
            self.gpu = False
            if USE_GPU:
                import gpu
                self.gpu = gpu.make(self) or False
                self.log(f"maps of fixed copper: made on {gpu.device_name()}" if self.gpu else "maps of fixed copper: no graphics card to use, made by numpy")
        if self.gpu:
            made = self.gpu.maps(net)
            if made is None:
                self.log(f"maps of fixed copper: {net} made by numpy instead ({self.gpu.why})")
            else:
                self.clock["maps by card"] += 1
        return made if made is not None else self._maps_numpy(net)

    # ---------------------------------------------------------------- gates: gaps between two rows of the grid
    GHOST = "gate-probe"                                   # a net no copper is on: every piece of fixed copper is in its way

    def _gates(self, net):
        """{(layer, cell): (dx, dy)} for nets of this net's clearance and width: the cells of every gate, and how far
        off the grid its track is laid. Worked out once for each (clearance, width). See GATES.

        How: (1) the map for a track of this width, and the map for one 0.12 mm narrower. A cell shut in the first
        and open in the second is nearly legal ("shell"). (2) Along each row and each column, a run of shell cells
        with an open cell at each end, and somewhere in it a cell shut in on both sides across the run: a gap too
        tight for the grid. (3) For that run, the track is tried exactly (segment_clear, against the copper's real
        shapes, 0.005 mm to spare) at 11 offsets from -0.05 to +0.05 mm across the run, with the short slanting
        pieces that join it to the grid at each end. The middle one of those that clear is kept.
        Nets of the wider-gap kinds under pair_rule get no gates."""
        if not GATES or self._probing or (self.pair_rule is not None and self.side(net) != "other"):
            return {}
        key = (round(self.cl(net), 6), round(self.w(net), 6))
        if key in self.gates:
            return self.gates[key]
        found = self.gates[key] = {}
        ghost, (c, w) = self.GHOST, key
        if self.pair_rule is not None and self.side(ghost) != "other":
            return found
        began = time.time()
        self._probing, self._gate_nominal = True, w
        try:
            self.net_clearance[ghost] = c
            ok0 = self.fixed_maps(ghost, w)[0].copy()
            near = self.fixed_maps(ghost, max(w - 2 * (GATE_SHIFT + 0.01), 0.02))[0].copy()
            self.net_width[ghost] = w + 0.01                 # the exact tests: 0.005 mm to spare each side
            shell = near & ~ok0
            most = int(GATE_LONG / self.pitch)
            offsets = [round(float(d), 3) for d in np.linspace(-GATE_SHIFT, GATE_SHIFT, 11)]
            for k in range(len(self.layers)):
                for along_x in (True, False):
                    S, O = (shell[k], ok0[k]) if along_x else (shell[k].T, ok0[k].T)
                    tight = S.copy()                         # shut in on both sides across the run
                    tight[1:] &= ~O[:-1]
                    tight[:-1] &= ~O[1:]
                    tight[[0, -1]] = False
                    for j in np.flatnonzero(tight.any(1)):
                        row = S[j]
                        edges = np.flatnonzero(np.diff(np.concatenate(([0], row.view(np.int8), [0]))))
                        for a, b in zip(edges[::2], edges[1::2] - 1):
                            if a == 0 or b == len(row) - 1 or b - a + 1 > most or not (O[j, a - 1] and O[j, b + 1]) or not tight[j, a:b + 1].any():
                                continue
                            def at(i, d):                    # the point of cell i of this run, moved d across it
                                return (float(self.g.xs[i]), float(self.g.ys[j]) + d) if along_x else (float(self.g.xs[j]) + d, float(self.g.ys[i]))
                            def unblocked(d):                # a blocked rectangle is no copper, and binds all the same
                                (x0, y0), (x1, y1) = at(a, d), at(b, d)
                                return not any(x0 <= bx1 and x1 >= bx0 and y0 <= by1 and y1 >= by0 for bx0, by0, bx1, by1 in self.g.blocks)
                            clear = [d for d in offsets if unblocked(d) and self.segment_clear(ghost, k, at(a, d), at(b, d))
                                     and self.segment_clear(ghost, k, at(a - 1, 0.0), at(a, d)) and self.segment_clear(ghost, k, at(b, d), at(b + 1, 0.0))]
                            if not clear:
                                continue
                            d = clear[len(clear) // 2]
                            for i in range(a, b + 1):
                                cell = (j * self.nx + i) if along_x else (i * self.nx + j)
                                found.setdefault((k, int(cell)), (0.0, d) if along_x else (d, 0.0))
        finally:
            self._probing = False
            self.net_width.pop(ghost, None)
            self.net_clearance.pop(ghost, None)
            for stale in [x for x in self.fixed if x[0] == ghost]:
                del self.fixed[stale]
            for stale in [x for x in self._packed if x[0] == ghost]:
                del self._packed[stale]
            for stale in [x for x in self._others if x[0] == ghost]:
                del self._others[stale]
        self.log(f"gates: {len(found)} cells in gaps between two rows of the grid opened for tracks {w:.2f} mm wide at {c:.2f} mm clearance, {time.time() - began:.1f} s")
        return found

    def _open_gates(self, net, ok_t):
        """Mark a net's gate cells open in its map of fixed copper, less any it has been barred from (route_net)."""
        gates = self._gates(net)
        if gates:
            barred = self._barred.get((net, self.w(net)), ())
            for k, cell in gates:
                if (k, cell) not in barred:
                    ok_t[k].ravel()[cell] = True
        for k, cell in self._barred.get((net, self.w(net)), ()):
            ok_t[k].ravel()[cell] = False

    def place(self, net, k, cell, thin=False):
        """Where a track's middle really stands at a cell: the grid point, or for a gate cell its place off the grid."""
        x, y = float(self.g.xs[cell % self.nx]), float(self.g.ys[cell // self.nx])
        if self.gates:
            had = self.net_width.get(net)
            if thin:
                self.net_width[net] = self.min_width
            try:
                dx, dy = self._gates(net).get((k, cell), (0.0, 0.0))
            finally:
                if thin:
                    if had is None:
                        del self.net_width[net]
                    else:
                        self.net_width[net] = had
            x, y = x + float(dx), y + float(dy)
        return x, y

    def _maps_numpy(self, net):
        """A net's maps of fixed copper, worked out by numpy on the processor."""
        c, w, s = self.cl(net), self.w(net), self.slack
        nl = len(self.layers)
        ok_t = np.ones((nl, self.ny, self.nx), bool)
        ok_v = np.ones((self.ny, self.nx), bool)
        for (kind, value), group in self.groups.items():
            gap = self.gap(net, kind, value)
            # how far round each shape the distance must be known: beyond it the map reads "far" (boardlib.Grid)
            reach = max(gap, self.hole_gap) + max(w, self.via) / 2 + s + 2 * self.pitch
            dist, pads = self.g.distance(net, reach=reach, shapes=group)
            for k, L in enumerate(self.layers):
                ok_t[k] &= dist[L] >= gap + w / 2 + s
            ok_v &= ~pads
            # a hole, of any net, keeps a new via's copper its hole clearance away and its hole hole_gap away
            via_need = max(gap + self.via / 2, self.hole_gap + self.drill / 2) if kind == "hole" else gap + self.via / 2
            for L in bl.COPPER:
                ok_v &= dist[L] >= via_need + s
        ok_t &= (self.to_edge >= self.edge_clearance + w / 2 + s + self.pitch)[None]
        ok_v &= self.to_edge >= self.edge_clearance + self.via / 2 + s + self.pitch
        return ok_t, ok_v

    def _keep(self, key, ok_t, ok_v):
        """Keep the maps of a few nets ready to use, about 150 MB in all: on a large board on the fine grid one net's
        maps are tens of megabytes, and keeping 40 of them ran a test out of memory (2026-11-27)."""
        per_net = ok_t.nbytes + ok_v.nbytes
        while self.fixed and (len(self.fixed) + 1) * per_net > 150e6:
            self.fixed.pop(next(iter(self.fixed)))
        self.fixed[key] = (ok_t, ok_v)

    def others(self, net):
        """Fixed copper not on `net`, as arrays for exact distance tests: rects and circles, with layers and gap."""
        key = (net, self._fine)
        if key not in self._others:
            rects, circles, segs = [], [], []
            for layers, other, shape, kind, value in self.shapes:
                if other == net and net:
                    continue
                mask = sum(1 << k for k, L in enumerate(self.layers) if L in layers)
                if not mask:
                    continue
                gap = self.gap(net, kind, value)
                if shape[0] == "rect":
                    rects.append((*shape[1:5], mask, gap))
                elif shape[0] == "circle":
                    circles.append((shape[1], shape[2], shape[3], mask, gap))
                else:                                                # a track or an oval pad: a line with round ends
                    segs.append((*shape[1:6], mask, gap))
            self._others[key] = (np.array(rects).reshape(-1, 6), np.array(circles).reshape(-1, 5), np.array(segs).reshape(-1, 7))
        return self._others[key]

    def near_pad(self, net, x, y, reach):
        """Retain every object whose clearance envelope can touch the search square.
        Used for the many stub trials on one pad. Preserve each object's full
        coordinates, layer mask and net-dependent clearance in the exact test.
        """
        r, c, g = self.others(net)
        pad = reach + self.w(net) * .5 + 1e-7
        d = pad + r[:,5]
        rect = (r[:,0]<=x+d)&(r[:,2]>=x-d)&(r[:,1]<=y+d)&(r[:,3]>=y-d)
        d = pad + c[:,2] + c[:,4]
        circle = (np.abs(c[:,0]-x)<=d)&(np.abs(c[:,1]-y)<=d)
        d = pad + g[:,4] + g[:,6]
        line = ((np.minimum(g[:,0],g[:,2])<=x+d)&(np.maximum(g[:,0],g[:,2])>=x-d)&
                (np.minimum(g[:,1],g[:,3])<=y+d)&(np.maximum(g[:,1],g[:,3])>=y-d))
        return r[rect], c[circle], g[line]

    def segment_clear(self, net, k, a, b, region=None):
        """True if a track of this router's width from a to b, on layer k, keeps its clearance to all fixed copper
        and to the board's edge. Checked at points 0.02 mm apart along it. By the area's rules when both ends stand
        in the area (see area)."""
        if self.area is not None and not self._fine and all(self.in_area(j * self.nx + i) for i, j in (self._cell(*a), self._cell(*b))):
            with self._fine_rules():
                return self.segment_clear(net, k, a, b, region)
        if region is None:
            rects, circles, segs = self.others(net)
        else:
            cx, cy, reach, cache = region
            if max(abs(a[0]-cx),abs(b[0]-cx),abs(a[1]-cy),abs(b[1]-cy)) > reach + 1e-9:
                raise ValueError("escape segment outside selected region")
            if self._fine not in cache:
                cache[self._fine] = self.near_pad(net, cx, cy, reach)
            rects, circles, segs = cache[self._fine]
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.02) + 1)
        t = np.linspace(0, 1, n)
        px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        half = self.w(net) / 2
        if len(rects):
            r = rects[(rects[:, 4].astype(int) >> k) & 1 == 1]
            if len(r):
                dx = np.maximum(np.maximum(r[None, :, 0] - px[:, None], px[:, None] - r[None, :, 2]), 0)
                dy = np.maximum(np.maximum(r[None, :, 1] - py[:, None], py[:, None] - r[None, :, 3]), 0)
                if (np.hypot(dx, dy) < r[None, :, 5] + half).any():
                    return False
        if len(circles):
            c = circles[(circles[:, 3].astype(int) >> k) & 1 == 1]
            if len(c) and (np.hypot(px[:, None] - c[None, :, 0], py[:, None] - c[None, :, 1]) - c[None, :, 2] < c[None, :, 4] + half).any():
                return False
        if len(segs):
            g = segs[(segs[:, 5].astype(int) >> k) & 1 == 1]
            if len(g):
                vx, vy = g[None, :, 2] - g[None, :, 0], g[None, :, 3] - g[None, :, 1]
                L2 = np.maximum(vx * vx + vy * vy, 1e-12)
                t = np.clip(((px[:, None] - g[None, :, 0]) * vx + (py[:, None] - g[None, :, 1]) * vy) / L2, 0, 1)
                d = np.hypot(px[:, None] - g[None, :, 0] - t * vx, py[:, None] - g[None, :, 1] - t * vy) - g[None, :, 4]
                if (d < g[None, :, 6] + half).any():
                    return False
        ix = np.clip(np.round((px - self.g.x0) / self.pitch).astype(int), 0, self.nx - 1)
        iy = np.clip(np.round((py - self.g.y0) / self.pitch).astype(int), 0, self.ny - 1)
        # the map is measured between grid points, so it can read up to a step long: ask a step more
        return bool((self.to_edge[iy, ix] >= self.edge_clearance + half + self.pitch).all())

    # ---------------------------------------------------------------- terminals
    def _cell(self, x, y):
        """The grid point a pad's way out is taken to: the nearest, and of two equally near always the lower
        (2026-12-09). A pad midway between two rows of the grid went to one or the other by the last digit of the
        arithmetic; two neighbours 0.5 mm apart could go opposite ways, stand four rows apart instead of five, and
        count as too close for ever, though their real copper was not (cases.py, bus_tight)."""
        return self.g.cell(x - 1e-6, y - 1e-6)

    def terminals(self, net, pad):
        """{(layer, cell)} where a track may start or end on this pad: grid points inside it with room for a track,
        and the outer ends of escape stubs (recorded in self.stubs)."""
        ok_t, _ = self.fixed_maps(net)
        names = {pcbnew.LayerName(L) for L in pad.GetLayerSet().CuStack()}
        through = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
        ks = [k for k, L in enumerate(self.layers) if through or L in names]
        box = pad.GetBoundingBox()
        x0, y0, x1, y1 = bl.mm(box.GetLeft()), bl.mm(box.GetTop()), bl.mm(box.GetRight()), bl.mm(box.GetBottom())
        i0, j0 = self.g.cell(x0, y0)
        i1, j1 = self.g.cell(x1, y1)
        inside = [j * self.nx + i for j in range(max(j0, 0), min(j1, self.ny - 1) + 1) for i in range(max(i0, 0), min(i1, self.nx - 1) + 1)
                  if pad.HitTest(bl.pt(float(self.g.xs[i]), float(self.g.ys[j])))]
        out = {(k, c) for k in ks for c in inside if ok_t[k].ravel()[c]}
        cx, cy = bl.xy(pad.GetPosition())
        stubs = self.stubs.setdefault(net, {})
        # Include the final snap to a grid cell in addition to the 3 mm ray.
        region = (cx, cy, 3.0 + self.pitch, {})
        for k in ks:
            for dx, dy in DIRS:
                ux, uy = (dx, dy) if not (dx and dy) else (dx / SQRT2, dy / SQRT2)
                for s in np.arange(0.0, 3.0, self.pitch / 2):
                    p = (float(cx + ux * s), float(cy + uy * s))
                    if not self.segment_clear(net, k, (cx, cy), p, region):
                        break                                         # this way out is shut
                    i, j = self._cell(*p)
                    if not self.g.inside(i, j):
                        break
                    q = (float(self.g.xs[i]), float(self.g.ys[j]))
                    if ok_t[k][j, i] and self.segment_clear(net, k, p, q, region):
                        cell = j * self.nx + i
                        if (k, cell) not in out:
                            out.add((k, cell))
                            stubs[(k, cell)] = [(k, cx, cy), (k, *p), (k, *q)]
                        break
        if not out:                                                   # nothing has room: the centre, and hope
            i, j = self.g.cell(cx, cy)
            out = {(k, min(max(j, 0), self.ny - 1) * self.nx + min(max(i, 0), self.nx - 1)) for k in ks}
        return out

    def _stub_cells(self, points):
        """Grid cells along a stub's centre line."""
        cells = set()
        for (k, ax, ay), (_, bx, by) in zip(points, points[1:]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / (self.pitch / 2)))
            for t in range(n + 1):
                i, j = self._cell(ax + (bx - ax) * t / n, ay + (by - ay) * t / n)
                if self.g.inside(i, j):
                    cells.add(j * self.nx + i)
        return cells

    # ---------------------------------------------------------------- occupancy
    def set_pairs(self, pairs):
        """pairs: [(net, net), ...]. Each net gets its map (see __init__)."""
        for a, b in pairs:
            self.pairs[a], self.pairs[b] = b, a
            for n in (a, b):
                self.extra_maps["pair:" + n] = np.full((len(self.layers), self.ny, self.nx), 1.0 + PAIR_PRICE, np.float32)
                self.net_extra[n] = "pair:" + n

    def _band(self, route, net, sign):
        """Open (sign +1) or close (-1) the band along this net's track in its mate's map."""
        mate = self.pairs.get(net)
        if mate is None or route.weight != 1:
            return
        if route.band is None:
            reach = self.radii(net, (self.side(mate), round(self.w(mate), 6)))[0] + PAIR_BAND
            route.band = [(k, *self._dilate(cells, reach)) for k, cells in route.cells.items() if cells]
        target = self.extra_maps["pair:" + mate]
        for k, y0, x0, mask in route.band:
            target[k, y0:y0 + mask.shape[0], x0:x0 + mask.shape[1]][mask] = 1.0 if sign > 0 else 1.0 + PAIR_PRICE

    def _fields(self):
        if self.field is None:
            self.field = np.zeros((2, len(self.layers), self.ny, self.nx), np.int16)
        return self.field

    def _field_of(self, net):
        """The map of the other kind's copper that this net pays to run beside, or None."""
        kind = self.net_kind.get(net)
        if kind is None or self.field is None:
            return None
        return self.field[0 if kind == "quiet" else 1]

    def mark_noise(self, patterns=(), areas=(), reach=None):
        """Mark fixed copper as noisy, for good: every pad, track and via already on the board whose net matches one
        of `patterns`, and every rectangle (x0, y0, x1, y1) in `areas` on every layer (an inductor's body: its
        field reaches the layers under it). Quiet nets then pay to come within NOISE_REACH of them."""
        reach = NOISE_REACH if reach is None else reach
        field = self._fields()
        chosen = [s[:3] for s in self.shapes if s[1] and any(fnmatch.fnmatchcase(s[1], p) for p in patterns)]
        if chosen:
            dist, _ = self.g.distance(None, reach=reach + 2 * self.pitch, shapes=chosen)
            for k, L in enumerate(self.layers):
                field[0, k] += (dist[L] < reach).astype(np.int16)
        for x0, y0, x1, y1 in areas:
            inside = (self.g.X >= x0 - reach) & (self.g.X <= x1 + reach) & (self.g.Y >= y0 - reach) & (self.g.Y <= y1 + reach)
            field[0] += inside[None].astype(np.int16)
        return len(chosen)

    def _viewers(self):
        """The kinds of net that read the occupancy maps, [(side, track width)], and the maps themselves (see __init__).
        Made once: every width a net has or can be narrowed to must be known by then (net_width, min_width)."""
        if self.sides is None:
            widths = sorted({round(w, 6) for w in [self.width, self.min_width, *self.net_width.values()]})
            self.sides = [(side, w) for side in self.side_names for w in widths]
            nl = len(self.layers)
            self.occ_track = np.zeros((len(self.sides), nl, self.ny, self.nx), np.int16)   # halos a new TRACK cell must stay out of
            self.occ_via = np.zeros((len(self.sides), nl, self.ny, self.nx), np.int16)     # halos a new VIA must stay out of
        return self.sides

    def side_no(self, net):
        """Which of the router's sets of occupancy maps this net reads: the number of its (side, width)."""
        key = (net, round(self.w(net), 6))
        if key not in self._side:
            self._side[key] = self._viewers().index((self.side(net), key[1]))
        return self._side[key]

    def _pieces(self, route, net):
        """A net's halos as windowed masks, worked out once per route and kept (route.halo): a list of
        (viewer's side, "track" or "via", layer, y0, x0, mask). Where a wider gap holds between this net and the nets
        of one side (pair_rule), that side's maps get wider halos; the other sides share the ordinary ones."""
        if route.halo is None:
            pieces = []
            for fine in ((False, True) if self.area is not None else (False,)):   # the cells outside the area, then those in it
                def part(cells):
                    return cells if self.area is None else [c for c in cells if bool(self.area["flat"][c]) == fine]
                by_radii = {}
                with (self._fine_rules() if fine else contextlib.nullcontext()):
                    for v, viewer in enumerate(self._viewers()):
                        by_radii.setdefault(self.radii(net, viewer), []).append(v)
                for (r_tt, r_tv, r_vt, r_vv), viewers in by_radii.items():
                    made = []
                    for k, all_cells in route.cells.items():
                        cells = part(all_cells)
                        if cells:
                            made.append(("track", k, *self._dilate(cells, r_tt)))
                            made.append(("via", k, *self._dilate(cells, r_tv)))
                            for depth in DEPTH:                 # counted again nearer the track: see DEPTH
                                made.append(("track", k, *self._dilate(cells, r_tt * depth)))
                    vias = part(route.vias)
                    if vias:
                        t, v = self._dilate(vias, r_vt), self._dilate(vias, r_vv)
                        for k in range(len(self.layers)):
                            made.append(("track", k, *t))
                            made.append(("via", k, *v))
                    pieces += [(viewer, *piece) for viewer in viewers for piece in made]
            kind = self.net_kind.get(net)
            if kind is not None and route.weight == 1:      # (a reservation marks no band)
                self._fields()
                band = NOISE_REACH / self.pitch
                which = 0 if kind == "noisy" else 1
                for k, cells in route.cells.items():
                    if cells:
                        pieces.append((which, "field", k, *self._dilate(cells, band)))
                if route.vias:
                    spot = self._dilate(route.vias, band)
                    pieces += [(which, "field", k, *spot) for k in range(len(self.layers))]
            route.halo = pieces
        return route.halo

    def _halo(self, route, net, sign):
        self._band(route, net, sign)
        sign *= route.weight
        for v, grid, k, y0, x0, mask in self._pieces(route, net):
            target = {"track": self.occ_track, "via": self.occ_via, "field": self.field}[grid][v, k, y0:y0 + mask.shape[0], x0:x0 + mask.shape[1]]
            np.add(target, sign, out=target, where=mask)

    def _disk_offsets(self, radius):
        """The (dx, dy) of every cell of a disc of this radius, for the C stamp."""
        if radius not in self._disks:
            d = disk(radius)
            r = d.shape[0] // 2
            ys, xs = np.nonzero(d)
            self._disks[radius] = np.ascontiguousarray(np.column_stack([xs - r, ys - r]), dtype=np.int32)
        return self._disks[radius]

    def _dilate(self, cells, radius):
        """(y0, x0, mask) of every grid point within `radius` cells of any of `cells`.

        Since 2026-12-09 a disc is pressed onto every cell (astar.c, stamp), which costs the cells times the disc,
        whatever the size of the window. Before, scipy grew the whole window (binary_dilation), and marking space
        was the largest single cost of a routing pass: 335 of 865 seconds."""
        idx = np.fromiter(cells, np.int64)
        ys, xs = idx // self.nx, idx % self.nx
        r = int(math.ceil(radius))
        y0, y1 = max(ys.min() - r, 0), min(ys.max() + r, self.ny - 1)
        x0, x1 = max(xs.min() - r, 0), min(xs.max() + r, self.nx - 1)
        if STAMP is None:
            mask = np.zeros((y1 - y0 + 1, x1 - x0 + 1), bool)
            mask[ys - y0, xs - x0] = True
            return y0, x0, ndimage.binary_dilation(mask, structure=disk(radius))
        mask = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
        points = np.ascontiguousarray(np.column_stack([xs - x0, ys - y0]), dtype=np.int32)
        offsets = self._disk_offsets(radius)
        STAMP(mask.ctypes, mask.shape[1], mask.shape[0], points.ctypes, len(points), offsets.ctypes, len(offsets))
        return y0, x0, mask.view(bool)

    def _others_at(self, route, net, grid, k, cells):
        """For each of `cells` on layer k: how many OTHER nets' halos cover it (this net's own taken away)."""
        idx = np.fromiter(cells, np.int64)
        ys, xs = idx // self.nx, idx % self.nx
        mine = self.side_no(net)
        count = (self.occ_track if grid == "track" else self.occ_via)[mine, k][ys, xs].astype(np.int32)
        for v, g, kk, y0, x0, mask in self._pieces(route, net):
            if v != mine or g != grid or kk != k:
                continue
            h, w = mask.shape
            inside = (ys >= y0) & (ys < y0 + h) & (xs >= x0) & (xs < x0 + w)
            count[inside] -= mask[ys[inside] - y0, xs[inside] - x0] * route.weight
        return idx, count

    def conflicts(self, net):
        """Cells of this net's centre line or vias that another net's halo covers."""
        route = self.routes[net]
        bad = []
        for k, cells in route.cells.items():
            if cells:
                idx, count = self._others_at(route, net, "track", k, cells)
                bad += [(k, int(c)) for c in idx[count > 0]]
        if route.vias:
            hit = np.zeros(len(route.vias), bool)
            for k in range(len(self.layers)):
                idx, count = self._others_at(route, net, "via", k, route.vias)
                hit |= count > 0
            bad += [(-1, int(c)) for c in idx[hit]]
            # Two vias of this net itself closer than the board allows two drilled holes (2026-12-06). Late in a crowded
            # run a net hopped from layer to layer every few cells to dodge others: 27 pairs of holes on one net, some
            # overlapping, which no factory drills. They count as a conflict, so the net is routed again.
            if self.hole_gap > 0 and len(route.vias) > 1:
                ys, xs = idx // self.nx, idx % self.nx
                need = (self.drill + self.hole_gap) / self.pitch       # centre to centre, in cells
                d2 = (xs[:, None] - xs[None, :]) ** 2 + (ys[:, None] - ys[None, :]) ** 2
                np.fill_diagonal(d2, np.iinfo(np.int64).max)
                bad += [(-1, int(c)) for c in idx[(d2 < need * need - 1e-6).any(1)]]
        return bad

    # ---------------------------------------------------------------- search
    def prices(self, net, present):
        """What this net pays, as the search needs it: (present, history's weight, via cost, a map of its own or None).

        net_yield (2026-12-09): how much of the price of shared and fought-over space this net pays, 1 unless set.
        A net that pays less holds its ground and the nets round it, which pay in full, move: PathFinder's way of
        letting the nets that matter most take the direct route (McMurchie and Ebeling 1995, section 3: the
        "criticality" of a connection scales the share of congestion in its cost).
        net_via_cost: this net's own price of a via, where a kind of net should change layer less (or may more).
        net_extra: the name of a map in extra_maps that multiplies this net's price cell by cell (quiet nets pay more
        beside and under noisy copper, for instance)."""
        y = self.net_yield.get(net, 1.0)
        extra = self.extra_maps.get(self.net_extra.get(net)) if self._pull is None else self._pull     # (see _pack)
        # While settling, history counts for nothing (2026-12-09). It records where the nets fought, which is the
        # narrow places; once the fight is over it only keeps tracks out of the very places a tight fit needs,
        # such as the row beside an opening's wall (cases.py, gap_4_of_3).
        return present * y, 0.0 if self._settling else y, self.net_via_cost.get(net, self.via_cost), extra

    def search(self, net, sources, goals, present, window=None):
        """Cheapest path from any source (layer, cell) to any goal. Each step costs its length x the layer's cost
        x (1 + history) x (1 + present x other nets' halos there); a via costs via_cost x the same, over all layers."""
        ok_t, ok_v = self.fixed_maps(net)
        ok_w = None
        if NECK and FAST is not None and self.w(net) > self.min_width + 1e-9:      # see NECK
            ok_w, (ok_t, _) = ok_t, self.fixed_maps(net, self.min_width)
        nx, ny, nl = self.nx, self.ny, len(self.layers)
        if window is None:
            pts = [c for _, c in sources] + [c for _, c in goals]      # (goals can be empty: a net whose only other copper is its plane)
            xs = [c % nx for c in pts]; ys = [c // nx for c in pts]
            m = int(self.reach.get(net, self.margin) / self.pitch)
            window = (max(min(xs) - m, 0), max(min(ys) - m, 0), min(max(xs) + m, nx - 1), min(max(ys) + m, ny - 1))
        i0, j0, i1, j1 = window
        w, h = i1 - i0 + 1, j1 - j0 + 1
        size = w * h
        if FAST is not None:
            return self._search_c(net, ok_t, ok_v, sources, goals, present, i0, j0, w, h, ok_w)
        if net in self.planes:
            raise RuntimeError("a net with a plane needs the search in C (astar.c): gcc was not found")
        present, hist, via_cost, extra = self.prices(net, present)
        mine = self.side_no(net)
        win = (slice(None), slice(j0, j1 + 1), slice(i0, i1 + 1))
        blocked = [(~ok_t[k, j0:j1 + 1, i0:i1 + 1]).ravel().tolist() for k in range(nl)]
        price = (1.0 + hist * self.history[win].astype(np.float64)) * (1.0 + present * self.occ_track[mine][win]) * self.penalty[win] \
            * np.array(self.layer_cost)[:, None, None]
        if extra is not None:
            price = price * extra[win]
        field = self._field_of(net)
        if field is not None:
            price = np.where(field[win] > 0, price * (1.0 + NOISE_PRICE), price)
        if self.hug > 0:
            clean = ok_t & (self.occ_track[mine] == 0)
            clean[:, [0, -1], :] = False
            clean[:, :, [0, -1]] = False
            open_ = ndimage.minimum_filter(clean, size=(1, 3, 3), mode="constant", cval=0)[win]
            price = np.where(open_, price * (1.0 + self.hug), price)
        price = [price[k].ravel().tolist() for k in range(nl)]
        vp = (1.0 + hist * self.history[win].mean(0).astype(np.float64)) * (1.0 + present * self.occ_via[mine][win].sum(0))
        via_price = np.where(ok_v[j0:j1 + 1, i0:i1 + 1], vp * via_cost, np.inf).ravel().tolist()

        def local(c):
            x, y = c % nx - i0, c // nx - j0
            return y * w + x if 0 <= x < w and 0 <= y < h else None

        goal = [set() for _ in range(nl)]
        for k, c in goals:
            q = local(c)
            if q is not None:
                goal[k].add(q)
        if not any(goal):
            return None
        not_goal = np.ones((h, w), bool)
        for k in range(nl):
            for q in goal[k]:
                not_goal[q // w, q % w] = False
        ahead = (ndimage.distance_transform_edt(not_goal) * min(self.layer_cost)).ravel().tolist()
        INF = float("inf")
        best = [[INF] * size for _ in range(nl)]
        came = [[-1] * size for _ in range(nl)]
        facing = [[8] * size for _ in range(nl)]
        heap = []
        for k, c in sources:
            q = local(c)
            if q is not None and best[k][q] > 0:
                best[k][q] = 0.0
                heap.append((ahead[q], 0.0, k, q))
        heapq.heapify(heap)
        moves = [(dx, dy, dy * w + dx, SQRT2 if dx and dy else 1.0) for dx, dy in DIRS]
        pop, push = heapq.heappop, heapq.heappush
        end = None
        began = time.time()
        while heap:
            _, cost, k, q = pop(heap)
            if cost > best[k][q]:
                continue
            if q in goal[k]:
                end = (k, q)
                break
            d = facing[k][q]
            x, y = q % w, q // w
            row_block, row_price, row_best, row_goal = blocked[k], price[k], best[k], goal[k]
            for nd in range(8):
                if d < 8:
                    turn = (nd - d) % 8
                    if turn > 4:
                        turn = 8 - turn
                    if turn > 2:
                        continue
                else:
                    turn = 0
                dx, dy, delta, length = moves[nd]
                jx, jy = x + dx, y + dy
                if jx < 0 or jy < 0 or jx >= w or jy >= h:
                    continue
                n = q + delta
                if row_block[n] and n not in row_goal:
                    continue
                new = cost + length * row_price[n] + TURN[turn]
                if new < row_best[n]:
                    row_best[n] = new
                    came[k][n] = k * size + q
                    facing[k][n] = nd
                    push(heap, (new + ahead[n], new, k, n))
            cv = via_price[q]
            if cv < INF:
                for m in range(nl):
                    if m != k and not blocked[m][q]:
                        new = cost + cv
                        if new < best[m][q]:
                            best[m][q] = new
                            came[m][q] = k * size + q
                            facing[m][q] = 8
                            push(heap, (new + ahead[q], new, m, q))
        self.clock["search"] += time.time() - began
        self.clock["searches"] += 1
        if end is None:
            return None
        path = []
        k, q = end
        while True:
            path.append((k, (q // w + j0) * nx + (q % w + i0)))
            back = came[k][q]
            if back < 0:
                break
            k, q = divmod(back, size)
        path.reverse()
        return path

    def _search_c(self, net, ok_t, ok_v, sources, goals, present, i0, j0, w, h, ok_w=None):
        """search() with its inner loop in astar.c: the same costs and moves, many times faster."""
        import ctypes
        nx, nl, size = self.nx, len(self.layers), w * h
        present, hist, via_cost, extra = self.prices(net, present)
        mine = self.side_no(net)
        field = self._field_of(net)
        if self.penalty.dtype != np.float32 or not self.penalty.flags.c_contiguous:
            self.penalty = np.ascontiguousarray(self.penalty, dtype=np.float32)

        def local(pairs):
            a = np.array(list(pairs), dtype=np.int64).reshape(-1, 2)
            x, y = a[:, 1] % nx - i0, a[:, 1] // nx - j0
            keep = (x >= 0) & (x < w) & (y >= 0) & (y < h)
            return a[keep, 0], (y * w + x)[keep]

        plane = self.planes.get(net)
        gk, gq = local(goals) if goals else (np.zeros(0, np.int64), np.zeros(0, np.int64))
        not_goal = np.ones(size, bool)
        not_goal[gq] = False
        if plane is not None:                                # a via over the plane is an end too: no distance left from there
            not_goal &= ~(plane[j0:j0 + h, i0:i0 + w].astype(bool) & ok_v[j0:j0 + h, i0:i0 + w]).ravel()
        if not_goal.all():
            return None
        goal = np.zeros((nl, size), np.uint8)
        goal[gk, gq] = 1
        ahead = np.ascontiguousarray(ndimage.distance_transform_edt(not_goal.reshape(h, w)) * min(self.layer_cost), dtype=np.float64)
        sk, sq = local(sources)
        src = np.ascontiguousarray(np.column_stack([sk, sq]), dtype=np.int32)
        out = np.empty(2 * (size * (nl + 1) * (2 if self._exact else 1) + 1), np.int32)     # (with exact bends a cell can be passed twice)
        steps = ctypes.c_long(0)
        began = time.time()
        n = FAST(nl, nx, self.ny, i0, j0, w, h, ok_t.ctypes, ok_v.ctypes, self.history.ctypes, self.penalty.ctypes,
                 extra.ctypes if extra is not None else None, self.occ_track[mine].ctypes, self.occ_via[mine].ctypes,
                 field.ctypes if field is not None else None, self._layer_cost.ctypes,
                 present, hist, via_cost, self.hug, NOISE_PRICE, ok_w.ctypes if ok_w is not None else None, NECK, int(self._exact),
                 plane.ctypes if plane is not None else None, PLANE_VIA, goal.ctypes, ahead.ctypes, src.ctypes, len(sq), TURN_C.ctypes, out.ctypes, len(out) // 2,
                 ctypes.byref(steps))
        self.clock["search"] += time.time() - began
        self.clock["searches"] += 1
        self.clock["steps"] += steps.value
        if n < 0:
            return None
        pairs = out[:2 * n].reshape(-1, 2)
        return [(int(k), int((q // w + j0) * nx + q % w + i0)) for k, q in pairs]

    # ---------------------------------------------------------------- one net
    def _terminals(self, net, pads):
        """[(item, its cells)] for a net's terminals; a pad's ways in do not change between rounds, so they are kept."""
        key = (net, self.w(net))
        if key not in self._terms:
            self._terms[key] = [(item, set(item)) if isinstance(item, (set, frozenset)) else (item, self.terminals(net, item))
                                for item in pads]
        return self._terms[key]

    def _centre(self, item, cells):
        if isinstance(item, (set, frozenset)):
            idx = np.fromiter((c for _, c in cells), np.int64)
            return float(self.g.xs[idx % self.nx].mean()), float(self.g.ys[idx // self.nx].mean())
        return bl.xy(item.GetPosition())

    def route_net(self, net, pads, present):
        """Join all of a net's terminals, nearest first, each to the copper already joined. Returns (route, failures).

        A terminal is a pad, or a ready-made set of (layer index, cell): copper the net already has (an "island" of
        pads, tracks, vias and copper areas already joined), every cell of which counts as reached."""
        route = Route()
        key = (net, self.w(net))
        terms = list(self._terminals(net, pads))
        stubs = self.stubs.get(net, {})

        def take(path, ends, sources=()):                                      # a found path becomes part of the route
            route.paths.append(path)
            if NECK and FAST is not None and self.w(net) > self.min_width + 1e-9:
                wide = self.fixed_maps(net)[0]
                route.thin.update((k, c) for k, c in path if not wide[k].ravel()[c] and (k, c) not in ends and (k, c) not in sources)
            for (k, c), (m, d) in zip(path, path[1:]):
                if m != k:
                    route.vias.add(c)
            for k, c in path:
                route.cells.setdefault(k, set()).add(c)
            for end in (path[0], path[-1]):
                if end in stubs:
                    route.cells.setdefault(end[0], set()).update(self._stub_cells(stubs[end]))

        for key_a, key_b in self.direct.get(net, ()):              # direct connections first: see direct
            where = {self._pad_key(item): i for i, (item, _) in enumerate(terms)}
            ia, ib = where.get(key_a), where.get(key_b)
            if ia is None or ib is None:
                continue
            path = self._direct_path(net, terms[ib][1], terms[ia][1], present)
            if path is None:
                if (net, key_a, key_b) not in self.not_direct:
                    self.not_direct.add((net, key_a, key_b))
                    self.log(f"not direct: {net}, {key_a[0]}.{key_a[1]} to {key_b[0]}.{key_b[1]}: no way within {DIRECT_ROOM} mm of the two pads on one layer; joined like any other")
                continue
            take(path, set(terms[ia][1]) | set(terms[ib][1]))
            unit = frozenset(set(terms[ia][1]) | set(terms[ib][1]) | set(path))
            terms[ia] = (unit, set(unit))
            del terms[ib]
        plane = self.planes.get(net)
        tree = set(terms[0][1])
        left = list(enumerate(terms))[1:]
        joined = {0}                                               # which terminals the tree holds so far
        if plane is not None:                                      # the plane is the copper it has: every terminal is to be joined
            tree, left, joined = set(), list(enumerate(terms)), set()
            for index, (item, cells) in list(left):                # ... but a drilled pin that stands in the plane is joined already,
                if isinstance(item, (set, frozenset)):             # and so is copper that has a via or such a pin in it
                    there = item in self._grounded
                else:
                    i, j = self._cell(*bl.xy(item.GetPosition()))
                    there = item.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and 0 <= i < self.nx and 0 <= j < self.ny and bool(plane[j, i])
                if there:
                    left.remove((index, (item, cells)))
                    tree |= cells
                    joined.add(index)
        failed = 0
        centres = [self._centre(item, cells) for item, cells in terms]
        nearest = [float("inf")] * len(terms)
        added = tree
        while left:
            cells = np.fromiter((c for _, c in added), np.int64)
            tx, ty = self.g.xs[cells % self.nx], self.g.ys[cells // self.nx]
            remaining = [item[0] for item in left]
            index = nearest_remaining(centres, nearest, remaining, tx, ty)
            _, (pad, sources) = left.pop(remaining.index(index))
            # No path at all means the fixed copper walls this terminal off from the ones joined so far. Other nets
            # are only a price, never a wall, so the answer is the same every round: it is remembered, and the
            # search (which has to flood the whole board to be sure) is not repeated. Until 2026-12-06 it was, twice
            # for every such connection in every round. What this takes for granted: that a track may not turn back
            # on itself does not decide whether a path exists.
            dead = (key, index, frozenset(joined))
            joined.add(index)
            path = None
            if dead not in self._dead:
                for _ in range(4):
                    path = self.search(net, sources, tree, present)
                    if path is None:                               # then the whole board
                        path = self.search(net, sources, tree, present, window=(0, 0, self.nx - 1, self.ny - 1))
                    if path is None or not self.gates or self._gates_sound(net, path):
                        break                                      # (else: barred from those gate cells, and again)
                if path is None:
                    self._dead.add(dead)
                    x, y = centres[index]
                    what = "copper already joined" if isinstance(pad, (set, frozenset)) else \
                        f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"
                    self.log(f"no path at all: {net}, at {self.w(net):.2f} mm wide, {what} at ({x:.1f}, {y:.1f})")
                    self.log(f"  why: {self.shut_in(net, sources, tree)}")
            if path is None:
                failed += 1
                added = sources
                tree |= sources                                    # carry on: later pads may still join each other
                continue
            if path[-1][0] == len(self.layers):                    # it ended on a via down to the net's plane
                route.plane_vias.add(path[-1][1])
                route.vias.add(path[-1][1])
                path = path[:-1]
            take(path, tree, sources)
            added = set(path) | sources
            tree |= added
        return route, failed

    @staticmethod
    def _pad_key(item):
        return None if isinstance(item, (set, frozenset)) else (item.GetParentFootprint().GetReference(), item.GetNumber())

    def set_direct(self, net, pad_a, pad_b):
        """This pair of pads of `net` is to be joined by the shortest track there is (see direct in __init__)."""
        self.direct.setdefault(net, []).append((self._pad_key(pad_a), self._pad_key(pad_b)))
        self.protect = set(self.protect) | {net}

    def _direct_path(self, net, sources, goals, present):
        cells = np.fromiter((c for _, c in list(sources) + list(goals)), np.int64)
        m = int(round(DIRECT_ROOM / self.pitch))
        window = (max(int((cells % self.nx).min()) - m, 0), max(int((cells // self.nx).min()) - m, 0),
                  min(int((cells % self.nx).max()) + m, self.nx - 1), min(int((cells // self.nx).max()) + m, self.ny - 1))
        plane, via = self.planes.pop(net, None), self.net_via_cost.get(net)
        self.net_via_cost[net] = 1e9
        try:
            for _ in range(4):
                path = self.search(net, sources, goals, present, window=window)
                if path is None or not self.gates or self._gates_sound(net, path):
                    break
        finally:
            if plane is not None:
                self.planes[net] = plane
            if via is None:
                del self.net_via_cost[net]
            else:
                self.net_via_cost[net] = via
        return None if path is None or len({k for k, _ in path}) > 1 else path

    def islands(self, net):
        """A net's copper as it stands on the board, grouped into pieces that are already joined ("islands"): pads,
        tracks, vias and copper areas that touch. Each island is one terminal for route_net: a pad on its own as the
        pad itself (so its ways in can be worked out), anything bigger as the set of grid cells its copper covers.
        Moved here from the board's own script on 2026-12-09, so that repair (below) and the small cases can use it.
        An island that holds a via or drilled pin standing in the net's plane is joined to the plane already."""

        items = []
        for fp in self.board.GetFootprints():
            for pad in fp.Pads():
                if pad.GetNetname() == net and pad.GetNumber():
                    items.append(("pad", pad))
        for t in self.board.GetTracks():
            if t.GetNetname() == net:
                items.append(("via" if t.GetClass() == "PCB_VIA" else "seg", t))
        for z in self.board.Zones():
            # (a free net's areas, ground's, flow round other copper when poured: whether one reaches a given pad is
            # not known here, so they join nothing)
            if z.GetNetname() == net and not z.GetIsRuleArea() and net not in self.g.free_nets:
                items.append(("zone", z))
        # Opt in after a zone refill. Same-net grid cells in a void
        # (e.g. clearance around the adjacent high-side gate) are not
        # valid landings. Cache per layer for the lifetime of islands().
        filled = {}
        if net in getattr(self, "filled_terminals", ()):
            for kind, z in items:
                if kind == "zone":
                    filled[id(z)] = {pcbnew.LayerName(l):z.GetFilledPolysList(l)
                                     for l in z.GetLayerSet().CuStack()}
        parent = list(range(len(items)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        def points(kind, item):                        # (x, y, layer name or None for every layer)
            if kind == "seg":
                L = pcbnew.LayerName(item.GetLayer())
                return [(*bl.xy(item.GetStart()), L), (*bl.xy(item.GetEnd()), L)]
            if kind == "via":
                return [(*bl.xy(item.GetPosition()), None, bl.mm(item.GetWidth(pcbnew.F_Cu)) / 2)]
            if kind == "pad":
                return [(*bl.xy(item.GetPosition()), None if item.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
                         else pcbnew.LayerName(item.GetLayerSet().CuStack()[0]))]
            return []

        def covers(kind, item, x, y, layer, reach=0.0):
            here = bl.pt(x, y)
            if kind == "pad":
                on = layer is None or item.GetAttribute() == pcbnew.PAD_ATTRIB_PTH or layer in {pcbnew.LayerName(l) for l in item.GetLayerSet().CuStack()}
                # reach: the asking via's radius. A via whose copper overlaps the pad's by 0.05 mm or more is joined to it
                # though its centre stands outside (2026-12-10, case repair_plane_via_beside_pad: it was not counted, and
                # the pad was given a second via, its hole drilled into the first's).
                return on and (item.HitTest(here) or (reach > 0.05 and item.HitTest(here, bl.MM(reach - 0.05))))
            if kind == "via":
                return math.hypot(*(a - b for a, b in zip(bl.xy(item.GetPosition()), (x, y)))) <= bl.mm(item.GetWidth(pcbnew.F_Cu)) / 2 + 1e-3
            if kind == "seg":
                if layer is not None and pcbnew.LayerName(item.GetLayer()) != layer:
                    return False
                return item.HitTest(here, bl.MM(0.001))
            if kind == "zone":
                if id(item) in filled:
                    return any(poly.Contains(here) for lid,poly in filled[id(item)].items()
                               if layer is None or layer==lid)
                layers = {pcbnew.LayerName(l) for l in item.GetLayerSet().CuStack()}
                return (layer is None or layer in layers) and item.Outline().Contains(here)
            return False

        for i, (ki, a) in enumerate(items):
            for x, y, layer, *reach in points(ki, a):
                for j, (kj, b) in enumerate(items):
                    if i != j and find(i) != find(j) and covers(kj, b, x, y, layer, *reach):
                        parent[find(i)] = find(j)
        groups = {}
        for i in range(len(items)):
            groups.setdefault(find(i), []).append(items[i])
        k_of = {L: k for k, L in enumerate(self.layers)}
        out = []
        for members in groups.values():
            if len(members) == 1 and members[0][0] == "pad":
                out.append(members[0][1])
                continue
            cells = set()
            for kind, item in members:
                if kind == "pad":
                    cells |= self.terminals(net, item)
                elif kind == "via":
                    i, j = self.g.cell(*bl.xy(item.GetPosition()))
                    cells |= {(k, j * self.nx + i) for k in range(len(self.layers))}
                elif kind == "seg":
                    k = k_of.get(pcbnew.LayerName(item.GetLayer()))
                    if k is not None:
                        (ax, ay), (bx, by) = bl.xy(item.GetStart()), bl.xy(item.GetEnd())
                        snaps = self.stubs.setdefault(net, {})
                        for c in self._stub_cells([(k, ax, ay), (k, bx, by)]):
                            cells.add((k, c))
                            # A grid point is up to 0.07 mm off the track's centre line. A route ending there touches
                            # the track, but later steps (tidy_tracks) look for ends that meet exactly; so the route is
                            # finished with a tiny piece to the nearest point ON the line, as a pad's stub is.
                            qx, qy = float(self.g.xs[c % self.nx]), float(self.g.ys[c // self.nx])
                            vx, vy = bx - ax, by - ay
                            t = max(0.0, min(1.0, ((qx - ax) * vx + (qy - ay) * vy) / (vx * vx + vy * vy))) if vx or vy else 0.0
                            snaps.setdefault((k, c), [(k, ax + t * vx, ay + t * vy), (k, qx, qy)])
                elif kind == "zone":
                    box = item.GetBoundingBox()
                    i0, j0 = self.g.cell(bl.mm(box.GetLeft()), bl.mm(box.GetTop()))
                    i1, j1 = self.g.cell(bl.mm(box.GetRight()), bl.mm(box.GetBottom()))
                    i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, self.nx - 1), min(j1, self.ny - 1)
                    for l in item.GetLayerSet().CuStack():
                        name = pcbnew.LayerName(l)
                        k = k_of.get(name)
                        if k is None:
                            continue
                        outline = filled[id(item)][name] if id(item) in filled else item.Outline()
                        cells.update((k,j*self.nx+i) for j in range(j0,j1+1) for i in range(i0,i1+1)
                                     if outline.Contains(bl.pt(float(self.g.xs[i]), float(self.g.ys[j]))))
            if cells:
                out.append(frozenset(cells))
                plane = getattr(self, "_plane_whole", {}).get(net, self.planes.get(net))    # a via or drilled pin of it that stands in the net's plane: joined already
                for kind, item in members:
                    if plane is not None and (kind == "via" or (kind == "pad" and item.GetAttribute() == pcbnew.PAD_ATTRIB_PTH)):
                        i, j = self.g.cell(*bl.xy(item.GetPosition()))
                        if 0 <= i < self.nx and 0 <= j < self.ny and plane[j, i]:
                            self._grounded.add(out[-1])
        return out


    def set_plane(self, net, where):
        """Say where `net` has a plane on an inner layer: a map of the grid, or rectangles [(x0, y0, x1, y1), ...]
        in mm. Kept `inset` (0.5 mm) in from a rectangle's edge, where a via's hole would still be whole copper."""
        if isinstance(where, np.ndarray):
            mask = np.ascontiguousarray(where, dtype=np.uint8).copy()
        else:
            mask = np.zeros((self.ny, self.nx), np.uint8)
            for x0, y0, x1, y1 in where:
                mask[(self.g.X >= x0 + 0.5) & (self.g.X <= x1 - 0.5) & (self.g.Y >= y0 + 0.5) & (self.g.Y <= y1 - 0.5)] = 1
        # Not in a pad that is soldered: an open via there draws the solder down its hole and leaves the joint short
        # of it. So a plane via stands clear of every surface pad of its own net by the via's own radius (the two
        # coppers then just touch). A person does the same ("via beside the pad"). Not applied to drilled pins.
        # (the plane itself, before that cut: islands asks it whether a via that is ALREADY there stands in the plane.
        # 2026-12-10, case repair_plane_via_beside_pad: a via at a pad's edge read as "not in its plane".)
        if not hasattr(self, "_plane_whole"):
            self._plane_whole = {}
        self._plane_whole[net] = mask.copy()
        if VIA_OFF_PAD:
            r = self.via / 2
            for fp in self.board.GetFootprints():
                for pad in fp.Pads():
                    if pad.GetNetname() == net and pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
                        box = pad.GetBoundingBox()
                        mask[(self.g.X > bl.mm(box.GetLeft()) - r + 1e-6) & (self.g.X < bl.mm(box.GetRight()) + r - 1e-6) &
                             (self.g.Y > bl.mm(box.GetTop()) - r + 1e-6) & (self.g.Y < bl.mm(box.GetBottom()) + r - 1e-6)] = 0
        self.planes[net] = mask

    def _gates_sound(self, net, path):
        """True if every piece of this path that touches a gate cell clears the fixed copper where it is really laid.
        A gate is proved for a track that runs its whole length and joins the grid straight on at each end; a path
        that comes into one slantwise, or part of the way along, is checked here. If a piece fails, the net is
        barred from the gate cells of this path (its map is made again without them) and False is returned."""
        gates = self._gates(net)
        used = [(k, c) for k, c in path if (k, c) in gates]
        if not used:
            return True
        for (k, a), (m, b) in zip(path, path[1:]):
            if k == m and ((k, a) in gates or (k, b) in gates) and not self.segment_clear(net, k, self.place(net, k, a), self.place(net, k, b)):
                key = (net, self.w(net))
                self._barred.setdefault(key, set()).update(used)
                self.fixed.pop(key, None)
                return False
        return True

    def shut_in(self, net, sources, tree):
        """Why a terminal has no path: one sentence for the log (2026-12-09).

        The free board the terminal stands in (every cell a track of this net may stand on, joined to the terminal
        through neighbouring cells, and through a via where one may stand) is measured, on whichever side of the
        break is smaller, and the fixed copper along its rim is counted by net: those nets are what shut it in.
        Before this the log said only that there was no path; finding out that two earlier passes' tracks lay across
        the ends of the FPGA's fan-out took an afternoon's analysis by hand.
        Not covered: a path that exists only for a track allowed to double back (the search does not allow one)."""
        ok_t, ok_v = self.fixed_maps(net)
        ok_t = ok_t.copy()
        for k, c in list(sources) + list(tree):
            ok_t[k].reshape(-1)[c] = True                        # the search may always stand on a terminal
        nl = len(self.layers)
        eight = np.ones((3, 3), bool)
        labels, count = [], 0
        for k in range(nl):
            lab, n = ndimage.label(ok_t[k], structure=eight)
            lab[lab > 0] += count
            count += n
            labels.append(lab)
        parent = np.arange(count + 1)

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for k in range(1, nl):
            both = ok_v & ok_t[0] & ok_t[k]
            for a, b in np.unique(np.column_stack([labels[0][both], labels[k][both]]), axis=0):
                ra, rb = find(int(a)), find(int(b))
                if ra != rb:
                    parent[ra] = rb
        root = np.array([find(i) for i in range(count + 1)])
        regions = []
        for cells in (sources, tree):
            roots = {int(root[labels[k].reshape(-1)[c]]) for k, c in cells}
            regions.append([(root[labels[k]] == 0) | ~np.isin(root[labels[k]], list(roots)) | (labels[k] == 0) for k in range(nl)])
        regions = [[~r for r in region] for region in regions]
        if any((a & b).any() for a, b in zip(*regions)):
            return "its free board joins the rest; only a track that doubles back could make the connection"
        region = min(regions, key=lambda r: sum(int(m.sum()) for m in r))
        flat = np.zeros((self.ny, self.nx), bool)
        for m in region:
            flat |= m
        area = sum(int(m.sum()) for m in region) * self.pitch ** 2
        via_fits = bool((flat & ok_v & np.logical_and.reduce(ok_t, axis=0)).any())
        ring = ndimage.binary_dilation(flat, structure=eight, iterations=2) & ~flat
        ry, rx = np.nonzero(ring)
        tally = {}
        if len(ry):
            pick = np.linspace(0, len(ry) - 1, min(200, len(ry))).astype(int)
            X, Y = self.g.xs[rx[pick]], self.g.ys[ry[pick]]
            best, who = np.full(len(pick), 0.0), [None] * len(pick)
            x_lo, x_hi, y_lo, y_hi = X.min() - 2, X.max() + 2, Y.min() - 2, Y.max() + 2
            half = self.w(net) / 2 + self.slack
            for layers, other, shape, kind, value in self.shapes:
                if (other == net and net) or not any(L in layers for L in self.layers):
                    continue
                if shape[0] == "circle":
                    if not (x_lo - shape[3] < shape[1] < x_hi + shape[3] and y_lo - shape[3] < shape[2] < y_hi + shape[3]):
                        continue
                    d = np.hypot(X - shape[1], Y - shape[2]) - shape[3]
                elif shape[0] == "seg":
                    _, ax, ay, bx, by, r = shape
                    if max(ax, bx) < x_lo or min(ax, bx) > x_hi or max(ay, by) < y_lo or min(ay, by) > y_hi:
                        continue
                    vx, vy = bx - ax, by - ay
                    t = np.clip(((X - ax) * vx + (Y - ay) * vy) / max(vx * vx + vy * vy, 1e-12), 0, 1)
                    d = np.hypot(X - (ax + t * vx), Y - (ay + t * vy)) - r
                else:
                    _, ax, ay, bx, by = shape
                    if bx < x_lo or ax > x_hi or by < y_lo or ay > y_hi:
                        continue
                    d = np.hypot(np.maximum(np.maximum(ax - X, X - bx), 0), np.maximum(np.maximum(ay - Y, Y - by), 0))
                margin = d - (self.gap(net, kind, value) + half)
                what = {"abs": "a pad's bared copper", "hole": "a hole"}.get(kind, "a track" if shape[0] == "seg" else "a pad or via")
                for i in np.nonzero(margin < best)[0]:
                    best[i], who[i] = margin[i], f"{what} of {other or 'no net'}"
            for name in who:
                name = name or "a copper area, a blocked rectangle or the board's edge"
                tally[name] = tally.get(name, 0) + 1
        rim = ", ".join(f"{name} ({n * 100 // max(sum(tally.values()), 1)} %)" for name, n in sorted(tally.items(), key=lambda kv: -kv[1])[:4])
        return (f"shut in on {area:.2f} mm2 of free board, {'with' if via_fits else 'without'} room for a via; "
                f"along its rim: {rim or 'nothing found'}")

    # ---------------------------------------------------------------- all nets, negotiated
    def freedom(self, net, pads, reach=2.0):
        """How much free board the most hemmed-in terminal of a net has: the number of cells, over all layers, that a
        track of this net may stand on within `reach` mm of the terminal's middle. The smallest over its terminals."""
        ok_t, _ = self.fixed_maps(net)
        r = int(round(reach / self.pitch))
        least = None
        for item, cells in self._terminals(net, pads):
            i, j = self.g.cell(*self._centre(item, cells))
            free = int(ok_t[:, max(j - r, 0):j + r + 1, max(i - r, 0):i + r + 1].sum())
            least = free if least is None else min(least, free)
        return least or 0

    def reserve(self, net, pads):
        """A stand-in route for a net not yet routed: the cells of its small terminals, marked RESERVE times over
        (2026-12-09). Until the net's turn comes in the first round, other nets pay to run through the space just
        outside its pads and the ends of its fan-out tracks, as they will once it is routed. A terminal of more than
        RESERVE_CELLS cells (a copper area) is left out: its edge is long, and room along it is not scarce."""
        route = Route()
        route.weight = RESERVE
        for item, cells in self._terminals(net, pads):
            if len(cells) <= RESERVE_CELLS:
                for k, c in cells:
                    route.cells.setdefault(k, set()).add(c)
        return route if route.cells else None

    def run(self, nets, rounds=30, present=PRESENT_START, present_growth=1.6, history_step=1.0, time_limit=None, reroute="clashing",
            patience=None, history_growth=HISTORY_GROWTH, order="hemmed", pack=True):
        """nets: {name: [pads]}. Returns a dict of results.

        patience: stop when the number of nets in conflict has not fallen below its lowest so far for this many
        rounds (None: never stop for that). What is then still in conflict goes to settle().

        reroute: which nets are torn up after a round with conflicts. "clashing": only those in conflict.
        "near": those, and every net whose copper comes within a few millimetres of a conflict, so that a net that
        is merely in the way also moves. "all": every net, as in PathFinder itself.

        order: which nets go first in the first round. "hemmed": those whose terminals have the least free board
        round them (freedom), so the tightest get first pick; "span": the shortest, as until 2026-12-09.

        pack: order-first packing (_pack) during the run as well as at its end; see _pack_round.

        history_growth: each round, what a fought-over cell gains is this many times what it gained the round
        before (1: the same every round, as until 2026-12-09). See HISTORY_GROWTH."""
        began = time.time()
        if order == "hemmed":
            free = {n: self.freedom(n, nets[n]) for n in nets}
            order = sorted(nets, key=lambda n: (free[n], self._span(nets[n]), n))
        else:
            order = sorted(nets, key=lambda n: self._span(nets[n]))
        for net in order:                                   # every waiting net claims the space at its terminals
            held = self.reserve(net, nets[net]) if net not in self.routes else None
            if held is not None:
                self.routes[net] = held
                self._halo(held, net, +1)
        todo = list(order)
        failed = {}
        fewest, since, packed, pack_time = None, 0, -PACK_EVERY, 0.0
        capped = {}
        step = history_step
        for rnd in range(rounds):
            for net in todo:
                t0 = time.time()
                if net in self.routes:
                    self._halo(self.routes[net], net, -1)
                t1 = time.time()
                route, bad = self.route_net(net, nets[net], present)
                t2 = time.time()
                self.routes[net] = route
                failed[net] = bad
                self._halo(route, net, +1)
                self.clock["halo"] += (t1 - t0) + (time.time() - t2)
                self.clock["route"] += t2 - t1
                if t2 - t1 > 5.:
                    self.log(f"long search: {net} {len(nets[net])} pieces, {t2-t1:.1f} s")
            t0 = time.time()
            clashes = {net: self.conflicts(net) for net in self.routes}
            self.clock["conflicts"] += time.time() - t0
            clashing = [n for n, c in clashes.items() if c]
            # Narrower tracks for a net with no path at all, and, from round 8 on, for a net still in conflict.
            over = [n for n in self.routes if n in self.net_via_cap and len(self.routes[n].vias) > self.net_via_cap[n]
                    and capped.get(n, 0) < VIA_CAP_TRIES and not failed.get(n)]
            for n in over:                                   # too many vias: this net's own via price goes up, and it goes again
                capped[n] = capped.get(n, 0) + 1
                self.net_via_cost[n] = self.net_via_cost.get(n, self.via_cost) * VIA_CAP_STEP
            stuck = set(clashing) if rnd >= 7 else set()
            narrow = [n for n in self.routes if (failed.get(n) or n in stuck) and self.w(n) > self.min_width]
            for n in narrow:
                self.net_width[n] = self.min_width
                # (its escape stubs stay: one that clears at the wider width clears at the narrower one too)
            self.log(f"round {rnd + 1}: {len(todo)} routed, {len(clashing)} nets in conflict, "
                     f"{sum(failed.values())} connections with no path at all, present {present:.2f}, {time.time() - began:.1f} s")
            c = self.clock
            self.log(f"time so far: routing the nets {c['route']:.1f} s; making {c['maps made']} maps of fixed copper ({c['maps by card']} on the graphics card) {c['fixed']:.1f} s "
                     f"(some before round 1), unpacking kept ones {c['unpack']:.1f} s, {c['searches']} searches {c['search']:.1f} s "
                     f"({c['steps'] / max(c['searches'], 1):.0f} steps each), marking space {c['halo']:.1f} s, looking for conflicts {c['conflicts']:.1f} s")
            if fewest is None or len(clashing) < fewest:
                fewest, since = len(clashing), 0
            else:
                since += 1
            if clashing and pack and since >= PACK_AFTER and rnd + 1 >= PACK_FROM and rnd - packed >= PACK_EVERY \
                    and pack_time <= max(PACK_SHARE * (time.time() - began), PACK_FREE):
                packed = rnd
                t0 = time.time()
                undone = self.pack_undone
                put = self._pack_round(nets, clashing, failed)
                undone = self.pack_undone - undone
                pack_time += time.time() - t0
                if put:
                    clashes = {net: self.conflicts(net) for net in self.routes}
                    clashing = [n for n, c in clashes.items() if c]
                    if len(clashing) < fewest:
                        fewest, since = len(clashing), 0
                self.log(f"packing in round {rnd + 1}: {len(put)} nets put in clear ({', '.join(put) or 'none'}), "
                         f"{len(clashing)} still in conflict, {time.time() - t0:.1f} s"
                         + (f"; {undone} more were put in and taken out again: not clear once the rest went back" if undone else ""))
            if not clashing and not narrow and not over:
                break
            if patience and since >= patience and not narrow:
                self.log(f"stopping: no fewer than {fewest} nets in conflict for {since} rounds")
                break
            for net in clashing:
                for k, c in clashes[net]:
                    for kk in (range(len(self.layers)) if k < 0 else [k]):
                        self.history[kk].ravel()[c] += step
                self.reach[net] = min(2 * self.reach.get(net, self.margin), max(REACH_MAX, self.margin))
            np.minimum(self.history, HISTORY_MAX, out=self.history)
            step *= history_growth
            present = min(present * present_growth, PRESENT_MAX)
            movers = clashing
            if reroute == "all":
                movers = list(order)
            elif reroute == "near":
                spots = np.zeros((self.ny, self.nx), bool)
                for net in clashing:
                    for k, c in clashes[net]:
                        spots.ravel()[c] = True
                spots = ndimage.binary_dilation(spots, structure=disk(3.0 / self.pitch)) if spots.any() else spots
                flat = spots.ravel()
                movers = [n for n in order if n in clashing or any(flat[c] for cells in self.routes[n].cells.values() for c in cells)]
            if history_growth != 1.0:
                # A different order every round (2026-12-09), always the same for the same round, so a run can be
                # repeated: with one fixed order, two nets that want one gap took it in turn, round after round.
                shuffle = np.random.default_rng(rnd).permutation(len(movers))
                movers = [movers[i] for i in shuffle]
            todo = list(dict.fromkeys(narrow + movers + over))
            if time_limit and time.time() - began > time_limit:
                break
        in_conflict = [n for n in self.routes if self.conflicts(n)]
        for net in in_conflict:                              # where, for whoever reads the log: one line per net and layer
            spots = {}
            for k, c in self.conflicts(net):
                spots.setdefault(k, []).append(c)
            for k, cells in sorted(spots.items()):
                idx = np.fromiter(cells, np.int64)
                xs, ys = self.g.xs[idx % self.nx], self.g.ys[idx // self.nx]
                self.log(f"in conflict at the end: {net}, {'a via' if k < 0 else self.layers[k]}, {len(cells)} cells, "
                         f"x {xs.min():.1f} to {xs.max():.1f}, y {ys.min():.1f} to {ys.max():.1f}")
        self._settling = True
        try:
            dropped = self.settle(nets, in_conflict, failed)
        finally:
            self._settling = False
        return {"rounds": rnd + 1, "clashing": dropped, "in_conflict": in_conflict, "no_path": sum(failed.values()),
                "seconds": time.time() - began}

    def _pack_round(self, nets, clashing, failed):
        """Packing in the middle of a negotiation (2026-12-09, the owner's request). Returns the nets it put in
        clear. The nets in conflict are taken up, worst first, until nothing is in conflict (as settle does);
        each is then offered its place back by _push_in and, failing that, by _pack. One that cannot be placed
        goes back exactly as it was, still in conflict, and the negotiation carries on with it.
        A net put in is kept only if, with every net back in place, it is clear and has put no other net in
        conflict (see KEEPING ITS WORD below).
        Why here and not only at the end: a tight place that packing can solve otherwise costs every round until
        patience runs out, and the nets round it keep being pushed elsewhere to no purpose."""
        self._settling = True
        try:
            off = []
            live = {n: len(self.conflicts(n)) for n in clashing}
            while any(live.values()):
                worst = max((n for n in live if live[n]), key=lambda n: (n not in self.protect, live[n], n))
                self._halo(self.routes[worst], worst, -1)
                off.append(worst)
                del live[worst]
                live = {n: len(self.conflicts(n)) for n in live}
            kept = [n for n in self.routes if n not in off]
            put, back, changes = [], [], []
            # KEEPING ITS WORD (2026-12-09). A net was put in while the nets still to be tried, and those that then
            # went back, were off the board: nothing kept it, or the neighbours moved for it, out of the room they go
            # back to. So a net "put in clear" could be in conflict again the moment the rest went back, and a net
            # that had been clear could be in conflict for the first time (cases.py, packing_keeps_its_word_10_of_7
            # and _5_of_4; on the channel board 10 of 13 nets put in were in conflict again and 6 clear nets were
            # put in conflict, and each packing was followed by 12 to 27 MORE nets in conflict in the next round;
            # README.md, "A packing during the run keeps its word").
            # Now each net put in is looked at with every net that is still off laid back where it was. If the
            # newcomer, or a net put in before it, is then in conflict, or any net that was clear before the packing,
            # the newcomer is taken out again with all it moved, and goes back as it was.
            # What it costs: a net is refused for crossing the old place of one that is itself put in later.
            before = set(clashing)
            order = sorted(off, key=lambda n: (n not in self.protect, self._span(nets[n])))
            for net in order:
                if failed.get(net):
                    back.append(net)                         # (a net with no path is not this step's business)
                    continue
                was = dict(self.routes)
                if not (self._push_in(nets, net, kept, failed) or self._pack(nets, net, kept, failed)):
                    back.append(net)
                    continue
                rest = [n for n in off if n != net and n not in put]
                for n in rest:
                    self._halo(self.routes[n], n, +1)
                now = {n for n in self.routes if self.conflicts(n)}
                for n in rest:
                    self._halo(self.routes[n], n, -1)
                if (now - before) or (now & (set(put) | {net})):
                    for n, old in was.items():               # as it was: the newcomer off, what it moved back
                        if self.routes[n] is not old:
                            self._halo(self.routes[n], n, -1)
                            self.routes[n] = old
                            if n != net:
                                self._halo(old, n, +1)
                    back.append(net)
                    self.pack_undone += 1
                else:
                    kept.append(net)
                    put.append(net)
                    changes.append({n: old for n, old in was.items() if self.routes[n] is not old})
            for net in back:
                self._halo(self.routes[net], net, +1)
            # ... and once more with every net back, in case the above let something through: then the last put in
            # is taken out, last first, until nothing is worse than before the packing.
            while put:
                now = {n for n in self.routes if self.conflicts(n)}
                if not (now - before) and not (now & set(put)):
                    break
                put.pop()
                for n, old in changes.pop().items():
                    self._halo(self.routes[n], n, -1)
                    self.routes[n] = old
                    self._halo(old, n, +1)
                self.pack_undone += 1
            return put
        finally:
            self._settling = False

    def settle(self, nets, in_conflict, failed):
        """Decide which nets are left off the board when a run ends with conflicts. Returns that list.

        Until 2026-12-06 every net with a conflict was left off. But a conflict takes two: with one of the pair
        gone, the other is clear. So:
        1. Take off the net with the most cells in conflict, look again, and repeat until none is left in conflict.
           A net in self.protect is taken off only when no other net is in conflict any more (2026-12-09): where a
           protected net and an ordinary one want the same room, the ordinary one goes.
        2. Give each net taken off one more try, protected nets first and then shortest first, with every other
           net's copper priced out of reach. It stays only if it found every connection and neither it nor any
           other net is then in conflict.
        What is left off is unconnected, never shorted: the test is the same `conflicts` as before.
        """
        dropped = []
        live = {n: len(self.conflicts(n)) for n in in_conflict}
        while any(live.values()):
            worst = max((n for n in live if live[n]), key=lambda n: (n not in self.protect, live[n], n))
            self._halo(self.routes[worst], worst, -1)
            dropped.append(worst)
            del live[worst]
            live = {n: len(self.conflicts(n)) for n in live}
        self.log(f"settling: {len(in_conflict)} nets in conflict, {len(dropped)} taken off to clear them"
                 + (f", {sum(n in self.protect for n in dropped)} of them protected" if self.protect else ""))
        kept = [n for n in self.routes if n not in dropped]
        for net in sorted(dropped, key=lambda n: (n not in self.protect, self._span(nets[n]))):
            if self._push_in(nets, net, kept, failed) or self._pack(nets, net, kept, failed):
                failed[net] = 0
                kept.append(net)
                dropped.remove(net)
        self.log(f"settling: {len(dropped)} nets left off after one more try each"
                 + (f", {sum(n in self.protect for n in dropped)} of them protected" if self.protect else ""))
        # 3. A protected net still off takes the room of the unprotected nets in its way (2026-12-09): they come
        #    off, it goes in, and each of them gets its try at being put back. On the whole board a run had ended
        #    with INL_A, a gate signal, left off and eight ordinary nets kept.
        for net in [n for n in dropped if n in self.protect]:
            route, bad = self.route_net(net, nets[net], 1e6)
            if bad:
                continue
            old, self.routes[net] = self.routes[net], route
            self._halo(route, net, +1)
            out = [n for n in kept if n not in self.protect and self.conflicts(n)]
            for n in out:
                self._halo(self.routes[n], n, -1)
            if self.conflicts(net) or any(self.conflicts(n) for n in kept if n not in out):
                for n in out:                                # what is in its way is protected too: as it was
                    self._halo(self.routes[n], n, +1)
                self._halo(route, net, -1)
                self.routes[net] = old
                continue
            failed[net] = 0
            kept[:] = [n for n in kept if n not in out] + [net]
            dropped.remove(net)
            self.log(f"settling: {net} is protected and was put in, in place of {', '.join(out) or 'nothing'}")
            for n in out:
                if self._push_in(nets, n, kept, failed) or self._pack(nets, n, kept, failed):
                    failed[n] = 0
                    kept.append(n)
                else:
                    dropped.append(n)
        if self.tidy_sweeps:
            self.tidy(nets, kept, failed, sweeps=self.tidy_sweeps)
        for net in dropped:
            self.log(f"left off: {net}: {self.blockers(nets, net, kept)}")
        return dropped

    def _size(self, route):
        """A route's length in grid steps, a slanting step 1.414, and each via as its price. (Counting cells will
        not do: a slanting step is one cell and 1.4 steps long, so a straight way and a dog-leg count the same.)"""
        steps = 0.0
        for path in route.paths:
            last = None
            for (k, a), (m, b) in zip(path, path[1:]):
                if k != m:
                    last = None
                    continue
                way = (int(np.sign(b // self.nx - a // self.nx)), int(np.sign(b % self.nx - a % self.nx)))
                steps += SQRT2 if (way[0] and way[1]) else 1.0
                if last is not None and way != last:         # a bend, at the search's own price (TURN)
                    steps += TURN[2] if last[0] * way[0] + last[1] * way[1] <= 0 else TURN[1]
                last = way
        return steps + self.via_cost * len(route.vias)

    def tidy(self, nets, kept, failed, sweeps=3):
        """The clean-up a person does when the board is routed (2026-12-09): each net in turn is taken up and laid
        again by the cheapest way, with every other net where it is and no price for the fights that are over.
        The new way is kept if it is clear and makes as many connections. A net pushed out of the way in round 5
        by a neighbour that later moved elsewhere otherwise keeps its detour for good, since only nets in conflict
        are ever routed again: one of seven tracks through an opening came out 28 mm long where 14 does
        (cases.py, gap_7_of_7). Worst detour first; repeated while it gains, three sweeps at most.
        Not covered: two nets that would both be shorter if they moved together."""
        size = self._size
        began, gained = time.time(), 0
        self._exact = True                                   # bends priced exactly: a stray step of one grid point goes
        try:
            gained = self._tidy_sweeps(nets, kept, failed, sweeps)
        finally:
            self._exact = False
        self.log(f"tidying: {gained * self.pitch:.1f} mm of track and bends saved, {time.time() - began:.1f} s")

    def _tidy_sweeps(self, nets, kept, failed, sweeps):
        size, gained = self._size, 0
        for sweep in range(sweeps):
            moved = 0
            for n in sorted(kept, key=lambda n: -size(self.routes[n]) / max(self._span(nets[n]), 1.0)):
                was = self.routes[n]
                if not was.paths:
                    continue
                self._halo(was, n, -1)
                new, bad = self.route_net(n, nets[n], 1e6)
                self.routes[n] = new
                self._halo(new, n, +1)
                if bad > failed.get(n, 0) or size(new) >= size(was) - 0.01 or self.conflicts(n):
                    self._halo(new, n, -1)
                    self.routes[n] = was
                    self._halo(was, n, +1)
                else:
                    moved += 1
                    gained += size(was) - size(new)
            # A long way round that only moving the neighbours too can mend. Tried once for a net, in the first
            # sweep, and with the quick search: on 16 nets that all cross it was 49 of a run's 50 seconds otherwise.
            for n in (list(kept) if sweep == 0 else []):
                was = self.routes[n]
                if not was.paths or was.vias or size(was) * self.pitch < TIDY_DETOUR * max(self._span(nets[n]), 1.0):
                    continue
                self._exact = False
                total = lambda: sum(size(self.routes[k]) for k in kept)
                before = total()
                self._halo(was, n, -1)
                if self._pack(nets, n, [k for k in kept if k != n], failed, shorter=True):
                    moved += 1
                    gained += before - total()
                else:
                    self._halo(was, n, +1)
                self._exact = True
            if not moved:
                break
        return gained

    def blockers(self, nets, net, kept, names=False):
        """Why a net was left off, for the log: where its cheapest way, with every other net in place, still runs
        through another net's space, and whose. The place to start when cutting the failure down to a small case.
        names: only the set of nets in whose space it runs."""
        route, bad = self.route_net(net, nets[net], 1e6)
        if bad:
            return set() if names else f"{bad} of its connections have no path at all"
        old, self.routes[net] = self.routes[net], route
        self._halo(route, net, +1)
        spots = self.conflicts(net)
        self._halo(route, net, -1)
        self.routes[net] = old
        if not spots:
            return set() if names else "it fits now, with the nets put back after it out of the way: a later net took its room"
        mine = self.side_no(net)
        out, everyone = [], set()
        for layer in sorted({k for k, _ in spots}):
            idx = np.fromiter((c for k, c in spots if k == layer), np.int64)
            ys, xs = idx // self.nx, idx % self.nx
            who = []
            for other in kept:
                for v, grid, k, y0, x0, mask in self._pieces(self.routes[other], other):
                    if v != mine or grid != ("via" if layer < 0 else "track") or (layer >= 0 and k != layer):
                        continue
                    inside = (ys >= y0) & (ys < y0 + mask.shape[0]) & (xs >= x0) & (xs < x0 + mask.shape[1])
                    if inside.any() and mask[ys[inside] - y0, xs[inside] - x0].any():
                        who.append(other)
                        everyone.add(other)
                        break
            out.append(f"{'a via' if layer < 0 else self.layers[layer]}, {len(idx)} cells, x {self.g.xs[xs.min()]:.1f} to {self.g.xs[xs.max()]:.1f}, "
                       f"y {self.g.ys[ys.min()]:.1f} to {self.g.ys[ys.max()]:.1f}, in the space of {', '.join(sorted(set(who))) or 'nobody found'}")
        return everyone if names else "its cheapest way crosses " + "; ".join(out)

    def _push_in(self, nets, net, kept, failed, tries=PUSH_TRIES):
        """Put back a net that was taken off, moving its neighbours if that is what it takes. True if it is in, with
        every connection made and no net in conflict; otherwise everything is as it was.

        Until 2026-12-09 the net had one try, with every other net where it lay. But the nets that stayed lie where
        the fight left them, not where they leave most room: three tracks through an opening that takes four, spaced
        so that no fourth fits (cases.py, gap_6_of_4). Now any net the newcomer clashes with is routed again as
        well, with the newcomer in place, a few times over."""
        price = 1e6
        before = {net: self.routes[net]}
        route, bad = self.route_net(net, nets[net], price)
        self.routes[net] = route
        self._halo(route, net, +1)
        ok = not bad
        return self._push_rounds(nets, net, kept, failed, tries, price, before, ok)

    def _pack(self, nets, net, kept, failed, shorter=False):
        """Put back a net by packing its neighbourhood afresh (2026-12-09). True if it is in, with every connection
        made and no net in conflict; otherwise everything is as it was.

        Two things a person does that the negotiation does not:
        ORDER FIRST. Nets that pass a narrow place side by side must pass it in the order their pads stand in, or
        they cross. The fight can leave two of them the wrong way round, and on one layer no single net's move
        puts that right (cases.py, river). So the nets are sorted by where their pads are, across the direction
        of the pull, before any is laid.
        THEN COMPACT. A net that is legally clear has no reason to move, though it stands a grid step off the wall
        and so leaves no room for one more (cases.py, gap_4_of_3). So each net is laid with a price that rises
        away from one side: the first goes to that side as far as it can, the next against it, and so on.
        The four sides are tried in turn; the first that gets every net in is kept.

        What it costs: nets laid this way lean to one side instead of taking the straightest way, so they can be
        a little longer; the score sheet shows it. Not covered: nets that must cross (their pads disagree about
        the order), which still need a via or a way round; and neighbourhoods of more than PACK_MOST nets."""
        price = 1e6
        old = self.routes[net]
        # shorter (tidy's use): the net has a way already, a long one. Its trial is then the way it would take
        # with nobody there, and the packing is kept only if the whole group's track comes out shorter.
        trial, bad = self.route_net(net, nets[net], 0.0 if shorter else price)
        if bad:
            return False
        self.routes[net] = trial
        self._halo(trial, net, +1)
        spots = [c for _, c in self.conflicts(net)]
        self._halo(trial, net, -1)
        self.routes[net] = old
        if not spots:
            return False                                    # (it fits as it is: _push_in's business)
        y0, x0, near = self._dilate(spots, PACK_NEAR / self.pitch)
        group = []
        for n in kept:
            idx = np.fromiter((c for cells in self.routes[n].cells.values() for c in cells), np.int64)
            ys, xs = idx // self.nx - y0, idx % self.nx - x0
            inside = (ys >= 0) & (ys < near.shape[0]) & (xs >= 0) & (xs < near.shape[1])
            if inside.any() and near[ys[inside], xs[inside]].any():
                group.append(n)
        if len(group) + 1 > self.pack_limit:
            return False
        before = {n: self.routes[n] for n in group}
        for n in group:
            self._halo(self.routes[n], n, -1)
        group.append(net)
        where = {}
        for n in group:                                     # where each net's pads stand: (mean x, mean y)
            pts = [self._centre(item, cells) for item, cells in self._terminals(n, nets[n])]
            where[n] = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
        span = int(PACK_SPAN / self.pitch)
        pull = np.empty((len(self.layers), self.ny, self.nx), np.float32)
        done = False
        for axis, toward_low in ((1, True), (1, False), (0, True), (0, False)):
            length = self.ny if axis == 1 else self.nx
            start = (y0 if axis == 1 else x0) if toward_low else (y0 + near.shape[0] if axis == 1 else x0 + near.shape[1])
            steps = np.arange(length) - start
            ramp = (1.0 + PACK_PULL * np.clip(steps if toward_low else -steps, 0, span)).astype(np.float32)
            pull[:] = ramp[None, :, None] if axis == 1 else ramp[None, None, :]
            self._pull = pull
            laid, ok = [], True
            for n in sorted(group, key=lambda n: where[n][axis] if toward_low else -where[n][axis]):
                self.routes[n], bad = self.route_net(n, nets[n], price)
                self._halo(self.routes[n], n, +1)
                laid.append(n)
                if bad > (0 if n == net else failed.get(n, 0)):
                    ok = False
                    break
            self._pull = None
            if ok and not any(self.conflicts(n) for n in group):
                size = self._size
                if not shorter or sum(size(self.routes[n]) for n in group) < size(old) + sum(size(r) for r in before.values()):
                    done = True
                    break
            for n in laid:
                self._halo(self.routes[n], n, -1)
        if done:
            # STRAIGHTEN (2026-12-09). Packed nets lean to one side: seven tracks through an opening for seven came
            # out 120 mm long where 100 does (cases.py, gap_7_of_7). Each is now laid once more with no pull and
            # every other net where it is, and the new way is kept if it is shorter and clear.
            for _ in range(2):                               # last laid first: it is the one with room to move
                for n in reversed(laid):
                    was = self.routes[n]
                    self._halo(was, n, -1)
                    new, bad = self.route_net(n, nets[n], price)
                    self.routes[n] = new
                    self._halo(new, n, +1)
                    size = self._size
                    if bad > (0 if n == net else failed.get(n, 0)) or size(new) >= size(was) or self.conflicts(n):
                        self._halo(new, n, -1)
                        self.routes[n] = was
                        self._halo(was, n, +1)
            return True
        for n in group[:-1]:                                # as it was
            self.routes[n] = before[n]
            self._halo(before[n], n, +1)
        self.routes[net] = old
        return False

    def _push_rounds(self, nets, net, kept, failed, tries, price, before, ok):
        for _ in range(tries):
            if not ok:
                break
            clashing = [n for n in kept + [net] if self.conflicts(n)]
            if not clashing:
                return True
            for n in clashing:
                before.setdefault(n, self.routes[n])
                self._halo(self.routes[n], n, -1)
                self.routes[n], bad = self.route_net(n, nets[n], price)
                self._halo(self.routes[n], n, +1)
                if bad > (0 if n == net else failed.get(n, 0)):
                    ok = False
                    break
        if ok and not any(self.conflicts(n) for n in kept + [net]):
            return True
        for n, old in before.items():                       # as it was: the newcomer off, the others back
            self._halo(self.routes[n], n, -1)
            self.routes[n] = old
            if n != net:
                self._halo(old, n, +1)
        return False

    def score(self, nets, skip=()):
        """The score sheet: for every routed net, figures a person would judge the routing by. {net: {...}}:
          length   mm of centre line (cells x pitch, a diagonal step 1.414: within a few per cent of the copper laid)
          direct   the least it could be: the shortest tree joining its terminals' middles with nothing in the way,
                   at 0, 45 and 90 degrees (each pad joined to the nearest already joined: no shorter than the best
                   tree by much, and never longer than the route needs)
          detour   length / direct: 1.0 is as direct as can be
          thin     mm of a wide net laid at the narrowest width (NECK)
          bends    changes of direction along the centre line (the stubs at the pads not counted)
          sharp    those of 90 degrees or more: a person lays two of 45 instead
          vias     how many
          no_plane mm of it over cells the board script priced up (no ground plane under, as a rule)
          beside   mm of a quiet net inside the band round noisy copper, or of a noisy one round quiet copper
          apart    for a net of a pair: mm of it that does not run beside its mate
          mismatch for a net of a pair: the difference between its length and its mate's, mm
        What it does not show: whether the board works. It is a way to compare two routings, and to find the worst
        nets to look at."""
        sheet = {}
        for net, route in self.routes.items():
            if net in skip or not route.paths:
                continue
            length = 0.0
            for path in route.paths:
                for (k, a), (m, b) in zip(path, path[1:]):
                    if k == m:
                        length += self.pitch * (SQRT2 if (a % self.nx != b % self.nx and a // self.nx != b // self.nx) else 1.0)
            bends = sharp = 0                                # changes of direction on one layer; those of 90 degrees
            for path in route.paths:
                last = None
                for (k, a), (m, b) in zip(path, path[1:]):
                    if k != m:
                        last = None
                        continue
                    way = (np.sign(b // self.nx - a // self.nx), np.sign(b % self.nx - a % self.nx))
                    if last is not None and way != last:
                        bends += 1
                        sharp += last[0] * way[0] + last[1] * way[1] <= 0
                    last = way
            pts = [self._centre(item, cells) for item, cells in self._terminals(net, nets[net])]
            joined, direct = [pts[0]], 0.0
            for q in pts[1:]:
                dx, dy = min((abs(q[0] - j[0]), abs(q[1] - j[1])) for j in joined)
                dx, dy = min(((abs(q[0] - j[0]), abs(q[1] - j[1])) for j in joined), key=lambda d: min(d) * SQRT2 + abs(d[0] - d[1]))
                direct += min(dx, dy) * SQRT2 + abs(dx - dy)
                joined.append(q)
            field = self._field_of(net)
            no_plane = beside = 0
            for k, cells in route.cells.items():
                idx = np.fromiter(cells, np.int64)
                if len(idx):
                    no_plane += int((self.penalty[k].ravel()[idx] > 1.0).sum())
                    if field is not None:
                        beside += int((field[k].ravel()[idx] > 0).sum())
            mate, together = self.pairs.get(net), None
            if mate is not None:
                own = self.extra_maps["pair:" + net]
                together = sum(int((own[k].ravel()[np.fromiter(cells, np.int64)] == 1.0).sum()) for k, cells in route.cells.items() if cells)
            sheet[net] = {"length": round(length, 2), "direct": round(direct, 2), "detour": round(length / direct, 2) if direct > 0.5 else 1.0,
                          "vias": len(route.vias), "thin": round(len(route.thin) * self.pitch, 1), "bends": int(bends), "sharp": int(sharp), "no_plane": round(no_plane * self.pitch, 1), "beside": round(beside * self.pitch, 1),
                          "kind": self.net_kind.get(net, ""), "protected": net in self.protect}
            if mate is not None:
                cells = sum(len(c) for c in route.cells.values())
                sheet[net]["mate"] = mate
                sheet[net]["apart"] = round((cells - together) * self.pitch, 1)      # mm of it not beside its mate
        for net, row in sheet.items():
            if row.get("mate") in sheet:
                row["mismatch"] = round(abs(row["length"] - sheet[row["mate"]]["length"]), 2)
        return sheet

    def _span(self, pads):
        pts = [bl.xy(p.GetPosition()) for p in pads if not isinstance(p, (set, frozenset))]
        return max((math.hypot(a[0] - b[0], a[1] - b[1]) for a in pts for b in pts), default=0.0)

    # ---------------------------------------------------------------- copper
    def lay(self, skip=()):
        """Write every route onto the board as tracks and vias, stubs included."""
        for net, route in self.routes.items():
            if net in skip:
                continue
            info, stubs = self.board.FindNet(net), self.stubs.get(net, {})
            done_vias = set()
            for c in sorted(route.plane_vias):                   # the vias that end on the net's own plane (see planes)
                ax, ay = float(self.g.xs[c % self.nx]), float(self.g.ys[c // self.nx])
                done_vias.add((round(ax, 4), round(ay, 4)))
                size, drill = self.via_at(c)
                v = pcbnew.PCB_VIA(self.board)
                v.SetPosition(bl.pt(ax, ay)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetWidth(pcbnew.F_Cu, bl.MM(size)); v.SetDrill(bl.MM(drill)); v.SetNet(info)
                self.board.Add(v)
            for path in route.paths:
                # each point: (layer, x, y, narrow here?). A gate cell stands off the grid (place); a cell where a
                # wide net is necked down is laid at the narrowest width, and so is the piece that leads into it.
                # narrow: 0 the net's width, 1 the narrowest, and 2 more for a cell in an area with rules of its own
                pts = [(k, *self.place(net, k, c, (k, c) in route.thin), int((k, c) in route.thin) + 2 * self.in_area(c)) for k, c in path]
                if path[0] in stubs:
                    pts = [(*q, 0) for q in stubs[path[0]][:-1]] + pts
                if path[-1] in stubs:
                    pts = pts + [(*q, 0) for q in stubs[path[-1]][-2::-1]]
                slim = [pts[0]]
                for i in range(1, len(pts) - 1):
                    (la, ax, ay, na), (lb, bx, by, nb), (lc, cx, cy, nc) = slim[-1], pts[i], pts[i + 1]
                    if not (la == lb == lc and abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) < 1e-9) or nb != pts[i - 1][3] or nb != nc:
                        slim.append(pts[i])
                slim.append(pts[-1])
                for (la, ax, ay, na), (lb, bx, by, nb) in zip(slim, slim[1:]):
                    if la != lb:
                        key = (round(ax, 4), round(ay, 4))
                        if key not in done_vias:
                            done_vias.add(key)
                            v = pcbnew.PCB_VIA(self.board)
                            v.SetPosition(bl.pt(ax, ay)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                            size, drill = self.via_at(self._cell(ax, ay)[1] * self.nx + self._cell(ax, ay)[0])
                            v.SetWidth(pcbnew.F_Cu, bl.MM(size)); v.SetDrill(bl.MM(drill)); v.SetNet(info)
                            self.board.Add(v)
                        continue
                    if math.hypot(bx - ax, by - ay) < 1e-9:
                        continue
                    t = pcbnew.PCB_TRACK(self.board)
                    t.SetStart(bl.pt(ax, ay)); t.SetEnd(bl.pt(bx, by)); 
                    width = min(self.w(net), self.min_width) if (na | nb) & 1 else self.w(net)
                    if (na | nb) & 2:
                        width = min(width, self.area["width"])
                    t.SetWidth(bl.MM(width))
                    t.SetLayer(self.board.GetLayerID(self.layers[lb])); t.SetNet(info)
                    self.board.Add(t)


def unconnected(path):
    """{net: how many pairs of items KiCad's rule check lists as unconnected} for the board file at `path`.
    Pairs between two copper areas are left out: a router lays no areas."""
    import json
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as work:
        report = Path(work) / "drc.json"
        subprocess.run(["kicad-cli", "pcb", "drc", "--severity-error", "--format", "json", "-o", str(report), str(path)],
                       capture_output=True, timeout=600)
        pairs = json.loads(report.read_text())["unconnected_items"]
    out = {}
    for pair in pairs:
        if all("Zone" in i["description"] for i in pair["items"]):
            continue
        d = pair["items"][0]["description"]
        if "[" in d:
            net = d.split("[")[1].split("]")[0]
            out[net] = out.get(net, 0) + 1
    return out


def repair(board, path, make, rounds=3, run_rounds=40, log=None, before_save=None):
    """REPAIR (2026-12-09): ask KiCad what is still unconnected on the board, and route exactly those nets, each
    from the copper it already has. Until now the board's script did this with a second, older router that knew one
    clearance for everything and needed the board's copper disguised to keep the wider gaps.

    board: the pcbnew board; path: where it is saved for KiCad to check (it is saved here before each look).
    make(board): a fresh Negotiator on the board as it stands, with every rule, plane, area and kind set as for the
    main run. Fresh, because the tracks laid so far must now be fixed copper to it.
    Each round: save, ask KiCad, stop if nothing is listed; else one negotiation among the listed nets only, every
    net's joined pieces as its terminals (Negotiator.islands), and what it joins is laid.
    Returns (rounds used, {net: pairs still listed at the last look}).
    Not covered: a break between two copper areas; a net KiCad lists that the router sees as one piece (it is
    reported in the log and left)."""
    log = log or (lambda *a: None)
    left = {}
    for attempt in range(rounds + 1):
        if before_save:
            before_save()
        pcbnew.SaveBoard(str(path), board)
        left = unconnected(path)
        if not left or attempt == rounds:
            log(f"repair: {sum(left.values())} pairs on {len(left)} nets still listed after {attempt} round(s)" if left
                else f"repair: nothing left unconnected after {attempt} round(s)")
            return attempt, left
        neg = make(board)
        nets = {}
        for net in sorted(left):
            pieces = neg.islands(net)
            if len(pieces) >= 2 or (net in neg.planes and any(p not in neg._grounded for p in pieces)):
                nets[net] = pieces
            else:
                log(f"repair: {net} is listed by KiCad but is one piece to the router; left")
        if not nets:
            return attempt, left
        result = neg.run(nets, rounds=run_rounds, patience=15)
        neg.lay(skip=result["clashing"])
        log(f"repair round {attempt + 1}: KiCad listed {sum(left.values())} pairs on {len(left)} nets; {len(nets) - len(result['clashing'])} nets routed, "
            f"{len(result['clashing'])} left off, {result['no_path']} connections with no path")
    return rounds, left


def route_board(board, nets, layers, pitches=(0.1, 0.05), rounds=30, time_limit=None, log=None, reroute="clashing", **options):
    """Route `nets` ({name: [pads]}) on a coarse grid first and, only if that leaves a conflict or a connection with
    no path, again from scratch on each finer grid in turn. Lays the best attempt on the board and returns
    (negotiator, result). Fewest unfinished nets wins; a later (finer) attempt wins a tie."""
    best = None
    began = time.time()
    for pitch in pitches:
        left = None if time_limit is None else max(time_limit - (time.time() - began), 1.0)
        router = Negotiator(board, layers, pitch=pitch, log=log, **options)
        result = router.run(nets, rounds=rounds, time_limit=left, reroute=reroute)
        result["pitch"] = pitch
        score = len(result["clashing"]) + result["no_path"]
        if best is None or score <= best[0]:
            best = (score, router, result)
        if score == 0 or (time_limit is not None and time.time() - began > time_limit):
            break
    _, router, result = best
    router.lay(skip=result["clashing"])     # a net still in conflict is left off: unconnected, not shorted to another
    return router, result
