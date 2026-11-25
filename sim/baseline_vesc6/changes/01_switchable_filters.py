#!/usr/bin/env python3
"""Change 01: add the switchable phase-voltage and current filters.

This script is the record of how kicad/ was changed. Run on the untouched
upstream project it produces our schematic, so the change can be repeated
and read line by line. It edits the KiCad files as text and refuses to
run twice.

What it does, in three schematic sheets:

  mcu.kicad_sch      names two microcontroller pins that upstream left
                     unused: PD2 becomes CURR_FILTER, PC13 becomes
                     PHASE_FILTER.
  DRV8301.kicad_sch  adds, on each phase voltage divider, a 100 nF
                     capacitor whose ground connection passes through an
                     analog switch (U11 to U13).
  power.kicad_sch    changes each current filter to 1 kOhm and 1 nF and
                     adds a 15 nF capacitor behind an analog switch
                     (U14 to U16).

Both circuits copy the official VESC 6 MK5 schematic (sheets 4 and 6).
Sources for every connection are in ../datasheet-log.md.

It does not touch the board file. The new parts are not placed or routed.
"""
import pathlib
import re
import sys
import uuid

KICAD = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent.parent / "kicad"
SYSTEM_LIB = pathlib.Path("/usr/share/kicad/symbols/74xGxx.kicad_sym")
SWITCH = "74LVC1G66"
SWITCH_ID = f"74xGxx:{SWITCH}"
SWITCH_FOOTPRINT = "Package_TO_SOT_SMD:SOT-23-5"
SWITCH_DATASHEET = "https://www.ti.com/lit/ds/symlink/sn74lvc1g66.pdf"
NAMESPACE = uuid.UUID("6f0c1a52-0b7e-4c57-9d1e-5a1d3f1c0e01")

G = 1.27  # KiCad's schematic grid, millimetres


def uid(*parts):
    """A repeatable identifier, so running the script twice gives the same file."""
    return str(uuid.uuid5(NAMESPACE, "/".join(str(p) for p in parts)))


def num(v):
    return f"{round(v, 4):g}"


