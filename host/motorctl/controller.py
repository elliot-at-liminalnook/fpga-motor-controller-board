"""One motor channel of the board, in physical units: amperes, rpm, turns, volts.

    ch = Channel(transport, channel=1)
    with ch.heartbeat_running():
        ch.clear_faults()
        ch.enable()
        ch.set_torque(5.0)          # amperes of torque-making current
        ...
        ch.stop()

What the board needs from the host, and why the methods are shaped as they are (all read from the Verilog):

  * A HEARTBEAT (a write to register 5) at least every 10 ms while the motor runs (channel_core.v TIMEOUT = 200 PWM
    periods). If it stops, the board ramps the current to zero, switches off and sets the link-lost fault.
  * FAULTS ARE CLEARED ONLY WHILE THE CHANNEL IS OFF (safety.v: "clear_fault && state == OFF"). A clear sent while
    it is still ramping down is ignored without any sign. clear_faults() therefore stops, waits for OFF, clears,
    and reads back that the faults have gone.
  * THE RUN REQUEST IS REMEMBERED. Written while no heartbeat is arriving, it sits in the register, and the bridge
    starts when a heartbeat next arrives, with whatever current target is there. So enable() sends a heartbeat
    first and zeroes nothing by itself; stop() always writes the request away; and the heartbeat helper writes
    "stop" before it stops beating.
  * In speed and position modes register 1 is the current LIMIT, in torque mode it is the TARGET. The mode is
    changed in the order that never turns a limit into a torque: see _enter_mode.
"""
import contextlib
import json
import threading
import math
import time
from dataclasses import dataclass, asdict, field

from . import registers as R
from . import identify as ident
from .protocol import write_frame, read_frame, parse_reply, signed16
from .transport import TransportError

FORMAT = "motorctl-motor-1"


class NoReply(TransportError):
    pass


@dataclass
class MotorParameters:
    """What the board needs to know to drive one motor (registers 18, 19, 20, 3, 4, 29), with the physical figures
    they came from if identification gave them. Saved and loaded as JSON."""
    pole_pairs: int
    sensor_offset: int
    sensor_reversed: bool
    kp: int
    ki: int
    kff: int
    name: str = ""
    test_current_a: float = 0.0
    measured: dict = field(default_factory=dict)      # IdentifyResult.as_dict(), if there was one

    def check(self):
        if not 1 <= self.pole_pairs <= 63:
            raise ValueError(f"pole pairs {self.pole_pairs}: the register holds 1 to 63")
        if not 0 <= self.sensor_offset <= 8191:
            raise ValueError(f"sensor offset {self.sensor_offset}: the register holds 0 to 8191")
        for n in ("kp", "ki", "kff"):
            if not -32768 <= getattr(self, n) <= 32767:
                raise ValueError(f"{n} {getattr(self, n)} does not fit 16 bits")
        return self

    def to_json(self):
        return json.dumps({"format": FORMAT, **asdict(self)}, indent=2, sort_keys=True) + "\n"

    @classmethod
    def from_json(cls, text):
        d = json.loads(text)
        if d.pop("format", None) != FORMAT:
            raise ValueError(f"not a motor file of this program (its \"format\" is not {FORMAT!r})")
        known = {"pole_pairs", "sensor_offset", "sensor_reversed", "kp", "ki", "kff", "name", "test_current_a", "measured"}
        extra = set(d) - known
        if extra:
            raise ValueError(f"unknown entries in the motor file: {sorted(extra)}")
        return cls(**d).check()

    def save(self, path):
        with open(path, "w") as f:
            f.write(self.to_json())

    @classmethod
    def load(cls, path):
        with open(path) as f:
            return cls.from_json(f.read())


