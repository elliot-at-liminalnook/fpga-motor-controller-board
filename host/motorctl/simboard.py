"""A board simulated in Python, for the loop-back transport: enough to try the host software with no hardware.

Two layers, and they deserve different amounts of trust:

  RegisterModel   what can_regs2.v does with a frame: which registers exist, which bits a write keeps, what a
                  read answers. host/tests/test_verilog.py runs the same frames through this and through the real
                  Verilog and compares every answer, so this layer is CHECKED AGAINST THE VERILOG.

  SimChannel      a crude stand-in for everything behind the registers (channel_core.v, safety.v, identify.v,
                  the motor): run and stop, the heartbeat timeout, faults and clearing them, and an
                  identification that "measures" a pretend motor. It is NOT checked against the Verilog and is not
                  a motor simulation (that is sim/14_closed_loop). It exists so the host's sequences can be run.
"""
import math
import time

from . import registers as R
from .protocol import Frame, command_id, reply_id, WRITE_BIT, ADDRESS_MASK


class RegisterModel:
    """can_regs2.v's registers. Inputs the FPGA feeds in (status, currents, results) are plain attributes."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.reg = dict(R.RESET)               # the writable registers
        self.run_req = 0
        self.inputs = {a: 0 for a, r in R.REGISTERS.items() if r.access == "r"}
        self.pulses = []                       # ("clear_fault" | "heartbeat" | "ident_start") in the order they came

    def write(self, address, value):
        address &= ADDRESS_MASK
        value &= 0xFFFF
        status = self.inputs.get(8, 0)
        if status & 0x14 == 0x14:
            if address == 0 and not value & 1:
                self.run_req = 0
            return
        if address == 38 and (self.run_req or status & 4):
            return
        if address == 0:
            self.run_req = value & 1
            if value & 2:
                self.pulses.append("clear_fault")
        elif address == 5:
            self.pulses.append("heartbeat")
        elif address == 16:
            if value & 1:
                self.pulses.append("ident_start")
        elif address in self.reg:
            self.reg[address] = value & R.REGISTERS[address].mask

    def read(self, address):
        address &= ADDRESS_MASK
        if address in self.reg:
            return self.reg[address]
        return self.inputs.get(address, 0) & 0xFFFF       # 0, 5, 16 and anything above 39 read as 0

    def frame(self, channel, frame):
        """What this channel's registers do with a frame: a list of answers (none or one)."""
        if frame.can_id != command_id(channel) or len(frame.data) != 3 or not frame.fd:
            return []
        first, value = frame.data[0], (frame.data[1] << 8) | frame.data[2]
        if first & WRITE_BIT:
            self.write(first, value)
            return []
        v = self.read(first)
        return [Frame(reply_id(channel), bytes([first, v >> 8, v & 0xFF]))]


class PretendMotor:
    """The motor the simulated board "measures". The defaults are lesson 16's first motor (sim/16_identify/run.py)."""

    def __init__(self, resistance_ohm=0.039, inductance_h=16e-6, pole_pairs=7, flux_vs=8.27 / 270 / (1.5 * 7),
                 sensor_offset=6583, sensor_reversed=False):
        self.resistance_ohm, self.inductance_h, self.pole_pairs = resistance_ohm, inductance_h, pole_pairs
        self.flux_vs, self.sensor_offset, self.sensor_reversed = flux_vs, sensor_offset, sensor_reversed


