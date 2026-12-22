"""Rebuild the pinned Revision C clamp test (commit b4a9646) and swap one thing at a time.

The Arm path is compiled natively from the pinned C with counted text patches.
The programmable-logic path uses the pinned Verilator build, unpatched or with
one patched line. Everything is written under build/smoothfinger/.
"""
import math, os, subprocess as sp, shutil
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; REPO = ROOT.parents[1]
PIN = "b4a964611aa18faf94900b588df1fafdd03a2535"
OUT = ROOT / "build/smoothfinger"; SRC = OUT / "pin"
GF = .00980665; LEVER = .035
# Column positions in the pinned dyno.py FIELDS list, after name, axis, frame.
TARGET, REQUEST, Q, SENSED, LOAD, SEEN = 0, 1, 2, 3, 7, 9
ACTIVE, FAULT, STOP = 20, 21, 16


def git(*a):
    return sp.run(["git", "-C", str(REPO), *a], check=True, capture_output=True).stdout


def extract():
    if not (SRC / "revc/m4/step.c").exists():
        SRC.mkdir(parents=True, exist_ok=True)
        sp.run(["tar", "x", "-C", str(SRC)], input=git("archive", PIN, "revc", "revb", "fpga", "board/channel"), check=True)
    for f in ("revc/m4/step.c", "revc/m4/live.cpp", "revc/m4/dyno.cpp", "revc/plant/dynamometer.hpp"):
        if (SRC / f).read_bytes() != git("show", f"{PIN}:{f}"): raise SystemExit("extracted pin differs: " + f)


def swap(text, old, new, n=1):
    if text.count(old) != n: raise ValueError(f"anchor moved ({text.count(old)}): {old[:60]}")
    return text.replace(old, new)


