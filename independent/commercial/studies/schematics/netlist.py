"""Read a published board design into one simple shape, without running anything from it.

board.parts[ref] = value          board.nets[net] = [(ref, pin), ...]
Readers: Eagle .sch (XML), KiCad .kicad_pcb (any version). Standard library only.
A pin is named "number" or "number:function" when the file gives a function.
"""
import re, xml.etree.ElementTree as ET
from collections import defaultdict

TOKEN = re.compile(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)')


class Board:
    def __init__(self, parts, nets):
        self.parts = parts
        self.nets = {k: sorted(set(v)) for k, v in nets.items()}

    def find(self, name):
        """Nets whose last path element equals name."""
        hit = [n for n in self.nets if n.split('/')[-1] == name]
        if len(hit) != 1:
            raise KeyError(f'{name}: {hit}')
        return hit[0]

    def on(self, net):
        return [(r, p, self.parts.get(r, '')) for r, p in self.nets[net]]

    def pin(self, ref, pin):
        """Net on a pin, matched on number or function."""
        for n, v in self.nets.items():
            for r, p in v:
                if r == ref and (p == pin or pin in p.split(':')):
                    return n
        return None

    def through(self, ref, net):
        """Other nets of a two-pin part."""
        return sorted({n for n, v in self.nets.items() for r, _ in v if r == ref and n != net})


def sexpr(text):
    stack = [[]]
    for m in TOKEN.finditer(text):
        if m[2] == '(':
            stack.append([])
        elif m[2] == ')':
            x = stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(m[1] if m[1] is not None else m[3])
    return stack[0][0]


def _kids(x, key):
    return [y for y in x if isinstance(y, list) and y and y[0] == key]


def kicad_pcb(path):
    parts, nets = {}, defaultdict(list)
    with open(path, encoding='utf-8', errors='replace') as f:
        tree = sexpr(f.read())
    for fp in _kids(tree, 'footprint') + _kids(tree, 'module'):
        text = {t[1]: t[2] for t in _kids(fp, 'fp_text') if len(t) > 2}
        text.update({t[1].lower(): t[2] for t in _kids(fp, 'property') if len(t) > 2 and isinstance(t[2], str)})
        ref = text.get('reference', '?')
        parts[ref] = text.get('value', '') or fp[1]
        for pad in _kids(fp, 'pad'):
            for n in _kids(pad, 'net'):
                f = _kids(pad, 'pinfunction')
                if n[-1]:
                    nets[n[-1]].append((ref, pad[1] + (':' + f[0][1] if f else '')))
    return Board(parts, nets)


def eagle(path):
    sch = ET.parse(path).getroot().find('.//schematic')
    parts = {p.get('name'): p.get('value') or p.get('deviceset') or '' for p in sch.find('parts')}
    nets = defaultdict(list)
    for n in sch.iter('net'):
        for r in n.iter('pinref'):
            nets[n.get('name')].append((r.get('part'), r.get('pin')))
    return Board(parts, nets)


def load(path):
    return eagle(path) if str(path).endswith('.sch') else kicad_pcb(path)
