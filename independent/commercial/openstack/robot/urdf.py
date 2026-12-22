"""Read the part of URDF we support, and refuse the rest by name. SPDX-License-Identifier: MIT

Supported: link, inertial, collision (sphere, box), joint (revolute, continuous, prismatic, fixed), limit, dynamics.
`visual`, `material` are skipped. Anything else raises Refused, because a silently dropped line changes the robot.
A link box becomes eight contact points at its corners: an edge or face landing on a sharp corner is not seen.
"""
import math, xml.etree.ElementTree as ET
from types import SimpleNamespace as NS
import numpy as np

ATTR = dict(robot={'name'}, link={'name'}, inertial=set(), origin={'xyz', 'rpy'}, mass={'value'}, inertia={'ixx', 'ixy', 'ixz', 'iyy', 'iyz', 'izz'}, collision={'name'}, geometry=set(),
            sphere={'radius'}, box={'size'}, joint={'name', 'type'}, parent={'link'}, child={'link'}, axis={'xyz'}, limit={'lower', 'upper', 'effort', 'velocity'}, dynamics={'damping', 'friction'})
INSIDE = dict(robot={'link', 'joint'}, link={'inertial', 'collision'}, inertial={'origin', 'mass', 'inertia'}, collision={'origin', 'geometry'}, geometry={'sphere', 'box'}, joint={'origin', 'parent', 'child', 'axis', 'limit', 'dynamics'})
SKIP = {'visual', 'material'}


class Refused(ValueError): pass


def _check(e, where):
    if e.tag not in ATTR: raise Refused(f'{where}: <{e.tag}> is not supported')
    bad = set(e.attrib) - ATTR[e.tag]
    if bad: raise Refused(f'{where}/{e.tag}: unknown attribute {sorted(bad)}')
    seen = set()
    for c in e:
        if not isinstance(c.tag, str) or c.tag in SKIP: continue
        at = f"{where}/{e.tag}{':' + e.get('name') if e.get('name') else ''}"
        if c.tag not in INSIDE.get(e.tag, ()): raise Refused(f'{at}: <{c.tag}> is not supported here')
        if c.tag in seen and c.tag not in ('link', 'joint', 'collision'): raise Refused(f'{at}: <{c.tag}> given twice')
        seen.add(c.tag); _check(c, at)


def nums(text, n, where):
    v = [float(x) for x in text.split()]
    if len(v) != n or not all(map(math.isfinite, v)): raise Refused(f'{where}: need {n} finite numbers, got "{text}"')
    return np.array(v)


def rpy(a):
    (r, p, y), c, s = a, np.cos(a), np.sin(a)
    X = np.array([[1, 0, 0], [0, c[0], -s[0]], [0, s[0], c[0]]]); Y = np.array([[c[1], 0, s[1]], [0, 1, 0], [-s[1], 0, c[1]]]); Z = np.array([[c[2], -s[2], 0], [s[2], c[2], 0], [0, 0, 1]])
    return Z @ Y @ X


def pose(e):
    o = None if e is None else e.find('origin'); g = lambda k: nums(o.get(k), 3, k) if o is not None and o.get(k) else np.zeros(3)
    return rpy(g('rpy')), g('xyz')


