"""Tidy a routed board's track geometry so that a factory's design check has nothing to object to.

Three things, found on the channel board on 2026-11-27 (356, 60 and 77 of them):
  1. OVERLAPS: two pieces of track on the same net, layer and line that lie over each other. Harmless copper, but
     untidy, and a sign that two routing steps laid the same stretch.
  2. TINY PIECES: shorter than 0.05 mm. Left where one route ends a hair from another.
  3. SHARP JOINS: two pieces meeting at under 90 degrees. The narrow wedge between them is what fabricators call an
     "acid trap": etchant can pool there and eat the copper at the joint. Many factories today say it does not
     matter, some design checks still flag it (not verified for any factory we use). Either way it is cheap to
     avoid:
       - a plain bend (only those two pieces meet there, and no pad or via) has its tip cut off: both pieces are
         shortened by d and a short piece joins their new ends, so the two new corners are each 90 + angle/2
         degrees, over 90;
       - anywhere else (a branch meeting a track that carries on, say) the wedge is filled: a short piece from d
         along one to d along the other, so copper fills the narrow part. That is a "fillet".
     A join inside a pad or a via is left alone: the pad's own copper fills the wedge.

Nothing here moves copper outside the space between the pieces it joins, so clearance to other nets is not made
worse; KiCad's rule check (check.py) is still the judge.

usage from a script:  tidy.tidy(board)  -> dict of counts.   measure(board) -> the three counts, without changing anything.
"""
import collections
import math

import pcbnew

MM, mm = pcbnew.FromMM, pcbnew.ToMM
TINY = 0.05          # mm: pieces shorter than this are collapsed
SHARP = 89.5         # degrees: joins under this are sharp
DEPTH = 0.3          # mm: how far along each piece a chamfer or fillet reaches, at most


def _xy(v):
    return mm(v.x), mm(v.y)


def _segments(board):
    return [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]


def _anchored(board, net, layer, x, y):
    """True if (x, y) lies in a pad or a via of this net on this layer: its copper fills any wedge there."""
    here = pcbnew.VECTOR2I(MM(x), MM(y))
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA" and t.GetNetname() == net and math.hypot(*(a - b for a, b in zip(_xy(t.GetPosition()), (x, y)))) <= mm(t.GetWidth(pcbnew.F_Cu)) / 2:
            return True
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() == net and pad.IsOnLayer(layer) and pad.HitTest(here):
                return True
    return False


def _joins(board):
    """{(net, layer, x, y): [(segment, unit vector away from the point, length)]} at every segment end."""
    out = collections.defaultdict(list)
    for t in _segments(board):
        (sx, sy), (ex, ey) = _xy(t.GetStart()), _xy(t.GetEnd())
        length = math.hypot(ex - sx, ey - sy)
        if length < 1e-6:
            continue
        for (px, py), (qx, qy) in (((sx, sy), (ex, ey)), ((ex, ey), (sx, sy))):
            out[(t.GetNetname(), t.GetLayer(), round(px, 4), round(py, 4))].append((t, ((qx - px) / length, (qy - py) / length), length))
    return out


def _angle(u, v):
    return math.degrees(math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1]))))


def _filled(board, key, u, v, d):
    """True if there is no bare board inside the wedge at depth d: three points across it, on the line a fillet would
    take, all lie on copper of this net and layer. The copper may be a fillet, any other piece crossing the wedge, or
    the two pieces' own width where the wedge is that narrow."""
    net, layer, x, y = key
    a = (x + u[0] * d, y + u[1] * d)
    b = (x + v[0] * d, y + v[1] * d)
    own = [t for t in _segments(board) if t.GetNetname() == net and t.GetLayer() == layer]
    for k in (0.25, 0.5, 0.75):
        point = pcbnew.VECTOR2I(MM(a[0] + (b[0] - a[0]) * k), MM(a[1] + (b[1] - a[1]) * k))
        if not any(t.HitTest(point, 0) for t in own):
            return False
    return True


def measure(board):
    """(overlapping pairs, tiny pieces, sharp joins without a fillet), as tidy() would find them."""
    overlaps = len(_overlapping_pairs(board))
    # a tiny piece with both ends on a pad or via lies inside that copper: the factory never sees it
    tiny = sum(1 for t in _segments(board) if 1e-6 < mm(t.GetLength()) < TINY
               and not (_anchored(board, t.GetNetname(), t.GetLayer(), *_xy(t.GetStart()))
                        and _anchored(board, t.GetNetname(), t.GetLayer(), *_xy(t.GetEnd()))))
    sharp = 0
    for key, items in _joins(board).items():
        net, layer, x, y = key
        pairs = [(a, b) for i, a in enumerate(items) for b in items[i + 1:] if 0.5 < _angle(a[1], b[1]) < SHARP]
        if not pairs or _anchored(board, net, layer, x, y):
            continue
        for (_, u, lu), (_, v, lv) in pairs:
            if not _filled(board, key, u, v, min(DEPTH, 0.45 * lu, 0.45 * lv)):
                sharp += 1
    return overlaps, tiny, sharp


