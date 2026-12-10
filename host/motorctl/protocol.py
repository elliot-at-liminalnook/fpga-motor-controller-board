"""The frames of fpga/dual/rtl/can_regs2.v, as bytes. Nothing here touches a bus.

The protocol (read from can_regs2.v's header and its state machine, 2026-12-10):

  * CAN FD frames, 11-bit identifier, no bit-rate switch, three data bytes.
  * To channel 1 the identifier is 0x100, to channel 2 it is 0x110 (dual_top.v: CAN_ID + 16 x channel).
  * The three bytes are: address, high byte, low byte. The address is six bits (0 to 63).
        top bit of the first byte set   = WRITE the 16-bit value to that register; nothing is sent back
        top bit of the first byte clear = READ; the value bytes are ignored
  * A read is answered with one frame, identifier + 1 (0x101 or 0x111), three bytes: the first byte exactly as it was
    sent, then the register's high byte and low byte.
  * Any other identifier or length is ignored by the registers (the CAN controller still acknowledges the frame).

The Verilog calls this a PLACEHOLDER PROTOCOL: there is no sequence number and no check beyond CAN's own checksum.
"""
from dataclasses import dataclass

BASE_ID = 0x100          # dual_top.v, parameter CAN_ID (marked PLACEHOLDER there)
ID_STEP = 16             # dual_top.v: .ID(CAN_ID + 16 * n)
WRITE_BIT = 0x80
ADDRESS_MASK = 0x3F      # can_regs2.v looks at addr[5:0]


@dataclass(frozen=True)
class Frame:
    """One CAN FD frame: an 11-bit identifier and its data bytes. brs is the bit-rate switch (this board: never)."""
    can_id: int
    data: bytes
    fd: bool = True
    brs: bool = False

    def __post_init__(self):
        if not 0 <= self.can_id <= 0x7FF:
            raise ValueError(f"identifier {self.can_id:#x} does not fit 11 bits")
        object.__setattr__(self, "data", bytes(self.data))

    def __str__(self):
        return f"{self.can_id:03X} [{len(self.data)}] {self.data.hex(' ').upper()}"


def command_id(channel):
    """The identifier a channel (1 or 2) listens to."""
    if channel not in (1, 2):
        raise ValueError(f"the board has channels 1 and 2, not {channel!r}")
    return BASE_ID + ID_STEP * (channel - 1)


def reply_id(channel):
    """The identifier a channel answers a read with."""
    return command_id(channel) + 1


def _address(address):
    if not isinstance(address, int) or not 0 <= address <= ADDRESS_MASK:
        raise ValueError(f"register address {address!r} is not 0 to {ADDRESS_MASK}")
    return address


def raw16(value):
    """A register value as the 16 bits that go on the wire. Accepts -32768 to 65535 (signed or unsigned)."""
    if not isinstance(value, int):
        raise TypeError(f"a register value is a whole number, not {value!r}")
    if not -32768 <= value <= 65535:
        raise ValueError(f"{value} does not fit 16 bits")
    return value & 0xFFFF


def signed16(raw):
    """16 bits read as a signed number."""
    raw &= 0xFFFF
    return raw - 65536 if raw & 0x8000 else raw


def write_frame(channel, address, value):
    """The frame that writes value to a register."""
    v = raw16(value)
    return Frame(command_id(channel), bytes([WRITE_BIT | _address(address), v >> 8, v & 0xFF]))


def read_frame(channel, address):
    """The frame that asks for a register. The answer comes as reply_id(channel)."""
    return Frame(command_id(channel), bytes([_address(address), 0, 0]))


def parse_reply(frame):
    """(channel, address, value 0..65535) if this frame is a channel's answer to a read, else None."""
    if not frame.fd or len(frame.data) != 3:
        return None
    for channel in (1, 2):
        if frame.can_id == reply_id(channel):
            first = frame.data[0]
            if first & WRITE_BIT:
                return None                      # the board never answers a write
            return channel, first & ADDRESS_MASK, (frame.data[1] << 8) | frame.data[2]
    return None
