"""motorctl: host software for the two-channel motor controller board.

It speaks the CAN FD register protocol of fpga/dual/rtl/can_regs2.v. Start with host/README.md.

    from motorctl import Channel, LoopbackTransport, SimBoard
    ch = Channel(LoopbackTransport(SimBoard()), channel=1)
"""
from .protocol import Frame, write_frame, read_frame, parse_reply, command_id, reply_id          # noqa: F401
from .registers import REGISTERS, Status, decode_status, amps_to_q15, q15_to_amps                # noqa: F401
from .transport import Transport, LoopbackTransport, PythonCanTransport, TransportError          # noqa: F401
from .simboard import SimBoard, RegisterModel                                                      # noqa: F401
from .identify import IdentifyResult, convert, IdentifyError                                       # noqa: F401
from .controller import Channel, MotorParameters, NoReply                                          # noqa: F401
