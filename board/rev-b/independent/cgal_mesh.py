# SPDX-License-Identifier: GPL-3.0-or-later
"""CGAL backend for KiPI. No Triangle binary, Python wrapper or installer is used."""
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import shapely as geos

# This file runs only in a private mount namespace. Leave the pinned tree intact.
source = Path('/tool/kipi')
scratch = Path('/tmp/kipi')
shutil.copytree(source, scratch)
module = scratch / 'core' / 'mesh' / 'mesher.py'
body = module.read_text()
assert body.count('\nimport triangle\n') == 1 and body.count('triangle.triangulate(') == 1
module.write_text(body.replace('\nimport triangle\n', '\n').replace(
    '    out = triangle.triangulate(data, f"{switches}S{cap}")',
    '    raise RuntimeError("Use the CGAL backend")'))
sys.path.insert(0, '/tmp')
from kipi.core.mesh import mesher
from kipi.core.solver import spd
# Prefer SciPy over an optional multigrid package. Bound memory on this workstation.
spd.DIRECT_SOLVE_MAX_UNKNOWNS = 990_000


def seeds(bounds, h, size_fn):
    """Cell centers, recursively split where KiPI requests finer elements."""
    x0, y0, x1, y1 = bounds
    x = np.arange(x0 + h/2, x1, h)
    y = np.arange(y0 + h/2, y1, h)
    pts = np.column_stack((np.tile(x, len(y)), np.repeat(y, len(x))))
    if size_fn is None or not len(pts):
        return pts
    # Cover slivers of the last cell along the right and bottom as well.
    x = np.arange(x0 + h/2, x1 + h/2, h)
    y = np.arange(y0 + h/2, y1 + h/2, h)
    pts = np.column_stack((np.tile(x, len(y)), np.repeat(y, len(x))))
    quadrant = np.array([[1,1],[-1,1],[-1,-1],[1,-1]]) / 4
    keep = []
    for _ in range(4):
        divide = size_fn(pts) < h * .91
        if not divide.any():
            break
        keep.append(pts[~divide])
        pts = (pts[divide,None,:] + h*quadrant).reshape(-1, 2)
        h /= 2
    return np.vstack([*keep, pts])


def triangulate(verts, segs):
    """Exchange little endian binary arrays with the locally compiled CGAL adapter."""
    # Integer nanometres are binary-exact. Decimal mm made an extra
    # infinitesimal triangle from a midpoint on the real F.Cu outline.
    verts = np.rint(verts * 1.e6)
    data = (np.array([len(verts), len(segs)], '<i4').tobytes() +
            verts.astype('<f8', copy=False).tobytes() + segs.astype('<i4', copy=False).tobytes())
    raw = subprocess.run(['/cdt'], input=data, stdout=subprocess.PIPE, timeout=150, check=True).stdout
    n, m = np.frombuffer(raw, '<i4', 2).tolist()
    assert len(raw) == 8 + 16*n + 12*m
    xy = np.frombuffer(raw, '<f8', 2*n, 8).reshape(n, 2)
    triangles = np.frombuffer(raw, '<i4', 3*m, 8 + 16*n).reshape(m, 3)
    return xy / 1.e6, triangles


def polygon(poly, constraints, max_area, min_angle, size_fn=None, warn=None, points=None):
    """Replace just the polygon triangulation. Keep upstream terminal and barrel assembly."""
    h = np.sqrt(max_area * 4 / np.sqrt(3.))
    original_area = poly.area
    # Classify faces against the very same snapped edges. On an oblique
    # segment a split vertex can depart from the line by half a grid cell.
    poly = geos.set_precision(geos.segmentize(poly, h), mesher.NODING_GRID_MM)
    if poly.geom_type != "Polygon" or poly.is_empty:
        raise ArithmeticError("Copper changed topology on noding grid")
    edge = poly.boundary
    close = [c for c in constraints if c.intersects(poly)]
    lines = [poly.exterior, *poly.interiors]
    if close:
        margin = edge.buffer(mesher.CONSTRAINT_CLEARANCE_MM, quad_segs=2)
        for constraint in close:
            line = mesher._clip_constraint(constraint, poly, edge, margin)
            if line is not None:
                lines.append(line)
    # No minimum angle promise. Split long straight boundary edges too.
    verts, segs = mesher._linework(lines)
    geos.prepare(poly)
    extra = seeds(poly.bounds, h, size_fn)
    if points is not None:
        extra = np.vstack([extra, points])
    # Snap to the same 1 nm grid as the upstream constraints.
    extra = np.round(extra, 6)
    xy, tri = triangulate(np.vstack([verts, extra[geos.contains_xy(poly, *extra.T)]]), segs)
    mid = xy[tri].mean(axis=1)
    tri = tri[geos.contains_xy(poly, *mid.T)]
    a, b, c = xy[tri].transpose(1, 0, 2)
    area2 = (b[:,0]-a[:,0])*(c[:,1]-a[:,1]) - (b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    assert np.all(area2 > 0)
    # Snapping error is bounded approximately by perimeter times coordinate error.
    if abs(area2.sum()*.5 - original_area) > 3.e-6 * poly.length + 1.e-9:
        raise ArithmeticError(f'Unaccounted copper {area2.sum()*.5-original_area} mm²')
    selected, inv = np.unique(tri.ravel(), return_inverse=True)
    return xy[selected], inv.reshape(-1, 3)


mesher.mesh_polygon = polygon
