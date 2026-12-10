#!/usr/bin/env python3
"""Writes the two constraint files for the FPGA on the module: which ball each signal is on, and how fast the clocks are.

  tang25k.cst   "physical constraints": for every port of rtl/tang25k_top.v, its ball and its pin settings
  tang25k.sdc   "timing constraints": the two clocks, 50 MHz in and 36 MHz from the PLL

WHERE THE BALLS COME FROM: board/dual/circuit.py, the table between TABLE-BEGIN and TABLE-END, which circuit.py
makes from its own data (constraint_table(); board/dual/check.py, part 6, holds the written table to the data). Nothing
about a ball is typed here except the clock's, E2, which is on the module and not in that table (circuit.py, "THE
FPGA'S CLOCK IS ON THE MODULE"; Sipeed's schematic of the module, p3).

THE SYNTAX, from Gowin's own guides (board/datasheet-log.md, "The FPGA's clock and constraint files"):
  IO_LOC "name" ball;                      SUG1018-1.7E, 2.1, p4 of 77; UG304-1.3.8E, 3.5.1, p8 of 130
  IO_PORT "name" attribute=value ...;      SUG1018 2.2, p5: several attributes in one statement, a space between them
  IO_TYPE=LVCMOS33                         UG304 3.5.2. Every bank used is at 3.3 V on this board (circuit.py)
  DRIVE=8                                  UG304 3.5.3. LVCMOS33 on the GW5A-25 offers 8/2/4/6/12/16 mA (DS1103-1.1.1E,
                                           table 2-5, p22 of 87)
  PULL_MODE=UP|DOWN|KEEPER|NONE            UG304 3.5.4: "NONE (high impedance)"
  create_clock -name -period -waveform     SUG940-2.0.5E, 5.2.1, p55 and p56 of 84: nanoseconds; get_ports, get_nets
NOT IN THOSE GUIDES, so written the usual way and NOT VERIFIED: the name of one bit of a bus ("inh[0]"); how a
comment line is written in either file (so neither file has any: this docstring is their explanation).

THE PIN SETTINGS, and why:
  every output   DRIVE=8 PULL_MODE=NONE. No pull of the pin's own: 17 of them have a 1.5 kohm pull-down on the board,
                 which a pull-up in the pin would work against; the chip selects have 2.2 kohm pull-ups on the board.
                 The heaviest load on a pin is such a pull-down held high: 3.3 V / 1.5 kohm = 2.2 mA, well inside 8 mA.
                 8 mA is the first value in Gowin's list. No reference for choosing it over 4: design decision.
  every input    PULL_MODE=UP. The lines with a resistor on the board have pull-ups there (nFAULT, MISO), so the
                 pin's own agrees with them; the others are driven by a part. adc_miso_b, the second converter's data
                 line, has no resistor on the board, and whether the converter drives it between readings was not
                 looked up: the pin's pull-up (400 uA at most: DS1103 table 3-16, as read in circuit.py) gives it
                 a level either way. No reference for needing it: design decision.
  clk50          PULL_MODE=NONE. The oscillator reaches the ball through a 10 nF capacitor (Sipeed's schematic p3); a
                 pull would shift the level it swings about. NOT VERIFIED: how the pin sets that level by itself.

THE CLOCKS: 50 MHz is 20 ns. 36 MHz is 27.7778 ns, written as 27.777, rounded DOWN so that the tool is asked for a
little more than is needed, never less. Both are plain create_clock statements, one on the port and one on the net the
PLL drives, so that nothing rests on a tool working the second out from the PLL's settings.
NOT VERIFIED: that nextpnr reads either file as written. It is not on this machine.

usage: make_cst.py        writes both files next to this script. test_cst.py fails if they differ from what this gives.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "board" / "dual"))
import circuit  # noqa: E402

TOP = HERE / "rtl" / "tang25k_top.v"
CLOCK_PORT, CLOCK_BALL, CLOCK_BANK = "clk50", "E2", 5
CLOCK_NET = "clk36"
PERIOD_IN, PERIOD_PLL = "20", "27.777"          # ns
DRIVE = 8
# the nets the board pulls down: the pin must not pull them up
PULLED_DOWN = {f"M{n}_{s}" for n in circuit.CHANNELS for s in circuit.PULLED_DOWN} | {"WDT_KICK"}


def table():
    """[(port, net, connector, pin, ball, bank)] from circuit.py's own table."""
    rows = []
    for line in circuit.constraint_table():
        m = re.fullmatch(r"#\s+(\S+)\s+(\S+)\s+(J\d) pin (\d+)\s+ball (\S+)\s+bank (\d+)", line)
        if not m:
            sys.exit(f"make_cst.py: cannot read this line of circuit.py's table: {line!r}")
        rows.append((m[1], m[2], m[3], int(m[4]), m[5], int(m[6])))
    return rows


def directions(text=None):
    """{port bit: 'input' or 'output'} read from the port list of tang25k_top.v."""
    text = TOP.read_text() if text is None else text
    ports = text[text.index("module tang25k_top"):]
    ports = re.sub(r"//[^\n]*", "", ports[:ports.index(");")])
    out = {}
    for way, width, names in re.findall(r"(input|output)\s+wire\s*(\[\d+:0\])?\s*([^;()]*?)(?=\s*(?:input|output|$))", ports):
        for name in filter(None, (n.strip() for n in names.split(","))):
            bits = [f"{name}[{i}]" for i in range(int(width[1:width.index(':')]) + 1)] if width else [name]
            out.update({b: way for b in bits})
    return out


def cst_text():
    way = directions()
    lines = [f'IO_LOC "{CLOCK_PORT}" {CLOCK_BALL};', f'IO_PORT "{CLOCK_PORT}" IO_TYPE=LVCMOS33 PULL_MODE=NONE;']
    for port, net, _, _, ball, _ in table():
        if port not in way:
            sys.exit(f"make_cst.py: {port} is in circuit.py's table and not a port of tang25k_top.v")
        lines.append(f'IO_LOC "{port}" {ball};')
        if way[port] == "output":
            lines.append(f'IO_PORT "{port}" IO_TYPE=LVCMOS33 DRIVE={DRIVE} PULL_MODE=NONE;')
        else:
            if net in PULLED_DOWN:
                sys.exit(f"make_cst.py: {port} ({net}) is an input and the board pulls it down: not thought of")
            lines.append(f'IO_PORT "{port}" IO_TYPE=LVCMOS33 PULL_MODE=UP;')
    return "\n".join(lines) + "\n"


def sdc_text():
    half_in, half_pll = float(PERIOD_IN) / 2, int(float(PERIOD_PLL) * 500) / 1000
    return (f"create_clock -name {CLOCK_PORT} -period {PERIOD_IN} -waveform {{0 {half_in:g}}} [get_ports {{{CLOCK_PORT}}}]\n"
            f"create_clock -name {CLOCK_NET} -period {PERIOD_PLL} -waveform {{0 {half_pll:g}}} [get_nets {{{CLOCK_NET}}}]\n")


if __name__ == "__main__":
    (HERE / "tang25k.cst").write_text(cst_text())
    (HERE / "tang25k.sdc").write_text(sdc_text())
    print(f"wrote tang25k.cst ({len(table()) + 1} ports) and tang25k.sdc")
