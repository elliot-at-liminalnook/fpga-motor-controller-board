"""Level 1 with every fault of faults.py. VENDOR CODE EXECUTED inside our motor model: ../image/level1.py (all our patches run as code) or ../drives.py; only faults are added. SPDX-License-Identifier: MIT

The model source is copied to build/ with SWAP applied, the way studies/faultwire/live.py does it. No source file is touched, and with no fault the numbers stay the same bit for bit (test).
host() uses the library of studies/weakout: current check, voltage rule OFF, and a place to plant a voltage that the program believes."""
import ctypes as C, hashlib, os, shutil, subprocess as sp
from dataclasses import replace
from pathlib import Path
from .. import drives, native
from ...bench import bm
HERE = Path(__file__).resolve().parent; TOP = native.TOP; WEAKOUT = TOP / 'build/weakout'; CHECK = {'ext_current.ratio': 2, 'ext_current.steps': 2}      # current check as studies/weakout runs it
CLOCK_S = 1.06e-3                                                  # clock stopped to outputs off, by the independent watchdog of the repaired image: topics/WATCHDOG.md, 0.82 to 1.06 ms. Vendor code with our patch, emulator
KIND = dict(enc_noise=0, current_stuck=1, current_scaled=2, current_drift=3, wrong_volts=4, volts_share=5, winding_hot=6, clock_stop=7, stage_ignores_off=8, hang_full=9, volts_believed=10)
SWAP = [('  double gear() const {', '''  double wild = 0, share = 1; bool keep_on = false;
  void spoil(bm_out &x) { if (!x.enable || x.brake) return; if (share != 1) { const double m = (x.duty[0] + x.duty[1] + x.duty[2]) / 3; for (double &d : x.duty) d = std::clamp(m + share * (d - m), 0., b.max_duty); } if (wild == 0) return;
    double a = P.elec(P.th), v = wild * .95 / std::sqrt(3.), p[3], lo = 9, hi = -9; for (int l = 0; l < 3; ++l) { double y[2] = {0, v}; p[l] = Plant::rot(y, a, l); lo = std::min(lo, p[l]); hi = std::max(hi, p[l]); }
    for (int l = 0; l < 3; ++l) x.duty[l] = std::min(b.max_duty, .5 + p[l] - .5 * (hi + lo)); }
  double gear() const {'''), ('bm_out x{}; api->step(&obs, &x);', 'bm_out x{}; api->step(&obs, &x); spoil(x);'), ('void apply(const bm_out &x, double now) {', 'void apply(const bm_out &x, double now) { if (keep_on && en && !x.enable && !dead_mcu) return;')]
_lib = []


def lib():
    if _lib: return _lib[0]
    base = native.lib(); src = {'joint/core.cpp': native.HERE / 'core.cpp', 'joint/cases/more.cpp': HERE / 'more.cpp', 'openstack/twin/twin.cpp': TOP / 'openstack/twin/twin.cpp', 'openstack/twin/joint.hpp': TOP / 'openstack/twin/joint.hpp', 'studies/capstone/joint.hpp': TOP / 'studies/capstone/joint.hpp', **{f'bench/{f}': bm.HERE / f for f in ('plant.hpp', 'json.hpp', 'bm_api.h', 'bm_ext.h')}}
    text = {k: p.read_text() for k, p in src.items()}
    for a, b in SWAP:
        if text['studies/capstone/joint.hpp'].count(a) != 1: raise RuntimeError(f'the model source changed, substitution no longer fits: {a}')
        text['studies/capstone/joint.hpp'] = text['studies/capstone/joint.hpp'].replace(a, b)
    key = hashlib.sha256(''.join(k + t for k, t in text.items()).encode()).hexdigest()[:12]; d = native.OUT / f'cases-{key}'; so = d / 'libmore.so'
    if not so.exists():
        for k, t in text.items(): (d / k).parent.mkdir(parents=True, exist_ok=True); (d / k).write_text(t)
        tmp = d / f'{os.getpid()}.tmp'; sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-Wall', '-Wno-misleading-indentation', '-Wno-unused-function', '-shared', '-fPIC', '-o', str(tmp), str(d / 'joint/cases/more.cpp'), '-ldl'], check=True); tmp.rename(so)
    L = C.CDLL(str(so))
    for n in ('tw_error', 'jc_open', 'jc_close', 'jc_place', 'jc_command', 'jc_fault', 'jc_watch', 'jc_reset', 'jc_report', 'jc_truth', 'jc_advance', 'jc_energy'): f, g = getattr(L, n), getattr(base, n); f.restype, f.argtypes = g.restype, g.argtypes
    L.jx_fault.restype, L.jx_fault.argtypes = C.c_int, [C.c_void_p, C.c_int, C.c_double]; _lib.append(L); return L


class Faults:
    """Goes in front of a level 1 drive. What that drive can do itself, it does itself."""
    L = property(lambda s: lib(), lambda s, v: None)               # the same functions, compiled with SWAP
    drift = 0.; deaf_stage = False

    def advance(self, t_end, x):
        if self.drift: self.L.jx_fault(self.h, KIND['current_drift'], self.drift * (t_end - self.t))
        if self.deaf_stage:
            if x.reset: self.L.jx_fault(self.h, KIND['stage_ignores_off'], 0.); self.deaf_stage = False                # a reset takes the pins away from the program: the driver's inputs fall to off
            elif x.stop_open and not hasattr(self, 'door'): x = replace(x, stop_open=False)                                                          # the stop wire is read by the program
        return super().advance(t_end, x)

    def inject(self, kind, on=True, value=0.):
        try: return super().inject(kind, on, value)
        except KeyError:
            if kind not in KIND and kind not in ('guard_dead', 'crash'): raise
        if not on: raise KeyError(f'level 1 cannot take back {kind}')
        if kind == 'guard_dead': self.L.jc_watch(self.h, 0.)
        elif kind == 'crash': self.is_reset = True; self.L.jc_reset(self.h, self.t)                                    # stays off: the stop board holds the reset lead before a restart is over. With a broken lead this would be wrong
        elif kind == 'current_drift': self.drift = value
        else:
            if self.L.jx_fault(self.h, KIND[kind], float(value)): raise KeyError(f'level 1 cannot do {kind} with this library')
            if kind == 'stage_ignores_off': self.deaf_stage = True; self.L.jc_watch(self.h, 0.)
            if kind == 'clock_stop':
                self.L.jc_watch(self.h, 0.)                         # the fast guard runs on the stopped clock
                if self.image == 'repaired': self.L.jc_reset(self.h, self.t + CLOCK_S)


class FaultyHost(Faults, drives.HostDrive):
    def __init__(self, j, **k):
        old = drives.CHECKED
        if (WEAKOUT / f"cc_{j['drive'].removeprefix('moteus_')}.so").exists(): drives.CHECKED = WEAKOUT
        try: super().__init__(j, **k)
        finally: drives.CHECKED = old


def host(m): return FaultyHost(m['joint'], seed=m['seed'])


def image(m):
    """The drive of the joint: every patch switched on, as ../image/settings.py says."""
    from ..image import level1 as I
    return type('FaultyImage', (Faults, I.ImageDrive), {})(m['joint'], seed=m['seed'])
