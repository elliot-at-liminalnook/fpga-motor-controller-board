"""CAN FD frames as bits on the wire, and back. NOT needed with a real CAN adapter (the adapter does this).

It exists so that the library's frames can be played, clock by clock, into the real Verilog (host/tests/
test_verilog.py), and the Verilog's answers decoded. The encoder is checked bit for bit against the project's
reference encoder, fpga/can/canfd_ref.py (host/tests/test_frames.py); that file is the one that reproduces frames
recorded from a commercial interface. This one was written separately from it, from the frame layout below.

Base format (11-bit identifier), FD frames only. Terms: "dominant" is level 0 and wins on the bus, "recessive" is 1.
A "stuff bit" is an opposite bit the sender adds after five equal bits so receivers can keep time.

Layout:  start bit 0 | identifier, 11 bits | 0 | 0 | FDF 1 | 0 | BRS | ESI | length code, 4 bits | data
         (stuff bits added through all of that, except after the very last data bit)
         then: stuff count, 3 bits Gray code + parity | checksum, 17 bits (up to 16 data bytes) or 21
         (a fixed stuff bit before every fourth bit of that field, starting with the first)
         then: delimiter 1 | ACK slot | delimiter 1 | end of frame, seven 1s
"""
from .protocol import Frame

DLC_LEN = [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64]
POLY = {17: 0x1685B, 21: 0x102899}     # CRC-17 and CRC-21 of CAN FD, with the top bit; as in fpga/can/can_fd.v
NBT, NSP = 36, 29                      # clocks per bit and the clock the bit is taken at: can_fd.v's slow rate
HEAD = 22                              # bits before the data: start, 11, and 10 more


class BitError(ValueError):
    pass


def _crc(bits, width):
    mask, poly, reg = (1 << width) - 1, POLY[width] & ((1 << width) - 1), 1 << (width - 1)
    for b in bits:
        top = reg >> (width - 1)
        reg = (reg << 1) & mask
        if top ^ b:
            reg ^= poly
    return reg


def _dlc(n):
    if n not in DLC_LEN:
        raise ValueError(f"a CAN FD frame cannot carry {n} bytes")
    return DLC_LEN.index(n)


def encode(frame, ack=1, esi=0):
    """The frame's bits, one per bit time, from the start bit to the last end-of-frame bit.
    Returns (bits, index of the ACK slot). ack is the level this sender puts in the ACK slot (1: it leaves it for
    a receiver to pull low)."""
    if not frame.fd:
        raise ValueError("only CAN FD frames")
    dlc = _dlc(len(frame.data))
    plain = [0] + [(frame.can_id >> i) & 1 for i in range(10, -1, -1)] + [0, 0, 1, 0, int(frame.brs), esi]
    plain += [(dlc >> i) & 1 for i in range(3, -1, -1)]
    for byte in frame.data:
        plain += [(byte >> i) & 1 for i in range(7, -1, -1)]
    wire, run, stuffed = [], 0, 0
    for i, b in enumerate(plain):
        run = run + 1 if wire and wire[-1] == b else 1
        wire.append(b)
        if run == 5 and i < len(plain) - 1:
            wire.append(b ^ 1)
            run, stuffed = 1, stuffed + 1
    gray = (stuffed & 7) ^ ((stuffed & 7) >> 1)
    count = [(gray >> 2) & 1, (gray >> 1) & 1, gray & 1]
    count.append(count[0] ^ count[1] ^ count[2])
    width = 17 if len(frame.data) <= 16 else 21
    check = _crc(wire + count, width)
    tail = count + [(check >> i) & 1 for i in range(width - 1, -1, -1)]
    for i, b in enumerate(tail):
        if i % 4 == 0:
            wire.append(wire[-1] ^ 1)
        wire.append(b)
    wire.append(1)
    ack_at = len(wire)
    wire += [ack, 1] + [1] * 7
    return wire, ack_at


def levels(bits, nbt=NBT):
    """Bits as levels, one per clock (no bit-rate switch)."""
    out = []
    for b in bits:
        out += [b] * nbt
    return out


def sample(levels_, nbt=NBT, nsp=NSP):
    """Levels, one per clock, as bits: from the first 1 -> 0 edge, one bit every nbt clocks, taken nsp clocks in.
    For a frame with no bit-rate switch from a sender on the same clock (the simulation)."""
    start = None
    for i in range(1, len(levels_)):
        if levels_[i - 1] == 1 and levels_[i] == 0:
            start = i
            break
    if start is None:
        if levels_ and levels_[0] == 0:
            start = 0
        else:
            return []
    return [levels_[t] for t in range(start + nsp, len(levels_), nbt)]


def parse(bits):
    """Read a frame from its bits (as encode() gives them). Returns None if the bits stop before the checksum's
    delimiter, else (Frame, index of the ACK slot, esi). Raises BitError on a broken stuff rule, a wrong stuff
    count, a wrong checksum or a format this code does not read."""
    pos, run, last, stuffed, plain, wire_end = 0, 0, None, 0, [], None
    need = HEAD
    while len(plain) < need:
        if pos >= len(bits):
            return None
        b = bits[pos]; pos += 1
        if run == 5:                                  # this one is a stuff bit
            if b == last:
                raise BitError(f"six equal bits at bit {pos - 1}: a stuff error")
            last, run, stuffed = b, 1, stuffed + 1
            continue
        run = run + 1 if b == last else 1
        last = b
        plain.append(b)
        if len(plain) == HEAD:
            if plain[0] != 0:
                raise BitError("no start bit")
            if plain[12:16] != [0, 0, 1, 0]:
                raise BitError(f"not a base-format CAN FD frame (control bits {plain[12:16]})")
            need = HEAD + 8 * DLC_LEN[int("".join(map(str, plain[18:22])), 2)]
    wire_end = pos
    n = (need - HEAD) // 8
    width = 17 if n <= 16 else 21
    tail, prev = [], bits[pos - 1]
    for i in range(4 + width):
        if i % 4 == 0:
            if pos >= len(bits):
                return None
            if bits[pos] == prev:
                raise BitError(f"fixed stuff bit wrong at bit {pos}")
            prev = bits[pos]; pos += 1
        if pos >= len(bits):
            return None
        tail.append(bits[pos]); prev = bits[pos]; pos += 1
    if pos >= len(bits):
        return None
    if bits[pos] != 1:
        raise BitError("the checksum's delimiter is not 1")
    gray = (stuffed & 7) ^ ((stuffed & 7) >> 1)
    count = [(gray >> 2) & 1, (gray >> 1) & 1, gray & 1]
    count.append(count[0] ^ count[1] ^ count[2])
    if tail[:4] != count:
        raise BitError(f"stuff count field {tail[:4]} but {stuffed} stuff bits were seen ({count})")
    got = int("".join(map(str, tail[4:])), 2)
    want = _crc(list(bits[:wire_end]) + tail[:4], width)
    if got != want:
        raise BitError(f"checksum {got:#x}, worked out {want:#x}")
    ident = int("".join(map(str, plain[1:12])), 2)
    data = bytes(int("".join(map(str, plain[HEAD + 8 * k:HEAD + 8 * k + 8])), 2) for k in range(n))
    return Frame(ident, data, fd=True, brs=bool(plain[16])), pos + 1, plain[17]
