#!/usr/bin/env python3
"""Follow the reset, all-off and enable nets through the ROUTED COPPER of the moteus boards. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.resetstop.trace        (from independent/commercial, writes nets.json)

Written without the parser in studies/schematics, and from different files: that study read Eagle schematics and KiCad net
labels. This one reads board layouts, joins pads, tracks and vias by geometry, and separately exports the KiCad schematic
netlist with kicad-cli. Two pins count as joined only if metal connects them.
Zones (copper pours) are ignored, so a net carried by a pour would show as broken. None of these nets is.
"""
import shutil
import json, math, re, subprocess, sys, xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parents[1]
HW = TOP / 'vendor/moteus/hw'
BOARDS = {'r4.11': ('controller/r4.11/controller.brd', None), 'n1 r1.3': ('n1/r1.3/moteus_n1.brd', None),
          'c1 r1.2': ('c1/r1.2/moteus_c1.kicad_pcb', 'c1/moteus_c1.kicad_sch'), 'x1 r1': ('x1/r1/moteus_x1.kicad_pcb', 'x1/moteus_x1.kicad_sch'),
          'r5': ('r5/moteus_r5.kicad_pcb', 'r5/moteus_r5.kicad_sch')}
WANT = {'reset': 'NRST', 'all_off': 'MOTOR_HIZ', 'enable': 'MOTOR_ENABLE', 'pwm_a': 'MOTOR1', 'pwm_b': 'MOTOR2', 'pwm_c': 'MOTOR3'}


class Metal:
    """Pads are (ref, pad, x, y, reach, layers); tracks are (x1, y1, x2, y2, width, layer); vias are (x, y, radius)."""
    def __init__(self): self.pads, self.tracks, self.vias = [], [], []

    def groups(self):
        items = [('p', p) for p in self.pads] + [('t', t) for t in self.tracks] + [('v', v) for v in self.vias]
        up = list(range(len(items)))
        def root(i):
            while up[i] != i: up[i] = up[up[i]]; i = up[i]
            return i
        for i in range(len(items)):
            for j in range(i):
                if touch(items[i], items[j]): up[root(i)] = root(j)
        out = defaultdict(list)
        for i, (k, o) in enumerate(items):
            if k == 'p': out[root(i)].append(f'{o[0]}.{o[1]}')
        return sorted((sorted(set(v)) for v in out.values()), key=len, reverse=True)


def seg_point(t, x, y):
    x1, y1, x2, y2 = t[:4]; dx, dy = x2 - x1, y2 - y1; n = dx * dx + dy * dy
    u = 0 if n == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / n))
    return math.hypot(x1 + u * dx - x, y1 + u * dy - y)


def touch(a, b):
    if a[0] > b[0]: a, b = b, a
    k = a[0] + b[0]; A, B = a[1], b[1]
    if k == 'pp': return bool(A[5] & B[5]) and math.hypot(A[2] - B[2], A[3] - B[3]) < 1e-3
    if k == 'pt': return B[5] in A[5] and seg_point(B, A[2], A[3]) <= A[4] + B[4] / 2
    if k == 'pv': return math.hypot(A[2] - B[0], A[3] - B[1]) <= A[4] + B[2]
    if k == 'tv': return seg_point(A, B[0], B[1]) <= B[2] + A[4] / 2
    if k == 'vv': return math.hypot(A[0] - B[0], A[1] - B[1]) <= A[2] + B[2]
    if A[5] != B[5]: return False
    r = (A[4] + B[4]) / 2
    return min(seg_point(A, B[0], B[1]), seg_point(A, B[2], B[3]), seg_point(B, A[0], A[1]), seg_point(B, A[2], A[3])) <= r


# ---- KiCad ----
def lisp(text):
    out, stack = [], []; cur = out
    for m in re.finditer(r'\(|\)|"((?:\\.|[^"\\])*)"|[^\s()]+', text):
        t = m.group()
        if t == '(': new = []; cur.append(new); stack.append(cur); cur = new
        elif t == ')': cur = stack.pop()
        else: cur.append(m.group(1) if t[0] == '"' else t)
    return out[0]


def sub(x, key): return [y for y in x if isinstance(y, list) and y and y[0] == key]


def kicad(path):
    top = lisp(path.read_text()); number = {n[1]: n[2] for n in sub(top, 'net') if len(n) > 2}; parts = {}; pins = defaultdict(list); metal = defaultdict(Metal)
    def net(x):
        n = sub(x, 'net')
        return None if not n else n[0][-1] if len(n[0]) > 2 or n[0][1] not in number else number[n[0][1]]
    copper = {l[1] for l in sub(top, 'layers')[0][1:] if l[1].endswith('.Cu')}
    for f in sub(top, 'footprint'):
        t = {p[1]: p[2] for p in sub(f, 'property') if len(p) > 2}; t.update({p[1].capitalize(): p[2] for p in sub(f, 'fp_text')})
        ref = t.get('Reference', '?'); parts[ref] = t.get('Value', ''); at = [float(v) for v in sub(f, 'at')[0][1:]]; rot = math.radians(at[2] if len(at) > 2 else 0)
        for p in sub(f, 'pad'):
            n = net(p)
            if not n: continue
            q = [float(v) for v in sub(p, 'at')[0][1:3]]; s = [float(v) for v in sub(p, 'size')[0][1:3]]
            x = at[0] + q[0] * math.cos(rot) + q[1] * math.sin(rot); y = at[1] - q[0] * math.sin(rot) + q[1] * math.cos(rot)
            lay = set(sub(p, 'layers')[0][1:]); lay = copper if '*.Cu' in lay else lay & copper; fn = sub(p, 'pinfunction')
            name = p[1] + (':' + fn[0][1] if fn else ''); pins[n].append((ref, name)); metal[n].pads.append((ref, name, x, y, min(s) / 2, frozenset(lay)))
    for s in sub(top, 'segment') + sub(top, 'arc'):
        metal[net(s)].tracks.append((*map(float, sub(s, 'start')[0][1:3]), *map(float, sub(s, 'end')[0][1:3]), float(sub(s, 'width')[0][1]), sub(s, 'layer')[0][1]))
    for v in sub(top, 'via'): metal[net(v)].vias.append((*map(float, sub(v, 'at')[0][1:3]), float(sub(v, 'size')[0][1]) / 2))
    return parts, pins, metal


