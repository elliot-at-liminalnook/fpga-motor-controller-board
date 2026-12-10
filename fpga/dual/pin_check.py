"""build.py part 4: is every port of the placed design on the ball board/dual/circuit.py gives it?

Kept apart from build.py so that tests/test_build_pins.py can plant faults in it without a five-minute build.

THREE TABLES ARE COMPARED, port by port (one bit of a bus is one port, "inh[0]"):
  placed   where nextpnr put each pin buffer (its NEXTPNR_BEL in build/tang25k_pnr.json), turned into a ball through
           apicula's own pin table for the package (pnr_facts.py, "balls"). A buffer is tied to its port through the
           net on its pad side (the bits of the top's port), not through the buffer's name.
  cst      the IO_LOC lines of the .cst nextpnr was given.
  circuit  board/dual/circuit.py's table (make_cst.table()), the board's own wiring, and the clock's E2, which is on
           the module, not the board (make_cst.CLOCK_BALL; Sipeed's schematic of the module, p3).
FAILS when: the routed file does not have exactly one module; a pin buffer is not on exactly one port bit; a port of
the design has no buffer; a buffer was not put where it was TOLD (BEL_STRENGTH below 5); placed differs from cst;
placed differs from circuit; circuit.py lists a pin the design does not have, or the design has a pin circuit.py
does not list.
WHY BOTH cst AND circuit: a .cst with two balls swapped is obeyed by nextpnr, so placed and cst agree; only the
comparison with circuit.py sees it. And placed against cst is what shows nextpnr dropped or overrode a line.
BEL_STRENGTH: nextpnr marks how firmly each cell is held to its place. Gowin's packer binds a pin buffer that has a
place from the .cst with STRENGTH_LOCKED = 5 (nextpnr 0.11.1 source: himbaechel/uarch/gowin/pack_io.cc, bind_io;
common/kernel/nextpnr_base_types.h gives the numbers; the placer's own choices are weaker, 3 or less).

NOT CHECKED HERE: the pin settings (build.py does those separately), and whether apicula's pin table is right for the
part (it is the only open one; Gowin's UG985 pin list is read by test_cst.py for the banks).
"""
import re

LOCKED = 5


def cst_balls(text):
    return dict(re.findall(r'IO_LOC\s+"([^"]+)"\s+(\w+)\s*;', text))


def check(modules, cst_text, circuit_rows, clock, ball_at, pending=None):
    """[(key, passed, text)]. modules: the routed JSON's "modules"; circuit_rows: make_cst.table(); clock: (port, ball);
    ball_at: {bel: ball} from apicula's table; pending: {port: why} of make_cst.PENDING, ports the board has and the RTL
    is known not to have yet: missing, they are printed as OPEN, not failed."""
    pending = pending or {}
    out = []
    if len(modules) != 1:
        return [("module", False, f"the routed file has {len(modules)} modules ({sorted(modules)}); one was expected. Nothing else checked")]
    top = next(iter(modules.values()))
    out.append(("module", True, f"the routed file has one module, {next(iter(modules))!r}"))
    bit_port = {bit: (f"{port}[{i}]" if len(p["bits"]) > 1 else port) for port, p in top["ports"].items() for i, bit in enumerate(p["bits"])}
    placed, weak, odd, buffers = {}, [], [], 0
    for name, cell in top["cells"].items():
        if cell["type"] not in ("IBUF", "OBUF", "TBUF", "IOBUF"):
            continue
        buffers += 1
        pad = "I" if cell["type"] == "IBUF" else "IO" if cell["type"] == "IOBUF" else "O"
        ports = [bit_port[b] for b in cell["connections"].get(pad, []) if b in bit_port]
        if len(ports) != 1:
            odd.append(f"{name} is on {ports or 'no port'}")
            continue
        if ports[0] in placed:
            odd.append(f"{ports[0]} has two buffers")
        bel = cell["attributes"].get("NEXTPNR_BEL", "nowhere")
        placed[ports[0]] = ball_at.get(bel, f"? ({bel})")
        strength = int(str(cell["attributes"].get("BEL_STRENGTH", "0")), 2) if set(str(cell["attributes"].get("BEL_STRENGTH", "0"))) <= {"0", "1"} \
            else int(cell["attributes"]["BEL_STRENGTH"])
        if strength < LOCKED:
            weak.append(f"{ports[0]} ({strength})")
    unbuffered = sorted(set(bit_port.values()) - set(placed))
    out.append(("buffers", not odd and not unbuffered,
                f"{buffers} pin buffers, each on exactly one port bit; every one of the design's {len(bit_port)} port bits has one"
                + (f"  NOT SO: {odd[:4]} {('no buffer: ' + str(unbuffered[:4])) if unbuffered else ''}" if odd or unbuffered else "")))
    out.append(("strength", not weak, f"every pin buffer was put where it was told (BEL_STRENGTH {LOCKED}, locked by the .cst)"
                + (f"  NOT SO: {weak[:4]}" if weak else "")))
    cst = cst_balls(cst_text)
    off = [f"{p}: placed on {placed[p]}, the .cst says {cst.get(p, 'nothing')}" for p in sorted(placed) if cst.get(p) != placed[p]]
    extra = sorted(set(cst) - set(placed))
    out.append(("cst", not off and not extra, f"every placed port is on the ball the .cst gives it ({len(placed)} ports, {len(cst)} IO_LOC lines)"
                + (f"  NOT SO: {(off + [f'{p}: in the .cst, not placed' for p in extra])[:4]}" if off or extra else "")))
    board = {port: ball for port, _, _, _, ball, _ in circuit_rows}
    board[clock[0]] = clock[1]
    off = [f"{p}: placed on {placed[p]}, circuit.py says {board[p]}" for p in sorted(placed) if p in board and board[p] != placed[p]]
    out.append(("circuit", not off, f"every placed port that circuit.py lists is on circuit.py's ball ({len(set(placed) & set(board))} ports)"
                + (f"  NOT SO: {off[:4]}" if off else "")))
    missing, unlisted = sorted(set(board) - set(placed)), sorted(set(placed) - set(board))
    excused = [p for p in missing if p in pending]
    missing = [p for p in missing if p not in pending]
    out.append(("listed", not missing and not unlisted, f"the design's pins and circuit.py's table are the same set ({len(board)} in circuit.py with the clock)"
                + (f"  NOT SO: in circuit.py, not a placed pin of the design: {missing}; placed, not in circuit.py: {unlisted}" if missing or unlisted else "")
                + (f"; OPEN, not yet in the RTL (make_cst.PENDING): {excused}" if excused else "")))
    return out
