"""What the board measured about a motor (registers 21 to 29), turned into ohms, henries and volt-seconds.

The sums are those of sim/16_identify/run.py ("what the host works out from the board's raw figures"), line for
line. That lesson reads the figures from inside the simulation; here they come over CAN, which changes two things:

  * "moved" (register 24) is only the low 16 bits of a 32-bit count. It is not used in any sum below (the board
    has already worked out the pole pairs from the full count); it is kept for the record only.
  * the bus voltage is read (register 28) when the results are read, not at the moment of the measurement.

The resistance is what the board saw at its own terminals: the motor's winding PLUS the board's own path, which
run.py takes as 3.2 mohm (one MOSFET at most, 2.7 mohm, and the 0.5 mohm shunt). Both figures are given.
"""
import math
from dataclasses import dataclass, asdict

from .registers import FS_I, CPR, T_PWM, VBUS_PER_CODE

BOARD_R = 0.0027 + 0.0005        # ohm: sim/16_identify/run.py, BOARD_R
FLAG_DONE, FLAG_NO_CURRENT, FLAG_DID_NOT_TURN, FLAG_NO_SPEED, FLAG_ABANDONED = 1, 2, 4, 8, 16   # identify.v, "flags"
FLAG_TEXT = {0x100: "motor did not settle",
             FLAG_NO_CURRENT: "no current flowed (is a motor connected?)",
             FLAG_DID_NOT_TURN: "the rotor did not turn (is it free to?)",
             FLAG_NO_SPEED: "the motor never reached the speed the back-EMF measurement needs",
             FLAG_ABANDONED: "abandoned: the bridge was not running, stopped during the run, or the other channel was being identified"}


class IdentifyError(RuntimeError):
    pass


@dataclass(frozen=True)
class IdentifyResult:
    # raw, as read
    dv: int
    di: int
    tau: int
    moved_low16: int
    dvq: int
    ds: int
    flags: int
    vbus_code: int
    pole_pairs: int
    sensor_offset: int
    sensor_reversed: bool
    kp: int
    ki: int
    kff: int
    # worked out
    bus_volts: float
    v_half: float                  # volts in 1.0 of the loop's voltage: bus / sqrt 3
    resistance_ohm: float          # as measured: winding plus the board's own path
    winding_resistance_ohm: float  # the same less BOARD_R
    inductance_h: float
    flux_vs: float                 # back-EMF constant, volt-seconds per electrical radian (peak, per phase)
    torque_constant: float         # N m per A = 1.5 x pole pairs x flux
    loop_slower: int               # times the current loop was made slower by half to fit its gain register

    @property
    def complaints(self):
        return [text for bit, text in FLAG_TEXT.items() if self.flags & bit]

    @property
    def ok(self):
        return bool(self.flags & FLAG_DONE) and not self.flags & 0x11E

    def as_dict(self):
        return asdict(self)

    def lines(self):
        nan = lambda x, scale, unit, digits=2: "not measured" if math.isnan(x) else f"{x * scale:.{digits}f} {unit}"   # noqa: E731
        return [f"finished {'with no complaint' if self.ok else 'WITH COMPLAINTS: ' + '; '.join(self.complaints) if self.flags & 1 else 'NOT FINISHED: ' + '; '.join(self.complaints)}"
                f" (flags {self.flags & 511:09b})",
                f"  bus voltage        {self.bus_volts:.1f} V",
                f"  resistance         {nan(self.resistance_ohm, 1e3, 'mohm', 1)} measured, {nan(self.winding_resistance_ohm, 1e3, 'mohm', 1)} without the board's own {BOARD_R * 1e3:.1f}",
                f"  inductance         {nan(self.inductance_h, 1e6, 'uH', 1)}",
                f"  pole pairs         {self.pole_pairs}",
                f"  sensor             offset {self.sensor_offset} counts, counting {'backwards' if self.sensor_reversed else 'forwards'}",
                f"  back-EMF constant  {nan(self.flux_vs, 1e3, 'mV s', 3)}  (torque: {nan(self.torque_constant, 1, 'N m/A', 4)})",
                f"  gains it set       kp {self.kp}, ki {self.ki}, feed-forward {self.kff}; loop made slower {self.loop_slower} times ({1000 / 2 ** self.loop_slower:.0f} Hz)"]


def convert(dv, di, tau, moved_low16, dvq, ds, flags, vbus_code, pole_pairs, sensor_offset=0, sensor_reversed=False,
            kp=0, ki=0, kff=0):
    """The sums of sim/16_identify/run.py. dv, di, dvq, ds are signed; tau, flags, vbus_code unsigned."""
    nan = float("nan")
    bus = vbus_code * VBUS_PER_CODE
    v_half = bus / math.sqrt(3)                              # volts in 1.0 of the loop's voltage
    r_seen = dv / di * v_half / FS_I if di else nan
    l_seen = r_seen * tau / 16 * T_PWM
    speed = abs(ds) * 2 * math.pi / CPR / (128 * T_PWM) * pole_pairs      # electrical rad/s between the two points
    flux = dvq / 32768 * v_half / speed if speed else nan
    return IdentifyResult(dv=dv, di=di, tau=tau, moved_low16=moved_low16, dvq=dvq, ds=ds, flags=flags, vbus_code=vbus_code,
                          pole_pairs=pole_pairs, sensor_offset=sensor_offset, sensor_reversed=bool(sensor_reversed),
                          kp=kp, ki=ki, kff=kff, bus_volts=bus, v_half=v_half, resistance_ohm=r_seen,
                          winding_resistance_ohm=r_seen - BOARD_R, inductance_h=l_seen, flux_vs=flux,
                          torque_constant=1.5 * pole_pairs * flux, loop_slower=(flags >> 5) & 7)


def gains_by_rule(resistance_ohm, inductance_h, v_half, slower=0):
    """(kp, ki) the board's rule gives for a 1 kHz current loop: run.py's kp_hand and ki_hand. For comparing with
    what the board set; resistance is the measured one (winding plus board)."""
    ki = resistance_ohm * FS_I / v_half * 2 * math.pi * 1000 * T_PWM * 32768 / 2 ** slower
    kp = inductance_h * FS_I / v_half * 2 * math.pi * 1000 * 4096 / 2 ** slower
    return kp, ki
