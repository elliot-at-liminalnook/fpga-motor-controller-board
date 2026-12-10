"""The real Verilog as a transport, for the tests: fpga/dual/rtl/can_regs2.v with fpga/can/can_fd.v inside it,
turned into a program by Verilator (can_regs2_harness.cpp is its main loop) and driven one clock at a time.

A frame from the library goes in as levels on can_rx, 36 clocks to a bit (motorctl/canfd_bits.py). The module's
can_tx is watched at every clock. This class plays the part of the bus and of the host's CAN adapter:
  * it checks that the module ACKNOWLEDGED each frame sent to it (pulled the ACK slot dominant), and raises if not;
  * when the module starts a frame of its own, it reads it bit by bit, pulls the ACK slot dominant as an adapter
    would, checks the checksum, and hands the frame to recv().

Not covered, because it is all one clock with no wire: a second clock that runs a little fast or slow, edges that
are not square, two nodes starting at once (arbitration), noise. Those are fpga/can/check.py's and
fpga/dual/tests/test_can_fd.py's subject, not this file's.
"""
import collections
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from motorctl import canfd_bits                      # noqa: E402
from motorctl.transport import Transport, TransportError   # noqa: E402

RTL = [ROOT / "fpga/dual/rtl/can_regs2.v", ROOT / "fpga/can/can_fd.v"]
NBT, NSP = canfd_bits.NBT, canfd_bits.NSP
LATE = 6          # clocks the module may be behind the tester (two input flip-flops, an output flip-flop, margin)


def verilator():
    """(command, extra environment) or None: from the PATH, or the copy of Arch's package under the home folder."""
    found = shutil.which("verilator")
    if found:
        return [found], {}
    home = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
    if (home / "bin/verilator").exists():
        return [str(home / "bin/verilator")], {"VERILATOR_ROOT": str(home / "share/verilator")}
    return None


def build(directory=None, rtl=RTL, can_id=None, name=None):
    """Compile the harness; returns the program's path. directory: where (default: a new temporary folder).
    can_id: build the registers for another identifier (-GID=...), as dual_top.v does for channel 2.
    rtl, name: build other Verilog files under another name (the tests' planted faults)."""
    tool = verilator()
    if tool is None:
        raise RuntimeError("Verilator is not installed")
    directory = pathlib.Path(directory or tempfile.mkdtemp(prefix="motorctl-verilog-"))
    directory.mkdir(parents=True, exist_ok=True)
    name = name or ("regs" if can_id is None else f"regs_{can_id:x}")
    cmd, env = tool
    args = cmd + ["--cc", "--exe", "--build", "-j", "4", "-O2", "-Wno-fatal", "--top-module", "can_regs2",
                  "-Mdir", str(directory / f"obj_{name}"), "-o", str(directory / name)]
    if can_id is not None:
        args.append(f"-GID=11'h{can_id:x}")
    run = subprocess.run(args + [str(f) for f in rtl] + [str(HERE / "can_regs2_harness.cpp")],
                         capture_output=True, text=True, env={**os.environ, **env})
    if run.returncode != 0:
        raise RuntimeError("the Verilator build failed:\n" + (run.stdout + run.stderr)[-3000:])
    return directory / name