class Channel:
    def __init__(self, transport, channel=1, timeout=0.05, sleep=time.sleep, clock=time.monotonic):
        """timeout: seconds to wait for the answer to a read. sleep, clock: replaceable, for tests."""
        if channel not in (1, 2):
            raise ValueError("channel is 1 or 2")
        self.transport, self.channel, self.timeout = transport, channel, timeout
        self._sleep, self._clock = sleep, clock
        self._ask = threading.Lock()               # one question at a time
        self._beat = None
        self._beat_stop = threading.Event()
        self.heartbeat_error = None                # what stopped the heartbeat thread, if anything did
        self.heartbeats_sent = 0

    # ------------------------------------------------------------ registers
    def write(self, address, value):
        """Write a register (number or name). The board sends nothing back: use read() to check."""
        self.transport.send(write_frame(self.channel, self._addr(address), int(value)))

    def read(self, address):
        """Read a register: the 16 bits, 0 to 65535."""
        address = self._addr(address)
        with self._ask:
            while self.transport.recv(0) is not None:      # anything left from before is not the answer
                pass
            self.transport.send(read_frame(self.channel, address))
            deadline = self._clock() + self.timeout
            while True:
                left = deadline - self._clock()
                frame = self.transport.recv(max(left, 0.0))
                if frame is not None:
                    got = parse_reply(frame)
                    if got and got[0] == self.channel and got[1] == address:
                        return got[2]
                    continue                                # someone else's frame
                if left <= 0:
                    raise NoReply(f"channel {self.channel} did not answer a read of register {address} within {self.timeout * 1e3:.0f} ms")

    def read_signed(self, address):
        return signed16(self.read(address))

    def write_checked(self, address, value):
        """Write, read back, and raise if the register does not hold what was written."""
        address = self._addr(address)
        want = int(value) & R.REGISTERS[address].mask
        self.write(address, value)
        got = self.read(address)
        if got != want:
            raise TransportError(f"register {address} ({R.REGISTERS[address].name}) reads {got:#06x} after writing {want:#06x}")

    @staticmethod
    def _addr(address):
        if isinstance(address, str):
            return R.BY_NAME[address].address
        return address

    # ------------------------------------------------------------ heartbeat
    def heartbeat(self):
        self.write(5, 0)
        self.heartbeats_sent += 1

    def start_heartbeat(self, period=0.002):
        """Send a heartbeat every `period` seconds from a thread of its own. The board allows 10 ms between two;
        2 ms (what the simulations use) leaves room for three to be late or lost."""
        if period >= R.T_HEARTBEAT_LOST:
            raise ValueError(f"the board counts the link as lost after {R.T_HEARTBEAT_LOST * 1e3:.0f} ms: {period * 1e3:.1f} ms is too slow")
        if self._beat is not None:
            return
        self._beat_stop.clear()
        self.heartbeat_error = None
        self.heartbeat()                            # one at once, so the caller may enable straight away

        def beat():
            next_at = time.monotonic() + period
            while not self._beat_stop.wait(max(0.0, next_at - time.monotonic())):
                try:
                    self.heartbeat()
                except Exception as e:              # the thread must not die silently
                    self.heartbeat_error = e
                    return
                next_at = max(next_at + period, time.monotonic())

        self._beat = threading.Thread(target=beat, name=f"motorctl-heartbeat-{self.channel}", daemon=True)
        self._beat.start()

    def stop_heartbeat(self, stop_motor=True):
        """Stop the heartbeat thread. By default the run request is written away first, so the board stops by
        command and not by noticing the silence, and so no run request is left behind (see the module's text)."""
        if stop_motor:
            with contextlib.suppress(TransportError):
                self.stop()
        if self._beat is not None:
            self._beat_stop.set()
            self._beat.join()
            self._beat = None

    @contextlib.contextmanager
    def heartbeat_running(self, period=0.002):
        self.start_heartbeat(period)
        try:
            yield self
        finally:
            self.stop_heartbeat()

    def _check_beat(self):
        if self.heartbeat_error is not None:
            raise TransportError(f"the heartbeat thread stopped: {self.heartbeat_error}")

    # ------------------------------------------------------------ run, stop, faults
    def status(self):
        return R.decode_status(self.read(8))

    def startup(self):
        return R.Startup(self.read(33))

    def enable(self, wait=0.05):
        """Ask the bridge to run and wait until the board says it is (state RUN, gate driver awake).
        Raises if a fault is standing or it does not come up. A heartbeat must already be running."""
        self._check_beat()
        s = self.status()
        proof = self.startup()
        if not proof.passed or (s.state != 1 and not proof.ready_at_rest):
            raise TransportError(f"channel {self.channel} startup 0x{proof.raw:04x}: {proof.message}")
        if s.faults:
            raise TransportError(f"channel {self.channel} will not run: {', '.join(s.faults)} (clear_faults() first)")
        if not s.adc_ready:
            raise TransportError(f"channel {self.channel} will not run: the current converters are not ready")
        self.heartbeat()
        self.write(0, 1)
        deadline = self._clock() + wait
        while True:
            s = self.status()
            if s.state == 1 and s.awake:
                return s
            if self._clock() >= deadline:
                self.write(0, 0)                    # do not leave the request behind
                raise TransportError(f"channel {self.channel} did not start within {wait * 1e3:.0f} ms ({s.state_name}; "
                                     f"{', '.join(s.faults) or 'no fault shown: is the heartbeat running?'})")
            self._sleep(0.001)

    def stop(self):
        """Take the run request away. The board ramps the current to zero and then switches off."""
        self.write(0, 0)

    def wait_off(self, wait=0.5):
        """Wait until the channel is OFF. The ramp down takes up to 100 ms (channel_core.v RAMP_MAX = 2000
        periods), longer if the motor is being braked from above base speed."""
        deadline = self._clock() + wait
        while True:
            s = self.status()
            if s.state == 0:
                return s
            if self._clock() >= deadline:
                raise TransportError(f"channel {self.channel} is still {s.state_name} {wait:.1f} s after a stop")
            self._sleep(0.002)

    def clear_faults(self, wait=0.5):
        """Stop, wait until OFF, clear the faults, and check that they have gone. Returns the status after.
        Raises if a fault is still there: the cause is still present (or it is the gate driver's own fault line,
        which this command does not reset)."""
        self.stop()
        self.wait_off(wait)
        proof = self.startup()
        if proof.stage == 6:
            # This command requests another diagnostic only. Never send a
            # second clear automatically after an unsuccessful proof.
            self.write(0, 2)
            raise TransportError(f"channel {self.channel} failed startup ({proof.message}). "
                                 "Retest requested. Inspect the cause before a separate manual clear.")
        if proof.stage != 5 or (proof.raw & 0x101) != 0x101 or proof.raw & 0xF01C:
            raise TransportError(f"channel {self.channel} cannot clear yet: {proof.message}")
        self.write(0, 2)
        proof = self.startup()
        if not proof.ready_at_rest:
            raise TransportError(f"channel {self.channel} still inhibited: {proof.message}")
        s = self.status()
        if s.faults:
            raise TransportError(f"channel {self.channel} still shows {', '.join(s.faults)} after a clear")
        return s

    # ------------------------------------------------------------ targets
    def settings(self):
        return R.split_settings(self.read(6))

    def _change_settings(self, **changes):
        now = self.settings()
        now.update(changes)
        self.write_checked(6, R.settings_word(**now))

    def _limit(self, amps):
        if amps < 0:
            raise ValueError("a current limit is not negative")
        return R.amps_to_q15(amps)

    def set_torque(self, amps):
        """Torque mode: `amps` of torque-making current (across the magnets). Negative turns the other way."""
        raw = R.amps_to_q15(amps)
        if self.settings()["mode"] != R.MODE_TORQUE:
            self.write(1, 0)                       # still a limit here: a limit of 0 is "no current"
            self._change_settings(mode=R.MODE_TORQUE)
        self.write(1, raw)

    def set_link_action(self, action):
        """Select ramp, brake or settled position hold while disarmed.
        Cable power loss or physical stop always disables both bridges.
        Transfer a supported load to an independent brake before STOP.
        """
        if self.status().state != 0:
            raise TransportError("set the communication loss response while OFF")
        self._change_settings(link_action=action)

    def set_field_current(self, amps):
        """Current along the magnets (register 2). Normally 0; field weakening adds its own."""
        self.write(2, R.amps_to_q15(amps))

    def set_speed_ceiling(self, rpm, pole_pairs, peak_flux_vs, reserve_rpm):
        """While OFF, configure the earliest mechanical, emf or electrical cutoff.
        rpm is the maximum for this assembly. Use an upper bound on phase
        flux and a positive allowance for acceleration and measuring delay.
        """
        if not isinstance(pole_pairs, int) or not 1 <= pole_pairs <= 63:
            raise ValueError("expected 1 to 63 pole pairs")
        if not all(math.isfinite(x) and x > 0 for x in (rpm, peak_flux_vs, reserve_rpm)):
            raise ValueError("speed, flux and overshoot allowance must be finite and positive")
        emf_rpm = 58 * 30 / (math.pi * math.sqrt(3) * pole_pairs * peak_flux_vs)
        cap = min(rpm, emf_rpm, 2500 * 60 / pole_pairs, 19040) - reserve_rpm
        raw = math.floor(cap / 60 * R.CPR * R.T_SPEED)
        if not 1 <= raw <= 2599:
            raise ValueError("no speed margin left after overshoot allowance")
        if self.status().state != 0:
            raise TransportError("set the speed ceiling while OFF")
        if self.read(18) != pole_pairs:
            raise ValueError("pole pairs disagree with channel settings")
        self.write_checked(38, raw)
        return R.counts_per_ms_to_rpm(raw)

    def pack_budget(self):
        """Read separately sampled controller targets and the estimated DC input.
        Actual pack current and charge acceptance require external monitoring.
        """
        w=self.read(40)
        return dict(mode=("recovery","ready","boost","fault")[w>>14],
                    active=(w>>12)&3,remaining_s=(w&4095)*512/20000,
                    draw_a=R.q15_to_amps(self.read(41)),
                    estimated_a=R.q15_to_amps(self.read(42)),
                    charge_a=R.q15_to_amps(self.read(43)))

    def speed_guard(self):
        word = self.read(39)
        return dict(intervened=bool(word & 32768), electrical=bool(word & 16384),
                    mechanical=bool(word & 8192), uncalibrated=bool(word & 4096),
                    ceiling_rpm=R.counts_per_ms_to_rpm(word & 4095))

    def set_speed(self, rpm, limit_amps, g1=None, g2=None):
        """Speed mode: hold `rpm` (mechanical; the register's step is 7.32 rpm) with at most `limit_amps`.
        g1, g2: the motion loop's gains (motion.v), raw; left as they are if not given."""
        self._enter_mode(R.MODE_SPEED, R.rpm_to_counts_per_ms(rpm), self._limit(limit_amps), g1, g2)

    def set_position(self, turns, limit_amps, g1=None, g2=None):
        """Position mode: go to `turns` from where the board was reset (-4 to +4: the target register is 16 bits
        of counts, 8192 to a turn), with at most `limit_amps`."""
        self._enter_mode(R.MODE_POSITION, R.turns_to_counts(turns), self._limit(limit_amps), g1, g2)

    def _enter_mode(self, mode, target, limit, g1, g2):
        # Register 1 is the torque TARGET in torque mode and the LIMIT otherwise. Coming from torque mode it is
        # first written 0 (no torque), then the target and gains, then the mode (limit 0: still no current), and
        # only then the limit. At no step is a limit read as a torque.
        if self.settings()["mode"] != mode:
            self.write(1, 0)
        if g1 is not None:
            self.write(12, g1)
        if g2 is not None:
            self.write(13, g2)
        self.write(7, target)
        self._change_settings(mode=mode)
        self.write(1, limit)

    # ------------------------------------------------------------ limits and settings
    def set_battery_limits(self, draw_amps=None, charge_amps=None):
        """Request channel limits under the shared board budget. Draw zero
        selects the board allowance. Charge zero requests no regeneration.
        None preserves the previous setting. A pack with no charge headroom
        also needs physical reverse-current blocking and a working brake.
        """
        for address, amps in ((30, draw_amps), (31, charge_amps)):
            if amps is None:
                continue
            raw = self._limit(amps)
            if amps > 0 and raw == 0:
                raise ValueError(f"{amps} A is below one step and would round to zero")
            self.write_checked(address, raw)

    def thermistors(self):
        """Sequential snapshots, independent of the shutdown latch. See COOLING.md."""
        def reading(code):
            if not 0 <= code < 4050:
                state = "invalid or open input"
            elif code < 576:
                state = "shutdown range or shorted input"
            elif code <= 661:  # nominal board sensor at 75 C, curve 8509
                state = "near shutdown"
            elif code < 1280:
                state = "warm"
            else:
                state = "below warm threshold"
            return dict(code=code, state=state)
        return dict(board=reading(self.read(34)), motor=reading(self.read(35)))

    def thermal(self):
        """Two successive reads. The timer rounds down in 102.4 ms bins."""
        word = self.read(36)
        return dict(shutdown=bool(word & 0x8000), critical=bool(word & 0x4000),
                    warm=bool(word & 0x2000), boost=bool(word & 0x1000),
                    mode=("cooling", "available", "spending", "invalid")[(word >> 10) & 3],
                    remaining_s=(word & 1023) * 0.1024,
                    applied_a=R.q15_to_amps(self.read(37)))

    def set_winding_limit(self, amps, above_advised=False):
        """Register 32: the most current in the windings, torque and field weakening together. The board sets 60 A
        at reset; can_regs2.v records that at 76 A the ripple reached the board's 80 A hardware trip, so more than
        60 A is refused even with the deprecated override. Read thermal() for the applied cap."""
        if amps <= 0:
            raise ValueError("the winding limit must be above 0 (0 would allow no current at all)")
        if amps > R.I_MAX_ADVISED_A:
            raise ValueError(f"{amps} A is above the {R.I_MAX_ADVISED_A:.0f} A the board sets itself (see dual_top.v)")
        self.write_checked(32, R.amps_to_q15(amps))

    def set_field_weakening(self, amps):
        """The most current field weakening may spend, whole amps 0 to 255 (0 = none). Read channel_core.v's note
        on what field weakening costs before using it."""
        self._change_settings(field_weakening_amps=int(amps))

    def set_filters(self, current_filter_slow=None, phase_filter_in=None):
        changes = {k: bool(v) for k, v in (("current_filter_slow", current_filter_slow), ("phase_filter_in", phase_filter_in)) if v is not None}
        if changes:
            self._change_settings(**changes)

    def limits(self):
        return {"battery_draw_a": R.q15_to_amps(self.read(30)), "battery_charge_a": R.q15_to_amps(self.read(31)),
                "winding_a": R.q15_to_amps(self.read(32)), "field_weakening_a": self.settings()["field_weakening_amps"]}

    # ------------------------------------------------------------ measurements
    def measurements(self):
        """What the board reads now, in physical units. Each figure is a separate read, a few milliseconds apart."""
        return {"id_a": R.q15_to_amps(self.read(9)), "iq_a": R.q15_to_amps(self.read(10)),
                "speed_rpm": R.counts_per_ms_to_rpm(self.read(14)),
                "position_turns_mod_8": R.counts_to_turns(self.read(15)),
                "electrical_angle_deg": R.angle_to_degrees(self.read(11)),
                "bus_volts": R.vbus_code_to_volts(self.read(28))}

    # ------------------------------------------------------------ the motor's figures
    def motor_parameters(self, name="", measured=None, test_current_a=0.0):
        return MotorParameters(pole_pairs=self.read(18), sensor_offset=self.read(19), sensor_reversed=bool(self.read(20)),
                               kp=self.read_signed(3), ki=self.read_signed(4), kff=self.read_signed(29), name=name,
                               test_current_a=test_current_a, measured=measured or {})

    def apply_motor_parameters(self, p):
        """Write a motor's figures to the board and read each back. Refused unless the channel is OFF: changing
        the sensor offset or the gains under a running motor would jolt it."""
        p.check()
        s = self.status()
        if s.state != 0:
            raise TransportError(f"channel {self.channel} is {s.state_name}: stop it before loading a motor's figures")
        for address, value in ((18, p.pole_pairs), (19, p.sensor_offset), (20, int(p.sensor_reversed)), (3, p.kp), (4, p.ki), (29, p.kff)):
            self.write_checked(address, value)

    def read_identify_result(self):
        """Registers 21 to 29 and the figures identification loaded, turned into physical units."""
        g = self.read_signed
        return ident.convert(dv=g(21), di=g(22), tau=self.read(23), moved_low16=g(24), dvq=g(25), ds=g(26),
                             flags=self.read(27) & 0x1FF, vbus_code=self.read(28) & 0xFFF, pole_pairs=self.read(18),
                             sensor_offset=self.read(19), sensor_reversed=bool(self.read(20)), kp=g(3), ki=g(4), kff=g(29))

    def identify(self, test_current_a, timeout=5.0, settle=0.01):
        """Find out the motor (identify.v). THE MOTOR TURNS: it must be free to. Takes about 1.1 s.

        test_current_a is the one thing the board is told: a current that is safe for this motor. The channel
        must be OFF with no faults and a heartbeat running. Afterwards the channel is stopped, and the board
        holds the gains, pole pairs, sensor offset and direction it found.
        Returns an IdentifyResult; raises IdentifyError if the board did not finish or complained."""
        if test_current_a <= 0:
            raise ValueError("the test current must be above 0")
        raw = R.amps_to_q15(test_current_a)
        self._check_beat()
        s = self.status()
        if s.state != 0:
            raise IdentifyNotOff(f"channel {self.channel} is {s.state_name}: identification starts from OFF")
        self.write(1, 0); self.write(2, 0)
        self._change_settings(mode=R.MODE_TORQUE)
        self.write_checked(17, raw)
        self.enable()
        try:
            # After the gate driver's wake-up the board takes its zero-current readings: 40 more PWM periods, 2 ms
            # (channel_core.v, ZERO_SKIP + 32). The status word does not show when that is done, and a start sent
            # before it is answered with the "abandoned" flag. So: wait.
            self._sleep(settle)
            self.write(16, 1)
            deadline = self._clock() + timeout
            while True:
                self._check_beat()
                flags = self.read(27) & 0x1FF
                if flags & (ident.FLAG_DONE | ident.FLAG_ABANDONED):
                    break
                if self._clock() >= deadline:
                    raise ident.IdentifyError(f"identification did not finish within {timeout:.1f} s (flags {flags:#04x})")
                self._sleep(0.01)
        finally:
            self.stop()
        result = self.read_identify_result()
        if not result.ok:
            raise ident.IdentifyError("identification: " + "; ".join(result.complaints or ["no result"]))
        return result

    # ------------------------------------------------------------ bring-up
    def self_test(self, powered=False, bus_volts=(36.0, 60.0), log=None):
        """A bring-up sequence for a new board. Returns a list of (step, passed, what was seen); it does not
        stop at the first failure unless going on would be unsafe.

        Without powered=True nothing is enabled: it only talks to the registers (the bridge stays off).
        With powered=True it also enables the bridge with a current target of ZERO (the motor should not turn;
        the bridge does switch), checks the currents read near zero, then stops the heartbeat on purpose and
        checks that the board notices, switches off and reports the link-lost fault.
        """
        out = []

        def step(name, passed, seen):
            out.append((name, bool(passed), seen))
            if log:
                log(f"  {'PASS' if passed else 'FAIL'}  {name}: {seen}")
            return passed

        try:
            s = self.status()
        except NoReply as e:
            step("the board answers on CAN", False, str(e))
            return out
        step("the board answers on CAN", True, f"status 0x{s.raw:04X}")
        if not step("the channel is OFF to begin with", s.state == 0, s.state_name):
            return out
        step("the multiplier blocks passed their self-check (status bit 10)", not s.multiplier_bad, "failed" if s.multiplier_bad else "passed")
        step("the current converters are ready (status bit 8)", s.adc_ready, "ready" if s.adc_ready else "not ready")
        step("the gate driver reports no fault (status bit 5)", s.driver_ok, "no fault" if s.driver_ok else "FAULT line low")
        step("no fault is standing", not s.faults, ", ".join(s.faults) or "none")
        # registers keep what is written: three that do nothing while the channel is off and in torque mode
        if self.settings()["mode"] == R.MODE_TORQUE:
            kept = True
            for address in (7, 12, 13):
                before = self.read(address)
                for pattern in (0x5AA5, 0xA55A):
                    self.write(address, pattern)
                    kept &= self.read(address) == pattern
                self.write(address, before)
                kept &= self.read(address) == before
            step("registers 7, 12 and 13 keep what is written, and are put back", kept, "kept" if kept else "A WRITE DID NOT HOLD")
        else:
            step("registers 7, 12 and 13 keep what is written", False, "not tried: the channel is not in torque mode")
        proof = self.startup()
        step("startup test, manual clear and stationary check", proof.ready_at_rest, proof.message)
        volts = R.vbus_code_to_volts(self.read(28))
        step(f"the bus voltage reads between {bus_volts[0]:.0f} and {bus_volts[1]:.0f} V", bus_volts[0] <= volts <= bus_volts[1], f"{volts:.1f} V")
        lim = R.q15_to_amps(self.read(32))
        step("the winding current limit is above 0 and no more than 60 A", 0 < lim <= R.I_MAX_ADVISED_A + 0.01, f"{lim:.1f} A")
        id_a, iq_a = R.q15_to_amps(self.read(9)), R.q15_to_amps(self.read(10))
        step("with the bridge off both currents read within 2 A of zero", abs(id_a) < 2 and abs(iq_a) < 2, f"{id_a:+.2f} A, {iq_a:+.2f} A")
        if not powered:
            return out
        if not all(p for _, p, _ in out):
            step("the powered steps", False, "not tried: a step above failed")
            return out
        was_beating = self._beat is not None
        try:
            self.write(1, 0); self.write(2, 0)
            self.start_heartbeat()
            try:
                s = self.enable()
                step("the bridge enables with a zero current target", True, s.state_name)
            except TransportError as e:
                step("the bridge enables with a zero current target", False, str(e))
                return out
            self._sleep(0.02)
            s = self.status()
            id_a, iq_a = R.q15_to_amps(self.read(9)), R.q15_to_amps(self.read(10))
            step("it is still running 20 ms later, with no fault", s.state == 1 and not s.faults, f"{s.state_name}; {', '.join(s.faults) or 'no fault'}")
            step("switching, both currents read within 2 A of zero", abs(id_a) < 2 and abs(iq_a) < 2, f"{id_a:+.2f} A, {iq_a:+.2f} A")
            # now let the heartbeat stop, WITHOUT a stop command: the board must notice by itself
            self.stop_heartbeat(stop_motor=False)
            self._sleep(0.15)                       # 10 ms to notice, up to 100 ms to ramp down
            s = self.status()
            step("with the heartbeat stopped the board switches off and sets the link-lost fault",
                 s.state == 0 and s.fault_link, f"{s.state_name}; {', '.join(s.faults) or 'no fault'}")
            try:
                s = self.clear_faults()
                step("the fault clears", True, f"status 0x{s.raw:04X}")
            except TransportError as e:
                step("the fault clears", False, str(e))
        finally:
            with contextlib.suppress(TransportError):
                self.stop()
            self.stop_heartbeat(stop_motor=False)
            if was_beating:
                self.start_heartbeat()
        return out


class IdentifyNotOff(ident.IdentifyError):
    pass