# ---- Eagle ----
def eagle(path):
    b = ET.parse(path).getroot().find('.//board'); parts = {}; pins = defaultdict(list); metal = defaultdict(Metal); place = {}
    pack = {(l.get('name'), p.get('name')): p for l in b.find('libraries') for p in l.iter('package')}
    for e in b.find('elements'):
        r = e.get('rot', 'R0'); mir = 'M' in r; ang = math.radians(float(re.sub('[A-Z]', '', r))) * (-1 if mir else 1)      # Eagle turns first, then mirrors
        parts[e.get('name')] = e.get('value'); place[e.get('name')] = (e, mir, ang)
    for s in b.find('signals'):
        n = s.get('name')
        for c in s.findall('contactref'):
            e, mir, ang = place[c.get('element')]; pad = next(p for p in pack[e.get('library'), e.get('package')] if p.get('name') == c.get('pad') and p.tag in ('pad', 'smd'))
            x, y = float(pad.get('x')), float(pad.get('y')); x = -x if mir else x
            X = float(e.get('x')) + x * math.cos(ang) - y * math.sin(ang); Y = float(e.get('y')) + x * math.sin(ang) + y * math.cos(ang)
            if pad.tag == 'smd': lay = {'16' if (pad.get('layer') == '1') == mir else '1'}; reach = min(float(pad.get('dx')), float(pad.get('dy'))) / 2
            else: lay = {str(i) for i in range(1, 17)}; reach = float(pad.get('diameter') or float(pad.get('drill')) + .3) / 2
            pins[n].append((c.get('element'), c.get('pad'))); metal[n].pads.append((c.get('element'), c.get('pad'), X, Y, reach, frozenset(lay)))
        for w in s.findall('wire'):
            if int(w.get('layer')) <= 16: metal[n].tracks.append((*(float(w.get(k)) for k in ('x1', 'y1', 'x2', 'y2', 'width')), w.get('layer')))
        for v in s.findall('via'): metal[n].vias.append((float(v.get('x')), float(v.get('y')), float(v.get('diameter') or float(v.get('drill')) + .2) / 2))
    return parts, pins, metal


def schematic(path):
    """Pins of each net according to the KiCad schematic, by kicad-cli. Output goes to build/resetstop."""
    out = TOP / 'build/resetstop' / (path.stem + '.net'); out.parent.mkdir(parents=True, exist_ok=True)
    # kicad-cli rewrites the .kicad_prl file beside any schematic it opens, so it only ever sees a copy. The first version changed three vendor files.
    copy = out.parent / 'copy' / path.parent.name; shutil.rmtree(copy, ignore_errors=True); shutil.copytree(path.parent, copy)
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '-o', str(out), str(copy / path.name)], check=True, capture_output=True)
    return {sub(n, 'name')[0][1]: sorted((sub(p, 'ref')[0][1], sub(p, 'pin')[0][1]) for p in sub(n, 'node')) for n in sub(sub(lisp(out.read_text()), 'nets')[0], 'net')}


def one(d, name):
    hit = [n for n in d if n and n.split('/')[-1] == name]
    if len(hit) != 1: raise KeyError((name, hit))
    return hit[0]


def board(pcb, sch):
    parts, pins, metal = (eagle if pcb.endswith('.brd') else kicad)(HW / pcb); s = schematic(HW / sch) if sch else None; out = {'file': pcb}
    for key, name in WANT.items():
        n = one(pins, name); g = metal[n].groups()
        out[key] = dict(net=n, pads=[f'{r}.{p} {parts[r]}'.strip() for r, p in sorted(set(pins[n]))], copper_groups=len(g), biggest_group=g[0])
        if s: out[key]['schematic_agrees'] = {(r, p) for r, p in s[one(s, name)]} == {(r, p.split(':')[0]) for r, p in pins[n]}
    conn = sorted({r for r, v in parts.items() if r.startswith('SWD')}); out['swd'] = {p.split(':')[0]: n for n, v in pins.items() for r, p in v if r in conn}
    bulk = [r for v in (n for n in pins if n.split('/')[-1] in ('V+', 'VIN', 'V_IN')) for r, p in pins[v] if r[0] == 'C']; out['bulk_capacitors'] = sorted({f'{r} {parts[r]}' for r in bulk})
    return out


def main():
    out = {k: board(*v) for k, v in BOARDS.items()}
    (HERE / 'nets.json').write_text(json.dumps(out, indent=1) + '\n')
    for k, b in out.items():
        print('==', k, b['swd'], '\n   bulk', b['bulk_capacitors'])
        for w in WANT: print('  ', w, 'in', b[w]['copper_groups'], 'piece(s)', b[w]['pads'], b[w].get('schematic_agrees'))


if __name__ == '__main__': main()