def block_at(text, start):
    """Return the end index of the bracketed block that opens at text[start]."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError("unbalanced brackets")


def symbol_block(text, ref):
    """Return (start, end) of the placed symbol whose reference is ref."""
    i = text.index(f'(property "Reference" "{ref}"')
    start = text.rindex("\n\t(symbol\n", 0, i) + 1
    return start, block_at(text, start)


def fields_of(text, ref):
    start, end = symbol_block(text, ref)
    return dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', text[start:end]))


def prop(name, value, x, y, angle=0, hide=False, justify=None):
    effects = "(font (size 1.27 1.27))"
    if justify:
        effects += f" (justify {justify})"
    if hide:
        effects += " (hide yes)"
    return f'\t\t(property "{name}" "{value}" (at {num(x)} {num(y)} {angle}) (effects {effects}))\n'


class Sheet:
    def __init__(self, name):
        self.name = name
        self.path = KICAD / f"{name}.kicad_sch"
        self.text = self.path.read_text()
        self.instance_path = re.search(r'\(path "([^"]+)"', self.text)[1]
        self.new = []
        self.power_count = 0

    # --- pieces of schematic -------------------------------------------
    def symbol(self, lib_id, ref, value, x, y, angle=0, unit=1, pins=("1", "2"), fields=None,
               ref_at=None, value_at=None, text_angle=0, hide_value=False):
        fields = dict(fields or {})
        fields.pop("Reference", None)
        fields.pop("Value", None)
        rx, ry = ref_at or (x + 2.54, y - 1.27)
        vx, vy = value_at or (x + 2.54, y + 1.27)
        hidden_ref = ref.startswith("#")
        out = (
            f"\t(symbol\n\t\t(lib_id \"{lib_id}\")\n\t\t(at {num(x)} {num(y)} {angle})\n\t\t(unit {unit})\n"
            "\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n"
            f"\t\t(uuid \"{uid(self.name, ref, unit)}\")\n"
        )
        out += prop("Reference", ref, rx, ry, text_angle, hide=hidden_ref, justify="left")
        out += prop("Value", value, vx, vy, text_angle, hide=hide_value, justify="left")
        for key in ("Footprint", "Datasheet", "Description"):
            out += prop(key, fields.pop(key, ""), x, y, hide=True)
        for key, val in fields.items():
            out += prop(key, val, x, y, hide=True)
        for pin in pins:
            out += f'\t\t(pin "{pin}" (uuid "{uid(self.name, ref, unit, "pin", pin)}"))\n'
        out += (
            f'\t\t(instances (project "" (path "{self.instance_path}" (reference "{ref}") (unit {unit}))))\n\t)\n'
        )
        self.new.append(out)

    def power(self, net, x, y):
        self.power_count += 1
        ref = f"#PWR{POWER_BASE[self.name] + self.power_count:03d}"
        value_y = y + 5.08 if net == "GND" else y - 3.81
        self.symbol(f"power:{net}", ref, net, x, y, pins=("1",), ref_at=(x, y + 6.35), value_at=(x - 1.9, value_y))

    def wire(self, *points):
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            self.new.append(
                f"\t(wire (pts (xy {num(x1)} {num(y1)}) (xy {num(x2)} {num(y2)})) (stroke (width 0) (type default)) "
                f'(uuid "{uid(self.name, "wire", x1, y1, x2, y2)}"))\n'
            )

    def label(self, name, x, y):
        self.new.append(
            f'\t(label "{name}" (at {num(x)} {num(y)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) '
            f'(uuid "{uid(self.name, "label", name, x, y)}"))\n'
        )

    def global_label(self, name, x, y, shape):
        self.new.append(
            f'\t(global_label "{name}" (shape {shape}) (at {num(x)} {num(y)} 180) '
            "(effects (font (size 1.27 1.27)) (justify right)) "
            f'(uuid "{uid(self.name, "global", name, x, y)}") '
            '(property "Intersheetrefs" "${INTERSHEET_REFS}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))))\n'
        )

    def note(self, text, x, y):
        self.new.append(
            f'\t(text "{text}" (exclude_from_sim no) (at {num(x)} {num(y)} 0) '
            f'(effects (font (size 1.524 1.524)) (justify left bottom)) (uuid "{uid(self.name, "text", x, y)}"))\n'
        )

    # --- edits to what is already there --------------------------------
    def replace(self, old, new, count=1):
        if self.text.count(old) != count:
            raise ValueError(f"{self.name}: expected {count} of {old[:50]!r}, found {self.text.count(old)}")
        self.text = self.text.replace(old, new)

    def set_fields(self, ref, **changes):
        start, end = symbol_block(self.text, ref)
        block = self.text[start:end]
        for key, value in changes.items():
            block, n = re.subn(rf'(\(property "{re.escape(key)}" )"[^"]*"', lambda m: f'{m[1]}"{value}"', block)
            if n != 1:
                raise ValueError(f"{ref}: field {key} not found")
        self.text = self.text[:start] + block + self.text[end:]

    def add_switch_symbol(self):
        """Copy the switch's symbol from KiCad's own library into this sheet."""
        lib = SYSTEM_LIB.read_text()
        start = lib.index(f'\t(symbol "{SWITCH}"\n')
        definition = lib[start:block_at(lib, start + 1)]
        definition = definition.replace(f'(symbol "{SWITCH}"', f'(symbol "{SWITCH_ID}"', 1)
        definition = "\n".join("\t" + line for line in definition.splitlines()) + "\n"
        self.replace("\t(lib_symbols\n", "\t(lib_symbols\n" + definition)

    def save(self):
        end = self.text.rstrip().rindex(")")
        self.text = self.text[:end] + "".join(self.new) + ")\n"
        self.path.write_text(self.text)


# First free reference numbers in the upstream project.
POWER_BASE = {"DRV8301": 76, "power": 85}
PHASES = "ABC"


def switch_cell(sheet, x, y, ref, decoupling_ref, control, fields_100n):
    """The parts every switch needs: both halves of its symbol, supply and a decoupling capacitor.

    Pin positions follow the library symbol: pin 1 at the left, pin 2 at
    the right, pin 4 (control) below pin 1, pins 5 and 3 on the second unit.
    """
    fields = {"Footprint": SWITCH_FOOTPRINT, "Datasheet": SWITCH_DATASHEET,
              "Description": "Single analog switch, SOT-23-5 (TI package code DBV)"}
    sheet.symbol(SWITCH_ID, ref, SWITCH, x, y, pins=("1", "2", "4"), fields=fields,
                 ref_at=(x - 3.81, y - 7.62), value_at=(x - 3.81, y + 10.16))
    px = x + 24 * G
    sheet.symbol(SWITCH_ID, ref, SWITCH, px, y, unit=2, pins=("3", "5"), fields=fields,
                 ref_at=(px + 6.35, y - 7.62), value_at=(px, y), hide_value=True)
    sheet.power("VCC", px, y - 8 * G)
    sheet.power("GND", px, y + 8 * G)
    cx = px + 12 * G
    sheet.symbol("Device:C", decoupling_ref, "100n", cx, y, fields=fields_100n)
    sheet.wire((px, y - 8 * G), (cx, y - 8 * G), (cx, y - 3 * G))
    sheet.wire((cx, y + 3 * G), (cx, y + 8 * G), (px, y + 8 * G))
    # Control input, pin 4
    sheet.wire((x - 10 * G, y + 6 * G), (x - 14 * G, y + 6 * G))
    sheet.global_label(control, x - 14 * G, y + 6 * G, "input")


def main():
    mcu, drv, power = Sheet("mcu"), Sheet("DRV8301"), Sheet("power")
    if SWITCH_ID in drv.text:
        sys.exit("Change 01 is already applied.")

    fields_100n = fields_of(drv.text, "C28")
    fields_15n = fields_of(drv.text, "C22")
    imu = (KICAD / "IMU.kicad_sch").read_text()
    fields_1k = fields_of(imu, "R40")

    # --- Microcontroller: name the two control pins ---------------------
    start = mcu.text.index('\t(hierarchical_label "PD2"')
    mcu.text = mcu.text[:start] + mcu.text[block_at(mcu.text, start + 1):].lstrip("\n")
    start = mcu.text.index("\t(no_connect\n\t\t(at 121.92 135.89)")
    mcu.text = mcu.text[:start] + mcu.text[block_at(mcu.text, start + 1):].lstrip("\n")
    mcu.global_label("CURR_FILTER", 121.92, 140.97, "output")   # U1 pin 54, PD2
    mcu.global_label("PHASE_FILTER", 121.92, 135.89, "output")  # U1 pin 2, PC13

    # --- Phase voltage filter, on the gate driver sheet ------------------
    drv.replace('(paper "A4")', '(paper "A3")')
    drv.add_switch_symbol()
    x = 262 * G  # right of the upstream drawing, which fills the old A4 area
    drv.note("Switchable phase voltage filter (change 01)", x - 24 * G, 32 * G)
    drv.note("Circuit after VESC 6 MK5, sheet 4. PHASE_FILTER high = filter on.", x - 24 * G, 35 * G)
    for n, phase in enumerate(PHASES):
        y = (48 + 32 * n) * G
        ref = f"U{11 + n}"
        switch_cell(drv, x, y, ref, f"C{68 + n}", "PHASE_FILTER", fields_100n)
        # SENS_x -- capacitor -- switch pin 1; switch pin 2 -- ground
        drv.label(f"SENS_{phase}", x - 24 * G, y)
        drv.wire((x - 24 * G, y), (x - 18 * G, y))
        drv.symbol("Device:C", f"C{65 + n}", "100n", x - 15 * G, y, angle=90, fields=fields_100n,
                   ref_at=(x - 19 * G, y - 3 * G), value_at=(x - 15 * G, y - 3 * G), text_angle=90)
        drv.wire((x - 12 * G, y), (x - 10 * G, y))
        drv.wire((x + 8 * G, y), (x + 10 * G, y), (x + 10 * G, y + 4 * G))
        drv.power("GND", x + 10 * G, y + 4 * G)

    # --- Current filter, on the power sheet ------------------------------
    power.replace('(paper "A4")', '(paper "A3")')
    power.add_switch_symbol()
    power.note("Switchable current filter (change 01)", x - 24 * G, 32 * G)
    power.note("Circuit after VESC 6 MK5, sheet 6. CURR_FILTER high = slow filter.", x - 24 * G, 35 * G)
    for n, (phase, r, c) in enumerate(zip(PHASES, ("R35", "R36", "R37"), ("C29", "C30", "C45"))):
        power.set_fields(r, **{k: fields_1k[k] for k in ("Value", "Datasheet", "Description", "LCSC part no.", "Link", "MFP")})
        power.set_fields(c, **{"Value": "1n", "Datasheet": "", "Description": "Cap 1n 0603, part not yet chosen",
                               "LCSC part no.": "", "Link": "", "MFP": ""})
        y = (48 + 32 * n) * G
        ref = f"U{14 + n}"
        switch_cell(power, x, y, ref, f"C{74 + n}", "CURR_FILTER", fields_100n)
        # CURR_x -- switch pin 1; switch pin 2 -- capacitor -- ground
        power.label(f"CURR_{phase}", x - 24 * G, y)
        power.wire((x - 24 * G, y), (x - 10 * G, y))
        power.wire((x + 8 * G, y), (x + 10 * G, y), (x + 10 * G, y + 2 * G))
        power.symbol("Device:C", f"C{71 + n}", "15n", x + 10 * G, y + 5 * G, fields=fields_15n)
        power.power("GND", x + 10 * G, y + 8 * G)

    for sheet in (mcu, drv, power):
        sheet.save()
    print("Change 01 applied to", KICAD)


if __name__ == "__main__":
    main()
