#!/usr/bin/env python3
"""Write channel.lpf, the file that tells the place-and-route tool (nextpnr-ecp5) which FPGA ball each port of
channel_top.v is on, and that every port is 3.3 V CMOS.

Nothing is typed here: the net on each ball is read from the board's circuit (board/channel/circuit.py, FPGA_BALLS),
which since 2026-11-29 describes a Lattice ECP5 (board/decisions.md, 33). The balls that are not ordinary pins are left
out: the configuration balls (the FPGA's own, before and while it loads), JTAG, and the two tied to ground.

usage: pins.py [--print]      (--print: write to the screen, not to the file)
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CHANNEL = HERE / "../../board/channel"
# Not ordinary pins (Lattice FPGA-TN-02039, sysCONFIG, pages 14 to 19; FPGA-DS-02012 page 48): the flash's clock is
# reached from the design only through the USRMCLK primitive, and the rest are configuration and JTAG balls.
DEDICATED = {"N9", "R9", "T9", "P9", "R10", "P10", "N10", "T10", "T11", "R11", "M10"}
ROWS = "ABCDEFGHJKLMNPRT"


def lines():
    sys.path.insert(0, str(CHANNEL))
    import circuit
    out = ["# Written by pins.py from board/channel/circuit.py (FPGA_BALLS). Do not edit: run pins.py."]
    for ball, net in sorted(circuit.FPGA_BALLS.items(), key=lambda kv: (ROWS.index(kv[0][0]), int(kv[0][1:]))):
        if ball in DEDICATED or not net or net == "GND":
            continue
        out.append(f'LOCATE COMP "{net}" SITE "{ball}";')
        out.append(f'IOBUF PORT "{net}" IO_TYPE=LVCMOS33;')
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    text = lines()
    if "--print" in sys.argv:
        sys.stdout.write(text)
    else:
        (HERE / "channel.lpf").write_text(text)
