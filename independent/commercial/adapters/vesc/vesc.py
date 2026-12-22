# SPDX-License-Identifier: GPL-3.0-or-later
"""Python handle on libvesc*.so plus our small simulated motor (rig.c).

The VESC firmware keeps its state in file-scope variables, so one process holds one
controller. Every experiment in characterise.py therefore runs in its own process.
Units: SI; currents are peak-phase amperes."""
import ctypes as C, math, os, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build" / "vesc"
D, I = C.c_double, C.c_int


def S(name, *fields):
    return type(name, (C.Structure,), {"_fields_": [(n, t) for n, t in fields]})


Board = S("Board", ("pwm_hz", D), ("control_halves", I), ("latch_halves", I), ("sample_offset_s", D),
          ("shunt_ohm", D), ("csa_gain", D), ("adc_vref", D), ("csa_bias_v", D), ("adc_bits", I),
          ("current_channels", I), ("vbus_scale", D), ("deadtime_s", D), ("max_duty", D), ("low_side_sense", I),
          ("sense_mask", I), ("vphase_scale", D))
Config = S("Config", ("pole_pairs", I), ("r_ohm", D), ("l_h", D), ("kt_nm_a", D), ("flux_wb", D),
           ("vbus_nominal", D), ("i_max_a", D), ("v_max_v", D), ("current_bw_hz", D), ("enc_cpr", C.c_uint32),
           ("enc_sign", I), ("enc_elec_offset_rad", D), ("phase_swap", I), ("kp_nm_rad", D), ("kd_nm_s_rad", D),
           ("watchdog_s", D), ("adc_offset_code", D * 3))
Cmd = S("Cmd", ("mode", I), ("id_a", D), ("iq_a", D), ("torque_nm", D), ("pos_rad", D), ("vel_rad_s", D),
        ("kp_nm_rad", D), ("kd_nm_s_rad", D), ("ff_nm", D), ("max_torque_nm", D))
Tele = S("Tele", ("id_a", D), ("iq_a", D), ("torque_nm", D), ("pos_rad", D), ("vel_rad_s", D), ("vbus_v", D),
         ("mode", I), ("fault", I), ("note", C.c_char * 64))
Par = S("Par", ("r", D), ("l", D), ("flux", D), ("j", D), ("b", D), ("tc", D), ("load", D), ("pp", I), ("vbus", D),
        ("noise_lsb", D), ("off_code", D * 3), ("gain_err", D * 3), ("enc_cpr", C.c_uint32), ("enc_sign", I),
        ("enc_zero_rad", D), ("phase_swap", I), ("dead_s", D), ("locked", I), ("spin_rad_s", D), ("enc_ok", I),
        ("drv_fault", I), ("temp_fet", D), ("temp_motor", D), ("k_hold", D), ("d_hold", D), ("hold_pos", D))
STOP, CURRENT, TORQUE, POSITION, IMPEDANCE, VELOCITY = range(6)
LOG = ["t", "id", "iq", "T", "th", "w", "ia", "iq_ctl", "st0", "enable", "duty0", "fault"]
FAULTS = {0: "NONE", 1: "OVER_VOLTAGE", 2: "UNDER_VOLTAGE", 3: "DRV", 4: "ABS_OVER_CURRENT", 5: "OVER_TEMP_FET",
          6: "OVER_TEMP_MOTOR", 11: "ENCODER_SPI"}      # datatypes.h:145-


