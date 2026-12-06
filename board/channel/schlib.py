"""Write a KiCad schematic from a plain description of a circuit.

The circuit is described in Python as a list of parts, each with a table
"pin -> net name" (see circuit.py). This module draws every part on a
grid and puts a short wire and a name label on every pin. Two pins are
connected when their labels carry the same name.

That makes a schematic nobody would call pretty. It is, however, exactly
the circuit that was described, it opens in KiCad, KiCad's electrical
rule check (ERC) runs on it, and the netlist KiCad exports from it is
what the board is built from.

Symbols come from KiCad's own libraries where they exist. For a chip
KiCad has no symbol for, one is generated from a pin table in pins/*.csv,
and each of those files names the datasheet page its pins were read from.
"""
import csv
import math
import pathlib
import re
import uuid

LIBS = pathlib.Path("/usr/share/kicad/symbols")
NAMESPACE = uuid.UUID("5b0c4a52-93f1-4e0e-8d0b-6d5f7c1e2a10")
G = 1.27  # KiCad's schematic grid, mm


def uid(*parts):
    """A repeatable id, so the same description always gives the same file."""
    return str(uuid.uuid5(NAMESPACE, "/".join(str(p) for p in parts)))


# ------------------------------------------------------------ reading symbols


def _chunk(text, start):
    """The text of the bracketed block that opens at text[start]."""
    depth, i, quoted = 0, start, False
    while i < len(text):
        c = text[i]
        if quoted:
            if c == "\\":
                i += 1
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        i += 1
    raise ValueError("unbalanced brackets")


def _library_symbol(lib, name):
    text = (LIBS / f"{lib}.kicad_sym").read_text()
    at = text.find(f'\n\t(symbol "{name}"')
    if at < 0:
        raise KeyError(f"{lib}:{name} is not in KiCad's library")
    return _chunk(text, at + 2)


def library_symbol(lib, name):
    """A symbol's definition, ready to embed in a schematic, with a derived symbol flattened onto its parent."""
    chunk = _library_symbol(lib, name)
    parent = re.search(r'\(extends "([^"]+)"\)', chunk)
    if parent:
        base = _library_symbol(lib, parent.group(1))
        base = base.replace(f'(symbol "{parent.group(1)}_', f'(symbol "{name}_')
        chunk = base.replace(f'(symbol "{parent.group(1)}"', f'(symbol "{name}"', 1)
    return chunk.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)


