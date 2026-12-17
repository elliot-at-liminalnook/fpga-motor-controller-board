"""manip's reduced two-finger model with the frozen P_priced features added.

NEW CODE (investigator 'manip2', 2026-12-16). Subclasses team/manip/model.py
(read-only import, unchanged). What it adds, and where each value comes from:

  dither     Sinusoidal motor-side force of amplitude `dither` (N, as contact
             force) at `dither_hz`, phase `dither_rad`, scaled by the squeeze
             target exactly as the frozen law does it (team/final/sim/control.hpp
             lines 121-124: amp = dither*clamp((target-start)/(end-start),0,1),
             start .10 N, end 3 N, law.def). Off in velocity mode (opening).
             P_priced: 3 N at 239 Hz (team/final/candidates.py dith()).
  hyst       Load-cell hysteresis as the frozen bench models it
             (sim/measure.hpp: returning=clamp(returning,f-.10,f+.10);
             raw += memory*(f-returning)*10), i.e. a play operator of 0.10 N
             half width whose output is scaled so the term spans +-memory.
             P_priced CELL memory = .00195 N.
  k_pivot    Grounded return stiffness at the pad (N/m), neutral at the open
             position: the crossed-strip flexure output pivot
             (candidates.PIVOT_K = 60 N/m, world guide_k). Controller is not
             told it (the force loop on the contact reading absorbs it).
  k_series   (existing field) 2000 N/m linear spring for P_priced
             (candidates.SPRING_K; manip's lead_tilt kept the 20 kN/m default).

Information rule unchanged: Ctl2 only stores its own target for the dither
amplitude (own command history).
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from ..manip.model import (Finger, Sim, Ctl, CT, DT, SUB, G, NBUF, minjerk, objects,
                           drive_params, face_force)


@dataclass(frozen=True)
class Finger2(Finger):
    dither: float = 0.          # N contact-equivalent amplitude
    dither_hz: float = 239.
    dither_rad: float = .30
    dither_start: float = .10
    dither_end: float = 3.
    hyst: float = 0.            # N half width (bench 'memory')
    k_pivot: float = 0.         # N/m grounded return stiffness at the pad
    slip_thr: float = 0.        # N, step slip detector threshold (0 = .03 + 6 rms)
    slip_win: int = 30          # ms, step slip detector window
    reflex_ff: bool = False     # preload nominal friction into the loop on a slip alarm
    reflex_to: float = 7.3      # N, reflex squeeze ceiling (manip: 7.3)
    reflex_ki: float = 0.       # 1/s, integral gain after a slip alarm (0 = unchanged)
    reflex_gain: float = 1.     # fraction of the estimated travel commanded by the position step
    reflex: str = "force"       # force (manip's target ramp) | pos (position step, own compliance estimate)


class Sim2(Sim):
    def __init__(s, f, o, obstacle=False):
        super().__init__(f, o, obstacle)
        s.Ftgt = np.zeros((s.B, 2))
        s.dmode = np.zeros((s.B, 2), int)
        s.ret = np.zeros((s.B, 2))
        s.ripple = np.zeros((s.B, 2))

    def physics(s):
        f = s.f
        saved = s.Fcmd
        if f.dither:
            amp = f.dither * np.clip((s.Ftgt - f.dither_start) / (f.dither_end - f.dither_start), 0., 1.)
            amp = np.where(s.dmode == 1, 0., amp)
            s.ripple = amp * np.sin(2 * np.pi * f.dither_hz * s.t + f.dither_rad)
            s.Fcmd = saved + s.ripple
        super().physics()
        s.Fcmd = saved
        if f.k_pivot:
            s.vf -= f.k_pivot * s.xf / s.mf * DT

    def sense(s):
        f, P = s.f, s.P
        r = s.rng
        val = s.N if f.force == "pad" else s.S
        if f.hyst:
            s.ret = np.clip(s.ret, val - .10, val + .10)
            hv = f.hyst * (val - s.ret) * 10.
        else:
            hv = 0.
        s.tick = getattr(s, "tick", -1) + 1
        if s.tick % f.period_ms == 0 or not hasattr(s, "held_f"):
            s.held_f = s.gain * val + hv + s.bias + f.force_rms * r.standard_normal(val.shape)
        s.buf_f[s.ptr] = s.held_f
        s.buf_t[s.ptr] = s.T + f.shear_rms * r.standard_normal(val.shape)
        idx = (s.ptr - s.delay) % NBUF
        Fh = np.take_along_axis(s.buf_f, idx[None], 0)[0]
        Th = np.take_along_axis(s.buf_t, idx[None], 0)[0]
        s.ptr = (s.ptr + 1) % NBUF
        x = np.round(s.xm / P["q"]) * P["q"] if P["q"] > 0 else s.xm.copy()
        Fi = P["k"] * (s.i + f.current_rms * r.standard_normal(s.i.shape))
        return x, Fh if f.force != "none" else None, Th if f.shear else None, Fi


class Ctl2(Ctl):
    def update(c, x, Fh, Fi):
        c.s.Ftgt = np.asarray(c.Ft, float) * np.ones((c.s.B, 2))
        c.s.dmode = c.mode.copy()
        return super().update(x, Fh, Fi)
