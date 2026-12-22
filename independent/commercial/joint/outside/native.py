"""Builds part.c once. SPDX-License-Identifier: MIT"""
import ctypes as ct, os, subprocess as sp
from pathlib import Path
from ...bench import bm
HERE = Path(__file__).resolve().parent; OUT = bm.TOP / 'build/joint_outside'; _lib = []


def lib():
    if _lib: return _lib[0]
    so = OUT / 'part.so'; src = [HERE / 'part.c', *(bm.TOP / 'studies/watcher' / f for f in ('watcher.c', 'watcher.h'))]; OUT.mkdir(parents=True, exist_ok=True)
    if not so.exists() or so.stat().st_mtime < max(p.stat().st_mtime for p in src):
        t = OUT / f'part.{os.getpid()}'; sp.run(['gcc', '-std=c99', '-O2', '-Wall', '-Wextra', '-Werror', '-shared', '-fPIC', str(src[0]), '-o', str(t)], check=True); os.replace(t, so)
    L = ct.CDLL(str(so)); D, V, I = ct.POINTER(ct.c_double), ct.c_void_p, ct.POINTER(ct.c_int); f = ct.c_double; L.wo_init.argtypes = [V, D, I]; L.wo_step.argtypes = [V, D, D]; L.wo_init.restype = L.wo_step.restype = L.sup.restype = None
    L.sup.argtypes = [D, D, ct.c_int, D, D, D, D, I, f, f, ct.c_int, ct.c_int, f, D]; _lib.append(L); return L


def arr(xs): return (ct.c_double * len(xs))(*xs)