def _overlapping_pairs(board):
    """Pairs of pieces on the same net and layer that lie along the same line and overlap by more than 1 um."""
    groups = collections.defaultdict(list)
    for t in _segments(board):
        groups[(t.GetNetname(), t.GetLayer())].append(t)
    pairs = []
    for items in groups.values():
        for i, a in enumerate(items):
            (ax, ay), (bx, by) = _xy(a.GetStart()), _xy(a.GetEnd())
            la = math.hypot(bx - ax, by - ay)
            if la < 1e-6:
                continue
            ux, uy = (bx - ax) / la, (by - ay) / la
            for b in items[i + 1:]:
                (cx, cy), (dx, dy) = _xy(b.GetStart()), _xy(b.GetEnd())
                # both ends of b on a's line?
                if abs((cx - ax) * uy - (cy - ay) * ux) > 1e-3 or abs((dx - ax) * uy - (dy - ay) * ux) > 1e-3:
                    continue
                t0, t1 = sorted(((cx - ax) * ux + (cy - ay) * uy, (dx - ax) * ux + (dy - ay) * uy))
                if min(t1, la) - max(t0, 0.0) > 1e-3:
                    pairs.append((a, b))
    return pairs


def _merge_overlaps(board):
    merged = 0
    while True:
        pairs = _overlapping_pairs(board)
        if not pairs:
            return merged
        a, b = pairs[0]
        (ax, ay), (bx, by) = _xy(a.GetStart()), _xy(a.GetEnd())
        la = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / la, (by - ay) / la
        pts = [(ax, ay), (bx, by), _xy(b.GetStart()), _xy(b.GetEnd())]
        ts = [(px - ax) * ux + (py - ay) * uy for px, py in pts]
        lo, hi = pts[ts.index(min(ts))], pts[ts.index(max(ts))]
        a.SetStart(pcbnew.VECTOR2I(MM(lo[0]), MM(lo[1])))
        a.SetEnd(pcbnew.VECTOR2I(MM(hi[0]), MM(hi[1])))
        a.SetWidth(max(a.GetWidth(), b.GetWidth()))
        board.Remove(b)
        merged += 1


def _collapse_tiny(board):
    collapsed = 0
    for t in list(_segments(board)):
        if not (1e-6 < mm(t.GetLength()) < TINY):
            continue
        net, layer = t.GetNetname(), t.GetLayer()
        s, e = _xy(t.GetStart()), _xy(t.GetEnd())
        # keep the end that sits on a pad or via; the other end's pieces are moved onto it
        keep, drop = (e, s) if _anchored(board, net, layer, *e) and not _anchored(board, net, layer, *s) else (s, e)
        if _anchored(board, net, layer, *drop):
            continue                                           # both ends fixed: leave it
        for u in _segments(board):
            if u is t or u.GetNetname() != net or u.GetLayer() != layer:
                continue
            if math.hypot(*(a - b for a, b in zip(_xy(u.GetStart()), drop))) < 1e-4:
                u.SetStart(pcbnew.VECTOR2I(MM(keep[0]), MM(keep[1])))
            if math.hypot(*(a - b for a, b in zip(_xy(u.GetEnd()), drop))) < 1e-4:
                u.SetEnd(pcbnew.VECTOR2I(MM(keep[0]), MM(keep[1])))
        board.Remove(t)
        collapsed += 1
    return collapsed


def _fix_sharp(board):
    chamfered = filleted = 0
    for key, items in list(_joins(board).items()):
        net, layer, x, y = key
        if _anchored(board, net, layer, x, y):
            continue
        for i, (a, u, lu) in enumerate(items):
            for b, v, lv in items[i + 1:]:
                ang = _angle(u, v)
                if not (0.5 < ang < SHARP):
                    continue
                d = min(DEPTH, 0.45 * lu, 0.45 * lv)
                q1 = (x + u[0] * d, y + u[1] * d)
                q2 = (x + v[0] * d, y + v[1] * d)
                width = min(a.GetWidth(), b.GetWidth())
                if len(items) == 2:
                    # a plain bend: cut the tip off. Move the shared ends of both pieces back to q1 and q2.
                    for seg, q in ((a, q1), (b, q2)):
                        if math.hypot(*(p - r for p, r in zip(_xy(seg.GetStart()), (x, y)))) < 1e-3:
                            seg.SetStart(pcbnew.VECTOR2I(MM(q[0]), MM(q[1])))
                        else:
                            seg.SetEnd(pcbnew.VECTOR2I(MM(q[0]), MM(q[1])))
                    chamfered += 1
                elif not _filled(board, key, u, v, d):
                    filleted += 1
                else:
                    continue
                piece = pcbnew.PCB_TRACK(board)
                piece.SetStart(pcbnew.VECTOR2I(MM(q1[0]), MM(q1[1])))
                piece.SetEnd(pcbnew.VECTOR2I(MM(q2[0]), MM(q2[1])))
                piece.SetWidth(width)
                piece.SetLayer(layer)
                piece.SetNet(a.GetNet())
                board.Add(piece)
                if len(items) == 2:
                    break
            else:
                continue
            break
    return chamfered, filleted


def tidy(board):
    """Merge overlaps, collapse tiny pieces, cut or fill sharp joins. Returns what was done."""
    merged = _merge_overlaps(board)
    collapsed = _collapse_tiny(board)
    merged += _merge_overlaps(board)
    chamfered, filleted = _fix_sharp(board)
    return {"merged overlaps": merged, "collapsed tiny pieces": collapsed, "chamfered bends": chamfered, "filled wedges": filleted}