def arm_exe():
    """Native build of the Arm path. All knobs default to pinned behaviour."""
    extract(); wd = OUT / "arm"; exe = wd / "arm"; mine = HERE / "native.hpp"
    if exe.exists() and exe.stat().st_mtime > max(mine.stat().st_mtime, Path(__file__).stat().st_mtime): return exe
    tmp = OUT / f"arm.{os.getpid()}"; shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(SRC / "revc/m4", tmp / "m4"); shutil.copytree(SRC / "revc/plant", tmp / "plant")
    step = (tmp / "m4/step.c").read_text()
    step = swap(step, "typedef unsigned short sample;", "typedef float sample;")
    step = swap(step, "unsigned pulse[3], stop;", "float pulse[3]; unsigned stop;")
    step = swap(step, "int v[5]={0};", "float v[5]={0};")
    step = swap(step, "unsigned raw=in->raw[k][j];", "float raw=in->raw[k][j];")
    step = swap(step, "bad|=(raw-1u)>=4094u;", "bad|=(raw<1.f)|(raw>4094.f);")
    step = swap(step, "v[j]+=(int)raw-2048;", "v[j]+=raw-2048.f;")
    for k, v in enumerate(("vu", "vv", "vw")):
        step = swap(step, f"out->pulse[{k}]=(unsigned)(out->{v}*s->half+.5f);", f"out->pulse[{k}]=knob::pulse({k},out->{v}*s->half);")
    (tmp / "m4/step.c").write_text(step)
    live = (tmp / "m4/live.cpp").read_text()
    live = swap(live, "frames<=3500", "frames<=16000")
    live = swap(live, "(carrier==3 || carrier==5)", "(carrier==1 || carrier==3 || carrier==5)")  # allows the 20 kHz pulse swap
    live = swap(live, "unsigned pending[3]{};", "double pending[3]{};")
    live = swap(live, "unsigned t=c.pending[k];", "double t=knob::share(c.pending[k],j,carrier,c.cfg.half);")
    live = swap(live, "double raw=2048.+x+c.noise*c.random()+(!k?c.bias:0.);",
                "double raw=2048.+x/knob::range+c.noise*c.random()+(!k?c.bias:0.);if(knob::gauss>0)raw+=knob::gauss*knob::normal();")
    live = swap(live, "in.raw[sample_index][k]=std::clamp(std::lround(raw),0l,4095l);", "in.raw[sample_index][k]=float(knob::adc(raw)+(knob::post>0?knob::post*knob::normal():0.));")
    live = swap(live, "ctrl.pending[k]=ctrl.next.pulse[k];", "ctrl.pending[k]=knob::late(k,ctrl.next.pulse[k]);")
    live = swap(live, "s.span=span;s.units=span/(codes*s.n);", "s.span=span;s.units=knob::range*span/(codes*s.n);c.shift+=int(knob::lag_mul);")
    live = swap(live, "s.kp=strength*r/std::expm1(frame_s*r/m.L);", "strength*=knob::gain_mul;s.kp=strength*r/std::expm1(frame_s*r/m.L);")
    live = swap(live, "int count=std::lround(motor.theta()*4096./tau);\n                        if(!(broken && test==\"freeze\"))\n                            ctrl.oriented=(unsigned(count)*7u*16u)&65535u;",
                "int count=std::lround(motor.theta()*4096./tau);\n                        if(!(broken && test==\"freeze\"))\n                            ctrl.oriented=knob::enc_cont>0 ? double((long long)std::llround(motor.theta()*7.*65536./tau)&65535) : double((unsigned(count)*7u*16u)&65535u);")
    (tmp / "m4/live.cpp").write_text(live)
    dy = (tmp / "m4/dyno.cpp").read_text()
    dy = swap(dy, "c.ctrl.cfg.n==7 && c.ctrl.shift==1680", "c.ctrl.shift>0")  # allows the sampling-instant swap
    dy = swap(dy, "offset-2280u", "offset-unsigned(8400-4*std::lround((c.ctrl.cfg.n-.5)*8400/(4.*c.ctrl.cfg.n))+c.ctrl.shift)")  # 2280 is this value at the pinned instant
    (tmp / "m4/dyno.cpp").write_text(dy)
    dn = (tmp / "plant/dynamometer.hpp").read_text()
    dn = swap(dn, "s.ki=5.;s.kp=.05;", "s.ki=knob::env(\"KI\",5.);s.kp=knob::env(\"KP\",.05);")
    (tmp / "plant/dynamometer.hpp").write_text(dn)
    shutil.copy(mine, tmp / "m4/execute.hpp")
    (tmp / "m4/collector.hpp").write_text('#pragma once\n#include "execute.hpp"\n#include "edges.h"\nstruct Collector:Cortex{explicit Collector(const char*p):Cortex(p){}\n'
        'unsigned read(const FrameEdges& in,EdgeHistory& s,Estimate& r){r=Estimate{};collect_edges(&s,&in,&r);return 1;}};\n')
    sp.run(["g++", "-std=c++17", "-ffp-contract=off", "-O2", "-w", str(tmp / "m4/dyno.cpp"), "-o", str(tmp / "arm")], check=True)
    shutil.rmtree(wd, ignore_errors=True); tmp.replace(wd)
    return exe


PRELOAD = 0.13999999999999999  # as serialized by the pin


def task(sign, amp=.0007, preload=PRELOAD, loss=0, drag=0., noise=.37, stage=2000):
    return f"2 7 {sign*preload!r} {sign*amp!r} 0.0 0.0 {noise} {loss} {drag!r} 1.0 3000.0 ok {stage} 50\n"


def arm_line(axis=0, frames=16000, amp=.0007, preload=PRELOAD, loss=0, drag=0., n=7, shift=1680, half_codes=0., torque_noise=.37, steps=1, pulses=3):
    """One pinned stimulus line: revc/dyno.py Exercise.arm for case P_small."""
    s = 1 if axis == 0 else -1
    return (f"P_small 2 {axis} ok ok {frames} 2000 {pulses} {n} {shift} {steps} 24 0.35 900.0 0.02 10 0.7 0.0005 0.01 0.005 "
            f"0.006742499999999999 1.1 2.5 35 8 5 0.0 0.0 0.31 0.0 150.0 {half_codes} 0.0 0.0 1.0 2 0.0 0.0 0.0 0.0 0.0\n" + task(s, amp, preload, loss, drag, torque_noise))


def parse(raw, axis, frames):
    rows = np.array([l.split()[1:] for l in raw.splitlines()], dtype=float)
    rows = rows[rows[:, 0] == axis]
    if rows.shape[0] != frames or not np.array_equal(rows[:, 1], np.arange(frames)): raise ValueError("missing frames")
    return rows[:, 2:]


