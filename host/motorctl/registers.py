"""The registers of fpga/dual/rtl/can_regs2.v, their units, and the status word's bits.

Every figure here is read from the project's own files; each says which. Nothing is from a datasheet or from memory.

Units, as the FPGA keeps them:
  current    "Q15 of 165 A": a signed 16-bit number, 32768 would be 165 A (sim/14_closed_loop/rig.py: FS_I = 165,
             "1.65 V / (gain 20 x 0.5 mohm)"). One step is 5 mA.
  speed      encoder counts per millisecond (fpga/dual/rtl/motion.v: counts per EVERY = 20 PWM periods of 50 us).
             The encoder gives 8192 counts a turn, so one count per millisecond is 7.32 rpm.
  position   encoder counts, 8192 to a turn.
  angle      electrical angle, 65536 to an electrical turn (channel_core.v).
  bus volts  the converter's 12-bit code; volts = code / 4096 x 3.3 x (41.2 + 41.2 + 3.3) / 3.3
             (sim/16_identify/run.py, "from the bus divider backwards").
"""
from dataclasses import dataclass

FS_I = 165.0                 # A at Q15 full scale                                   sim/14_closed_loop/rig.py
CPR = 8192                   # encoder counts per turn                               rig.py, motion.v
CLK_HZ = 36e6                # the FPGA's clock                                      rig.py
T_PWM = 2 * 900 / CLK_HZ     # one PWM period, 50 us                                 rig.py (HALF = 900)
SPEED_PERIODS = 20           # PWM periods per speed reading (1 ms)                  motion.v, EVERY
T_SPEED = SPEED_PERIODS * T_PWM
HEARTBEAT_PERIODS = 200      # PWM periods without a heartbeat before the link counts as lost: 10 ms
T_HEARTBEAT_LOST = HEARTBEAT_PERIODS * T_PWM         # channel_core.v TIMEOUT, fpga/trial/rtl/safety.v
VBUS_PER_CODE = 3.3 / 4096 * (41.2 + 41.2 + 3.3) / 3.3   # volts per converter code     sim/16_identify/run.py
I_MAX_RESET_RAW = 11916      # register 32 after reset, 60 A                         can_regs2.v
I_MAX_ADVISED_A = 60.0       # can_regs2.v: at 76 A the ripple reached the board's 80 A trip (lesson 15, part 6)


@dataclass(frozen=True)
class Register:
    address: int
    name: str
    access: str          # "rw" read and write, "r" read only, "w" write only (reads as 0)
    signed: bool
    unit: str
    what: str
    mask: int = 0xFFFF   # the bits the FPGA keeps on a write


