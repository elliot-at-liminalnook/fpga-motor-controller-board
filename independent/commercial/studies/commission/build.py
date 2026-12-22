#!/usr/bin/env python3
"""Build build/commission/{bm_run,tap.so}. SPDX-License-Identifier: MIT
    bin/light python3 studies/commission/build.py
bm_run is a COPY of the shared bench with the extra hidden mechanics listed in PATCHES.
With no COMMISSION_PLANT setting it must equal the shared bench (tests/test_commission.py)."""
import hashlib, subprocess as sp, sys
from pathlib import Path
TOP = Path(__file__).resolve().parents[2]; OUT = TOP / 'build' / 'commission'; SRC = OUT / 'src'

EXTRA = r'''
struct ExtraP { double slip = 0, slipped = 0, spot = 0, spot_at = 0, spot_w = .05, fexp = 1, asym = 0, strib = 0, stribw = 5, wave = 0, wave_k = 0, tf = 0, lo = -1e9, lo_k = 0, tw0 = -1e9, tc0 = -1e9;
  void load() { const char *e = std::getenv("COMMISSION_PLANT"); if (!e) return; std::string s = e; unsetenv("COMMISSION_PLANT"); size_t i = 0;   // unset: nothing loaded later can read it
    while (i < s.size()) { size_t q = s.find('=', i), z = s.find(';', i); if (z == std::string::npos) z = s.size(); if (q == std::string::npos) break; std::string k = s.substr(i, q - i); double v = std::stod(s.substr(q + 1, z - q - 1)); i = z + 1;
      if (k == "slip") slip = v; else if (k == "spot") spot = v; else if (k == "spot_at") spot_at = v; else if (k == "spot_w") spot_w = v; else if (k == "fexp") fexp = v; else if (k == "asym") asym = v; else if (k == "strib") strib = v;
      else if (k == "stribw") stribw = v; else if (k == "wave") wave = v; else if (k == "wave_k") wave_k = v; else if (k == "tf") tf = v; else if (k == "lo") lo = v; else if (k == "lo_k") lo_k = v; else if (k == "tw0") tw0 = v; else if (k == "tc0") tc0 = v; else throw std::runtime_error("COMMISSION_PLANT " + k); } }
  // Friction referred to the output, N.m. f0 + f1*|g| unless a term is switched on.
  double fric(double f0, double f1, double g, double wm, double b, double Tc) const { double r = f0 * (1 + asym * (wm > 0 ? 1 : -1)) + f1 * (fexp == 1 ? std::fabs(g) : 5 * std::pow(std::fabs(g) / 5, fexp));
    if (strib) r += strib * std::exp(-std::fabs(wm) / stribw); if (wave) r *= 1 + wave * std::sin(wave_k * b); if (spot) { double u = (b - spot_at) / spot_w; r += spot * std::exp(-u * u); }
    if (tf) r *= std::exp(-tf * (Tc - 25)); return r; } };
'''
PATCHES = [
    ('plant.hpp', 'struct Quad {', EXTRA + 'struct Quad {'),
    ('plant.hpp', 'MotorP m; BridgeP br;', 'ExtraP x_; MotorP m; BridgeP br;'),
    ('plant.hpp', 'void init(double vbus0) {', 'void init(double vbus0) { x_.load();'),
    ('plant.hpp', 'Tw = Tc = Th = ht.amb; for', 'Tw = Tc = Th = ht.amb; if (x_.tw0 > -100) Tw = x_.tw0; if (x_.tc0 > -100) Tc = x_.tc0; for'),      # start as warm as the last move left it
    ('runner.cpp', 'o.num("t_wind_c", P.Tw);', 'o.num("t_wind_c", P.Tw); o.num("t_case_c", P.Tc);'),
    ('plant.hpp', 'tw = a / me.N - b, rate', 'tw = a / me.N - b - x_.slipped, rate'),
    ('plant.hpp', 'if (g * z < 0) g = 0; }', 'if (g * z < 0) g = 0; if (x_.slip > 0 && std::fabs(g) > x_.slip) { double e = (std::fabs(g) - x_.slip) / me.K; x_.slipped += g > 0 ? e : -e; g = g > 0 ? x_.slip : -x_.slip; } }'),
    ('plant.hpp', '(mu * std::fabs(g) + me.f0 + me.f1 * std::fabs(g)) / me.N', '(mu * std::fabs(g) + x_.fric(me.f0, me.f1, g, wm, b, Tc)) / me.N'),
    ('plant.hpp', 'if (me.bk_on && me.bk_out) r -= me.bk.step(v, h, 0, std::max(me.Jl, 1e-9)); return r; }', 'if (x_.lo_k > 0 && a < x_.lo) r += std::max(0., x_.lo_k * (x_.lo - a) - x_.lo_k * 2e-3 * v); if (me.bk_on && me.bk_out) r -= me.bk.step(v, h, 0, std::max(me.Jl, 1e-9)); return r; }'),
    ('plant.hpp', '#include <cstdint>', '#include <cstdint>\n#include <cstdlib>\n#include <string>'),
    ('runner.cpp', 'for (long k = 0; k < KT; ++k) {', 'auto over_ = (int (*)())dlsym(h, "bm_tap_over"); for (long k = 0; k < KT; ++k) { if (over_ && over_()) break;'),
]


