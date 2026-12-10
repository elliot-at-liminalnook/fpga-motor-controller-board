#!/usr/bin/env python3
"""The library's frames as bits on the wire, compared bit for bit with the project's reference encoder.

The reference is fpga/can/canfd_ref.py. It is the anchor because fpga/can/reference_check.py shows it reproduces
270 frames recorded from a commercial CAN interface exactly. motorctl/canfd_bits.py was written separately from
it. If the two give the same bits for every frame this protocol can carry, the library's idea of a frame is the
commercial interface's.

Compared: every register (0 to 63) x both channels x read and write x 14 values chosen to make stuff bits come and
go (runs of equal bits) - and the same for the replies; then 300 random frames of every length CAN FD allows.
Then the decoder (used to read the Verilog's answers in test_verilog.py): it reads back every frame, and refuses
a frame with any one bit turned over.

One frame is also written out here in full, so the layout can be followed by eye (the comment in section 1).

usage: test_frames.py
"""
import random
import sys

from common import ROOT, Report
sys.path.insert(0, str(ROOT / "fpga" / "can"))
import canfd_ref                                         # noqa: E402
from motorctl import canfd_bits as B                     # noqa: E402
from motorctl import protocol as P                       # noqa: E402

report = Report("motorctl: frames bit for bit against fpga/can/canfd_ref.py")
VALUES = [0x0000, 0xFFFF, 0x8000, 0x7FFF, 0x0001, 0x5555, 0xAAAA, 0x00FF, 0xFF00, 0x0F0F, 0x07C2, 0xFC1F, 0x364E, 0x1F1F]


def reference(frame, ack=1, brs=None):
    bits, count, value = canfd_ref.frame_bits(frame.can_id, B.DLC_LEN.index(len(frame.data)), list(frame.data),
                                              brs=int(frame.brs) if brs is None else brs, esi=0, ack=ack)
    return bits


# ---------------------------------------------------------------------------------------------------------------
print("1. One frame by eye: the heartbeat to channel 1, identifier 0x100, bytes 85 00 00")
# start 0 | identifier 0x100 = 001 0000 0000 | RRS 0, IDE 0, FDF 1, reserved 0, BRS 0, ESI 0 | length 3 = 0011 | 85 00 00
# Without stuff bits:  0 00100000000 001000 0011 10000101 00000000 00000000
# A stuff bit (shown in brackets) goes in after every five equal bits:
#   0 0 0 1 0 0 0 0 0 [1] 0 0 0 0 0 [1] 1 0 0 0 0 0 [1] 1 1 1 0 0 0 0 1 0 1 0 0 0 0 0 [1] 0 0 0 0 0 [1] 0 0 0 0 0 [1] 0
# (after the identifier's single 1 come eight 0s: a stuff bit after the fifth; the other three and the two 0s after
# the identifier make five more: another; and so on).
# Six stuff bits. The count field is 6 as Gray code (101) and a parity bit (0); the 17-bit checksum follows; each
# group of four of those 21 bits has a fixed stuff bit in front (six of them), then the delimiter, the ACK slot,
# its delimiter and seven end-of-frame bits: 52 + 21 + 6 + 10 = 89 bits. The checksum is not worked by hand here: the
# reference encoder is the check on it.
BY_EYE = "0001000001000001100000111100001010000010000010000010"
bits, ack_at = B.encode(P.write_frame(1, 5, 0))
text = "".join(map(str, bits))
report(text.startswith(BY_EYE), f"the first {len(BY_EYE)} bits (start bit to the last data bit, six stuff bits in) are the ones written out by hand")
tail = bits[len(BY_EYE):]
report(len(tail) == 21 + 6 + 10 and tail[1:4] == [1, 0, 1] and tail[4] == 0 and tail[0] == 1 - int(BY_EYE[-1]),
       f"then: a fixed stuff bit (the opposite of the last data bit), stuff count 101 = 6 in Gray code, parity 0; {len(bits)} bits in all")
report(ack_at == len(bits) - 9 and bits[ack_at - 1] == 1 and bits[ack_at:] == [1] * 9, "the ACK slot is the ninth bit from the end, left at 1 for the board to pull low")