_R = Register
REGISTERS = {r.address: r for r in [
    _R(0, "control", "w", False, "bits", "bit 0 run, bit 1 clear faults (acts once). Reads as 0."),
    _R(1, "iq_target", "rw", True, "Q15 of 165 A", "torque current target; in speed and position modes, the current LIMIT"),
    _R(2, "id_target", "rw", True, "Q15 of 165 A", "current along the magnets (normally 0)"),
    _R(3, "kp", "rw", True, "raw", "current loop gain, proportional (set by identification)"),
    _R(4, "ki", "rw", True, "raw", "current loop gain, integral (set by identification)"),
    _R(5, "heartbeat", "w", False, "-", "write anything: the host is alive. Reads as 0."),
    _R(6, "settings", "rw", False, "bits", "bit 0 current filter slow, bit 1 phase filter in, bits 3:2 mode, bits 5:4 link action, bits 15:8 field weakening amps"),
    _R(7, "target", "rw", True, "counts/ms or counts", "speed target (mode 1) or position target (mode 2)"),
    _R(8, "status", "r", False, "bits", "state, run, faults: see decode_status"),
    _R(9, "id", "r", True, "Q15 of 165 A", "measured current along the magnets"),
    _R(10, "iq", "r", True, "Q15 of 165 A", "measured current across the magnets (torque)"),
    _R(11, "angle", "r", False, "65536ths of an electrical turn", "electrical angle"),
    _R(12, "g1", "rw", True, "raw", "motion loop gain 1 (motion.v)"),
    _R(13, "g2", "rw", True, "raw", "motion loop gain 2 (motion.v)"),
    _R(14, "speed", "r", True, "counts/ms", "measured speed"),
    _R(15, "position", "r", True, "counts", "measured position, LOW 16 BITS ONLY (wraps every 8 turns)"),
    _R(16, "identify", "w", False, "bits", "write 1: find out the motor (identify.v). Reads as 0."),
    _R(17, "i_test", "rw", True, "Q15 of 165 A", "the test current for identification"),
    _R(18, "pole_pairs", "rw", False, "pairs", "pole pairs (7 after reset)", 0x3F),
    _R(19, "sensor_offset", "rw", False, "counts", "the sensor's count when the rotor is lined up with phase A", 0x1FFF),
    _R(20, "sensor_dir", "rw", False, "bit", "1: the sensor counts down when the windings turn the rotor forwards", 0x1),
    _R(21, "ident_dv", "r", True, "Q15 of half the bus", "identification: voltage difference"),
    _R(22, "ident_di", "r", True, "Q15 of 165 A", "identification: current difference"),
    _R(23, "ident_tau", "r", False, "PWM periods / 16", "identification: L / R"),
    _R(24, "ident_moved", "r", True, "counts", "identification: counts moved in 6 electrical turns, LOW 16 BITS ONLY"),
    _R(25, "ident_dvq", "r", True, "Q15 of half the bus", "identification: voltage difference between two speeds"),
    _R(26, "ident_ds", "r", True, "counts per 128 periods", "identification: speed difference"),
    _R(27, "ident_flags", "r", False, "bits", "identification: bit 0 done, 1 no current, 2 did not turn, 3 never reached speed, 4 abandoned, 7:5 slower, 8 did not settle"),
    _R(28, "vbus_code", "r", False, "converter code", "bus voltage, 12 bits"),
    _R(29, "kff", "rw", True, "raw", "back-EMF constant for the loop's feed-forward (set by identification; 0 = none)"),
    _R(30, "batt_max", "rw", True, "Q15 of 165 A", "battery current limit, drawing (0 = board allowance)"),
    _R(31, "regen_max", "rw", True, "Q15 of 165 A", "battery current limit, charging (0 = no return requested)"),
    _R(32, "i_max", "rw", True, "Q15 of 165 A", "the most current in the windings (60 A after reset)"),
    _R(33, "startup", "r", False, "bits", "latch test, manual clear and rest status"),
    _R(34, "board_ntc", "r", False, "converter code", "board thermistor, 12 bits"),
    _R(35, "motor_ntc", "r", False, "converter code", "motor thermistor, 12 bits"),
    _R(36, "thermal", "r", False, "bits", "temperature faults and burst timer"),
    _R(37, "effective_limit", "r", False, "Q15", "active winding current limit"),
    _R(38, "speed_max", "rw", False, "counts/ms", "mechanical speed ceiling while OFF"),
    _R(39, "speed_guard", "r", False, "bits", "speed intervention and effective ceiling"),
    _R(40, "pack_budget", "r", False, "bits", "shared battery draw timer and active channels"),
    _R(41, "draw_limit", "r", False, "Q15 of 165 A", "effective draw target for this channel"),
    _R(42, "estimated_bus", "r", True, "Q15 of 165 A", "estimated bridge current excluding switching and auxiliaries"),
    _R(43, "return_limit", "r", False, "Q15 of 165 A", "effective regeneration target for this channel"),
]}
BY_NAME = {r.name: r for r in REGISTERS.values()}
# what each writable register holds after reset (can_regs2.v, "if (rst)")
RESET = {a: 0 for a, r in REGISTERS.items() if r.access == "rw"}
RESET[18] = 7
RESET[32] = I_MAX_RESET_RAW

MODE_TORQUE, MODE_SPEED, MODE_POSITION = 0, 1, 2
MODE_NAMES = {0: "torque", 1: "speed", 2: "position"}


# ------------------------------------------------------------------ units
def amps_to_q15(amps):
    """A current in amperes as the FPGA's number: round(amps / 165 x 32768), exactly as rig.amps()."""
    raw = int(round(amps / FS_I * 32768))
    if not -32768 <= raw <= 32767:
        raise ValueError(f"{amps} A is outside the register's range (about +-165 A)")
    return raw


def q15_to_amps(raw):
    """The FPGA's number (signed, or the 16 bits as read) as amperes."""
    raw &= 0xFFFF
    return (raw - 65536 if raw & 0x8000 else raw) * FS_I / 32768