def _body(e):
    """Mass, centre, inertia about the centre, contact spheres; all in the link frame."""
    i = e.find('inertial'); w = f"link {e.get('name')}"
    if i is None: m, c, I = 0., np.zeros(3), np.zeros((3, 3))
    else:
        if i.find('mass') is None or i.find('inertia') is None: raise Refused(f'{w}: inertial needs mass and inertia')
        R, c = pose(i); m = nums(i.find('mass').get('value'), 1, w)[0]; t = i.find('inertia'); k = lambda n: float(t.get(n, 0)); I = np.array([[k('ixx'), k('ixy'), k('ixz')], [k('ixy'), k('iyy'), k('iyz')], [k('ixz'), k('iyz'), k('izz')]])
        z = np.linalg.eigvalsh(I)
        if m <= 0 or z[0] <= 0 or z[0] + z[1] < z[2] * (1 - 1e-9): raise Refused(f'{w}: no real body has this mass and inertia')
        I = R @ I @ R.T
    balls = []
    for q in e.findall('collision'):
        R, p = pose(q); s, b = q.find('geometry/sphere'), q.find('geometry/box')
        if s is not None: balls.append((p, float(s.get('radius'))))
        elif b is not None:
            h = nums(b.get('size'), 3, w) / 2; balls += [(p + R @ (h * [x, y, z]), 0.) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        else: raise Refused(f'{w}: collision needs a sphere or a box')
    return m, c, I, balls


def join(a, b):
    """One rigid body from two: (mass, centre, inertia about it)."""
    m = a[0] + b[0]
    if m == 0: return a
    c = (a[0] * a[1] + b[0] * b[1]) / m; I = np.zeros((3, 3))
    for x in (a, b): d = x[1] - c; I = I + x[2] + x[0] * (d @ d * np.eye(3) - np.outer(d, d))
    return m, c, I


def read(path):
    """-> names (moving joints, file order), links (parents first), place {any URDF link: (index, R, p)}, limits."""
    root = ET.parse(path).getroot()
    if root.tag != 'robot': raise Refused('top element must be <robot>')
    _check(root, str(path)); els = {e.get('name'): e for e in root.findall('link')}; joints = root.findall('joint'); names, kids, up = [], {}, {}
    if len(els) != len(root.findall('link')) or len({j.get('name') for j in joints}) != len(joints): raise Refused('two links or joints share a name')
    for j in joints:
        n, t = j.get('name'), j.get('type'); a, b = (j.find(k).get('link') if j.find(k) is not None else None for k in ('parent', 'child'))
        if t not in ('revolute', 'continuous', 'prismatic', 'fixed'): raise Refused(f'joint {n}: type "{t}" is not supported')
        if a not in els or b not in els: raise Refused(f'joint {n}: unknown parent or child link')
        if b in up: raise Refused(f'link {b} has two parents: closed loops are not supported')
        up[b] = a; kids.setdefault(a, []).append((j, b))
        if t != 'fixed': names.append(n)
    tops = [n for n in els if n not in up]
    if len(tops) != 1: raise Refused(f'need exactly one base link, found {tops}')
    links, place, limits = [], {}, {}

    def grow(name, at, R, p):                                               # put URDF link `name` into body `at` at pose R, p
        m, c, I, balls = _body(els[name]); B = links[at]; place[name] = (at, R, p)
        B.m, B.c, B.I = join((B.m, B.c, B.I), (m, p + R @ c, R @ I @ R.T)); B.balls += [(p + R @ x, r) for x, r in balls]
        for j, b in kids.get(name, ()):
            Rj, pj = pose(j); n, t = j.get('name'), j.get('type')
            if t == 'fixed': grow(b, at, R @ Rj, p + R @ pj); continue
            a = nums(j.find('axis').get('xyz') if j.find('axis') is not None else '1 0 0', 3, n); z = np.linalg.norm(a); lim, dyn = j.find('limit'), j.find('dynamics')
            if z < 1e-9: raise Refused(f'joint {n}: axis has no length')
            if t != 'continuous' and (lim is None or lim.get('lower') is None or lim.get('upper') is None): raise Refused(f'joint {n}: {t} needs lower and upper limits')
            lo, hi = (-1e9, 1e9) if t == 'continuous' else (float(lim.get('lower')), float(lim.get('upper')))
            if not lo < hi: raise Refused(f'joint {n}: lower limit is not below upper')
            if t == 'continuous' and lim is not None and lim.get('lower') is not None: raise Refused(f'joint {n}: continuous joints have no end stops')
            limits[n] = dict(lo=lo, hi=hi, effort=float(lim.get('effort', 'inf')) if lim is not None else math.inf, velocity=float(lim.get('velocity', 'inf')) if lim is not None else math.inf)
            links.append(NS(name=b, joint=n, up=at, slide=t == 'prismatic', R=R @ Rj, p=p + R @ pj, axis=a / z, m=0., c=np.zeros(3), I=np.zeros((3, 3)), balls=[], lo=lo, hi=hi, damp=float(dyn.get('damping', 0)) if dyn is not None else 0., dry=float(dyn.get('friction', 0)) if dyn is not None else 0.))
            grow(b, len(links) - 1, np.eye(3), np.zeros(3))
    links.append(NS(name=tops[0], joint=None, up=-1, slide=False, R=np.eye(3), p=np.zeros(3), axis=np.array([1., 0, 0]), m=0., c=np.zeros(3), I=np.zeros((3, 3)), balls=[], lo=-1e9, hi=1e9, damp=0., dry=0.))
    grow(tops[0], 0, np.eye(3), np.zeros(3))
    if len(place) != len(els): raise Refused(f'links not attached to the base: {sorted(set(els) - set(place))}')
    for l in links[1:]:
        if l.m <= 0: raise Refused(f'link {l.name} moves but has no mass')
    return NS(names=names, links=links, place=place, limits=limits, path=str(path))
