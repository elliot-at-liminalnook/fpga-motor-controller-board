"""Small boards for the stall of the negotiation (tools/router/stall/README.md). Same shape as the cases of
tools/router/cases.py: each returns a dict with size, nets, layers and what must come out.
"""
import random


def scatter(n, size=20.0, seed=1, grid=1.0, layers=("F.Cu", "B.Cu")):
    """n two-pad nets on a square board, pads on the front at points of a `grid` mm lattice drawn at random
    (no two pads on one point). Nothing is chosen to be easy or hard; `n` is the dial. No hand answer:
    a case of this kind is evidence only when ONE setting of the router routes it and another does not."""
    rnd = random.Random(seed)
    k = int((size - 2) / grid)
    spots = [(1.05 + i * grid, 1.05 + j * grid) for i in range(k) for j in range(k)]
    rnd.shuffle(spots)
    nets = {f"N{i}": [spots[2 * i], spots[2 * i + 1]] for i in range(n)}
    return dict(size=(size, size), layers=list(layers), nets=nets, off=0, rounds=120,
                why=f"{n} two-pad nets scattered at random on {size:.0f} x {size:.0f} mm, two layers")


def channel(n, seed=1, slack=0.0, pitch=1.5, rows=0.8):
    """A crossing channel with an answer worked out by hand. n pads in a row along the top, n along the bottom,
    joined top to bottom in an order drawn at random, so nearly every pair of nets must cross. Two layers.

    By hand, every one of the n nets can be laid, whatever the order, with two vias each:
      - net i goes straight down on the front from its top pad to a row of its own (row i), changes to the back,
        runs along the row to above its bottom pad, changes to the front, and goes straight down to that pad;
      - the bottom pads stand half a pitch to the side of the top pads, so a "down" from a top pad and a "down" to a
        bottom pad are never in one column: they are 0.75 mm apart, and a via (0.6 mm) on one clears a track
        (0.2 mm) on the other by 0.75 - 0.3 - 0.1 = 0.35 mm, more than the 0.2 mm asked;
      - rows are 0.8 mm apart: two vias on neighbouring rows are 0.8 mm centre to centre, 0.2 mm copper to copper
        and 0.5 mm hole to hole; a via clears the next row's track on the back by 0.8 - 0.3 - 0.1 = 0.4 mm.
    The board is exactly as tall as that answer needs, plus `slack` mm. It is not the only answer, and it is not
    the shortest; it shows only that all n nets fit."""
    rnd = random.Random(seed)
    order = list(range(n))
    rnd.shuffle(order)
    top, first = 1.0, 2.0
    bottom = round(first + (n - 1) * rows + 1.0 + slack, 2)
    nets = {f"N{i:02d}": [(1.0 + i * pitch, top), (1.0 + pitch / 2 + order[i] * pitch, bottom)] for i in range(n)}
    return dict(size=(1.0 + n * pitch + 1.0, bottom + 1.0), layers=["F.Cu", "B.Cu"], nets=nets, off=0, rounds=120,
                why=f"{n} nets across a channel in a random order, two layers, the board as tall as the hand answer needs plus {slack} mm")


CASES = {}
for _n in (6, 8, 10, 12, 16, 20, 24, 32):
    for _s in (1, 2, 3):
        for _k in (0, 2, 4, 8):
            CASES[f"channel_{_n}_{_s}_slack{_k}"] = (lambda n=_n, s=_s, k=_k: channel(n, seed=s, slack=float(k)))

for _n in (20, 40, 44, 46, 48, 50, 52, 56, 60, 80, 100):
    for _s in range(1, 13):
        CASES[f"scatter_{_n}_{_s}"] = (lambda n=_n, s=_s: scatter(n, seed=s))

# The same channel with the pads closer and the rows fewer than the hand answer needs: NO hand answer. Such a case is
# evidence only when one setting of the router routes it (KiCad's check then shows the answer exists) and another does not.
for _n in (12, 16, 20, 24):
    for _s in (1, 2, 3):
        CASES[f"tight_{_n}_{_s}"] = (lambda n=_n, s=_s: dict(channel(n, seed=s, pitch=1.0, rows=0.5), why=f"{n} nets across a channel 1.0 mm a pad and 0.5 mm a net tall: no hand answer"))
        CASES[f"tighter_{_n}_{_s}"] = (lambda n=_n, s=_s: dict(channel(n, seed=s, pitch=1.0, rows=0.35), why=f"{n} nets across a channel 1.0 mm a pad and 0.35 mm a net tall: no hand answer"))


def cross_one_layer(size=10.0):
    """Two nets that must cross, on ONE layer: there is no answer, and that is the point. It isolates what the
    negotiation does with a conflict that cannot be mended by the two nets in it: where does the crossing go from
    round to round, and how much history does it leave? By hand: each track's space reaches clearance + width
    = 0.4 mm from its centre line, 4 grid steps, so a net crossing the other at a right angle has 2 x 4 + 1 = 9
    cells in conflict, and one crossing slantwise 9 / 1.414 = 6 or 7."""
    m = size / 2
    return dict(size=(size, size), layers=["F.Cu"], nets={"A": [(1.0, m), (size - 1.0, m)], "B": [(m, 1.0), (m, size - 1.0)]}, off=1, rounds=40,
                why="two nets that must cross on one layer: where the crossing goes, round by round")


CASES["cross_one_layer"] = cross_one_layer