class Rig:
    def __init__(self, board="vesc", options=None, **par):
        self.L = L = C.CDLL(str(OUT / "librig.so"))
        L.rig_params.restype = C.POINTER(Par)
        L.rig_get.restype = D; L.rig_get.argtypes = [C.c_char_p]
        L.rig_option.argtypes = [C.c_char_p, D]
        L.rig_run.argtypes = [D]; L.rig_set.argtypes = [D, D]
        L.rig_job.argtypes = [C.c_char_p, D, D]
        L.rig_log.argtypes = [C.c_long, I]; L.rig_logv.restype = C.POINTER(D); L.rig_logn.restype = C.c_long
        if L.rig_load(str(OUT / f"lib{board}.so").encode()):
            raise RuntimeError("load")
        self.p = L.rig_params().contents
        self.b = Board(); L.rig_board(C.byref(self.b))
        self.p.dead_s = self.b.deadtime_s
        self.set(**par)
        for k, v in (options or {}).items():
            if L.rig_option(k.encode(), float(v)):
                raise KeyError(k)
        L.rig_board(C.byref(self.b))

    def set(self, **par):
        for k, v in par.items():
            if k in ("off_code", "gain_err"):
                v = (D * 3)(*v)
            setattr(self.p, k, v)

    @property
    def lsb_a(self):
        return self.b.adc_vref / (2 ** self.b.adc_bits - 1) / self.b.shunt_ohm / self.b.csa_gain

    def config(self, **kw):
        p = self.p
        sign = p.enc_sign
        # electrical = pp*theta; encoder = sign*theta + zero  ->  electrical = pp*sign*enc - pp*sign*zero
        c = dict(pole_pairs=p.pp, r_ohm=p.r, l_h=p.l, kt_nm_a=1.5 * p.pp * p.flux, flux_wb=p.flux,
                 vbus_nominal=p.vbus, i_max_a=20.0, v_max_v=0.0, current_bw_hz=0.0, enc_cpr=p.enc_cpr, enc_sign=sign,
                 enc_elec_offset_rad=-p.pp * sign * p.enc_zero_rad, phase_swap=p.phase_swap, kp_nm_rad=0.0,
                 kd_nm_s_rad=0.0, watchdog_s=1.0)
        off = kw.pop("adc_offset_code", list(p.off_code))
        c.update(kw)
        o = Config(**c); o.adc_offset_code = (D * 3)(*off)
        return o

    def init(self, **kw):
        self.c = self.config(**kw)
        r = self.L.rig_init(C.byref(self.c))
        if r:
            raise RuntimeError(f"init refused: {r}")
        return self

    def boot_on_rig(self, **kw):
        """Vendor boot and offset calibration on simulated amplifiers and motor."""
        assert self.L.rig_begin() == 0
        while not self.L.rig_booted():
            self.L.rig_run(0.01)
        self.c = self.config(**kw)
        return self.L.rig_configure(C.byref(self.c))

    def cmd(self, mode, **kw):
        return self.L.rig_command(C.byref(Cmd(mode=mode, **kw)))

    def run(self, s):
        if self.L.rig_run(s):
            raise RuntimeError("step")

    def hold(self, mode, s, every=0.02, **kw):
        """Keep sending the same command so the command timeout does not expire."""
        n = max(1, round(s / every))
        for _ in range(n):
            r = self.cmd(mode, **kw)
            if r:
                raise RuntimeError(f"command {mode} rejected")
            self.run(s / n)

    def avg(self):
        v = (D * 10)(); self.L.rig_avg(v)
        return dict(zip(["id", "iq", "T", "th", "w", "ia", "ib", "ic", "t", "ipk"], v))

    def state(self):
        v = (D * 9)(); self.L.rig_state(v)
        return dict(zip(["t", "id", "iq", "T", "th", "w", "ia", "ib", "ic"], v))

    def tele(self):
        t = Tele(); self.L.rig_tele(C.byref(t)); return t

    def get(self, k):
        return self.L.rig_get(k.encode())

    def log(self, n, dec=1):
        self.L.rig_log(int(n), int(dec))

    def logged(self):
        n = self.L.rig_logn()
        a = np.ctypeslib.as_array(self.L.rig_logv(), (n, len(LOG))).copy()
        return {k: a[:, i] for i, k in enumerate(LOG)}

    def job(self, name, a=0.0, b=0.0, limit=200.0, chunk=0.05):
        assert self.L.rig_job(name.encode(), a, b) == 0
        r = (D * 8)(); t = 0
        while not self.L.rig_job_done(r):
            self.run(chunk); t += chunk
            if t > limit:
                raise TimeoutError(name)
        self.L.rig_job_done(r)
        return list(r), t