def score(y, axis, start, stop, amp=.0007, preload=.14, field=LOAD):
    """RMS error of the load torque against a perfect sine, in gram-force at 35 mm."""
    k = np.arange(start, stop); s = 1 - 2*axis; v = s*y[start:stop, field]
    if y[40:, ACTIVE].min() < 1 or y[:, FAULT].max() > 0 or y[:, STOP].max() >= 0: raise ValueError("the run stopped")
    x = 2*np.pi*(k + .5 - 1200)/400; ref = preload + amp*np.sin(x); u = LEVER*GF
    a, b = 2*np.mean(v*np.sin(x)), 2*np.mean(v*np.cos(x)); rest = v - v.mean() - a*np.sin(x) - b*np.cos(x)
    f = np.fft.rfft(rest*np.hanning(len(rest))); hz = np.fft.rfftfreq(len(rest), 5e-5)[np.argmax(abs(f))]
    return dict(rms_gf=float(np.sqrt(np.mean((v-ref)**2))/u), ripple_gf=float(np.sqrt(np.mean(rest**2))/u), ripple_hz=float(hz),
                peak_gf=float(math.hypot(a, b)/u), phase_deg=float(math.degrees(math.atan2(b, a))), bias_gf=float((v.mean()-preload)/u))


def arm(env=None, axis=0, frames=16000, start=14400, **kw):
    exe = arm_exe(); e = {**os.environ, **{k: str(v) for k, v in (env or {}).items()}}
    raw = sp.run([str(exe)], input=arm_line(axis, frames, **kw), text=True, capture_output=True, env=e, check=True).stdout
    y = parse(raw, axis, frames)
    return score(y, axis, start, frames, kw.get("amp", .0007), kw.get("preload", .14)), y


# ---- the same finger with a bought drive's control code ----
DTARGET, DREQ, DQ, DTELE, DLOAD, DSEEN, DSPEED, DTRIP, DFAULT = range(9)


def drop_exe():
    extract(); exe = OUT / "dropin"; src = HERE / "dropin.cpp"
    if exe.exists() and exe.stat().st_mtime > src.stat().st_mtime: return exe
    tmp = exe.with_suffix(f".{os.getpid()}")
    sp.run(["g++", "-std=c++17", "-ffp-contract=off", "-O2", "-w", "-I", str(SRC / "revc"), "-I", str(ROOT / "bench"), str(src), "-ldl", "-o", str(tmp)], check=True)
    tmp.replace(exe); return exe


def drive(lib="moteus/libmoteus.so", opts=None, frames=8000, start=6400, raw=False, **kw):
    """One run. opts are vendor settings; other keywords are named in dropin.cpp."""
    cmd = [str(drop_exe()), str(ROOT / "build" / lib), f"frames={frames}"] + [f"{k}={v}" for k, v in kw.items()] + [f"opt:{k}={v}" for k, v in (opts or {}).items()]
    r = sp.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f"exit {r.returncode}: {r.stderr[-300:]}")
    y = np.array([l.split()[2:] for l in r.stdout.splitlines()], dtype=float)
    if len(y) != frames or y[:, DTRIP].max() >= 0: raise ValueError(f"stopped at {y[-1, DTRIP]}")
    k = np.arange(start, frames); amp, pre = kw.get("amp", .0007), kw.get("preload", .14); v = y[start:, DLOAD]; u = LEVER*GF
    x = 2*np.pi*(k + .5 - 1200)/400; a, c = 2*np.mean(v*np.sin(x)), 2*np.mean(v*np.cos(x)); rest = v - v.mean() - a*np.sin(x) - c*np.cos(x)
    s = dict(rms_gf=float(np.sqrt(np.mean((v - pre - amp*np.sin(x))**2))/u), ripple_gf=float(rest.std()/u), peak_gf=float(math.hypot(a, c)/u),
             phase_deg=float(math.degrees(math.atan2(c, a))), bias_gf=float((v.mean() - pre)/u), iq_ripple_ma=float(1e3*np.std(y[start:, DQ])), info=r.stderr.strip())
    return (s, y) if raw else s