PIN = re.compile(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)\s*\(length ([-\d.]+)\)(.*?)\(name "((?:[^"\\]|\\.)*)"(.*?)\(number "([^"]*)"', re.S)


def symbol_pins(chunk, name):
    """[(unit, number, pin name, x, y, angle, electrical type)] for an embedded symbol definition."""
    pins = []
    for m in re.finditer(r'\(symbol "' + re.escape(name) + r'_(\d+)_(\d+)"', chunk):
        block = _chunk(chunk, m.start())
        for p in PIN.finditer(block):
            pins.append((int(m.group(1)), p.group(9), p.group(7), float(p.group(2)), float(p.group(3)), int(p.group(4)), p.group(1)))
    return pins


KICAD_TYPE = {"nc": "no_connect", "pwr": "power_in", "pwrout": "power_out", "in": "input", "out": "output", "od": "open_collector", "passive": "passive", "tri": "tri_state", "bidi": "bidirectional"}


def generated_symbol(lib, name, pin_file, overrides=None):
    """A plain rectangular symbol built from a pin table: half the pins down each side."""
    rows = [r for r in csv.reader(l for l in pathlib.Path(pin_file).read_text().splitlines() if l and not l.startswith("#"))]
    half = math.ceil(len(rows) / 2)
    height = (half + 1) * 2 * G
    width = 16 * G
    out = [f'(symbol "{lib}:{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
           f'(property "Reference" "U" (at 0 {height / 2 + 2 * G:.2f} 0) (effects (font (size 1.27 1.27))))',
           f'(property "Value" "{name}" (at 0 {-height / 2 - 2 * G:.2f} 0) (effects (font (size 1.27 1.27))))',
           '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
           '(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
           f'(symbol "{name}_0_1" (rectangle (start {-width / 2:.2f} {height / 2:.2f}) (end {width / 2:.2f} {-height / 2:.2f}) '
           '(stroke (width 0.254) (type default)) (fill (type background))))',
           f'(symbol "{name}_1_1"']
    for i, (number, pin_name, kind) in enumerate(rows):
        kind = (overrides or {}).get(pin_name, kind)
        left = i < half
        y = height / 2 - (1 + (i if left else i - half)) * 2 * G
        x = -(width / 2 + 2 * G) if left else width / 2 + 2 * G
        out.append(f'(pin {KICAD_TYPE[kind]} line (at {x:.2f} {y:.2f} {0 if left else 180}) (length {2 * G:.2f}) '
                   f'(name "{pin_name}" (effects (font (size 1.016 1.016)))) (number "{number}" (effects (font (size 1.016 1.016)))))')
    out.append(") (embedded_fonts no))")
    return "\n".join(out)


# ------------------------------------------------------------ writing a sheet


class Sheet:
    def __init__(self, title, paper="A1"):
        self.title, self.paper = title, paper
        self.root = uid("sheet", title)
        self.symbols = {}     # lib_id -> definition text
        self.items = []
        self.flags = 0

    def _symbol(self, lib_id, definition):
        self.symbols.setdefault(lib_id, definition)
        return self.symbols[lib_id]

    def _stub(self, key, x, y, angle, net):
        """A short wire out from a pin, with a label, or a no-connect mark if net is None."""
        if net is None:
            self.items.append(f'(no_connect (at {x:.2f} {y:.2f}) (uuid "{uid(key, "nc")}"))')
            return
        dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[angle]
        ex, ey = x + dx * 2 * G, y + dy * 2 * G
        turn = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[(dx, dy)]
        self.items.append(f'(wire (pts (xy {x:.2f} {y:.2f}) (xy {ex:.2f} {ey:.2f})) (stroke (width 0) (type default)) (uuid "{uid(key, "w")}"))')
        # a "global" label: its name is the net's name exactly, on the board as well as here
        self.items.append(f'(global_label "{net}" (shape passive) (at {ex:.2f} {ey:.2f} {turn}) (effects (font (size 1.016 1.016)) '
                          f'(justify {"right" if turn in (180, 270) else "left"})) (uuid "{uid(key, "l")}"))')

    def place(self, ref, lib_id, definition, x, y, nets, value="", footprint="", datasheet="", fields=None):
        """Draw one part at (x, y) and label each pin with its net. `nets` maps pin number to net name or None."""
        self._symbol(lib_id, definition)
        name = lib_id.split(":")[1]
        pins = symbol_pins(definition, name)
        units = sorted({u for u, *_ in pins if u > 0}) or [1]
        missing = {number for _, number, *_ in pins} - set(nets)
        if missing:
            raise ValueError(f"{ref}: no net given for pin(s) {sorted(missing)}")
        for k, unit in enumerate(units):
            ux = x + k * 40 * G
            props = [("Reference", ref, False), ("Value", value or name, False), ("Footprint", footprint, True), ("Datasheet", datasheet, True)]
            props += [(key, text, True) for key, text in (fields or {}).items()]
            text = [f'(symbol (lib_id "{lib_id}") (at {ux:.2f} {y:.2f} 0) (unit {unit}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) '
                    f'(uuid "{uid(ref, unit)}")']
            for i, (key, val, hide) in enumerate(props):
                text.append(f'(property "{key}" "{val}" (at {ux:.2f} {y - (8 + 2 * i) * G:.2f} 0) (effects (font (size 1.27 1.27))'
                            + (" (hide yes)" if hide else "") + "))")
            for u, number, _, px, py, angle, _ in pins:
                if u in (0, unit):
                    text.append(f'(pin "{number}" (uuid "{uid(ref, unit, number)}"))')
                    self._stub((ref, unit, number, px, py), ux + px, y - py, angle, nets[number])
            text.append(f'(instances (project "{self.title}" (path "/{self.root}" (reference "{ref}") (unit {unit})))))')
            self.items.append("\n".join(text))

    def power_flag(self, x, y, net):
        """Tell ERC that a net really is driven, where the driver is something ERC cannot see."""
        self.flags += 1
        self.place(f"#FLG{self.flags:02d}", "power:PWR_FLAG", library_symbol("power", "PWR_FLAG"), x, y, {"1": net}, value="PWR_FLAG")

    def note(self, x, y, text, size=2.0):
        self.items.append(f'(text "{text}" (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) (effects (font (size {size} {size})) (justify left bottom)) '
                          f'(uuid "{uid("note", x, y)}"))')

    def save(self, path):
        body = [f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{self.root}") (paper {self.paper if self.paper.startswith("\"") else chr(34) + self.paper + chr(34)})',
                f'(title_block (title "{self.title}"))', "(lib_symbols", *self.symbols.values(), ")", *self.items,
                '(sheet_instances (path "/" (page "1")))', "(embedded_fonts no))"]
        pathlib.Path(path).write_text("\n".join(body) + "\n")