def rpm_to_counts_per_ms(rpm):
    """Mechanical rpm as the speed register's unit. Rounded to the nearest count per millisecond (7.32 rpm)."""
    raw = int(round(rpm / 60.0 * CPR * T_SPEED))
    if not -32768 <= raw <= 32767:
        raise ValueError(f"{rpm} rpm does not fit the register")
    return raw


def counts_per_ms_to_rpm(raw):
    raw &= 0xFFFF
    return (raw - 65536 if raw & 0x8000 else raw) / (CPR * T_SPEED) * 60.0


def turns_to_counts(turns):
    raw = int(round(turns * CPR))
    if not -32768 <= raw <= 32767:
        raise ValueError(f"{turns} turns does not fit the 16-bit target register (it holds -4 to +4 turns)")
    return raw


def counts_to_turns(raw):
    raw &= 0xFFFF
    return (raw - 65536 if raw & 0x8000 else raw) / CPR


def angle_to_degrees(raw):
    """The angle register as electrical degrees, 0 to 360."""
    return (raw & 0xFFFF) * 360.0 / 65536


def vbus_code_to_volts(code):
    return (code & 0xFFF) * VBUS_PER_CODE


def volts_to_vbus_code(volts):
    return max(0, min(4095, int(round(volts / VBUS_PER_CODE))))


LINK_ACTIONS = ("ramp", "brake", "hold")


def settings_word(current_filter_slow=False, phase_filter_in=False, mode=MODE_TORQUE, field_weakening_amps=0, link_action="ramp"):
    """Register 6 from its parts."""
    if mode not in MODE_NAMES:
        raise ValueError(f"mode {mode!r} is not 0 (torque), 1 (speed) or 2 (position)")
    if not isinstance(field_weakening_amps, int) or not 0 <= field_weakening_amps <= 255:
        raise ValueError("field weakening is a whole number of amps, 0 to 255 (the FPGA holds it at 165)")
    if link_action not in LINK_ACTIONS:
        raise ValueError("link_action must be ramp, brake or hold")
    return (field_weakening_amps << 8) | (LINK_ACTIONS.index(link_action) << 4) | (mode << 2) | (int(bool(phase_filter_in)) << 1) | int(bool(current_filter_slow))


def split_settings(raw):
    return {"current_filter_slow": bool(raw & 1), "phase_filter_in": bool(raw & 2), "mode": (raw >> 2) & 3,
            "field_weakening_amps": (raw >> 8) & 0xFF, "link_action": (LINK_ACTIONS + ("reserved",))[(raw >> 4) & 3]}


# ------------------------------------------------------------------ the status word
# channel_core.v:  assign status = {5'd0, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link,
#                                   fault_over, run, state};
STATE_NAMES = {0: "OFF", 1: "RUN", 2: "RAMP", 3: "(not used)"}      # fpga/trial/rtl/safety.v


@dataclass(frozen=True)
class Status:
    raw: int
    state: int               # bits 1:0   0 OFF every switch off, 1 RUN, 2 RAMP (stopping: ramping down or braking)
    run: bool                # bit 2      the bridge is enabled (state is not OFF)
    fault_over: bool         # bit 3      a phase current stayed above the FPGA's own limit; must be cleared
    fault_link: bool         # bit 4      no heartbeat arrived in time; must be cleared
    driver_ok: bool          # bit 5      the gate driver's nFAULT line is high (it reports no fault). 0 = it reports one
    fault_sense: bool        # bit 6      the three phase currents did not add up to zero; must be cleared
    tripped: bool            # bit 7      the board's hardware trip latched while running (80 A or 60 V: channel_core.v)
    adc_ready: bool          # bit 8      the current converters are set up and answering
    awake: bool              # bit 9      the gate driver has had its wake-up time since the bridge was enabled
    multiplier_bad: bool     # bit 10     a multiplier block failed its self-check; the channel will not run
    fault_drv: bool          # bit 11, latched gate driver fault
    fault_brake: bool        # bit 12, braking hold timed out
    fault_still: bool        # bit 13, sustained current without motion or encoder integrity fault
    z_seen: bool             # bit 14, index pulse observed
    stop_fault: bool         # bit 15, stop test or explicit clear required

    @property
    def state_name(self):
        return STATE_NAMES[self.state]

    @property
    def faults(self):
        """The names of everything that stops the channel from running."""
        out = [n for n in ("fault_over", "fault_link", "fault_sense", "tripped", "multiplier_bad",
                            "fault_drv", "fault_brake", "fault_still", "stop_fault") if getattr(self, n)]
        if not self.driver_ok:
            out.append("driver_fault")
        return out

    @property
    def can_run(self):
        """True if a run request would be accepted as far as the status word shows (safety block faults and a live
        heartbeat are the rest)."""
        return not self.faults and self.adc_ready

    def lines(self):
        yes = lambda b: "yes" if b else "no"                                  # noqa: E731
        return [f"status 0x{self.raw:04X}",
                f"  state              {self.state_name}",
                f"  bridge enabled     {yes(self.run)}",
                f"  gate driver awake  {yes(self.awake)}",
                f"  converters ready   {yes(self.adc_ready)}",
                f"  gate driver ok     {yes(self.driver_ok)}",
                f"  over-current fault {yes(self.fault_over)}",
                f"  link-lost fault    {yes(self.fault_link)}",
                f"  sensor-sum fault   {yes(self.fault_sense)}",
                f"  hardware trip      {yes(self.tripped)}",
                f"  multiplier failed  {yes(self.multiplier_bad)}",
                f"  driver latched     {yes(self.fault_drv)}",
                f"  brake timeout      {yes(self.fault_brake)}",
                f"  stall or encoder   {yes(self.fault_still)}",
                f"  index seen         {yes(self.z_seen)}",
                f"  stop inhibited     {yes(self.stop_fault)}"]


