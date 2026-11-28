"""A reference CAN FD frame encoder in plain Python, written separately from the Verilog (can_fd.v) and used to
check it bit for bit. Base format (11-bit identifier) only.

It shares its author with the Verilog, so agreeing with it proves little by itself. What gives it weight is
reference_check.py: this encoder reproduces 270 frames recorded from a commercial CAN interface exactly.
"""
POLY17, POLY21 = 0x3685B, 0x302899
DLC_LEN = [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64]


def crc(bits, poly, width):
    reg = 1 << (width - 1)                                   # starts as a 1 followed by zeros
    for b in bits:
        top = (reg >> (width - 1)) & 1
        reg = (reg << 1) & ((1 << width) - 1)
        if top ^ b:
            reg ^= poly & ((1 << width) - 1)
    return reg


def frame_bits(ident, dlc, data, brs=1, esi=0, ack=0):
    """[(bit, speed)] from the start bit to the last end-of-frame bit; speed is 'n' (slow), 'd' (fast),
    'up' for the BRS bit and 'down' for the CRC delimiter, during which the rate changes. ack is the level of the
    ACK slot (0 when a receiver acknowledges)."""
    n = DLC_LEN[dlc]
    assert len(data) == n
    head = [0] + [(ident >> i) & 1 for i in range(10, -1, -1)] + [0, 0, 1, 0, brs, esi] + [(dlc >> i) & 1 for i in (3, 2, 1, 0)]
    body = head + [(byte >> i) & 1 for byte in data for i in range(7, -1, -1)]
    stuffed, run, last, count, brs_at = [], 0, None, 0, None
    for i, b in enumerate(body):
        stuffed.append(b)
        if i == 16 and brs:
            brs_at = len(stuffed) - 1                        # where the BRS bit landed once stuff bits are in
        run = run + 1 if b == last else 1
        last = b
        if run == 5 and i != len(body) - 1:                  # no stuff bit after the very last one: a fixed one follows anyway
            stuffed.append(1 - b); last = 1 - b; run = 1; count += 1
    gray = (count % 8) ^ ((count % 8) >> 1)
    sc = [(gray >> 2) & 1, (gray >> 1) & 1, gray & 1]
    sc.append(sc[0] ^ sc[1] ^ sc[2])                         # even parity
    width, poly = (17, POLY17) if n <= 16 else (21, POLY21)
    value = crc(stuffed + sc, poly, width)
    payload = sc + [(value >> i) & 1 for i in range(width - 1, -1, -1)]
    field, prev = [], stuffed[-1]
    for i, b in enumerate(payload):
        if i % 4 == 0:
            field.append(1 - prev); prev = 1 - prev          # fixed stuff bit: the opposite of the bit before
        field.append(b); prev = b
    out = [(b, "n" if (brs_at is None or i < brs_at) else "up" if i == brs_at else "d") for i, b in enumerate(stuffed)]
    fast = "d" if brs else "n"
    out += [(b, fast) for b in field]
    out.append((1, "down" if brs else "n"))                  # CRC delimiter
    out += [(ack, "n"), (1, "n")] + [(1, "n")] * 7           # ACK slot, ACK delimiter, end of frame
    return out, count, value


def samples(bits, nbt=36, nsp=29, dbt=18, dsp=13):
    """The frame as a list of levels, one per clock."""
    width = {"n": nbt, "d": dbt, "up": nsp + (dbt - dsp), "down": dsp + (nbt - nsp)}
    out = []
    for b, speed in bits:
        out += [b] * width[speed]
    return out
