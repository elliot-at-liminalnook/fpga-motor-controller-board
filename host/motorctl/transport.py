"""How frames get to the board and back. Three ways:

  LoopbackTransport    a board simulated in Python (simboard.py). Tested here.
  PythonCanTransport   a real CAN adapter through the python-can package. UNTESTED: python-can is not installed
                       on the machine this was written on, and no adapter or board was there either.
  (host/tests/verilog_bus.py is a third, for the tests only: the real Verilog, run by Verilator.)

A transport has three methods:
    send(frame)            put one frame on the bus; raise TransportError if that cannot be done
    recv(timeout) -> Frame or None     the next frame from the bus, or None after `timeout` seconds
    close()
send and recv may be called from two threads at once (the heartbeat thread sends while the caller waits).
"""
import collections
import threading

from .protocol import Frame


class TransportError(RuntimeError):
    pass


class Transport:
    def send(self, frame):
        raise NotImplementedError

    def recv(self, timeout=0.0):
        raise NotImplementedError

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class LoopbackTransport(Transport):
    """Frames go straight to a simulated board (anything with a .frame(Frame) -> list of Frames method) and its
    answers come straight back. No bits, no timing, no lost frames unless asked for with drop_next()."""

    def __init__(self, board):
        self.board = board
        self.sent = []                       # every frame sent, for tests
        self._queue = collections.deque()
        self._cond = threading.Condition()
        self._drop = 0
        self.closed = False

    def drop_next(self, n=1):
        """Lose the next n frames sent, as a broken cable would."""
        self._drop += n

    def send(self, frame):
        if self.closed:
            raise TransportError("the transport is closed")
        with self._cond:
            self.sent.append(frame)
            if self._drop:
                self._drop -= 1
                return
            for answer in self.board.frame(frame):
                self._queue.append(answer)
            self._cond.notify_all()

    def recv(self, timeout=0.0):
        with self._cond:
            if not self._queue and timeout:
                self._cond.wait(timeout)
            return self._queue.popleft() if self._queue else None

    def close(self):
        self.closed = True


class PythonCanTransport(Transport):
    """A real CAN adapter, through python-can (https://python-can.readthedocs.io, LGPL v3).

    UNTESTED AGAINST THE REAL PACKAGE. Written against python-can's interface as its author remembers it (can.Bus,
    can.Message, Bus.send, Bus.recv, Bus.shutdown, can.CanError); the documentation was not opened and the package
    is not installed. host/tests/test_controller.py runs this class against a stand-in written from the same
    memory, which shows only that the class has no slip of its own. Treat the first run on a real adapter as
    the test of this class.

    The bit rates are those of fpga/can/can_fd.v's defaults: 1 Mbit/s, and 2 Mbit/s for the data of a frame that
    switches rate (this protocol's frames do not). The sample point there is clock 29 of 36, 80.6 %.
    Example:  PythonCanTransport(interface="socketcan", channel="can0")
    """

    def __init__(self, interface="socketcan", channel="can0", bitrate=1_000_000, data_bitrate=2_000_000, **more):
        try:
            import can
        except ImportError as e:
            raise TransportError("the python-can package is not installed; it is needed for a real CAN adapter "
                                 "(use --sim, or install python-can from your distribution)") from e
        self._can = can
        self._bus = can.Bus(interface=interface, channel=channel, fd=True, bitrate=bitrate, data_bitrate=data_bitrate, **more)
        self._send_lock = threading.Lock()

    def send(self, frame):
        message = self._can.Message(arbitration_id=frame.can_id, is_extended_id=False, is_fd=frame.fd,
                                    bitrate_switch=frame.brs, data=frame.data)
        try:
            with self._send_lock:
                self._bus.send(message)
        except self._can.CanError as e:
            raise TransportError(f"the adapter would not send: {e}") from e

    def recv(self, timeout=0.0):
        try:
            message = self._bus.recv(timeout)
        except self._can.CanError as e:
            raise TransportError(f"the adapter failed while receiving: {e}") from e
        if message is None or message.is_error_frame or message.is_remote_frame or message.is_extended_id:
            return None
        return Frame(message.arbitration_id, bytes(message.data), fd=bool(message.is_fd), brs=bool(message.bitrate_switch))

    def close(self):
        self._bus.shutdown()