# ---------------------------------------------------------------------------------------------------------------
print("2. Every frame of the protocol against the reference encoder")
n, bad = 0, []
for channel in (1, 2):
    for address in range(64):
        frames = [P.read_frame(channel, address)] + [P.write_frame(channel, address, v) for v in VALUES]
        frames += [P.Frame(P.reply_id(channel), bytes([address, v >> 8, v & 0xFF])) for v in VALUES]
        for f in frames:
            for ack in (0, 1):
                mine, at = B.encode(f, ack=ack)
                ref = reference(f, ack=ack)
                n += 1
                if mine != [b for b, s in ref] or B.levels(mine) != canfd_ref.samples(ref):
                    bad.append(str(f))
report(not bad, f"{n} frames (64 addresses x 2 channels x a read, 14 writes and 14 replies, ACK slot at 0 and at 1): the same bits, and the same level at every one of the 36 clocks of each bit"
       + (f"; {len(bad)} differ, first {bad[:3]}" if bad else ""))
lengths = sorted({len(B.encode(P.write_frame(c, a, v))[0]) for c in (1, 2) for a in range(64) for v in VALUES})
report(lengths[0] >= 77 and lengths[-1] <= 90, f"a command frame is {lengths[0]} to {lengths[-1]} bits with its stuff bits: {lengths[0]} to {lengths[-1]} microseconds at 1 Mbit/s")

# ---------------------------------------------------------------------------------------------------------------
print("3. 300 random frames of every length")
rng = random.Random(20261210)
bad, seen = [], set()
for k in range(300):
    size = B.DLC_LEN[k % 16]
    f = P.Frame(rng.randrange(0x800), bytes(rng.choice([0, 0xFF, rng.randrange(256)]) for _ in range(size)), brs=bool(k & 16))
    seen.add(size)
    mine, at = B.encode(f)
    if mine != [b for b, s in reference(f)]:
        bad.append(str(f)[:40])
report(not bad and len(seen) == 16, "300 frames, 0 to 64 bytes (both checksum lengths, 17 and 21 bits), half with the rate-switch bit set: the same bits" + (f"; {len(bad)} differ: {bad[:3]}" if bad else ""))
report.raises(ValueError, lambda: B.encode(P.Frame(0x100, bytes(9))), "a 9-byte frame is refused (CAN FD has no such length)")

# ---------------------------------------------------------------------------------------------------------------
print("4. The decoder reads them back, from the REFERENCE's bits, and refuses a damaged frame")
bad, n = [], 0
for channel in (1, 2):
    for address in range(0, 64, 3):
        for v in VALUES:
            f = P.Frame(P.reply_id(channel), bytes([address, v >> 8, v & 0xFF]))
            ref = [b for b, s in reference(f, ack=0)]
            got = B.parse(ref)
            n += 1
            if got is None or got[0] != f or ref[got[1]] != 0 or got[2] != 0:
                bad.append(str(f))
for k in range(100):
    f = P.Frame(rng.randrange(0x800), bytes(rng.randrange(256) for _ in range(B.DLC_LEN[k % 16])))
    got = B.parse([b for b, s in reference(f)])
    n += 1
    if got is None or got[0] != f:
        bad.append(str(f)[:40])
report(not bad, f"{n} frames from the reference encoder decode to the frame that went in, and the ACK slot is found" + (f"; {len(bad)} wrong: {bad[:3]}" if bad else ""))
f = P.Frame(0x101, bytes.fromhex("08 03 25"))
good, ack_at = B.encode(f, ack=0)
caught = missed = 0
for i in range(ack_at - 1):                                  # every bit up to the end of the checksum
    turned = list(good)
    turned[i] ^= 1
    try:
        got = B.parse(turned)
        if got is not None and got[0] == f:
            missed += 1                                      # read as the same frame in spite of the damage
        elif got is not None:
            missed += 1                                      # read as ANOTHER good frame: the worst case
        else:
            caught += 1                                      # no longer a whole frame (its length changed)
    except B.BitError:
        caught += 1
report(missed == 0, f"reply 101 [3] 08 03 25 with any one of its {ack_at - 1} bits turned over: refused or left unfinished {caught} times, taken as good {missed} times")
report(B.parse(good[:40]) is None and B.parse([]) is None, "half a frame is 'not finished yet', not an error")
levels = [1] * 50 + B.levels(good) + [1] * 100
report(B.sample(levels)[:len(good)] == good, "levels at 36 clocks a bit, taken at clock 29 of each from the first falling edge, give the bits back")

report.finish("frames with 29-bit identifiers and classic CAN frames (neither encoder makes them, the board uses neither); the levels "
              "of a frame that switches bit rate (the bits are compared, the timing of the fast part is not: this protocol never "
              "switches); and that the reference itself is right, which rests on fpga/can/reference_check.py and its 270 recorded frames.")