def build(force=False):
    SRC.mkdir(parents=True, exist_ok=True)
    text = {f: (TOP / 'bench' / f).read_text() for f in ('plant.hpp', 'runner.cpp', 'json.hpp', 'bm_api.h', 'bm_ext.h', 'bm_sup.h')}
    for f, old, new in PATCHES:
        if text[f].count(old) != 1:
            raise SystemExit(f'patch no longer applies ({text[f].count(old)} matches): {old}')
        text[f] = text[f].replace(old, new)
    tap = Path(__file__).with_name('tap.cc'); ad = TOP / 'adapters' / 'moteus'
    key = hashlib.sha256(('\0'.join(text.values()) + tap.read_text() + (ad / 'adapter.cc').read_text()).encode()).hexdigest()
    stamp = OUT / 'stamp'
    if not force and stamp.exists() and stamp.read_text() == key and (OUT / 'tap.so').exists() and (OUT / 'bm_run').exists():
        return OUT
    for f, t in text.items():
        (SRC / f).write_text(t)
    sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-w', str(SRC / 'runner.cpp'), '-o', str(OUT / 'bm_run'), '-ldl'], check=True)
    if not list((TOP / 'build' / 'moteus' / 'obj').glob('micro_*.o')):
        sp.run([str(ad / 'build.sh')], check=True)
    V, M = TOP / 'vendor' / 'moteus', TOP / 'vendor' / 'mjlib'   # same flags as adapters/moteus/build.sh
    flags = ['-std=c++20', '-O2', '-fPIC', '-fvisibility=hidden', '-fpermissive', '-w', '-fno-access-control', '-ffp-contract=off', '-DTARGET_STM32G4', '-DSTM32G474xx', '-DMOTEUS_FAMILY=2',
             '-I', str(ad / 'shim'), '-I', str(TOP / 'bench'), '-I', str(V), '-I', str(V / 'fw'), '-I', str(M), '-isystem', '/home/elliot/.local/opt/arch-build/usr/include']
    sp.run(['g++', *flags, '-c', str(tap), '-o', str(OUT / 'tap.o')], check=True)
    objs = [str(p) for p in sorted((TOP / 'build' / 'moteus' / 'obj').glob('*.o')) if 'adapter' not in p.name]   # that directory also holds the un-tapped adapter
    sp.run(['g++', '-shared', '-Wl,--no-undefined', '-o', str(OUT / 'tap.so'), str(OUT / 'tap.o'), *objs, '-lfmt'], check=True)
    stamp.write_text(key)
    return OUT


if __name__ == '__main__':
    print(build('--force' in sys.argv))