class SimChannel:
    def __init__(self, clock, bus_volts=50.4, motor=None, heartbeat_timeout=R.T_HEARTBEAT_LOST, identify_seconds=1.1):
        self.clock, self.regs, self.motor = clock, RegisterModel(), motor or PretendMotor()
        self.bus_volts, self.heartbeat_timeout, self.identify_seconds = bus_volts, heartbeat_timeout, identify_seconds
        self.state, self.fault_over, self.fault_link, self.fault_sense, self.tripped = 0, False, False, False, False
        self.driver_ok, self.adc_ready, self.multiplier_bad = True, True, False
        # Begin these host-only scenarios after a healthy manual clear.
        # Actual startup timing and latching are tested against the RTL.
        self.regs.inputs.update({33:0x0B03, 34:2048, 35:2048, 36:566, 37:5958, 39:0x1199, 40:2265, 41:5957, 42:0, 43:0})
        self.last_heartbeat = None
        self.enabled_at = None
        self.ident_until = None
        self.position = 0.0                    # counts
        self.moved_at = clock()

    # -- behind the registers: crude, see the module's text
    def _advance(self):
        now = self.clock()
        for pulse in self.regs.pulses:
            if pulse == "heartbeat":
                self.last_heartbeat = now
            elif pulse == "clear_fault" and self.state == 0:
                self.fault_over = self.fault_link = self.fault_sense = self.tripped = False
            elif pulse == "ident_start":
                if self.state == 1 and self._awake(now):
                    self.ident_until = now + self.identify_seconds
                    for a in range(21, 28):
                        self.regs.inputs[a] = 0
                else:
                    self.regs.inputs[27] = 0x10                     # refused: "abandoned"
        self.regs.pulses.clear()
        alive = self.last_heartbeat is not None and now - self.last_heartbeat <= self.heartbeat_timeout
        if self.state != 0 and not alive:
            self.fault_link, self.state = True, 0                   # the real one ramps down first; this one is off at once
        faults = self.fault_over or self.fault_link or self.fault_sense or self.tripped or self.multiplier_bad or not self.driver_ok
        if self.state == 0 and self.regs.run_req and alive and not faults and self.adc_ready:
            self.state, self.enabled_at = 1, now
        elif self.state != 0 and (not self.regs.run_req or faults):
            self.state = 0
        if self.state == 0:
            self.enabled_at = None
            if self.ident_until is not None:
                self.ident_until, self.regs.inputs[27] = None, self.regs.inputs[27] | 0x10
        if self.ident_until is not None and now >= self.ident_until:
            self.ident_until = None
            self._finish_identify()
        self._measurements(now)

    def _awake(self, now):
        return self.enabled_at is not None and now - self.enabled_at >= 1.2e-3      # channel_core.v, WAKE: 1.2 ms

    def _measurements(self, now):
        reg, inp = self.regs.reg, self.regs.inputs
        mode = (reg[6] >> 2) & 3
        running = self.state == 1 and self._awake(now) and self.ident_until is None
        s16 = lambda v: v - 65536 if v & 0x8000 else v                               # noqa: E731
        limit = abs(s16(reg[32]))
        speed = 0
        if running and mode == 0:
            iq = max(-limit, min(limit, s16(reg[1])))
        elif running and mode == 1:
            iq, speed = 0, s16(reg[7])                                               # the speed asked for, at once
        else:
            iq = 0
        self.position += speed * (now - self.moved_at) / R.T_SPEED
        self.moved_at = now
        if running and mode == 2:
            self.position = float(s16(reg[7]))                                       # the position asked for, at once
        inp[9], inp[10] = (s16(reg[2]) if running else 0) & 0xFFFF, iq & 0xFFFF
        inp[14], inp[15] = speed & 0xFFFF, int(self.position) & 0xFFFF
        inp[11] = (int(self.position) - reg[19]) * reg[18] * 8 & 0xFFFF
        inp[28] = R.volts_to_vbus_code(self.bus_volts)
        inp[8] = R.encode_status(state=self.state, fault_over=self.fault_over, fault_link=self.fault_link,
                                 driver_ok=self.driver_ok, fault_sense=self.fault_sense, tripped=self.tripped,
                                 adc_ready=self.adc_ready, awake=self._awake(now), multiplier_bad=self.multiplier_bad)

    def _finish_identify(self):
        """Raw results a board would give for the pretend motor: the sums of identify.py, turned round."""
        m, reg, inp = self.motor, self.regs.reg, self.regs.inputs
        i_test = reg[17] - 65536 if reg[17] & 0x8000 else reg[17]
        if i_test <= 0:
            inp[27] = 0b00011                                                        # done, no current
            return
        code = R.volts_to_vbus_code(self.bus_volts)
        v_half = code * R.VBUS_PER_CODE / math.sqrt(3)
        r = m.resistance_ohm + 0.0032
        di = max(1, i_test // 4)                                                     # between the test current and 3/4 of it
        dv = int(round(r * di * R.FS_I / v_half))
        tau = int(round(m.inductance_h / r / R.T_PWM * 16))
        dvq = 3277 * 2                                                               # 10 % of half the bus, twice over: a round figure
        speed = dvq / 32768 * v_half / m.flux_vs                                     # electrical rad/s
        ds = max(1, int(round(speed / m.pole_pairs / (2 * math.pi) * R.CPR * 128 * R.T_PWM)))
        sign = -1 if m.sensor_reversed else 1
        inp[21], inp[22], inp[23] = dv & 0xFFFF, di & 0xFFFF, tau & 0xFFFF
        inp[24] = (sign * (6 * R.CPR // m.pole_pairs)) & 0xFFFF
        inp[25], inp[26], inp[27] = dvq & 0xFFFF, (sign * ds) & 0xFFFF, 0b00001
        # what identify.v loads into the registers (ident_load, ident_load_m, ident_load_f)
        reg[18], reg[19], reg[20] = m.pole_pairs & 0x3F, m.sensor_offset & 0x1FFF, int(m.sensor_reversed)
        reg[4] = max(1, min(32767, int(r * R.FS_I / v_half * 2 * math.pi * 1000 * R.T_PWM * 32768)))
        reg[3] = max(1, min(32767, int(m.inductance_h * R.FS_I / v_half * 2 * math.pi * 1000 * 4096)))
        reg[29] = max(0, min(32767, dvq * 4096 // (ds * m.pole_pairs)))                 # identify.v: dvq x 4096 / (ds x pairs)


class SimBoard:
    """Two simulated channels on one bus. clock: a function giving seconds (default time.monotonic); a test can
    pass its own and move time by hand."""

    def __init__(self, clock=time.monotonic, **channel_settings):
        self.channels = {1: SimChannel(clock, **channel_settings), 2: SimChannel(clock, **channel_settings)}

    def frame(self, frame):
        out = []
        for n, ch in self.channels.items():
            ch._advance()
            answers = ch.regs.frame(n, frame)
            if frame.can_id == command_id(n) and len(frame.data) == 3 and frame.data[0] & WRITE_BIT:
                ch._advance()                 # a write acts before the next frame
            out += answers
        return out
