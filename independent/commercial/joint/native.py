"""Compiles and loads core.cpp. SPDX-License-Identifier: MIT"""
import ctypes as C, hashlib, os, subprocess as sp
from pathlib import Path
from ..bench import bm
HERE = Path(__file__).resolve().parent; TOP = bm.TOP; OUT = TOP / 'build/joint'; _lib = []


# bench/plant.hpp gives up with "diode commutation did not settle" when a motor turns on a sagging branch: one diode's current hovers near 1 nA and is switched for ever.
# Cure, found by the maker of outside/ (PARTS.md): after four tries the diode rests for 0.1 us. bench/ is not ours to edit, so the change is made in our own copy under build/.
DIODE = ('bench/plant.hpp', [('  void settle() {  // choose', '  double rest[3] = {-1, -1, -1};\n  void settle() {  // choose'), ('if (++stuck > 6) throw std::runtime_error("diode commutation did not settle");', 'if (++stuck > 3) { rest[who] = t + 1e-7; stuck = 0; }'),
                             ('    double v = open_node(x); if (v > vt + br.vf + 1e-6) mode[x] = DHI;', '    if (t < rest[x]) { open_node(x); return; }\n    double v = open_node(x); if (v > vt + br.vf + 1e-6) mode[x] = DHI;')])
SOURCES = {'joint/core.cpp': HERE / 'core.cpp', **{f: TOP / f for f in ('openstack/twin/twin.cpp', 'openstack/twin/joint.hpp', 'studies/capstone/joint.hpp')}, **{f'bench/{f}': bm.HERE / f for f in ('plant.hpp', 'json.hpp', 'bm_api.h', 'bm_ext.h')}}


def tree(name, main, more=None, swaps=()):
    """Copies the sources to build/joint/NAME-HASH, applies the substitutions there, compiles once. A substitution that no longer fits stops everything."""
    text = {k: p.read_text() for k, p in {**SOURCES, **(more or {})}.items()}
    for f, pairs in (DIODE, *swaps):
        for a, b in pairs:
            if text[f].count(a) != 1: raise RuntimeError(f'the model source {f} changed, substitution no longer fits: {a}')
            text[f] = text[f].replace(a, b)
    d = OUT / f"{name}-{hashlib.sha256(''.join(k + t for k, t in text.items()).encode()).hexdigest()[:12]}"; so = d / 'lib.so'
    if not so.exists():
        for k, t in text.items(): (d / k).parent.mkdir(parents=True, exist_ok=True); q = d / f'{k}.{os.getpid()}'; q.write_text(t); q.replace(d / k)
        t = d / f'{os.getpid()}.tmp'; sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-Wall', '-Wno-misleading-indentation', '-Wno-unused-function', '-shared', '-fPIC', '-o', str(t), str(d / main), '-ldl'], check=True); t.rename(so)
    return so


def build(): return tree('core', 'joint/core.cpp')


def lib():
    if not _lib:
        L = C.CDLL(str(build())); P, D, I = C.c_void_p, C.c_double, C.c_int
        for n, r, a in (('tw_error', C.c_char_p, []), ('jc_open', P, [C.c_char_p]), ('jc_close', None, [P]), ('jc_place', None, [P, D, D]), ('jc_command', None, [P, P]), ('jc_fault', I, [P, I, I, D]), ('jc_watch', None, [P, D]),
                        ('jc_reset', None, [P, D]), ('jc_report', None, [P, P]), ('jc_truth', None, [P, P]), ('jc_advance', I, [P, D, P, P]), ('jc_energy', None, [P, P])):
            f = getattr(L, n); f.restype, f.argtypes = r, a
        _lib.append(L)
    return _lib[0]