class VerilogBus(Transport):
    def __init__(self, exe):
        self.p = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self._queue = collections.deque()
        self.clocks = 0
        self.acked = 0             # frames the module acknowledged
        self.replies = 0           # frames the module sent
        self.reply_bits = []       # the bits of the module's last frame
        self.reset()

    def reset(self):
        """The module's reset, then 20 quiet bit times (a CAN node waits for a quiet bus before it joins in)."""
        self._cmd("s 1 8"); self._cmd("s 0 8")
        self.clocks += 16
        self._queue.clear()
        self.idle(20)
        self.outputs()                     # start the three pulse counts from zero

    def _cmd(self, line):
        self.p.stdin.write(line + "\n"); self.p.stdin.flush()
        out = []
        while True:
            got = self.p.stdout.readline()
            if got == "":
                raise RuntimeError("the simulation stopped")
            got = got.rstrip("\n")
            if got == ".":
                break
            if got.startswith("E "):
                raise RuntimeError(f"harness: {got[2:]} (command {line[:40]!r})")
            out.append(got)
        return out

    def play(self, levels):
        """Tester levels, one per clock -> the module's can_tx at each."""
        text = levels if isinstance(levels, str) else "".join(map(str, levels))
        tx = self._cmd("p " + text)[0][2:]
        self.clocks += len(text)
        return tx

    def idle(self, bits):
        """Leave the bus alone for this many bit times; if the module starts a frame in them, receive it."""
        tx = self.play("1" * (bits * NBT))
        at = tx.find("0")
        if at >= 0:
            self._receive(tx[at:])
            return True
        return False

    def set(self, name, value):
        self._cmd(f"i {name} {value}")

    def pulse(self, name):
        self._cmd(f"l {name}"); self.clocks += 1

    def outputs(self):
        return {k: int(v) for k, v in (item.split("=") for item in self._cmd("o")[0].split()[1:])}

    # ---- Transport
    def send(self, frame):
        bits, ack_at = canfd_bits.encode(frame, ack=1)
        tx = self.play(canfd_bits.levels(bits)) + self.play("1" * LATE)
        slot = tx[ack_at * NBT:(ack_at + 1) * NBT + LATE]
        outside = tx[:ack_at * NBT] + tx[(ack_at + 1) * NBT + LATE:]
        if "0" in outside:
            raise TransportError(f"the module drove the bus during {frame} outside the ACK slot: an error flag")
        if "0" not in slot:
            raise TransportError(f"the module did not acknowledge {frame}")
        self.acked += 1
        self.idle(3)                       # the intermission: nobody may start before it is over
        for _ in range(4):                 # then give the registers time to answer (they take a few clocks)
            if self.idle(4):
                break

    def _receive(self, seen):
        """seen: can_tx from the clock the module's start bit began. Read on, bit by bit, to the end of its frame."""
        trace, bits = seen, []
        if len(trace) % NBT:
            trace += self.play("1" * (NBT - len(trace) % NBT))
        while True:
            while len(trace) < (len(bits) + 1) * NBT:
                trace += self.play("1" * NBT)
            bits.append(int(trace[len(bits) * NBT + NSP]))
            try:
                done = canfd_bits.parse(bits)
            except canfd_bits.BitError as e:
                raise TransportError(f"the module sent a frame that does not parse: {e}; bits {''.join(map(str, bits))}")
            if done:
                break
            if len(bits) > 700:
                raise TransportError("the module's frame never ended")
        frame, ack_at, esi = done
        assert ack_at == len(bits) and len(trace) == ack_at * NBT
        for k, b in enumerate(bits):
            if trace[k * NBT:(k + 1) * NBT] != str(b) * NBT:
                raise TransportError(f"bit {k} of the module's frame is not 36 clocks of one level")
        tail = self.play("0" * NBT) + self.play("1" * (11 * NBT))      # the ACK, then delimiter, end of frame, intermission
        if "0" in tail[:NBT]:
            raise TransportError("the module drove its own ACK slot dominant")
        if "0" in tail[NBT:]:
            raise TransportError("the module drove the bus after its frame was acknowledged (an error flag or a repeat)")
        if esi:
            raise TransportError("the module's frame says it is error-passive")
        self.reply_bits = bits + [0, 1] + [1] * 7
        self.replies += 1
        self._queue.append(frame)

    def recv(self, timeout=0.0):
        if not self._queue and timeout:
            self.idle(8)
        return self._queue.popleft() if self._queue else None

    def close(self):
        if self.p.poll() is None:
            self.p.stdin.close()
            self.p.wait(timeout=5)
