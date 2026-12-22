"""Compiles and loads core.cpp. SPDX-License-Identifier: MIT"""
import ctypes as C, os, subprocess as sp
from pathlib import Path
from ..bench import bm
HERE = Path(__file__).resolve().parent; TOP = bm.TOP; OUT = TOP / 'build/joint'; _lib = []


def build():
    so = OUT / 'libjoint.so'; tw = TOP / 'openstack/twin'
    src = [HERE / 'core.cpp', tw / 'twin.cpp', tw / 'joint.hpp', TOP / 'studies/capstone/joint.hpp', *(bm.HERE / f for f in ('plant.hpp', 'json.hpp', 'bm_api.h', 'bm_ext.h'))]
    if not so.exists() or so.stat().st_mtime < max(p.stat().st_mtime for p in src):
        OUT.mkdir(parents=True, exist_ok=True); t = OUT / f'libjoint.{os.getpid()}.tmp'
        sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-Wall', '-Wextra', '-Wno-misleading-indentation', '-Wno-unused-function', '-shared', '-fPIC', '-o', str(t), str(HERE / 'core.cpp'), '-ldl'], check=True); t.rename(so)
    return so


def lib():
    if not _lib:
        L = C.CDLL(str(build())); P, D, I = C.c_void_p, C.c_double, C.c_int
        for n, r, a in (('tw_error', C.c_char_p, []), ('jc_open', P, [C.c_char_p]), ('jc_close', None, [P]), ('jc_place', None, [P, D, D]), ('jc_command', None, [P, P]), ('jc_fault', I, [P, I, I, D]), ('jc_watch', None, [P, D]),
                        ('jc_reset', None, [P, D]), ('jc_report', None, [P, P]), ('jc_truth', None, [P, P]), ('jc_advance', I, [P, D, P, P]), ('jc_energy', None, [P, P])):
            f = getattr(L, n); f.restype, f.argtypes = r, a
        _lib.append(L)
    return _lib[0]
