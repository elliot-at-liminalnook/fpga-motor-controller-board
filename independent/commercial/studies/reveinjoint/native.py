"""Compiles the joint's level 1 model with Revision E's controller interface and monitor in it. SPDX-License-Identifier: MIT

joint/ is not touched: ../../joint/native.py's tree() copies its sources and ours to build/reveinjoint and applies the substitutions there. A substitution that no longer fits stops everything."""
import ctypes as C, hashlib, os, subprocess as sp
from ...joint import native as N
from ...joint.cases import level1 as L1
from . import adapter
HERE = adapter.HERE; JH, TW, CC = 'studies/capstone/joint.hpp', 'openstack/twin/twin.cpp', 'joint/core.cpp'; _lib = []


def swaps():
    a = [list(x) for x in L1.SWAP]; mon = (HERE / 'monitor.hpp').read_text()
    a[0][1] = mon + a[0][1]                                                                                                              # in front of gear()
    a[1][1] += ' if (kind == "reve" && mon) mon_step();'
    a += [['#include "../../bench/plant.hpp"\n', f'#include "../../bench/plant.hpp"\n#include <cstring>\n#include "{adapter.SRC}/controller/sender.h"\n#include "{adapter.SRC}/controller/inspect.h"\n'],
          ['if (ge2) ext = ge2();', 'if (ge2) ext = ge2(); if (kind == "reve") reve_load(c, seed, h);'],
          ['if (ext && ++sk < ext->n_samples) return;', 'if (mon) mon_take(sk);\n    if (ext && ++sk < ext->n_samples) return;'],
          ['if (hang || dead_mcu) { if (watch', 'if (hang || dead_mcu) { if (mon && !gate_stop && mon_t < 0) mon_missing(); if (watch'],                # a frozen program sends no record either
          ['  void take(double now) { bool got = false;', '  void take(double now) { bool got = false; if (deaf) in.clear();']]
    return [tuple(x) for x in a]


def tree(more, swaps_):
    """../../joint/native.py's tree() for our folder, with faster code. -ffp-contract=off stays, so the arithmetic is the same."""
    text = {k: p.read_text() for k, p in {**N.SOURCES, **more}.items()}
    for f, pairs in (N.DIODE, *swaps_):
        for a, b in pairs:
            if text[f].count(a) != 1: raise RuntimeError(f'the model source {f} changed, substitution no longer fits: {a}')
            text[f] = text[f].replace(a, b)
    d = adapter.OUT / f"joint-{hashlib.sha256(''.join(k + t for k, t in text.items()).encode()).hexdigest()[:12]}"; so = d / 'lib.so'
    if not so.exists():
        for k, t in text.items(): (d / k).parent.mkdir(parents=True, exist_ok=True); q = d / f'{k}.{os.getpid()}'; q.write_text(t); q.replace(d / k)
        t = d / f'{os.getpid()}.tmp'; sp.run(['g++', '-std=c++17', '-O3', '-march=native', '-fno-math-errno', '-ffp-contract=off', '-w', '-shared', '-fPIC', f'-I{d}', '-o', str(t), str(d / 'door.cpp'), '-ldl'], check=True); t.rename(so)
    return so


LAW = ('take(t); if (kind == "reve") {', '    bm_out x{};')                 # our law with the limits replaces the bench's


def lib():
    if _lib: return _lib[0]
    adapter.build(); src = N.SOURCES[JH].read_text(); a = src.index(LAW[0]) + len(LAW[0]); b = src.index(LAW[1], a); s = swaps() + [(src[a:b], ' reve_law(); }\n')]
    tw = [('void report(double *o) override { bm_tele z{}; j.api->telemetry(&z); double r[8] = {(double)z.mode, (double)z.fault, z.pos_rad, z.vel_rad_s,', 'void report(double *o) override { bm_tele z{}; j.api->telemetry(&z); if (j.kind == "reve") { z.pos_rad = j.ang; z.vel_rad_s = j.tr.v; } double r[8] = {(double)z.mode, (double)z.fault, z.pos_rad, z.vel_rad_s,')]
    cc = [('if (lives && healthy(z.mode))', 'if (lives && (j.kind == "reve" ? j.reve_lives() && !j.mon_quiet : healthy(z.mode)))')]
    so = tree({'door.cpp': HERE / 'door.cpp', 'joint/cases/more.cpp': L1.HERE / 'more.cpp'}, [(JH, s), (TW, tw), (CC, cc)])
    L = C.CDLL(str(so)); base = N.lib()
    for n in ('tw_error', 'jc_open', 'jc_close', 'jc_place', 'jc_command', 'jc_fault', 'jc_watch', 'jc_reset', 'jc_report', 'jc_truth', 'jc_advance', 'jc_energy'): f, g = getattr(L, n), getattr(base, n); f.restype, f.argtypes = g.restype, g.argtypes
    L.jx_fault.restype, L.jx_fault.argtypes = C.c_int, [C.c_void_p, C.c_int, C.c_double]; L.rj_fault.restype, L.rj_fault.argtypes = C.c_int, [C.c_void_p, C.c_int, C.c_double]; L.rj_state.restype, L.rj_state.argtypes = None, [C.c_void_p, C.c_void_p]; L.rj_book.restype, L.rj_book.argtypes = C.c_long, [C.c_void_p, C.c_void_p, C.c_long]; _lib.append(L); return L
