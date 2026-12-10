#!/usr/bin/env python3
"""A FAILURE KEPT AS A CASE (found 2026-12-10 while writing test_verilog.py). It is expected to exit 1 until
fpga/can/can_fd.v is changed; it is not one of the host library's tests (its name does not start with test_).

What was seen. When can_fd.v finds an error in the FAST part of a frame that switches bit rate (BRS = 1), the
error flag it sends is 180 clocks long: five bit times at the slow rate (5 x 36). When it finds an error in a
frame that does not switch rate, the flag is 216 clocks: six bit times, every time.

Why six is expected. can_fd.v's own EFLAG state counts six bits, and its line 288 switches back to the slow rate
when an error is found ("fast <= 1'b0"); an error flag is six dominant bits at the slow rate, so that every node,
whatever it thought the frame was, sees a run too long to be data. NOT VERIFIED AGAINST THE STANDARD: ISO 11898-1
is not free and has not been read (fpga/can/README.md says the same of the whole controller). The likely cause,
from reading the code and not proven: the bit in progress when the error is found still ends on the fast rate's
timing, because the lengths bt_last and sp_last "follow fast one clock late" and the counter tq is not restarted.

Does it matter for this board? Little, as far as can be seen: can_regs2.v's protocol never switches rate, so the
host's frames never reach that path. It would matter on a bus shared with other CAN FD traffic that does switch.

The case: the frame 0x100 [3] 87 77 77 sent with BRS = 1 (levels from fpga/can/canfd_ref.py), with each bit from
the first data bit to the end of the checksum turned over in turn. For each: how long can_tx is dominant.
Known answer: 216 clocks every time.

usage: case_can_fd_error_flag.py        (one Verilator build, about 20 s)
"""
import collections
import os
import pathlib
import sys
import tempfile

from common import ROOT, Report
import verilog_bus as vb
sys.path.insert(0, str(ROOT / "fpga" / "can"))
import canfd_ref                                         # noqa: E402

report = Report("case: the length of can_fd.v's error flag after an error in the fast part of a frame")
if vb.verilator() is None:
    report(False, "Verilator is not installed")
    report.finish()
where = pathlib.Path(os.environ.get("MOTORCTL_BUILD") or tempfile.mkdtemp(prefix="motorctl-verilog-"))
bus = vb.VerilogBus(vb.build(where))
for brs in (0, 1):
    bits, count, crc = canfd_ref.frame_bits(0x100, 3, [0x87, 0x77, 0x77], brs=brs, esi=0, ack=1)
    seen = collections.Counter()
    for k in range(20, len(bits) - 12):                      # from the length code to the last checksum bit
        bus.reset()
        spoiled = list(bits)
        spoiled[k] = (spoiled[k][0] ^ 1, spoiled[k][1])
        tx = bus.play("".join(map(str, canfd_ref.samples(spoiled)))) + bus.play("1" * (30 * vb.NBT))
        seen[tx.count("0")] += 1
    report(set(seen) == {216}, f"BRS = {brs}: {sum(seen.values())} damaged frames; clocks of dominant in the error flag: "
           + ", ".join(f"{clocks} ({clocks / vb.NBT:g} bit times) x {n}" for clocks, n in sorted(seen.items())) + "; 216 expected every time")
bus.close()
report.finish("why (the cause above is a reading of the code, not a proof); what the standard says (not read); a real bus.")