def decode_status(raw):
    raw &= 0xFFFF
    b = lambda n: bool((raw >> n) & 1)                                        # noqa: E731
    return Status(raw=raw, state=raw & 3, run=b(2), fault_over=b(3), fault_link=b(4), driver_ok=b(5), fault_sense=b(6),
                  tripped=b(7), adc_ready=b(8), awake=b(9), multiplier_bad=b(10), fault_drv=b(11),
                  fault_brake=b(12), fault_still=b(13), z_seen=b(14), stop_fault=b(15))


def encode_status(state=0, run=None, fault_over=False, fault_link=False, driver_ok=True, fault_sense=False,
                  tripped=False, adc_ready=True, awake=False, multiplier_bad=False, fault_drv=False,
                  fault_brake=False, fault_still=False, z_seen=False, stop_fault=False):
    """The status word from its parts (for the simulated board and the tests)."""
    run = (state != 0) if run is None else run
    bits = [run, fault_over, fault_link, driver_ok, fault_sense, tripped, adc_ready, awake, multiplier_bad,
            fault_drv, fault_brake, fault_still, z_seen, stop_fault]
    return (state & 3) | sum(int(bool(v)) << (i + 2) for i, v in enumerate(bits))


@dataclass(frozen=True)
class Startup:
    """Register 33, as packed by trip_proof in dual_top.v."""
    raw: int

    @property
    def stage(self):
        return (self.raw >> 9) & 7

    @property
    def failure(self):
        return self.raw >> 12

    @property
    def passed(self):
        # Ignore the intermediate scan mask, which clears every fourth sample.
        return self.stage == 5 and self.failure == 0 and (self.raw & 0x1e) == 2

    @property
    def ready_at_rest(self):
        return self.passed and (self.raw & 0x101) == 0x101

    @property
    def message(self):
        if self.failure:
            return {
                1: "initial latch clear or readback failed",
                2: "no acknowledgement of the reference test",
                3: "trip did not set or monitor did not go low",
                4: "latch did not release cleanly",
                5: "test pins did not return to analog input",
                6: "references, latch or stationary readings failed after recovery",
                7: "hardware trip, stale diagnostics or unexpected test output",
                8: "reference outside its allowed band",
                9: "board temperature input or latch monitor invalid",
                10: "motor temperature input invalid",
                11: "start requested before manual clear or before rest was confirmed",
                12: "test interrupted by motion, command, missing samples or supply change",
            }.get(self.failure, "invalid startup state")
        if self.stage != 5:
            return ("waiting for a stationary motor, valid sensors and supply",
                    "checking initial latch clear", "testing trip response",
                    "waiting for references to recover", "checking latch release",
                    "ready", "test failed", "invalid startup state")[self.stage]
        if self.raw & 0x1c:
            return "trip or test signal still active"
        if not self.passed:
            return "test complete, waiting for manual clear"
        if not self.ready_at_rest:
            return "waiting for a fresh stationary check"
        return "test passed, manually cleared and stationary"
